#!/usr/bin/env python3
"""Fills the tables of README.template.md from the slicer's results and writes rebuild/README.md, docs/BUILD_GUIDE.html and docs/foam_templates.html (print_pdf.js turns those into PDF).
python3 make_guide.py new_slices.json old_slices.json     (json as written by checks/slice.py)"""
import json, os, re, sys, base64
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.dirname(here); sys.path.insert(0,root+'/checks')
new,old=[json.load(open(f)) for f in sys.argv[1:3]]
num=lambda k:int(re.search(r'_x(\d+)$',k).group(1)) if re.search(r'_x(\d+)$',k) else 1
sec=lambda t:sum(int(a)*dict(d=86400,h=3600,m=60,s=1)[b] for a,b in re.findall(r'(\d+)([dhms])',t)); hm=lambda s:'%d h %02d'%(s//3600,s%3600//60) if s>=3600 else '%d min'%max(1,round(s/60))
import numpy as np; STL=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])
def size(k): v=np.fromfile(root+'/rebuild/print_parts/'+k+'.stl',STL,offset=84)['v'].reshape(-1,3); return '%.0f x %.0f x %.0f'%tuple(np.ptp(v,axis=0))
opt=('Glasses_Guide_Wide','Pocket_Box'); helmet=lambda d:{k:v for k,v in d.items() if not k.startswith(('00_',)+opt)}
def tot(d): return dict(g=sum(num(k)*v['total'] for k,v in d.items()),s=sum(num(k)*v['support'] for k,v in d.items()),t=sum(num(k)*sec(v['time']) for k,v in d.items()),files=len(d),pieces=sum(num(k) for k in d))
T=['| Part | Print | Size, mm | Supports | Filament | Time |','|---|---|---|---|---|---|']; done=set()
order=sorted(new,key=lambda k:(not k.startswith('00_'),k.startswith(opt),-new[k]['total']))
for k in order:
    if k in done: continue
    v=new[k]; n='%d'%num(k); nm=re.sub(r'_x\d+$','',k); o=k.replace('_Left','_Right')
    if '_Left' in k and o in new or '_Right' in k and k.replace('_Right','_Left') in new: done|={k,o,k.replace('_Right','_Left')}; nm=nm.replace('_Left','').replace('_Right','')+', left and right'; n='1 + 1'
    nm=nm.replace('_',' '); nm='**%s**'%nm if k.startswith('00_') else nm+(' (only for 59 to 60 cm heads)' if k.startswith('Glasses_Guide_Wide') else '')
    T.append('| %s | %s | %s | %s | %.*f g | %s |'%(nm,n,size(k),'none' if v['support']<.05 else '%.1f g'%v['support'],0 if v['total']>=10 else 1,v['total'],hm(sec(v['time']))))
