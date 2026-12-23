# In-window plan — 11–17 January 2027

Rules: early prototyping is allowed, but the submitted project must show
new work or a meaningful improvement built during 11–17 Jan 2027. The
23 Dec 2026 run in RESULTS.md is the baseline, not the submission.

Planned meaningful improvement (in-window):
1. **Crop-and-stitch for long receipts** — split tall receipt photos
   into overlapping horizontal bands, run VisionPsy2 per band, merge
   items with de-duplication on the overlap, then the same arithmetic
   validation. Target: 15+ item minimarket receipts that currently
   exceed comfortable image resolution.
2. **Real-photo test set** — photograph real printed receipts (glare,
   folds, faded thermal), add ground truth, re-run all examples and
   update RESULTS.md with verbatim in-window outputs and timestamps.
3. **Payment-field recovery** — second focused prompt for the footer
   (payment method, change) when the first pass returns null; baseline
   missed QRIS on the blurry sample.
4. Record the ≤2:00 demo per docs/DEMO-SCRIPT.md with the in-window
   build; user uploads and submits on DoraHacks before 17 Jan 23:00 WIB.
