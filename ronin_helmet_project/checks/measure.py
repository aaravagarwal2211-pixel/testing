"""Every part in its print position: size, bed contact, area past 45 degrees, layers that need support, pieces, open edges.   python3 measure.py   (left halves only)"""
from common import *
from multiprocessing import Pool
def job(it):
    k,(V,T,u,n)=it; m=man(V,T); q,Rm,dz=lay(m,u); bb=q.bounding_box(); a=past(q)[0]; s,o,_=hang(q,0.4); bed=q.slice(0.02).area()/100
    E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); _,c=np.unique(E[:,0]*len(V)+E[:,1],return_counts=True)
    r='%-18s %3.0f x %3.0f x %3.0f  %6.1f cm3  bed %5.2f cm2  past45 %5.1f  support %5.1f  pieces %d  open edges %d'%(k,bb[3]-bb[0],bb[4]-bb[1],bb[5],q.volume()/1000,bed,a,s,len(m.decompose()),(c!=2).sum())
    if len(o):
        o=np.array(o); w=(o[:,1:4]-[0,0,dz])@Rm; key=np.round(w*[1,1,1]/18).astype(int); key[:,0]=abs(key[:,0]); _,i=np.unique(key,axis=0,return_inverse=True); i=i.ravel(); t=np.bincount(i,o[:,0])/100; top=[j for j in np.argsort(-t)[:7] if t[j]>.08]
        if top: r+='\n        '+'  '.join('x%.0f F%.0f z%.0f:%.1f'%(*np.average(np.abs(w[i==j])*np.sign(w[i==j]+[[1e9,0,0]]),axis=0,weights=o[i==j,0]),t[j]) for j in top)
    return r
if __name__=='__main__':
    P=load_parts(low_profile=True); only=[(k,v) for k,v in P.items() if not k.endswith('_Right')]; only.sort(key=lambda kv:-len(kv[1][1]))
    with Pool(5) as p: print('\n'.join(p.map(job,only,1)))
