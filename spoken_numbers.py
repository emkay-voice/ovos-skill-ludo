# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The numbers 0-40 as they are said, in every language of emkay-voice, and
numbers_in(): the numbers in what was said, in order ("from seven to eight"
-> [7, 8]). Speech to text writes numbers as digits or as words, and a
compound sometimes split ("twenty one", "enogtyve", "en og tyve"); all are
heard. The same file is in every board game of emkay-voice."""
import re
import unicodedata

TOP = 40


def _normalize(text):
    text = unicodedata.normalize("NFKC", str(text or "")).lower()
    return " ".join(re.sub(r"[^\w\s]", " ", text).split())


def _compose(units, tens, form):
    """Words for 0..TOP from the words to 19 (units) and the tens (20, 30, 40),
    with form(ten_word, unit_word) -> the ways a compound is said."""
    out = {n: [w] if isinstance(w, str) else list(w) for n, w in enumerate(units)}
    for t, tw in tens.items():
        for u in range(0, 10):
            n = t + u
            if n > TOP:
                break
            if u == 0:
                out[n] = [tw] if isinstance(tw, str) else list(tw)
                continue
            first_t = tw if isinstance(tw, str) else tw[0]
            words = []
            for uw in (units[u] if not isinstance(units[u], str) else [units[u]]):
                words += form(first_t, uw, u)
            out[n] = words
    return out


_DA_UNITS = ["nul", ["en", "et", "én", "ét"], "to", "tre", "fire", "fem", "seks", "syv", "otte", "ni", "ti", "elleve",
             "tolv", "tretten", "fjorten", "femten", "seksten", "sytten", "atten", "nitten"]
_NB_UNITS = ["null", ["en", "ett", "én"], "to", "tre", "fire", "fem", "seks", ["sju", "syv"], "åtte", "ni", "ti", "elleve",
             "tolv", "tretten", "fjorten", "femten", "seksten", "sytten", "atten", "nitten"]

NUMBERS = {
    "en": _compose(["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
                    "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"],
                   {20: "twenty", 30: "thirty", 40: "forty"}, lambda t, u, n: [f"{t} {u}", f"{t}{u}"]),
    "da": _compose(_DA_UNITS, {20: "tyve", 30: "tredive", 40: "fyrre"},
                   lambda t, u, n: [f"{u}og{t}", f"{u} og {t}"] if u not in ("et", "ét", "én") else []),
    "de": _compose(["null", ["eins", "ein", "eine"], "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn",
                    "elf", "zwölf", "dreizehn", "vierzehn", "fünfzehn", "sechzehn", "siebzehn", "achtzehn", "neunzehn"],
                   {20: "zwanzig", 30: ["dreißig", "dreissig"], 40: "vierzig"},
                   lambda t, u, n: [f"{u}und{t}", f"{u} und {t}", f"{u}und{t.replace('ß', 'ss')}"] if u == ("ein" if n == 1 else u) and u != "eine" and u != "eins" else []),
    "nl": _compose(["nul", ["een", "één"], "twee", "drie", "vier", "vijf", "zes", "zeven", "acht", "negen", "tien", "elf",
                    "twaalf", "dertien", "veertien", "vijftien", "zestien", "zeventien", "achttien", "negentien"],
                   {20: "twintig", 30: "dertig", 40: "veertig"},
                   lambda t, u, n: [f"{u}{'ën' if u.endswith('e') else 'en'}{t}", f"{u} en {t}", f"{u}en{t}"]),
    "fr": _compose(["zéro", ["un", "une"], "deux", "trois", "quatre", "cinq", "six", "sept", "huit", "neuf", "dix", "onze",
                    "douze", "treize", "quatorze", "quinze", "seize", "dix sept", "dix huit", "dix neuf"],
                   {20: "vingt", 30: "trente", 40: "quarante"},
                   lambda t, u, n: [f"{t} et {u}", f"{t} {u}"] if n == 1 else [f"{t} {u}"]),
    "es": _compose(["cero", ["uno", "una", "un"], "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez",
                    "once", "doce", "trece", "catorce", "quince", ["dieciséis", "dieciseis"], "diecisiete", "dieciocho",
                    "diecinueve"],
                   {20: "veinte", 30: "treinta", 40: "cuarenta"}, lambda t, u, n: [f"{t} y {u}"]),
    "it": _compose(["zero", ["uno", "una", "un"], "due", "tre", "quattro", "cinque", "sei", "sette", "otto", "nove", "dieci",
                    "undici", "dodici", "tredici", "quattordici", "quindici", "sedici", "diciassette", "diciotto",
                    "diciannove"],
                   {20: "venti", 30: "trenta", 40: "quaranta"},
                   lambda t, u, n: [(t[:-1] if u[0] in "uo" else t) + u, f"{t} {u}"] if u not in ("una", "un") else []),
    "pt": _compose(["zero", ["um", "uma"], ["dois", "duas"], ["três", "tres"], "quatro", "cinco", "seis", "sete", "oito",
                    "nove", "dez", "onze", "doze", "treze", ["catorze", "quatorze"], "quinze", ["dezesseis", "dezasseis"],
                    ["dezessete", "dezassete"], "dezoito", ["dezenove", "dezanove"]],
                   {20: "vinte", 30: "trinta", 40: "quarenta"}, lambda t, u, n: [f"{t} e {u}"]),
    "ca": _compose(["zero", ["un", "una"], ["dos", "dues"], "tres", "quatre", "cinc", "sis", "set", "vuit", "nou", "deu",
                    "onze", "dotze", "tretze", "catorze", "quinze", "setze", "disset", "divuit", "dinou"],
                   {20: "vint", 30: "trenta", 40: "quaranta"},
                   lambda t, u, n: [f"{t} i {u}", f"{t}i{u}"] if t == "vint" else [f"{t} {u}"]),
    "gl": _compose(["cero", ["un", "unha"], ["dous", "dúas"], "tres", "catro", "cinco", "seis", "sete", "oito", "nove", "dez",
                    "once", "doce", "trece", "catorce", "quince", "dezaseis", "dezasete", "dezaoito", "dezanove"],
                   {20: "vinte", 30: "trinta", 40: "corenta"}, lambda t, u, n: [f"{t} e {u}"]),
    "eu": _compose(["zero", "bat", "bi", "hiru", "lau", "bost", "sei", "zazpi", "zortzi", "bederatzi", "hamar", "hamaika",
                    "hamabi", "hamahiru", "hamalau", "hamabost", "hamasei", "hamazazpi", "hemezortzi", "hemeretzi"],
                   {20: "hogei", 30: "hogeita hamar", 40: "berrogei"},
                   lambda t, u, n: [f"{t}ta {u}", f"{t} eta {u}"] if t in ("hogei", "berrogei") else []),
    "sv": _compose(["noll", ["en", "ett"], "två", "tre", "fyra", "fem", "sex", "sju", "åtta", "nio", "tio", "elva", "tolv",
                    "tretton", "fjorton", "femton", "sexton", "sjutton", ["arton", "aderton"], "nitton"],
                   {20: "tjugo", 30: "trettio", 40: "fyrtio"}, lambda t, u, n: [f"{t}{u}", f"{t} {u}"]),
    "nb": _compose(_NB_UNITS, {20: "tjue", 30: "tretti", 40: "førti"}, lambda t, u, n: [f"{t}{u}", f"{t} {u}"]),
}
# Basque 30-39 are "hogeita hamar", "hogeita hamaika" ... (twenty and ten, twenty and eleven ...)
_eu = NUMBERS["eu"]
_eu_units = ["hamar", "hamaika", "hamabi", "hamahiru", "hamalau", "hamabost", "hamasei", "hamazazpi", "hemezortzi",
             "hemeretzi"]
for _i, _w in enumerate(_eu_units):
    _eu[30 + _i] = [f"hogeita {_w}", f"hogei eta {_w}"]


def words_for(lang):
    """The spoken numbers of a language ("da-DK" or "da"): {number: [words]}."""
    return NUMBERS.get(str(lang).lower()[:2], NUMBERS["en"])


def numbers_in(utterance, lang, top=TOP):
    """The numbers said, in order. A word inside a longer number is not heard
    twice ("twenty one" is 21, not 20 and 1)."""
    # a number with a case ending stays a number: Basque "22tik 18ra"
    said = " " + re.sub(r"(\d)([^\d\s]+)", r"\1 \2", f"{_normalize(utterance)} ")
    names = [(str(n), n) for n in range(top + 1)]
    for n, words in words_for(lang).items():
        if n <= top:
            names += [(_normalize(w), n) for w in words]
    found = []
    for name, value in sorted(set(names), key=lambda x: -len(x[0])):
        if not name:
            continue
        for m in re.finditer(rf"(?<= ){re.escape(name)}(?= )", said):
            if not any(a < m.end() and m.start() < b for a, b, _ in found):
                found.append((m.start(), m.end(), value))
    return [v for _, _, v in sorted(found)]
