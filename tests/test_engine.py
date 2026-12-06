"""Ludo's rules, Emkay's play and the game by voice in every language."""
import random

import pytest

from conftest import LANGS, words_for
from ovos_skill_ludo import engine as E
from ovos_skill_ludo.spoken_numbers import words_for as spoken


def game(players=None, **pieces):
    g = E.new_game(seed=1)
    g["players"] = players or {"green": "Dad", "red": "Mum"}
    g["setup"] = False
    g["turn"] = E.playing(g)[0]
    for colour, rs in pieces.items():
        g["pieces"][colour] = list(rs) + [-1] * (4 - len(rs))
    return g


def test_out_only_with_a_six():
    g = game()
    assert E.legal(g, "green", 5) == []
    assert E.legal(g, "green", 6) == [0, 1, 2, 3]
    h = E.move(g, "green", 0, 6)
    assert g["pieces"]["green"][0] == 0 and h["again"] and g["turn"] == "green"


def test_turn_goes_round_without_a_six():
    g = game(green=[0])
    E.move(g, "green", 0, 3)
    assert g["turn"] == "red"


def test_star_jumps_to_the_next_star_and_the_last_into_the_goal():
    g = game(green=[2, 46])
    h = E.move(g, "green", 0, 2)              # 2 -> 4, a star -> 11
    assert h["star"] and g["pieces"]["green"][0] == 11
    h = E.move(g, "green", 1, 4)              # 46 -> 50, the last star -> goal
    assert h["star"] and h["goal"] and g["pieces"]["green"][1] == E.GOAL


def test_knocking_home_and_the_globe():
    g = game(green=[3], red=[44])             # red 44 is square (39+44)%52 = 31; green 3 is square 3
    sq_red = E.square(g, "red", 44)
    g["pieces"]["green"][0] = (sq_red - 3) % 52 - 0     # put green 3 behind: green r = sq_red - 2 ...
    g["pieces"]["green"][0] = sq_red - 2
    h = E.move(g, "green", 0, 2)
    assert h["knocked"] == [("red", 0)] and g["pieces"]["red"][0] == -1
    # a red piece on a globe (square 8) is safe: green landing there goes home itself
    g = game(green=[6], red=[(8 - 39) % 52])
    assert E.square(g, "red", g["pieces"]["red"][0]) == 8
    h = E.move(g, "green", 0, 2)
    assert h["home"] and g["pieces"]["green"][0] == -1 and g["pieces"]["red"][0] >= 0


def test_own_start_square_knocks_them_home():
    g = game(red=[(0 - 39) % 52])             # red stands on green's start square
    h = E.move(g, "green", 0, 6)
    assert h["knocked"] == [("red", 0)]


def test_two_of_a_colour_send_yours_home():
    r = (20 - 39) % 52
    g = game(green=[18], red=[r, r])
    h = E.move(g, "green", 0, 2)
    assert h["home"] and g["pieces"]["red"] == [r, r, -1, -1]


def test_the_goal_must_be_hit_exactly():
    g = game(green=[53])
    E.move(g, "green", 0, 6)                  # 53 + 6 = 59: three over -> 53
    assert g["pieces"]["green"][0] == 53
    E.move(g, "green", 0, 3)
    assert g["pieces"]["green"][0] == E.GOAL


def test_all_four_in_the_goal_wins():
    g = game(green=[E.GOAL, E.GOAL, E.GOAL, 55])
    E.move(g, "green", 3, 1)
    assert g["winner"] == "green" and g["over"] == "won"


def test_undo():
    g = game(green=[0])
    E.move(g, "green", 0, 3)
    assert E.undo(g) and g["pieces"]["green"][0] == 0 and g["turn"] == "green"


def test_emkay_knocks_home_when_it_can():
    g = game({"green": "Dad", "blue": "emkay"}, blue=[15, 0])
    target = E.square(g, "blue", 18)                # not a globe or a star
    g["pieces"]["green"][0] = (target - 0) % 52    # green r == square, as green's offset is 0
    assert E.square(g, "green", g["pieces"]["green"][0]) == target
    assert E.choose(g, "blue", 3) == 0


def test_emkay_plays_its_turns_and_a_whole_game_ends():
    w = words_for("en-US")
    g = E.new_game(seed=3)
    play = E.Game(g, w)
    play.handle("dad is green, mum is red and you are blue")
    assert g["players"] == {"green": "Dad", "red": "Mum", "blue": "emkay"}
    rng = random.Random(3)
    for _ in range(3000):
        if g["over"]:
            break
        c = g["turn"]
        roll = rng.randint(1, 6)
        options = E.legal(g, c, roll)
        name = w["colours"][c][0]
        if not options:
            play.handle("pass")
        else:
            i = rng.choice(options)
            play.handle(f"{name} {i + 1} out" if g["pieces"][c][i] < 0 else f"{name} {i + 1} {roll} forward")
        assert g["players"].get(g["turn"]) != "emkay" or g["over"]
    assert g["over"] and g["winner"]


def test_names_before_or_after_the_colour():
    w = words_for("en-US")
    play = E.Game(E.new_game(), w)
    assert play._players_in("dad is green, mum is red and you are blue") == {"green": "Dad", "red": "Mum", "blue": "emkay"}
    assert play._players_in("green dad, red mum, blue you") == {"green": "Dad", "red": "Mum", "blue": "emkay"}
    assert play._players_in("anna plays yellow and tom plays red") == {"yellow": "Anna", "red": "Tom"}


def test_same_as_last_time():
    w = words_for("en-US")
    play = E.Game(E.new_game(), w)
    play.remembered = {"green": "Dad", "blue": "emkay"}
    assert "Dad" in play.describe()
    play.handle("the same as last time")
    assert play.g["players"] == {"green": "Dad", "blue": "emkay"}


def test_corrections(words):
    g = game(green=[5])
    play = E.Game(g, words)
    assert "5" in play.handle("green 1 two forward") or g["pieces"]["green"][0] == 7
    play.handle("green 1 home")
    assert g["pieces"]["green"][0] == -1
    play.handle("undo")
    assert g["pieces"]["green"][0] == 7
    assert "six" in play.handle("green 2 three forward")
    assert play.handle("purple 1") and play.handle("green") and play.handle("green 1")
    assert "Dad" in play.handle("pass")            # undo took back "home": it was mum's turn


@pytest.mark.parametrize("lang", LANGS)
def test_playing_by_voice_in_every_language(lang):
    w = words_for(lang)
    num = spoken(w["lang"])
    g = E.new_game(seed=2)
    play = E.Game(g, w)
    assert play.describe()
    names = {c: w["colours"][c][0] for c in E.COLOURS}
    me = w["me"][0]
    filler = w["filler"][0]
    play.handle(f"anna {filler} {names['green']}, tom {filler} {names['red']} {me} {filler} {names['blue']}")
    assert set(g["players"]) == {"green", "red", "blue"}, (lang, g["players"])
    assert g["players"]["blue"] == "emkay"
    assert g["turn"] == "green"
    play.handle(f"{names['green']} {num[1][0]} {w['out'][0]}")
    assert g["pieces"]["green"][0] == 0, lang
    play.handle(f"{names['green']} {num[1][0]} {num[3][0]}")
    assert g["pieces"]["green"][0] in (3, 11), lang
    for key in ("help", "turn_q", "players_q"):
        assert play.handle(w[key][0]), (lang, key)
