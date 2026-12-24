"""Stress in single parts when a servo is stalled.  python3 fem_cases.py small | mount | ear     (voxel finite elements, solid PLA, E 2800 MPa)
Compare with about 45 MPa along the layers and about 20 MPa across them; a real print with infill is weaker."""
import sys, time, fem
from hw import *
case=sys.argv[1]; Ap=np.array(A['A']); C0=np.array(A['C']); u=(C0-Ap)/np.linalg.norm(C0-Ap); n=np.array([-u[1],u[0]]); near=lambda q,r,xa=-1e9,xb=1e9: (lambda p: (np.hypot(p[:,1]-q[0],p[:,2]-q[1])<r)&(p[:,0]>xa)&(p[:,0]<xb))
def run(name,m,h,fix,loads,layer,skip=None,note=''):
    t=time.time(); v,o=fem.voxels(m,h); P_,x,s,c,it,ne=fem.solve(v,o,h,fix,loads); vm=fem.mises(s); la=fem.across(s,layer); ok=~fix(c) if skip is None else ~(fix(c)|skip(c)); vm,la=vm[ok],la[ok]; cc=c[ok]; i=np.argmax(vm); print('%-34s peak stress %5.1f MPa (99.9%% %5.1f) at F %.0f z %.0f x %.0f; pull across layers %5.1f (99.9%% %4.1f); moves %.2f mm  [%d bricks, %d steps, %.0fs] %s'%(name,vm.max(),np.percentile(vm,99.9),cc[i][1],cc[i][2],cc[i][0],la.max(),np.percentile(la,99.9),np.linalg.norm(x,axis=1).max(),ne,it,time.time()-t,note),flush=True)
c0,c1,r0,r1,a0,a1,xb=Q.drive_levels(S); t0=Q.drive_tip(S,0.); s0=Q.arm_tip(S,0.); dr_=Q.drive_solve(S); TS=float(os.environ.get('SERVO_KGFCM','10'))*.0981          # stall torque of one servo at 5 V, Nm
g_=np.gradient(dr_['crank'],dr_['servo']); sel=(dr_['servo']>=0)&(dr_['servo']<=S['SERVO_SWING']); lev=1/g_[sel].min(); ROD=max(TS*1000*lev/S['ARM_R'],TS*1000/dr_['arm']/math.sin(math.radians(dr_['margin']))); FC=TS*lev/(np.linalg.norm(C0-Ap)/1000); FM=TS/g_[sel].max()/(np.linalg.norm(C0-Ap)/1000)
if __name__=='__main__': print('one servo stalled (%.1f Nm): pushes %.0f N at joint C in mid travel, %.0f N if the face jams in the last millimetres; rod then %.0f N'%(TS,FM,FC,ROD))
if case=='small':
    L=M['Link_Servo']; f=lambda F,x=0.: np.array([x,*(F*n)])
    run('servo link, lifting (4.2 N)',L,.5,near(Ap,9.5),[(near(C0,1.9),f(4.2))],X); run('servo link, stalled, jammed shut %.0f N'%FC,L,.5,near(Ap,9.5),[(near(C0,1.9),f(FC))],X); run('servo link, 10 N sideways knock',L,.5,near(Ap,9.5),[(near(C0,1.9),(10,0,0))],X)
    F=ROD; rd=np.array([S['BIG_F'],S['BIG_Z']])-Ap; rd/=np.linalg.norm(rd); fr=np.array([0,*(F*rd)])
    run('crank, stalled, rod force %.0f N'%F,M['Crank_Left'],.5,lambda p:p[:,0]>105.9,[(near(Ap+t0,1.9,xb=c0+3),fr)],X)
    tip=near(Ps+s0,1.9); v,o=fem.voxels(M['Push_Rod'],.5); P_,x,s,c,*_=fem.solve(v,o,.5,near(Ap+t0,1.9),[(tip,-fr)],springs=[(tip,X,5000.,0.)]); vm=fem.mises(s); k=~(near(Ap+t0,2.9)(c)|near(Ps+s0,2.9)(c)); print('push rod, stalled, both ends screwed on  away from the screws %.1f MPa; bows sideways %.2f mm'%(vm[k].max(),np.abs(x[:,0]).max()),flush=True)
    run('servo arm, stalled',M['Servo_Arm_Left'],.5,lambda p:(np.hypot(p[:,1]-Ps[0],p[:,2]-Ps[1])<10.5)&(p[:,0]<a0+.3),[(near(Ps+s0,1.9,xa=a0+2.4),fr)],X)
if case=='mount':
    P0,A0,U,W,_=Q.drive_frame(S); mid=S['BIG_L']/2-S['BIG_SHAFT']; F=1.0/0.0495/2*1000/1000
    ears=[P0+(mid+a*S['SERVO_HOLES_L']/2)*U+b*5*W for a in(-1,1) for b in(-1,1)]; T=10*98.1/1000; lv=S['SERVO_HOLES_L']/1000; q=T/lv/2      # torque as a couple on the two ears; plus the rod's push at the shaft
    lo=[(near(e,2.4),np.array([0,*(q*(1 if i<2 else -1)*W)])) for i,e in enumerate(ears)]; F2=ROD; rd=(P0-A0)/np.linalg.norm(P0-A0); lo+=[(near(e,2.4),np.array([0,*(F2/4*rd)])) for e in ears]
    m=M['Servo_Plate_Left']+M['Servo_Frame_Left']; m=max(m.decompose(),key=lambda z:z.volume()); sh=M['Side_Left']; import scipy.spatial as sp; sv=np.asarray(sh.to_mesh().vert_properties)[:,:3]; tr=sp.cKDTree(sv)
    run('servo plate + frame, stalled',m,.9,lambda p:(p[:,0]>84)&(tr.query(p)[0]<1.6),lo,X)
if case=='ear':
    box=mf.Manifold.cube([40,75,75]).translate([85,-10,-45]); m=max((M['Jaw']^box).decompose(),key=lambda z:z.volume()); b=m.bounding_box(); edge=lambda p:(p[:,1]>b[4]-1.2)|(p[:,2]<b[2]+1.2)
    f=np.array([0,*(FC*n)]); D0=np.array(A['D']); run('face ear, jammed shut, %.0f N at C'%FC,m,.9,edge,[(near(C0,2.4,109),f)],np.array([0,.078,-.997])); run('face ear, 10 N sideways at C',m,.9,edge,[(near(C0,2.4,109),(10,0,0))],np.array([0,.078,-.997]))
