#!/usr/bin/env python3
"""The parts round the wearer and the wiring: chin strap anchors, electronics tray, pocket box for the battery, wide glasses guides.
ronin_parts.py calls extras(); every size is in EXTRA below (millimetres).  Same axes as ronin_helmet.py."""
import math
import numpy as np
import manifold3d as mf

EXTRA = dict(
    STRAP_W=20.0, STRAP_T=3.2,                      # webbing: width, and height of the slot it runs through
    STRAP_AT=[(-14.0, -40.0)],                      # (F, z) of the anchor on each side: in the lobe behind the ear lobe
    NANO_L=45.4, NANO_W=18.6, NANO_H=5.0,           # Arduino Nano without its box; how high the rims round it stand
    TRAY_AT=(47.0, 0.5), TRAY=(37.0, 48.0),         # lower rear corner (F, z) of the electronics tray on the flat inner wall, and its size
    BATTERY=(76.0, 36.0, 20.0),                     # room for a 2S 1300 mAh LiPo
    REGULATOR=(68.0, 40.0, 22.0),                   # room for an XL4015 board with display and its screws
    BOX_WALL=2.4, SWITCH=20.2,                      # pocket box; hole for a round 10 A rocker switch
)
RND = mf.JoinType.Round
def rect(a, b, c, d, r=0.0):
    q = mf.CrossSection([[(a + r, c + r), (b - r, c + r), (b - r, d - r), (a + r, d - r)]], mf.FillRule.EvenOdd); return q.offset(r, RND, 2, 32) if r > 0 else q
def dot(x, y, r, n=48): return mf.CrossSection.circle(r, n).translate((float(x), float(y)))
def add(*m): return mf.Manifold.batch_boolean(list(m), mf.OpType.Add)
def bevelled(cs, z0, z1, c=0.4):
    """plate with its lower and upper edge chamfered"""
    return add(cs.extrude(z1 - z0 - 2 * c).translate([0, 0, z0 + c]), *[cs.offset(-c + k * c / 4, RND, 2, 32).extrude(c / 4 + 0.004).translate([0, 0, q]) for k in range(4) for q in (z0 + k * c / 4, z1 - (k + 1) * c / 4 - 0.004)])

def strap_anchor(Q, g, shell_field, side, F, z):
    """a loop for 20 mm webbing, glued to the inside of the side wall.  Printed standing on its end, so the pull runs along the layers"""
    E = EXTRA; x = np.arange(70, 125, 0.25); f = Q.at(g, shell_field, np.column_stack([x, np.full_like(x, F), np.full_like(x, z)])); p = np.array([x[np.argmax(f < 0)], F, z]); e = 2.0 * np.eye(3)
    n = -np.array([float(Q.at(g, shell_field, p - k)[0] - Q.at(g, shell_field, p + k)[0]) for k in e]); n = Q.unit(n * [1, 1, 1]); n = n if n[0] < 0 else -n          # out of the wall, towards the head
    down = Q.unit(np.array([0, 0, -1.0]) - n * -n[2]); across = np.cross(n, down); W = E['STRAP_W'] / 2 + 1.0; T = E['STRAP_T']; base = 6.5; top = base + T + 3.4
    prof = rect(-12, 12, -9, base, 1.0) + mf.CrossSection([[(-12, 0), (12, 0), (6.5, top), (-6.5, top)]], mf.FillRule.EvenOdd).offset(-1.2, RND, 2, 32).offset(1.2, RND, 2, 32)          # (down, out of the wall)
    m = bevelled(prof, -W - 4, W + 4, 0.6); slot = rect(-20, 20, base, base + T, 1.2).extrude(2 * W).translate([0, 0, -W]); m = m - slot
    M = np.column_stack([down, n, np.cross(down, n), p]); m = m.transform(M); b = m.bounding_box()
    near = side ^ mf.Manifold.cube([b[3] - b[0] + 6, b[4] - b[1] + 6, b[5] - b[2] + 6]).translate([b[0] - 3, b[1] - 3, b[2] - 3]); shifts = [near.translate([float(t) for t in -n * d]) for d in (0, 2.0, 4.0, 6.0, 8.0, 10.0)] + [near.translate([float(t) for t in n * 0.12])]
    m = m - add(*shifts); return max(m.decompose(), key=lambda q: q.volume()), np.cross(down, n)

