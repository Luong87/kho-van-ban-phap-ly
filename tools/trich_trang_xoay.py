#!/usr/bin/env python3
"""Trich lai cac trang in xoay ngang (chu quay 90 do) tu LOP CHU cua PDF, khong qua OCR.
Dung: trich_trang_xoay.py VB-046 24,25,32-36          (in ra man hinh)
      trich_trang_xoay.py VB-046 24,25,32-36 --ghi    (thay vao ban_chu/VB-046.md)
Bang tu 12 cot tro len: moi cot ghi mot dong (ky hieu, ten cot), roi den cac dong co chu.
Tieu de nhieu tang noi bang dau hai cham hoac mui ten. Khoi ky tach ben trai, ben phai.
Bo qua ky tu an (chu trang, co duoi 4pt). Can: pip install pdfplumber pypdf"""
import sys,re,glob,io,logging
import pdfplumber,pypdf
logging.disable(50)
DAU='<!-- trích lại từ lớp chữ PDF, trang xoay ngang, 27/12/2026, lần 4'
def tep(m): return glob.glob(f'pdf/{m}_*.pdf')[0]
def xoay_trang(m,p):
    w=pypdf.PdfWriter(); w.add_page(pypdf.PdfReader(tep(m)).pages[p-1]); w.pages[0].rotate(90); b=io.BytesIO(); w.write(b); b.seek(0); return b
def ds(v):
    o=[]
    for x in v.split(','): a=x.split('-'); o+=range(int(a[0]),int(a[-1])+1)
    return o
def sach(s): return re.sub(r'\s+',' ',re.sub(r'\(cid:\d+\)','☐',s or '').replace('|','/')).strip().replace('m2 )','m2)').replace('(6) ,','(6),')
MA=re.compile(r'^[\[(]?\s*\d{1,2}(?:\.\d+)?[a-zđ]?\s*[\])]?(?:\s*=.*|\s*\*)?$|^[\[(]\d.*=.*$')
TRANG=lambda o:o.get('non_stroking_color') in ((1.0,),(1,),1,1.0,(1,1,1),(1.0,1.0,1.0),(0,0,0,0))
def loc(o): return o.get('object_type')!='char' or (o['upright'] and not TRANG(o))
def nhom(v,t=3):
    o=[]
    for x in sorted(v):
        if not o or x-o[-1][-1]>t: o.append([x])
        else: o[-1].append(x)
    return [sum(g)/len(g) for g in o]
def words(pg):
    W=[w for w in pg.extract_words(x_tolerance=1.5,y_tolerance=2,extra_attrs=['size']) if w['size']>=4]
    if not W: return W
    bo=[]
    for w in W:
        if re.fullmatch(r'\d{1,2}|th|\(\d\)',w['text']):
            C=[b for b in W if b is not w and b['size']*.8>w['size'] and -1<=w['x0']-b['x1']<=3.5 and b['top']-4<=w['top']<=b['bottom']-3]
            if C:
                b=min(C,key=lambda b:abs(b['top']-w['top'])); t=w['text']
                b['text']+=t if t=='th' or t[0]=='(' or re.search(r'(?:^|[(/])m$',b['text']) else f'({t})'; bo.append(id(w))
    return [w for w in W if id(w) not in bo]
def dong(W):
    L=[]
    for w in sorted(W,key=lambda w:((w['top']+w['bottom'])/2,w['x0'])):
        y=(w['top']+w['bottom'])/2
        if L and abs(L[-1][0]-y)<=3.5: L[-1][1].append(w); 
        else: L.append([y,[w]])
    for l in L: l[1].sort(key=lambda w:w['x0'])
    return L
def doan(ws,k=25):
    o=[[ws[0]]]
    for a,b in zip(ws,ws[1:]):
        if b['x0']-a['x1']>k: o.append([b])
        else: o[-1].append(b)
    return [(g[0]['x0'],sach(' '.join(w['text'] for w in g))) for g in o]
