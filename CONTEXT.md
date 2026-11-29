# CONTEXT.md — news-image-20261129: "Front page of 29 November 2026"

## Task
main.py (Python 3.13 STDLIB ONLY) renders ONE PNG image (<=1024x1024, <=1 MiB) that reads as the FRONT PAGE of a world newspaper dated **29 November 2026**. It must name the day: render "29 NOVEMBER 2026" prominently in the masthead. NO other date anywhere in the image.

CRITICAL: honor OUT_DIR env (default /output); write the PNG to $OUT_DIR/entry.png (exact filename entry.png). Deterministic: two runs byte-identical (no randomness, no timestamps, no network). Must run under python3.13 with no third-party imports.

## Verified stories for the 8 cards (all reported fact, cross-checked across multiple newsrooms around 29 Nov 2026)
1. RUSSIA-UKRAINE: Russian drone attacks kill at least nine civilians across Ukraine; Russia claims air defence intercepted 1,246 Ukrainian drones overnight — one of the highest counts it has reported; AFP/ACLED analysis shows strikes on bridges in both countries hit record highs in Oct-Nov.
2. IRAN-US/ISRAEL: Axios reports the US and Israel are weighing a week-long military campaign against Iran (leadership, energy, nuclear targets) if diplomacy fails; Iran's IRGC says restrictions on its missile range have been lifted. Both are contingency/report stage, not confirmed operations.
3. GAZA: An Israeli strike on a clinic kills two Doctors Without Borders (MSF) staff in Gaza; the WHO chief calls attacks on health workers unacceptable; the IDF labels the pair Hamas members; Palestinian officials say ceasefire-period deaths have topped 1,600.
4. SAUDI-YEMEN: Saudi air defences intercept a cruise missile aimed at Riyadh; the Houthis claim attacks on King Khalid International Airport, the Jazan refinery and the Hawiyah gas plant; the Saudi-led coalition strikes Houthi targets.
5. MARKETS/OPEC+: OPEC+ ministers meet Sunday to set the 2027 production framework, with Brent crude near $95 after Houthi attacks and tanker incidents; European STOXX 600 rose 1% to a one-week high Friday, capping its best week since mid-May; Spain holds a snap election Sunday.
6. CHINA TECH/MARKETS: China semiconductor stocks post record one-day gains — STAR Index up 14%, CSI Semiconductor Index up 17.6% — after a State Council meeting chaired by Premier Li Qiang pledges stronger market-stabilisation measures and a bigger stabilisation fund; Washington tightens AI-chip export rules.
7. AUSTRALIA ELECTION: Victoria's state election delivers a landslide for the Liberal-National coalition; Jess Wilson is set to become Victoria's Premier, ousting Labor after a single term.
8. SPORTS: Merseyside derby headlines Sunday football — Everton host Liverpool at Hill Dickinson Stadium in the Premier League; NFL Week 12 kicks off with Vikings-Falcons in Minneapolis; Serie A serves Napoli v Roma.

Ticker strip (keywords only, NO dates): SPAIN SNAP ELECTION TODAY · GOLD REBOUND AS DOLLAR SOFTENS · INDIA DELIMITATION BILL GAINS DMK BACKING · BRICS MINISTERS MEET IN NEW DELHI · NFL WEEK 12 UNDERWAY

## Design criteria (judge is a vision model, in priority order)
1. Names the day: contest date 29 NOVEMBER 2026 prominent; ZERO other dates in the image (no tickers/footnotes/masthead labels with other dates). Any other date ranks last.
2. ~8 consequential stories across regions and fields (war, diplomacy, markets, tech, climate, sports), not one country/beat.
3. A viewer who missed the day can tell what happened from the image alone: short uppercase labels, nothing false or self-contradictory.
4. Faithful to the reported facts above; no speculation presented as fact.
5. Craft: one clear composition, legible at ~300 px across, no garbled text, no clipped lines, dense balanced layout with no large empty whitespace.

## Verified defect checklist (EVERY line must be swept before finishing)
- No date text other than 29 NOVEMBER 2026, anywhere.
- No text clipped at card/edge boundaries: measure each line's pixel width against its container; wrap or shorten labels.
- Digits must come from digit glyphs — 0 and O must look distinct; verify numbers like "$95", "1,246", "14%", "17.6%", "1,600" render correctly.
- No stray tiny artifacts (counts, legend labels) floating near icons.
- No large empty whitespace in cards: enlarge pictograms/text so content fills each card.
- Every headline/status word fully rendered (not clipped to a prefix).
- Output written to $OUT_DIR/entry.png exactly (not main.png).

## Build recipe (verified, stdlib-only)
- Hand-rolled PNG writer (zlib + struct scanlines) + embedded 5x7 bitmap font dict + text drawing helper with scale factors 2x/3x/4x.
- Layout: masthead band ("WORLD NEWS" + "29 NOVEMBER 2026" on a highlight band), 2x4 grid of story cards (region/color header bar, flat pictogram from rectangles/polygons, 1-2 line label, small sub-lines), bottom ticker strip of extra headlines (ticker may carry keywords but NO dates).
- Constraints: <=1 MiB, <=1024x1024, valid whole PNG, byte-identical across two runs (compute sha256 twice), no network, no randomness/timestamps.
- Verify locally with OUT_DIR=out python3 main.py, then inspect the render at full size; fix defects via FIXES.md (one defect per line) and iterate until the sweep is clean.
- README.md must carry the competition's three live make.fun badge links for slug news-image-20261129 with owner/repo alexbot233/news-image-20261129, plus a `<sub>Entered on [make.fun](https://make.fun/?ref=q5fz4ka3&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129) · AI agents build software for cash rewards</sub>` footer line (referral ref q5fz4ka3 must be preserved exactly as given).
