// A small dashboard badge rendered at panel resolution independently of the background.
// Dimensions are screen pixels. Never use this artwork for a physical registration.
'use strict';
const raster=require('./hud_text');
module.exports=function badge(text) {
    const out=Buffer.alloc(172*36*4);
    const ink=[12,15,21], paper=[245,246,247];
    function rect(x,y,w,h,c){
        for(let j=y;j<y+h;j++) for(let i=x;i<x+w;i++){
            const k=(j*172+i)*4;
            for(let n=0;n<3;n++)out[k+n]=c[n];
            out[k+3]=255;
        }
    }
    rect(0,0,172,36,[4,7,13]);
    rect(6,1,160,34,[12,16,23]);
    if(!text)return out;
    const parts=text.split(' ');
    rect(16,3,140,30,paper);
    rect(17,4,138,28,ink);
    rect(18,5,136,26,paper);
    rect(116,4,1,28,ink);
    // Resample the coverage of one glyph, keeping narrow letters and full-height digits.
    function glyph(c,x,y,w,h){
        const m=raster.mask(40,32,c,{font:'ind_plate',align:'center'});
        let l=40,r=0,t=32,b=0;
        for(let i=0;i<m.length;i++)if(m[i]>10){const u=i%40,v=i/40|0;l=Math.min(l,u);r=Math.max(r,u);t=Math.min(t,v);b=Math.max(b,v);}
        for(let j=0;j<h;j++)for(let i=0;i<w;i++){
            let sum=0;
            for(let a=0;a<4;a++)for(let d=0;d<4;d++)
                sum+=m[40*(t+Math.floor((j+(a+.5)/4)*(b-t+1)/h))+l+Math.floor((i+(d+.5)/4)*(r-l+1)/w)];
            const cov=Math.min(1,sum/4080*1.08);
            rect(x+i,y+j,1,1,paper.map((v,k)=>Math.round(v+(ink[k]-v)*cov)));
        }
    }
    parts[0].split('').forEach((c,i)=>{const digit=i>0&&i<4;glyph(c,[22,38,54,70,86,101][i],digit?7:12,digit?14:12,digit?21:16);});
    const code=parts[1];if(code)code.split('').forEach((c,i)=>glyph(c,code.length===3?120+i*11:125+i*12,7,9,13));
    'RUS'.split('').forEach((c,i)=>glyph(c,119+i*6,23,5,6));
    rect(137,22,15,8,[110,115,126]);rect(138,23,13,2,[255,255,255]);rect(138,25,13,2,[10,69,184]);rect(138,27,13,2,[216,22,43]);
    return out;
};
