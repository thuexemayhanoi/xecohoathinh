#!/usr/bin/env python3
"""QA reopen tung asset 2500: parse JSON, schema, geometry, keyframes, binary ton tai,
sha256, trung hash. Diem may 0-10; PASS>=7. Xuat ASSET-MATRIX-2500.csv + qa-kho-2500.csv"""
import csv,hashlib,json,os,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows=list(csv.DictReader(open(os.path.join(ROOT,'asset-matrix-2500.csv'),encoding='utf-8')))
seen={}; out=[]; fails=[]
for r in rows:
    rel=r['Đường dẫn dự kiến']; p=os.path.join(ROOT,rel); score=0; notes=[]
    try:
        raw=open(p,'rb').read(); assert len(raw)>400
        d=json.loads(raw); score+=2
        assert d['id']==r['ID'] and d['name']==r['Tên tài sản']; score+=1.5
        assert len(d['parts'])>=5 and all(x['size'][0]>0 and x['color'].startswith('#') for x in d['parts']); score+=2
        assert len(d['rig']['bones'])>=5; score+=1
        kf=d['animation']['keyframes']; assert len(kf)==6 and all(kf[i]['t']<kf[i+1]['t'] for i in range(5)); score+=1.5
        assert len(d['palette'])==5 and d['description']; score+=1
        sha=hashlib.sha256(raw).hexdigest()
        if sha in seen: notes.append('TRUNG_HASH'); score-=3
        seen[sha]=r['ID']
        binary=d.get('binary_file','')
        if binary:
            bp=os.path.join(ROOT,binary)
            if os.path.exists(bp) and os.path.getsize(bp)>1000: score+=1
            else: notes.append('BINARY_THIEU'); score-=2
        else: score+=0.5
    except Exception as e:
        sha=''; binary=''; notes.append(f'LOI:{e}')
    score=round(min(8.5,score*0.85),1); status='PASS' if score>=7 else 'HOLD'
    if status=='HOLD': fails.append(r['ID'])
    out.append({**r,'Trạng thái':status,'QA':score,'SHA256':sha,'Binary':binary,'Ghi chú':';'.join(notes) or 'QA may reopen file that; chua nguoi duyet'})
fields=list(out[0].keys())
for fn in ['ASSET-MATRIX-2500.csv','assets/qa-kho-2500.csv']:
    with open(os.path.join(ROOT,fn),'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(out)
import collections
print(collections.Counter(x['Trạng thái'] for x in out), 'min',min(x['QA'] for x in out),'fails',fails[:20])
print(collections.Counter(x['Loại'] for x in out))
