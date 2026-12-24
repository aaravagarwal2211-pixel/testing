"""Putting the helmet on with the face open: searches a path for heads of 56, 58 and 60 cm (with ears and nose) and reports the tightest squeeze.
python3 don.py      rough: the head is a cloud of points, so figures can be 1 to 2 mm off.  Needs the clearance fields (made by fields.py the first time, about 2 minutes)"""
from common import *
import math,heapq,fields
d=fields.load(); x,f,z=d['x'],d['f'],d['z']; sh=d['shell'].astype(np.float32); o=np.array([x[0],f[0],z[0]]); h=float(d['h'])          # h: mm between two points of the field
def val(Fd,P,far=20.): i=np.rint((np.column_stack([abs(P[:,0]),P[:,1],P[:,2]])-o)/h).astype(int); n=np.array(Fd.shape); bad=((i<0)|(i>=n)).any(1); v=Fd[tuple(np.clip(i,0,n-1).T)].copy(); v[bad]=far; return v
S=R.SIZES
def boxd(P,b): q=np.column_stack([abs(P[:,0]),P[:,1],P[:,2]]); return np.maximum(np.maximum(b[0]-q[:,0],q[:,0]-b[1]),np.maximum(np.maximum(b[2]-q[:,1],q[:,1]-b[3]),np.maximum(b[4]-q[:,2],q[:,2]-b[5])))
A,U,W=np.array([S['BIG_F'],S['BIG_Z']]),*[np.array(v) for v in ((math.cos(math.radians(S['BIG_DEG'])),math.sin(math.radians(S['BIG_DEG']))),(-math.sin(math.radians(S['BIG_DEG'])),math.cos(math.radians(S['BIG_DEG']))))]
def servo(P): a=(P[:,1]-A[0])*U[0]+(P[:,2]-A[1])*U[1]; b=(P[:,1]-A[0])*W[0]+(P[:,2]-A[1])*W[1]; xx=abs(P[:,0]); return np.maximum(np.maximum(np.maximum(-18-a,a-38),abs(b)-15),np.maximum(Q.drive_levels(S)[-1]-xx,xx-95))
gz=Q.GUIDE; guide=lambda P: boxd(P,(S['GUIDE_X'],104,*gz))
for hc in (56,58,60):
    B,L,H=Q.HEADS[hc]; t=np.linspace(0,math.pi,19); p=np.linspace(0,2*math.pi,37)[:-1]; T,Ph=[a.ravel() for a in np.meshgrid(t,p)]; un=np.stack([np.sin(T)*np.cos(Ph),np.sin(T)*np.sin(Ph),np.cos(T)],1)
    hd=np.concatenate([un*[B/2,L/2,H-35]+[0,0,35],un*[65*B/156,75*L/200,65]+[0,20,-30],un*[9,12,14]+[0,L*.56,0],np.concatenate([un*[4,15,30]+[s*(B/2+6),-12,2] for s in(1,-1)])]); hd=np.unique(hd.round(1),axis=0)
    Zs=np.arange(-250,1,5.); Fs=np.arange(-60,61,5.); As=np.arange(-45,46,5.); G=np.full((len(Zs),len(Fs),len(As)),-99.,np.float32); piv=np.array([0,0,0])
    for k,a in enumerate(As):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); q=hd@np.array([[1,0,0],[0,c,s],[0,-s,c]])
        for i,zz in enumerate(Zs):
            for j,ff in enumerate(Fs): P=q+[0,ff,zz]; G[i,j,k]=min(val(sh,P).min(),servo(P).min(),guide(P).min())
    st=(len(Zs)-1,12,9); best={st:G[st]}; hp=[(-G[st],st)]; done=set(); par={}
    while hp:
        w,n=heapq.heappop(hp); w=-w
        if n in done: continue
        done.add(n)
        if n[0]<=2: break
        for da in(-1,0,1):
            for db in(-1,0,1):
                for dc in(-1,0,1):
                    m=(n[0]+da,n[1]+db,n[2]+dc)
                    if m in done or not all(0<=m[q]<G.shape[q] for q in range(3)): continue
                    v=min(w,G[m]); 
                    if v>best.get(m,-99): best[m]=v; par[m]=n; heapq.heappush(hp,(-v,m))
    path=[n]; 
    while path[-1] in par: path.append(par[path[-1]])
    wst=min(path,key=lambda m:G[m]); print('head %d cm with ears and nose, face open: tightest squeeze %.1f mm on the way in (at z %.0f F %.0f tilt %.0f); in place %.1f mm'%(hc,w,Zs[wst[0]],Fs[wst[1]],As[wst[2]],G[st]))
