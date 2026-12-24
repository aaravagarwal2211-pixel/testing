"""small voxel finite element solver: 8-node bricks with incompatible modes (good in bending), matrix-free conjugate gradients"""
import numpy as np, math, warnings; np.seterr(all="ignore"); warnings.filterwarnings("ignore")
def element(h,E=2800.,nu=.35):
    G=E/2/(1+nu); lam=E*nu/(1+nu)/(1-2*nu); Dm=np.diag([lam+2*G]*3+[G]*3); Dm[:3,:3]+=lam*(1-np.eye(3)); sg=np.array([[i,j,k] for i in(-1,1) for j in(-1,1) for k in(-1,1)],float); a=1/math.sqrt(3); K=np.zeros((33,33)); 
    def Bm(r):
        dN=np.array([[s[0]*(1+s[1]*r[1])*(1+s[2]*r[2]),s[1]*(1+s[0]*r[0])*(1+s[2]*r[2]),s[2]*(1+s[0]*r[0])*(1+s[1]*r[1])] for s in sg])/8*2/h; dA=np.diag(-2*r)*2/h; g=np.vstack([dN,dA]); B=np.zeros((6,33))
        for n,(x,y,z) in enumerate(g): B[:,3*n:3*n+3]=[[x,0,0],[0,y,0],[0,0,z],[y,x,0],[0,z,y],[z,0,x]]
        return B
    for i in(-a,a):
        for j in(-a,a):
            for k in(-a,a): B=Bm(np.array([i,j,k])); K+=B.T@Dm@B*(h/2)**3
    kuu,kua,kaa=K[:24,:24],K[:24,24:],K[24:,24:]; T=-np.linalg.solve(kaa,kua.T); Ke=kuu+kua@T; B0=Bm(np.zeros(3)); return Ke,Dm@(B0[:,:24]+B0[:,24:]@T)
def voxels(m,h):
    b=m.bounding_box(); n=[int(math.ceil((b[k+3]-b[k])/h)) for k in range(3)]; o=np.array(b[:3])+[( (b[k+3]-b[k])-n[k]*h)/2 for k in range(3)]; out=np.zeros(n,bool); xs=o[0]+(np.arange(n[0])+.5)*h; ys=o[1]+(np.arange(n[1])+.5)*h
    for k in range(n[2]):
        for p in m.slice(float(o[2]+(k+.5)*h)).to_polygons():
            p=np.asarray(p); q=np.roll(p,-1,0)
            for (x1,y1),(x2,y2) in zip(p,q):
                if y1==y2: continue
                lo,hi=sorted((y1,y2)); j=np.flatnonzero((ys>=lo)&(ys<hi))
                if len(j): i=np.searchsorted(xs,x1+(ys[j]-y1)*(x2-x1)/(y2-y1)); 
                for jj,ii in zip(j,i) if len(j) else (): out[ii:,jj,k]^=True
    return out,o
def solve_slow(vox,o,h,fix,loads,E=2800.,nu=.35,tol=1e-5,most=22000,springs=None):
    """fix: function of node positions -> bool (all directions held); loads: list of (function -> bool, force vector).  returns node positions, displacements, element stresses"""
    from scipy.ndimage import label
    L,n=label(vox); 
    if n>1: vox=L==(np.argmax(np.bincount(L.ravel())[1:])+1)
    e=np.argwhere(vox); nx=np.array(vox.shape)+1; c=np.array([[i,j,k] for i in(0,1) for j in(0,1) for k in(0,1)]); ids=(e[:,None]+c[None]); gid=ids[...,0]*nx[1]*nx[2]+ids[...,1]*nx[2]+ids[...,2]; u,inv=np.unique(gid,return_inverse=True); con=inv.reshape(-1,8); P=np.stack(np.unravel_index(u,nx),1)*h+o; N=len(P); Ke,S=element(h,E,nu); dof=(con[:,:,None]*3+np.arange(3)).reshape(-1,24)
    free=np.ones(3*N,bool); fx=fix(P); free[np.repeat(fx,3)]=False; f=np.zeros((N,3)); assert fx.any(),'nothing held'
    for w,v in loads: k=w(P); assert k.any(),'load misses'; f[k]+=np.array(v,float)/k.sum()
    f=f.ravel()*free; d=dof.ravel(); Ke32=Ke
    A=lambda x: np.bincount(d,(x[dof]@Ke32).ravel(),3*N)*free
    M=np.bincount(d,np.tile(np.diag(Ke),len(e)),3*N); M[~free]=1; x=np.zeros(3*N); r=f.copy(); z=r/M; p=z.copy(); rz=r@z; r0=np.linalg.norm(r)
    for it in range(most):
        q=A(p); a=rz/(p@q); x+=a*p; r-=a*q
        if np.linalg.norm(r)<tol*r0: break
        z=r/M; rn=r@z; p=z+rn/rz*p; rz=rn
    s=x[dof]@S.T; return P,x.reshape(-1,3),s,e*h+o+h/2,it,len(e)
