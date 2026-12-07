# Homestead Harvest

An online farming board game for family play, set in Cottonwood Valley. Roll around the farm year, plant hay, grain and
orchards, lease grazing ridges and run cattle, ride out the Bills Due and Almanac cards, and harvest when your crop comes
in. The first farm worth $250,000 wins. A 3D animated table in an old-time rustic look, with voice and a camera frame at
every seat, and bots at four levels so there is always a game to join.

Everything here is original: the name, the ranch-crest logo, the board art, the square, card and ridge names, and all
card wording. The rules follow the classic farming board game's mechanics (49-square year, the harvest charts, Sale Bills
with 20% down, the bank's $50,000 credit line, the $5,000 Christmas wage and exclusive grazing ridges), so families who
know it can play straight away.

## Ways to play

| Goal | What's different |
| --- | --- |
| **$250,000** | The full game. The only ranked goal, on the Valley ladder. |
| **$150,000** | A shorter evening. Casual. |
| **$100,000** | A quick game. Casual. |

Two to six farmers. Everyone starts with $5,000 cash, a $5,000 bank note, 10 acres of hay, 10 acres of grain and two
Sale Bills. Sale Bills can only be used in the winter buying season (Christmas to Planting Day) at the end of your turn.
Short of cash, the bank lends in $1,000 steps; past the credit line, a forced sale. There is no turn timer. Tables have
no spectators: only seated farmers see the board, with voice and cameras.

The Bills Due feed bill is $100 per cow for now (`FEED_PER_COW` in `packages/rules/src/data.ts`); some printings use a
different amount, and it will be set from the real card.

## What's in here

| Folder | What it is |
| --- | --- |
| `packages/rules` | The whole game as one pure TypeScript module: the 49 squares, harvest charts, all Bills Due, Almanac and Sale Bill cards, money and loans, harvest modifiers, the turn director that plays each step with timing for the animations, what each player may see (Sale Bills stay hidden), and the four bot levels. |
| `packages/server` | The game server (Node.js + [Colyseus](https://colyseus.io) 0.16): lobby with live table list and chat, tables of two to six with bots, reconnects, autopilot for dropped players, host kick. Sends signed match results to the launcher and hands out LiveKit voice tokens. |
| `packages/client` | The web client (Vite + plain TypeScript, CSS 3D): lobby with quick match, create-table screen, the tilted 3D valley table (board ring, farms with fields, cows and barns, ridges, decks, dice and harvest checks), camera frames at each seat with Mic and Camera buttons, results, rankings and profile. Landscape on phones. Installs as a web app. The table markup is generated from the design mockup by `tools/art/live.py` into `src/tpl.ts`. |
| `packages/launcher-mock` | A small stand-in for the Game Launcher for local play: sign-in, settings, stats, ladders. |
| `tools/art` | Python generators for the board, the table markup and the launcher art (cover, banner, icon). |
| `deploy/` | Dockerfile (one image: game server + built client) and an optional LiveKit compose file. |

## Run it locally

You need Node.js 20 or newer.

```bash
npm install
npm run dev
```

This starts the dev launcher on :4000, the game server on :2567 and the client on http://localhost:5173. Type a name
to sign in through the dev launcher, then press Find a match. Open a private window with another name to play against
yourself, or press Start to fill the seats with bots.

The game server reads its dev defaults from `packages/server/dev.env` (they match the dev launcher). Copy
`packages/server/.env.example` to `packages/server/.env` to change them. Voice needs a LiveKit server; without one the
game runs fine and the Mic and Camera buttons show as off.

## Test

```bash
npm run build
npm test
```

The rules tests check the card decks and charts, money, loans and forced sales, exclusive ridges, harvest modifiers,
that Sale Bills never leak to other seats, and 150 full bot games. The server test plays a ranked game between two
people (signed result reaches the launcher) and a casual game against bots.

To regenerate the table markup after changing the generators: `npm run build -w @homestead/rules && python3 tools/art/live.py`.

## Deploy behind the Game Launcher

Homestead Harvest runs as its own container behind the launcher's proxy at `/play/homestead-harvest/`, the same way as
the other launcher games.

```bash
docker build -f deploy/Dockerfile --build-arg VITE_BASE=/play/homestead-harvest/ -t homestead-harvest .
```

The container serves the client and the WebSocket on port 2567 and keeps undelivered results in `/data`. Set
`LAUNCHER_JWKS_URL` (or `LAUNCHER_JWT_SECRET`), `LAUNCHER_API_URL`, `LAUNCHER_RESULT_SECRET` and, for voice,
`LIVEKIT_URL` / `LIVEKIT_API_KEY` / `LIVEKIT_API_SECRET`. See `docs/launcher-sync.md` for the full list.

## Bots

| Level | How it plays |
| --- | --- |
| Greenhorn | Careful with money: buys only when there is plenty in the bank. Good for young players. |
| Hired Hand | Buys what the Sale Bills offer and keeps a little cash. |
| Foreman | Borrows for down payments and goes after ridges and orchards. |
| Cattle Baron | Runs lean on cash and buys everything worth having. |

Bots only know what a player at the table would know: never your Sale Bills.
