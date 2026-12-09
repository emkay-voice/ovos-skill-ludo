# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-ludo/main/icon.png' card_color='#7C2D12' width='50' height='50' style='vertical-align:bottom'/> Ludo

**Ludo with your own board.** Get out the board and the dice, and play as you always do – but say
every move: *"green 3 five forward"*, *"red 1 out"*. Emkay keeps the board, the Danish rules –
stars, globes, knocking home – and says whose turn it is, by name: *"Dad, your turn with green."*
Give it a colour and it plays too: it throws, says its move, and somebody moves its piece. So a
small family that is two at the table is suddenly three. The board is on the screen. Made for
[Emkay](https://emkay.ai), works on any OpenVoiceOS.

<img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-ludo/main/screenshot.png' alt='Ludo on a lying screen' height='300'/> <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-ludo/main/screenshot-portrait.png' alt='Ludo on a standing screen' height='300'/>

## Examples

```
"play Ludo"
"dad is green, mum is red and you are blue"      "the same as last time"
"green 3 five forward"    "red 1 out"            "pass"   (no move)
"whose turn is it?"       "where is green 3?"    "who plays what?"
"undo"                    "red 2 home"           (a piece was knocked home on the board)
"show the rules"          "help"                 "stop playing"

"spil Ludo", "far er grøn, mor er rød og du er blå", "grøn 3 fem frem", "rød 1 ud",
"hvis tur er det", "hvor står grøn 3", "videre", "fortryd", "vis reglerne"      (Danish)
```

While you play, everything you say goes to the game first – before any other skill – until you
say *stop* or *stop playing* (the game is saved), or a few minutes pass in silence.

## Who plays which colour

When a game starts, Emkay asks who plays which colour. Say it as you like – *"dad is green, Anna
is red and you are blue"*, or *"green dad, red Anna"*. Emkay plays only the colour you give it
(*you*, or *Emkay*). The players are remembered: next time, say *"the same as last time"*. From
then on Emkay talks to you by name: *"Anna, your turn with red"*, *"Red 2 knocks green 1 home –
sorry, Dad!"*

## The rules

*"Show the rules"* puts them on the screen as a page of their own, and Emkay reads them – so
nobody at the table plays by other rules. They are on the skill's page in the control panel too.

- A **six** takes a piece out onto its start square, and gives another throw. With all pieces at
  home you get three throws to roll a six.
- A **star** sends the piece on to the next star – the last star straight into the goal.
- A **globe** is safe: land on another colour there and your own piece goes home – but on your own
  start square, theirs goes home.
- Land on a single piece of another colour and it goes **home**. Land on two of one colour and yours
  goes home.
- The **goal** must be hit exactly; what is left over walks back. First with all four in the goal
  wins.

Emkay assumes the Danish board: 52 squares round, the stars and globes in their usual places, the
colours clockwise from the top left as set in the control panel (*Colours on the board*). If your
board differs and a piece ends up somewhere else on the board than on the screen, put it right
by voice: *"red 2 home"* or *"undo"*.

## Emkay as a player

Emkay throws its own die (on the screen too) and plays like a careful family player: it knocks home
when it can, gets pieces out and into the goal, and keeps out of reach. It says *"I threw 4 – move
blue 2"*, and somebody moves its piece. After a six it throws again.

## "Play ..." and OCP

OpenVoiceOS lets its media player (OCP) answer every *play ...*. So Ludo is a common play skill
too: when OCP searches for "Ludo", the skill answers with the game (`MediaType.GAME`), and OCP hands
it over. When the game ends, OCP is told, so *pause*, *next* and *play* are the music's again.

## Saved as you go

After every move the game is saved – on the device, and with My Emkay for your other devices too.
*Stop playing* and leave the board standing; *play Ludo* goes on where you were.

## Pictures

The classic cross with its four yards, the stars and globes, every piece with its number, the
players' names by their colours with how many are at home and in the goal, whose turn it is, and
Emkay's last throw. One plain SVG, so it shows on every screen, the Mark II's too. On a standing
screen – Emkay on a phone – the board stands too. No background music.

## Settings

In the control panel (*Ludo*, under Everyday): the game on now or the saved one, start it on the
device, start over, stop – and **Show pictures**, **Layout** (`auto`, `portrait`, `landscape`) and
**Colours on the board**.

**Time to think** (`answer_seconds`, 60 seconds): your move is heard without the wake word,
however long you think – the listener's hybrid mode, through [ovos-patient-listening](https://github.com/emkay-voice/ovos-patient-listening). After a quiet while it says "take your time", then "are you
still there?", and then the game waits, saved, for the wake word.

## For developers

The board and the rules (`engine.py`) are plain Python with no OVOS in it:
`Game(new_game(), words).handle("green 3 five forward")`. The game is a small dict that is saved as
JSON. The words of each language are in `locale/<lang>/ludo.json`; spoken numbers are in
`spoken_numbers.py`. `boardgame.py` is what every board game of emkay-voice does the same way – OCP,
converse, stop, saving, the rules page, the screen and the control panel.

## Languages

Catalan, Danish, Dutch, English, French, Galician, German, Italian, Norwegian (bokmål), Portuguese
(Brazil and Portugal), Spanish, Swedish and Basque. Everything except English and Danish is machine
translated and only loosely read through by a native Dane – corrections are very welcome.

## Category

**Entertainment**

## Tags

#game #boardgame #ludo #family #emkay

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