def tray(S):
    """holds the Nano and, beside it, the fan switch (TO-220) - on the flat inner wall in front of the ear, USB socket downwards.  Cable ties pass under it"""
    E = EXTRA; W, H = E['TRAY']; b = 3.2; nw, nl = E['NANO_W'], E['NANO_L']; x0 = 2.2; rim = E['NANO_H']
    m = bevelled(rect(0, W, 0, H, 3.0), 0, b)
    rails = [rect(x0 - 1.8, x0, 1.5, H - 1.0, 0.6), rect(x0 + nw, x0 + nw + 1.8, 1.5, H - 1.0, 0.6), rect(x0 - 1.8, x0 + 4.0, H - 2.6 + 0.8, H - 0.4, 0.6), rect(x0 + nw - 4.0, x0 + nw + 1.8, H - 1.8, H - 0.4, 0.6)]
    ledge = [rect(x0 - 0.5, x0 + 2.0, 1.5, H - 1.0), rect(x0 + nw - 2.0, x0 + nw + 0.5, 1.5, H - 1.0)]          # the Nano's edges lie here, its solder joints hang free
    m = add(m, *[r.extrude(rim + 1.8).translate([0, 0, b - 0.5]) for r in rails], *[r.extrude(2.7).translate([0, 0, b - 0.5]) for r in ledge])
    px = x0 + nw + 1.8 + (W - x0 - nw - 1.8) / 2; post = dot(px, 34.0, 3.6).extrude(5.0).translate([0, 0, b - 0.5]); m = m + post - dot(px, 34.0, 1.25).extrude(20).translate([0, 0, 0.8])          # M3 x 6 holds the switch's metal tab
    ties = [rect(-1, W + 1, y - 2.0, y + 2.0) for y in (9.0, 40.5)]; m = m - add(*[t.extrude(1.6).translate([0, 0, -0.01]) for t in ties])          # grooves for 3 mm ties, on the glued side
    windows = [rect(px - 5.0, px + 5.0, 13.0, 25.0, 1.5)]; m = m - add(*[w.extrude(9) .translate([0, 0, -1]) for w in windows])          # wires come through here
    notch = [rect(x0 - 3, x0 + nw + 3, y - 2.0, y + 2.0) for y in (9.0, 40.5)]; m = m - add(*[t.extrude(20).translate([0, 0, b + 2.2 + 1.7]) for t in notch])          # the ties dip into the rims, so they cannot slide off
    xi = S['RECESS_X'] - S['WALL']; f0, z0 = E['TRAY_AT']; return m.transform(np.array([[0, 0, -1.0, xi - 0.1], [-1.0, 0, 0, f0 + W], [0, 1.0, 0, z0]])), np.array([-1.0, 0, 0])