a,b=tot(helmet(old)),tot(helmet(new)); x=tot({k:v for k,v in new.items() if k.startswith('Pocket_Box')})
C='\n'.join(['| Same slicer, same settings | Old | New |','|---|---|---|','| Filament | %.0f g | %.0f g |'%(a['g'],b['g']),'| Of that supports | %.0f g | %.0f g |'%(a['s'],b['s']),'| Print time | %.1f h | %.1f h |'%(a['t']/3600,b['t']/3600),'| Print files | %d | %d |'%(a['files'],b['files']),'| Pieces in the helmet, with pins | %d | %d |'%(a['pieces'],b['pieces']),'| Pocket box (new, not in the figures above) | did not exist | %.0f g, %.1f h |'%(x['g'],x['t']/3600)])
test=[v for k,v in new.items() if k in('Servo_Frame_Left','Servo_Plate_Left','Servo_Arm_Left','Push_Rod_x2','Crank_Left','Crank_Cap_x2')]
s=open(here+'/README.template.md').read(); clips=next(num(k) for k in new if k.startswith('Cable_Clip'))
fill=dict(PARTS='\n'.join(T),TOTAL='**Helmet in total: %.0f g, of that %.0f g supports, about %.0f hours.** The times are for the Kobra 3 V2 profile, since no Kobra 4 profile is public for Linux; your slicer will show slightly different ones. All figures use 3 walls and 15 %% infill everywhere; printing the drive parts solid, as advised above, adds about 30 g and 1 hour.'%(b['g'],b['s'],b['t']/3600),COMPARE=C,TEST='%.0f g, %s'%(sum(v['total'] for v in test),hm(sum(sec(v['time']) for v in test))),CLIPS=str(clips),SERVO='about 6 mm free for a 56 cm head, 3 mm for 58 cm and almost nothing for 60 cm')
for k,v in fill.items(): assert '{{%s}}'%k in s,k; s=s.replace('{{%s}}'%k,v)
assert '{{' not in s; open(root+'/rebuild/README.md','w').write(s)
import markdown; css='''@page{size:A4;margin:14mm 13mm}body{font:10.5pt/1.42 "DejaVu Sans",Arial,sans-serif;color:#1d1d1d}h1{font-size:21pt;margin:0 0 6pt}h2{font-size:15pt;margin:18pt 0 6pt;border-bottom:2px solid #444;padding-bottom:3pt;break-after:avoid}h3{font-size:12pt;break-after:avoid}table{border-collapse:collapse;width:100%;font-size:9pt;margin:6pt 0 10pt}th,td{border:1px solid #bbb;padding:3pt 5pt;text-align:left;vertical-align:top}th{background:#ecebe5}tr{break-inside:avoid}img{max-width:100%;max-height:235mm;display:block;margin:6pt auto;break-inside:avoid}code{background:#f1f0ea;padding:0 3px;font-size:9pt}li{margin:3pt 0}'''
h=markdown.markdown(s,extensions=['tables','sane_lists']); h=h.replace('src="exploded.png"','src="../rebuild/exploded.png"').replace('src="drive_positions.png"','src="../rebuild/drive_positions.png"').replace('src="../docs/wiring.png"','src="wiring.svg"')
open(here+'/BUILD_GUIDE.html','w').write('<!DOCTYPE html><meta charset="utf-8"><title>Ronin helmet: build guide</title><style>%s</style>%s'%(css,h))
# foam templates, real size
pads=[('Forehead',80,35,1),('Top, in front of the fans',36,50,1),('Top, behind the fans',90,40,1),('Back',110,55,1),('Nape',100,35,1),('Side, above and behind the ear',45,55,2)]
pos=[(12,30),(100,30),(12,88),(12,136),(12,199),(128,88)]; q=''.join('<rect x="%g" y="%g" width="%g" height="%g" rx="8" fill="none" stroke="#000" stroke-width=".4"/><text x="%g" y="%g" font-size="3.6" text-anchor="middle">%s</text><text x="%g" y="%g" font-size="3.6" text-anchor="middle">%d x %d mm, cut %d</text>'%(x,y,w,l,x+w/2,y+l/2-1,'Top front' if w==36 else 'Side, behind ear' if w==45 else n,x+w/2,y+l/2+4,w,l,c) for (n,w,l,c),(x,y) in zip(pads,pos))
open(here+'/foam_templates.html','w').write('<!DOCTYPE html><meta charset="utf-8"><style>@page{size:A4;margin:0}body{margin:0}</style><svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="296mm" viewBox="0 0 210 296" font-family="DejaVu Sans, Arial"><text x="12" y="16" font-size="5.5" font-weight="700">Foam pads, real size. Print at 100 %%, not "fit to page"</text><text x="12" y="23" font-size="3.6">Stack layers up to the thickness in the build guide. Round the edges on the head side.</text>%s<path d="M12 262h50M12 259v6M62 259v6" stroke="#000" stroke-width=".5"/><text x="12" y="271" font-size="3.6">This line must measure 50 mm on paper.</text></svg>'%q); print(C)
