"""Mechanism sums: weight and torque of the face, dead points, joint forces, effect of tolerances and of two servos that do not agree.   python3 mech.py   (seconds)"""
from common import *
import math
P=load_parts(); rho=1.24e-3
# printed mass is less than solid: slicer grams (3 walls, 15 % infill), supports removed
G=dict(Jaw=217,Brow=32,Link_Servo=3,Link_Guide_Left=2)
def cg(k): 
    V,T=P[k][:2]; a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; v=np.einsum('ij,ij->i',a,np.cross(b,c))/6; return (v[:,None]*(a+b+c)/4).sum(0)/v.sum(), v.sum()
cj,vj=cg('Jaw'); cb,vb=cg('Brow'); m=G['Jaw']+G['Brow']; c=(cj*G['Jaw']+cb*G['Brow'])/m
print('face: %.0f g printed, solid %.0f g, centre of mass F %.1f z %.1f'%(m,(vj+vb)*rho,c[1],c[2]))
A,B,C0,D0=[np.array(R.PIVOTS[k]) for k in 'ABCD']; dg=np.linspace(0,R.OPEN_DEG,203); 
def path(A,B,C0,D0,dg,off=0.0):
    """continuous branch solve"""
    rb,rc=np.linalg.norm(D0-B),np.linalg.norm(D0-C0); out=[]; p1=p2=D0
    for a in np.radians(dg):
        q=C0-A; C=A+np.array([math.cos(a)*q[0]-math.sin(a)*q[1],math.sin(a)*q[0]+math.cos(a)*q[1]]); d=B-C; L=np.linalg.norm(d); k=(rc**2-rb**2+L*L)/(2*L); h2=rc**2-k*k; h=math.sqrt(max(h2,0)); mm=C+d*k/L; n=np.array([-d[1],d[0]])/L; D=min((mm+h*n,mm-h*n),key=lambda q:np.linalg.norm(q-2*p1+p2)); p2,p1=p1,D; out.append((C,D,h,math.atan2(*(D-C)[::-1])-math.atan2(*(D0-C0)[::-1])))
    return out
pt=path(A,B,C0,D0,dg); C=np.array([p[0] for p in pt]); D=np.array([p[1] for p in pt]); h=np.array([p[2] for p in pt]); ph=np.unwrap([p[3] for p in pt])
g0=c[1:]-C0; Gc=C+np.stack([np.cos(ph)*g0[0]-np.sin(ph)*g0[1],np.sin(ph)*g0[0]+np.cos(ph)*g0[1]],1)
print('dead point margin: smallest triangle height %.1f mm at %.0f deg; angle between guide link and face bar: min %.0f deg'%(h.min(),dg[h.argmin()],np.degrees(min(abs(math.asin(np.clip(np.cross(d-B,d-c_)/(np.linalg.norm(d-B)*np.linalg.norm(d-c_)),-1,1))) for c_,d in zip(C,D)))))
print('face turns %.0f deg; centre of mass goes from F %.0f z %.0f to F %.0f z %.0f'%(np.degrees(ph[-1]),*Gc[0],*Gc[-1]))
a=np.radians(dg); gr=9.81; kg=m/1000
def torque(tilt,mass=kg,Gc=Gc):
    """crank torque in total (both servos), kgf.cm, + = the servo must push towards open; tilt = head nodded forward, deg"""
    t=math.radians(tilt); up=np.array([math.sin(t),math.cos(t)]); H=Gc@up/1000; return np.gradient(mass*gr*H,a)/9.81*100
