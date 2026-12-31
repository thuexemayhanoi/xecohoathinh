"""Loader/render kho tai san XeCoHoatHinh: doc JSON asset, ve preview PNG bang PIL.
Dung: python loader.py assets/kho/nhan-vat/NV-001.json out.png
Three.js: parts[].shape/pos/size/color/material + rig.bones + animation.keyframes."""
import json,sys
def load(p):
    d=json.load(open(p,encoding='utf-8'))
    assert d['id'] and d['parts'] and d['rig']['bones'] and d['animation']['keyframes']
    return d
def render(d,out,size=512):
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(size,size),(245,248,250)); dr=ImageDraw.Draw(im,'RGBA')
    for part in sorted(d['parts'],key=lambda x:x['pos'][2]):
        x,y,z=part['pos']; w,h,_=part['size']
        cx,cy=size/2+x*size*0.32,size*0.82-y*size*0.32
        ww,hh=max(14,w*size*0.30),max(14,h*size*0.30)
        box=[cx-ww/2,cy-hh,cx+ww/2,cy]
        if part['shape'] in('sphere','capsule','torus'): dr.ellipse(box,fill=part['color'],outline=(30,30,30,160),width=2)
        elif part['shape']=='cone': dr.polygon([(cx,cy-hh),(cx-ww/2,cy),(cx+ww/2,cy)],fill=part['color'],outline=(30,30,30))
        else: dr.rounded_rectangle(box,radius=int(part.get('corner_radius',0.08)*size),fill=part['color'],outline=(30,30,30,160),width=2)
    dr.text((12,10),f"{d['id']} {d['name'][:48]}",fill=(20,20,20))
    im.save(out); return out
if __name__=='__main__':
    print(render(load(sys.argv[1]),sys.argv[2]))
