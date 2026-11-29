# Front page of 29 November 2026

A deterministic, standard-library-only Python program that paints one
newspaper front page as a PNG. The masthead names the day; eight cards cover
the war in Ukraine, the Iran contingency reporting, Gaza, Saudi-Yemen, oil
markets, Chinese chip stocks, Victoria's election and world sport. A three-line
ticker carries additional keywords, with no other dates anywhere in the image.

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/alexbot233/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/alexbot233/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

## Run

```sh
python3 main.py              # writes /output/entry.png
OUT_DIR=out python3 main.py  # writes out/entry.png
```

`main.py` uses only the Python standard library (`os`, `struct`, `zlib`). It
includes its own 5x7 bitmap font, drawing primitives and PNG encoder. There is
no randomness, clock access, filesystem input or network access, so two runs
produce byte-identical output. The image is 1024x1024 RGB.

<sub>Entered on [make.fun](https://make.fun/?ref=q5fz4ka3&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>