def chuo(up,b):
    c=up.crop((max(b[0],0),max(b[1],0),min(b[2],up.width),min(b[3],up.height)),strict=False); return sach(' '.join(s for _,ws in dong(words(c)) for s in [' '.join(w['text'] for w in ws)]))
def bang(t,up):
    cs=[c for c in t.cells if c[2]-c[0]>3 and c[3]-c[1]>3]
    X=nhom([c[0] for c in cs]+[c[2] for c in cs]); Y=nhom([c[1] for c in cs]+[c[3] for c in cs]); tx=[chuo(up,c) for c in cs]
    def phu(x,y):
        for i,c in enumerate(cs):
            if c[0]-1<=x<=c[2]+1 and c[1]-1<=y<=c[3]+1: return i
    def hang(y): return sorted({i for i,c in enumerate(cs) if c[1]<=y<=c[3]},key=lambda i:cs[i][0])
    HG=[hang((p+q)/2) for p,q in zip(Y,Y[1:])]
    lam_=[h for h in HG if len(h)>=3 and sum(bool(MA.match(tx[i])) for i in h if tx[i])>=.7*max(1,sum(bool(tx[i]) for i in h)) and sum(bool(tx[i]) for i in h)>=.5*len(h)]
    dai=max(HG,key=len); chon=max(lam_,key=len) if lam_ and len(max(lam_,key=len))>=.6*min(len(dai),max(sum(bool(tx[i]) for i in h) for h in HG)+0 or 1) else dai
    XC=[(cs[i][0]+cs[i][2])/2 for i in chon]
    G=[[phu(x,(p+q)/2) for x in XC] for p,q in zip(Y,Y[1:])]
    # bo cot trung
    co={i for r in G for i in r}
    for i,c in enumerate(cs):
        if tx[i] and i not in co:
            ry=[k for k,(p,q) in enumerate(zip(Y,Y[1:])) if c[1]<=(p+q)/2<=c[3]]; j=max(range(len(chon)),key=lambda j:min(c[2],cs[chon[j]][2])-max(c[0],cs[chon[j]][0])); e=G[ry[0]][j]
            if e is not None and tx[e]: tx[e]=(tx[i]+' '+tx[e]) if c[0]<cs[e][0] else (tx[e]+' '+tx[i])
            else:
                for k in ry: G[k][j]=i
    G=[r for i,r in enumerate(G) if i==0 or r!=G[i-1]]
    return G,tx
