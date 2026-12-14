"""Render a hand-dressed room template into game layers.
blender -b -P pipeline/room_render.py -- <room_module> <out_dir> [--quick] [--samples N]
Writes <out_dir>/<room>/backdrop.png, backdrop_n.png, foreground.png, foreground_n.png, pieces/<name>.png (+_n), room.json.
Coordinates in room.json are pixels of the full-size images (80 px/m; the game draws at 0.5)."""
import bpy, sys, os, json, math, importlib
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "rooms")]
import rig
argv = sys.argv[sys.argv.index("--") + 1:]; rid, out = argv[0], argv[1]
quick = "--quick" in argv; PPM = 40.0 if quick else 80.0
SAMP = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else (16 if quick else 160)
rig.reset()
for o in list(bpy.data.objects):
    if o.type == "LIGHT": bpy.data.objects.remove(o)
import _room as K
mod = importlib.import_module(rid); R = mod.make(K)
sc = bpy.context.scene; cam = sc.camera
# haze inside the room only + faint cold ambient
hz = K.cube((0, 0, R.wh / 2), (R.sx, R.sy, R.wh), K.void, bevel=0)
vm = bpy.data.materials.new("vol"); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = getattr(mod, "HAZE", 0.008); pv.inputs["Anisotropy"].default_value = 0.4
nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"]); hz.data.materials.clear(); hz.data.materials.append(vm)
amb = bpy.data.lights.new("amb", "SUN"); amb.energy = 0.07; amb.color = (0.5, 0.55, 0.75)
ao = bpy.data.objects.new("amb", amb); sc.collection.objects.link(ao); ao.rotation_euler = (math.radians(50), 0, math.radians(-30))
kl = bpy.data.lights.new("key", "AREA"); kl.energy = 6 * R.sx * R.sy; kl.size = R.sx * 0.6; kl.color = (1.0, 0.8, 0.6)
ko = bpy.data.objects.new("key", kl); sc.collection.objects.link(ko); ko.location = (R.hx + 2, -R.hy - 2, 6)
ko.rotation_euler = (Vector((0, 0, 0)) - ko.location).to_track_quat("-Z", "Y").to_euler()
# camera fit to the room box
e = math.radians(30); cam.location = Vector((40 * math.cos(e) * 0.7071, -40 * math.cos(e) * 0.7071, 40 * math.sin(e))); bpy.context.view_layer.update()
rv, uv = cam.matrix_world.col[0].xyz, cam.matrix_world.col[1].xyz
pts = [Vector((x, y, z)) for x in (-R.hx - 0.75, R.hx + 0.75) for y in (-R.hy - 0.75, R.hy + 0.75) for z in (0, R.wh + 0.6)]
rs = [(p - cam.location).dot(rv) for p in pts]; us = [(p - cam.location).dot(uv) for p in pts]
Wm, Hm = max(rs) - min(rs), max(us) - min(us); S = max(Wm, Hm)
cam.data.ortho_scale = S; cam.data.shift_x = (max(rs) + min(rs)) / 2 / S; cam.data.shift_y = (max(us) + min(us)) / 2 / S
W, H = int(round(Wm * PPM)), int(round(Hm * PPM)); sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.film_transparent = True; sc.cycles.samples = SAMP; sc.cycles.volume_bounces = 1; sc.cycles.max_bounces = 6
sc.cycles.volume_step_rate = 4; sc.cycles.sample_clamp_indirect = 3; sc.cycles.sample_clamp_direct = 12; sc.cycles.blur_glossy = 1.0
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.15
bpy.context.view_layer.update()
def px(p): v = world_to_camera_view(sc, cam, Vector(p)); return [round(v.x * W, 1), round((1 - v.y) * H, 1)]
# normal-map material (camera space, OpenGL/Godot convention)
nm = bpy.data.materials.new("nrm"); nm.use_nodes = True; N = nm.node_tree.nodes; N.remove(N["Principled BSDF"])
g = N.new("ShaderNodeNewGeometry"); vt = N.new("ShaderNodeVectorTransform"); vt.vector_type = "NORMAL"; vt.convert_from = "WORLD"; vt.convert_to = "CAMERA"
ma = N.new("ShaderNodeVectorMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = (0.5, 0.5, -0.5); ma.inputs[2].default_value = (0.5, 0.5, 0.5)
em = N.new("ShaderNodeEmission"); L = nm.node_tree.links.new; L(g.outputs["Normal"], vt.inputs[0]); L(vt.outputs[0], ma.inputs[0]); L(ma.outputs[0], em.inputs[0]); L(em.outputs[0], N["Material Output"].inputs[0])
renderables = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o != hz]
piece_objs = {n: [o for o in p["objs"] if o.type in ("MESH", "CURVE")] for n, p in R.pieces.items()}
in_piece = {o.name for v in piece_objs.values() for o in v}; fore = {o.name for o in R.fore if o.type in ("MESH", "CURVE")}
D = os.path.join(out, rid); os.makedirs(os.path.join(D, "pieces"), exist_ok=True)
def shoot(path, visible, border=None, haze=False):
    for o in renderables: o.visible_camera = o.name in visible
    hz.hide_render = not haze; r = sc.render
    r.use_border = border is not None; r.use_crop_to_border = border is not None
    if border: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = border
    r.filepath = path + ".png"; bpy.ops.render.render(write_still=True)
    vl = sc.view_layers[0]; vt_, lk, sm = sc.view_settings.view_transform, sc.view_settings.look, sc.cycles.samples
    hz.hide_render = True; vl.material_override = nm; sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"; sc.cycles.samples = 6
    r.filepath = path + "_n.png"; bpy.ops.render.render(write_still=True)
    vl.material_override = None; sc.view_settings.view_transform = vt_; sc.view_settings.look = lk; sc.cycles.samples = sm
