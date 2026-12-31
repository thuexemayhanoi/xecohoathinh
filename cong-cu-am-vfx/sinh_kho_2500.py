#!/usr/bin/env python3
"""Sinh kho tai san XeCoHoatHinh 2500 ID: JSON geometry/rig/motion tai su dung duoc.
Moi asset: parts (rounded_box/cylinder/sphere/cone), palette, rig bones,
keyframes, camera/light/weather params tuy loai, synth recipe cho audio.
Deterministic theo ID (seed SHA), khong Math.random, khong placeholder rong.
"""
import csv, hashlib, json, math, os, struct, wave, zlib
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def seed(s): return int(hashlib.sha256(s.encode()).hexdigest()[:8],16)
def rnd(s,i,a,b): return a+(seed(f"{s}:{i}")%10000)/10000*(b-a)
PALETTES=[["#F5C518","#0E7C7B","#FFF6E5","#374151","#E4572E"],["#2EC4B6","#FFBF69","#FFFFFF","#011627","#E71D36"],["#FFD166","#06D6A0","#118AB2","#073B4C","#EF476F"],["#F4A261","#2A9D8F","#E9C46A","#264653","#E76F51"],["#A8DADC","#457B9D","#F1FAEE","#1D3557","#E63946"],["#FFC8DD","#FFAFCC","#BDE0FE","#A2D2FF","#6D6875"]]
CATDIR={'Nhân vật':'nhan-vat','Bối cảnh':'boi-canh','Phương tiện':'phuong-tien','Mũ/trang phục/phụ kiện':'mu-trang-phuc','Đạo cụ':'dao-cu','Chuyển động cơ thể':'chuyen-dong','Biểu cảm':'bieu-cam','Khẩu hình':'khau-hinh','Chuyển động phương tiện':'chuyen-dong-xe','Camera':'camera','Ánh sáng':'anh-sang','Thời tiết/môi trường':'thoi-tiet','VFX':'vfx-def','SFX':'sfx-def','Nhạc nền':'nhac-def','Nhạc chuyển':'nhac-chuyen-def','Giọng TTS':'giong-tts'}
def parts(aid,cat,n):
    pal=PALETTES[seed(aid)%len(PALETTES)]
    if aid=='NV-001': pal=["#F5C518","#0E7C7B","#FFF6E5","#374151","#111827"]
    # template toa do co cau truc: (x,y,z,w,h,d)
    T={
    'Nhân vật':[(0,1.05,0,.62,.75,.4),(0,1.72,0,.52,.52,.48),(-.48,1.12,0,.2,.62,.22),(.48,1.12,0,.2,.62,.22),(-.18,.38,0,.24,.72,.26),(.18,.38,0,.24,.72,.26),(-.13,1.76,.26,.09,.09,.05),(.13,1.76,.26,.09,.09,.05),(0,2.06,0,.56,.2,.5),(0,1.35,.24,.5,.18,.08)],
    'Phương tiện':[(0,.62,0,1.5,.55,.55),(-.58,.28,0,.52,.52,.18),(.58,.28,0,.52,.52,.18),(-.1,.98,0,.72,.18,.5),(.62,1.05,0,.16,.5,.16),(.78,1.32,.25,.22,.16,.05),(.78,1.32,-.25,.22,.16,.05),(.82,.72,0,.18,.24,.3),(-.72,.42,.2,.55,.14,.14),(-.45,.95,0,.45,.3,.48)],
    'Bối cảnh':[(0,.08,0,2.6,.16,1.6),(0,1.25,-.7,2.6,2.3,.18),(0,2.5,-.55,2.8,.3,.9),(-.7,.85,-.55,.55,1.5,.1),(.65,1.45,-.55,.7,.7,.1),(1.05,.75,-.2,.18,1.5,.18),(-1.05,2.0,-.3,.24,.24,.24),(0,2.05,-.5,1.2,.32,.08),(0,.75,.1,.8,.9,.6),(0,.25,.75,2.6,.5,.15)],
    }
    tpl=T.get(cat,[(0,.75,0,.9,1.1,.6),(-.55,.45,0,.35,.7,.4),(.55,.45,0,.35,.7,.4),(0,1.5,0,.7,.35,.5),(0,.18,0,1.2,.2,.8),(.35,1.05,.3,.3,.3,.2)])
    kinds={'Nhân vật':['rounded_box','sphere','capsule','capsule','capsule','capsule','sphere','sphere','rounded_box','torus'],
    'Phương tiện':['rounded_box','torus','torus','rounded_box','cylinder','rounded_box','rounded_box','sphere','cylinder','rounded_box'],
    'Bối cảnh':['rounded_box']*10}
    base={'Nhân vật':['than','dau','tay-trai','tay-phai','chan-trai','chan-phai','mat-trai','mat-phai','toc/mu','khan/phu-kien'],
    'Phương tiện':['than-xe','banh-truoc','banh-sau','yen','tay-lai','guong-trai','guong-phai','den','ong-po','cop'],
    'Bối cảnh':['nen-dat','tuong/nen','mai','cua','cua-so','cay/cot','den','bien','vat-the-chinh','lop-truoc']}.get(cat,[f'phan-{i+1}' for i in range(n)])
    out=[]; j=lambda i,k,a: round(rnd(aid,i*13+k,-a,a),3) if aid!='NV-001' else 0
    for i,name in enumerate(base[:n]):
        x,y,z,w,h,dep=tpl[i%len(tpl)]
        sc=1+rnd(aid,i*17,-0.12,0.12) if aid!='NV-001' else 1
        out.append({"name":name,"shape":kinds.get(cat,['rounded_box','cylinder','sphere','cone','capsule','torus'])[i%6],
          "pos":[round(x+j(i,1,.06),3),round(y+j(i,2,.05),3),round(z+j(i,3,.05),3)],
          "size":[round(w*sc,3),round(h*sc,3),round(dep,3)],
          "rot_deg":[0,round(rnd(aid,i*7+20,-18,18),1) if aid!='NV-001' else 0,0],
          "color":(["#F5C518","#FFD9B3","#F5C518","#F5C518","#374151","#374151","#111827","#111827","#0E7C7B","#0E7C7B"][i] if aid=="NV-001" else pal[i%len(pal)]),"material":["matte","glossy","fabric","metal","wood","glass"][seed(aid+str(i))%6],
          "corner_radius":round(rnd(aid,i*9+30,0.04,0.14),3)})
    return pal,out
