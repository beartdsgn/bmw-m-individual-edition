'use strict';
const assert=require('assert'), fs=require('fs'), path=require('path');
const root=path.resolve(__dirname,'..'), built=path.join(root,'dist/rb_apex/source/javascript');
const Layouts=require(path.join(built,'layouts')), H=require(path.join(built,'hud'));
const assets=require(path.join(built,'hud_data'));
const raw=JSON.parse(fs.readFileSync(path.join(root,'apps/rb_apex/hud/layouts/individual.json')));
Layouts.prototype._validate.call({size:[1920,720]},raw,'individual');
console.log('PASS upstream schema validator: '+raw.widgets.length+' widgets');
const photo=assets.json('art/individual.json');
assert.equal(Buffer.from(photo.rgba,'base64').length,1280*440*4);
console.log('PASS packaged artwork decodes at 1280x440 RGBA');
const h=Object.create(H.prototype); const originalRaw=h._raw;
let d={speed:0,speedAt:Date.now(),rpm:750,rpmAt:Date.now(),oil:104,oilAt:Date.now(),coolant:92,coolantAt:Date.now(),stage:'D',stageAt:Date.now(),demo:false};
h.activeName='individual';h.car={data:()=>d};h.setting=k=>k==='units'?'metric':false;h._us=()=>false;
h.fuelL=49;h.rangeKm=440;h.ambient=-4;h.indTankAt=h.indAmbientAt=Date.now();h._tankLitres=()=>80;
for(const [k,v] of Object.entries({indSpeed:'0',indRpm:'750',indFuel:'61',indRange:'440',indCoolant:'92',indOil:'104',indAmbient:'-4.0',indStage:'D'})) assert.equal(h._token(k),v,k);
h.indTankAt=0;d.oilAt=0;assert.equal(h._token('indFuel'),'--');assert.equal(h._token('indRange'),'--');assert.equal(h._token('indOil'),'--');console.log('PASS live tokens, fuel conversion, stale-data placeholder');
h._raw=k=>({speed:d.speed,rpm:d.rpm})[k];
let u={};const x={w:raw.widgets.find(w=>w.type==='individualmotion'),c:{uniform:(ref,k,v)=>u[k]=v},ref:1,last:null};
h._update(x,1000,true);assert.equal(u.u_live[2],0);d.speed=36;h._update(x,1500,true);assert(u.u_live[2]>.35&&u.u_live[2]<.5);assert.equal(u.u_live[0],1.2);const p=u.u_live[2];d.speed=0;h._update(x,2000,true);assert.equal(u.u_live[2],p);d.speed=null;h._update(x,2500,true);assert.equal(u.u_live[2],p);
console.log('PASS speed/RPM gauge fraction and road phase; stationary and invalid speed freeze');
h._raw=originalRaw;h._chosenName=()=> 'individual';h.vstate={hold:()=>false};h.screen={yielded:false};d.speed=10;d.speedAt=Date.now();assert.equal(h._layoutName(),'individual');d.speedAt-=5000;assert.equal(h._layoutName(),'off');d.speedAt=Date.now();d.demo=true;assert.equal(h._layoutName(),'off');console.log('PASS stale speed and demo mode return to native cluster');
const a=JSON.parse(fs.readFileSync(path.join(root,'apps/rb_apex/app.json')));
for(const k of ['hudLayout','demo'])assert.equal(a.settings.find(s=>s.key===k).default,'off');assert.equal(a.settings.find(s=>s.key==='autoStart').default,false);console.log('PASS Off/demo/autostart defaults');
assert.equal(a.id,'rb_apex');assert.equal(a.version,'0.3.1');assert.equal(a.title,'RB Apex');assert.equal(a.loggingId,'RBAP');
for(const size of ['big','small']){const pic=assets.json('previews/individual.json')[size]; assert.equal(require('zlib').inflateSync(Buffer.from(pic.z,'base64')).length,pic.w*pic.h*4);}
console.log('PASS RB Apex identity and both packed previews');
assert(!raw.widgets.some(w=>w.id==='rpm_live'||w.token==='indRpm'));
const plate=require(path.join(built,'rb_plate'))('M444EH 750');
assert.equal(plate.length,172*36*4);
for(const [y,color] of [[23,[255,255,255]],[25,[10,69,184]],[27,[216,22,43]]]){
 const offset=(172*y+140)*4;
 assert.deepStrictEqual(Array.from(plate.slice(offset,offset+3)),color);
}
console.log('PASS no duplicate RPM readout, badge dimensions and three flag bands');
const hood=require(path.join(root,'shared/visible')).hoodY, pixels=Buffer.from(photo.rgba,'base64');
let hidden=0;
for(let i=0;i<1280;i++)for(let j=0;22+j*1.45<hood(32+i*1.45)&&j<440;j++){
 const k=4*(j*1280+i);
 if(Math.max(pixels[k],pixels[k+1],pixels[k+2])>150&&pixels[k+3]>128)hidden++;
}
console.log('INFO bright source pixels above simulated hood:',hidden);