def xuat(G,tx,ghichu):
    n=len(G[0]); o=[]; T=lambda i:'' if i is None else tx[i]
    while G and n>3 and len(set(G[0]))<=2 and re.search(r'\[\d+',T(G[0][-1])):   # dong tong o tren tieu de
        o.append(': '.join(x for x in dict.fromkeys(T(i) for i in G[0]) if x)); G=G[1:]
    if not G: return '\n'.join(o)
    def lama(r):
        v=[T(i) for i in dict.fromkeys(r) if T(i)]; return len({i for i in r if T(i)})>=max(2,n*0.7) and sum(bool(MA.match(x)) for x in v)>=len(v)*0.7
    code=next((i for i,r in enumerate(G[:6]) if lama(r)),None)
    if code is not None: H,c,D=G[:code],G[code],G[code+1:]
    elif re.match(r'(?i)^(s ?t ?t|t ?t|số tt|chỉ tiêu|loại|tên|nội dung)',T(G[0][0])) or (len(G)>1 and re.match(r'(?i)^(s ?t ?t|t ?t)$',T(G[1][0]))):
        g0=0 if re.match(r'(?i)^(s ?t ?t|t ?t|số tt|chỉ tiêu|loại|tên|nội dung)',T(G[0][0])) else 1
        k=g0+1
        while k<len(G) and G[k][0]==G[g0][0]: k+=1
        H,c,D=G[:k],None,G[k:]
    else: H,c,D=[],None,G
    ten=[]
    for j in range(n):
        p=[]; [p.append(r[j]) for r in H if r[j] not in p]; ten.append([T(i) for i in p if T(i)])
    def oD(r): 
        v=[]; 
        for j,i in enumerate(r): v.append('' if (j and r[j-1]==i) else T(i))
        return v
    rows=[]; 
    for k,r in enumerate(D):
        v=oD(r)
        if k: v=['' if (D[k-1][j]==r[j] and r[j] is not None) else x for j,x in enumerate(v)]
        rows.append(v)
    while rows and not any(rows[-1]): rows.pop()
    lap=[j for j in range(1,n) if H and all(r[j]==r[j-1] for r in H) and (c is None or c[j]==c[j-1]) and not any(r[j] for r in rows)]
    if lap:
        kj=[j for j in range(n) if j not in lap]; n=len(kj); ten=[ten[j] for j in kj]; rows=[[r[j] for j in kj] for r in rows]; c=[c[j] for j in kj] if c else c
    mdr=lambda v:re.sub(r'\|  (?=\|)','| ',re.sub(r'\|  (?=\|)','| ','| '+' | '.join(v)+' |'))
    if n>=12 and H:
        o+=['Bảng ngang, ghi mỗi cột một dòng:','',mdr(['Ký hiệu','Tên cột']),'|---|---|']
        for j in range(n): o.append(mdr([T(c[j]) if c else '',' → '.join(ten[j])]))
        co=[j for j in range(n) if any(r[j] for r in rows)]
        if co:
            h=[(T(c[j]) if c and T(c[j]) else ' → '.join(ten[j]) or f'cột {j+1}') for j in co]
            o+=['','Các dòng của bảng:','',mdr(h),'|'+'---|'*len(co)]+[mdr([r[j] for j in co]) for r in rows if any(r)]
    else:
        if H: h=[': '.join(t) for t in ten]; rr=([[T(i) for i in c]] if c else [])+rows
        elif c: h=[T(i) for i in c]; rr=rows; ghichu.append('bảng tiếp từ trang trước')
        else: h=['']*n; rr=rows; ghichu.append('có bảng không in tên cột ở trang này')
        o+=['',mdr(h),'|'+'---|'*n]+[mdr(r) for r in rr]
    return '\n'.join(o)+'\n'
