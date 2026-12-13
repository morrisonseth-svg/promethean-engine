"""Parametric humanoid rig built from primitives. Model faces -Y. Joint rot +X swings a limb backward."""
import rig
def build(p):
    root = rig.empty("root")
    hips = rig.empty("hips", root, (0, 0, p["leg"] * 2 + 0.06))
    J = {"hips": hips}
    sp = rig.empty("spine", hips, (0, 0, 0.05)); J["spine"] = sp
    rig.part("cube", sp, loc=(0, 0, 0.05), scale=(p["hipw"], 0.13, 0.12), material=p["pants"])
    ch = rig.empty("chest", sp, (0, 0, p["torso"] * 0.5)); J["chest"] = ch
    # torso: belly + ribcage under coat
    rig.part("uv_sphere", sp, loc=(0, 0, p["torso"] * 0.3), scale=(p["hipw"] * 1.05, 0.16, p["torso"] * 0.35), segments=14, ring_count=8, material=p["coat"])
    rig.part("uv_sphere", ch, loc=(0, 0.02, p["torso"] * 0.22), scale=(p["shw"] * 0.95, 0.2 * p["bulk"], p["torso"] * 0.32), segments=14, ring_count=8, material=p["coat"])
    if p.get("coat_skirt"):
        rig.part("cone", sp, loc=(0, 0.01, -0.3), radius1=p["hipw"] * 1.35, radius2=p["hipw"] * 1.02, depth=0.55, vertices=12, material=p["coat"])
    sh_z = p["torso"] * 0.42
    nk = rig.empty("neck", ch, (0, -0.02 + p["hunch"] * 0.1, sh_z)); J["neck"] = nk
    rig.part("cylinder", nk, loc=(0, 0, 0.06), scale=(0.07, 0.07, 0.07), vertices=10, material=p["skin"])
    rig.part("torus", nk, loc=(0, 0, 0.05), major_radius=0.072, minor_radius=0.008, material=p["stitch"])
    hd = rig.empty("head", nk, (0, -0.01, 0.13)); J["head"] = hd
    hr = p["head"]
    rig.part("uv_sphere", hd, loc=(0, 0, hr), scale=(hr * 0.88, hr, hr * 1.12), segments=16, ring_count=10, material=p["skin"])
    rig.part("uv_sphere", hd, loc=(0, -hr * 0.35, hr * 0.55), scale=(hr * 0.55, hr * 0.6, hr * 0.45), segments=10, ring_count=6, material=p["skin"])  # jaw
    for sx in (-1, 1):
        rig.part("uv_sphere", hd, loc=(sx * hr * 0.35, -hr * 0.82, hr * 1.1), scale=(hr * 0.17,) * 3, segments=8, ring_count=6, material=p["eye"])
    if p.get("hair"):
        rig.part("uv_sphere", hd, loc=(0, hr * 0.05, hr * 1.22), scale=(hr * 0.97, hr * 1.06, hr * 0.85), segments=14, ring_count=8, material=p["hair"])
        rig.part("cube", hd, loc=(0, hr * 0.75, hr * 0.15), rot=(12, 0, 0), scale=(hr * 0.85, hr * 0.22, hr * 1.25), material=p["hair"])
        for sx in (-1, 1):
            rig.part("cube", hd, loc=(sx * hr * 0.82, -hr * 0.1, hr * 0.6), rot=(0, sx * -6, 0), scale=(hr * 0.16, hr * 0.75, hr * 0.95), material=p["hair"])
    if p.get("scar"):
        rig.part("torus", hd, loc=(0, 0, hr * 1.3), rot=(80, 0, 0), major_radius=hr * 0.85, minor_radius=0.007, material=p["stitch"])
    for s, sx in (("l", 1), ("r", -1)):
        sh = rig.empty("sh_" + s, ch, (sx * p["shw"], 0.02, sh_z - 0.04)); J["sh_" + s] = sh
        rig.part("uv_sphere", sh, scale=(0.085 * p["bulk"],) * 3, segments=10, ring_count=8, material=p["coat"])
        ua = rig.limb("ua_" + s, sh, (0, 0, 0), p["arm"], 0.085 * p["bulk"], 0.07 * p["bulk"], p["sleeve"]); J["ua_" + s] = ua
        fa = rig.limb("fa_" + s, ua, (0, 0, -p["arm"]), p["arm"] * 0.95 * p.get("arm_" + s, 1), 0.065 * p["bulk"], 0.05, p["skin"]); J["fa_" + s] = fa
        rig.part("torus", fa, loc=(0, 0, -p["arm"] * 0.7), major_radius=0.055, minor_radius=0.008, material=p["stitch"])
        rig.part("uv_sphere", fa, loc=(0, -0.01, -p["arm"] * 0.95 * p.get("arm_" + s, 1) - 0.07), scale=(0.055, 0.075, 0.09 * p["hand"]), segments=10, ring_count=6, material=p["skin"])
        th = rig.limb("th_" + s, hips, (sx * p["hipw"] * 0.6, 0, 0), p["leg"], 0.1 * p["bulk"], 0.075, p["pants"]); J["th_" + s] = th
        sn = rig.limb("sn_" + s, th, (0, 0, -p["leg"]), p["leg"], 0.075, 0.06, p["pants"]); J["sn_" + s] = sn
        rig.part("cube", sn, loc=(0, -0.07, -p["leg"] - 0.02), scale=(0.065, 0.14, 0.05), material=p["boot"])
        rig.part("cylinder", sn, loc=(0, 0, -p["leg"] + 0.1), scale=(0.075, 0.075, 0.12), vertices=10, material=p["boot"])
    J["chest"].rotation_euler.x = p["hunch"] * 0.5
    J["neck"].rotation_euler.x = -p["hunch"] * 0.35
    return rig.Rig(root, J)
