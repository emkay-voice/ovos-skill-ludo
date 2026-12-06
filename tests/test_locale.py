"""Every language has every text of English, with the same {fields}, and the
play intents and OCP words. The same file is in every board game of emkay-voice."""
import re
import string

import pytest

from conftest import LANGS, ROOT, WORDS, load

EN = load(ROOT / "locale" / "en-US" / WORDS)


def _keys(d, prefix=""):
    out = set()
    for k, v in d.items():
        out.add(prefix + k)
        if isinstance(v, dict) and k not in ("numbers",):
            out |= _keys(v, prefix + k + ".")
    return out


@pytest.mark.parametrize("lang", LANGS)
def test_same_texts_as_english(lang):
    w = load(ROOT / "locale" / lang / WORDS)
    assert _keys(w) == _keys(EN), sorted(_keys(w) ^ _keys(EN))
    for key, text in EN["say"].items():
        for t in (w["say"][key] if isinstance(w["say"][key], list) else [w["say"][key]]):
            assert {f for _, f, _, _ in string.Formatter().parse(t) if f} <= \
                {f for x in (text if isinstance(text, list) else [text])
                 for _, f, _, _ in string.Formatter().parse(x) if f}, (lang, key, t)


@pytest.mark.parametrize("lang", LANGS)
def test_intents_and_voc(lang):
    folder = ROOT / "locale" / lang
    intent = (folder / "play.intent").read_text(encoding="utf-8").split("\n")
    assert len([i for i in intent if i.strip()]) >= 4
    vocs = list(folder.glob("*_skill.voc"))
    assert vocs and vocs[0].read_text(encoding="utf-8").strip()
    for line in intent:
        assert line.count("(") == line.count(")"), (lang, line)
        assert not re.search(r"[{}]", line), (lang, line)
