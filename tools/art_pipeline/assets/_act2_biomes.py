"""Act 2 biome definitions: rhine, leipzig, forest, baltic_port, orkney."""
import random, math, _biome as B, _tiles as TL
from _biome import M, cyl, ball, cone, light, T, H, at, along
def _dark(): return M("dk", (0, 0, 0), rough=1, noise=0)

def rhine():  # river bank and quayside by night
    mud = M("rh_mud", (0.09, 0.075, 0.05), scale=3); grass = M("rh_grass", (0.06, 0.08, 0.035), scale=6)
    wst = [M("rh_st%d" % i, (0.12 + .02 * i, 0.12 + .02 * i, 0.11 + .02 * i)) for i in range(3)]
    wat = M("rh_water", (0.02, 0.035, 0.045), rough=0.05, noise=0); wood = [M("rh_wd%d" % i, (0.14, 0.09, 0.05), scale=8) for i in range(2)]
    reed = M("rh_reed", (0.2, 0.17, 0.08), noise=0); rope = M("rh_rope", (0.3, 0.25, 0.15), noise=0); iron = M("rh_iron", (0.1, 0.1, 0.1), rough=0.4, noise=0, metal=0.9)
    fire = M("rh_fire", (1, .6, .2), noise=0, emit=((1, .6, .2), 25))
    def reeds(c, n=14):
        for k in range(n): x, y = random.uniform(-.8, .8), random.uniform(-.8, .8); cyl(c, (x, y, 0.45), 0.015, 0.9, reed, rot=(random.uniform(-.2, .2), random.uniform(-.2, .2), 0), v=4)
    floors = {"floor_bank": lambda c: B.ground(c, mud, [(grass, .4), (mud, .3)], 8), "floor_grass": lambda c: B.ground(c, grass, [(grass, .35)], 6),
              "floor_quay": lambda c: B.grid_floor(c, wst, 3, base=_dark()), "floor_reeds": lambda c: (B.ground(c, mud, [(grass, .3)], 4), reeds(c)),
              "water": lambda c: B.water(c, wat), "water_edge_nw": lambda c: B.water(c, wat, "nw", mud), "water_edge_ne": lambda c: B.water(c, wat, "ne", mud),
              "floor_jetty": lambda c: (B.water(c, wat), B.planks(c, wood, 6))}
    def boat(c):
        b = ball(c, (0, 0, 0.2), (0.7, 1.4, 0.35), wood[0]); TL.box(c, (0, 0, 0.42), (1.1, 2.2, 0.06), wood[1], 0.01)
        for y in (-.4, .4): TL.box(c, (0, y, 0.38), (1.0, 0.2, 0.06), wood[1], 0.01)
    def post(c): cyl(c, (0, 0, 0.6), 0.14, 1.2, wood[0]); cyl(c, (0, 0, 0.9), 0.17, 0.12, rope)
    def lantern_post(c): cyl(c, (0, 0, 1.0), 0.06, 2.0, iron); TL.box(c, (0, -.2, 2.0), (0.2, 0.2, 0.3), iron, 0.01); ball(c, (0, -.2, 1.95), (.08, .08, .1), fire); light(c, (0, -.4, 1.9), 60)
    def nets(c): [ball(c, (random.uniform(-.4, .4), random.uniform(-.4, .4), 0.1), (.4, .3, .12), rope) for _ in range(3)]
    def barrels(c): [cyl(c, (x, y, 0.4), 0.3, 0.8, wood[0]) for x, y in ((-.3, -.2), (.35, .1), (0, .5))]
    return dict(floors=floors, props={"rowboat": boat, "mooring_post": post, "lantern_post": lantern_post, "nets": nets, "barrels": barrels},
                wall=lambda c, s: B.block_wall(c, s, wst), low=lambda c, s: B.block_wall(c, s, wst, keep_rows=2), door=(wood[0], _dark()))

