'use strict';
// A synthetic native-binding contract test. Never accesses vehicle signals.
const fs=require('fs'), path=require('path'), vm=require('vm'), assert=require('assert');
const src=fs.readFileSync(path.join(__dirname,'../kit/runtime/signals.js'),'utf8');
const delay=ms=>new Promise(r=>setTimeout(r,ms));
function fake(withGetter) {
    const iface='test.speed', field='speed';
    let availability, notify, running=0, max=0, calls=0, getterDelay=8, speed=0, failure=false;
    const p={
        init:()=>Promise.resolve(),
        subscribeToAvailability:cb=>{availability=cb;return Promise.resolve();},
        subscribe:({onReceive})=>{notify=onReceive;return Promise.resolve();},
        isAvailable:()=>true,
        getValue:()=>{calls++;running++;max=Math.max(max,running);const v=speed, bad=failure;return delay(getterDelay).then(()=>{running--;if(bad)throw Error('fixture failure');return v;});},
        shutdown:()=>Promise.resolve()
    };
    const mod={exports:{}};
    const fakeFs={readFileSync:()=>JSON.stringify({fields:{speed:{getter:withGetter}}})};
    const req=id=> id==='someip'?{buildProxy:async()=>p}:id==='fs'?fakeFs:require(id);
    vm.runInNewContext(src,{require:req,__dirname:path.join(__dirname,'../kit/runtime'),module:mod,exports:mod.exports,setImmediate,setInterval,clearInterval,Promise,console});
    return {watch:mod.exports.watch,iface,field,stats:()=>({calls,max}),notify:v=>notify(v),available:v=>availability(v),slow:ms=>getterDelay=ms,send:v=>speed=v,fail:v=>failure=v};
}
(async()=>{
    const f=fake(true), seen=[];
    const sub=await f.watch(f.iface,'1',{speed:v=>seen.push(v)},console,{pollMs:20});
    await delay(90); assert(seen.length>=3&&seen.every(v=>v===0),'valid getter repeats stopped speed');
    f.slow(70);await delay(90);assert.equal(f.stats().max,1,'unbounded overlapping reads');
    await sub.shutdown();let n=seen.length;await delay(100);assert.equal(seen.length,n,'late result after shutdown');
    const g=fake(true), got=[];g.slow(50);g.send(3);
    const active=await g.watch(g.iface,'1',{speed:v=>got.push(v)},console,{pollMs:100});
    await delay(10);g.notify(14);await delay(55);assert.deepStrictEqual(got,[14],'stale getter overwrites fresh notification');
    g.fail(true);await delay(130);assert.deepStrictEqual(got,[14],'failure must not refresh data');
    g.available(false);await active.shutdown();
    const z=fake(false), missing=[];const s=await z.watch(z.iface,'1',{speed:v=>missing.push(v)},console,{pollMs:20});
    await delay(65);assert.equal(z.stats().calls,0);assert.deepStrictEqual(missing,[]);
    z.notify(0);assert.deepStrictEqual(missing,[0]);await s.shutdown();
    console.log('PASS getter polling refreshes current values; no overlap; newer notifications win; failed/no getter and shutdown do not invent data');
})().catch(e=>{console.error(e);process.exit(1);});
