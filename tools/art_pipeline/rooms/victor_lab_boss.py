"""Boss arena: Victor's great galvanic laboratory. Open centre for the fight, machine at the back."""
TAGS = ["ingolstadt", "large", "boss"]
def make(K):
    R = K.Room(18, 18, wall_h=5.4, tags=TAGS, seed=41)
    R.door("sw", 0.5); R.door("ne", 0.5)
    R.shell([K.flag, K.stone2], [K.stone, K.stone2], moss_n=40)
    K.great_machine(R, -4.5, 4.5)
    for i, (x, y) in enumerate(((-7.0, 0.5), (-2.0, 7.0), (-7.0, -4.0), (4.0, 7.0))): K.coil(R, "coil_%d" % i, x, y)
    K.arc_between((-7.0, 0.5), (-4.5, 4.5), 3.2); K.arc_between((-2.0, 7.0), (-4.5, 4.5), 3.2)
    K.floor_cables((-4.5, 4.5), (0, 0), 6); K.cage(R, "cage_a", 6.5, 6.5); K.cage(R, "cage_b", 7.0, 3.5)
    K.battery(R, -7.0, -7.0); K.desk(R, "desk", 2.5, 7.8); K.slab(R, 6.0, -5.0)
    for t in (0.15, 0.75): K.shelf_alcove(R, "nw", t)
    for t in (0.15, 0.85): K.chart(R, "ne", t)
    K.chandelier(R, 0, 0, 4.2); K.window_shaft(R, "nw", 0.45, 6000)
    for p in ((-8, -8, 0), (8, 8, 0), (8, -8, 0)): K.candles(R, *p)
    K.scatter_paper(R, 20)
    K.clutter(R, 70); K.sconce(R, "nw", 0.9); K.sconce(R, "ne", 0.1)
    R.closed_doors([K.stone, K.stone2]); return R
