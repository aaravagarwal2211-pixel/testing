"""Slices every part alone with Anycubic Slicer Next (macOS) for the Kobra 4: 0.4 nozzle, 0.2 mm, PLA, 3 walls, 15 % infill, tree supports, critical regions only.
python3 slice.py [file.stl ...]      other settings: SET='{"support_critical_regions_only":"0"}' python3 slice.py        jobs at once: N=3"""
import sys,json,os,re,subprocess,time,glob,shutil
from concurrent.futures import ThreadPoolExecutor
from common import *
A='/Applications/AnycubicSlicerNext.app/Contents/'; EXE=A+'MacOS/AnycubicSlicerNext'; Pf=A+'Resources/profiles/Anycubic'; PRN='Anycubic Kobra 4 0.4 nozzle'
if 'ORCA_BIN' in os.environ:          # Linux, or another OrcaSlicer: ORCA_BIN=program, ORCA_PROFILES=folder .../profiles/Anycubic.  Its files have no Kobra 4, so the Kobra 3 V2 is used with a 260 mm bed
    EXE=os.environ['ORCA_BIN']; Pf=os.environ['ORCA_PROFILES']; PRN='Anycubic Kobra 3 V2 0.4 nozzle'
if not os.path.exists(EXE): sys.exit('no slicer found here (AnycubicSlicerNext, or ORCA_BIN and ORCA_PROFILES): skipped')
files=[f for f in sys.argv[1:] if f.endswith('.stl')] or [f for f in sorted(glob.glob(PRINT+'/*.stl'))]; OUT=CACHE+'/sliced'
os.environ.setdefault('SET','{"support_critical_regions_only":"1"}')
def flat(kind,name):
    idx={os.path.basename(f)[:-5]:f for f in glob.glob(Pf+'/'+kind+'/**/*.json',recursive=True)}; d=json.load(open(idx[name])); out=flat(kind,d['inherits']) if d.get('inherits') in idx else {}; out.update(d); out.pop('inherits',None); return out
cfg=CACHE+'/slicer_settings'; os.makedirs(cfg,exist_ok=True)
m=flat('machine',PRN); p=flat('process','0.20mm Standard @'+PRN); f=flat('filament','Anycubic PLA @'+PRN)
if 'ORCA_BIN' in os.environ: m.update(printable_area=['0x0','260x0','260x260','0x260'],printable_height='260'); [q.pop('retraction_distances_when_cut', None) for q in (m, f)]
p.update(enable_support='1',support_type='tree(auto)',wall_loops='3',sparse_infill_density='15%'); p.update(json.loads(os.environ.get('SET','{}'))); print('threshold',p.get('support_threshold_angle'),'brim',p.get('brim_type'),p.get('brim_width'),'infill',p.get('sparse_infill_pattern'))
for n,d in(('m',m),('p',p),('f',f)): d['from']='system'; json.dump(d,open(cfg+'/%s.json'%n,'w'))
out=OUT; os.makedirs(out,exist_ok=True)
def one(s):
    k=os.path.basename(s)[:-4]; o=os.path.join(out,k); os.makedirs(o,exist_ok=True); dd=o+'/data'; os.makedirs(dd,exist_ok=True); t=time.time()
    d_=np.fromfile(s,STL,offset=84); lo,hi=d_['v'].reshape(-1,3).min(0),d_['v'].reshape(-1,3).max(0); d_['v']+=np.array([130-(lo[0]+hi[0])/2,130-(lo[1]+hi[1])/2,-lo[2]],np.float32); q_=open(s,'rb').read(84); s=o+'/'+k+'.stl'; open(s,'wb').write(q_+d_.tobytes())          # middle of the bed: the slicer's own arranging refuses parts within 20 mm of the bed size
    a=[EXE,'--load-settings',cfg+'/m.json;'+cfg+'/p.json','--load-filaments',cfg+'/f.json','--datadir',dd,'--arrange','0','--ensure-on-bed','--slice','0','--outputdir',o,s]
    try: r=subprocess.run(a,capture_output=True,text=True,timeout=280)
    except subprocess.TimeoutExpired: return k,None,'too slow'
    g=o+'/plate_1.gcode'
    if not os.path.exists(g): return k,None,(r.stdout+r.stderr)[-300:]
    typ='';e={};ab=0
    for l in open(g,errors='ignore'):
        if l.startswith(';TYPE:') or l.startswith('; FEATURE:'): typ=l.split(':',1)[1].strip()
        elif l.startswith('G1 ') or l.startswith('G2 ') or l.startswith('G3 '):
            q=re.search(r' E(-?[\d.]+)',l)
            if q: e[typ]=e.get(typ,0)+float(q.group(1))
    txt=open(g,errors='ignore').read(); tm=re.search(r'total estimated time: ([^\n;]+)',txt) or re.search(r'estimated printing time[^=]*= ([^\n]+)',txt); w=lambda mm:mm*2.405*1.24/1000; sup=sum(v for a,v in e.items() if 'upport' in a); br=sum(v for a,v in e.items() if a in('Brim','Skirt'))
    return k,dict(total=w(sum(v for v in e.values())),support=w(sup),brim=w(br),time=tm.group(1).strip() if tm else '?',sec=round(time.time()-t)),''
res={}
with ThreadPoolExecutor(int(os.environ.get('N','3'))) as ex:
    for k,d,err in ex.map(one,files): res[k]=d; print('%-34s'%k,('%6.1f g, supports %5.1f, brim %4.1f, %s   (%ds)'%(d['total'],d['support'],d['brim'],d['time'],d['sec'])) if d else 'FAILED '+err,flush=True)
json.dump(res,open(out+'/result.json','w'),indent=1); num=lambda k:int(re.search(r'_x(\d+)$',k).group(1)) if re.search(r'_x(\d+)$',k) else 1
sec=lambda t:sum(int(a)*dict(d=86400,h=3600,m=60,s=1)[b] for a,b in re.findall(r'(\d+)([dhms])',t)); ok=[(num(k),d) for k,d in res.items() if d and not k.startswith('00_')]; print('whole set, with the number of copies, without the joint test: %.0f g, of that supports %.0f g, %.1f h; failed: %s'%(sum(n*d['total'] for n,d in ok),sum(n*d['support'] for n,d in ok),sum(n*sec(d['time']) for n,d in ok)/3600,[k for k,d in res.items() if not d] or 'none'))