for tl in (-60,-30,0,30,60,90): q=torque(tl); print('head nod %4d: total torque closed %+.2f  most %+.2f (at %3.0f) least %+.2f (at %3.0f) open %+.2f kgf.cm'%(tl,q[1],q.max(),dg[q.argmax()],q.min(),dg[q.argmin()],q[-2]))
# speed / inertia with the code's timing
def ease(x): return x*x*(3-2*x)
T=np.arange(0,1.85,0.005); th=np.where(T<.65,33*ease(np.clip(T/.65,0,1)),np.where(T<.9,33,33+(R.OPEN_DEG-33)*ease(np.clip((T-.9)/.95,0,1)))); w=np.gradient(th,T); print('servo speed: most %.0f deg/s (MG995 at 5 V about 300 deg/s no load)'%w.max())
X=np.stack([np.interp(th,dg,Gc[:,k]) for k in (0,1)],1)/1000; ac=np.stack([np.gradient(np.gradient(X[:,k],T),T) for k in (0,1)],1); I=kg*0.075**2; pa=np.interp(th,dg,ph); al=np.gradient(np.gradient(pa,T),T); wr=np.radians(w); pw=kg*(ac*np.stack([np.gradient(X[:,k],T) for k in (0,1)],1)).sum(1)+I*al*np.gradient(pa,T); q=np.where(wr>.3,pw/np.maximum(wr,.3),0); print('inertia adds at most %.2f kgf.cm'%(np.abs(q[4:-4]).max()/9.81*100))
# friction: pin force x radius x mu at the four joints, per side
def pinforce(tilt,i):
    t=math.radians(tilt); up=np.array([math.sin(t),math.cos(t)]); W=-kg*gr*up; c_,d,gc=C[i],D[i],Gc[i]; e=(B-d)/np.linalg.norm(B-d); r=(d-c_); q=(gc-c_); M=q[0]*W[1]-q[1]*W[0]; f=-M/(r[0]*e[1]-r[1]*e[0]); Fd=f*e; Fc=-(W+Fd); return np.linalg.norm(Fc),abs(f)
F=np.array([[pinforce(t,i) for i in range(0,203,2)] for t in (0,30,60)]); print('forces in the joints, both sides together, no servo stall: C most %.1f N, D/B most %.1f N'%(F[...,0].max(),F[...,1].max()))
# servo stall: force at C if the face is blocked, 11 kgf.cm each
rA=np.linalg.norm(C0-A); print('crank radius %.1f mm: one servo stalled at 11 kgf.cm pushes %.0f N at joint C'%(rA,11*9.81/100/(rA/1000)))
# tolerance: pivots off by up to 0.4 mm, joints 0.15 mm play, servo off by 3 deg, one side ahead
rng=np.random.default_rng(1); dv=[]
P0=lambda c_,ph_,p: c_+np.stack([math.cos(ph_)*p[0]-math.sin(ph_)*p[1],math.sin(ph_)*p[0]+math.cos(ph_)*p[1]])
probe=[np.array(p)-C0 for p in ((140,60),(150,-60),(100,-120),(120,100))]
for _ in range(400):
    e=rng.uniform(-.4,.4,(4,2)); s=rng.uniform(-3,3); r=path(A+e[0],B+e[1],C0+e[2],D0+e[3],np.clip(dg[::8],0,200)+s*(dg[::8]>0)); dv.append([[np.linalg.norm(P0(x[0],x[3],p)-P0(C[8*i],ph[8*i],p)) for p in probe] for i,x in enumerate(r)])
dv=np.array(dv); print('position error of the face with 0.4 mm pivot error and 3 deg servo error: closed 95%% %.1f mm, during travel 95%% %.1f mm, at open %.1f mm'%(np.percentile(dv[:,0].max(1),95),np.percentile(dv[:,1:-1].max((1,2)),95),np.percentile(dv[:,-1].max(1),95)))
one=path(A,B,C0,D0,dg+3); print('one CRANK 3 deg ahead, if the face had no stiffness at all: sides would differ by up to %.1f mm (the real, stiff face: see fem_big links)'%max(np.linalg.norm(P0(x[0],x[3],p)-P0(C[i],ph[i],p)) for i,x in enumerate(one) for p in probe))

# the servo's side of the push rod drive
dr=Q.drive_solve(R.SIZES); sv,ck=dr['servo'],dr['crank']; gr_=np.gradient(ck,sv); se=(sv>=0)&(sv<=R.SIZES['SERVO_SWING']); lv=np.interp(dg,ck[se],gr_[se]); print('drive: servo turns %.0f deg, arm %.2f mm, rod %.2f mm, crank at 33 deg = servo at %.1f; %.0f deg from the dead point at both ends'%(R.SIZES['SERVO_SWING'],dr['arm'],dr['rod'],Q.servo_angle(R.SIZES,33.),dr['margin']))
q=torque(0); print('torque at EACH servo, head upright: shut %+.2f, open %+.2f, most %+.2f kgf.cm (stall about 10 at 5 V); direct drive would be %+.2f, %+.2f, %+.2f'%((q*lv/2)[1],(q*lv/2)[-2],max((q*lv/2)[1:-1],key=abs),q[1]/2,q[-2]/2,max(q[1:-1]/2,key=abs)))
q3=[max(abs((torque(t)*lv/2)[1]) for t in (-60,-30,0,30,60,90))]; print('to stay shut with the servos off, each servo must resist %.2f kgf.cm when turned by hand, in any head position (measure yours: a 100 g weight on a 1 cm arm = 0.1)'%q3[0])
