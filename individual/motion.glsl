// Individual Edition custom live layers. Coordinates in original 2048x768 artwork.
// Native renderer uses top-left UV. Alpha blends over the original photograph.
precision mediump float;
varying vec2 v_uv;
uniform vec4 u_live; // speed segment count, rpm/1000, road phase, valid speed
// Signed edge distances in pixels give a consistent anti-aliased transition.
float edge(vec2 p,vec2 a,vec2 b) { vec2 q=normalize(b-a); return q.x*(p.y-a.y)-q.y*(p.x-a.x); }
float seg(vec2 p,vec2 a,vec2 b,vec2 c,vec2 d,float i,float n) {
    float f=clamp(n-i,0.,1.);
    if(f<=0.)return 0.;
    vec4 e=vec4(edge(p,a,b),edge(p,b,c),edge(p,c,d),edge(p,d,a));
    float inside=max(min(min(e.x,e.y),min(e.z,e.w)),-max(max(e.x,e.y),max(e.z,e.w)));
    float along=abs(e.x)+abs(e.z);
    float front=along*f-abs(e.z);
    return smoothstep(-1.25,1.5,inside)*mix(smoothstep(-1.5,1.5,front),1.,smoothstep(.97,1.,f));
}
void main(){
 vec2 p=v_uv*vec2(2048.,704.);
 float m=0., rr=0., road=0.;
 float n=u_live.x;
 if(p.x<400.){
  m+=seg(p,vec2(226.,526.),vec2(264.,516.),vec2(294.,555.),vec2(260.,567.),0.,n);
  m+=seg(p,vec2(185.,463.),vec2(223.,453.),vec2(254.,497.),vec2(219.,506.),1.,n);
  m+=seg(p,vec2(148.,386.),vec2(183.,383.),vec2(213.,440.),vec2(183.,445.),2.,n);
  m+=seg(p,vec2(111.,307.),vec2(152.,306.),vec2(178.,368.),vec2(141.,371.),3.,n);
  m+=seg(p,vec2(167.,243.),vec2(199.,248.),vec2(153.,291.),vec2(113.,289.),4.,n);
  m+=seg(p,vec2(258.,171.),vec2(288.,177.),vec2(213.,228.),vec2(180.,224.),5.,n);
  m+=seg(p,vec2(346.,113.),vec2(369.,123.),vec2(300.,164.),vec2(279.,155.),6.,n);
  // final range to 330 remains the bright top outline; tiny top segment follows contour
  m+=seg(p,vec2(462.,75.),vec2(461.,82.),vec2(362.,101.),vec2(380.,84.),7.,n);
 }else if(p.x>1600.){
  float r=u_live.y;
  m+=seg(p,vec2(1795.,492.),vec2(1833.,501.),vec2(1790.,567.),vec2(1759.,555.),0.,r);
  m+=seg(p,vec2(1834.,418.),vec2(1879.,423.),vec2(1843.,483.),vec2(1803.,475.),1.,r);
  m+=seg(p,vec2(1880.,323.),vec2(1932.,322.),vec2(1888.,405.),vec2(1841.,402.),2.,r);
  m+=seg(p,vec2(1818.,219.),vec2(1838.,208.),vec2(1930.,298.),vec2(1886.,305.),3.,r);
  rr+=seg(p,vec2(1720.,141.),vec2(1734.,132.),vec2(1817.,187.),vec2(1800.,196.),4.,r);
  rr+=seg(p,vec2(1693.,126.),vec2(1706.,115.),vec2(1723.,126.),vec2(1710.,136.),5.,r);
 }
 // Perspective dashes on the two lanes flanking the photograph. The car itself remains unoccluded.
 if(p.y>=422. && p.y<=580. && p.x>470. && p.x<1578.){
   float t=clamp((p.y-400.)/180.,0.03,1.);
   float lane=780.-260.*t;
   float width=2.+13.*t;
   float dist=min(abs(p.x-lane),abs(p.x-(2048.-lane)));
   float phase=fract(1.2/t+u_live.z);
   road=(1.-smoothstep(width,width+2.5,dist))*smoothstep(.13,.19,phase)*(1.-smoothstep(.57,.63,phase))*smoothstep(.08,.35,t);
   if(p.y>552. && p.y<580.) {float center=abs(p.x-1024.);road=max(road,(1.-smoothstep(7.,10.,center))*smoothstep(.13,.19,phase)*(1.-smoothstep(.57,.63,phase))*.8);}
 }
 vec3 lime=vec3(.72,.94,0.); vec3 blue=vec3(.68,.9,1.); vec3 red=vec3(1.,.18,.10);
 road*=1.-smoothstep(567.,580.,p.y);
 float a=clamp(m*.82+rr*.82+road*.9,0.,1.);
 vec3 c=(lime*m*.82+red*rr*.82+blue*road*.9)/max(a,.001);
 gl_FragColor=vec4(c,a);
}
