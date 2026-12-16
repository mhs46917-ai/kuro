import numpy as np, os, json, sys, zipfile, argparse
from PIL import Image
from scipy import ndimage as ndi
# 使い方 (ローカルPCで実行):
#   pip install pillow numpy scipy
#   python make_line_stamps.py --src 画像フォルダ(1.webp〜5.webp) --out 出力フォルダ --scale 0.7
ap=argparse.ArgumentParser()
ap.add_argument('--src',required=True); ap.add_argument('--out',required=True)
ap.add_argument('--scale',type=float,default=0.7)
A=ap.parse_args()
D=A.src.rstrip('/\\')+os.sep
SCALE=A.scale
OUT=A.out.rstrip('/\\')+f'/line_stamp_{int(round(SCALE*100))}'
names={1:"しゅっぱん ちゅうもん うりきれた とりおきした にゅうきん はらったよ ふりこんだ おまけします はこにつめた",
2:"テープはった ふうしたよ あてなこれ とうかんした はっそうずみ もちこんだ コンビニから ついせきみて ばんごうこれ",
3:"けんさくして みられるよ いまどこ どのへん よていどおり 3日くらい あさってには らいしゅうに まだかかる",
4:"よていずれた たてこんでる ざいこぎれ いまつめてる そろえてる てわたしでも ちかくまで えきでいい どこでわたす",
5:"なかみみて おもったより ひょうかした よいとりひき こんぽう中 なまえこれで ゆうびんから ずれそう おとりひき"}
DELETE=set("てわたしでも どのへん あてなこれ コンビニから えきでいい".split())
TEXTLESS="はこにつめた テープはった ふうしたよ もちこんだ たてこんでる そろえてる ちかくまで なかみみて おとりひき".split()  # てわたしでも is deleted
MAIN="いまつめてる"
BG=np.array([218,238,222.])
CW,CH=370,320