def pocket_box():
    """box and lid for the battery, the 5 V regulator, the switch and the fuse; it goes in a pocket or on the belt.  Drawn standing on its floor"""
    E = EXTRA; t = E['BOX_WALL']; (bl, bw, bh), (rl, rw, rh) = E['BATTERY'], E['REGULATOR']; L = bl + 22.0; W = bw + 2.0 + rw; H = max(bh, rh) + 3.0; out = rect(-t, L + t, -t, W + t, 5.0)
    m = bevelled(out, 0, H + t, 0.8) - rect(0, L, 0, W, 2.6).extrude(H + 5).translate([0, 0, t])
    m = m + rect(20.0, L + 0.5, bw, bw + 2.0).extrude(12.0).translate([0, 0, t - 0.3])          # low wall between battery and regulator; open at one end for the wires
    corners = [(4.2, 4.2), (L - 4.2, 4.2), (4.2, W - 4.2), (L - 4.2, W - 4.2)]
    posts = add(*[(rect(min(x, 0 if x < L / 2 else L) - 0.2, max(x, 0 if x < L / 2 else L) + 0.2, min(y, 0 if y < W / 2 else W) - 0.2, max(y, 0 if y < W / 2 else W) + 0.2) + dot(x, y, 4.2)).extrude(H - 0.2).translate([0, 0, t - 0.2]) for x, y in corners]) ^ out.extrude(H + t)
    m = m + posts - add(*[dot(x, y, 1.25).extrude(14).translate([0, 0, H + t - 13]) for x, y in corners])
    slits = lambda y0, y1, x0, x1, z0, hgt: [mf.Manifold.cube([3.0, y1 - y0, hgt]).translate([x, y0, z0]) for x in np.arange(x0, x1, 6.5)]
    m = m - add(*slits(W - 1, W + t + 1, 30, L - 14, t + 5, 12.0))          # air for the regulator, in the long wall beside it
    yc = bw + 2 + rw / 2 - 4; m = m - mf.Manifold.cylinder(t + 2, E['SWITCH'] / 2, E['SWITCH'] / 2, 96).rotate([0, 90, 0]).translate([-t - 1, yc, t + H / 2 - 0.4])          # switch in the short wall
    m = m - mf.Manifold.cylinder(t + 2, 3.2, 3.2, 32).rotate([0, 90, 0]).translate([-t - 1, 16.0, t + H / 2])          # cable to the helmet; tie a knot or a cable tie inside
    lid = bevelled(out, 0, t, 0.6) + (rect(0.3, L - 0.3, 0.3, W - 0.3, 2.4) - rect(2.0, L - 2.0, 2.0, W - 2.0, 1.5) - add_cs([rect(x - 4.8, x + 4.8, y - 4.8, y + 4.8) for x, y in corners])).extrude(2.2).translate([0, 0, t - 0.2])
    lid = lid - add(*[dot(x, y, 1.7).extrude(9).translate([0, 0, -1]) for x, y in corners] + [mf.Manifold.cylinder(1.7, 3.3, 1.6, 48).translate([x, y, -0.01]) for x, y in corners]) - add(*[mf.Manifold.cube([3.0, 26.0, 9]).translate([x, bw + 2 + 8, -1]) for x in np.arange(30, L - 14, 6.5)])
    loops = [rect(L / 2 + s * 24 - 13, L / 2 + s * 24 + 13, y - 2.2, y + 2.2, 1.0) for s in (-1, 1) for y in (12.0, 28.0)]          # slots in the lid for a belt or hook-and-loop strap
    return m, lid - add(*[q.extrude(9).translate([0, 0, -1]) for q in loops])
def add_cs(q): return mf.CrossSection.batch_boolean(list(q), mf.OpType.Add)

def extras(Q, R, S, g, F, parts):
    """name: [solid at its place on the left side, print direction, how many]"""
    out = {}; up = np.array([0, 0, 1.0]); mir = lambda m: m.mirror([1, 0, 0])
    a, d = strap_anchor(Q, g, F['shell'], parts['Side_Left'][0], *EXTRA['STRAP_AT'][0]); out['Strap_Anchor_Left'] = [a, d, 1]; out['Strap_Anchor_Right'] = [mir(a), d * [-1, 1, 1], 1]
    t, d = tray(S); out['Electronics_Tray'] = [mir(t), d * [-1, 1, 1], 1]          # on the wearer's right, near the button
    out['Glasses_Guide_Wide'] = [Q.glasses_guide(S, S['GUIDE_X'] + 3.0), np.array([0, 1.0, 0]), 2]          # instead of the normal ones, for heads of 59 to 60 cm
    b, l = pocket_box(); out['Pocket_Box'] = [b, up, 1]; out['Pocket_Box_Lid'] = [l, up, 1]
    return out
