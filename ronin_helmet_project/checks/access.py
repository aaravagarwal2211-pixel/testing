"""Can it be put together?  Pushes the servo with its arm and rod into the frame, the crank into its hole, and a screwdriver to every screw, in the order of the assembly steps.   python3 access.py"""
from hw import *
S0=S; st,rt=Q.insert_pose(S); P0,_,U,W,_=Q.drive_frame(S); wld=lambda q:P0+q[0]*U+q[1]*W; tip,end=wld(st),wld(rt); ang=lambda v:math.atan2(v[1],v[0]); bad=0
def say(ok,t):
    global bad
    bad+=not ok; print(('ok    ' if ok else 'BLOCKED '),t)
# 1. the servo, plate, arm and rod as one piece, straight in from the middle of the helmet
arm=M['Servo_Arm_Left'].transform(T2(ang(tip-P0)-ang(s0),Ps)); arm0=T2(ang(tip-P0)-ang(s0),Ps); shift=tip-(Ps+s0); rot=ang(end-tip)-ang((Ap+t0)-(Ps+s0)); ro=M['Push_Rod'].transform(T2(rot,Ps+s0,shift)); unit=[('arm',arm),('rod',ro),('servo',fix['servo']),('plate',M['Servo_Plate_Left'])]
still={k:M[k] for k in ('Servo_Frame_Left','Side_Left','Crank_Left','Crown_Left','Glasses_Guide') if k in M}; worst=(9,'','',0)
for dx in np.r_[np.arange(0,30,1.0),np.arange(30,71,4.)]:
    for a,m in unit:
        q=m.translate([-float(dx),0,0]).simplify(.02)
        for b,n in still.items():
            if dx==0 and (a,b) in (('plate','Servo_Frame_Left'),): continue
            v=(q^n).volume(); g_=-v if v>.05 else q.min_gap(n,3.0)
            if (a,b)==('plate','Servo_Frame_Left') and g_>=0: continue
            if g_<worst[0]: worst=(g_,a,b,dx)
say(worst[0]>.25,'servo with arm and rod slides into the frame: tightest %.2f %s (%s / %s, %.0f mm before the end)'%(abs(worst[0]),'mm free' if worst[0]>=0 else 'mm3 of overlap',*worst[1:]))
# 1b. then the rod swings down onto the crank
g_=9
for t in np.linspace(0,1,15):
    q=M['Push_Rod'].transform(T2(rot*(1-t),Ps+s0,shift*(1-t))); 
    for n in ('Servo_Frame_Left','Side_Left'): v=(q^M[n]).volume(); g_=min(g_,-v if v>.05 else q.min_gap(M[n],3.0))
say(g_>.2,'rod swings onto the crank: %.2f %s'%(abs(g_),'mm free' if g_>=0 else 'mm3 of overlap'))
cr=M['Crank_Left']; v=max((cr.translate([-float(d),0,0])^M['Side_Left']).volume() for d in np.arange(0,14,.5)); say(v<.3,'crank slides into its hole from inside (touches %.2f mm3)'%v)
# 2. a screwdriver (6 mm bit, 50 mm long, then a 22 mm handle, 90 mm) to every screw.  p = the head, n = the way the head looks
def tool(p,n,r=3.0,l=50.): return cyl(p,n,.3,l,r)+cyl(p,n,l,l+90,11.)
allp=pose_all(0.); inside=[M[k] for k in ('Side_Left','Servo_Frame_Left','Glasses_Guide','Crown_Left','Rear','Nape')]+[mf.Manifold.batch_boolean([M['Side_Left'].mirror([1,0,0])],mf.OpType.Add)]; drv=[fix['servo'],M['Servo_Plate_Left']]
x0_=xb+S['BIG_EARS']+S['BIG_EAR_T']; l_,s_=S['BIG_L'],S['BIG_SHAFT']; jobs=[]
for q in [(-12.0,-14.8),(l_-s_-3,-14.8),(9.0,14.8),(l_-s_-3,14.8)]: jobs.append(('servo plate to frame, u %.0f v %.0f'%q,sd(wld(q),x0_),-X,inside+[fix['servo']]))
jobs.append(('rod to crank',sd(Ap+t0,r0),-X,inside+drv+[M['Servo_Arm_Left']]))
for i,q in enumerate(Q.POD_SCREWS): jobs.append(('ear pod %d, from inside'%(i+1),sd(q,w),-X,inside[1:]+drv+[M['Push_Rod'],M['Crank_Left'],M['Side_Left']]+([Q.mirrored(M_['Electronics_Tray'])] if (M_:=dict((k,man(*v[:2])) for k,v in P.items() if k=='Electronics_Tray')) else [])))
jobs.append(('guide link to jaw (D), from inside',sd(A['D'],x0),-X,inside+drv+[M['Push_Rod'],M['Crank_Left']]))
out=[M['Side_Left'],M['Jaw'],M['Brow'],M['Link_Guide_Left']]
o40=pose_all(40.); jobs.append(('servo link to jaw (C), from outside, pod off, face pushed out to 40 degrees',sd(R.pose(40.)[1],ear),X,[M['Side_Left'],o40['Jaw'],o40['Brow'],o40['Link_Guide']])); jobs.append(('guide link to side (B), from outside',sd(A['B'],x1),X,[M['Side_Left'],M['Link_Servo']]))
for a_ in((1,1),(1,-1),(-1,1),(-1,-1)): jobs.append(('servo link to crank %d %d, from outside'%a_,sd(Ap+7/math.sqrt(2)*np.array(a_),x1),X,out[:3]))
for i,sx in enumerate(Q.RAIL_SCREWS): jobs.append(('rail screw %d, pod on the bench'%(i+1),rc+al*sx-nn*2.7,-nn,[M['Pod_Left'],M['Tab_Left']]))
for nm,p,n,obs in jobs:
    t=tool(np.array(p,float),np.array(n,float)); v=max((t^o_).volume() for o_ in obs); tilt=0
    if v>.05:          # a tilted driver still turns a screw up to about 12 degrees
        for a1_ in np.arange(0,6.28,.52):
            for d_ in (6,12):
                e_=np.array(Q.frame(n))[0]*math.cos(a1_)+np.array(Q.frame(n))[1]*math.sin(a1_); n2=Q.unit(np.array(n)+math.tan(math.radians(d_))*e_); v2=max((tool(np.array(p,float)+.6*np.array(n),n2,2.0)^o_).volume() for o_ in obs)
                if v2<=.05 and not tilt: tilt=d_
    say(v<=.05 or tilt,nm+(': driver goes straight in' if v<=.05 else ': driver goes in tilted by %d degrees (thin shank, 4 mm)'%tilt if tilt else ': %.0f mm3 in the way'%v))
print('%d blocked'%bad); sys.exit(bad>0)
