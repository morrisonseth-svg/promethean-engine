"""Resurrection men's dig: half-opened graves (pit hazards), sacks of bodies, spades and lanterns."""
TAGS = ["ingolstadt", "medium", "combat"]
def make(K):
    R = K.Room(14, 12, tags=TAGS, seed=31)
    R.door("nw", 0.3); R.door("ne", 0.6); R.door("sw", 0.5); R.door("se", 0.4)
    R.shell([K.stone, K.flag], [K.stone2, K.stone], missing=0.12, moss_n=80)
    for (x, y) in ((-3.0, 1.5), (0.5, -1.5), (3.5, 2.5)): K.grave_pit(R, x, y)
    K.spade_and_lantern(R, "dig_a", -1.6, 2.4); K.spade_and_lantern(R, "dig_b", 2.0, -2.6)
    K.corpse_sack(R, "sack_a", -4.5, -2.5); K.corpse_sack(R, "sack_b", 5.0, -0.5)
    K.sarcophagus(R, "tomb", 4.5, 4.0, open_=True); K.barrels(R, "barrels", -5.0, 4.0)
    K.chains(R, "nw", 0.6); K.window_shaft(R, "ne", 0.25, 6000); K.bones(10, 1.0, 3.5, 1.2)
    for p in ((-5.5, -4.5, 0), (5.5, 4.5, 0)): K.candles(R, *p)
    K.clutter(R, 50); K.sconce(R, "nw", 0.9); K.sconce(R, "ne", 0.1)
    R.closed_doors([K.stone, K.stone2]); return R
