"""The opening with real bought parts: MG995 servo, screws, nuts, 3010 fan, 26-32 mm flashlight on the rail.
python3 hw.py 0 | 1 | 2 | 3   = a quarter of the 32 positions each (closed to fully open);   python3 hw.py still = gaps to heads of 56, 58, 60 cm, fixed parts.
Other checks import this file for its solids.  Left side only: the helmet is symmetric."""
from common import *
import math,time
from concurrent.futures import ThreadPoolExecutor
S=R.SIZES; P=load_parts()
M={k:man(v[0],v[1]) for k,v in P.items() if not k.endswith('_Right') and k not in('Pin','Cable_Clip')}; X=np.array([1.,0,0]); A=R.PIVOTS; sd=lambda q,x: np.array([x,*q]); w=S['RECESS_X']; x0=w+S['LINK_IN']; x1=x0+S['LINK_THICK']; ear=w+S['EAR_IN']+S['EAR_THICK']; cyl=Q.cylinder
def csk(p,n,L): return cyl(p,n,-L,-1.5,1.5)+cyl(p,n,-1.7,0,1.5,2.95)     # M3 countersunk screw, length L, head flush at p
def hexn(p,n,t=2.4): return mf.Manifold.cylinder(t,5.5/math.sqrt(3),5.5/math.sqrt(3),6).transform(np.column_stack([Q.frame(n).T,np.array(p,float)]))
c0,c1,r0,r1,a0,a1,xb=Q.drive_levels(S); t0=Q.drive_tip(S,0.); Ps=np.array([S['BIG_F'],S['BIG_Z']]); Ap=np.array(A['A'])
face={'Jaw':M['Jaw'],'Brow':M['Brow'],'screw C (M3x6)':csk(sd(A['C'],ear),X,6),'nut D':hexn(sd(A['D'],ear-1.4),X),'screw D (M3x8)':csk(sd(A['D'],x0),-X,8)}
serv={'Link_Servo':M['Link_Servo'],'Crank':M['Crank_Left'],'Crank_Cap':M['Crank_Cap'],'nut C':hexn(sd(A['C'],x0+2.0),-X),'crank screws':mf.Manifold.compose([csk(sd(Ap+q,x1),X,10) for q in [7/math.sqrt(2)*np.array(k) for k in((1,1),(1,-1),(-1,1),(-1,-1))]]),'screw rod-crank (M3x8)':csk(sd(Ap+t0,r0),-X,8)}
guid={'Link_Guide':M['Link_Guide_Left'],'screw B (M3x12)':csk(sd(A['B'],x1),X,12)}
armm={'Servo_Arm':M['Servo_Arm_Left'],'nut arm':hexn(sd(Ps+t0,a0),X)}; rod={'Push_Rod':M['Push_Rod'],'screw rod-arm (M3x8)':csk(sd(Ps+t0,r1),X,8)}
ax,p,q=Q.fan_axes(S); FB=M['Fan_Seat_Left']; zz=np.asarray(FB.to_mesh().vert_properties)[:,:3]@ax; b=zz.min(); T=np.column_stack([np.stack([p,q,ax]).T,ax*(b-10)]); fan=mf.Manifold.cube([30,30,10]).translate([-15,-15,0]).transform(T)
o=np.array([0,0,30.]); H=(np.asarray(FB.to_mesh().vert_properties)[:,:3]-o)@ax; fan=mf.Manifold.cube([30,30,10]).translate([-15,-15,H.min()-10]).transform(np.column_stack([np.stack([p,q,ax]).T,o]))
rc,al,_,nn=R.rail_frame(S); fl=cyl(rc+nn*(8+7+13),al,-50,85,13)+cyl(rc+nn*(8+7+13),al,55,85,16)
fix={k:M[k] for k in M if k not in('Jaw','Brow','Link_Servo','Link_Guide_Left','Crank_Left','Crank_Cap','Servo_Arm_Left','Push_Rod','Servo_Tray_Left')}; fix.update({'servo':Q.big_servo(S),'fan':fan,'flashlight 26-32 mm':fl,'nut B':hexn(sd(A['B'],w-S['WALL']),-X,4.0)})
horn=Q.slab(Q.circle(tuple(Ps),13.0),xb+45.2,xb+47.2)
def T2(rot,piv,sh=(0,0)): c,s=math.cos(rot),math.sin(rot); r=np.array([[c,-s],[s,c]]); t=np.array(piv)-r@np.array(piv)+np.array(sh); return np.array([[1,0,0,0],[0,r[0,0],r[0,1],t[0]],[0,r[1,0],r[1,1],t[1]]],float)
def pose_all(d):
    a,C,D=R.pose(d); C0=np.array(A['C']); B=np.array(A['B']); D0=np.array(A['D']); dr=math.radians(d); g=math.atan2(*(D-B)[::-1])-math.atan2(*(D0-B)[::-1]); tp=Q.drive_tip(S,d)-t0; o={}
    for grp,Tm in ((face,T2(a,C0,C-C0)),(serv,T2(dr,Ap)),(guid,T2(g,B)),(armm,T2(dr,Ps)),(rod,T2(0,(0,0),tp))): o.update({k:m.transform(Tm) for k,m in grp.items()})
    return o
