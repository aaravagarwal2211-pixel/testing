"""Do the printed parts fit each other?  python3 fit.py a | b | c   (each is a third of the work, about half a minute)
a = face shut: every pair of parts, and three smooth head shapes.   b, c = overlaps and smallest gaps during the opening (25 positions).
The drive (crank, push rod, servo arm) is tested moving in hw.py; here it only counts with the face shut."""
from common import *
import math,time
from concurrent.futures import ThreadPoolExecutor
S=R.SIZES; P=load_parts(); M={k:man(v[0],v[1]) for k,v in P.items()}; mir=lambda m:m.mirror([1,0,0]); X=np.array([1.,0,0])
for k in ('Link_Servo','Glasses_Guide','Rail'): M[k+'_Left']=M[k]; M[k+'_Right']=mir(M.pop(k))
for k in ('Pin','Cable_Clip'): M.pop(k)
MOV=['Jaw','Brow']; LNK=[k for k in M if k.startswith('Link')]; FIX=[k for k in M if k not in MOV+LNK]
def posed(m,deg):
    a,C,D=R.pose(deg); c,s=math.cos(a),math.sin(a); C0=np.array(R.PIVOTS['C']); r=np.array([[c,-s],[s,c]]); t=C-r@C0; return m.transform(np.array([[1,0,0,0],[0,r[0,0],r[0,1],t[0]],[0,r[1,0],r[1,1],t[1]]],float))
def link(k,m,deg):
    a,C,D=R.pose(deg); p,q,q1=('A','C',C) if 'Servo' in k else ('B','D',D); p0,q0=np.array(R.PIVOTS[p]),np.array(R.PIVOTS[q]); w=math.atan2(*(q1-p0)[::-1])-math.atan2(*(q0-p0)[::-1]); c,s=math.cos(w),math.sin(w); r=np.array([[c,-s],[s,c]]); t=p0-r@p0; return m.transform(np.array([[1,0,0,0],[0,r[0,0],r[0,1],t[0]],[0,r[1,0],r[1,1],t[1]]],float))
part=sys.argv[1]
if part=='a':          # closed: every pair
    ks=list(M); prs=[(a,b) for i,a in enumerate(ks) for b in ks[i+1:] if not (a.endswith('Right') and (b.endswith('Right') or b in ('Rear','Nape','Jaw','Brow'))) and not (b.endswith('Right') and a in ('Rear','Nape','Jaw','Brow'))]
    def one(ab): v=(M[ab[0]]^M[ab[1]]).volume(); return ab,v
    with ThreadPoolExecutor(6) as p: r=[q for q in p.map(one,prs) if q[1]>0.05]
    print('closed, %d pairs, overlaps over 0.05 mm3:'%len(prs),r if r else 'none')
    H=[(159,208,133,58),(153,200,131,56),(147,192,129,54)]; inn=[k for k in FIX if not k.endswith('Right')]+MOV
    def ell(r,c): return mf.Manifold.sphere(1.0,128).scale(r).translate(c)
    for B,L,Hh,n in H:
        h=ell((B/2,L/2,Hh-35),(0,0,35))+ell((65*B/156,75*L/200,65),(0,20,-30)); out=[(k,round(h.min_gap(M[k].simplify(.05),12),1),round((h^M[k]).volume())) for k in inn]; out=[q for q in out if q[1]<6]; A,U,W=Q.servo_axes(); sv=Q.big_servo(S); print('head %d cm: nearest'%n,sorted(out,key=lambda q:q[1])[:6],'servo gap %.1f overlap %.0f mm3'%(h.min_gap(sv,20),(h^sv).volume()))
else:                  # opening
    PO=[d for i,d in enumerate(np.r_[np.arange(0,36,3),np.arange(38,R.OPEN_DEG,5.5),R.OPEN_DEG]) if i%2==(part=='c')]; hf=lambda m:m.trim_by_plane([1.,0,0],0.); mv=mf.Manifold.compose([hf(M[k]) for k in MOV]).simplify(.03) if False else None
    half={k:hf(m).simplify(.02) for k,m in M.items() if not k.endswith('Right')}; fx=[k for k in half if k in FIX and not k.startswith(('Crank','Push_Rod','Servo_Arm'))]; lk=[k for k in half if k in LNK]; wst={}; 
    def one(d):
        mo={k:posed(half[k],d) for k in MOV}; mo.update({k:link(k,half[k],d) for k in lk}); r=[]
        for a,m in mo.items():
            for b in fx+([k for k in MOV] if a in lk else []):
                n=mo[b] if b in mo else half[b]; v=(m^n).volume(); gp=m.min_gap(n,3.0) if v<=.05 else 0.0; r.append((a,b,round(float(d),1),round(v,1),round(gp,2)))
        return r
    with ThreadPoolExecutor(5) as p: R_=[q for z in p.map(one,PO) for q in z]
    for q in R_: k=q[:2]; wst[k]=min(wst.get(k,(9,0,0)),(q[4],q[2],q[3]),key=lambda t:(t[0],-t[2]))
    print('opening, %d positions: overlaps'%len(PO),[q for q in R_ if q[3]>.05] or 'none'); print('  tightest gaps (mm at degrees):','  '.join('%s-%s %.2f@%.0f'%(*k,v[0],v[1]) for k,v in sorted(wst.items(),key=lambda t:t[1][0])[:14]))