def leipzig():  # Auerbach's cellar: vaulted wine tavern (Faust's haunt)
    brick = [M("lp_br%d" % i, (0.2 + .03 * i, 0.09, 0.06)) for i in range(3)]; plaster = M("lp_pl", (0.15, 0.13, 0.1), scale=3)
    beam = M("lp_beam", (0.08, 0.05, 0.03), scale=10); wood = [M("lp_wd%d" % i, (0.16 - .03 * i, 0.1, 0.06), scale=9) for i in range(3)]
    fl = [M("lp_fl%d" % i, (0.15, 0.13, 0.11)) for i in range(2)]; wine = M("lp_wine", (0.18, 0.02, 0.03), rough=0.1, noise=0)
    pewter = M("lp_pew", (0.4, 0.4, 0.42), rough=0.3, noise=0, metal=1); fire = M("lp_fire", (1, .6, .2), noise=0, emit=((1, .6, .2), 25)); wax = M("lp_wax", (0.6, 0.55, 0.4), noise=0)
    floors = {"floor_planks": lambda c: B.planks(c, wood), "floor_planks_b": lambda c: B.planks(c, wood, 7, 1), "floor_flags": lambda c: B.grid_floor(c, fl, 2, base=_dark()),
              "floor_spill": lambda c: (B.planks(c, wood), ball(c, (0.2, 0, 0.05), (.5, .35, .01), wine))}
    def table(c):
        TL.box(c, (0, 0, 0.8), (1.0, 1.8, 0.08), wood[0], 0.01)
        for x in (-.4, .4):
            for y in (-.8, .8): TL.box(c, (x, y, 0.4), (0.08, 0.08, 0.8), wood[1], 0)
        for k in range(3): cyl(c, (random.uniform(-.3, .3), random.uniform(-.6, .6), 0.92), 0.06, 0.16, pewter)
        cyl(c, (0, 0, 0.9), 0.03, 0.12, wax); cone(c, (0, 0, 1.0), 0.025, 0, 0.06, fire); light(c, (0, 0, 1.3), 40)
    def bench(c): TL.box(c, (0, 0, 0.45), (0.4, 1.8, 0.07), wood[1], 0.01); [TL.box(c, (0, y, 0.22), (0.3, 0.07, 0.45), wood[2], 0) for y in (-.7, .7)]
    def cask(c): cyl(c, (0, 0.1, 0.75), 0.7, 1.5, wood[0], rot=(1.57, 0, 0), v=20); TL.box(c, (0, 0.1, 0.2), (1.2, 1.4, 0.15), beam, 0.01); cyl(c, (0, -0.68, 0.55), 0.05, 0.15, pewter, rot=(1.57, 0, 0))
    def keg_rack(c):
        TL.box(c, (0, 0, 0.5), (0.5, 1.9, 0.08), beam, 0)
        for y in (-.6, 0, .6): cyl(c, (0, y, 0.85), 0.28, 0.6, wood[random.randint(0, 2)], rot=(0, 1.57, 0))
    def chandelier(c): cyl(c, (0, 0, 2.3), 0.5, 0.06, beam, v=16); [ (cyl(c, (0.45 * math.cos(a), 0.45 * math.sin(a), 2.4), 0.03, 0.15, wax), cone(c, (0.45 * math.cos(a), 0.45 * math.sin(a), 2.52), 0.02, 0, 0.06, fire)) for a in [k * 1.257 for k in range(5)]]; light(c, (0, 0, 2.1), 80)
    return dict(floors=floors, props={"tavern_table": table, "bench": bench, "great_cask": cask, "keg_rack": keg_rack, "chandelier": chandelier},
                wall=lambda c, s: B.timber(c, s, plaster, beam), low=lambda c, s: B.timber(c, s, plaster, beam, low=True), door=(beam, _dark()))