own={frozenset(z) for z in (('Jaw','screw C (M3x6)'),('Jaw','nut D'),('Jaw','screw D (M3x8)'),('Link_Servo','screw C (M3x6)'),('screw C (M3x6)','nut C'),('Link_Guide','screw D (M3x8)'),('nut D','screw D (M3x8)'),('Crank','crank screws'),('Link_Servo','crank screws'),('Link_Servo','Crank'),('Link_Servo','Crank_Cap'),('Crank','Crank_Cap'),('Crank_Cap','crank screws'),('Servo_Arm','screw rod-arm (M3x8)'),('nut arm','screw rod-arm (M3x8)'),('Push_Rod','screw rod-crank (M3x8)'),('screw B (M3x12)','nut B'),('Servo_Arm','servo'),('nut arm','servo'),('Jaw','Brow'))}
hd={h:(lambda B,L,Hh: mf.Manifold.sphere(1.0,128).scale((B/2,L/2,Hh-35)).translate((0,0,35))+mf.Manifold.sphere(1.0,128).scale((65*B/156,75*L/200,65)).translate((0,20,-30)))(*Q.HEADS[h]) for h in (56,58,60)}
if __name__=='__main__':
    st=sys.argv[1]; t=time.time()
    if st=='still':
        inside=['servo','Servo_Plate_Left','Servo_Frame_Left','fan','Fan_Seat_Left','Glasses_Guide','Crown_Left','Side_Left','Rear','Nape','Mount_Left']
        for h,m in hd.items(): print('head %d cm, gaps:'%h,'  '.join('%s %.1f'%(k,m.min_gap(fix[k].simplify(.05),25)) for k in inside if k in fix),' arm/rod/crank %.1f'%min(m.min_gap(z,40) for k,z in pose_all(50.).items() if k in('Servo_Arm','Push_Rod','Crank')))
        ks=list(fix); prs=[(a,b) for i,a in enumerate(ks) for b in ks[i+1:]]; mv=pose_all(0.); 
        with ThreadPoolExecutor(6) as pl: r=[z for z in pl.map(lambda ab:(ab,round((fix[ab[0]]^fix[ab[1]]).volume(),1)),prs) if z[1]>.05]
        print('fixed parts overlapping:',r or 'none')
    else:
        deg=np.unique(np.r_[np.arange(0,36,2.),np.arange(36,R.OPEN_DEG,5.),R.OPEN_DEG])[int(st)::4]; hf=lambda m:m.trim_by_plane([1.,0,0],20.); fx={k:hf(m).simplify(.01) for k,m in fix.items()}; bad=[]; gap={}
        for z in (face,serv,guid,armm,rod):
            for k in z: z[k]=hf(z[k]).simplify(.01)
        def one(d):
            o=pose_all(float(d)); ks=list(o); r=[]
            for i,a in enumerate(ks):
                for b in ks[i+1:]+list(fx):
                    if frozenset((a,b)) in own or (a in armm and b=='servo'): continue
                    grp=[g for g in (face,serv,guid,armm,rod) if a in g and b in g]
                    if grp and d>0: continue
                    n=o.get(b) if b in o else fx[b]; v=(o[a]^n).volume(); r.append((a,b,float(d),v,o[a].min_gap(n,2.0) if v<.05 else -v))
            return r
        with ThreadPoolExecutor(2) as pl:
            for r in pl.map(one,deg):
                for a,b,d,v,g in r:
                    if g<gap.get((a,b),(9,))[0]: gap[(a,b)]=(round(g,2),d)
        s=sorted(gap.items(),key=lambda q:q[1][0]); print('OVERLAP mm3:',['%s / %s %.1f at %.0f'%(*k,-v[0],v[1]) for k,v in s if v[0]<0] or 'none'); print('  close:',['%s / %s %.2f at %.0f'%(*k,*v) for k,v in s if 0<=v[0]<.5][:14])
    print('  %.0fs'%(time.time()-t))
