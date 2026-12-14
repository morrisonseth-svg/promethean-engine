"""Ingolstadt crypt: Victor's improvised galvanic lab (medium combat room). Matches the approved mock-up."""
TAGS = ["ingolstadt", "medium", "combat"]
def make(K):
    R = K.Room(14, 14, tags=TAGS, seed=7)
    for side in ("nw", "ne", "sw", "se"): R.door(side, 0.5 if side in ("sw", "se") else (0.72 if side == "nw" else 0.25))
    R.shell([K.flag, K.stone2], [K.stone, K.stone2])
    for t in (0.18, 0.45): K.shelf_alcove(R, "nw", t)
    K.chart(R, "ne", 0.62); K.chart(R, "ne", 0.9); K.window_shaft(R, "ne", 0.45); K.chains(R, "nw", 0.05)
    K.slab(R, -1.2, 1.6); K.coil(R, "coil_a", -3.0, 3.3); K.coil(R, "coil_b", 0.6, 3.6); K.arc_between((-3.0, 3.3), (0.6, 3.6))
    K.floor_cables((-1.2, 3.4), (-1.2, 1.6)); K.chandelier(R, -1.2, 1.6)
    K.battery(R, -4.6, -0.8); K.sarcophagus(R, "sarcophagus", 3.6, 3.4); K.bones(9, 3.0, 2.0)
    K.barrels(R, "barrels", 5.0, 0.6); K.desk(R, "desk", 2.0, 5.6)
    for p in ((-5.6, 5.6, 0), (4.8, -1.8, 0), (-2.4, -4.6, 0), (5.5, 5.4, 0)): K.candles(R, *p)
    K.scatter_paper(R); K.bones(6, -5.2, -5.2, 0.5)
    K.clutter(R, 50); K.sconce(R, "nw", 0.9); K.sconce(R, "ne", 0.1)
    R.closed_doors([K.stone, K.stone2])
    return R