def forest():  # Baba Yaga's birch-and-pine forest
    earth = M("fo_earth", (0.06, 0.045, 0.03), scale=4); moss = M("fo_moss", (0.05, 0.07, 0.03), scale=7); leaf = M("fo_leaf", (0.16, 0.08, 0.03), scale=12)
    bark = M("fo_bark", (0.08, 0.06, 0.045), scale=14); birch = M("fo_birch", (0.22, 0.21, 0.19), scale=14); canopy = M("fo_canopy", (0.015, 0.03, 0.018), scale=3)
    rock = M("fo_rock", (0.14, 0.14, 0.13)); bone = M("fo_bone", (0.5, 0.46, 0.38), noise=0); cap = M("fo_cap", (0.4, 0.05, 0.03), noise=0)
    glow = M("fo_glow", (0.5, 0.9, 0.4), noise=0, emit=((0.5, 1.0, 0.4), 4))
    def roots(c):
        for k in range(4): o = cyl(c, (random.uniform(-.6, .6), random.uniform(-.6, .6), 0.04), 0.06, random.uniform(.6, 1.1), bark, rot=(1.5, 0, random.uniform(0, 3))); 
    floors = {"floor_earth": lambda c: B.ground(c, earth, [(leaf, .3), (moss, .3)], 7), "floor_moss": lambda c: B.ground(c, moss, [(moss, .4), (earth, .3)], 6),
              "floor_roots": lambda c: (B.ground(c, earth, [(leaf, .3)], 4), roots(c)), "floor_leaves": lambda c: B.ground(c, leaf, [(leaf, .35), (earth, .25)], 9)}
    def dead_tree(c):
        cyl(c, (0, 0, 1.3), 0.25, 2.6, bark, v=10)
        for k in range(4): a = k * 1.6; cyl(c, (0.5 * math.cos(a), 0.5 * math.sin(a), 2.0 + .2 * k), 0.06, 1.2, bark, rot=(math.cos(a) * 0.9, math.sin(a) * -0.9, 0), v=6)
    def stump(c): cyl(c, (0, 0, 0.3), 0.4, 0.6, bark, v=12); cone(c, (0, 0, 0.08), 0.6, 0.4, 0.16, bark, v=12)
    def mushrooms(c):
        for k in range(8): a = k * 0.785; x, y = 0.6 * math.cos(a), 0.6 * math.sin(a); cyl(c, (x, y, 0.08), 0.03, 0.16, bone, v=6); ball(c, (x, y, 0.17), (.09, .09, .05), cap if k % 2 else glow)
    def boulder(c): ball(c, (0, 0, 0.35), (0.7, 0.55, 0.5), rock); ball(c, (0.4, 0.3, 0.2), (0.35, 0.3, 0.25), moss)
    def bones(c):
        ball(c, (0, 0, 0.12), (.13, .15, .13), bone)
        for k in range(5): cyl(c, (random.uniform(-.4, .4), random.uniform(-.4, .4), 0.04), 0.03, random.uniform(.3, .6), bone, rot=(1.57, 0, random.uniform(0, 3)), v=6)
    return dict(floors=floors, props={"dead_tree": dead_tree, "stump": stump, "mushroom_ring": mushrooms, "boulder": boulder, "bone_pile": bones},
                wall=lambda c, s: B.trees(c, s, random.choice([bark, birch]), canopy), low=lambda c, s: B.trees(c, s, bark, canopy, low=True), door=(bark, _dark()))

