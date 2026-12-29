"""Do the rubber trim, the foam tape and the pads get in the way when it opens?  Overlap in mm3 with every part that moves differently.   python3 soft.py"""
from motion import *
S={k:m.simplify(.03) for k,m in load(soft=True).items() if k.startswith('Soft')}; H={k:m for k,m in P.items()}; print({k:round(m.volume()/1000,1) for k,m in S.items()})
poses=[('shut',SHUT),('pull',PULL)]+[('out %g'%a,(0,a,TR)) for a in (2,5,10,16,FL)]+[('tip %g'%a,(a,FL,0)) for a in (.5,1,2,4,7,11,16,22,28,END)]
for t,p in poses:
    A=at(*p); B={k:V.placed(k,m,*p) for k,m in S.items()}; bb={k:np.array(m.bounding_box()) for k,m in {**A,**B}.items()}; r={}
    for a,m in B.items():
        for b,q in {**A,**B}.items():
            if a==b or V.group(a)==V.group(b) or (b in B and b<a and V.group(a)!=V.group(b)): continue
            if (bb[a][:3]>bb[b][3:]).any() or (bb[b][:3]>bb[a][3:]).any(): continue
            v=(m^q).volume()
            if v>.5: r[a[5:]+' x '+b]=round(v,1)
    print(t,r or 'free',flush=True)
