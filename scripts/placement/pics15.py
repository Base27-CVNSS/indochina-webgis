"""Small whole-sheet pictures (1024 px wide) for the rough corners, for the 15 new records, from the tile host (not the IIIF Worker)."""
import json, sys
from pathlib import Path
from vma_place import cut
from vma_place.paths import resolve
S = Path(sys.argv[1]); new = [x["id"] for x in json.loads((S / "list14.json").read_text())]
out = Path(resolve("W/corner-finder/img")); cut.tools(); cut.left = 5000
for sid in new:
    if (out / f"{sid}.jpg").exists(): print("have", sid[:8]); continue
    try: w, h = cut.scan_size(sid)
    except Exception as e: print("NO TILES", sid[:8], str(e)[:90], flush=True); continue
    im = cut.V.fetch_crop_level0(cut.BASE + sid, 0, 0, w, h, 1024, max_workers=4).convert("RGB")
    im.save(out / f"{sid}.jpg", quality=90)
    (out / f"{sid}.info.json").write_text(json.dumps({"id": cut.BASE + sid, "width": w, "height": h, "made": "trial: from the tile host, 1024 px"}))
    print(sid[:8], w, h, im.size, "downloads left", cut.left, flush=True)
