"""Orthographic renderer. Model axes: x = wearer's left +, y = forward (F), z = up."""
import ctypes, numpy as np, math, os
from PIL import Image, ImageDraw
def _lib():
    """compiles rast.c the first time (needs a C compiler: cc, gcc or clang)"""
    import subprocess, shutil, sys; here=os.path.dirname(os.path.abspath(__file__)); c=os.path.join(here,'rast.c'); so=os.path.join(here,'cache','rast.so'); os.makedirs(os.path.dirname(so),exist_ok=True)
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(c):
        cc=next((q for q in ('cc','clang','gcc') if shutil.which(q)),None)
        if not cc: sys.exit('no C compiler found (needed for pictures and visible.py)')
        subprocess.run([cc,'-O3','-shared','-fPIC','-o',so+'.%d'%os.getpid(),c,'-lm'],check=True); os.replace(so+'.%d'%os.getpid(),so)
    return ctypes.CDLL(so)
L=_lib()
def font(s):
    from PIL import ImageFont
    for f in ('/System/Library/Fonts/Helvetica.ttc','DejaVuSans.ttf','arial.ttf'):
        try: return ImageFont.truetype(f,s)
        except OSError: pass
    return ImageFont.load_default()
def cam(az,el):
    """az 0 = looking at the face, 90 = looking at the wearer's left side, 180 = back"""
    a,e=math.radians(az),math.radians(el)
    d=np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)]); up=np.array([0,0,1.]) if abs(el)<89 else np.array([0,1.,0]) if el<0 else np.array([0,-1.,0])
    if abs(el)>=89: up=np.array([0,1.,0])
    r=np.cross(up,d); r/=np.linalg.norm(r); u=np.cross(d,r); return np.stack([r,u,d])
def corner_normals(V,T,crease=35):
    P=V[T]; n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(n,axis=1,keepdims=True); fn=n/np.maximum(A,1e-12)
    vn=np.zeros_like(V); [np.add.at(vn,T[:,k],n) for k in range(3)]; vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
    c=vn[T]; bad=(c*fn[:,None]).sum(2)<math.cos(math.radians(crease)); c=np.where(bad[...,None],fn[:,None],c); return c
def render(parts,az,el,size=(1000,1000),scale=2.6,centre=(0,20,20),bg=(244,243,240),ss=2,crease=35):
    """parts: list of (V,T,(r,g,b)) or (V,T,rgb,cornernormals)"""
    W,H=size[0]*ss,size[1]*ss; R=cam(az,el); zb=np.full(W*H,-1e9,np.float32); nb=np.zeros(W*H*3,np.float32); cb=np.full(W*H,-1,np.int32); cols=[]
    for i,p in enumerate(parts):
        V,T,c=p[:3]; CN=p[3] if len(p)>3 else corner_normals(V,T,crease)
        Q=(V-np.array(centre))@R.T; Q=Q*scale*ss; Q[:,0]+=W/2; Q[:,1]=H/2-Q[:,1]
        Pf=np.ascontiguousarray(Q[T],np.float32); Nf=np.ascontiguousarray(CN@R.T,np.float32); C=np.full(len(T),i,np.int32); cols.append(c)
        L.rast(Pf.ctypes.data_as(ctypes.c_void_p),Nf.ctypes.data_as(ctypes.c_void_p),C.ctypes.data_as(ctypes.c_void_p),ctypes.c_long(len(T)),W,H,zb.ctypes.data_as(ctypes.c_void_p),nb.ctypes.data_as(ctypes.c_void_p),cb.ctypes.data_as(ctypes.c_void_p))
    z=zb.reshape(H,W); n=nb.reshape(H,W,3); c=cb.reshape(H,W); hit=c>=0
    n=n/np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9); n=np.where(n[...,2:3]<0,-n,n)
    def lam(l): l=np.array(l,float); l/=np.linalg.norm(l); return np.clip((n*l).sum(2),0,1)
    sh=.26+.50*lam((-.45,.75,.6))+.22*lam((.8,.1,.55))+.10*lam((0,-.8,.4)); sp=lam((-.25,.45,.86))**28*.18
    from scipy.ndimage import gaussian_filter
    zz=np.where(hit,z,z[hit].min() if hit.any() else 0); r=7*ss
    ao=np.clip((gaussian_filter(zz,r)-zz)/(scale*ss)/14,0,1); ao2=np.clip((gaussian_filter(zz,2.2*ss)-zz)/(scale*ss)/2.2,0,1)
    base=np.array(cols+[(0,0,0)],float)[c]; img=base*(sh*(1-.45*ao)*(1-.35*ao2))[...,None]+255*sp[...,None]
    img=np.where(hit[...,None],img,np.array(bg,float)); im=Image.fromarray(np.clip(img,0,255).astype(np.uint8)); return im.resize(size,Image.LANCZOS)
def sheet(ims,labels,cols,path):
    w,h=ims[0].size; rows=math.ceil(len(ims)/cols); S=Image.new('RGB',(w*cols,h*rows),(255,255,255))
    for i,(im,l) in enumerate(zip(ims,labels)):
        d=ImageDraw.Draw(im); d.text((10,8),l,fill=(60,60,60)); S.paste(im,((i%cols)*w,(i//cols)*h))
    S.save(path); return S.size
