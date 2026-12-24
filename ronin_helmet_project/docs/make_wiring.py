#!/usr/bin/env python3
"""Draws docs/wiring.svg.   python3 make_wiring.py"""
import os
o=[]; R,K,S,F='#c62828','#222222','#e08a00','#2e6fb7'
def box(x,y,w,h,t,sub=(),fill='#ffffff'):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="#444" stroke-width="2"/><text x="{x+w/2}" y="{y+26}" text-anchor="middle" font-size="19" font-weight="700">{t}</text>')
    for i,s in enumerate(sub): o.append(f'<text x="{x+w/2}" y="{y+48+i*19}" text-anchor="middle" font-size="15" fill="#444">{s}</text>')
def line(c,*p,w=4): o.append(f'<polyline points="{" ".join(f"{a},{b}" for a,b in p)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')
def dot(c,x,y): o.append(f'<circle cx="{x}" cy="{y}" r="6" fill="{c}"/>')
def tx(x,y,t,s=15,c='#222',a='start',b=400): o.append(f'<text x="{x}" y="{y}" font-size="{s}" fill="{c}" text-anchor="{a}" font-weight="{b}">{t}</text>')
# zones
for x,w,t in((20,470,'IN THE POCKET BOX'),(560,1020,'IN THE HELMET')): o.append(f'<rect x="{x}" y="60" width="{w}" height="860" rx="14" fill="#f3f1ea" stroke="#bbb" stroke-dasharray="8 6"/>'); tx(x+18,90,t,18,'#666',b=700)
box(50,740,190,120,'Battery',('2S LiPo, 7.4 V','low-voltage alarm','on its white plug'))
box(50,560,190,80,'Fuse 5 A',('close to the battery',)); box(50,390,190,80,'Main switch',('round rocker, 10 A',))
box(50,170,190,130,'Regulator',('XL4015, 5 A','set to 5.2 V BEFORE','connecting the helmet'))
line(R,(110,740),(110,640)); line(R,(110,560),(110,470)); line(R,(110,390),(110,300)); tx(120,350,'IN +',15,R)
line(K,(215,740),(215,690),(280,690),(280,330),(200,330),(200,300)); tx(206,323,'IN −',15,K)
# out to the rails
PY,GY=150,870
line(R,(240,200),(400,200),(400,PY),(1540,PY),w=6); line(K,(240,270),(400,270),(400,GY),(1540,GY),w=6); tx(250,192,'OUT +',15,R); tx(250,292,'OUT −',15,K)
o.append(f'<rect x="505" y="{PY-18}" width="40" height="36" fill="#fff" stroke="#444" stroke-width="2"/><rect x="505" y="{GY-18}" width="40" height="36" fill="#fff" stroke="#444" stroke-width="2"/>')
[tx(525,650+i*19,t,14,'#444','middle') for i,t in enumerate(('one 2-pin','plug (XT30)','so the','cable comes','off'))]
tx(1500,PY-16,'+5.2 V',18,R,'end',700); tx(1262,257,'red',13,R,'end'); tx(1476,258,'brown',13); tx(1150,284,'orange',13,S); tx(1500,GY+30,'GND, one common ground for everything',18,K,'end',700)
# capacitor
line(R,(610,PY),(610,470)); line(K,(610,500),(610,GY)); line(K,(585,470),(635,470),w=5); line(K,(585,500),(635,500),w=5); dot(R,610,PY); dot(K,610,GY); tx(628,462,'+',18,R,b=700); tx(643,480,'1000 µF',15); tx(643,498,'10 V or more',15); tx(643,516,'near the servos',15)
# nano
box(800,330,200,330,'Arduino Nano',(),'#e4eef8')
for y,t in((400,'5V'),(610,'GND')): tx(812,y+5,t,16,b=700)
for y,t in((390,'D10'),(440,'D9'),(520,'D5'),(600,'D2')): tx(988,y+5,t,16,a='end',b=700)
line(R,(800,400),(750,400),(750,PY)); dot(R,750,PY); o.append('<rect x="738" y="255" width="24" height="44" fill="#fff" stroke="#c62828" stroke-width="3"/>'); tx(772,262,'small plug: pull it',15,R,b=700); tx(772,281,'out while the USB',15,R,b=700); tx(772,300,'cable is in',15,R,b=700)
line(K,(800,610),(750,610),(750,GY)); dot(K,750,GY); tx(900,690,'USB socket points down',14,'#555','middle')
# servos
for y,n,pin,ex in((205,'Left servo',390,1060),(345,'Right servo',440,1090)):
    box(1270,y,200,105,n,('MG995 / MG996R','red, brown, orange wires')); 
    line(R,(1270,y+60),(1225,y+60),(1225,PY)); line(K,(1470,y+60),(1515,y+60),(1515,GY)); line(S,(1000,pin),(ex,pin),(ex,y+85),(1270,y+85)); dot(R,1225,PY)
dot(K,1515,GY)
# fans + mosfet
box(1270,490,200,85,'2 fans, 5 V',('3010 size, in parallel',)); line(R,(1270,530),(1225,530),(1225,PY)); 
box(1180,640,190,110,'Fan switch',('IRLZ44N, seen from the','front: gate drain source',)); line(F,(1370,575),(1370,610),(1275,610),(1275,640)); tx(1285,632,'drain',14,F)
line(S,(1000,520),(1110,520),(1110,695),(1180,695)); tx(1116,688,'gate',14); line(K,(1345,750),(1345,GY)); dot(K,1345,GY); tx(1353,772,'source',14)
line(K,(1130,695),(1130,745)); o.append('<rect x="1120" y="745" width="20" height="50" fill="#fff" stroke="#222" stroke-width="3"/>'); line(K,(1130,795),(1130,GY)); dot(S,1130,695); dot(K,1130,GY); tx(1148,790,'10 kΩ, gate to ground',14)
# button
box(860,745,170,70,'Button',('behind the right ear',)); line(S,(1000,600),(1060,600),(1060,780),(1030,780)); line(K,(945,815),(945,GY)); dot(K,945,GY)
# legend
for x,c,t in((40,R,'plus'),(130,K,'ground (minus)'),(310,S,'signal'),(420,F,'switched fan minus')): line(c,(x,960),(x+34,960),w=6); tx(x+42,965,t,15)
tx(650,965,'Plus, ground and servo wires: 20 AWG or thicker. Signal, button and fans: thin jumper wire is fine.',15,'#444')
tx(20,38,'Ronin helmet: wiring',28,b=700)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wiring.svg'),'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 990" font-family="DejaVu Sans, Arial, sans-serif"><rect width="1600" height="990" fill="#fff"/>'+''.join(o)+'</svg>')
