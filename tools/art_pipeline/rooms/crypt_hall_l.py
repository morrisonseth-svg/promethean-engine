"""Large pillared burial hall: rows of tombs, two chandeliers, moonlight shafts."""
TAGS = ["ingolstadt", "large", "combat", "elite"]
def make(K):
    R = K.Room(18, 14, tags=TAGS, seed=23)
    R.door("nw", 0.5); R.door("ne", 0.3); R.door("ne", 0.75); R.door("sw", 0.5); R.door("se", 0.5)
    R.shell([K.flag, K.stone2], [K.stone, K.stone2])
    for i, x in enumerate((-4.5, 0.0, 4.5)):
        K.free_pillar(R, "pillar_n%d" % i, x, 2.6); K.free_pillar(R, "pillar_s%d" % i, x, -2.6)
    for i, x in enumerate((-6.5, -2.2, 2.2, 6.5)): K.sarcophagus(R, "tomb%d" % i, x, 4.8 if i % 2 else -4.8, open_=(i == 2))
    K.chandelier(R, -2.2, 0); K.chandelier(R, 2.2, 0); K.window_shaft(R, "nw", 0.25); K.window_shaft(R, "nw", 0.75)
    K.shelf_alcove(R, "ne", 0.52, glow=(1.0, 0.6, 0.3)); K.skull_pile(R, "skulls", 7.4, 5.0)
    for p in ((-8, 5.5, 0), (8, -5.5, 0), (-8, -5.5, 0)): K.candles(R, *p)
    K.bones(10, 1.0, -5.5, 1.0); K.scatter_paper(R, 6)
    K.clutter(R, 70); K.sconce(R, "nw", 0.9); K.sconce(R, "ne", 0.1)
    R.closed_doors([K.stone, K.stone2]); return R
