# NQ: highest win rate with a trade every day (2026-12-11)

**Data:** real CME NQ 1-minute candles (Databento, volume-rolled, back-adjusted), Apr 2025 – Nov 2026, 411 trading days.

**Rules for every test:**
- One trade a day: the first signal.
- Exit at the stop, the target, or 15:55 ET.
- If the stop and target are both hit in the same minute, it counts as a stop.
- Costs: 1 NQ point per trade.

**Periods:**
- P1 = Apr–Nov 2025
- P2 = Dec 2025 – May 2026
- P3 = Jun–Nov 2026

**What was tested:** 300 versions of four daily setups:
- the opening-range break
- following or fading the first 30 minutes
- the prior-day or overnight high/low sweep and reclaim
- the opening gap fill

The script is `nq_daily_winrate_2026-12-11.py`.

## Result: high win rate and profit don't come together on NQ

**Win rate isn't the hard part.** Following the first 30 minutes at 10:00 with a 120-point stop and a 10-point target wins 91–97% of days. It still makes about nothing after costs: −0.4R, +4.9R and −2.7R in the three periods. One stop wipes out 12 wins.

Only 6 of the 300 versions made money in all three periods. That's fewer than luck alone would give.

The best of the six:

| Setup | Win rate (P1 / P2 / P3) | Average per trade | Net (P1 / P2 / P3) | Trade days |
|---|---|---|---|---|
| Follow the first hour at 10:30, stop 120 pts, target 60 pts | 66% / 68% / 68% | +0.00–0.03R | +5.2 / +2.5 / +0.2R | 100% |
| Gap fill (gap ≥ 10 pts), target = the full fill, stop = 1.5× the gap | 58% / 60% / 59% | +0.01–0.02R | +3.6 / +1.0 / +2.4R | 95–97% |
| 5-minute opening-range break, stop at the range middle, target 1.5R | 42% / 45% / 46% | +0.03 / +0.10 / +0.10R | +5.5 / +12.0 / +12.6R | 100% |

## What this means

- **High win rate (~67%, every day).** The 10:30 follow version gets there, but it's break-even. Over 18 months it made +8R in total, inside the noise.
- **The only one that earned consistently** is the 5-minute opening-range break. It made money in all three periods (+30R in total over 411 days), but it wins only 42–46% of the time.
- **Nothing here is safe for an auto-trader on a real-money account.** That's the same conclusion as the earlier NQ research notes (EDGE.md).

## Added: a Silver Bullet that trades every day (`nq_sb_everyday_2026-12-11.py`)

**The rule:**
- Take the first 1m FVG whose 3rd candle closes 10:00–10:59 ET (candle 1 from 09:59). There's no draw or RR filter; the first gap is the trade.
- Entry: a limit at the gap's near edge (or its midpoint), good until 11:00.
- Stop: beyond candle 1, plus a buffer.
- Target: a fixed multiple of the risk.

**Tested:** 108 versions, with the same data, costs and periods as above. 30 of them made money in all three periods, far more than the 6 of 300 for the simple setups.

| Version | Days traded | Win rate (P1 / P2 / P3) | Net R (P1 / P2 / P3) | Total |
|---|---|---|---|---|
| Any gap, midpoint entry, stop 10 pts past candle 1, target 1R | 81–87% | 54% / 53% / 54% | +5.1 / +3.9 / +5.5 | +14.5R |
| Gap ≥ 2 pts, near-edge entry, stop +10 pts, target 1R | 72–79% | 54% / 54% / 66% | +5.5 / +4.6 / +27.9 | +38R |
| **Any gap, near-edge entry, stop +10 pts, target 1.5R** | **88–91%** | 43% / 44% / 51% | +6.9 / +7.6 / +28.6 | **+43R** |
| Gap ≥ 2 pts, midpoint entry, stop +10 pts, target 2R | 67–75% | 39% / 39% / 44% | +14.3 / +13.4 / +24.9 | +52.6R |

**Caveats:**
- These were ranked after looking at all three periods. The consistency across the whole family of versions is the evidence, not the single best row.
- The 10-point stop buffer is the bot's standing order buffer (STOP_WIDEN_PTS).
