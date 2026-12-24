"""Stiffness of the big parts.  python3 fem_big.py twist | shell      (about 2 minutes each)
twist = the whole face pushed by 10 N at one side's joint while the other side is held;  shell = sides pulled apart with 20 N each, as when putting it on."""
import sys, time, fem
from hw import *
mode_=sys.argv[1]; t=time.time(); PP=P
G=lambda k: man(*PP[k][:2])
if mode_=='twist':
    m=max((G('Jaw')+G('Brow')).decompose(),key=lambda q:q.volume()); h=2.0; v,o=fem.voxels(m,h); C0=np.array(A['C']); D0=np.array(A['D']); Ap=np.array(A['A']); u=(C0-Ap)/np.linalg.norm(C0-Ap); n=np.array([-u[1],u[0]])
    nr=lambda q,r,s:(lambda p:(np.hypot(p[:,1]-q[0],p[:,2]-q[1])<r)&(s*p[:,0]>108.5)&(s*p[:,0]<114.5)); fx=lambda p: nr(C0,3.5,1)(p)|nr(D0,3.5,1)(p)
    P_,x,s,c,it,ne=fem.solve(v,o,h,fx,[(nr(C0,3.5,-1),(0,*(10*n)))],tol=1e-4); k=nr(C0,3.5,-1)(P_); d=(x[k][:,1:]@n).mean(); vm=fem.mises(s); q=~fx(c); print('face twisted by 10 N at one joint: %.2f mm there, peak %.1f MPa -> %.1f N per degree of servo mismatch (1.24 mm), torque %.2f kgf.cm  [%d bricks %d steps %.0fs]'%(d,vm[q].max(),10/d*1.24,10/d*1.24*.0708/.0981,ne,it,time.time()-t))
if mode_=='shell':
    m=mf.Manifold.batch_boolean([G(k) for k in ('Side_Left','Side_Right','Rear','Nape','Crown_Left','Crown_Right')],mf.OpType.Add); m=max(m.decompose(),key=lambda q:q.volume()); h=2.4; v,o=fem.voxels(m,h); b=m.bounding_box(); V=np.asarray(m.to_mesh().vert_properties)[:,:3]; L=V[(V[:,0]>60)&(V[:,1]<40)]; low=L[np.argmin(L[:,2])]; print('lowest side point',low.round(0))
    side=lambda s:(lambda p:(s*p[:,0]>60)&(np.abs(p[:,1]-low[1])<12)&(p[:,2]<low[2]+10)); fx=lambda p:(p[:,2]>b[5]-8)
    P_,x,s,c,it,ne=fem.solve(v,o,h,fx,[(side(1),(20,0,0)),(side(-1),(-20,0,0))],tol=1e-4); vm=fem.mises(s); q=~fx(c); i=np.argmax(np.where(q,vm,0)); print('shell pulled apart with 20 N each side at the lower edge: opens %.1f mm in all, peak %.1f MPa at x %.0f F %.0f z %.0f  [%d bricks %d steps %.0fs]'%(x[side(1)(P_),0].mean()-x[side(-1)(P_),0].mean(),vm[q].max(),*c[i],ne,it,time.time()-t))
