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

"""Ludo with your own board.

"Play Ludo" - get the board and the dice. Emkay asks who plays which colour
("dad is green, mum is red and you are blue"), and from then on the family
says its moves ("green 3 five forward", "red 1 out"). Emkay keeps the board
and the Danish rules - stars, globes, knocking home - and says whose turn it
is, by name. Given a colour, it plays too: it throws, says its move, and
somebody moves its piece. The board is on the screen. The game is saved as
you go - also for your other devices with My Emkay. Made for Emkay, works on
any OpenVoiceOS."""
from .boardgame import BoardGameSkill
from .engine import ORDERS, Game, new_game, playing
from .picture import compose


class LudoSkill(BoardGameSkill):
    WORDS = "ludo.json"
    VOC = "ludo_skill"
    BUS = "ludo"
    URI = "ludo:game"
    ICON = "https://raw.githubusercontent.com/emkay-voice/ovos-skill-ludo/main/icon.png"
    BACKGROUND = "#10141f"
    DEFAULTS = {"pictures": True, "layout": "auto", "order": ORDERS[0]}

    def new_game(self, utterance=""):
        order = self.setting("order")
        return new_game(order if order in ORDERS else ORDERS[0])

    def make_game(self, g):
        game = Game(g, self._words())
        remembered = self.settings.get("players")
        game.remembered = remembered if isinstance(remembered, dict) and len(remembered) >= 2 else None
        return game

    def save(self):
        super().save()
        if self.game and not self.game.g.get("setup") and self.game.g.get("players"):
            if self.settings.get("players") != self.game.g["players"]:
                self.settings["players"] = dict(self.game.g["players"])

    def picture(self, game, portrait):
        return compose(game.g, game.words, game.words["title"], portrait=portrait)

    def panel_status(self, g):
        words = self._words()
        emkay = words["say"]["emkay"]

        def name(colour):
            n = g["players"].get(colour)
            return emkay if n == "emkay" else n

        players = ", ".join(f'{name(c)} ({words["colours"][c][0]})' for c in playing(g)) or "–"
        turn = name(g["turn"]) if g.get("turn") else "–"
        return {"players": players, "turn": turn}
