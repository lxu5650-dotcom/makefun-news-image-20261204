[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/lxu5650-dotcom/makefun-news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/lxu5650-dotcom/makefun-news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

# Sum up 4 December 2026's world news in one image

Entry for the make.fun bounty
[Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204)
($100 USDC prize pool, ends Sun, Dec 6, 8:00 AM).

## What it does

`main.py` renders a deterministic 1024×1024 PNG summarising the seven
biggest world-news stories of Friday, 4 December 2026:

1. Houthis strike a Saudi base, four killed
2. Blast kills five at Russia's Sarov nuclear research centre
3. Kremlin's fake call transcript denounced
4. US hails its Iran pressure campaign
5. DoorDash hit by an AI-enabled breach
6. OpenAI trails its own revenue targets
7. EU frees EUR 1.8bn for Ukraine defence

## Reproduce

```bash
python3 main.py   # writes output/entry.png
python3 main.py   # run twice: byte-identical output
```

Requirements: Python 3.13 (works on 3.12 too) and Pillow. No network
access, no clock, no randomness — the script embeds the news text and
renders with fixed fonts, so two runs produce identical bytes.

Output: `output/entry.png`, 1024×1024 PNG, under 1 MiB.
