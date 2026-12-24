"""Where a box fits inside the left side of the shell, clear of the moving parts and a 58 cm head.  python3 holder.py [length width thickness]   (default: Arduino Nano, 52 24 14)"""
from common import *
import math,fields
d=fields.load(); x,f,z=d['x'],d['f'],d['z']; sh=d['shell'].astype(np.float32); fr=np.minimum(np.minimum(sh,d['fixed'].astype(np.float32)),d['h58'].astype(np.float32)-3); o=np.array([x[0],f[0],z[0]]); n=np.array(fr.shape); h=float(d['h'])          # h: mm between two points of the field
L,Wd,T=[float(q) for q in sys.argv[1:4]] if len(sys.argv)>3 else (52,24,14); g=np.stack(np.meshgrid(np.linspace(-L/2,L/2,11),np.linspace(-Wd/2,Wd/2,6),np.linspace(0,-T,4),indexing='ij'),-1).reshape(-1,3); out=[]
C=np.argwhere((sh[::5,::5,::5]>1.0)&(sh[::5,::5,::5]<5))*5*h+o; C=C[(C[:,0]>25)&(C[:,1]<30)&(C[:,2]>-20)]
for yaw in range(0,181,15):
    for tilt in (0,15,30,45,60,75):
        a,b=math.radians(yaw),math.radians(tilt); nn=np.array([math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)]); u=np.array([math.cos(a),-math.sin(a),0]); v=np.cross(nn,u)
        for sw in (0,1):
            p=g@np.stack([v,u,nn] if sw else [u,v,nn]); m=np.full(len(C),99.)
            for k in range(0,len(p),1): i=np.rint((C+p[k]-o)/h).astype(int); bad=((i<0)|(i>=n)).any(1); q=fr[tuple(np.clip(i,0,n-1).T)]; q=np.where(bad,-9,q); m=np.minimum(m,q); 
            k=np.flatnonzero(m>0.2)
            for j in k[np.argsort(-m[k])[:3]]: out.append((round(float(m[j]),1),*C[j].round(0).astype(int).tolist(),yaw,tilt,sw))
out.sort(key=lambda q:-q[0]); 
import hw                                     # the drive and other parts, all opening positions
ob=[hw.fix[k] for k in hw.fix if k not in('Side_Left','flashlight 26-32 mm')]; mv=[m for d_ in range(0,102,10) for k,m in hw.pose_all(float(min(d_,R.OPEN_DEG))).items() if k in('Crank','Push_Rod','Servo_Arm','screw rod-crank (M3x8)')]
def box(q):
    a,b=math.radians(q[4]),math.radians(q[5]); nn=np.array([math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)]); u=np.array([math.cos(a),-math.sin(a),0]); v=np.cross(nn,u); U_=[v,u] if q[6] else [u,v]; M_=np.column_stack([U_[0],U_[1],nn,np.array(q[1:4],float)]); return mf.Manifold.cube([L,Wd,T]).translate([-L/2,-Wd/2,-T]).transform(M_)
ok=[]
for q in out:
    bx=box(q); v=max((bx^m).volume() for m in ob+mv)
    if v<1: ok.append(q)
    if len(ok)>=10: break
print('%d places clear of the shell, %d shown are also clear of the drive'%(len(out),len(ok))); out=ok; print('places for a %d x %d x %d mm box (spare, x F z, yaw, tilt, upright):'%(L,Wd,T),out[:10]); print('behind the ears:',[q for q in out if q[2]<-20][:8])
