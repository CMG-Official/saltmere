"""Every number that shapes the world. No Blender in here, so any tool can import it."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD, RENDERS, ASSETS = (os.path.join(ROOT, d) for d in ("build", "renders", "assets"))
SEED = 7
SIZE = 6144.0          # metres on a side; x is east, y is north, z is up
GRID = 1025            # height samples on a side: one every 6 m
SEA = 0.0
CITY_Z = 4.0           # downtown is flat, 4 m above the sea
AVES = [-360 + 90 * i for i in range(9)]       # north-south roads
STREETS = [-280 + 70 * i for i in range(9)]    # east-west roads
AVE_W, ST_W = 11.0, 9.0                        # kerb to kerb
WALK_A, WALK_S = 4.0, 3.5                      # pavements
KERB = 0.14

# name: (x, y, radius, ground height or None to leave the land as it is)
REGIONS = {
    "downtown":  (0, 0, 520, CITY_Z),
    "port":      (980, -430, 330, 3.2),
    "industry":  (1050, 60, 300, 6.0),
    "airport":   (-1500, -330, 620, 7.0),
    "suburbs":   (60, 850, 420, 16.0),
    "village":   (1650, 1250, 260, 58.0),
    "farms":     (1150, 1000, 420, 34.0),
    "forest":    (-1450, 1150, 800, None),
    "mountains": (0, 2500, 900, None),
    "desert":    (2350, -150, 750, None),
    "asylum":    (-2250, 2050, 130, 196.0),     # abandoned mountain hospital
    "hideout":   (2680, 470, 60, 40.0),       # settlement nobody marks on a map
}
# Prefab footprints: width along the street, depth, and rough height. meshes are made in buildings.py.
CITY = {   # name: (w, d, h, weight in the centre, weight at the edge)
    "walkup_a": (15, 22, 19, 3, 6), "walkup_b": (18, 22, 23, 3, 6), "walkup_c": (12, 20, 16, 2, 6),
    "corner_store": (20, 22, 12, 1, 4), "office_a": (26, 24, 42, 5, 2), "office_b": (30, 24, 58, 5, 1),
    "tower_glass": (32, 25, 128, 5, 0), "tower_deco": (30, 25, 104, 4, 0), "tower_slab": (34, 24, 88, 3, 1),
}
