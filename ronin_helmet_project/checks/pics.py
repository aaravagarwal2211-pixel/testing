"""Pictures: front/side/back, exploded, and every part on the bed.   python3 pics.py [out_folder]   (default checks/results)"""
from common import *
import ctypes,view; from scipy.ndimage import distance_transform_edt; from PIL import Image,ImageDraw,ImageFont; from view import render,cam
from concurrent.futures import ThreadPoolExecutor
P=load_parts(); out=sys.argv[1] if len(sys.argv)>1 else RESULTS; os.makedirs(out,exist_ok=True); font=view.font
base=lambda k:k.split('_')[0]
col=dict(Crown=(205,205,210),Side=(150,160,178),Rear=(178,184,166),Nape=(140,150,130),Jaw=(200,172,142),Brow=(218,198,152),Pod=(110,135,168),Tab=(110,135,168),Mount=(176,146,156),Link=(230,120,60),Servo=(90,150,200),Glasses=(110,180,120),Fan=(90,190,190),Rail=(88,88,94),Crank=(225,85,85),Push=(225,85,85),Strap=(120,190,120),Electronics=(225,190,70)); plain={**{k:(150,153,150) for k in col},'Jaw':(150,153,150),'Rail':(80,80,84),'Mount':(120,122,122),'Link':(120,122,122),'Crank':(120,122,122),'Push':(120,122,122)}
off=dict(Crown=(30,0,75),Side=(75,0,0),Rear=(0,-120,15),Nape=(0,-120,-50),Jaw=(0,135,-55),Brow=(0,135,20),Pod=(160,0,0),Tab=(160,0,-30),Mount=(22,85,80),Link=(118,0,0),Servo=(35,0,0),Glasses=(20,0,-50),Fan=(14,0,35),Rail=(205,0,0),Crank=(88,0,0),Push=(62,0,0),Strap=(40,-10,-75),Electronics=(45,0,-60)); L=[];E=[];N=[]
for k,(V,T,u,n) in P.items():
    b=base(k)
    if b in('Pin','Cable'): continue
    m=man(V,T).simplify(.03)
    for q,s,nm in [(m,-1 if k.endswith('Right') else 1,k)]+([(m.mirror([1,0,0]),-1,k+'_Right')] if k in('Link_Servo','Glasses_Guide','Rail','Crank_Cap','Push_Rod') else []):
        v,t=arr(q); o=np.array(off[b],float)*[s,1,1]; L.append((v,t,plain[b],b)); E.append((v+o,t,col[b])); N.append((nm,(v.min(0)+v.max(0))/2+o))
def title(im,t,s=26): ImageDraw.Draw(im).text((18,14),t,fill=(50,50,50),font=font(s)); return im
def assembled(a): return title(render([q[:3] for q in L if q[3] not in('Servo','Crank','Push','Glasses','Fan','Strap','Electronics')],a[0],a[1],(900,900),2.55,(0,22,20),ss=2),a[2])
def exploded(a):
    az,el,t,lab=a; W,H=1500,1130; s=2.05; c0=(0,18,18+(-12 if az<90 else 8)); im=title(render(E,az,el,(W,H),s,c0,ss=1),t,30); d=ImageDraw.Draw(im); R=cam(az,el); f=font(24); zb=np.full(W*H,-1e9,np.float32); nb=np.zeros(W*H*3,np.float32); cb=np.full(W*H,-1,np.int32); q=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    for i,(V,T,_) in enumerate(E): Q=(V-np.array(c0))@R.T*s; Q[:,0]+=W/2; Q[:,1]=H/2-Q[:,1]; Pf=np.ascontiguousarray(Q[T],np.float32); view.L.rast(q(Pf),q(np.ones_like(Pf)),q(np.full(len(T),i,np.int32)),ctypes.c_long(len(T)),W,H,q(zb),q(nb),q(cb))
    ids=cb.reshape(H,W)
    for i,(nm,_) in enumerate(N):
        if nm not in lab: continue
        dt=distance_transform_edt(ids==i); m=dt>=min(dt.max(),9)*.95; yy,xx=np.nonzero(m)
        if dt.max()<2: print('hidden',nm); continue
        k=np.argmin(np.hypot(xx-xx.mean(),yy-yy.mean())); x,y=float(xx[k]),float(yy[k]); x2,y2=x+lab[nm][1],y+lab[nm][2]; w=d.textlength(lab[nm][0],font=f); x0=x2-(w if lab[nm][1]<0 else 0); d.line([(x,y),(x2,y2)],fill=(30,30,30),width=2); d.ellipse([x-5,y-5,x+5,y+5],fill=(30,30,30),outline=(255,255,255)); d.rectangle([x0-6,y2-16,x0+w+6,y2+16],fill=(255,255,255),outline=(120,120,120)); d.text((x0,y2-13),lab[nm][0],fill=(20,20,20),font=f)
    return im
