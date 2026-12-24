"""Cushioning: the free depth between the shell and heads of 54 to 60 cm where each pad goes, for a head sitting LIFT mm higher than the ear canals' zero line (that is what puts the eyes behind the eye openings).
python3 foam.py [lift]    writes nothing but the table; make_docs.py turns it into the templates"""
from common import *
import math
S=R.SIZES; P=load_parts(); shell=mf.Manifold.batch_boolean([man(*v[:2]) for k,v in P.items() if k.split('_')[0] in('Crown','Side','Rear','Nape','Mount')],mf.OpType.Add)
V,T=arr(shell); tri=V[T]
PADS=dict(  # name: list of points on the head given as directions from the head's middle (x, F, z), pad size (mm), how many
 top=([(.0,.0,1),(.30,.25,1),(.30,-.25,1),(0,.35,1),(0,-.35,1)],(60,60),4), front=([(0,1,.62),(.3,1,.62),(0,1,.75)],(110,40),1), back=([(0,-1,.25),(.35,-1,.25),(0,-1,.45)],(110,60),1), nape=([(0,-1,-.28),(.35,-1,-.28)],(100,35),1),
 side=([(1,-.35,.62),(1,-.1,.72),(1,-.6,.5)],(60,40),2))
def cast(p,d):
    e1=tri[:,1]-tri[:,0]; e2=tri[:,2]-tri[:,0]; h=np.cross(d,e2); a=(e1*h).sum(1); f=1/np.where(abs(a)<1e-9,1e-9,a); s=p-tri[:,0]; u=f*(s*h).sum(1); q=np.cross(s,e1); v=f*(q@d); t=f*(e2*q).sum(1); k=(u>=0)&(v>=0)&(u+v<=1)&(t>0); return t[k].min() if k.any() else np.nan
def gaps(size,lift):
    B,L,H=Q.HEADS[size]; r=np.array([B/2,L/2,H-35.]); c=np.array([0,0,35.+lift]); out={}
    for k,(ds,_,_) in PADS.items():
        g=[]
        for d in ds:
            d=np.array(d,float); d/=np.linalg.norm(d); p=c+d/np.linalg.norm(d/r); n=(p-c)/r**2; n/=np.linalg.norm(n); g.append(cast(p,n))
        out[k]=(np.nanmin(g),np.nanmedian(g),np.nanmax(g))
    return out
if __name__=='__main__':
    for lift in ([float(sys.argv[1])] if len(sys.argv)>1 else (0.,8.,15.)):
        for s in (54,56,58,60): print('head %d cm, lift %2.0f: '%(s,lift)+'   '.join('%s %.0f-%.0f'%(k,v[0],v[2]) for k,v in gaps(s,lift).items()))