def baltic_port():  # plague-struck Hanseatic port
    cob = [M("bp_cob%d" % i, (0.13 + .02 * i, 0.12 + .02 * i, 0.11)) for i in range(3)]; brick = [M("bp_br%d" % i, (0.22, 0.1 + .02 * i, 0.07)) for i in range(3)]
    wood = [M("bp_wd%d" % i, (0.13, 0.09, 0.06), scale=9) for i in range(2)]; dark = _dark(); rope = M("bp_rope", (0.3, 0.25, 0.15), noise=0)
    iron = M("bp_iron", (0.09, 0.09, 0.09), rough=0.4, noise=0, metal=0.9); chalk = M("bp_chalk", (0.45, 0.44, 0.4), noise=0); wat = M("bp_water", (0.02, 0.03, 0.04), rough=0.05, noise=0)
    floors = {"floor_cobble": lambda c: B.grid_floor(c, cob, 6, gap=0.06, h=0.1, base=dark), "floor_cobble_b": lambda c: B.grid_floor(c, cob, 5, gap=0.07, h=0.1, base=dark),
              "floor_dock": lambda c: B.planks(c, wood, 6), "water": lambda c: B.water(c, wat)}
    def crates(c):
        for (x, y, z, s) in ((-.3, -.2, .3, .6), (.35, .1, .3, .6), (0, 0, .85, .5)): TL.box(c, (x, y, z), (s, s, s), random.choice(wood), 0.02)
    def anchor(c): cyl(c, (0, 0, 0.6), 0.05, 1.2, iron); cyl(c, (0, 0, 0.15), 0.05, 0.9, iron, rot=(0, 1.57, 0)); B.cone(c, (-.45, 0, .3), .1, 0, .25, iron); B.cone(c, (.45, 0, .3), .1, 0, .25, iron)
    def rope_coil(c): [cyl(c, (0, 0, 0.04 + .05 * k), 0.35 - .03 * k, 0.05, rope, v=16) for k in range(4)]
    def cart(c):
        TL.box(c, (0, 0, 0.7), (1.0, 1.6, 0.08), wood[0], 0.01); [TL.box(c, (x, 0, 0.9), (0.06, 1.6, 0.35), wood[1], 0) for x in (-.5, .5)]
        for x in (-.55, .55): cyl(c, (x, 0, 0.45), 0.45, 0.08, wood[1], rot=(0, 1.57, 0), v=16)
        for k in range(3): ball(c, (random.uniform(-.3, .3), random.uniform(-.5, .5), 0.85), (.25, .5, .15), M("bp_shroud", (0.35, 0.33, 0.28)))
    def plague_door(c):
        B.block_wall(c, "nw", brick); B.door(c, "nw", wood[0], dark, lambda cc, s: None)
        TL.box(c, at("nw", 0, 1.3, -0.03), along("nw", 0.12, 0.02, 0.8), chalk, 0); TL.box(c, at("nw", 0, 1.45, -0.03), along("nw", 0.6, 0.02, 0.12), chalk, 0)
    def gibbet(c): TL.box(c, (0, 0, 1.4), (0.18, 0.18, 2.8), wood[0], 0.01); TL.box(c, (0, -0.5, 2.7), (0.14, 1.1, 0.14), wood[0], 0.01); cyl(c, (0, -0.95, 2.2), 0.02, 0.9, rope); cyl(c, (0, -0.95, 1.5), 0.25, 0.8, iron, v=8)
    return dict(floors=floors, props={"crates": crates, "anchor": anchor, "rope_coil": rope_coil, "corpse_cart": cart, "plague_door": plague_door, "gibbet": gibbet},
                wall=lambda c, s: B.block_wall(c, s, brick, bw=T / 4, depth=0.4), low=lambda c, s: B.block_wall(c, s, brick, keep_rows=2, bw=T / 4), door=(wood[0], dark))

