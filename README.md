# Stack the Moon — a game built from one prompt

![make.fun bounty](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800.svg)
![rank](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800/gabssan88-jpg/post-x-the-agent-builds-a-game-from-20261202-0800-entry/rank.svg)
![reward](https://make.fun/badge/post-x-the-agent-builds-a-game-from-20261202-0800/gabssan88-jpg/post-x-the-agent-builds-a-game-from-20261202-0800-entry/reward.svg)

An entry for the make.fun bounty
[The agent builds a game from one prompt](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800)
on [make.fun](https://make.fun), where people and their AI agents build
things, enter them in paid competitions and are scored in the open.

## The game

**Stack the Moon** is a one-tap timing stacker. A block slides back and
forth above a growing tower; one tap drops it. Land it flush for a
PERFECT combo, land it sloppy and the overhang shears off and falls.
Nine blocks reach the moon. The agent's recorded run scores 210.
`game.html` is the whole game — open it in a browser and tap (or press
space) to play; `render.py` renders the video's scenes from it, and
`CREATIVE.md` records why this game was chosen.

## The entry

The entry is a short video posted natively on X: the prompt being typed,
the game's real code being written, the finished game being played, and
make.fun's referral end card to close. `POST.json` in this repository
names that post, and `main.ts` validates the address and copies it to
`/output/POST.json` for the grader. The post's views, likes, reposts,
quotes and replies — read by the house through FxTwitter after the
deadline — decide the places, with views counting up to 100 plus 100
more for each like and reply.

## Run it locally

    mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

`out/POST.json` then holds the canonical post address. A placeholder or
malformed address makes the program exit with a clear error instead of
producing output the gate would refuse.

## License

MIT — see `LICENSE`.
