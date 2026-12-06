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

"""Ludo with your own board: the board and the rules, without speech or pictures.

The family plays on a real board with real dice and says the moves ("green
3 five forward", "red 1 out"); Emkay keeps the board, tells what happens
(a star, a globe, a piece knocked home) and whose turn it is - by name. It
can play a colour of its own too: it rolls, says the move, and somebody
moves its piece.

Each colour's pieces are counted from its own start square (relative r):
-1 at home, 0..50 round the board (0 is the start square, a globe), 51..55
up its own coloured lane, 56 in the goal. The board has 52 squares round;
colour i (clockwise from the top left) starts at square 13*i. Stars and
globes are as on the Danish board:

* a six takes a piece out onto its start square, and gives another roll;
* a star sends the piece on to the next star (the last star: into the goal);
* a globe is safe: landing on another colour's piece there sends YOUR piece
  home - but on your own start square, theirs goes home;
* landing on a single piece of another colour sends it home; landing on two
  or more of one colour sends yours home;
* the goal must be hit exactly: what is left over walks back.

The game is a plain dict (saved as JSON): order (the colours clockwise from
the top left), players {colour: name or "emkay"}, pieces {colour: [r x4]},
turn (colour), rolled (Emkay's last throws), last (the last move), history
(for undo), over (None, or the winning colour in "winner" and "won"/"lost")."""
import random

COLOURS = ["green", "yellow", "blue", "red"]
ORDERS = ["green yellow blue red", "green yellow red blue", "green blue yellow red",
          "green blue red yellow", "green red yellow blue", "green red blue yellow"]
STARS = [4, 11, 17, 24, 30, 37, 43, 50]
GLOBES = [0, 8, 13, 21, 26, 34, 39, 47]
GOAL = 56
LANE = 51
TRACK = 52


def new_game(order=ORDERS[0], seed=None):
    rng = random.Random(seed)
    order = order.split() if isinstance(order, str) else list(order)
    return {"order": order, "players": {}, "pieces": {c: [-1] * 4 for c in order}, "turn": None,
            "rolled": [], "last": None, "history": [], "over": None, "winner": None,
            "setup": True, "seed": rng.randrange(1 << 30), "moves": 0}


def offset(g, colour):
    return 13 * g["order"].index(colour)


def square(g, colour, r):
    """The square round the board (0..51) of a piece at r, or None off the round."""
    if r < 0 or r > 50:
        return None
    return (offset(g, colour) + r) % TRACK


def playing(g):
    """The colours in the game, in turn order."""
    return [c for c in g["order"] if c in g["players"]]


def next_turn(g, colour):
    order = playing(g)
    return order[(order.index(colour) + 1) % len(order)]


def finished(g, colour):
    return all(r == GOAL for r in g["pieces"][colour])


def target(g, colour, piece, steps):
    """Where a move would put the piece (before stars and knocks), or None if it cannot move."""
    r = g["pieces"][colour][piece]
    if r == GOAL:
        return None
    if r < 0:
        return 0 if steps == 6 else None
    to = r + steps
    if to > GOAL:
        to = GOAL - (to - GOAL)
    return to


def legal(g, colour, steps):
    return [i for i in range(4) if target(g, colour, i, steps) is not None]


def others_on(g, sq, colour):
    """{colour: [pieces]} of other colours on square sq."""
    found = {}
    for c in playing(g):
        if c == colour:
            continue
        for i, r in enumerate(g["pieces"][c]):
            if square(g, c, r) == sq:
                found.setdefault(c, []).append(i)
    return found


def move(g, colour, piece, steps):
    """Move a piece. Returns what happened: {from, to, star, knocked [(colour, i)], home (own piece
    knocked home), goal, again}. The caller checks legal() first."""
    pieces = g["pieces"][colour]
    g["history"].append({"pieces": {c: list(p) for c, p in g["pieces"].items()}, "turn": g["turn"],
                         "last": g["last"]})
    g["history"] = g["history"][-20:]
    before = pieces[piece]
    to = target(g, colour, piece, steps)
    star = False
    if to in STARS and before >= 0:
        i = STARS.index(to)
        to = GOAL if i == len(STARS) - 1 else STARS[i + 1]
        star = True
    happened = {"colour": colour, "piece": piece, "from": before, "to": to, "steps": steps, "star": star,
                "knocked": [], "home": False, "goal": to == GOAL, "again": steps == 6}
    sq = square(g, colour, to)
    if sq is not None:
        there = others_on(g, sq, colour)
        if there:
            own_start = to == 0
            on_globe = sq % 13 in (0, 8)
            many = any(len(v) >= 2 for v in there.values())
            if own_start or (not on_globe and not many):
                for c, idx in there.items():
                    for i in idx:
                        g["pieces"][c][i] = -1
                        happened["knocked"].append((c, i))
            else:
                to = -1
                happened["home"] = True
                happened["to"] = -1
    pieces[piece] = to
    g["last"] = happened
    g["moves"] += 1
    if finished(g, colour):
        g["winner"] = colour
        g["over"] = "lost" if g["players"].get(colour) == "emkay" else "won"
    elif happened["again"]:
        g["turn"] = colour
    else:
        g["turn"] = next_turn(g, colour)
    return happened


