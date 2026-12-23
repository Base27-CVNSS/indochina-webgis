import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).parent))
import ext as E,json,random,re,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as ndi
E.C.setup(); pics=E.AM.G['pics']; g=random.Random('pts'); ids=g.sample(sorted(E.M),130); a=E.C.printed(); key={'p':[],'r':[]}; tiles={'p':[],'r':[]}
for kind,todo in(('p',ids[:60]),('r',ids[60:])):
    for i in todo:
        if len(tiles[kind])==54: break
        it=a[i]['items'][0]; full=it['target']['source']['width']; im=Image.open(pics[i]).convert('RGB'); k=im.width/full; im=im.reduce(max(1,round(3*k))); k=im.width/full; rgb=np.asarray(im)
        P=np.array([p.split(',') for p in re.search(r'points="([^"]+)"',it['target']['selector']['value']).group(1).split()],float)*k; lo,hi=P.min(0)+25,P.max(0)-25
        br,_=E.OLD(rgb); so=E.soft(rgb)[0]; m=br if kind=='p' else so>.15
        w=np.zeros(m.shape,bool); w[int(lo[1]):int(hi[1]),int(lo[0]):int(hi[0])]=1; yx=np.argwhere(m&w)
        if len(yx)<20: key[kind].append((i,None)); continue
        y,x=yx[g.randrange(len(yx))]; t=im.crop((x-20,y-20,x+21,y+21)).resize((205,205),0); D=ImageDraw.Draw(t); D.rectangle((96,96,108,108),outline=(255,0,255)); n=len(tiles[kind]); D.text((3,3),str(n+1),fill=(255,0,0)); tiles[kind].append(t)
        key[kind].append((i,bool(ndi.binary_dilation(br,np.ones((3,3)))[y,x])))
json.dump(key,open(E.S/'key.json','w'))
for k,t in tiles.items():
    o=Image.new('RGB',(9*210,6*210),'white')
    for n,x in enumerate(t): o.paste(x,(n%9*210,n//9*210))
    o.save(E.S/f'pts-{k}.png'); print(k,len(t),'sheets with too few pixels',sum(v is None for _,v in key[k]))