def lam(m,p):
    ghichu=[]
    with pdfplumber.open(tep(m)) as d0: dau=sach(d0.pages[p-1].filter(lambda o:o.get('object_type')!='char' or o['upright']).extract_text() or '')
    q=re.search(r'(?:(\d{1,3}) )?(CÔNG BÁO.*?-\d{4})(?: (\d{1,3}))?',dau); dau=q.group(2) if q else ''; so_trang=(q.group(1) or q.group(3) or '') if q else ''
    with pdfplumber.open(xoay_trang(m,p)) as d:
        pg=d.pages[0].dedupe_chars(tolerance=.5); up=pg.filter(loc)
        TB=[t for t in up.find_tables() if len(t.rows)>1 and max(sum(c is not None for c in r.cells) for r in t.rows)>1 and not re.search(r'Mẫu số:.*Phụ lục',chuo(up,t.bbox))]
        W=[w for w in words(up) if not any(t.bbox[0]-1<=(w['x0']+w['x1'])/2<=t.bbox[2]+1 and t.bbox[1]-1<=(w['top']+w['bottom'])/2<=t.bbox[3]+1 for t in TB)]
        L0=dong(W); so=[l for l in L0 if len(l[1])==1 and re.fullmatch(r'\d{1,3}',l[1][0]['text']) and int(l[1][0]['text']) in (p,p+1,p-1)]
        for l in so: L0.remove(l)
        # khoi mau so ben phai
        mau=None; q=0
        for k,(y,ws) in enumerate(L0):
            if mau is None:
                i0=next((i for i,w in enumerate(ws) if w['text'] in('Mẫu','Form') and w['x0']>pg.width*.55 and i+1<len(ws) and re.match(r'(?i)số|no',ws[i+1]['text'])),None)
                if i0 is None: continue
                g=ws[i0:]; mau=[y,[]]; xm=g[0]['x0']-52
            else: g=[w for w in ws if w['x0']>=xm]
            q+=1
            if q>7: break
            if g:
                t=sach(' '.join(w['text'] for w in g)); mau[1].append(t); L0[k][1][:]=[w for w in ws if w not in g]
                if q>1 and (t.endswith(')') or re.search(r'Bộ Tài chính|September 2021',t)): break
        L0=[l for l in L0 if l[1]]
        # khoi ky
        ph=[(mau[0]-6,'\n'.join(mau[1])+'\n')] if mau else []; i=0; giua=pg.width/2; ky=False; tr,ph_=[],[]
        def xa():
            if tr or ph_:
                ph.append((ykhoi,'\n'+('(Khối ký bên trái)\n'+'\n'.join(tr)+'\n\n' if tr else '')+('(Khối ký bên phải)\n'+'\n'.join(ph_)+'\n' if ph_ else '')))
        for k,(y,ws) in enumerate(L0):
            s=sach(' '.join(w['text'] for w in ws)); sau=[sach(' '.join(w['text'] for w in x[1])) for x in L0[k:k+3]]
            if not ky and (re.search(r'NHÂN VIÊN ĐẠI LÝ|NGƯỜI NỘP THUẾ hoặc|THỦ TRƯỞNG|CHỦ TỊCH HỘI ĐỒNG|ĐẠI DIỆN HỢP PHÁP|TM\. HỘI ĐỒNG',s) or (re.search(r'(?i)ngày[ .…]+tháng',s) and len(ws)<12 and any(re.search(r'NHÂN VIÊN|NGƯỜI NỘP|ĐẠI DIỆN|TRƯỞNG|CHỦ TỊCH|Người lập',x) for x in sau[1:]))): ky=True; ykhoi=y
            elif ky and len(doan(ws))==1 and (re.match(r'(?i)^(\d )?(ghi chú|\(\*\)|-|\* ?|trường hợp)',s) or (ws[0]['x0']<giua*.7 and ws[-1]['x1']>giua*1.35 and len(doan(ws))==1)): xa(); tr,ph_=[],[]; ky=False
            if ky:
                for x,t in doan(ws): (tr if x<giua*0.85 else ph_).append(t)
            else: ph.append((y,'   '.join(t for _,t in doan(ws,60))))
        if ky: xa()
        for t in TB: G,tx=bang(t,up); ph.append((t.bbox[1],'\n'+xuat(G,tx,ghichu)))
        ph.sort(key=lambda x:x[0])
        than='\n'.join(s for _,s in ph); than=re.sub(r'\.{12,}','..........',re.sub(r'…{4,}','..........',than)); than=re.sub(r'(?m)^_{5,}\n','',than); than=re.sub(r'\n{3,}','\n\n',than)
        n=so_trang
        g=DAU+''.join('; '+x for x in dict.fromkeys(ghichu))+' -->'
        return '\n'.join(x for x in (g,dau,n) if x)+'\n'+than
if __name__=='__main__':
    m=sys.argv[1]; K={p:lam(m,p).rstrip('\n') for p in ds(sys.argv[2])}
    if '--ghi' not in sys.argv:
        for p,t in K.items(): print(f'######## {m} trang {p}\n{t}\n')
        sys.exit()
    f=f'ban_chu/{m}.md'; t=open(f,encoding='utf-8').read()
    for p,x in K.items():
        t,n=re.subn(rf'(?ms)^(<!-- trang {p}(?: OCR)? -->\n).*?(?=^<!-- trang \d|\Z)',lambda q:q.group(1)+x+'\n\n',t); assert n==1,p
    open(f,'w',encoding='utf-8',newline='\n').write(t); print(m,len(K),'trang')
