# FF14 Guides

Cinematic, self-contained guide sites for *Final Fantasy XIV: Dawntrail*.

**Live:** <https://guide.kosmos14.date>

Every page is a single HTML file with its CSS and JavaScript inline — no fonts,
scripts, images or CDNs. The pages work offline, from a USB stick, or from
`file://`.

## Pages

| Page | Path | What it covers |
| --- | --- | --- |
| Three Paths | `/` | Landing page — pick a job |
| Bard — The Resonance | `/bard-guide.html` | Song cycle, the 11-GCD opener, 3-6-9 vs 3-3-12, priority ladders, AoE swaps, level-sync floors |
| Dancer — The Ember Waltz | `/dancer-guide.html` | Dance steps and the 1.5s weave lock, pre-pull and burst table, 30/60/120 cadence, Dance Partner tiers |
| Scholar — Opener & Rotation | `/scholar-guide.html` | The 11-GCD opener, the Aetherflow economy, early refresh, healing ladder |
| Five Machines | `/brd/` `/dnc/` `/sch/` `/sam/` `/rpr/` `/pct/` | Interactive isometric figures for five mechanics per job — Bard, Dancer, Scholar, Samurai, Reaper, Pictomancer |

## Layout

```
sites/                              published root
  index.html                        landing page
  bard-guide.html                   Bard — The Resonance
  dancer-guide.html                 Dancer — The Ember Waltz
  scholar-guide.html                Scholar — Opener & Rotation
  brd/ dnc/ sch/ sam/ rpr/ pct/     Five Machines pages, one index.html each
  404.html
docs/
  scholar-opener-and-rotation.md    long-form Scholar write-up, with sources
.github/workflows/pages.yml         publishes sites/ to GitHub Pages
```

## Running locally

```bash
cd sites && python -m http.server 8080
# then open http://127.0.0.1:8080/
```

Opening `sites/index.html` straight from disk works too.

## Checks

```bash
python -m unittest discover -s tests   # links, inline-script syntax (needs node), ids, engine copies
node --test tests/                     # 404 page counter parsing
```

The six Five Machines pages each inline the same engine. Their generator is not in
this repo, so an engine fix must land in all six copies; `test_engine_copies_identical`
fails if one copy drifts.

## Notes

- All art is inline SVG or canvas — nothing is a bitmap.
- Every animation sits behind `prefers-reduced-motion`.
- Potencies and timings are patch 7.55; where community sources disagree, the
  Lodestone value wins.
