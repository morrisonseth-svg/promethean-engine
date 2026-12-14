"""Small ossuary chamber: bone-stacked walls, skull piles, sealed sarcophagus, candle shrines."""
TAGS = ["ingolstadt", "small", "combat"]
def make(K):
    R = K.Room(10, 10, tags=TAGS, seed=11)
    R.door("nw", 0.5); R.door("ne", 0.5); R.door("sw", 0.5); R.door("se", 0.5)
    R.shell([K.flag, K.stone], [K.stone2, K.stone], moss_n=30, rubble_n=80)
    K.bone_wall(R, "nw", 0.05, 0.38); K.bone_wall(R, "nw", 0.62, 0.95); K.bone_wall(R, "ne", 0.05, 0.38); K.bone_wall(R, "ne", 0.62, 0.95)
    K.sarcophagus(R, "sarcophagus", 0.0, 0.8, open_=False)
    K.skull_pile(R, "skulls_a", -3.4, 3.2); K.skull_pile(R, "skulls_b", 3.2, -3.0, 12)
    for p in ((-3.6, -3.4, 0), (3.4, 3.4, 0), (0.0, 2.6, 0)): K.candles(R, *p)
    K.chains(R, "ne", 0.3); K.bones(8, -1.5, -2.0, 0.8)
    K.clutter(R, 50); K.sconce(R, "nw", 0.9); K.sconce(R, "ne", 0.1)
    R.closed_doors([K.stone, K.stone2]); return R
