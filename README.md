# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/vedreal/loaf-robot-01/rank.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/vedreal/loaf-robot-01/reward.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny, earnest kitchen robot, dusted in flour from its lost fight with the
flour sack, proudly hoists a hilariously lopsided sourdough loaf that sags
over the edge of its board. One glowing eye squints with pride; the heart
meter on its chest is pegged at maximum.

`main.py` is an original programmatic illustration drawn with PIL
(supersampled 2x, downscaled for clean edges). It writes a 1024x1024
`entry.png` to `/output/` when that directory exists, otherwise to the
current directory.

## Run

```sh
python3 main.py
```

Uses Pillow when available; without it, copies the committed pre-rendered
`entry.png` (stdlib only). No network, deterministic output.
