"""Do the slicer's supports really stand under every spot that starts in mid-air?  Run islands.py's search again and look in the sliced files of slice.py.   python3 air_supports.py [Jaw Brow Side_Left ...]"""
import re, subprocess
from common import *
ix=json.load(open(INDEX))['parts']; names=[a for a in sys.argv[1:]] or ['Jaw','Brow','Side_Left']; txt=subprocess.run([sys.executable,HERE+'/islands.py'],capture_output=True,text=True).stdout; spots={}; k=None
for l in txt.splitlines():
    q=re.match(r'\s+starts in the air at \[([-\d., ]+)\], ([\d.]+) mm above',l)
    if q: spots.setdefault(k,[]).append((np.array([float(v) for v in q[1].split(',')]),float(q[2])))
    elif l.strip(): k=l.split(':')[0].strip()
bad=0
for k in names:
    g=CACHE+'/sliced/'+ix[k]['file'][:-4]+'/plate_1.gcode'; up=np.array(ix[k]['up']); Fm=Q.frame(up); sh=np.array(ix[k]['shift']); typ='';z=0.;x=y=0.;S_=[]
    for l in open(g,errors='ignore'):
        if l.startswith(('; FEATURE:',';TYPE:')): typ=l.split(':',1)[1].strip()
        elif l.startswith(';Z:'): z=float(l[3:])
        elif l.startswith('; Z_HEIGHT:'): z=float(l.split(':')[1])
        elif l[:3] in('G1 ','G0 ','G2 ','G3 '):
            a=dict((m[0],float(m[1])) for m in re.findall(r'([XYE])(-?[\d.]+)',l)); nx,ny=a.get('X',x),a.get('Y',y)
            if 'upport' in typ and a.get('E',0)>0 and ('X' in a or 'Y' in a): n=max(1,int(np.hypot(nx-x,ny-y)/.5)); S_+=[(x+(nx-x)*i/n,y+(ny-y)*i/n,z) for i in range(n+1)]
            x,y=nx,ny
    S_=np.array(S_) if S_ else np.zeros((0,3))
    for p,h in spots.get(k,[]):
        q=Fm@p+sh+np.array([130,130,0]); near=S_[(abs(S_[:,2]-q[2])<1.6)] if len(S_) else S_; d=np.hypot(near[:,0]-q[0],near[:,1]-q[1]).min() if len(near) else 99; ok=d<4; bad+=not ok; print('%-10s spot at %s, %.0f mm up (bed height %.1f): %s'%(k,p.astype(int),h,q[2],'support %.1f mm beside or under it'%d if ok else 'NO SUPPORT (nearest %.0f mm)'%d))
print(bad,'spots without support')
