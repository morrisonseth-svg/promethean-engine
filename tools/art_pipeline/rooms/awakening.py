"""Story room: where the Creature wakes. One slab with torn straps, storm light, Victor's abandoned instruments."""
TAGS = ["ingolstadt", "small", "story"]
HAZE = 0.012
def make(K):
    R = K.Room(10, 10, tags=TAGS, seed=3)
    R.door("se", 0.5)
    R.shell([K.flag, K.stone2], [K.stone, K.stone2], moss_n=20)
    K.slab(R, -0.8, 0.8); K.coil(R, "coil", -3.0, 3.0); K.arc_between((-3.0, 3.0), (-0.8, 0.8), 2.2)
    K.floor_cables((-3.0, 3.0), (-0.8, 0.8)); K.desk(R, "desk", 2.0, 3.8); K.shelf_alcove(R, "nw", 0.3, glow=(0.5, 0.8, 1.0))
    K.window_shaft(R, "ne", 0.3, 9000); K.chart(R, "ne", 0.75); K.scatter_paper(R, 18)
    K.candles(R, 3.6, -3.4, 0, 5)
    K.clutter(R, 50); K.sconce(R, "nw", 0.9); K.sconce(R, "ne", 0.1)
    R.closed_doors([K.stone, K.stone2]); return R
