# Demo video script (≤ 2:00, required)

Record screen + voiceover (or captions). Public link, playable without
login (YouTube unlisted/public recommended by organisers). Must show the
task start to finish including one tricky case.

| Time | Screen | Say / caption |
|---|---|---|
| 0:00–0:10 | StrukLens home | "This is StrukLens. It turns a paper receipt into a checked expense ledger — entirely offline, read by QVAC VisionPsy2-850M running on this machine." |
| 0:10–0:25 | Click sample "Minimarket (clean)", press Read | "One photo, one prompt. No cloud — the image only goes to a local llama.cpp server." |
| 0:25–0:45 | Result table fills, green "All numbers reconcile" | "Six items, quantities, unit prices, total — and every number cross-checked: items sum to the printed total." |
| 0:45–1:00 | Save to ledger, show ledger + CSV export click | "Save, and it's in the ledger. Export CSV for any budgeting tool." |
| 1:00–1:35 | Tricky case: "Blurry + crumpled" sample, Read | "Now the hard one: blurred, rotated, a shadow across the middle, a discount line. Items, subtotal, discount and total all reconcile." (Baseline run 23 Dec 2026: numbers exact; re-verify in-window and adjust narration to the actual result — never fake a flag.) |
| 1:35–1:50 | Payment field empty; type QRIS; save | "The one thing it missed is the payment method — the form asks me instead of guessing. One cell, done." If a flag does appear in the in-window run, correct that cell live instead. |
| 1:50–2:00 | Raw answer audit trail + ledger | "The raw model answer stays visible for audit. StrukLens: your receipts, read on your device, checked before they're saved." |

Recording checklist:
- [ ] Model server + app started fresh; sample buttons work
- [ ] Browser zoom ~110%, notifications off, no personal data on screen
- [ ] Total runtime ≤ 2:00; tricky case included
- [ ] Upload, open link in private window to verify no-login playback
- [ ] Paste link into DoraHacks Build form (+ Video, beside + GitHub Repo)
