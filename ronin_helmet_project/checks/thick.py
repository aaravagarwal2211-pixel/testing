"""Wall thickness: from many surface points straight in until the surface comes out again.   python3 thick.py"""
from common import *
from multiprocessing import Pool
from scipy.spatial import cKDTree
def job(it):
    k,(V,T,u,n)=it; V=np.asarray(V,float); rng=np.random.default_rng(1); p=V[T]; c=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); A=np.linalg.norm(c,axis=1)/2; fn=c/np.maximum(2*A[:,None],1e-12)
    def samp(m): i=rng.choice(len(T),m,p=A/A.sum()); w=rng.random((m,2)); w=np.where(w.sum(1,keepdims=True)>1,1-w,w); return p[i,0]+w[:,:1]*(p[i,1]-p[i,0])+w[:,1:]*(p[i,2]-p[i,0]),fn[i]
    m=int(min(1.4e6,max(60000,A.sum()/0.05))); X,N=samp(m); t=cKDTree(X); P,Q=samp(24000); best=np.full(len(P),np.inf)
    for s in np.arange(0.3,4.6,0.15):          # walk inwards; where the nearest surface point ahead faces the other way, that is the far side
        d,j=t.query(P-Q*s,distance_upper_bound=.35); g=np.isfinite(d)&np.isinf(best); g[g]&=((N[j[g]]*Q[g]).sum(1)<-.8); i=np.flatnonzero(g); best[i]=((P[i]-X[j[i]])*Q[i]).sum(1)
    f=np.isfinite(best); b=best[f]; lo=P[f][b<2.2]; r='%-16s wall seen at %3.0f%% of the surface: thinnest 0.5%% %.2f, 2%% %.2f, median %.2f; under 2.2 mm: %.2f%%'%(k,100*f.mean(),np.percentile(b,.5),np.percentile(b,2),np.median(b),100*(b<2.2).mean())
    if len(lo)>8: q,nn=np.unique(np.round(lo/14)*14,axis=0,return_counts=True); o=np.argsort(-nn)[:5]; r+='   near '+' '.join('%s x%d'%(q[i].astype(int).tolist(),nn[i]) for i in o)
    return r
if __name__=='__main__':
    P=load_parts(); L=[(k,v) for k,v in P.items() if not k.endswith('_Right')]; L.sort(key=lambda kv:-len(kv[1][1]))
    with Pool(4) as p: print('\n'.join(p.map(job,L,1)))
