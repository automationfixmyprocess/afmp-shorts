# Channel insights

## Format reset 2026-12-23 (owner: "something is really off track")
- **Likely main cause: people don't stay.** ~26% engaged views, ~44% watched; Shorts-feed views fell 277 -> 96 in a week.
  Still title card, silent text slides, ~8 s of ending. All replaced by format v2 (RUNBOOK).
- **Second cause: topics are useful but not surprising.** Best: call screening 89, smart TV tracking 55. Prefer those kinds.
- **No subs is expected at this size:** 725 views is too few to judge. Fix staying power first, then subs.
- Overrides below: "Keep the neon hook" is cancelled.

Updated by the weekly review. The daily run reads this before choosing topics.

## Review 2026-12-21 (Mon) — week 2 (Dec 14–20), 21 Shorts

**Numbers:** Analytics (lags to Dec 18) 214 Short views Dec 14–18 vs 340 for Dec 7–13 (−37%). Engaged-view
rate **25.7%** (55/214), up from 19.4% — the shorter hooks helped. Avg % viewed 43.8% (was 45.9%).
Likes 0 (was 4), comments 0, subs 0 (lifetime subs 0, channel views 720, 45 public videos).
Traffic: **YouTube search 104 views (49%, was 14%)**, Shorts feed 96 (45%, was 81% / 277 views).
Top search terms: "today date", "date today", "today's date", "how to screen record on mac".
US share: still not measurable (country report = 0 for US + Germany, below threshold).
YPP: Subs 0/500 · Shorts views (30d = whole channel life) 598, engaged 132 / 3M · uploads ✔.
Lifetime views (own API, Dec 21) of this week's Shorts — category avg: TV 55 (1) · Excel 52 (1) ·
Windows 22 (1) · Mac 16 (1) · phone 13.2 (8) · Gmail 11.3 (3) · AI tools 6.7 (3) · **AI prompting 1.3 (3)**.
Top: Smart TV tracking off 55 (2 days old), Excel insert today's date 52, iPhone auto Low Power 37 (66% viewed).
Bottom: AI gift ideas 0, AI holiday dinner 0, AI fridge recipe 1, Google Maps ETA 1.
All-time category avg: Excel 34.5 (2) · phone 20.0 (16) · AI tools 11.6 · Gmail 11.2 · AI prompting 8.5 (8).
No reliable signal from slot, length, music or tap_demo this week (both breakouts were lofi/evening-ish
but driven by search topic). Neon hook vs old: only 2 neon Shorts have analytics yet → decide Dec 28.
Last week's 3 retitles (Windows clipboard, text replacement, Gmail undo send) did not move (0/1/1 views).
Thumbnail test: 26 older Shorts +41 views since Dec 15; channel-page views 0 → 13. Too small to call.

**What to do this week (Dec 21–27)**
- **Search-first topics.** Every Short answers one exact phrase people type into YouTube/Google
  (check trends/latest.md autocomplete). Title = that phrase, "How to … (device/app)". Both breakouts did this.
- **AI prompting: max 2 per week** (was ~1/day), and only as a searched task ("How to use ChatGPT to …").
  Generic "make AI do X" prompting Shorts average 1.3 views this week.
- **More quick Office/PC shortcuts and "turn this off" settings:** 1 per day from Excel / Windows / Mac /
  smart TV / privacy settings (Excel avg 34.5, TV 55). Lift last week's Windows+Sheets cap to 3/week.
- **Phone tips stay 1 per day**, search-phrased, iPhone first (iPhone > Android in US search).
- **Christmas window:** Dec 24–27 lean on new-device searches — "how to set up new iPhone", "transfer
  data to new iPhone", "set up new smart TV / turn off ads", "AirPods tips", gift-card/returns apps.
- **Keep the neon hook and ~2 s hooks** (engaged rate up to 26%); judge neon vs old on Dec 28.
- **Music: stop the lofi/7 PM experiment as a rule** — no music effect is visible; just never repeat a style
  twice in a row. **Slots unchanged** (week 2 of 3; slot data still confounded).
- **Retitle only within 48 h** of posting (older retitles haven't moved). Retitled AI gift ideas + AI
  holiday dinner to Christmas search phrases today — check Dec 28.

**Data/tooling notes for future reviews** (2026-12-23: analytics now from own API — `stats/analytics/`; Windsor notes below only matter for comments)
- Windsor's shared YouTube quota can be used up when the Monday run starts (13:11 IST = 07:41 UTC); it resets at
  **08:00 UTC** (midnight PT). If it fails, wait until after 08:00 UTC and retry.
- New fallback: run the upload workflow in `stats` mode (read-only, ~2 units of our own quota):
  `gh api -X POST repos/automationfixmyprocess/afmp-shorts/actions/workflows/upload.yml/dispatches -f ref=main -f 'inputs[mode]=stats'`
  → `stats/<date>.csv` with lifetime views/likes/comments per video + subscriber count (`_channel` row:
  views=channel views, likes=subscribers, comments=public videos).
- Windsor trial only returns the **last 30 days** — use `last_30dT` for "all time" and as the 90-day
  monetization proxy until the plan changes (owner decision; never upgrade/spend).
- Analytics lags 2–3 days; per-video lifetime views come from `stats/` or `video_view_count`.
- `country` returns 0 views until the channel passes YouTube's geography threshold — retry weekly.

## Viewer requests
- (none yet — 0 comments on the channel as of Dec 21)

## Standing rules
- Format v2: demo first, voice, 14–25 s, hook ≤ 8 words.
