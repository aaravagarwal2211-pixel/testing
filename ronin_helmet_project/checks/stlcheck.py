"""The delivered STL files themselves: closed surface, valid solid, within 250 mm, standing on z = 0.   python3 stlcheck.py"""
from common import *
bad=0
fs=[os.path.relpath(os.path.join(a,f),PRINT) for a,_,b in os.walk(PRINT) for f in b if f.endswith('.stl')]
for f in sorted(fs):
    d=np.fromfile(PRINT+'/'+f,np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),offset=84); v=d['v'].reshape(-1,3); u,i=np.unique(v,axis=0,return_inverse=True); t=i.reshape(-1,3); t=t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
    e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); k=e[:,0].astype(np.int64)*len(u)+e[:,1]; r=e[:,1].astype(np.int64)*len(u)+e[:,0]; ku,kc=np.unique(k,return_counts=True); ru,rc=np.unique(r,return_counts=True); op=0 if len(ku)==len(ru) and (ku==ru).all() and (kc==rc).all() else len(np.setxor1d(ku,ru)); dup=int((kc>1).sum()); m=mf.Manifold(mf.Mesh(u.astype(np.float32),t.astype(np.uint32))); s=np.ptp(u,axis=0); ok=op==0 and m.status().name=='NoError' and s.max()<=250 and abs(u[:,2].min())<.01; bad+=not ok
    print('%-32s %s  open edges %d, edges shared by more than 2 faces %d, pieces %d, largest side %.0f, lowest z %.3f'%(f,'ok ' if ok else 'BAD',op,dup,len(m.decompose()),s.max(),u[:,2].min()))
print('%d files, bad: %d'%(len(fs),bad)); sys.exit(bad>0)