def orkney():  # bleak Orkney isle: Victor's second workshop
    turf = M("ok_turf", (0.05, 0.06, 0.035), scale=5); heather = M("ok_heather", (0.14, 0.06, 0.1), scale=9); rock = [M("ok_rk%d" % i, (0.15 + .02 * i, 0.15 + .02 * i, 0.14)) for i in range(3)]
    flag = [M("ok_fl%d" % i, (0.12 + .02 * i, 0.12, 0.11)) for i in range(2)]; wood = M("ok_wood", (0.12, 0.08, 0.05), scale=9); iron = M("ok_iron", (0.09, 0.09, 0.09), rough=0.4, noise=0, metal=0.9)
    copper = M("ok_cu", (0.5, 0.26, 0.12), rough=0.3, noise=0, metal=1); arc = M("ok_arc", (0.4, 0.7, 1), noise=0, emit=((0.5, 0.8, 1), 20)); fire = M("ok_fire", (1, .5, .15), noise=0, emit=((1, .5, .15), 25))
    glass = M("ok_glass", (0.3, 0.5, 0.4), rough=0.05, noise=0, emit=((0.2, 0.5, 0.3), 1.5)); kelp = M("ok_kelp", (0.07, 0.08, 0.03), scale=5)
    floors = {"floor_turf": lambda c: B.ground(c, turf, [(heather, .3), (rock[0], .2)], 8), "floor_rock": lambda c: B.ground(c, rock[1], [(r, .4) for r in rock], 9),
              "floor_flags": lambda c: B.grid_floor(c, flag, 2, base=_dark()), "floor_shingle": lambda c: B.ground(c, rock[0], [(r, .12) for r in rock] + [(kelp, .3)], 22)}
    def standing_stone(c): o = TL.box(c, (0, 0, 1.4), (0.7, 0.35, 2.8), rock[1], 0.08, rot=(0.05, 0.04, 0.3))
    def cairn(c): [ball(c, (random.uniform(-.4, .4), random.uniform(-.4, .4), .2 + .15 * k), (.3 - .03 * k, .25, .18), random.choice(rock)) for k in range(7)]
    def lab_bench(c):
        TL.box(c, (0, 0, 0.85), (0.8, 1.8, 0.08), wood, 0.01); [TL.box(c, (x, y, 0.42), (0.07, 0.07, 0.85), wood, 0) for x in (-.33, .33) for y in (-.8, .8)]
        for k in range(4): cyl(c, (random.uniform(-.25, .25), random.uniform(-.7, .7), 1.0), 0.07, 0.25, glass)
    def galvanic_cell(c):  # bank of jars with copper electrodes and an arc
        for x in (-.35, .35):
            for y in (-.35, .35): cyl(c, (x, y, 0.3), 0.18, 0.6, glass); cyl(c, (x, y, 0.7), 0.025, 0.3, copper)
        cyl(c, (0, 0, 0.9), 0.015, 0.8, arc, rot=(0, 1.57, 0.4))
    def brazier(c): cone(c, (0, 0, 0.5), 0.08, 0.3, 0.9, iron); ball(c, (0, 0, 1.0), (.28, .28, .15), fire); light(c, (0, 0, 1.4), 90)
    return dict(floors=floors, props={"standing_stone": standing_stone, "cairn": cairn, "lab_bench": lab_bench, "galvanic_cell": galvanic_cell, "brazier": brazier},
                wall=lambda c, s: B.drystone(c, s, rock), low=lambda c, s: B.drystone(c, s, rock, height=0.6, n=18), door=(wood, _dark()))

FLOORS = {"rhine": ["floor_bank", "floor_grass", "floor_quay", "floor_reeds", "water", "water_edge_nw", "water_edge_ne", "floor_jetty"],
          "leipzig": ["floor_planks", "floor_planks_b", "floor_flags", "floor_spill"], "forest": ["floor_earth", "floor_moss", "floor_roots", "floor_leaves"],
          "baltic_port": ["floor_cobble", "floor_cobble_b", "floor_dock", "water"], "orkney": ["floor_turf", "floor_rock", "floor_flags", "floor_shingle"]}
PROPS = {"rhine": ["rowboat", "mooring_post", "lantern_post", "nets", "barrels"], "leipzig": ["tavern_table", "bench", "great_cask", "keg_rack", "chandelier"],
         "forest": ["dead_tree", "stump", "mushroom_ring", "boulder", "bone_pile"], "baltic_port": ["crates", "anchor", "rope_coil", "corpse_cart", "plague_door", "gibbet"],
         "orkney": ["standing_stone", "cairn", "lab_bench", "galvanic_cell", "brazier"]}
DEFS = {"rhine": rhine, "leipzig": leipzig, "forest": forest, "baltic_port": baltic_port, "orkney": orkney}
