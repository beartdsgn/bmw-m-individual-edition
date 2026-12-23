#!/usr/bin/env python3
"""Generate original Individual layout from the upstream Sport geometry."""
import json
from pathlib import Path
from copy import deepcopy
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'apps/cluster_themes/hud/layouts'
def generate(owner='RUSLAN BURNASHEV', plate='M 000 EH 000'):
    base=json.loads((P/'sport.json').read_text())
    W={w['id']:w for w in base['widgets']}
    sd=deepcopy(W['sport'])
    sd.update(id='individual_backdrop',k=[0.5992,0.7748,9],band=34,inner=52,rpmMax=6000,ticks=[8,6],road=[425,1.2],individual=True)
    # The individual design is deliberately independent of the map.
    for k in ['hole','holeWhen','holeInset','holeRadius']: sd.pop(k,None)
    ws=[sd]
    def txt(id,x,y,w,h,text,font='s_label',color='fg',align='center',**more):
        ws.append(dict(id=id,type='text',z=5,x=x,y=y,w=w,h=h,text=text,font=font,color=color,align=align,**more))
    for i in range(9):
        v=deepcopy(W['spd'+str(i)]); ws.append(v)
    # Align the diesel scale labels to the same 0..6000 rpm scale as the shader.
    for i in range(7):
        y=594-i*440/6
        dx=y-310.7
        outer=180+(0.5992 if dx<0 else 0.7748)*((dx*dx+81)**0.5-9)
        txt('r'+str(i),int(1920-outer-105),int(y-13),60,27,str(i),'s_scale','lime',near=['rpm',i])
    txt('speed_caption',340,87,160,29,'{{u:speedLc}}','s_unit','blue')
    txt('rpm_caption',1400,87,190,29,'1/min x 1000','s_unit','lime')
    txt('mark',901,24,118,45,'/// M','rb_mark','fg')
    txt('owner',620,112,680,48,owner,'rb_title','fg')
    txt('edition',700,158,520,27,'INDIVIDUAL EDITION','s_label','lime')
    txt('speed',660,205,600,115,'{{speed}}','s_hero')
    txt('speed_unit',880,320,160,29,'{{u:speedLc}}','s_unit','blue')
    txt('gear',805,352,310,65,'{{gear}}','s_gear')
    txt('rpm_live',1150,365,160,26,'{{rpm}}','s_val','lime')
    txt('mode',655,366,145,29,'{{mode}}','s_label','dim',ellipsis=True)
    txt('plate',900,496,120,19,plate,'rb_plate','ink')
    txt('model',800,582,320,27,'X5 M50d'.upper(),'s_label','fg')
    for i in ['f_full','fuel_icon','f_empty','o_hot','oil_icon','o_cold']:
        v=deepcopy(W[i]); v.pop('toggle',None); ws.append(v)
    txt('fuel_value',360,560,180,31,'{{fuelPct}} %','rb_small','lime')
    txt('oil_value',1370,560,180,31,'{{oil}} {{u:temp}}','rb_small','lime')
    txt('coolant_label',688,625,165,27,'COOLANT','s_label','fg')
    txt('coolant_value',850,621,160,31,'{{coolant}} {{u:temp}}','rb_small','fg')
    ws.append(dict(id='coolant_meter',type='meter',z=4,x=1020,y=635,w=200,h=10,signal='coolant',min=40,max=130,segments=12,gap=4,colors=['blue','lime','hot'],at=[0.45,0.85],trackColor='track'))
    for i in ['strip_time','strip_ampm','strip_range','strip_range_u','strip_out','strip_out_u']:
        v=deepcopy(W[i]); v['stripRow']='l' if v['x']<1380 else 'r'; ws.append(v)
    # Preserve the original native gear gap; split bottom backgrounds around belt warning.
    for id,x,w in [('edge_left',0,580),('edge_mid',632,748),('edge_right',1460,460)]:
        ws.insert(1,dict(id=id,type='fill',z=1,x=x,y=660,w=w,h=60,color='bg',stripRow='r' if x>=1460 else 'l'))
    txt('range_label',716,678,140,26,'RANGE','s_label','dim',stripRow='l')
    for w in ws:
        if w['y']>=660: w['conn']=1
    return dict(schemaVersion=2,name='Individual Edition',theme='individualdash',widgets=ws)
if __name__=='__main__':
    import argparse,re
    a=argparse.ArgumentParser(); a.add_argument('--owner',default='RUSLAN BURNASHEV');a.add_argument('--plate',default='M 000 EH 000');a.add_argument('--output',type=Path,default=P/'individual.json');args=a.parse_args()
    owner=args.owner.upper();plate=args.plate.upper().translate(str.maketrans('АВЕКМНОРСТУХ','ABEKMHOPCTYX'))
    if not re.fullmatch(r'[A-Z0-9 .-]{1,28}',owner): a.error('owner: 1–28 Latin letters, digits or spaces')
    if plate and not re.fullmatch(r'[ABEKMHOPCTYX] [0-9]{3} [ABEKMHOPCTYX]{2} [0-9]{2,3}',plate): a.error('plate format: M 000 EH 750')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(generate(owner,plate),ensure_ascii=False,indent=2)+'\n')
