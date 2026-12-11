#!/usr/bin/env python3
"""Daily trend snapshot for topic picking. Runs in GitHub Actions (.github/workflows/trends.yml).

Writes trends/latest.md and trends/<YYYY-MM-DD>.md (keeps the last 14 days). Sources:
  1. YouTube "most popular" charts (Data API, channel's own project) for US and GB in the
     Science & Technology (28), Howto & Style (26) and Education (27) categories.
  2. Google Trends daily trending searches (public RSS) for US and GB.
  3. YouTube search autocomplete for niche seed phrases, US and GB.

Policy (owner, 2026-12-12): the channel targets the US. GB data is used ONLY to flag trends
that are shared by both countries ("US+UK"); GB-only items are never listed as topics.

Each source is optional: a failing source is noted in the file and the others still run.
Needs YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN for source 1 (youtube.readonly scope).
"""
import json, os, re, sys, urllib.parse, urllib.request, urllib.error
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "trends")
KEEP_DAYS = 14
UA = {"User-Agent": "Mozilla/5.0 (afmp-trends; +https://automationfixmyprocess.github.io/afmp-shorts/)"}
CATEGORIES = {"28": "Science & Technology", "26": "Howto & Style", "27": "Education"}
SEEDS = ["how to automate", "iphone tips", "iphone hidden", "android tips", "chatgpt",
         "gemini ai", "ai tool", "excel tips", "google sheets", "gmail tips",
         "windows 11 tips", "mac tips", "productivity apps", "shortcuts app"]
NICHE = re.compile(r"\b(iphone|ios|ipad|android|pixel|samsung|galaxy|chatgpt|openai|gemini|claude|"
                   r"copilot|ai|siri|alexa|excel|sheets|gmail|outlook|windows|mac|macos|macbook|"
                   r"chrome|shortcut|shortcuts|automat\w*|zapier|notion|app|apps|productivity|"
                   r"tips?|hacks?|prompts?|google|microsoft|apple|"
                   r"tech|laptop|phone|spam|scam|password|wifi|wi-fi)\b", re.I)


FOREIGN = re.compile(r"[\u0900-\u0dff\u0600-\u06ff\u0e00-\u0eff\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]|"
                     r"\b(hindi|bangla|bengali|tamil|telugu|malayalam|kannada|marathi|urdu|"
                     r"gujarati|punjabi|nepali|español|espanol|em portugues)\b", re.I)


def us_english(text):
    """Drop items aimed at non-US-English audiences (owner targets the US)."""
    return not FOREIGN.search(text)


def get(url, headers=None, timeout=30):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def access_token():
    data = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())["access_token"]
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        if "invalid_grant" in body:
            raise RuntimeError("Google sign-in expired (invalid_grant): owner must refresh YT_REFRESH_TOKEN")
        raise RuntimeError(f"token HTTP {e.code}: {body[:300]}")


def yt_popular(token, region, cat):
    q = urllib.parse.urlencode({"part": "snippet,statistics", "chart": "mostPopular",
                                "regionCode": region, "videoCategoryId": cat, "maxResults": 50})
    try:
        body = get(f"https://www.googleapis.com/youtube/v3/videos?{q}", {"Authorization": f"Bearer {token}"})
    except urllib.error.HTTPError as e:
        if e.code in (400, 404):  # chart not available for this category/region
            return []
        raise
    out = []
    for it in json.loads(body).get("items", []):
        if not us_english(it["snippet"]["title"]):
            continue
        sn, st = it["snippet"], it.get("statistics", {})
        out.append({"id": it["id"], "title": sn["title"], "channel": sn["channelTitle"],
                    "views": int(st.get("viewCount", 0)), "published": sn["publishedAt"][:10]})
    return out


def google_trends(geo):
    root = ET.fromstring(get(f"https://trends.google.com/trending/rss?geo={geo}"))
    ns = {"ht": "https://trends.google.com/trending/rss"}
    out = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        traffic = (item.findtext("ht:approx_traffic", default="", namespaces=ns) or "").strip()
        news = [n.findtext("ht:news_item_title", default="", namespaces=ns)
                for n in item.findall("ht:news_item", ns)][:1]
        if title:
            out.append({"term": title, "traffic": traffic, "news": (news[0] if news else "").strip()})
    return out


