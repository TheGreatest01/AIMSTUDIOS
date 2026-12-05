# AIM Fractal Model

A TradingView indicator (Pine Script v6) that marks the Fractal Model on your chart. It also tells you in plain words what the market is doing and what to wait for next.

It is built from the free TTrades education library: 75 videos, their written lessons and PDF slides. It is not affiliated with or endorsed by TTrades. It is an independent, rules-based build for learning and planning, not trading advice.

The full written guide is the Claude Doc **[The Fractal Model — Trading Guide & Watch Order](https://claude.ai/artifact/BfUGFgHzcPDREmMMUy3RTb)**. It covers every concept, a daily checklist, common mistakes and the order to watch all 75 videos in.

## Install

There are two files with the same engine:

- **[`pine/AIM_Fractal_Model.pine`](pine/AIM_Fractal_Model.pine)** is the indicator. It draws the model, runs the status panel and fires alerts.
- **[`pine/AIM_Fractal_Model_Strategy.pine`](pine/AIM_Fractal_Model_Strategy.pine)** is the strategy. It places the same trades as orders, so you can backtest them in TradingView's Strategy Tester or route them through a connected broker.
  - It is generated from the indicator by [`tools/build_strategy.py`](tools/build_strategy.py). Don't edit it by hand.

1. Open TradingView and the **Pine Editor**.
2. Paste the contents of the file you want.
3. Click **Save**, then **Add to chart**.
4. Use one of the model pairings. With *Model pairing = Auto* the higher timeframe (HTF) is picked for you:

| Chart (entry) | HTF (model) | Bias timeframe |
|---|---|---|
| 1m | 15m | 1H |
| 3m | 30m | 4H |
| 5m | 1H | Daily |
| 15m / 30m | 4H | Daily |
| 1H | Daily | Weekly |
| 4H | Weekly | Monthly |
| Daily | Monthly | Yearly |

TTrades' session suggestions: use 5m → 1H in New York and 15m → 4H overnight.

## What you see on the chart

| Mark | Meaning |
|---|---|
| Dotted vertical lines + times | The open of each HTF candle (where candles 1, 2, 3, 4 begin) |
| `HTF open` dashed line | The current HTF candle's opening price |
| Candles right of price | The last few HTF candles, live. Tags under them: `C2↑`, `C3↓`, `exp↑` (continuation), `in` (inside), `now` |
| `HTF raid` | The forming HTF candle traded through the previous candle's high/low: a potential C2 |
| `early C2 CISD` (dashed blue) | A lower-timeframe CISD inside that raid, before the HTF candle has closed |
| `C2` label (+ `· ideal`, `+ SMT`, `+ PSP`) | A valid swing: HTF C2/C3 closure **and** a lower-timeframe CISD inside the candle |
| `CISD` blue line | The swing's CISD level: the opening price of the series that made the extreme, drawn until the close through it |
| `C3 closure` | The swing was confirmed by a C3 closure (C2 failed, C3 closed through C2's body) |
| Dashed grey line | EQ of the closure candle, across the next HTF candle |
| Blue box `C3` / `C4` … | **T-Spot**: where the next HTF candle's wick is expected to form |
| `IC-CISD` | The wick CISD: a CISD in the bias direction that protects the HTF candle's own extreme (wick formed) |
| `●` | The protected extreme of the wick CISD (the stop location) |
| `+ CISD` | A continuation CISD (a higher low / lower high): add-on and trail candidate |
| `opp. CISD` | A CISD against the bias inside the expansion candle: a warning |
| `failed` (dotted grey) | A CISD whose protected extreme was taken |
| `-1`, `-2`, `-2.5` (`-4`, `-4.5`) | Projections from the manipulation leg |
| Orange dashed lines | Formation liquidity: the C1 and C0 highs (bullish) or lows (bearish) the expansion draws to |
| Yellow line | SMT between C1 and C2 against the correlated market |
| `PDH` `PDL` `PWH` `PWL` | Previous day/week highs and lows |
| `Asia H/L`, `London H/L`, `NY AM H/L`, `NY PM H/L` (dotted) | Session highs/lows: liquidity until taken (targets; a raid is a POI) |
| Small shaded boxes in the T-Spot | Chart-timeframe FVGs inside the T-Spot: the PD array the wick should react from (*All* shows every FVG) |
| `IFVG` | An opposing FVG inside the T-Spot was inverted (optional refined entry) |
| `Long/Short … · 2 contracts`, `SL`, `2R`, `runner` | Each trade: entry with size, stop, first target and runner target (followed until it ends) |
| `Add Long/Short …` | A scale-in on a new protected swing |

## The status panel: how to read it

The panel answers five questions every bar:

- **where are we**: Bias, Model, Alignment and Phase;
- **what is happening now**: Now;
- **what are we waiting for**: Waiting for;
- **what would make us wrong**: Invalidation;
- **what is the plan**: Trade and Manage.

| Row | Example | What it means |
|---|---|---|
| Header | `5m→1H · ⏱ 16m 28s left · 73% of the candle used · 50% at 14:30 · 75% at 14:45 · close 15:00` | Time left in the HTF candle and the two cut-offs: enter in the first half; after 75% wait for the next candle |
| Bias | `D: Bullish C2 · 1H CISD ✓ · EQ 18120.25 ✓ respected` | Daily closure, whether 1H candles inside it confirmed the swing, and whether today respects the daily EQ |
| Model | `Bullish C2 model · ideal formation · POI: PDL raid · SMT ✓ · PSP ✓`, then `Projections: average leg → -2 to -2.5` | The active fractal model on the HTF and its quality |
| Alignment | `aligned ↑ (D and 1H)` or `conflict … → smaller targets or stand aside` | Bias and model in the same direction? |
| Phase | `Retracement: C3 wick forming` · `Expansion: C3 body forming ↑` · `Consolidation …` · `Manipulation: liquidity raid in progress` · `Reversal: expansion met with expansion` | The phase of price |
| Now | `C3 1H: price reached the T-Spot 18131.00–18143.25 — the low (lower wick) may be forming` | The current stage of the model |
| Waiting for | `A bullish CISD: a 5m close above 18138.50 (open of the down-close series into 18126.75). That confirms the wick (IC-CISD).` | The exact next event, with the exact price and time |
| Invalidation | `Bias is wrong if a 1H close lands below EQ 18120.25, the C2 low 18101.00 is taken, or an opposing C2 with CISD forms.` | What ends the idea |
| Trade | `Long 18140.25 · 2 contracts · SL 18100.75 (swing) · 2R 18219.25 · runner PDH 18230.00`, then `Add Long 18166.00 · 1 contract …`, then `Why: wick CISD at T-Spot + FVG + London low raid · Order: Market ✓ (2R fits before PDH)` | Every open trade with its size, stop and targets, why it was taken and the order type |
| Manage | `Take 50% at 2R; runner to liquidity/projection. Trail only to protected swings formed after the next 1H wick · add-ons used 1/2 · time-exit point at 15:00` · `Sizing: 1% risk = 500` | Scaling out and in, trailing, break-even, exits and the risk used |
| Levels | `ADR 120.50 · used 64%` · `PDH … PDL … PWH … PWL …` · `Untaken session liquidity: London H … · NY AM L …` | Range left in the day and the liquidity still resting |
| Session | `New York AM: confirm with a 5m/15m CISD or a 1H closure` | TTrades' session confirmation rule |
| Last event | `14:25 C3 wick confirmed: bullish IC-CISD at 18138.50 (fast, in T-Spot, 40% of candle)` | The last thing that happened |

The **Waiting for** row walks through the model in order:

1. **No model:** *"A raid of the previous 1H high X or low Y at a POI, then a close back inside with a 5m CISD (C2)."*
2. **HTF raid in progress:** *"1) A 5m close above X (open of the series into Y), and 2) the 1H candle closing back above Z at 15:00."* Once the early CISD prints: *"Now the 1H candle must CLOSE back above Z at 15:00 to confirm the C2."*
3. **Previous candle failed as a C2:** *"This candle must NOT take X and must close above Y (its body) at 15:00, with a 5m CISD"* (a C3 closure).
4. **Valid model, expansion candle open:** *"Retrace into the T-Spot A–B (expected low (lower wick) zone), then a bullish 5m CISD. Do not enter before the wick forms."*
5. **Price in the T-Spot:** the exact CISD level to watch.
6. **Wick formed:** entry is valid while the protected low holds and the candle is in its first half; late wicks say to wait for the next candle.
7. **EQ lost:** *"If the 1H candle closes back above EQ by 15:00 it was a deep wick; if it closes beyond EQ the bias is invalidated."*

## The rules, exactly as coded

These are the mechanics behind every mark. The core ones (CISD level, CISD failure, T-Spot and projections) were checked bar by bar against the 62-bar NQ demo TTrades publishes for the official indicator. They reproduce its CISD levels exactly, its T-Spots to within the demo's drawing rounding, and its projection levels −1/−2/−2.5 to within 0.02.

**Candle closures** (Guide: *Building blocks*)
- **C2 closure:** the candle takes the previous candle's low (high) and closes back above (below) it.
- **C3 closure:** C2 took C1's extreme and closed beyond it (a failed C2). C3 does not take C2's extreme and closes beyond C2's body.
- **Continuation closure:** the candle closes beyond the previous candle's high (low).

**CISD** (Guide: *Confirming the swing*)
- The level is the opening price of the first opposing candle after the leg's last local high (low): "the series of candles that made the extreme".
- Small pull-back candles inside the leg do not break the series.
- It confirms on the first close through that level and **fails** when its protected extreme is taken.
- *Fast* means it closed through within 3 bars of the extreme (a V-shape); *slow* means it took longer and may be consolidation.

**Valid swing** (TTrades' three questions)
- An HTF C2/C3 closure counts only if a lower-timeframe candle closed through the series that made the C2 extreme.
- For a C2 that close must be inside the C2 candle; for a C3 it must be inside C2 or C3.
- A closure without that CISD is reported and ignored. So is a CISD without a closure.

**Ideal formation:** the closure candle itself also closes through the HTF opposing series.

**POI** (shown as the model's quality):
- a PDL/PDH or PWL/PWH raid;
- an unmitigated HTF FVG;
- a relevant swing (C1's extreme was the extreme of the 3-candle lookback);
- an opposing C1 candle.

**EQ**
- C2 closing with the swing: full range.
- C2 closing against the swing: from the close to the extreme.
- C3 and continuation candles: full range.

**T-Spot**
- It spans the next HTF candle, from EQ to the closure's CISD level.
- If that level is not between EQ and the close, the zone runs from EQ to the close.
- No T-Spot is drawn when the candle closed on the wrong side of its own EQ.

**IC-CISD / wick formed:** inside the expansion candle, a CISD in the bias direction whose protected extreme is that HTF candle's own low (high). A later CISD that protects a higher low is a *continuation* CISD.

**Session liquidity**
- Each session's high and low becomes liquidity when the session ends, and stays so until price trades through it. The defaults (New York time) are Asia 20:00–00:00, London 02:00–05:00, NY AM 08:30–11:00 and NY PM 13:30–16:00; all are inputs.
- Untaken session levels are target candidates. A session level taken by the leg into a CISD makes that CISD's POI a "raid".

**Chart-timeframe FVGs**
- An FVG is three candles whose first and third wicks do not overlap.
- A body close through its 50% (CE) invalidates it; a close through the far side inverts it (IFVG).
- FVGs inside the T-Spot are listed as the PD array where the wick should react: a limit-order option, or wait for the CISD.

**POI of the wick CISD:** the panel and the alert name where the protected extreme formed. The options are:
- inside the T-Spot;
- inside an FVG of the same direction;
- a session high/low raid;
- beyond PDL/PDH;
- a raid of the previous HTF candle.

*Wick CISD must form at a POI* turns this into a filter.

**Entry**
- Market entry on the close of the wick CISD, while:
  - the model is alive;
  - EQ has not been lost;
  - the candle is less than 75% complete.
- *Order type:* market if 2R fits before the nearest liquidity target. Otherwise the panel gives the limit price that restores 2R, or says to wait for the next continuation.
- *Optional refined entry* (*Entry trigger = CISD or inversion*): inside the T-Spot, price closes through an opposing FVG before the CISD prints. This is TTrades' 1-minute inversion. The stop goes under the wick's low.

**Scaling in (add-ons)**
- While the model holds, each new CISD in the bias direction that protects a **higher low** (lower high) than the open trades opens an add-on. It needs EQ held and the candle not yet too late.
- The add-on's stop sits at its own protected swing. Add-ons are capped by *Max add-ons*.

**Size**
- Risk % of the account (the strategy uses current equity) over the stop distance, using the symbol's point value.
- Futures are sized in whole contracts, forex in 1k units (shown as lots), crypto to 0.0001.
- Add-ons risk a set % of the first trade's risk.

**Stop**
- *Swing* stop: beyond the protected extreme.
- *Body* stop: only if the series' bodies sit beyond 50% of the opposing run (from the leg's high to the low).
- *Auto* (the default) uses the body stop when that rule allows it, otherwise the swing stop.

**Targets**
- First target: 2R, where you take the partial.
- Then the nearest untaken liquidity: the C1/C0 extremes (formation liquidity), the previous HTF extreme, PDH/PDL or PWH/PWL.
- Then the projections.

**Projections**
- 0 is the CISD level and 1 is the series' body extreme; targets sit at −1, −2 and −2.5 (−4 and −4.5 optional).
- The panel gives the leg-size guide: large leg → about −1; average → −2 to −2.5; small → −4 to −4.5.
- *Wicks* mode anchors to the leg's high and low instead, as with the manual Fibonacci method.

**Management**
- Take the partial at 2R and let the runner go to liquidity or a projection.
- Trail **only** to a protected swing that forms after the *next* HTF wick has been confirmed.
- Break-even is allowed only when a protected swing forms at or beyond the entry.
- Each new continuation CISD is flagged as an add-on.
- A time-based exit is flagged at each HTF close. *Close open trades at the HTF close* makes it automatic.
- *ADR used up* says to take profits.
- With *Close trades when the bias is invalidated or flips* (the default), open trades are closed:
  - when an HTF candle closes beyond EQ;
  - when the C2 extreme is taken;
  - when an opposing C2/C3 with CISD forms.

**Invalidation:** only two kinds are tradable:
- an opposing C2/C3 with CISD (the panel flags a bias flip);
- an HTF close beyond EQ (the model ends).

Taking the C2 extreme also ends the model.

**Phase of price**
- *Expansion*: continuation closures, counted; after 3 or more the panel warns that a new phase is likely.
- *Retracement*: the wick is forming against the bias.
- *Consolidation*: inside candles, or no closures.
- *Manipulation*: a raid is in progress.
- *Reversal*: a valid swing against the prior expansion.

**Bias timeframe:** the last completed bias candle (for example yesterday's daily candle) is classified the same way. Its swing is checked on its own TTrades pair:
- Daily → 1H, Weekly → 4H, Monthly → Daily, 4H → 15m, 1H → 5m;
- that timeframe is rebuilt from chart bars, so a 15m chart still uses 1H CISDs for the daily;
- only when the chart can't build that timeframe does the check fall back to the model HTF.

The panel also tracks whether today respects the bias candle's EQ.

**SMT / PSP:** confluence only, never a trigger.
- **SMT:** the correlated market fails to take its C1 extreme while yours does (between C1 and C2).
- **PSP:** C1 or C2 closes a different colour on the two markets.

## Inputs

| Group | Main settings |
|---|---|
| Timeframes | Model pairing (Auto/Manual HTF), bias timeframe, time zone (default New York) |
| CISD | Which CISDs to show (Model / All / None), fast-CISD bar count, keep failed CISDs, search limit |
| HTF candles, EQ and T-Spot | Live HTF candles (count, offset), separators, HTF open, EQ, T-Spot, raids, labels |
| Targets and levels | Projections (and −4/−4.5), anchor (Bodies/Wicks), formation liquidity, PDH/PDL/PWH/PWL, ADR length |
| Sessions and FVGs | Session levels on/off, the four session times, sessions kept, FVG display (T-Spot / All / None), FVGs tracked, POI filter |
| Trade plan | Stop mode (Auto/Swing/Body), buffer in ticks, first target in R, partial %, the "too late" cut-off, draw plan, entry trigger, max add-ons, account size, risk %, add-on risk, bias exits, time exit |
| SMT / PSP | Correlated market (Auto/Manual/Off) |
| Panel and colours | Panel on/off, Full/Compact, position, text size, colours |
| Alerts | One toggle per event family |

## Alerts

- **Any alert() function call** gives one message per bar with every event that happened, in plain words, plus the ticker and pairing.
- **Fixed alerts** are available per event: `AIM FM · Wick CISD (entry)`, `C2 / C3 closure`, `HTF raid`, `Early C2 CISD`, `T-Spot entered` and `Invalidation`.

## Strategy version (orders and backtesting)

The strategy places exactly the trades the indicator plans:

- a market entry on the close of the signal bar, sized by risk %;
- two exits with the stop: the partial at the first target, and the runner at the runner target (or stop only when there is none);
- when a new HTF wick is confirmed, both exits are re-sent with the trailed stop;
- time, EQ and model-end exits close the trade at that bar's close.

Set capital, commission and slippage in **Strategy properties**. A bias flip is only known at the HTF close, so that exit fills on the close of the first bar of the next HTF candle. To send live orders, connect a broker in TradingView, or create an alert on the strategy for webhooks.

After changing the indicator, regenerate the strategy:

```bash
python FractalModel/tools/build_strategy.py
```

## Video transcripts (run on your computer)

YouTube blocks cloud servers, so the videos were studied through TTrades' written lessons, PDFs and chart images. To add the spoken detail, fetch every transcript in watch order on your own computer:

```bash
pip install yt-dlp
```

```bash
python FractalModel/tools/fetch_videos.py
```

- Transcripts are written to `videos/transcripts/` as `NN_<id>.md`, one timestamped paragraph per ~30 seconds.
- `--frames` adds 3×3 frame contact sheets (needs ffmpeg).
- `--only 1-12` fetches a subset.
- `--browser chrome` uses your browser's YouTube sign-in if YouTube asks for one.

The watch order is in [`videos/videos.tsv`](videos/videos.tsv). Push the transcripts folder and the guide and indicator can be checked against the spoken lessons.

## Limitations

- HTF candles are rebuilt from chart bars so every extreme has an exact bar. This needs the chart timeframe to divide the HTF evenly; the standard pairings do. Very early bars on the chart have no history yet.
- Session times default to the common New York ranges. TTrades notes that the exact kill zone matters less than the setup, so adjust them per market.
- Position size uses the symbol's point value and does not convert between the account currency and the quote currency.
- The indicator follows its own fills from bar highs and lows. In the strategy, TradingView's broker emulator does the fills, so the two can differ on bars that touch both the stop and a target.
- Both files were written and structurally checked outside TradingView (indentation, brackets, declaration order). Run **Save** in the Pine Editor once to confirm they compile on your account. Report any compiler message and it will be fixed.

## Modules

| Module | Guide section | Status |
|---|---|---|
| M1 · HTF candles built from chart bars (opens, separators, live candles) | Timeframe alignment | Built |
| M2 · CISD engine: intra-candle CISD, protected swings, failures | CISD · Protected swings · IC-CISD | Built, verified against the official demo |
| M3 · HTF raid and early C2 CISD | Candle 2 | Built |
| M4 · Closures (C2/C3/continuation), swing validation, ideal formation, POI | Building blocks · Confirming the swing | Built |
| M5 · EQ and T-Spot, model labels | EQ · T-Spot | Built, verified against the official demo |
| M6 · Projections, formation liquidity, PDH/PDL/PWH/PWL, ADR | Targets | Built, verified against the official demo |
| M7 · Trade plan: entry, stop (50% rule), 2R, liquidity, scaling, trailing, exits | Entries · Stops, targets and management | Built |
| M8 · Bias timeframe, validation and alignment | Daily bias | Built |
| M9 · SMT and PSP | SMT · PSP | Built |
| M10 · Phase of price and the status panel | Phases of price · Daily checklist | Built |
| M11 · Alerts | — | Built |
| M12 · Session highs/lows and chart-timeframe FVGs (POIs, T-Spot PD arrays, inversions, targets) | Liquidity · FVGs · Refined entries | Built |
| Strategy build: orders, sizing, scale-ins, exits | Entries · Management | Built (generated by `tools/build_strategy.py`) |

## Watch order (summary)

The TTrades library has no visible order, so the guide sets one:

- **1–42:** TTrades' own free-course sequence, from points of interest and liquidity through C2/C3, CISD, protected swings, entries, stops, targets, daily bias and phases of price to the 2026/2027 models.
- **43–75:** the remaining videos, grouped in a recommended order:
  - close the gaps in the core (#43–51);
  - execution and trade management (#52–59);
  - sessions and complete models (#60–66);
  - weekly profiles (#67–72);
  - optional entry refinements (#73–75).

The full table, with every title and link, is in the [guide](https://claude.ai/artifact/BfUGFgHzcPDREmMMUy3RTb).
