"""Stiffness of the big parts.  python3 fem_big.py links | twist | shell      (half a minute each)
links = the face hanging on its four links, as it really does: how crooked it gets when one servo is ahead of the other, and when a hand pushes one front corner;
twist = the old test: 10 N at one side's joint while the other side is clamped solid, which never happens in the helmet (kept to compare with older results);  shell = sides pulled apart with 20 N each, as when putting it on."""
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

if mode_=='links':
    m=max((G('Jaw')+G('Brow')).decompose(),key=lambda q:q.volume()); h=float(sys.argv[2]) if len(sys.argv)>2 else 2.4; v,o=fem.voxels(m,h); C0,D0=np.array(A['C']),np.array(A['D']); d3=lambda q:(0,*q)
    nr=lambda q,s:(lambda p:(np.hypot(p[:,1]-q[0],p[:,2]-q[1])<3.7)&(s*p[:,0]>108.)&(s*p[:,0]<114.5)); tip=lambda s:(lambda p:(s*p[:,0]>45)&(s*p[:,0]<75)&(p[:,1]>125)&(p[:,2]>-60)&(p[:,2]<-20)); worst=0
    for deg in (0,33,60,101):
        a,C,E=R.pose(float(deg)); B=np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]]); e1=B@(np.array(C)-np.array(A['A'])); arm=np.linalg.norm(e1); e1/=arm; tc=np.array([-e1[1],e1[0]]); e2=B@(np.array(E)-np.array(A['B'])); e2/=np.linalg.norm(e2)          # links as the face sees them
        for loose in (30.,3.):          # N/mm sideways at each joint
            hold=lambda mv:[q for s in (1,-1) for q in ((nr(C0,s),d3(e1),2e3,0),(nr(C0,s),d3(tc),2e3,mv if s<0 else 0),(nr(D0,s),d3(e2),2e3,0),(nr(C0,s),(1,0,0),loose,0),(nr(D0,s),(1,0,0),loose,0))]
            P_,x,s_,c,_,ne=fem.solve(v,o,h,None,[],springs=hold(1.)); dif=x[tip(-1)(P_)].mean(0)-x[tip(1)(P_)].mean(0); one=math.radians(1)*arm; now=np.hypot(*dif[1:])*one; worst=max(worst,now)
            sv=[Q.servo_angle(S,q) for q in (max(deg-1,0),min(deg+1,R.OPEN_DEG))]; ratio=(min(deg+1,R.OPEN_DEG)-max(deg-1,0))/(sv[1]-sv[0])
            line='crank %3d, joints %s sideways: 1 degree between the cranks sets the front corners %.2f mm apart; 3 degrees between the SERVOS %.2f mm'%(deg,'firm' if loose>9 else 'loose',now,3*ratio*now)
            if deg==0: P_,x,s_,c,_,ne=fem.solve(v,o,h,None,[(tip(1),(0,0,-10.))],springs=hold(0.)); line+='; 10 N pushing one corner down moves it %.1f mm (peak %.1f MPa)'%(-x[tip(1)(P_),2].mean(),fem.mises(s_).max())
            print(line,flush=True)
    print('worst: %.2f mm per degree between the cranks  [%d bricks, %.0fs]'%(worst,ne,time.time()-t))
