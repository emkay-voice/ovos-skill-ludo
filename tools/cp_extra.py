"""Add the colour order of the board to the control panel page (after meta.py)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent))
from ovos_skill_ludo.engine import ORDERS  # noqa: E402

page = json.loads((ROOT / "controlpanel.json").read_text(encoding="utf-8"))
form = next(b for b in page["blocks"] if b["type"] == "form")
form["fields"] = [f for f in form["fields"] if f["name"] != "order"]
form["fields"].append({"name": "order", "label": "ludo.order", "type": "select", "default": ORDERS[0],
                       "hint": "ludo.order_hint",
                       "options": [{"value": o, "label": f"ludo.order_{i}"} for i, o in enumerate(ORDERS)]})
(ROOT / "controlpanel.json").write_text(json.dumps(page, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
for folder in (ROOT / "locale").iterdir():
    f = folder / "ludo.json"
    if not f.exists():
        continue
    w = json.loads(f.read_text(encoding="utf-8"))
    texts = json.loads((folder / "controlpanel.json").read_text(encoding="utf-8"))
    texts["ludo.order"] = w["cp_order"]["label"]
    texts["ludo.order_hint"] = w["cp_order"]["hint"]
    for i, o in enumerate(ORDERS):
        texts[f"ludo.order_{i}"] = " → ".join(w["colours"][c][0] for c in o.split())
    (folder / "controlpanel.json").write_text(json.dumps(texts, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("order field added")
