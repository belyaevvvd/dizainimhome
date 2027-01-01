"""Белая обложка подборки: вырезанные вещи и надпись (стиль yolo, Даниил 1.01.2027). Лимит Hugging Face не тратит.

Нужно: pip install rembg onnxruntime scipy pillow; node с playwright.
1. python3 tools/oblozhka/oblozhka.py vyrezat <адрес>
   Скачивает фото товаров в наличии, вырезает, кладёт в /tmp/oblozhka/<адрес>/. Открой list.jpg: слева фото, справа вырезка.
2. Плохая вырезка (чужие плашки, текст): python3 tools/oblozhka/oblozhka.py zanovo <адрес> <артикул> x0 y0 x1 y1
   Доли фото от 0 до 1, вырезает заново только этот кусок.
3. python3 tools/oblozhka/oblozhka.py sobrat <адрес> "Первая строка|Вторая строка" "артикул артикул" "артикул артикул"
   Верхний и нижний ряд, по 2-3 вещи. < или > перед артикулом ставит вещь вплотную к краю (если на фото она обрезана).
   Пишет static/img/podborki/<адрес>.webp и <адрес>-k.webp, строки cover и cover_alt в шапку подборки. Открой proverka.jpg."""
import sys,os,re,json,io,subprocess,urllib.request as u
from PIL import Image,ImageFilter,ImageDraw
K=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..');cmd,slug,*A=sys.argv[1:]
W=f'/tmp/oblozhka/{slug}';os.makedirs(W,exist_ok=True);MD=f'{K}/content/podborki/{slug}.md';T=open(MD).read()
PR=json.load(open(f'{K}/data/products.json'))['products'];Y=[y for y in re.findall(r'^- (YM\d+)',T,re.M) if y in PR and not PR[y].get('out')]
def rezat(im,y):
    import numpy as np;from scipy.ndimage import label;from rembg import remove,new_session
    global S;S=globals().get('S') or new_session('isnet-general-use');im=im.copy();im.thumbnail((1400,1400))
    a=np.array(remove(im,session=S));l,n=label(a[...,3]>110);z=np.bincount(l.ravel());z[0]=0
    k=np.array(Image.fromarray(((l==z.argmax())*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)))
    a[...,3]=np.where(k>0,a[...,3],0);o=Image.fromarray(a);b=o.getbbox();(o.crop(b) if b else o).save(f'{W}/{y}.png')
def spisok():
    L=Image.new('RGB',(5*300,-(-len(Y)//5)*230),'#8ab');D=ImageDraw.Draw(L)
    for i,y in enumerate(Y):
        for p,x,w in ((f'{W}/{y}.jpg',0,95),(f'{W}/{y}.png',100,195)):
            t=Image.open(p).convert('RGBA');t.thumbnail((w,205));L.paste(t,(i%5*300+x,i//5*230+20),t)
        D.text((i%5*300+4,i//5*230+4),y,fill='#000')
    L.save(f'{W}/list.jpg');print(f'{W}/list.jpg')
if cmd=='vyrezat':
    for y in Y:
        im=Image.open(io.BytesIO(u.urlopen(f"https://avatars.mds.yandex.net/get-mpic/{PR[y]['img']}/orig",timeout=40).read())).convert('RGB');im.save(f'{W}/{y}.jpg',quality=95);rezat(im,y)
    spisok()
elif cmd=='zanovo':
    y,*b=A;im=Image.open(f'{W}/{y}.jpg');rezat(im.crop(tuple(int(float(v)*s) for v,s in zip(b,im.size*2))),y);spisok()
elif cmd=='sobrat':
    t,*R=A;assert len(R)==2 and t.count('|')==1,'нужны надпись в две строки и два ряда'
    for r in R:
        v=re.sub('[<>]','',r).split();assert 2<=len(v)<=3,'в ряду 2-3 вещи'
        for y in v: assert y in Y,f'{y} нет в подборке или в наличии'
    json.dump({'title':t,'rows':R,'dir':W,'out':W},open(f'{W}/spec.json','w'));subprocess.run(['node',f'{K}/tools/oblozhka/verstka.js',f'{W}/spec.json'],check=True)
    O=f'{K}/static/img/podborki';os.makedirs(O,exist_ok=True);P=Image.new('RGB',(1000,620),'#bbb')
    for v,e,x in (('k','-k',0),('b','',500)):
        im=Image.open(f'{W}/{v}.png').convert('RGB');im.save(f'{O}/{slug}{e}.webp',quality=82,method=6);im.thumbnail((490,612));P.paste(im,(x+4,4))
    P.save(f'{W}/proverka.jpg');T=re.sub(r'^cover(_alt)?:.*\n','',T,flags=re.M)
    open(MD,'w').write(T.replace('\ndate:',f'\ncover: /img/podborki/{slug}\ncover_alt: Вещи из подборки на белом фоне, надпись «{t.replace("|"," ")}»\ndate:',1));print(f'{W}/proverka.jpg')
