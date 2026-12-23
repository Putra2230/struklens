# DoraHacks submission pack — VisionPsy Hackathon

Window: submit 11 Jan 2027 12:00 UTC – 17 Jan 2027 16:00 UTC
(19:00 – 23:00 WIB). Register first on
https://dorahacks.io/hackathon/visionpsy/detail (needs the user's own
DoraHacks account — do not create accounts for the user).

## Project description (paste-ready draft)

**StrukLens — receipts that read themselves, offline**

Who it helps: anyone in Indonesia whose daily spending ends in paper
receipts (struk) from minimarkets, warungs and pharmacies, and who won't
upload a record of everything they buy to a cloud scanner.

What we built: a local web app where QVAC VisionPsy2-850M (GGUF, via
llama.cpp) reads a receipt photo into structured JSON — store, date,
items, tax, discount, total — followed by deterministic normalisation of
Indonesian amount formats and an arithmetic cross-check (items vs
subtotal vs printed total). Mismatches are flagged for one-cell human
correction instead of being silently saved. Confirmed receipts go to a
browser-local ledger with CSV export. The raw model answer stays visible
as an audit trail. No cloud, no account: images only ever reach
127.0.0.1.

What we reused: VisionPsy2-850M-GGUF weights + mmproj (Apache-2.0),
llama.cpp server. Everything else (prompt, parser, validator, UI, sample
receipt generator, tests) is ours. Sample receipts are fictional.

Built/improved during the hackathon week: [FILL IN 11–17 Jan — the
meaningful improvement, e.g. crop-and-stitch for long receipts +
real-model RESULTS.md runs + demo video. Prototype existed before the
window; do not submit it unchanged.]

## Form answers (draft)

1. Model setup: VisionPsy2-850M-GGUF Q4_0 + mmproj Q8, llama.cpp
   llama-server on [device], temperature 0, image-first prompt in
   app/prompt.py, non-thinking mode. App itself is Python stdlib only.
2. Results: RESULTS.md in the repo root (three examples incl. one
   blurry/rotated/shadowed receipt, verbatim model answers).
3. Difficult case for Research: [FILL IN from the actual blurry-case run
   — expected vs returned vs requested improvement.]

## Checklist

- [ ] User registers on DoraHacks (own account) before 17 Jan 16:00 UTC
- [ ] In-window improvement shipped + RESULTS.md filled with real runs
- [ ] Demo video ≤2:00 uploaded, public link verified without login
- [ ] Repo public, README setup/run commands verified from clean state
- [ ] Submit Build form: description, + Video link, + GitHub Repo link,
      three form answers; Community Reach link optional (skip X posting)