def process_sheet(s):
    im=np.asarray(Image.open(D+f'{s}.webp').convert('RGB')).astype(float)
    bg=np.median(im[:8].reshape(-1,3),axis=0)  # sheet bg color
    d=np.sqrt(((im-bg)**2).sum(2))
    core=(d<12)|(((im[...,1]-im[...,0])>=5)&(d<45))
    # alpha ramp only near bg core
    near=ndi.binary_dilation(core,iterations=2)
    a=np.clip((d-8)/(40-8),0,1)
    alpha=np.where(core,0.0,np.where(near,a,1.0))
    # decontaminate
    aa=np.maximum(alpha,1e-3)[...,None]
    F=np.where(alpha[...,None]<1,(im-(1-alpha[...,None])*bg)/aa,im)
    F=np.clip(F,0,255)
    fg=d>14
    lab,n=ndi.label(fg)
    objs=ndi.find_objects(lab)
    H=im.shape[0]/3
    cells={}
    for i,o in enumerate(objs):
        sl=(lab[o]==i+1)
        area=sl.sum()
        if area<8: continue
        cy=(o[0].start+o[0].stop)/2; cx=(o[1].start+o[1].stop)/2
        r=int(cy//H); c=int(cx//H)
        cells.setdefault((r,c),[]).append((i+1,o[0].start,o[0].stop,o[1].start,o[1].stop,area))
    res={}
    nm=names[s].split()
    for (r,c),comps in cells.items():
        name=nm[r*3+c]
        big=[k for k in comps if (k[2]-k[1])>=70]
        mb=max(k[2] for k in big)
        text=[k for k in comps if k[1]>=mb-3 and (k[2]-k[1])<=56]
        ch=[k for k in comps if k not in text]
        chm=np.isin(lab,[k[0] for k in ch])
        txm=np.isin(lab,[k[0] for k in text])
        # include soft fringe near comps
        chz=ndi.binary_dilation(chm,iterations=4)
        txz=ndi.binary_dilation(txm,iterations=4)&~ndi.binary_dilation(chm,iterations=1)
        # white outline around text so it stays readable on dark backgrounds
        at=alpha*txz
        st=ndi.gaussian_filter(ndi.binary_dilation(at>0.3,structure=ndi.generate_binary_structure(2,1),iterations=4).astype(float),0.9)
        st=np.where(txz|ndi.binary_dilation(txz,iterations=5),st,0)
        # keep stroke clear of character pixels
        st=st*(~chm)
        a2=np.maximum(alpha*txz,st)
        Ft=np.where(txz[...,None],F*alpha[...,None]/np.maximum(a2,1e-3)[...,None]+255*(1-alpha[...,None]/np.maximum(a2,1e-3)[...,None]),F)
        Ft=np.clip(Ft,0,255)
        F2=np.where((txz|(st>0))[...,None],Ft,F); alpha2=np.where((txz|(st>0)),a2,alpha)
        txz=txz|(st>0)
        res[name]=dict(F=F2,alpha=alpha2,chz=chz,txz=txz,hastext=len(text)>0,ntext=len(text),cell=(r,c))
    return res

def render(F,alpha,mask,scale,cw=CW,ch=CH,ref=None):
    a=alpha*mask
    ys,xs=np.where(a>0.02)
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    rgba=np.dstack([F,a*255])[y0:y1,x0:x1].astype(np.uint8)
    im=Image.fromarray(rgba,'RGBA')
    w,h=im.size
    if ref is not None:
        ra=alpha*ref; ys2,xs2=np.where(ra>0.02)
        rw,rh=xs2.max()+1-xs2.min(),ys2.max()+1-ys2.min()
        sc=min(cw/rw,ch/rh)*scale
    else:
        sc=min(cw/w,ch/h)*scale
    nw,nh=max(1,round(w*sc)),max(1,round(h*sc))
    # premultiplied resize to avoid fringes
    arr=np.asarray(im).astype(float)
    pm=arr.copy(); pm[...,:3]*=arr[...,3:]/255
    pim=[Image.fromarray(pm[...,k].astype(np.float32),'F').resize((nw,nh),Image.LANCZOS) for k in range(4)]
    p=np.dstack([np.asarray(x) for x in pim])
    al=np.clip(p[...,3],0,255)
    rgb=np.where(al[...,None]>0.5,p[...,:3]/np.maximum(al[...,None],1)*255,0)
    rgb=np.clip(rgb,0,255)
    out=np.dstack([rgb,al]).astype(np.uint8)
    canvas=Image.new('RGBA',(cw,ch),(0,0,0,0))
    canvas.paste(Image.fromarray(out,'RGBA'),((cw-nw)//2,(ch-nh)//2))
    return canvas

allres={}
for s in range(1,6):
    for k,v in process_sheet(s).items(): allres[k]=v
print(len(allres),'stickers found')
for k,v in allres.items(): print(k,v['cell'],'ntext',v['ntext'])

keep=[k for k in allres if k not in DELETE]
assert len(keep)==40,len(keep)
# order: with text (original order) then text-less (original order)
order_all=[]
for s in range(1,6):
    for n in names[s].split(): order_all.append(n)
tl=[n for n in order_all if n in keep and n in TEXTLESS]
wt=[n for n in order_all if n in keep and n not in TEXTLESS]
seq=wt+tl
print(len(wt),'with text',len(tl),'textless')
import shutil
shutil.rmtree(OUT,ignore_errors=True)
os.makedirs(OUT+'/zip_contents'); 
rows=[]
for i,n in enumerate(seq,1):
    v=allres[n]
    textless=n in TEXTLESS
    mask=v['chz'] if textless else (v['chz']|v['txz'])
    img=render(v['F'],v['alpha'],mask,SCALE,ref=(v['chz']|v['txz']) if textless else None)
    fn=f'{i:02d}.png'
    img.save(f'{OUT}/zip_contents/{fn}',optimize=True)
    rows.append((fn,n,'テキストなし' if textless else 'テキストあり'))
v=allres[MAIN]
render(v['F'],v['alpha'],v['chz']|v['txz'],SCALE,240,240).save(OUT+'/zip_contents/main.png',optimize=True)
render(v['F'],v['alpha'],v['chz'],SCALE,96,74,ref=v['chz']|v['txz']).save(OUT+'/zip_contents/tab.png',optimize=True)
with open(OUT+'/ファイル一覧.txt','w') as f:
    for r in rows: f.write(f'{r[0]}\t{r[1]}\t{r[2]}\n')
    f.write('main.png\tいまつめてる(テキストあり) 240x240\ntab.png\tいまつめてる(テキストなし) 96x74\n')
zn=f'{OUT}/line_stamp_{int(SCALE*100)}.zip'
with zipfile.ZipFile(zn,'w',zipfile.ZIP_DEFLATED) as z:
    for fn in sorted(os.listdir(OUT+'/zip_contents')): z.write(f'{OUT}/zip_contents/{fn}',fn)
# contact sheet on checker-ish colored bg
cols=8; rws=5
for bgname,bgc in [('pink',(255,214,230)),('dark',(40,40,50))]:
    sheet=Image.new('RGB',(cols*CW//2,rws*CH//2+0),bgc)
    for i,(fn,n,t) in enumerate(rows):
        im=Image.open(f'{OUT}/zip_contents/{fn}').resize((CW//2,CH//2),Image.LANCZOS)
        sheet.paste(im,((i%cols)*CW//2,(i//cols)*CH//2),im)
    sheet.save(f'{OUT}/preview_{bgname}.png')
print('done',zn)
