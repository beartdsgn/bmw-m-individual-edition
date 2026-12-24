#!/usr/bin/env python3
"""Capture the upstream bench scene via its HTTP interface and render GLSL ES with Mesa EGL.
No vehicle, external connection or real BMW SDK required. Requires Pillow and system EGL/GLESv2.
"""
import ctypes as C, os, sys, time, json, urllib.request, urllib.parse, collections
from pathlib import Path
from PIL import Image
os.environ.setdefault('EGL_PLATFORM','surfaceless')
os.environ.setdefault('LIBGL_ALWAYS_SOFTWARE','1')
E=C.CDLL('libEGL.so.1'); G=C.CDLL('libGLESv2.so.2')
I=C.c_int; U=C.c_uint; F=C.c_float; P=C.c_void_p
def bind(lib,name,restype,*args):
    fn=getattr(lib,name); fn.restype=restype; fn.argtypes=list(args); return fn
getdisplay=bind(E,'eglGetDisplay',P,P); init=bind(E,'eglInitialize',U,P,C.POINTER(I),C.POINTER(I))
choose=bind(E,'eglChooseConfig',U,P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I))
api=bind(E,'eglBindAPI',U,U); surf=bind(E,'eglCreatePbufferSurface',P,P,P,C.POINTER(I))
context=bind(E,'eglCreateContext',P,P,P,P,C.POINTER(I)); current=bind(E,'eglMakeCurrent',U,P,P,P,P)
d=getdisplay(None); a=I();b=I();assert init(d,C.byref(a),C.byref(b)), 'EGL init'
attrs=(I*13)(0x3033,1,0x3040,4,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3038)
cfg=P();n=I();assert choose(d,attrs,C.byref(cfg),1,C.byref(n)) and n.value
assert api(0x30A0)
s=surf(d,cfg,(I*5)(0x3057,1920,0x3056,720,0x3038))
ctx=context(d,cfg,None,(I*3)(0x3098,2,0x3038))
assert s and ctx and current(d,s,s,ctx)
def g(name,ret,*args):return bind(G,'gl'+name,ret,*args)
create_shader=g('CreateShader',U,U); source=g('ShaderSource',None,U,I,C.POINTER(C.c_char_p),C.POINTER(I)); compile_shader=g('CompileShader',None,U)
getshader=g('GetShaderiv',None,U,U,C.POINTER(I)); logshader=g('GetShaderInfoLog',None,U,I,C.POINTER(I),P)
create_program=g('CreateProgram',U);attach=g('AttachShader',None,U,U);link=g('LinkProgram',None,U); getprog=g('GetProgramiv',None,U,U,C.POINTER(I));logprog=g('GetProgramInfoLog',None,U,I,C.POINTER(I),P)
use=g('UseProgram',None,U); locate=g('GetUniformLocation',I,U,C.c_char_p); attrib=g('GetAttribLocation',I,U,C.c_char_p)
enable=g('EnableVertexAttribArray',None,U); pointer=g('VertexAttribPointer',None,U,I,U,C.c_ubyte,I,P)
viewport=g('Viewport',None,I,I,I,I);clearcolor=g('ClearColor',None,F,F,F,F);clear=g('Clear',None,U);draw=g('DrawArrays',None,U,I,I);read=g('ReadPixels',None,I,I,I,I,U,U,P);err=g('GetError',U)
getstr=g('GetString',C.c_char_p,U)
def shader(kind,txt):
    a=create_shader(kind); src=C.c_char_p(txt.encode()); source(a,1,C.byref(src),None);compile_shader(a); ok=I();getshader(a,0x8B81,C.byref(ok)); 
    if not ok.value:
        buf=C.create_string_buffer(8192);logshader(a,8192,None,buf);raise RuntimeError(buf.value.decode())
    return a
