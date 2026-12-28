# 적토마 그림에서 색만 바꾼 말 그림 만들기: python3 horse_recolor.py
# 안장(금색 테두리 안쪽)은 그대로 두고 몸통 붉은색만 바꾼다
import json,colorsys,numpy as np
from PIL import Image
from scipy import ndimage
A=np.array(Image.open('horse_atlas.png').convert('RGBA')).astype(float);F=json.load(open('horse.json'))['f']
rgb=A[...,:3]/255;mx=rgb.max(-1);mn=rgb.min(-1);l=(mx+mn)/2;s=np.where(mx-mn<1e-6,0,(mx-mn)/(1-np.abs(2*l-1)+1e-6))
r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
hue=np.degrees(np.arctan2(np.sqrt(3)*(g-b),2*r-g-b))%360
op=A[...,3]>20
gold=op&(hue>30)&(hue<70)&(s>.35)&(l>.25)
red=op&(s>.3)&((hue<25)|(hue>320))
dark=op&~red&~gold
keep=np.zeros(op.shape,bool)
for k,f in F.items():   # 프레임마다 금색 테두리 덩어리를 찾아 안장 영역으로 지킨다
    x,y,w,h=f[:4];sub=gold[y:y+h,x:x+w];lab,n=ndimage.label(ndimage.binary_dilation(sub,iterations=3))
    if not n:continue
    sizes=ndimage.sum(sub,lab,range(1,n+1));big=1+int(np.argmax(sizes))
    ys,xs=np.nonzero(lab==big);m=np.zeros_like(sub);m[max(0,ys.min()-6):ys.max()+7,max(0,xs.min()-6):xs.max()+7]=True
    keep[y:y+h,x:x+w]|=m
Y=.6*r+.3*g+.1*b
body=red&~keep
t=np.clip(Y/np.percentile(Y[body],97),0,1)
def ramp(c0,c1,t):
    c0=np.array([int(c0[i:i+2],16) for i in (1,3,5)]);c1=np.array([int(c1[i:i+2],16) for i in (1,3,5)])
    return c0+(c1-c0)*t[...,None]
P={'horse_white':('#7a8088','#f6f4ee','#8c9098','#e4e6ea'),   # 백마: 몸통 흰색, 갈기 밝은 회색
   'horse_grey': ('#34363c','#b4b8c0',None,None),             # 회색말
   'horse_bay':  ('#341c0c','#b47a44',None,None)}             # 일반 갈색말
for name,(c0,c1,m0,m1) in P.items():
    out=A.copy();out[...,:3][body]=ramp(c0,c1,t)[body]
    if m0:
        mane=dark&~keep&(s<.25);tm=np.clip(Y/ max(Y[mane].max(),1e-3),0,1)
        out[...,:3][mane]=ramp(m0,m1,np.clip(tm*1.8,0,1))[mane]
    Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save(name+'_atlas.png')
    json.dump(json.load(open('horse.json')),open(name+'.json','w'),separators=(',',':'))
print('ok',int(keep.sum()),int(body.sum()))
