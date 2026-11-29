# Defect sweep

Date sweep: only "29 NOVEMBER 2026" is drawn; no weekday, month or year token appears elsewhere in the image.
Width guard: the "INTERCEPTED" hero label overflowed its 124px box by 6px; shortened to "DOWNED".
Glyph coverage: "PLANT; COALITION" requested a semicolon that the font lacks; changed to "PLANT, COALITION".
Card clipping: the nine-line sub-stacks overran the card border by 2px; their line cadence was reduced from 16px to 15px.
Ticker balance: the second ticker line ended early and the third sat left-aligned; BRICS moved onto line two and the NFL item is centred between rules.
Card density: every card now fills 47-50% of its face with artwork or text, leaving no large empty areas.
Attribution: "IRGC LIFTS RANGE RESTRICTIONS" stated a claim as fact; changed to "IRGC SAYS RANGE LIMITS LIFTED".
Determinism: two fresh runs produced byte-identical PNGs (sha256 matched), size 27,132 bytes.
Output path: the program writes only $OUT_DIR/entry.png (default /output/entry.png); no alternate image filename is created.

- Defect: SPORT card (bottom-right) had touching sub-lines ("VIKINGS VS FALCONS"/"IN MINNEAPOLIS", "SERIE A: NAPOLI"/"VS ROMA") and a last line too near the card border; trimmed to five short lines (venue, NFL Week 12 opener, Serie A tie) on a 26px cadence, giving 12px clear gaps between 14px glyph rows, with asserted >=2px inter-row clearance and >=16px margin to the paper edge (20px actual), all measured clean on the regenerated PNG.
