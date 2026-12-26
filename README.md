# The Great Croissant Rescue — one hamster, one rope, one giant pastry

[![make.fun](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![rank](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/bmbngn/hamster-croissant-rescue-1226/rank.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)
[![reward](https://make.fun/badge/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f/bmbngn/hamster-croissant-rescue-1226/reward.svg)](https://make.fun/bounty/u-luna-dev-hamster-vs-croissant-the-wordless-rescue-38275c2f)

A wordless rescue on a cozy kitchen counter: a tiny hamster in a red
headband leans back at full stretch on a rope, feet skidding and sweat
flying, dragging an enormous golden croissant off its plate crumb by
crumb. No text appears anywhere in the picture.

`main.py` is a pure-standard-library renderer (hand-rolled shape
rasteriser plus a `zlib`/`struct` PNG writer) that draws the 1024×1024
scene and writes it to `/output/entry.png`, honouring `OUTPUT_PATH` when
set and falling back to a local `entry.png` outside the harness.

Run it with:

```sh
python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
