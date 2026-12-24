"""The drive of the left side in its three positions, seen from inside the helmet.   python3 pic_drive.py [out_folder]"""
from common import *
from PIL import Image,ImageDraw; from view import font
S=R.SIZES; P_,A_,U,W,_=Q.drive_frame(S); C=np.array(R.PIVOTS['C']); s,l,w=S['BIG_SHAFT'],S['BIG_L'],S['BIG_W']/2; k=5.4; WW,HH=560,640; out=sys.argv[1] if len(sys.argv)>1 else RESULTS; os.makedirs(out,exist_ok=True); ims=[]
for t,q in (('Shut:  c',0.),('End of the push:  m',Q.servo_angle(S,33.)),('Open:  o',S['SERVO_SWING'])):
    im=Image.new('RGB',(WW*2,HH*2),(244,243,239)); d=ImageDraw.Draw(im); f=lambda p:(2*(WW/2+(p[0]-58)*k),2*(HH/2+20-(p[1]-93)*k))
    def poly(cs,c): [d.polygon([f(p) for p in g],fill=c,outline=(40,40,40)) for g in cs.to_polygons()]
    def dot(p,r,c=(40,40,40)): x,y=f(p); d.ellipse([x-r*k*2,y-r*k*2,x+r*k*2,y+r*k*2],fill=c)
    d.polygon([f(P_+a*U+b*W) for a,b in((-s,-w),(l-s,-w),(l-s,w),(-s,w))],fill=(190,205,220),outline=(60,60,60)); cr,rod,arm=Q.drive_shapes(S,float(q)); deg=float(np.interp(q,Q.drive_solve(S)['servo'],Q.drive_solve(S)['crank'])); poly(cr,(226,130,120)); poly(rod,(236,190,110)); poly(arm,(130,170,210)); tip=A_+Q.drive_tip(S,deg)
    for p in (P_,A_,tip,P_+Q.arm_tip(S,float(q))): dot(p,1.7)
    d.text((28,22),t,fill=(30,30,30),font=font(44)); d.text((28,HH*2-62),'servo %.0f, crank %.0f degrees'%(q,deg),fill=(80,80,80),font=font(32))
    for p,n in ((P_,'servo'),(A_,'crank')): x,y=f(p); d.text((x-40,y+(66 if n=='servo' else 158)),n,fill=(20,20,20),font=font(30))
    d.text((WW*2-330,HH*2-110),'front of helmet  >',fill=(80,80,80),font=font(30)); ims.append(im)
r=Image.new('RGB',(WW*6,HH*2)); [r.paste(i,(j*WW*2,0)) for j,i in enumerate(ims)]; r.resize((WW*3,HH),Image.LANCZOS).save(out+'/drive_positions.png')
