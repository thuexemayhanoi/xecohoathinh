#!/usr/bin/env python3
"""Dong goi binary chua push thanh zip <=6.5MB + SHA256, giu duong dan repo.
Pham vi: assets audio/vfx/kho-audio, thumbnail tap, shorts trailer, mau.
Video tap MP4 (da hen YouTube) chi liet ke manifest rieng, khong zip."""
import csv,glob,hashlib,os,zipfile
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,'handoff-binary'); os.makedirs(OUT,exist_ok=True)
pats=['assets/sfx/*.wav','assets/nhac/*.wav','assets/nhac-chuyen/*.wav','assets/vfx/*.png','assets/vfx/*.webm','assets/kho-audio/*.wav','tap/*/*.jpg','dang/shorts/*.mp4','dang/shorts/*.jpg','mau/*.jpg','mau/*.mp4','*.xlsx']
files=sorted({os.path.relpath(f,ROOT) for p in pats for f in glob.glob(os.path.join(ROOT,p))})
LIMIT=6_400_000; groups=[]; cur=[]; size=0
for f in files:
    s=os.path.getsize(os.path.join(ROOT,f))
    if cur and size+s>LIMIT: groups.append(cur);cur=[];size=0
    cur.append(f);size+=s
if cur: groups.append(cur)
rows=[]
for i,g in enumerate(groups,1):
    name=f'xeco-binary-{i:03d}.zip'; path=os.path.join(OUT,name)
    with zipfile.ZipFile(path,'w',zipfile.ZIP_STORED) as z:
        for f in g: z.write(os.path.join(ROOT,f),f)
    sha=hashlib.sha256(open(path,'rb').read()).hexdigest()
    rows.append({'zip':name,'files':len(g),'bytes':os.path.getsize(path),'sha256':sha,'first':g[0],'last':g[-1]})
    print(name,len(g),os.path.getsize(path))
with open(os.path.join(OUT,'manifest-binary.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# manifest video tap
vids=sorted(glob.glob(os.path.join(ROOT,'tap/*/*.mp4')))
with open(os.path.join(OUT,'manifest-video-tap.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['file','bytes','sha256_head_note'])
    for v in vids: w.writerow([os.path.relpath(v,ROOT),os.path.getsize(v),'da hen YouTube XE01-XE50, khong zip handoff'])
print('zips',len(rows),'files',len(files),'video tap',len(vids))
