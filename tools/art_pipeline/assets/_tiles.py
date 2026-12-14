"""Helpers for environment tile sets: each 'anim' is one tile variant; pose_<name> shows only that variant."""
import bpy, rig
T = 128 / (2 ** 0.5 * rig.CFG["ppm"])   # world size (m) of one 128x64 floor tile = 2.263
GROUPS = {}
def group(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); GROUPS[name] = c; return c
def put(o, c):
    for uc in list(o.users_collection): uc.objects.unlink(o)
    c.objects.link(o); return o
def show(name):
    for n, c in GROUPS.items(): c.hide_render = (n != name)
def box(c, loc, size, mat, bevel=0.03, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.active_object; o.scale = [s / 2 for s in size]
    bpy.ops.object.transform_apply(scale=True)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2
    o.data.materials.append(mat); return put(o, c)
def stone(name, color, scale=4.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 10
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].color = (*[x * 0.45 for x in color], 1); r.color_ramp.elements[1].color = (*color, 1)
    nt.links.new(nz.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.5
    nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    return m