def rig(aid,cat):
    bones=['root','hips','spine','chest','neck','head','shoulder.L','elbow.L','wrist.L','shoulder.R','elbow.R','wrist.R','hip.L','knee.L','ankle.L','hip.R','knee.R','ankle.R','jaw','brow.L','brow.R','lid.L','lid.R'] if cat in('Nhân vật','Chuyển động cơ thể','Biểu cảm','Khẩu hình') else ['root','body','wheel.F','wheel.R','steer','suspension.F','suspension.R','mirror.L','mirror.R','seat'] if 'Phương tiện' in cat or 'phương tiện' in cat else ['root','main','detail.1','detail.2','pivot']
    return {"bones":[{"name":b,"parent":bones[max(0,i-1)] if i else None,"rest_rot_deg":[0,0,0]} for i,b in enumerate(bones)],
            "ik_chains":[["shoulder.L","elbow.L","wrist.L"],["shoulder.R","elbow.R","wrist.R"],["hip.L","knee.L","ankle.L"],["hip.R","knee.R","ankle.R"]] if len(bones)>10 else [],
            "anti_foot_slide":True,"collision_capsule_radius":0.32}
def keyframes(aid,cat):
    dur=round(rnd(aid,99,0.6,2.4),2); frames=[]
    for k in range(6):
        t=round(dur*k/5,3); ph=k/5*math.pi*2
        frames.append({"t":t,"root_pos":[round(math.sin(ph)*rnd(aid,k,0.05,0.5),3),round(abs(math.sin(ph/2))*rnd(aid,k+20,0.02,0.35),3),0],
          "root_rot_deg":[round(math.sin(ph)*8,2),round(math.cos(ph)*14,2),round(math.sin(ph*2)*5,2)],
          "joint_rot_deg":{"spine":round(math.sin(ph)*10,2),"head":round(math.cos(ph)*12,2),"shoulder.L":round(math.sin(ph+1)*35,2),"shoulder.R":round(math.sin(ph-1)*35,2),"hip.L":round(math.sin(ph)*28,2),"hip.R":round(math.sin(ph+math.pi)*28,2),"jaw":round(abs(math.sin(ph*2))*18,2)},
          "ease":"easeInOutSine","squash":round(1+math.sin(ph*2)*0.06,3)})
    return {"duration_s":dur,"fps":30,"loop":cat in('Chuyển động cơ thể','Chuyển động phương tiện','Thời tiết/môi trường'),"keyframes":frames}
