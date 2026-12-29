"""Stand-in for the XREAL One glasses (not the Pro), to check that they fit inside.   python3 xreal_one.py file.stl
Outer shape only, built from numbers:  data sheet 167.6 x 148 x 52.4 mm;  side outline, lens block and nose pads from the maker's side picture, scaled to the 52.4 mm;
temple curve, front width and temple thickness from photos taken from above, scaled to the 148 mm;  front outline and temple tips from a third picture through a fitted camera.
Good to about 2 mm, the temple tips to about 4 mm.  Measure your own pair before you trust a gap smaller than that.
Own axes: x = left as you look at the face (as in split_back.py), F = forward (0 = the foremost point of the lenses), z = up (0 = the lower edge of the lenses).  Millimetres.
The socket for the cable is in the end of the wearer's LEFT temple, so at x < 0."""
import math, sys
import numpy as np, manifold3d as mf
CS = mf.CrossSection; RND = mf.JoinType.Round; add = lambda ms: mf.Manifold.batch_boolean(list(ms), mf.OpType.Add)
LONG, WIDE, HIGH = 167.6, 148.0, 52.4; THICK = 8.0          # data sheet; thickness of a temple
EYE = (-29.5, 27.0); HINGE = (70.0, -24.0)          # front of the eye (F, z), level with the middle of the picture; hinge of a temple (x, F)
RIM = [(0, 47.8), (6.1, 48.7), (13.1, 49.7), (19.8, 51.0), (26.4, 51.9), (33, 52.4), (39.7, 52.4), (46.4, 52.0), (53.2, 51.2), (59.9, 49.9), (66.4, 48.8), (70, 47), (71, 43.4), (70, 38.6), (67, 36.5), (66.5, 32.6), (65, 27.1), (62, 21.1), (59, 15), (56, 9), (51.8, 5.1), (47, 2.2), (41.3, .7), (35, 0), (28, .3), (21.6, 1.9), (15, 5.5), (10.5, 10.7), (8.5, 16), (7.5, 21.4), (6.0, 27), (3.5, 31.5), (0, 33)]
ARM = dict(top=[(24, 48.3), (36, 48.6), (52, 49.0), (68, 49.2), (84, 49.6), (100, 49.8), (117, 50.0), (130, 49.7), (138, 48.6), (145, 46.4), (152, 42.6), (159, 36.5), (165, 30.0), (168.8, 24.6)],          # distance behind the front, height: upper and lower edge of a temple
           low=[(161.4, 18.8), (156.5, 26.0), (151, 32.2), (145, 37.0), (138, 40.2), (131, 41.2), (121, 41.6), (117, 41.3), (113, 39.9), (109, 37.3), (105, 34.4), (101, 32.5), (96.6, 32.0), (84, 32.7), (68, 33.3), (52, 34.3), (36, 35.9), (24, 36.6)])
PLAN = [(24, 72.0), (40, 73.4), (60, 74.0), (95, 74.0), (108, 73.4), (120, 71.6), (133, 68.8), (142, 65.0), (150, 60.0), (160, 51.6), (170, 43.2)]          # distance behind the front, outer face of a temple when nobody wears them
PORT = (-165.6, 21.4)          # USB-C socket in the end of the temple (F, z)
smooth = lambda c, r: c.offset(-r, RND, 2, 32).offset(2 * r, RND, 2, 32).offset(-r, RND, 2, 32)
outline = lambda pts: CS([[tuple(map(float, p)) for p in pts]], mf.FillRule.NonZero)
lean = lambda x, z: (HIGH - z) * .165 + 4.5 * (x / 71) ** 2          # the front leans back at the bottom and curves back at the sides
def bent(c, near, far, step=2.5):
    """an outline (x, z) made solid between two surfaces behind the front (functions of x and z)"""
    m = c.extrude(1.0).refine_to_length(step); return m.warp_batch(lambda v: np.stack([v[:, 0], -np.where(v[:, 2] > .5, far(v[:, 0], v[:, 1]), near(v[:, 0], v[:, 1])), v[:, 1]], 1))
def front(grow=0.0):
    """the frame with the lenses, and the lens blocks behind it"""
    c = outline(RIM); c = smooth(c + c.mirror([1, 0]), .8).offset(grow, RND, 2, 32); f = bent(c, lambda x, z: lean(x, z) - grow, lambda x, z: lean(x, z) + 3.4 + grow)
    block = outline([(-64, 47.0), (-40, 51.0), (-20, 50), (0, 46.6), (20, 50), (40, 51.0), (64, 47.0), (63, 37), (56, 35), (54, 24), (48, 17.0), (20, 17.0), (12, 24), (10, 34.5), (-10, 34.5), (-12, 24), (-20, 17), (-48, 17), (-54, 24), (-56, 35), (-63, 37)]).offset(grow, RND, 2, 32); back = lambda x, z: np.minimum(np.interp(z, [15, 17, 36, 48, 53], [9.5, 10.0, 22.5, 21.0, 19.0]), np.interp(np.abs(x), [0, 8, 16, 24, 52, 66], [15.5, 16, 19.5, 22.5, 22.5, 12.5])) + grow
    return f, bent(block, lambda x, z: lean(x, z) + 1.0, lambda x, z: np.maximum(back(x, z), lean(x, z) + 1.6))
