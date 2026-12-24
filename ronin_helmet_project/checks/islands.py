"""Spots where a layer starts in mid-air (they need a support).   python3 islands.py"""
from common import *
from multiprocessing import Pool
def job(k,h=0.4):
    P=load_parts(); V,T,u,n=P[k]; f=Q.frame(u); q=Q.turned(man(V,T),f); b=q.bounding_box(); q=q.translate([0,0,-b[2]]); r=[]; prev=q.slice(0.1)
    for z in np.arange(0.1+h,b[5]-b[2],h):
        c=q.slice(float(z)); far=c-prev.offset(0.05,mf.JoinType.Round,2,12)
        if far.area()>.3:
            for i in c.decompose():
                if (i^prev).area()<1e-6 and i.area()>.05: 
                    g=np.concatenate([np.asarray(p) for p in i.to_polygons()]).mean(0); w=np.array([g[0],g[1],z+b[2]])@f; 
                    # how tall until it joins the rest
                    zz=z; t=i
                    while zz<b[5]-b[2]-h:
                        zz+=h; m=[j for j in q.slice(float(zz)).decompose() if (j^t).area()>0]; 
                        if not m or m[0].area()>25*max(i.area(),2): break
                        t=m[0]
                    r.append('   starts in the air at %s, %.1f mm above the bed, joins %.1f mm higher, first layer %.1f mm2'%(np.round(w).astype(int).tolist(),z,zz-z,i.area()))
        prev=c
    return k+(': none' if not r else '\n'+'\n'.join(r))
if __name__=='__main__':
    with Pool(4) as p: print('\n'.join(p.map(job,['Side_Left','Jaw','Crown_Left','Rear','Brow','Nape','Mount_Left','Servo_Frame_Left','Pod_Left','Tab_Left','Fan_Seat_Left','Glasses_Guide','Link_Servo'],1)))