def yt_suggest(seed, gl):
    q = urllib.parse.urlencode({"client": "firefox", "ds": "yt", "hl": "en", "gl": gl, "q": seed})
    data = json.loads(get(f"https://suggestqueries.google.com/complete/search?{q}").decode("utf-8", "replace"))
    return [s for s in data[1] if s.lower() != seed.lower() and us_english(s)]


def fmt_views(n):
    return f"{n/1e6:.1f}M" if n >= 1e6 else f"{n/1e3:.0f}K" if n >= 1e3 else str(n)


def main():
    today = datetime.now(timezone.utc).date()
    lines = [f"# Trend snapshot {today.isoformat()} (UTC)", "",
             "Auto-generated by engine/fetch_trends.py. **US is the target audience.** `US+UK` = also "
             "trending in the UK (a stronger signal). UK-only items are left out on purpose.",
             "Use as topic *input* only: pick what fits the niche, still verify every fact, "
             "never copy another creator's video.", ""]
    problems = []

    # 1. YouTube most-popular charts
    lines += ["## 1. Most-watched on YouTube (US) — tech / how-to / education charts", ""]
    try:
        token = access_token()
        for cat, name in CATEGORIES.items():
            us, gb = yt_popular(token, "US", cat), yt_popular(token, "GB", cat)
            gb_ids = {v["id"] for v in gb}
            lines.append(f"### {name}")
            if not us:
                lines += ["- (no US chart for this category today)", ""]
                continue
            for v in us[:25]:
                tag = " **US+UK**" if v["id"] in gb_ids else ""
                lines.append(f"- {v['title']} — {v['channel']} · {fmt_views(v['views'])} views · "
                             f"{v['published']}{tag}")
            lines.append("")
    except Exception as e:  # noqa: BLE001
        problems.append(f"YouTube charts: {e}")
        lines += [f"- FAILED: {e}", ""]

    # 2. Google Trends
    lines += ["## 2. Trending Google searches (US, last ~24 h)", "",
              "Niche-relevant terms are marked 🔧. Most daily trends are news/sports — ignore those.", ""]
    try:
        us = google_trends("US")
        try:
            gb_terms = {t["term"].lower() for t in google_trends("GB")}
        except Exception as e:  # noqa: BLE001
            gb_terms = set()
            problems.append(f"Google Trends GB: {e}")
        for t in us:
            mark = "🔧 " if NICHE.search(t["term"]) else ""
            tag = " **US+UK**" if t["term"].lower() in gb_terms else ""
            news = f" — _{t['news']}_" if t["news"] else ""
            lines.append(f"- {mark}{t['term']} ({t['traffic'] or '?'} searches){tag}{news}")
        lines.append("")
    except Exception as e:  # noqa: BLE001
        problems.append(f"Google Trends US: {e}")
        lines += [f"- FAILED: {e}", ""]

    # 3. YouTube autocomplete
    lines += ["## 3. What people type into YouTube search (US autocomplete)", ""]
    ok = 0
    for seed in SEEDS:
        try:
            us = yt_suggest(seed, "us")
            try:
                gb = {s.lower() for s in yt_suggest(seed, "gb")}
            except Exception:  # noqa: BLE001
                gb = set()
            items = [f"{s} (US+UK)" if s.lower() in gb else s for s in us[:10]]
            lines.append(f"- **{seed}** → " + "; ".join(items))
            ok += 1
        except Exception as e:  # noqa: BLE001
            lines.append(f"- **{seed}** → FAILED: {e}")
    if ok == 0:
        problems.append("YouTube autocomplete: all seeds failed")
    lines.append("")

    if problems:
        lines += ["## Problems", ""] + [f"- {p}" for p in problems] + [""]

    os.makedirs(OUT_DIR, exist_ok=True)
    text = "\n".join(lines)
    for name in ("latest.md", f"{today.isoformat()}.md"):
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8") as f:
            f.write(text)
    cutoff = today - timedelta(days=KEEP_DAYS)
    for fn in os.listdir(OUT_DIR):
        m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})\.md", fn)
        if m and datetime.fromisoformat(m.group(1)).date() < cutoff:
            os.remove(os.path.join(OUT_DIR, fn))

    print(f"Wrote trends/{today}.md; problems: {len(problems)}")
    for p in problems:
        print(f"::warning::{p}")
    if len(problems) >= 3:
        sys.exit("::error::All trend sources failed")


if __name__ == "__main__":
    main()
