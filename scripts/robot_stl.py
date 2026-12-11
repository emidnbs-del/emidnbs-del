"""Erzeugt assets/robot.stl (ASCII) – ein kleiner Roboter für den 3D-Viewer in der README."""
import math, os
facets = []
def tri(a, b, c):
    u = [b[i]-a[i] for i in range(3)]; v = [c[i]-a[i] for i in range(3)]
    n = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0]); l = math.sqrt(sum(k*k for k in n)) or 1
    facets.append(([k/l for k in n], a, b, c))
def box(cx, cy, cz, sx, sy, sz):
    x0, x1, y0, y1, z0, z1 = cx-sx/2, cx+sx/2, cy-sy/2, cy+sy/2, cz-sz/2, cz+sz/2
    v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    for q in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]:
        a, b, c, d = [v[i] for i in q]; tri(a, b, c); tri(a, c, d)
def cyl(p0, p1, r, n=14):
    # Zylinder entlang einer Achse (x, y oder z)
    ax = [i for i in range(3) if p0[i] != p1[i]][0]; o = [i for i in range(3) if i != ax]
    def P(base, ang):
        q = list(base); q[o[0]] += r*math.cos(ang); q[o[1]] += r*math.sin(ang); return tuple(q)
    for i in range(n):
        a1, a2 = 2*math.pi*i/n, 2*math.pi*(i+1)/n
        A0, B0, A1, B1 = P(p0, a1), P(p0, a2), P(p1, a1), P(p1, a2)
        tri(A0, B0, B1); tri(A0, B1, A1); tri(p1, A1, B1); tri(p0, B0, A0)
def sphere(c, r, n=12, m=8):
    P = lambda t, p: (c[0]+r*math.sin(t)*math.cos(p), c[1]+r*math.sin(t)*math.sin(p), c[2]+r*math.cos(t))
    for i in range(m):
        t1, t2 = math.pi*i/m, math.pi*(i+1)/m
        for j in range(n):
            p1, p2 = 2*math.pi*j/n, 2*math.pi*(j+1)/n
            a, b, cc, d = P(t1, p1), P(t2, p1), P(t2, p2), P(t1, p2)
            if i > 0: tri(a, b, d)
            if i < m-1: tri(b, cc, d)

# Füße und Beine
for x in (-9, 9):
    box(x, 3, 2, 12, 18, 4)            # Fuß
    box(x, 0, 14, 8, 8, 20)            # Bein
    cyl((x, -4.5, 14), (x, 4.5, 14), 4.6)  # Kniegelenk
# Becken und Torso
box(0, 0, 26, 30, 14, 6)
box(0, 0, 44, 36, 20, 30)
box(0, -10.5, 46, 22, 1.5, 14)         # Brustpanel
for i, x in enumerate((-6, 0, 6)):
    cyl((x, -11.2, 50), (x, -12.6, 50), 2, 10)   # Knöpfe
box(0, -11.6, 41, 16, 1.2, 3)          # Lüftungsschlitz
# Arme (rechts leicht gewinkelt nach vorn)
for s in (-1, 1):
    sphere((s*21, 0, 54), 5)           # Schulter
    box(s*23, 0, 44, 7, 7, 16)         # Oberarm
    cyl((s*23, -4, 35), (s*23, 4, 35), 4)  # Ellbogen
    box(s*23, -5 if s > 0 else 0, 27 if s < 0 else 33, 6, 6 if s < 0 else 14, 14 if s < 0 else 6)  # Unterarm
    hy, hz = (-13, 33) if s > 0 else (0, 18)
    box(s*23, hy, hz, 8, 6, 6)         # Hand/Greifer
    box(s*21, hy-4, hz, 2.5, 4, 3); box(s*25, hy-4, hz, 2.5, 4, 3)
# Hals und Kopf
cyl((0, 0, 59), (0, 0, 63), 5)
box(0, 0, 73, 26, 20, 20)
for x in (-6, 6):
    cyl((x, -10, 75), (x, -12.5, 75), 3.4, 16)   # Augen
box(0, -10.6, 67, 12, 1.2, 2)          # Mund
for s in (-1, 1):
    cyl((s*13, 0, 73), (s*16, 0, 73), 4, 14)     # Ohren
cyl((0, 0, 83), (0, 0, 92), 1.2, 10)  # Antenne
sphere((0, 0, 94), 2.8)

out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "robot.stl")
L = ["solid robot"]
for n, a, b, c in facets:
    L.append(f"  facet normal {n[0]:.3f} {n[1]:.3f} {n[2]:.3f}\n    outer loop")
    L += [f"      vertex {p[0]:.2f} {p[1]:.2f} {p[2]:.2f}" for p in (a, b, c)]
    L.append("    endloop\n  endfacet")
L.append("endsolid robot")
open(out, "w").write("\n".join(L) + "\n")
print(len(facets), "Facetten →", out)
