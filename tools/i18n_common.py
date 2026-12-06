"""Write one language of a board game from a dict: the words file (same name
as English's), play.intent and the OCP .voc. Keys "intent" and "voc" are
lists of lines; everything else goes into the words file, in English's key
order."""
import json
from pathlib import Path


def _files(root):
    en = Path(root) / "locale" / "en-US"
    words = next(p.name for p in en.glob("*.json") if p.name not in ("skill.json", "controlpanel.json"))
    voc = next(p.name for p in en.glob("*_skill.voc"))
    return words, voc


def write(root, lang, data):
    words_name, voc_name = _files(root)
    en = json.loads((Path(root) / "locale" / "en-US" / words_name).read_text(encoding="utf-8"))
    folder = Path(root) / "locale" / lang
    folder.mkdir(parents=True, exist_ok=True)
    words = {k: data[k] for k in en if k in data}
    # the rules page is written by tools/i18n_rules.py, after this
    missing = [k for k in en if k not in data and k not in ("rules_q", "rules_heading", "rules_page")]
    if missing:
        raise SystemExit(f"{lang}: missing {missing}")
    (folder / words_name).write_text(json.dumps(words, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (folder / "play.intent").write_text("\n".join(data["intent"]) + "\n", encoding="utf-8")
    (folder / voc_name).write_text("\n".join(data["voc"]) + "\n", encoding="utf-8")
    print("wrote", lang)
