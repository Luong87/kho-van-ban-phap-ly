#!/usr/bin/env python3
"""Trich ban chu tu pdf/ ra ban_chu/<ma>.md. Lop chu co san dung pdftotext; trang scan dung tesseract (vie).
Dung: trich_chu.py MA [--ocr] [--dpi 200] [--tu N --den M]   (cache trang o /tmp/ocr/<ma>/)
OCR lai mot so trang, giu nguyen cac trang khac: trich_chu.py MA --thay-trang 83,84 --psm 4 --dpi 300
  (bang ke khung: psm 6 hay mat chu, dung psm 4; trang anh trong tep co lop chu cung dung cach nay)"""
import sys,os,re,glob,subprocess,argparse
from concurrent.futures import ThreadPoolExecutor
ap=argparse.ArgumentParser();ap.add_argument('ma');ap.add_argument('--ocr',action='store_true')
ap.add_argument('--dpi',type=int,default=200);ap.add_argument('--tu',type=int,default=1);ap.add_argument('--den',type=int,default=0)
ap.add_argument('--psm',default='6');ap.add_argument('--gioi-han',type=int,default=0,help='so trang OCR toi da moi lan chay')
ap.add_argument('--thay-trang',default='',help='chi OCR lai cac trang nay va thay vao ban_chu/<ma>.md da co')
ap.add_argument('--ghi-de',action='store_true',help='cho phep ghi de trang da sua tay')
a=ap.parse_args()
f=glob.glob(f'pdf/{a.ma}_*.pdf')[0]
# trang da sua tay theo anh PDF hoac trich lai bang trich_trang_xoay.py: khong ghi de, tru khi them --ghi-de
DAU=('<!-- đã sửa theo ảnh PDF','<!-- trích lại từ lớp chữ PDF')
if os.path.exists(f'ban_chu/{a.ma}.md') and not a.ghi_de:
    ps=re.split(r'\n<!-- trang (\d+)(?: OCR)? -->\n',open(f'ban_chu/{a.ma}.md',encoding='utf-8').read())
    tay=[int(ps[k]) for k in range(1,len(ps),2) if any(d in ps[k+1] for d in DAU)]
    dung=[p for p in tay if not a.thay_trang or str(p) in a.thay_trang.split(',')]
    if dung: sys.exit(f'{a.ma}: trang {dung} da sua tay theo anh PDF; dung --thay-trang cho trang khac, hoac --ghi-de neu chac chan')
n=int(subprocess.run(['pdfinfo',f],capture_output=True,text=True).stdout.split('Pages:')[1].split()[0])
cache=f'/tmp/ocr/{a.ma}'+(f'_psm{a.psm}_{a.dpi}' if a.thay_trang else '');os.makedirs(cache,exist_ok=True)
def lam_sach(t):
    t=re.sub(r'[ \t]+\n','\n',t).replace('\f','')
    t=re.sub(r'(?m)^(Chương [IVXLC0-9]+.*)$',r'## \1',t)
    return re.sub(r'(?m)^(Điều \d+[a-z]?\..*)$',r'### \1',t).strip()
def trang(p):
    c=f'{cache}/{p}.txt'
    if os.path.exists(c): return open(c,encoding='utf-8').read()
    if not a.ocr:
        t=subprocess.run(['pdftotext','-f',str(p),'-l',str(p),f,'-'],capture_output=True,text=True).stdout
        return t
    img=f'{cache}/p{p}'
    subprocess.run(['pdftoppm','-r',str(a.dpi),'-f',str(p),'-l',str(p),'-gray','-png','-singlefile',f,img],check=True)
    t=subprocess.run(['tesseract',img+'.png','-','-l','vie','--psm',a.psm],capture_output=True,text=True).stdout
    os.remove(img+'.png'); open(c,'w',encoding='utf-8').write(t); return t
if a.thay_trang:
    a.ocr=True; ps=[int(x) for x in a.thay_trang.split(',')]
    md=f'ban_chu/{a.ma}.md'; s=open(md,encoding='utf-8').read()
    with ThreadPoolExecutor(2) as ex: kq=dict(zip(ps,ex.map(trang,ps)))
    for p in ps:
        moi=f'<!-- trang {p} OCR -->\n'+lam_sach(kq[p])+'\n'
        s,k=re.subn(rf'<!-- trang {p}(?: OCR)? -->\n.*?(?=\n<!-- trang {p+1}(?: OCR)? -->|\Z)',lambda _:moi,s,count=1,flags=re.S)
        assert k==1,f'khong thay trang {p}'
    open(md,'w',encoding='utf-8',newline='\n').write(s); print(a.ma,'thay',len(ps),'trang'); sys.exit(0)
den=a.den or n
ps=list(range(a.tu,den+1))
if a.ocr and a.gioi_han:
    ps=[p for p in ps if not os.path.exists(f'{cache}/{p}.txt')][:a.gioi_han]
with ThreadPoolExecutor(2 if a.ocr else 4) as ex: kq=dict(zip(ps,ex.map(trang,ps)))
if a.ocr:
    con=[p for p in range(1,n+1) if not os.path.exists(f'{cache}/{p}.txt')]
    print(a.ma,'OCR xong',n-len(con),'/',n,'trang'); 
    if con: sys.exit(0)
    kq={p:open(f'{cache}/{p}.txt',encoding='utf-8').read() for p in range(1,n+1)}
out=[f'<!-- Ban chu {a.ma} trich tu {os.path.basename(f)} ({n} trang). Nguon chinh thuc la PDF; ban chu chua doi chieu. -->']
for p in range(1,n+1):
    t=kq[p] if p in kq else trang(p)
    out.append(f'\n<!-- trang {p}{" OCR" if a.ocr else ""} -->\n'+lam_sach(t)+'\n')
os.makedirs('ban_chu',exist_ok=True)
open(f'ban_chu/{a.ma}.md','w',encoding='utf-8',newline='\n').write('\n'.join(out))
print(a.ma,'ghi ban_chu',n,'trang',sum(len(v) for v in kq.values()),'ky tu')
