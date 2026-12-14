"""Ingolstadt crypt extras on the 128x64 grid (pivot = tile centre): corners, door frames, chasm edges, props."""
import bpy, math, random, rig, _tiles as TL, crypt_wall as CW
from mathutils import Vector
NAMES = ["corner_outer", "corner_inner", "door_nw", "door_ne", "chasm_edge_nw", "chasm_edge_ne",
         "slab_table", "tesla_coil", "cage", "candles", "gravestone_a", "gravestone_b"]
SPEC = dict(directions=1, frame_wh=(128, 200), pivot=(64, 164), anims={n: dict(frames=1, fps=1, loop=False) for n in NAMES})
def build():
    T = TL.T; H = CW.H
    st = TL.stone("ex_st", (0.13, 0.12, 0.105)); dark = rig.mat("ex_dark", (0.0, 0.0, 0.0), rough=1)
    iron = rig.mat("ex_iron", (0.09, 0.085, 0.08), rough=0.45, metal=0.9); copper = rig.mat("ex_cu", (0.55, 0.28, 0.12), rough=0.3, metal=1)
    wood = rig.mat("ex_wood", (0.12, 0.07, 0.04), rough=0.8, noise=0.4); arc = rig.mat("ex_arc", (0.4, 0.7, 1), emit=((0.5, 0.8, 1.0), 20))
    wax = rig.mat("ex_wax", (0.6, 0.55, 0.42), rough=0.5); flame = rig.mat("ex_fl", (1, 0.6, 0.2), emit=((1.0, 0.6, 0.2), 25))
    blood = rig.mat("ex_blood", (0.1, 0.01, 0.008), rough=0.2); cloth = rig.mat("ex_sheet", (0.4, 0.38, 0.33), rough=0.9, noise=0.5)
    for i, n in enumerate(NAMES):
        c = TL.group(n); random.seed(i)
        if n == "corner_outer":   # outer corner post where nw and ne walls meet at the front
            TL.box(c, (-T / 2 + 0.1, T / 2 - 0.1, H / 2), (0.7, 0.7, H), st)
        elif n == "corner_inner":  # pillar filling the back corner
            TL.box(c, (-T / 2 + 0.25, T / 2 - 0.25, H / 2), (0.8, 0.8, H), st)
        elif n.startswith("door"):
            side = n[-2:]
            for k in (-1, 1):
                p = (-T / 2 + 0.1, k * 0.75, H / 2) if side == "nw" else (k * 0.75, T / 2 - 0.1, H / 2)
                TL.box(c, p, (0.5, 0.45, H) if side == "nw" else (0.45, 0.5, H), st)
            TL.box(c, (-T / 2 + 0.1, 0, H - 0.3) if side == "nw" else (0, T / 2 - 0.1, H - 0.3), (0.55, 2.0, 0.6) if side == "nw" else (2.0, 0.55, 0.6), st)
            TL.box(c, (-T / 2 + 0.25, 0, 1.15) if side == "nw" else (0, T / 2 - 0.25, 1.15), (0.1, 1.05, 2.3) if side == "nw" else (1.05, 0.1, 2.3), dark, 0)
        elif n.startswith("chasm"):  # floor tile broken away along one edge into darkness
            side = n[-2:]
            for a in range(3):
                for b in range(3):
                    s = T / 3; x, y = (a - 1) * s, (b - 1) * s
                    if (side == "nw" and a == 0) or (side == "ne" and b == 2):
                        continue
                    TL.box(c, (x, y, 0), (s - 0.05, s - 0.05, 0.08), st, 0.025)
                    TL.box(c, (x, y, -1.0), (s - 0.05, s - 0.05, 1.9), dark, 0)
            TL.box(c, (-T / 3, 0, -0.2) if side == "nw" else (0, T / 3, -0.2), (T / 3, T, 0.05) if side == "nw" else (T, T / 3, 0.05), dark, 0)
        elif n == "slab_table":    # dissection slab with a sheeted body and blood
            TL.box(c, (0, 0, 0.45), (0.5, 0.5, 0.9), st); TL.box(c, (0, 0, 0.95), (1.0, 2.1, 0.15), st)
            TL.box(c, (0, 0.1, 1.12), (0.7, 1.7, 0.2), cloth, 0.08)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(0, -0.8, 1.15)); TL.put(bpy.context.active_object, c).data.materials.append(cloth)
            TL.box(c, (0.3, 0.4, 1.035), (0.4, 0.5, 0.01), blood, 0)
        elif n == "tesla_coil":
            bpy.ops.mesh.primitive_cylinder_add(radius=0.4, depth=0.3, location=(0, 0, 0.15)); TL.put(bpy.context.active_object, c).data.materials.append(wood)
            bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=1.6, location=(0, 0, 1.1)); TL.put(bpy.context.active_object, c).data.materials.append(copper)
            for z in range(10):
                bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.015, location=(0, 0, 0.4 + z * 0.14)); TL.put(bpy.context.active_object, c).data.materials.append(copper)
            bpy.ops.mesh.primitive_torus_add(major_radius=0.35, minor_radius=0.12, location=(0, 0, 2.0)); TL.put(bpy.context.active_object, c).data.materials.append(iron)
            for k in range(4):
                bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=0.7, location=(0.4 * math.cos(k), 0.4 * math.sin(k), 2.2), rotation=(random.uniform(-1, 1), random.uniform(-1, 1), 0))
                TL.put(bpy.context.active_object, c).data.materials.append(arc)
        elif n == "cage":
            TL.box(c, (0, 0, 0.05), (1.3, 1.3, 0.1), iron, 0.01); TL.box(c, (0, 0, 2.0), (1.3, 1.3, 0.1), iron, 0.01)
            for k in range(16):
                a = k / 16 * 2 * math.pi; x, y = 0.6 * math.cos(a), 0.6 * math.sin(a)
                bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=1.9, location=(max(-.62, min(.62, x * 1.2)), max(-.62, min(.62, y * 1.2)), 1.0))
                TL.put(bpy.context.active_object, c).data.materials.append(iron)
        elif n == "candles":
            for k in range(7):
                p = (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6)); h = random.uniform(0.15, 0.45)
                bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=h, location=(p[0], p[1], h / 2)); TL.put(bpy.context.active_object, c).data.materials.append(wax)
                bpy.ops.mesh.primitive_cone_add(radius1=0.03, depth=0.1, location=(p[0], p[1], h + 0.06)); TL.put(bpy.context.active_object, c).data.materials.append(flame)
            l = bpy.data.lights.new("cl", "POINT"); l.energy = 40; l.color = (1, 0.65, 0.3); lo = bpy.data.objects.new("cl", l); lo.location = (0, 0, 0.8); c.objects.link(lo)
        elif n.startswith("gravestone"):
            tilt = random.uniform(-0.15, 0.15)
            TL.box(c, (0, 0.2, 0.6), (0.9, 0.22, 1.2), TL.stone("gs%d" % i, (0.16, 0.16, 0.15)), 0.04, rot=(tilt, 0, 0.1))
            if n.endswith("a"):
                bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=0.22, location=(0, 0.2, 1.2), rotation=(1.57 + tilt, 0, 0.1)); TL.put(bpy.context.active_object, c).data.materials.append(TL.stone("gst", (0.16, 0.16, 0.15)))
            else:
                TL.box(c, (0, 0.2, 1.45), (0.12, 0.12, 0.6), iron, 0); TL.box(c, (0, 0.2, 1.55), (0.45, 0.1, 0.1), iron, 0)
            TL.box(c, (0, -0.5, 0.05), (0.9, 1.4, 0.12), TL.stone("dirt", (0.08, 0.06, 0.04), 8), 0.04)
    return rig.Rig(rig.empty("root"), {})
for _n in NAMES: globals()["pose_" + _n] = (lambda n: (lambda r, t: TL.show(n)))(_n)
