"""Downloads the photo textures (Poly Haven, CC0: free to use for anything). Skips files that are already there."""
import json, os, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import ASSETS
TEX = {  # our name: (Poly Haven id, resolution)
    "asphalt": ("asphalt_02", "2k"), "pavement": ("concrete_pavement_02", "2k"), "brick_red": ("red_brick_03", "1k"), "brick_dark": ("dark_brick_wall", "1k"), "concrete": ("concrete_wall_006", "1k"),
    "plaster": ("plastered_wall_04", "1k"), "limestone": ("sandstone_blocks_08", "1k"), "stone_wall": ("rock_wall_10", "1k"), "corrugated": ("corrugated_iron_02", "1k"), "rust": ("rusty_metal_02", "1k"),
    "roof_slate": ("roof_slates_02", "1k"), "roof_tile": ("clay_roof_tiles_02", "1k"), "wood": ("wood_planks_grey", "1k"), "bark": ("bark_brown_02", "1k"), "grass": ("leafy_grass", "1k"),
    "forest": ("forrest_ground_01", "1k"), "rock": ("rock_face_03", "2k"), "sand": ("coast_sand_01", "1k"), "snow": ("snow_02", "1k"), "dirt": ("brown_mud_rocks_01", "1k"), "cloth": ("denim_fabric", "1k"), "leather": ("fabric_leather_02", "1k"), "marble": ("marble_01", "1k"), "tiles": ("floor_tiles_06", "1k")}
def get(url, out):
    if os.path.exists(out) and os.path.getsize(out) > 1000: return
    q = urllib.request.Request(url, headers={"User-Agent": "texture-fetch/1.0"}); d = urllib.request.urlopen(q, timeout=120).read(); open(out + ".part", "wb").write(d); os.replace(out + ".part", out)
if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    for name, (pid, res) in TEX.items():
        try:
            f = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.polyhaven.com/files/{pid}", headers={"User-Agent": "texture-fetch/1.0"}), timeout=60))
            for key, short in (("Diffuse", "c"), ("nor_gl", "n"), ("arm", "arm")):
                if key in f: get(f[key][res]["jpg"]["url"], f"{ASSETS}/{name}_{short}.jpg")
                else: print("  no", key, "for", name)
            print("ok", name, flush=True)
        except Exception as e: print("FAILED", name, pid, e, flush=True)