def undo(g):
    if not g["history"]:
        return False
    h = g["history"].pop()
    g["pieces"], g["turn"], g["last"] = h["pieces"], h["turn"], h["last"]
    g["over"], g["winner"] = None, None
    return True


# -- Emkay's play ------------------------------------------------------------------------

def danger(g, colour, r):
    """How many pieces of other colours stand 1-6 squares behind r (could knock it home)."""
    sq = square(g, colour, r)
    if sq is None or sq % 13 in (0, 8):
        return 0
    n = 0
    for c in playing(g):
        if c == colour:
            continue
        for rr in g["pieces"][c]:
            s2 = square(g, c, rr)
            if s2 is not None and 1 <= (sq - s2) % TRACK <= 6:
                n += 1
    return n


def choose(g, colour, steps, rng=None):
    """Emkay's piece for this throw (None: no move): knock home, get out, reach the goal,
    stay safe - as a careful family player would."""
    options = legal(g, colour, steps)
    if not options:
        return None
    rng = rng or random.Random(g["seed"] + g["moves"])
    best, best_score = None, None
    for i in options:
        trial = {k: (v if k not in ("pieces", "history", "last") else None) for k, v in g.items()}
        trial["pieces"] = {c: list(p) for c, p in g["pieces"].items()}
        trial["history"] = []
        happened = move(trial, colour, i, steps)
        r_before = g["pieces"][colour][i]
        to = happened["to"]
        score = 0.0
        score += 40 * len(happened["knocked"])
        score -= 50 if happened["home"] else 0
        score += 30 if r_before < 0 and to == 0 else 0
        score += 35 if happened["goal"] else 0
        score += 12 if to >= LANE and r_before < LANE else 0
        score += 6 if happened["star"] else 0
        score += 8 if to in GLOBES and r_before not in GLOBES else 0
        score += 10 * danger(g, colour, r_before) if r_before >= 0 else 0
        score -= 12 * danger(trial, colour, to) if to >= 0 else 0
        score += to * 0.05
        score += rng.random() * 0.5
        if best_score is None or score > best_score:
            best, best_score = i, score
    return best


def emkay_turn(g, colour, rng=None):
    """Emkay's throws for its turn: [(roll, piece or None, happened or None)] - again after a six,
    and three tries for a six while all its pieces are at home."""
    rng = rng or random.Random(g["seed"] + g["moves"] * 7 + 1)
    out = []
    tries = 3 if all(r < 0 or r == GOAL for r in g["pieces"][colour]) and any(r < 0 for r in g["pieces"][colour]) else 1
    while True:
        roll = rng.randint(1, 6)
        piece = choose(g, colour, roll, rng)
        if piece is None:
            out.append((roll, None, None))
            tries -= 1
            if tries > 0 and roll != 6:
                continue
            g["turn"] = next_turn(g, colour)
            break
        happened = move(g, colour, piece, roll)
        out.append((roll, piece, happened))
        if g["over"] or not happened["again"]:
            break
        tries = 1
    return out


# -- the game by voice ---------------------------------------------------------------

