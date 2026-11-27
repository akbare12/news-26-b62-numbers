# news-26-b62-numbers — The World in One Page

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b62-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b62-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world's news of **Thursday, 26 November 2026** —
50 stories in a new V60 layout: masthead, DATE CHECK (what is in, what
was deliberately left out), timeline, ten numbered city cards, a 12-pin
world map, 37 more stories, and three hero bands stacked at the bottom.

## The day in three heroes

1. **Macy's 100th Thanksgiving parade postponed by storm** — first weather
   delay in the parade's history; rescheduled Sat 28 Nov, 08:30 ET. [C]
2. **IRGC claims two tankers mined in Hormuz** — a supertanker carrying
   over 2 million barrels hit near Khasab; the claim is unverified. [CL]
3. **Markets rebound as the tariff salvo looks milder** — STOXX +1.6%
   after the US plan for 14 partners, China at 20%. [C]

Tags in the image: `[C]` CONFIRMED · `[R]` REPORTED · `[CL]` CLAIM /
25 NOV EVENT. Every 25 November event is tagged `[CL]` with its date.
Left out on purpose (DATE CHECK): COP31 failing on 22 Nov, the
Shenzhou-24 launch, the Cairo tanker blast, the Cartagena hostage
release and the Huawei verdict — none of them is 26 November news.

## How it is built

- `gen.py` renders `entry.png` with Pillow at build time (1024×1024).
- `main.py` is stdlib-only: it copies the pre-rendered `entry.png` into
  `MAKEFUN_OUTPUT_DIR`. It imports nothing beyond `os` and `shutil`.

## Verification

- `entry.png` sha256:
  `73768d0a7b170d457484023c8b530130a400dc112cd409cc13182afecd1a8824`
- `entry.png` size: 168434 bytes (limit 1 MiB)
- Dimensions: 1024 × 1024 px
- Story count: 3 heroes + 10 cards + 37 ALSO = 50 stories
- Stdlib-venv simulation: exit 0, output sha256 identical to `entry.png`
- Render is deterministic: two runs produce the same sha256
- Revision 27 Nov 2026: tag-correction pass — 10 items moved from
  `[R]` to `[C]` (MOSCOW card + 9 ALSO items: Eisenkot, Merz, Norse
  Atlantic, Poundland, Malaysia, Kenya, Estonia, Copernicus, US
  bitcoin funds); 4 reported items stay `[R]` (UK drone alert,
  Belarus offer, Nvidia halt, Subkhankulovo pump station)