def pads(): e = [mf.Manifold.sphere(1.0, 32).scale([4.0, 6.0, 7.6]).rotate([20, 0, 18 * s]).translate([11.0 * s, -28.0, 16.5]) for s in (1, -1)]; return add(e)          # nose pads (soft, on the nose)
def arm(spread=0.0, grow=0.0, dip=0.0):
    """temple at x > 0; spread = degrees that a head pushes it outwards about its hinge, dip = degrees that its hinge is set lower at the back"""
    c = smooth(outline([(-s, z) for s, z in ARM['top'] + ARM['low']]), .8).offset(grow, RND, 2, 32); s, x = np.array(PLAN).T; m = c.extrude(1.0).refine_to_length(2.5)
    slim = lambda f: np.interp(-f, [24, 28, 100, 118, 168], [6.0, THICK, THICK, 7.0, 7.0])
    m = m.warp_batch(lambda v: np.stack([np.interp(-v[:, 0], s, x) + grow - np.where(v[:, 2] > .5, 0, slim(v[:, 0]) + 2 * grow), v[:, 0], v[:, 1]], 1)); m = m if m.volume() > 0 else flip(m)
    m = m.translate([-HINGE[0], -HINGE[1], 0]).rotate([0, 0, spread]).translate([HINGE[0], HINGE[1], 0]); return m.translate([0, -HINGE[1], -43]).rotate([dip, 0, 0]).translate([0, HINGE[1], 43])
def flip(m): q = m.to_mesh(); return mf.Manifold(mf.Mesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts)[:, ::-1].copy()))
def plug(spread=0.0, dip=0.0):
    """USB-C plug of the cable in the temple at x > 0 (elbow plug as supplied), and the first bit of cable"""
    f, z = PORT; x = np.interp(-f, *np.array(PLAN).T) - 3.5; d = np.array([0, -.62, -.785]); base = mf.Manifold.cylinder(3.0, 5.6, 5.6, 32).scale([.62, 1, 1]); body = mf.Manifold.batch_hull([base, base.translate([0, 0, 7.0])]); m = body.rotate([180 - 38, 0, 0]).translate([x, f, z]); cable = mf.Manifold.cylinder(22.0, 2.0, 2.0, 24).rotate([180, 0, 0]).translate([x, f - 5.5, z - 5.0]); m = m + cable
    m = m.translate([-HINGE[0], -HINGE[1], 0]).rotate([0, 0, spread]).translate([HINGE[0], HINGE[1], 0]); return m.translate([0, -HINGE[1], -43]).rotate([dip, 0, 0]).translate([0, HINGE[1], 43])
def joints(spread=0.0, grow=0.0, dip=0.0):
    """end pieces of the frame with the hinges, both sides.  The pictures do not show their exact shape, so it is a hull from the frame to the temple: rather too big than too small"""
    part = lambda m, lo, hi: (m if m.volume() > 0 else flip(m)) ^ mf.Manifold.cube([float(b - a) for a, b in zip(lo, hi)]).translate([float(q) for q in lo]); e = (part(front(grow)[0], (62, -30, 37), (90, 9, 60)) + part(arm(spread, grow, dip), (55, -34, 28), (95, -18, 60))).hull(); return e + e.mirror([1, 0, 0])
def glasses(spread=0.0, grow=0.0, dip=0.0, side=-1):
    """all parts, by name; side = side of the temple with the socket (-1 = as in reality; +1 = mirrored, for checks that work out one half of the helmet only)"""
    f, b = front(grow); fix = lambda m: m if m.volume() > 0 else flip(m); a, p = arm(spread, grow, dip), plug(spread, dip); swap = lambda m, q: m if q > 0 else m.mirror([1, 0, 0])
    return dict(Frame=fix(f), Lens_Blocks=fix(b), Hinges=joints(spread, grow, dip), Temple_Socket=swap(a, side), Temple_Other=swap(a, -side), Nose_Pads=pads(), Plug=swap(p, side))
if __name__ == '__main__':
    G = glasses(); m = add(v for k, v in G.items() if k != 'Plug'); b = np.array(m.bounding_box()); print({k: round(v.volume() / 1000, 1) for k, v in G.items()}, 'cm3;  size', (b[3:] - b[:3]).round(1), 'data sheet', (WIDE, LONG, HIGH))
    if len(sys.argv) > 1:
        import split_back as V; V.Q.write_stl(sys.argv[1], m)