class Game:
    """A game and the words of the language it is played in."""

    remembered = None          # the players of the last game ("the same as last time")

    def __init__(self, g, words):
        self.g = g
        self.words = words

    def say(self, key, **values):
        text = self.words["say"][key]
        if isinstance(text, list):
            text = random.Random(self.g["moves"]).choice(text)
        text = text.format(**values)
        return text[:1].upper() + text[1:]

    def _norm(self, text):
        from .spoken_numbers import _normalize
        return _normalize(text)

    def _said(self, utterance, key):
        said = f" {self._norm(utterance)} "
        return any(f" {self._norm(w)} " in said for w in self.words.get(key, []))

    def numbers(self, utterance, top=6):
        from .spoken_numbers import numbers_in
        return numbers_in(utterance, self.words.get("lang", "en"), top=top)

    def colour_name(self, colour):
        return self.words["colours"][colour][0]

    def piece_name(self, colour, i):
        return f"{self.colour_name(colour)} {i + 1}"

    def who(self, colour):
        name = self.g["players"].get(colour)
        return self.words["say"]["emkay"] if name == "emkay" else (name or self.colour_name(colour))

    def colours_in(self, utterance):
        """(position, colour) of every colour said, in order."""
        said = f" {self._norm(utterance)} "
        found = []
        for c in COLOURS:
            for name in self.words["colours"][c]:
                n = self._norm(name)
                start = said.find(f" {n} ")
                while start >= 0:
                    found.append((start, c, len(n)))
                    start = said.find(f" {n} ", start + 1)
        found.sort()
        out = []
        for pos, c, length in found:
            if not out or pos >= out[-1][0] + out[-1][2]:
                out.append((pos, c, length))
        return [(pos, c) for pos, c, _ in out]

    # -- setting up: who plays which colour ----------------------------------------------

    def setup(self, utterance):
        g = self.g
        if self._said(utterance, "same_as_last") and self.remembered:
            players = {c: n for c, n in self.remembered.items() if c in g["order"]}
        else:
            players = self._players_in(utterance)
        if len(players) < 2:
            return self.say("setup_again")
        g["players"] = players
        g["setup"] = False
        g["turn"] = playing(g)[0]
        lines = [self.say("plays", name=self.who(c), colour=self.colour_name(c)) for c in playing(g)]
        return " ".join(lines) + " " + self.say("go") + " " + self._turn_text()

    def _players_in(self, utterance):
        """{colour: name}: "dad is green, Sonia red and you are blue" - or "green dad, red Sonia"."""
        said = f" {self._norm(utterance)} "
        found = self.colours_in(utterance)
        me = {self._norm(w) for w in self.words.get("me", [])}
        filler = {self._norm(w) for w in self.words.get("filler", [])}
        colour_words = {self._norm(n) for c in COLOURS for n in self.words["colours"][c]}

        def name_in(text):
            words = [w for w in text.split() if w not in filler and w not in colour_words]
            return " ".join(words[:2])

        ends = [pos + len(said[pos + 1:].split()[0]) + 1 for pos, _ in found]
        starts = [pos for pos, _ in found]
        before = [name_in(said[(ends[k - 1] if k else 0):starts[k]]) for k in range(len(found))]
        after = [name_in(said[ends[k]:(starts[k + 1] if k + 1 < len(found) else len(said))]) for k in range(len(found))]
        names = before if before and before[0] else after
        players = {}
        for (pos, colour), name in zip(found, names):
            if name:
                players[colour] = "emkay" if name in me else name.title()
        return players

    # -- telling ----------------------------------------------------------------------------

    def _turn_text(self):
        g = self.g
        colour = g["turn"]
        if g["players"].get(colour) == "emkay":
            return self._emkay_plays()
        return self.say("turn", name=self.who(colour), colour=self.colour_name(colour))

    def describe(self):
        g = self.g
        if g["setup"]:
            if self.remembered:
                last = ", ".join(self.say("plays_short", name=(self.words["say"]["you"] if n == "emkay" else n),
                                          colour=self.colour_name(c)) for c, n in self.remembered.items())
                return self.say("rules") + " " + self.say("setup_ask_again", last=last)
            return self.say("rules") + " " + self.say("setup_ask")
        return self.say("turn", name=self.who(g["turn"]), colour=self.colour_name(g["turn"]))

    def where(self, colour, i):
        r = self.g["pieces"][colour][i]
        name = self.piece_name(colour, i)
        if r < 0:
            return self.say("at_home", piece=name)
        if r == GOAL:
            return self.say("in_goal", piece=name)
        if r >= LANE:
            return self.say("in_lane", piece=name, left=GOAL - r)
        return self.say("on_round", piece=name, steps=r, left=GOAL - r)

    def happened_text(self, h):
        colour, i = h["colour"], h["piece"]
        name = self.piece_name(colour, i)
        parts = []
        if h["from"] < 0 and not h["home"]:
            parts.append(self.say("comes_out", piece=name))
        if h["star"]:
            parts.append(self.say("star_goal" if h["goal"] else "star", piece=name))
        elif h["goal"]:
            parts.append(self.say("goal", piece=name))
        if h["to"] in GLOBES and not h["home"] and h["from"] >= 0 and h["to"] != 0:
            parts.append(self.say("globe", piece=name))
        for c, j in h["knocked"]:
            parts.append(self.say("knocks", piece=name, other=self.piece_name(c, j), name=self.who(c)))
        if h["home"]:
            parts.append(self.say("bounced_home", piece=name))
        if h["again"] and not self.g["over"]:
            parts.append(self.say("six_again", name=self.who(colour)))
        return " ".join(parts)

    def _emkay_plays(self):
        g = self.g
        colour = g["turn"]
        texts = []
        throws = emkay_turn(g, colour)
        g["rolled"] = [roll for roll, _, _ in throws]
        misses = []
        for roll, piece, h in throws:
            if piece is None:
                misses.append(roll)
                continue
            if misses:
                texts.append(self.say("i_rolled_nothing", rolls=self.listing(misses)))
                misses = []
            if h["from"] < 0:
                texts.append(self.say("i_rolled_out", roll=roll, piece=self.piece_name(colour, piece)))
            else:
                texts.append(self.say("i_rolled_move", roll=roll, piece=self.piece_name(colour, piece)))
            extra = self.happened_text(h)
            if extra:
                texts.append(extra)
        if misses:
            texts.append(self.say("i_rolled_nothing", rolls=self.listing(misses)))
        if g["over"]:
            texts.append(self.say("emkay_won"))
            return " ".join(texts)
        nxt = g["turn"]
        if g["players"].get(nxt) == "emkay":           # Emkay is the only one left? play on
            return " ".join(texts) + " " + self._emkay_plays()
        texts.append(self.say("turn", name=self.who(nxt), colour=self.colour_name(nxt)))
        return " ".join(texts)

    def listing(self, items):
        items = [str(x) for x in items]
        if len(items) == 1:
            return items[0]
        return self.say("list", items=", ".join(items[:-1]), last=items[-1])

    # -- a turn -----------------------------------------------------------------------------

    def handle(self, utterance):
        g = self.g
        if g["setup"]:
            return self.setup(utterance)
        if self._said(utterance, "help"):
            return self.say("help")
        if self._said(utterance, "players_q"):
            return " ".join(self.say("plays", name=self.who(c), colour=self.colour_name(c)) for c in playing(g))
        if self._said(utterance, "turn_q"):
            return self.say("turn", name=self.who(g["turn"]), colour=self.colour_name(g["turn"]))
        if self._said(utterance, "undo"):
            if undo(g):
                return self.say("undone") + " " + self.say("turn", name=self.who(g["turn"]),
                                                            colour=self.colour_name(g["turn"]))
            return self.say("nothing_to_undo")
        if self._said(utterance, "pass"):
            g["turn"] = next_turn(g, g["turn"])
            return self._turn_text()
        found = self.colours_in(utterance)
        numbers = [n for n in self.numbers(utterance) if n >= 1]
        if self._said(utterance, "where_q"):
            if found and numbers and 1 <= numbers[0] <= 4:
                return self.where(found[0][1], numbers[0] - 1)
            colours = [c for _, c in found] or playing(g)
            return " ".join(self.where(c, i) for c in colours for i in range(4))
        if not found:
            return self.say("say_move")
        colour = found[0][1]
        if colour not in g["players"]:
            return self.say("not_playing", colour=self.colour_name(colour))
        if not numbers or not 1 <= numbers[0] <= 4:
            return self.say("which_piece", colour=self.colour_name(colour))
        piece = numbers[0] - 1
        if self._said(utterance, "home_cmd"):
            move_home(g, colour, piece)
            return self.say("sent_home", piece=self.piece_name(colour, piece))
        steps = numbers[1] if len(numbers) > 1 else None
        if self._said(utterance, "out"):
            steps = 6
        if steps is None:
            return self.say("how_far", piece=self.piece_name(colour, piece))
        if not 1 <= steps <= 6:
            return self.say("die_is_six")
        if target(g, colour, piece, steps) is None:
            r = g["pieces"][colour][piece]
            if r < 0:
                return self.say("needs_six", piece=self.piece_name(colour, piece))
            return self.say("in_goal", piece=self.piece_name(colour, piece))
        h = move(g, colour, piece, steps)
        text = self.say("moved", piece=self.piece_name(colour, piece), steps=steps) if h["from"] >= 0 else ""
        extra = self.happened_text(h)
        text = (text + " " + extra).strip()
        if g["over"]:
            return text + " " + self.say("winner", name=self.who(colour))
        return text + " " + self._turn_text()


def move_home(g, colour, piece):
    g["history"].append({"pieces": {c: list(p) for c, p in g["pieces"].items()}, "turn": g["turn"], "last": g["last"]})
    g["pieces"][colour][piece] = -1
