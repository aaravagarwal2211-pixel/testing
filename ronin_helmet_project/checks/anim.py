"""The face opening, as a moving picture.   python3 anim.py [out_folder]"""
from hw import *
import view; from PIL import Image
out=sys.argv[1] if len(sys.argv)>1 else RESULTS; os.makedirs(out,exist_ok=True); g=(150,153,150); dk=(95,97,97); mir=lambda m:m.mirror([1,0,0])
skip=('servo','fan','flash','Electronics','Nano','nut','washer','Glasses','Fan','Strap','Servo'); still=[arr(q)+(dk if k=='Rail' else g,) for k,m in fix.items() if not k.startswith(skip) for q in ([m.simplify(.08)]+([mir(m.simplify(.08))] if k not in('Rear','Nape') else []))]
def frame(d):
    L=list(still)
    for k,m in pose_all(d).items():
        if k in('Jaw','Brow'): L.append(arr(m.simplify(.08))+(g,))
        elif k in('Link_Servo','Link_Guide'): L+=[arr(q)+(dk,) for q in(m,mir(m))]
    return view.render(L,52,8,(620,620),1.45,(0,75,35),ss=2)
u=np.linspace(0,1,9); e=u*u*(3-2*u); ds=list(33*e)+list(33+68*np.linspace(0,1,15)**2*(3-2*np.linspace(0,1,15)))[1:]
F_=[frame(float(d)) for d in ds]; seq=F_+F_[::-1][1:-1]; dur=[60]*len(seq); dur[8]=350; dur[len(F_)-1]=1200; dur[-1]=60; dur[0]=900
pal=F_[0].quantize(64); seq=[q.quantize(palette=pal,dither=0) for q in seq]; seq[0].save(out+'/opening.gif',save_all=True,append_images=seq[1:],duration=dur,loop=0,optimize=True)
w=Image.new('RGB',(1860,620)); [w.paste(F_[i],(620*j,0)) for j,i in enumerate((0,8,22))]; w.save(out+'/opening_steps.png'); print(len(seq),'pictures')
