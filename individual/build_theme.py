#!/usr/bin/env python3
"""Package the independently generated approved-design artwork and live layout."""
import argparse, base64, json, re
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
HUD=ROOT/'apps/rb_apex/hud'
def generate(plate):
    w=[]
    def add(id,type,x,y,width,h,**more):
        w.append(dict(id=id,type=type,x=x,y=y,w=width,h=h,**more))
    def txt(id,x,y,width,h,value,font='rb_small',color='fg',**more):
        add(id,'text',x,y,width,h,text=value,font=font,color=color,z=5,align='center',**more)
    add('hood_margin','fill',0,0,1920,660,color='bg',z=0,conn=2)
    add('individual_photo','individualphoto',32,22,1856,638,iw=1280,ih=440,z=1,own=True)
    add('individual_motion','individualmotion',32,22,1856,638,z=2)
    txt('speed',338,272,348,93,'{{indSpeed}}','ind_speed')
    txt('speed_unit',422,364,180,40,'{{indUnit}}','ind_medium','blue')
    txt('gear',1335,270,250,89,'{{indStage}}','ind_gear')
    add('plate','rbplate',874,403,172,36,text=plate,z=5)
    # Keep the OEM gear (1380..1460) and belt (587..626) windows open.
    for id,x,width in [('strip_cover_l',0,587),('strip_cover_c',626,754),('strip_cover_r',1460,460)]:
        add(id,'fill',x,660,width,60,color='bg',stripRow='r' if x>=1460 else 'l',z=0)
    add('fuel_icon','icon',96,651,35,42,icon='fuel',color='fg',z=5,stripRow='l')
    def meter(id,x,y,width,signal,mn,mx,colors=('lime','lime','lime'),side='l'):
        add(id,'meter',x,y,width,11,signal=signal,min=mn,max=mx,segments=8,gap=4,colors=list(colors),at=[.35,.86],trackColor='track',stripRow=side,z=3)
    txt('fuel_label',140,634,180,31,'FUEL {{indFuel}}%','rb_small',stripRow='l')
    meter('fuel_meter',145,668,170,'fuel',0,1)
    txt('range',330,654,245,38,'RANGE {{indRange}} km','rb_small',stripRow='l')
    txt('time',650,654,165,40,'{{time}}','ind_medium',stripRow='l')
    txt('coolant',830,636,250,37,'COOLANT {{indCoolant}}°C','rb_small',stripRow='l')
    meter('coolant_meter',855,677,200,'coolant',40,130,('blue','lime','hot'))
    txt('oil',1090,636,275,37,'OIL {{indOil}}°C','rb_small',stripRow='l')
    meter('oil_meter',1125,677,200,'oil',40,150,('blue','lime','hot'))
    txt('outside',1510,654,360,45,'{{indAmbient}} °C','ind_medium',stripRow='r')
    return dict(schemaVersion=2,name='Individual Edition',theme='individualdash',packWaste=2,widgets=w)
def main():
    p=argparse.ArgumentParser();p.add_argument('--plate',default='M444EH 750');a=p.parse_args()
    plate=a.plate.upper().translate(str.maketrans('АВЕКМНОРСТУХ','ABEKMHOPCTYX'))
    plate=re.sub(r'\s+','',plate)
    if plate and not re.fullmatch(r'[ABEKMHOPCTYX][0-9]{3}[ABEKMHOPCTYX]{2}[0-9]{2,3}',plate):p.error('plate: M444EH 750 (or empty)')
    if plate:plate=plate[:6]+' '+plate[6:]
    # Resize/crop only for the fixed display texture and native strip; no additional artistic edits.
    art=Image.open(ROOT/'individual/art/background.png').convert('RGBA').resize((1280,480),Image.Resampling.LANCZOS).crop((0,0,1280,440))
    (HUD/'art').mkdir(exist_ok=True)
    (HUD/'art/individual.json').write_text(json.dumps({'iw':1280,'ih':440,'rgba':base64.b64encode(art.tobytes()).decode()},separators=(',',':')))
    (HUD/'layouts/individual.json').write_text(json.dumps(generate(plate),indent=2)+'\n')
if __name__=='__main__':main()
