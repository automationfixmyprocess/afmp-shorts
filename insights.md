# Channel insights

Updated by the weekly review (Mondays). The daily run reads this before choosing topics.
Detailed review doc: https://claude.ai/artifact/GoGmRN7abSGgENUmDfoBCD

## Review 2026-12-28 (Mon) — week 3 (Dec 21–27), 21 Shorts (15 in format v2)

**Numbers:** channel views 720 → 2,162 (**+1,442**, ~4× the week before). Analytics (lag to Dec 25): 1,071 views
Dec 21–25 vs 215 Dec 14–18; engaged rate **34.8%** (was 28.3%). Likes 8, shares 2, comments 1 (negative, skipped),
**subs 0** (lifetime 0). Traffic Dec 21–25: Shorts feed 541 (was 116), search 509 (was 218), channel page 5.
Top searches: "how to transfer data from iphone to iphone" 10, "macbook trackpad" ×8, "disable smart tv tracking" 3.
US share: 266 of 1,071 (≥25%; India 191 ≈18%; rest below YouTube's threshold).
YPP: Subs 0/500 · Shorts views (90d) ~2.2K/3M · uploads ✔.
**Format v2 first look:** 15 v2 Shorts avg 83 views (median 31) at 0–5 days vs old format avg 15 (median 12) at 1–7 days;
engaged 35.8% vs 29.5%; avg viewed 79% vs 54%; 14.3 s vs 10.7 s watched. Likes/1,000 flat (5.6 vs 6.3), subs 0.
Top: New iPhone transfer 299, TV motion smoothing 233, 2 AirPods 226, Apple gift card 159, Mac right-click 118.
Bottom: duplicate photos 3 (1 day old), Gmail mute 4, Stolen Device Protection 6.
v2 category avg: TV 233 · phone 139 · Mac 64 · AI tools 55 · Windows 35 · Excel 22 · Gmail 13.
Thumbnail test closed: 26 older Shorts +53 views since Dec 15, no visible effect; thumbnails stay.

**What to do this week (Dec 28 – Jan 3)**
- **Format v2 for every Short** (no change). Decide Jan 4 at ~30 v2 Shorts; aim 40%+ engaged.
- **New-gift week: ≥1 new-device setup Short a day through Jan 1** — new iPhone/iPad/Mac/Apple Watch/AirPods/smart TV/
  Android setup and "turn this off" settings. From Jan 2 switch to New Year topics (habit tracker in Google Sheets,
  calendar/focus settings, "new year phone cleanup").
- **Mix per day:** 1 phone tip + 1 TV/Mac/Windows setting + 1 of (Excel, ChatGPT practical task, Sheets, Gmail).
  Caps per week: Excel 2, ChatGPT 2, Gmail 1. **No generic AI-prompting Shorts** (avg 9 views all-time).
- **Title = moment + search phrase:** "New Mac? How to …", "Why your TV looks weird (turn this off)". The first
  spoken line names the viewer's situation ("Got a new …?", "If your … does X…"). Risk/chore hooks did worst.
- **Subscribers are now a main goal (owner, Dec 28)** — follow RUNBOOK "Subscriber growth": "tomorrow:" outro on odd
  dates (Dec 29, 31, Jan 1, 3), default outro on even dates; one 3-part series this week — **"New iPhone setup"
  Part 1/3–3/3 in the AM slot Dec 31–Jan 2** (best category + the new-gift moment). Compare subs per 1,000 views on Jan 4.
- **Slots:** times stay (10–11 AM / 2–3 PM / 7 PM ET; 3 weeks of data, old format: AM 21, mid 21, PM 15 views per
  Short, but every AM Short was a phone tip). **Rotate the phone tip through all three slots** (Dec 29 AM, Dec 30 mid,
  Dec 31 PM, repeat) so slot and topic separate.
- **US reach (≥25%):** US English, US carriers/services, $ prices; skip tips that only matter outside the US.
- **Length and music:** no signal (tracks topic). Keep 15–22 s; keep rotating music styles.
- **Retitles:** none until the own-API sign-in is redone (edits scope missing); earlier retitles never moved views.

**Series "New iPhone Setup" (AM slot):** Part 1/3 Dec 31 = Stop spam texts (Screen Unknown Senders). Part 2/3 Jan 1 = Send Last Location
(Find My). Part 3 (Jan 2, AM) still to make — ideas: Always On display off, Medical ID/Emergency contacts.
Part 2 ends "Follow for part 3 tomorrow."; Part 3 default outro.

## Earlier weeks (short)
- Week 2 (Dec 14–20): 214 views Dec 14–18, engaged 25.7%, 0 subs. Search rose to 49% of views. Excel/TV breakouts
  came from exact search phrases ("insert today's date in excel", "turn off smart tv tracking"). AI prompting avg 1.3.
- Format reset Dec 23 (owner: "something is really off track"): people didn't stay (~26% engaged, ~44% viewed) on
  still title cards and silent text slides → format v2 (RUNBOOK). Neon hook cancelled; neon look is thumbnails only.

**Data/tooling notes for future reviews** (own-API analytics still not authorised on Dec 28 — `check` says analytics NO, edits NO; Windsor used as interim)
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
- (none yet — 1 comment on the channel as of Dec 28, negative, skipped)

## Standing rules
- Format v2: demo first, voice, 14–25 s, hook ≤ 14 words, problem/moment first.