VS='attribute vec2 a_pos; varying vec2 v_uv; void main(){gl_Position=vec4(a_pos,0.,1.);v_uv=vec2((a_pos.x+1.)/2.,(1.-a_pos.y)/2.);}'
cache={}
def effect(l):
    fs=l['fs']; w=int(l['w']); h=int(l['h'])
    if fs not in cache:
        a=create_program();attach(a,shader(0x8B31,VS));attach(a,shader(0x8B30,fs));link(a);ok=I();getprog(a,0x8B82,C.byref(ok))
        if not ok.value:
            buf=C.create_string_buffer(8192);logprog(a,8192,None,buf);raise RuntimeError(buf.value.decode())
        cache[fs]=a
    a=cache[fs];use(a);viewport(0,0,w,h);clearcolor(0,0,0,0);clear(0x4000)
    pts=(F*8)(-1,-1,1,-1,-1,1,1,1);loc=attrib(a,b'a_pos');enable(loc);pointer(loc,2,0x1406,0,0,C.cast(pts,P))
    for k,v in l.get('uniforms',{}).items():
        values=v['v'];loc=locate(a,k.encode())
        if loc<0:continue
        if len(values) not in (1,2,3,4):raise RuntimeError('unsupported uniform '+k)
        fn=g('Uniform'+str(len(values))+'f',None,I,*([F]*len(values)));fn(loc,*values)
    draw(0x0005,0,4);buf=(C.c_ubyte*(w*h*4))();read(0,0,w,h,0x1908,0x1401,buf)
    assert err()==0,'GLES error'
    return Image.frombytes('RGBA',(w,h),bytes(buf)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
base='http://127.0.0.1:8078'
def post(path,data):
    r=urllib.request.urlopen(urllib.request.Request(base+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'}),timeout=5); assert r.status==204
def snapshot():
    # Read the current full scene from the real bench, then close SSE.
    with urllib.request.urlopen(base+'/events',timeout=10) as f:
        events={}
        for line in f:
            if line.startswith(b'data: '):
                e=json.loads(line[6:]);events[e['t']]=e
                if e['t']=='scene':return e
    raise RuntimeError('no scene')
def values():
    with urllib.request.urlopen(base+'/events',timeout=10) as f:
        for line in f:
            if line.startswith(b'data: '):
                e=json.loads(line[6:])
                if e['t']=='values': return e['values']
    raise RuntimeError('no values')
def render(scene,file):
    canvas=Image.new('RGBA',(1920,720),(0,0,0,255))
    order={k:i for i,k in enumerate(['ambient','content','overlay','alert'])}
    for l in sorted(scene['layers'],key=lambda l:(order[l['class']],l['z'],l['conn'],l['ref'])):
        if not l.get('visible') or l['state']!='shown' or l['kind']=='asset':continue
        assert l['target']=='panel'
        if l['kind']=='effect': im=effect(l)
        elif l['kind']=='image':
            q=urllib.parse.urlencode({'key':l['key'],'x':0,'y':0,'w':l['iw'],'h':l['ih']})
            with urllib.request.urlopen(base+'/px?'+q,timeout=5) as r: data=r.read()
            im=Image.frombytes('RGBA',(l['iw'],l['ih']),data)
            if im.size!=(l['w'],l['h']):im=im.resize((l['w'],l['h']))
        else:raise RuntimeError('unknown layer '+l['kind'])
        canvas.alpha_composite(im,(int(l['x']),int(l['y'])))
    canvas.convert('RGB').save(file)
def road(e):
    return next(l['uniforms']['u_live']['v'][2] for l in e['layers'] if 'u_live' in l.get('uniforms',{}))
def sig(speed,rpm):
    post('/signals',{'mode':'manual','values':{'speed':speed,'rpm':rpm,'oil':104,'coolant':92,'gear':5 if speed else 0,'fuelL':49,'range':440,'ambient':-4,'condition':10}})
out=Path(sys.argv[1] if len(sys.argv)>1 else 'individual/bench-output');out.mkdir(exist_ok=True,parents=True)
print('GLES renderer:',getstr(0x1F01).decode(),flush=True)
sig(0,750);post('/drive',{'value':1});post('/setting',{'key':'holiday','value':'off'});post('/setting',{'key':'hudLayout','value':'individual'});time.sleep(2)
e=snapshot();print('layers',len(e['layers']),'pixel bytes',e['pixels'],collections.Counter(x['state'] for x in e['layers']),flush=True)
assert e['layers'],'no rendered layers';assert all(x['state']=='shown' for x in e['layers']), 'layer not shown'
p=road(e);time.sleep(.45);p2=road(snapshot());assert p==p2,(p,p2);render(e,out/'00_stationary.png')
post('/setting',{'key':'demo','value':'on'});time.sleep(1);demo=snapshot();assert demo['layers'],'park preview missing';render(demo,out/'04_park.png');print('PASS demo parked',flush=True)
post('/setting',{'key':'demo','value':'off'});time.sleep(.6)
sig(88,2200);time.sleep(1);e=snapshot();p=road(e);time.sleep(.25);p2=road(snapshot());assert p!=p2,(p,p2);render(e,out/'01_driving.png');print('PASS road stationary and moving',p,p2,flush=True)
v=values()
for k,expected in {'speed':88,'rpm':2200,'oil':104,'coolant':92,'gear':5,'fuelL':49,'range':440,'ambient':-4}.items(): assert abs(v[k]-expected)<0.1,(k,v[k],expected)
print('PASS raw SOME/IP fixture decoding: speed, RPM, oil, coolant, gear, fuel, range, ambient',flush=True)
sig(128,3500);time.sleep(1);render(snapshot(),out/"02_high.png")
sig(45,1500);time.sleep(1);render(snapshot(),out/"03_half.png")
sig(0,750);time.sleep(.45);p=road(snapshot());time.sleep(.5);p2=road(snapshot());assert p==p2;print('PASS stop freezes animation',flush=True)
post('/signals',{'mode':'manual','values':{'speedFault':'missing','rpm':750,'condition':10}});time.sleep(2.8);assert not snapshot()['layers'],'missing speed did not release custom layers';print('PASS missing speed releases all custom layers',flush=True)
sig(0,750);time.sleep(.8);assert snapshot()['layers'],'no recovery on fresh speed';print('PASS fresh speed restores chosen theme',flush=True)
post('/signals',{'mode':'manual','values':{'speedFault':'invalid','rpm':750,'condition':10}});time.sleep(.8);assert not snapshot()['layers'],'invalid speed did not release custom layers';print('PASS invalid speed releases all custom layers',flush=True)
sig(0,750);time.sleep(.8);assert snapshot()['layers'],'no recovery after invalid speed'
post('/setting',{'key':'hudLayout','value':'off'});time.sleep(.6);e=snapshot();assert not e['layers'],str(e);print('PASS Off releases all simulated layers',flush=True)
print('PASS GPU shaders compiled/linked/rendered:',len(cache),flush=True)
