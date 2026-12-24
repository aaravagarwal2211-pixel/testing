"""Has the OUTSIDE LOOK changed?  Depth pictures from 14 directions: the shape the user approved (approved_shape.bin) against the assembled parts.   python3 visible.py
Values around +0.3 to +0.45 mm on inner walls seen through openings are from the later, thicker wall and are normal."""
from common import *
import ctypes,view,packing
from scipy.ndimage import minimum_filter,maximum_filter,label
from concurrent.futures import ThreadPoolExecutor
P=load_parts(); A=packing.load_shape(HERE+'/approved_shape.bin'); print('approved pieces:',[a[0] for a in A])
def depth(ms,az,el,s=3.0,W=1100,c0=(0,20,20)):
    R=view.cam(az,el); zb=np.full(W*W,-1e9,np.float32); nb=np.zeros(W*W*3,np.float32); cb=np.full(W*W,-1,np.int32)
    for i,(V,T) in enumerate(ms):
        Q=(V-np.array(c0))@R.T*s; Q[:,0]+=W/2; Q[:,1]=W/2-Q[:,1]; Pf=np.ascontiguousarray(Q[T],np.float32); N=np.ones_like(Pf); C=np.full(len(T),i,np.int32); p=lambda a:a.ctypes.data_as(ctypes.c_void_p)
        view.L.rast(p(Pf),p(N),p(C),ctypes.c_long(len(T)),W,W,p(zb),p(nb),p(cb))
    return zb.reshape(W,W)/s,cb.reshape(W,W)
mir=lambda V,T:(V*[-1,1,1],T[:,::-1]); old=[(np.asarray(V,float),T) for n,V,T in A]; new=[];nm=[]
for k,(V,T,u,n) in P.items():
    if k in('Pin','Cable_Clip'): continue
    new.append((np.asarray(V,float),T)); nm.append(k)
    if k in('Link_Servo','Glasses_Guide','Rail','Crank_Cap','Push_Rod'): new.append(mir(new[-1][0],T)); nm.append(k+'_R')
if not any('rail' in a[0].lower() for a in A): keep=[i for i,k in enumerate(nm) if not k.startswith('Rail')]; new=[new[i] for i in keep]; nm=[nm[i] for i in keep]
def one(ae):
    zo,co=depth(old,*ae); zn,cn=depth(new,*ae); hit=(co>=0)&(cn>=0); d=zn-zo; edge=(maximum_filter(zo,5)-minimum_filter(zo,5))>4; m=hit&~edge; e=np.abs(d)>.3; bad=m&e; lab,n=label(bad); sz=np.bincount(lab.ravel())[1:]/9.0; R=view.cam(*ae); big=[]
    for i in np.argsort(-sz)[:3]:
        if sz[i]<3: continue
        y,x=np.nonzero(lab==i+1); j=len(y)//2; w=np.array([(x[j]-550)/3,(550-y[j])/3,zn[y[j],x[j]]])@R+np.array([0,20,20]); big.append('%s %.0fmm2 by %+.1f at %s'%(nm[cn[y[j],x[j]]],sz[i],np.median(d[lab==i+1]),np.round(w).astype(int).tolist()))
    return ae,100*bad.sum()/m.sum(),np.percentile(np.abs(d[m]),95),big
with ThreadPoolExecutor(3) as p:
    for ae,b,q,big in p.map(one,[(0,0),(35,10),(-35,10),(90,3),(-90,3),(140,10),(-140,10),(180,5),(0,40),(60,45),(180,45),(0,89),(45,-15),(-45,-15)]): print('view %4d,%3d: 95%% within %.3f mm; %.2f%% of the seen surface off by over 0.3 mm '%(*ae,q,b),big)
