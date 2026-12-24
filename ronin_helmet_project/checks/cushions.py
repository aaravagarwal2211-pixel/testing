"""Cushions: how thick each foam pad has to be for heads of 54 to 60 cm, and whether a pad touches a servo, a fan or anything that moves.
python3 cushions.py [lift]     lift: how much higher than the zero line the head sits (default 5 mm: that brings the eyes level with the openings)"""
import json
from hw import *
PADS=dict(front=((0,1,.80),(80,35),1),top_front=((0,.30,1),(36,50),1),top_rear=((0,-.62,1),(90,40),1),back=((0,-1,.28),(110,55),1),nape=((0,-1,-.28),(100,35),1),side=((1,-.62,.50),(45,55),2))     # direction from the middle of the head (x, F, z), size across x up in mm, how many
SIZE={**Q.HEADS}; SIZE.setdefault(54,tuple(v*54/56 for v in Q.HEADS[56]))
shell=mf.Manifold.batch_boolean([man(*v[:2]).simplify(.05) for k,v in P.items() if k.split('_')[0] in('Crown','Side','Rear','Nape','Mount')],mf.OpType.Add); V_,T_=arr(shell); tri=V_[T_]; E1,E2=tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
def cast(p,d):
    h=np.cross(d,E2); a=(E1*h).sum(1); f=1/np.where(abs(a)<1e-9,1e-9,a); s=p-tri[:,0]; u=f*(s*h).sum(1); q=np.cross(s,E1); v=f*(q@d); t=f*(E2*q).sum(1); k=(u>=0)&(v>=0)&(u+v<=1)&(t>0); return t[k].min() if k.any() else np.nan
def place(size,lift,d,wh):
    """middle on the head, the three directions of the pad, and the free depth on a grid over the pad"""
    r=np.array([SIZE[size][0]/2,SIZE[size][1]/2,SIZE[size][2]-35.]); c=np.array([0,0,35.+lift]); d=np.array(d,float); p=c+d/np.linalg.norm(d/r); n=(p-c)/r**2; n/=np.linalg.norm(n); a=np.cross([0,0,1.],n); a/=np.linalg.norm(a); b=np.cross(n,a); g=[]
    for i in np.linspace(-.5,.5,5):
        for j in np.linspace(-.5,.5,5):
            o=p+i*wh[0]*a+j*wh[1]*b; e=(o-c)/r; dn=n/r; A_,B_,C_=dn@dn,e@dn,e@e-1; h=max(B_*B_-A_*C_,0); back=(-B_+math.sqrt(h))/A_; g.append(cast(o+back*n,n))          # from the head's own curved surface straight out to the shell
    return p,(a,b,n),np.array(g)
if __name__=='__main__':
    lift=float(sys.argv[1]) if len(sys.argv)>1 else 5.; res={}
    for s in (54,56,58,60): res[s]={k:place(s,lift,d,wh)[2] for k,(d,wh,_) in PADS.items()}; print('head %d cm, free depth from head to shell:  '%s+'   '.join('%s %.0f (%.0f-%.0f)'%(k,np.nanmedian(g),np.nanmin(g),np.nanmax(g)) for k,g in res[s].items()))
    hard={k:m.simplify(.1) for k,m in fix.items() if k.split('_')[0] not in('Crown','Side','Rear','Nape','Mount','Pod','Tab','Rail')}; lite={k:m.simplify(.3) for k,m in hard.items()}; mv=[mf.Manifold.compose([m.simplify(.3) for m in pose_all(d).values()]) for d in (0,20,33,55,80,101)]; bad=0
    for k,(d,wh,n) in PADS.items():
        p,(a,b,c),g=place(56,lift,d,wh); D=np.nanmedian(g); m=mf.Manifold.cube([wh[0],wh[1],D]).translate([-wh[0]/2,-wh[1]/2,0]).transform(np.column_stack([a,b,c,p])); hit={q:m^h for q,h in hard.items()}; hit={q:round(h.volume()) for q,h in hit.items() if h.volume()>1}
        for q in mv:
            v=(m^q).volume()
            if v>1: hit['moving parts']=round(v)
        near_=min((m.min_gap(h,30),q) for q,h in lite.items()); print('%-10s %d x %d mm, %d: middle at x %.0f F %.0f z %.0f; touches %s; nearest %s %.0f mm'%(k,*wh,n,*(p+c*D/2),hit or 'nothing',near_[1],near_[0]),flush=True); bad+=bool(hit)
    print(bad,'pads in the way of something'); sys.exit(bool(bad))