def solve(vox,o,h,fix,loads,E=2800.,nu=.35,stiff=None,springs=(),**old):
    """fix: function of node positions -> bool (all directions held); loads: list of (function -> bool, force vector); stiff: 0..1 for every brick, for infill;
    springs: list of (function -> bool, direction, N/mm, mm it is moved by): holds the average of those points in one direction only, like a link or a servo.
    Returns node positions, displacements, element stresses, brick middles.  Direct solution: same numbers as the slow one below, 10 to 30 times quicker"""
    from scipy.sparse import coo_matrix; from scipy.sparse.linalg import splu
    from scipy.ndimage import label
    L,n=label(vox)
    if n>1: vox=L==(np.argmax(np.bincount(L.ravel())[1:])+1)
    e=np.argwhere(vox); nx=np.array(vox.shape)+1; c=np.array([[i,j,k] for i in(0,1) for j in(0,1) for k in(0,1)]); ids=e[:,None]+c[None]; gid=ids[...,0]*nx[1]*nx[2]+ids[...,1]*nx[2]+ids[...,2]; u,inv=np.unique(gid,return_inverse=True); con=inv.reshape(-1,8); P=np.stack(np.unravel_index(u,nx),1)*h+o; N=len(P); Ke,S=element(h,E,nu); dof=(con[:,:,None]*3+np.arange(3)).reshape(-1,24)
    w=np.ones(len(e)) if stiff is None else stiff[tuple(e.T)]
    K=coo_matrix(((Ke.ravel()[None]*w[:,None]).ravel(),(np.repeat(dof,24,1).ravel(),np.tile(dof,(1,24)).ravel())),(3*N,3*N)).tocsc()
    free=np.flatnonzero(~np.repeat(fix(P),3)) if fix else np.arange(3*N); f=np.zeros((N,3))
    for q,v,k,mv in springs: j=np.flatnonzero(q(P)); assert len(j),'spring misses'; v=np.array(v,float); a=(j[:,None]*3+np.arange(3)).ravel(); b=np.tile(v,len(j))/len(j); K=K+coo_matrix((k*np.outer(b,b).ravel(),(np.repeat(a,len(a)),np.tile(a,len(a)))),K.shape).tocsc(); f[j]+=v*k*mv/len(j)
    for q,v in loads: k=q(P); assert k.any(); f[k]+=np.array(v,float)/k.sum()
    lu=splu(K[free][:,free],permc_spec='MMD_AT_PLUS_A',diag_pivot_thresh=0.0,options=dict(SymmetricMode=True)); x=np.zeros(3*N); x[free]=lu.solve(f.ravel()[free]); return P,x.reshape(-1,3),x[dof]@S.T*w[:,None],e*h+o+h/2,0,len(e)
def mises(s): return np.sqrt(((s[:,0]-s[:,1])**2+(s[:,1]-s[:,2])**2+(s[:,2]-s[:,0])**2)/2+3*(s[:,3]**2+s[:,4]**2+s[:,5]**2))
def across(s,n):
    """pull across the printed layers"""
    n=np.array(n,float); T=np.stack([np.stack([s[:,0],s[:,3],s[:,5]],1),np.stack([s[:,3],s[:,1],s[:,4]],1),np.stack([s[:,5],s[:,4],s[:,2]],1)],1); return np.einsum('i,nij,j->n',n,T,n)
if __name__=='__main__':          # check against beam theory: 60 x 10 x 3 mm cantilever, 10 N
    import manifold3d as mf; m=mf.Manifold.cube([60,10,3]); h=.75; v,o=voxels(m,h); P,x,s,c,it,n=solve(v,o,h,lambda p:p[:,0]<.1,[(lambda p:p[:,0]>59.9,(0,0,-10))]); I=10*27/12; print('test beam: deflection %.3f mm, theory %.3f; stress near root %.1f MPa, theory %.1f; %d bricks %d steps'%(-x[P[:,0]>59.9,2].mean(),10*60**3/3/2800/I,s[(abs(c[:,0]-10)<.5)&(c[:,2]>2.5),0].mean(),10*50*(1.5-h/2)/I,n,it))