def synth(aid,cat):
    if cat=='SFX': return {"type":"sfx","wave":["sine","triangle","noise","fm"][seed(aid)%4],"freq_hz":[round(rnd(aid,1,180,2400)),round(rnd(aid,2,120,1800))],"dur_s":round(rnd(aid,3,0.35,1.8),2),"envelope":[0.01,0.08,0.25,0.4],"sample_rate":48000}
    if 'Nhạc' in cat:
        scale=[0,2,4,7,9]; root=[261.63,293.66,329.63,349.23,392.0][seed(aid)%5]
        notes=[round(root*2**(scale[seed(aid+str(i))%5]/12+(i//8)),2) for i in range(16)]
        return {"type":"music","bpm":int(rnd(aid,1,92,132)),"key_hz":root,"melody_hz":notes,"chords":[[0,4,7],[5,9,12],[7,11,14],[4,7,11]],"instruments":["marimba","pluck-bass","soft-kick","shaker"],"dur_s":16 if cat=='Nhạc nền' else 3}
    if cat=='Giọng TTS': return {"type":"voice","engine":"VieNeu-TTS v3turbo","license":"Apache-2.0","credit":"Giọng đọc: VieNeu-TTS (Phạm Nguyễn Ngọc Bảo), Apache-2.0","pitch_shift_semitones":round(rnd(aid,1,-3,3),2),"rate":round(rnd(aid,2,0.92,1.08),3),"emotion":["vui","ngac-nhien","go-roi","am-ap"][seed(aid)%4]}
    return None
def make(row,extra=None):
    aid,cat,name,desc=row['ID'],row['Loại'],row['Tên tài sản'],row['Mô tả cụ thể']
    n={'Nhân vật':10,'Phương tiện':10,'Bối cảnh':10,'Đạo cụ':6,'Mũ/trang phục/phụ kiện':6}.get(cat,5)
    pal,ps=parts(aid,cat,n)
    d={"id":aid,"category":cat,"name":name,"description":desc,"episode":row.get('Tập sử dụng','CHUNG'),
       "style":"Stylized Blocky 3D bo góc, màu tươi sáng, ánh sáng điện ảnh","palette":pal,"parts":ps,
       "rig":rig(aid,cat),"animation":keyframes(aid,cat),
       "camera":{"fov_deg":int(rnd(aid,50,38,62)),"shot":["toan","trung","can","tracking","orbit","pov"][seed(aid)%6],"aspect":["9:16","16:9"]},
       "lighting":{"key":"warm 3200-4500K","fill_ratio":round(rnd(aid,60,0.25,0.6),2),"rim":True},
       "synth":synth(aid,cat),"source":row.get('Nguồn','Tạo mới code CPU'),"license":row.get('Giấy phép','Tự tạo nội bộ dự án'),
       "reuse":"loader.py render(asset) / Three.js: dung parts+rig+animation; PIL engine: ve rounded shapes theo pos/size/color"}
    if extra: d.update(extra)
    return d
# --- expansion 891 ---
THEMES=['mũ xe phép thuật','tiệm thuê xe','phượt đèo','săn mây','biển đảo','du hành thời gian','vũ trụ','ẩm thực dọc đường','cắm trại','du lịch kỳ ảo','phố cổ Hà Nội','làng quê','chợ đêm','trạm sạc','bến phà','ga tàu','sân bay nhỏ','trường học','bệnh viện vui','sân bóng']
def expansion():
    spec=[('NV','Nhân vật',36,['khách','thợ','bác','cô','chú','bé','ông','bà'],['mê bản đồ','sợ mưa','thích chụp ảnh','hay quên chìa','mê trà đá','thích hát','sợ độ cao','mê sửa xe']),
    ('BC','Bối cảnh',50,['góc phố','sân','quán','trạm','bến','chợ','cầu','đồi','bãi','ngõ'],['sáng sớm','hoàng hôn','sau mưa','đêm đèn','mùa hoa','giờ cao điểm','yên tĩnh','lễ hội']),
    ('PT','Phương tiện',40,['xe tay ga','xe số','xe điện','xe ba bánh','xe đạp','thuyền máy','xe kéo','xe giao hàng'],['vàng kem','xanh ngọc','đỏ gạch','trắng sữa','tím nhạt','cam','xanh lá','hồng phấn']),
    ('MU','Mũ/trang phục/phụ kiện',50,['mũ bảo hiểm','mũ lưỡi trai','khăn','áo mưa','găng tay','kính','ba lô','áo khoác'],['xe vàng mini','sọc cầu vồng','chấm bi','họa tiết mây','phát sáng','chống mưa','gắn gương','gắn chuông']),
    ('DC','Đạo cụ',240,['chìa khóa','bản đồ','bình xăng','lốp dự phòng','bơm xe','hộp đồ nghề','vé xe','biển số','gương','đèn pin','ô','bình nước','hộp cơm','máy ảnh','loa','cờ','bóng','dây thừng','thang','ghế xếp'],['phát sáng','tự gấp','biết nói','chống nước','mini','khổng lồ','trong suốt','có bánh xe','gắn nam châm','đổi màu']),
    ('CD','Chuyển động cơ thể',110,['nhảy','xoay','vẫy tay','cúi','nghiêng','chạy','trượt','ôm','chỉ đường','gãi đầu'],['vui nhộn','ngạc nhiên','vội vàng','thong thả','hài hước','tự hào','lo lắng','phấn khích']),
    ('BCAM','Biểu cảm',30,['cười','ngạc nhiên','lo','tự hào','ngượng','quyết tâm'],['mắt sáng','mày nhướng','má hồng','miệng há','nháy mắt']),
    ('KH','Khẩu hình',10,['âm A','âm E','âm I','âm O','âm U','âm M','âm B','âm P','âm S','cười nói'],['rõ','nhẹ','vui']),
    ('CDPT','Chuyển động phương tiện',40,['tăng tốc','phanh','ôm cua','nhún','quay đầu','leo dốc','xuống dốc','tránh ổ gà'],['mượt','hài','gấp','thong thả','bất ngờ']),
    ('CAM','Camera',30,['tracking','orbit','dolly','crane','POV lái xe','cận mặt'],['9:16','16:9','góc thấp','góc cao','qua vai']),
    ('AS','Ánh sáng',15,['nắng sớm','hoàng hôn','đèn phố','trăng','sân khấu'],['ấm','lạnh','mềm']),
    ('TT','Thời tiết/môi trường',20,['mưa rào','sương','gió','nắng gắt','mây thấp'],['nhẹ','vừa','hài hước','kỳ ảo']),
    ('VFX','VFX',75,['tia sáng','bong bóng','khói sao','vòng xoáy','cánh hoa','tuyết giấy','đom đóm','sóng âm','cầu vồng','tia chớp mini'],['kích hoạt luật','chốt hài','chuyển cảnh','gỡ rối','mở màn']),
    ('SFX','SFX',100,['chuông','còi','bơm','lốp','gió','mưa','bước chân','cửa','động cơ','phép thuật'],['mở màn','kích hoạt','leo thang','chốt hài','chuyển cảnh']),
    ('NHAC','Nhạc nền',30,['vui nhộn','hành trình','gỡ rối','ấm áp','kỳ ảo','chợ đêm'],['marimba','ukulele','piano nhẹ','sáo','trống tay']),
    ('NCH','Nhạc chuyển',15,['mở tập','chuyển cảnh','kết tập','twist','gỡ rối'],['ngắn','vui','bất ngờ'])]
    rows=[]; starts={'NV':75,'BC':101,'PT':81,'MU':101,'DC':351,'CD':151,'BCAM':61,'KH':21,'CDPT':81,'CAM':61,'AS':31,'TT':41,'VFX':151,'SFX':201,'NHAC':61,'NCH':31}
    total=0
    for pre,cat,count,first,second in spec:
        for i in range(count):
            a=first[i%len(first)]; b=second[(i//len(first))%len(second)]; th=THEMES[(i+seed(pre))%len(THEMES)]
            name=f"{a.capitalize()} {b} — {th} (mở rộng {i+1})"
            rows.append({'ID':f"{pre}-{starts[pre]+i:03d}",'Loại':cat,'Tên tài sản':name,
              'Mô tả cụ thể':f"Tài sản mở rộng cho tập tương lai chủ đề {th}: {a} {b}, phong cách Blocky 3D bo góc, dùng lại được nhiều tập, không trùng 1.609 gốc",
              'Tập sử dụng':'CHUNG','Cảnh/giai đoạn':th,'Dùng chung/riêng':'Chung','Ưu tiên':'Mở rộng 2500',
              'Nguồn':'Tạo mới code CPU 31/12/2026','Giấy phép':'Tự tạo nội bộ dự án','Phiên bản':'v1'})
        total+=count
    assert total==891,total
    return rows
def write_wav(path,s):
    sr=22050; dur=s.get('dur_s',1) if s['type']=='sfx' else min(s.get('dur_s',3),4)
    frames=[]
    if s['type']=='sfx':
        f0,f1=s['freq_hz']
        for i in range(int(sr*dur)):
            t=i/sr; f=f0+(f1-f0)*t/dur; env=math.sin(math.pi*t/dur)**2
            v=math.sin(2*math.pi*f*t)*env*0.55
            if s['wave']=='noise': v=((seed(path+str(i//37))%2000)/1000-1)*env*0.35
            frames.append(int(max(-1,min(1,v))*32767))
    else:
        notes=s['melody_hz']; step=dur/len(notes)
        for i in range(int(sr*dur)):
            t=i/sr; f=notes[min(len(notes)-1,int(t/step))]; env=0.7
            v=(math.sin(2*math.pi*f*t)+0.4*math.sin(4*math.pi*f*t))*env*0.35
            frames.append(int(max(-1,min(1,v))*32767))
    os.makedirs(os.path.dirname(path),exist_ok=True)
    with wave.open(path,'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes(struct.pack('<%dh'%len(frames),*frames))
def main():
    rows=list(csv.DictReader(open(os.path.join(ROOT,'asset-matrix.csv'),encoding='utf-8-sig')))
    assert len(rows)==1609
    rows+=expansion(); assert len(rows)==2500 and len({r['ID'] for r in rows})==2500
    # existing binaries map
    import glob
    exist={}
    for pat in ['assets/sfx/SFX-*.wav','assets/nhac/NHAC-*.wav','assets/nhac-chuyen/NCH-*.wav','assets/vfx/VFX-*.png']:
        for f in glob.glob(os.path.join(ROOT,pat)):
            exist[os.path.basename(f).split('_')[0]]=os.path.relpath(f,ROOT)
    out=[]
    for r in rows:
        extra={}
        if r['ID'] in exist: extra['binary_file']=exist[r['ID']]
        if r['Loại']=='VFX' and r['ID'] in exist:
            extra['binary_files']=[exist[r['ID']],exist[r['ID']].replace('.png','.webm'),exist[r['ID']].replace('.png','.json')]
        d=make(r,extra)
        # expansion audio: real wav
        if int(r['ID'].split('-')[1])> {'SFX':200,'NHAC':60,'NCH':30}.get(r['ID'].split('-')[0],9999) and d['synth']:
            rel=f"assets/kho-audio/{r['ID']}.wav"; write_wav(os.path.join(ROOT,rel),d['synth']); d['binary_file']=rel
        rel=f"assets/kho/{CATDIR[r['Loại']]}/{r['ID']}.json"
        p=os.path.join(ROOT,rel); os.makedirs(os.path.dirname(p),exist_ok=True)
        txt=json.dumps(d,ensure_ascii=False,indent=1,sort_keys=True)
        if not os.path.exists(p) or open(p,encoding='utf-8').read()!=txt:
            open(p,'w',encoding='utf-8').write(txt)
        r2=dict(r); r2['Đường dẫn dự kiến']=rel; out.append(r2)
    with open(os.path.join(ROOT,'asset-matrix-2500.csv'),'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0].keys()));w.writeheader();w.writerows(out)
    print('generated',len(out))
if __name__=='__main__': main()
