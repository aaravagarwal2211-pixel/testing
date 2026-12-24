"""What the wearer sees with the face shut, for eyes 12, 25 and 33 mm above the ear canal (80 mm forward of it).   python3 field_of_view.py"""
from common import *
P=load_parts(); V=np.concatenate([(lambda m:np.asarray(m.vert_properties)[:,:3][np.asarray(m.tri_verts)])(man(*P[k][:2]).simplify(.4).to_mesh()) for k in ('Jaw','Brow','Side_Left','Side_Right')]).astype(float); print(len(V),'triangles')
def hit(o,D):
    a,e1,e2=V[:,0],V[:,1]-V[:,0],V[:,2]-V[:,0]; s=o-a; q=np.cross(s,e1); out=np.zeros(len(D),bool)
    for i in range(0,len(D),40):
        d=D[i:i+40][:,None]; h=np.cross(d,e2[None]); det=(e1[None]*h).sum(2); inv=1/np.where(abs(det)<1e-9,1e-9,det); u=(s[None]*h).sum(2)*inv; v=(d*q[None]).sum(2)*inv; t=(e2*q).sum(1)[None]*inv; out[i:i+40]=((u>=0)&(v>=0)&(u+v<=1)&(t>1)).any(1)
    return out
az=np.arange(-80,81,2.5); el=np.arange(-50,46,2.5); E,Az=np.meshgrid(np.radians(el),np.radians(az),indexing='ij'); D=np.stack([np.sin(Az)*np.cos(E),np.cos(Az)*np.cos(E),np.sin(E)],-1).reshape(-1,3)
for zz in (12,25,33):
    r=~hit(np.array([32.,80.,float(zz)]),D).reshape(E.shape); l=r[:,::-1]; both=r|l; i0=np.argmin(abs(el)); j0=np.argmin(abs(az)); run=lambda v,i:(v[:i+1][::-1].argmin() if not v[:i+1].all() else i+1, v[i:].argmin() if not v[i:].all() else len(v)-i)
    a,b=run(both[i0],j0); c,e=run(r[:,np.argmin(abs(az-0))],i0); print('eye height %d mm over ear canal: straight ahead %s; both eyes sideways %.0f to %.0f deg; one eye down %.0f up %.0f deg; open share of a +-30 x +-20 deg field %.0f %%'%(zz,'clear' if r[i0,j0] else 'BLOCKED',-a*2.5,b*2.5,-c*2.5,e*2.5,100*both[(abs(el)<=20)][:,abs(az)<=30].mean()))