base = {o.name for o in renderables if o.name not in in_piece and o.name not in fore}
shoot(os.path.join(D, "backdrop"), base, haze=True)
if fore: shoot(os.path.join(D, "foreground"), fore)
def foot(objs):
    xs, ys = [], []
    for o in objs:
        for c in o.bound_box: w = o.matrix_world @ Vector(c); xs.append(w.x); ys.append(w.y)
    return min(xs), max(xs), min(ys), max(ys)
pieces = []
for n, objs in piece_objs.items():
    allp = [px(o.matrix_world @ Vector(c)) for o in objs for c in o.bound_box]
    x0 = max(0, min(p[0] for p in allp) - 4); x1 = min(W, max(p[0] for p in allp) + 4); y0 = max(0, min(p[1] for p in allp) - 4); y1 = min(H, max(p[1] for p in allp) + 4)
    shoot(os.path.join(D, "pieces", n), {o.name for o in objs}, border=(x0 / W, x1 / W, 1 - y1 / H, 1 - y0 / H))
    fx0, fx1, fy0, fy1 = foot(objs); poly = [px((fx0, fy0, 0)), px((fx1, fy0, 0)), px((fx1, fy1, 0)), px((fx0, fy1, 0))]
    pieces.append(dict(name=n, image="pieces/%s.png" % n, normal="pieces/%s_n.png" % n, pos=[int(x0), int(H - (1 - y0 / H) * H) if False else int(y0)],
                       sort_y=max(p[1] for p in poly), collision=poly, closed_for_door=R.pieces[n]["closed_for"]))
# doors, spawns, prop slots, lights
doors = []
for i, d in enumerate(R.doors):
    c = R.wpos(d["side"], d["t"]); inward = {"nw": (1, 0), "ne": (0, -1), "sw": (0, 1), "se": (-1, 0)}[d["side"]]
    doors.append(dict(id=i, side=d["side"], pos=px(c), width_px=round(d["width"] * PPM), inward=px((c.x + inward[0], c.y + inward[1], 0))))
foots = [foot(o) for o in piece_objs.values() if o]
def free(x, y, m):
    if any(f[0] - m < x < f[1] + m and f[2] - m < y < f[3] + m for f in foots): return False
    return all((Vector((x, y, 0)) - R.wpos(d["side"], d["t"])).length > 2.2 for d in R.doors)
grid = [(x * 1.5, y * 1.5) for x in range(-int(R.hx / 1.5), int(R.hx / 1.5) + 1) for y in range(-int(R.hy / 1.5), int(R.hy / 1.5) + 1)
        if abs(x * 1.5) < R.hx - 1.0 and abs(y * 1.5) < R.hy - 1.0]
spawns = [px((x, y, 0)) for x, y in grid if free(x, y, 0.7)]
slots = [px((x, y, 0)) for x, y in grid if free(x, y, 0.9) and (abs(x) > R.hx - 2.6 or abs(y) > R.hy - 2.6)]
lights = []
for l in R.lights:
    p = l["obj"].location; lights.append(dict(pos=px((p.x, p.y, 0)), height_px=round(p.z * math.cos(e) * PPM), color=list(l["color"]),
                                            energy=round(l["energy"] / 100, 2), radius_px=round(l["radius_m"] * PPM), flicker=l["flicker"]))
meta = dict(id=rid, size_px=[W, H], ppm=PPM, world_scale=0.5, tags=R.tags, backdrop="backdrop.png", backdrop_normal="backdrop_n.png",
            foreground="foreground.png" if fore else None, foreground_normal="foreground_n.png" if fore else None,
            floor_polygon=[px((-R.hx, -R.hy, 0)), px((R.hx, -R.hy, 0)), px((R.hx, R.hy, 0)), px((-R.hx, R.hy, 0))],
            collision_polygons=[p["collision"] for p in pieces if p["closed_for_door"] is None], pieces=pieces, door_slots=doors,
            spawn_points=spawns, prop_slots=slots, hazards=R.hazards, lights=lights, ambient=list(R.ambient))
json.dump(meta, open(os.path.join(D, "room.json"), "w"), indent=1)
print("ROOM", rid, W, H, len(pieces), "pieces")