def paste(ims,cols,path):
    w,h=ims[0].size; r=-(-len(ims)//cols); S=Image.new('RGB',(w*cols,h*r),'white')
    for i,m in enumerate(ims): S.paste(m,((i%cols)*w,(i//cols)*h))
    S.save(path)
def stl(p): d=np.fromfile(p,np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),offset=84); v=d['v'].reshape(-1,3).astype(float); u,i=np.unique(np.round(v,4),axis=0,return_inverse=True); return u,i.reshape(-1,3)
def bed(f):
    v,t=stl(PRINT+'/'+f); v=v-[*((v.min(0)+v.max(0))/2)[:2],0]; sz=np.ptp(v,axis=0); s=min(330/max(sz[0]*.8+sz[1]*.6,sz[2]*1.05+(sz[0]+sz[1])*.2,34),6); z=np.array([[-1,-1,-.6],[1,-1,-.6],[1,1,-.6],[-1,1,-.6]])*[sz[0]/2+4,sz[1]/2+4,1]; pl=(z,np.array([[0,1,2],[0,2,3]]),(120,170,215)); im=render([(v,t,(196,190,178)),pl],35,22,(440,400),s,(0,0,sz[2]/2),ss=2); d=ImageDraw.Draw(im); d.text((10,8),f[:-4].replace('_',' '),fill=(30,30,30),font=font(20)); d.text((10,372),'%.0f x %.0f x %.0f mm'%tuple(sz),fill=(80,80,80),font=font(17)); return im
A=dict(Crown_Left=('Crown, left',-150,-90),Crown_Right=('Crown, right',110,-80),Side_Left=('Side, left',60,-170),Side_Right=('Side, right',190,-60),Rear=('Rear',-150,-90),Jaw=('Jaw',170,110),Brow=('Brow',-130,-60),Mount_Left=('Forehead mount, 2 halves',-70,140),Pod_Left=('Ear pod',-90,-90),Tab_Left=('Pod tab',-60,90),Rail=('Rail',-60,60),Link_Servo=('Servo link',60,190),Electronics_Tray=('Electronics tray',-130,60))
B=dict(Fan_Seat_Left=('Fan seat',-200,30),Glasses_Guide_Right=('Glasses guide',-110,90),Rear=('Rear',-60,-190),Nape=('Nape',-60,90),Crown_Left=('Crown',-190,-60),Side_Left=('Side',-60,150),Mount_Left=('Forehead mount',90,-80),Brow=('Brow',110,-50),Jaw=('Jaw',150,60),Rail=('Rail',160,-60),Link_Servo=('Servo link',-150,-20),Link_Guide_Left=('Guide link',-130,150),Tab_Left=('Pod tab',60,120),Strap_Anchor_Left=('Strap anchor',-90,110),Servo_Frame_Left=('Servo frame and plate',-60,-330),Push_Rod=('Push rod',110,-300))
with ThreadPoolExecutor(3) as ex:
    a=ex.map(assembled,[(0,3,'Front'),(90,3,'Side'),(180,8,'Back'),(38,10,'Three-quarter')]); e=ex.map(exploded,[(38,14,'Exploded view',A),(118,14,'Exploded view, from the left',B)]); fs=[f for f in sorted(os.listdir(PRINT)) if f.endswith('.stl') and '_Right' not in f]; b=ex.map(bed,fs)
    paste(list(a),2,out+'/front_side_back.png'); paste(list(e),1,out+'/exploded.png'); paste(list(b),5,out+'/print_positions.png')
