#!/usr/bin/env python3
"""Upload every `ready` row in tracker.csv to YouTube with the channel's own API project.

Runs in GitHub Actions (.github/workflows/upload.yml). Needs three env vars, stored as
GitHub repository secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.

For each ready row (oldest publish time first):
  - metadata comes from specs/<slug>.meta.json (Shorts) or specs/long/<slug>.meta.json (long-form)
  - keeps its tracker slot if it is >= 1 h ahead and no other row uses it; otherwise takes the
    earliest open slot >= 1 h ahead (Shorts: RUNBOOK slots; long-form: 5 PM ET next free day)
  - uploads as private with publishAt = slot, then marks the row `scheduled` with video_id/url.
Stops at the first quota/limit error and leaves the remaining rows `ready`.

Modes:  python3 engine/upload_youtube.py            upload
        python3 engine/upload_youtube.py --upload-one  upload only the oldest ready row (test)
        python3 engine/upload_youtube.py --check    verify credentials + channel, no upload
        python3 engine/upload_youtube.py --dry-run  print the slot plan, no network
        python3 engine/upload_youtube.py --thumbnails  only set missing thumbnails (upload mode does this too)
        python3 engine/upload_youtube.py --stats    read-only: lifetime views/likes/comments per tracker video
                                                    + subscriber count -> stats/<UTC date>.csv
        python3 engine/upload_youtube.py --analytics  YouTube Analytics API reports (whole channel life, no 30-day cap)
                                                    -> stats/analytics/<UTC date>/*.csv   (needs yt-analytics.readonly)
        python3 engine/upload_youtube.py --edits    apply edits/pending.json (retitle, description, tags, pull)
                                                    -> log in edits/done.csv            (needs youtube.force-ssl)
The daily scheduled run (upload mode) also runs --edits and --analytics when the sign-in has those scopes.
Since 2026-12-23 Windsor is used ONLY for comment replies; everything else goes through this script.
"""
import csv, json, os, sys, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACKER = os.path.join(ROOT, "tracker.csv")
ET = ZoneInfo("America/New_York")
EXPECTED_CHANNEL = "AutomationFixMyProcess"
WEEKDAY_SLOTS = [time(11), time(15), time(19)]
WEEKEND_SLOTS = [time(10), time(14), time(19)]
LONG_SLOT = time(17)
FREE_STATUSES = {"skipped", "pulled"}  # rows with these statuses don't hold a slot


def now_et():
    return datetime.now(ET)


def parse_et(s):
    return datetime.fromisoformat(s).astimezone(ET) if s else None


def fmt_et(dt):
    return dt.astimezone(ET).isoformat()


def short_slots_from(start):
    day = start.date()
    for _ in range(60):
        for t in (WEEKEND_SLOTS if day.weekday() >= 5 else WEEKDAY_SLOTS):
            yield datetime.combine(day, t, ET)
        day += timedelta(days=1)


def long_slots_from(start):
    day = start.date()
    for _ in range(60):
        yield datetime.combine(day, LONG_SLOT, ET)
        day += timedelta(days=1)


def plan(rows, now):
    """Return [(row, slot_dt)] for ready rows, in upload order, updating nothing."""
    earliest = now + timedelta(hours=1)
    ready = [r for r in rows if r["status"] == "ready"]
    ready.sort(key=lambda r: parse_et(r["publish_at_et"]) or earliest)
    used = {parse_et(r["publish_at_et"]) for r in rows
            if r["status"] not in FREE_STATUSES and r["status"] != "ready" and r["publish_at_et"]}
    out = []
    for r in ready:
        want = parse_et(r["publish_at_et"])
        if want and want >= earliest and want not in used:
            slot = want
        else:
            gen = long_slots_from(earliest) if r["category"] == "long-form" else short_slots_from(earliest)
            slot = next(s for s in gen if s >= earliest and s not in used)
        used.add(slot)
        out.append((r, slot))
    return out


def load_meta(row):
    slug = row["slug"]
    p = os.path.join(ROOT, "specs", "long" if row["category"] == "long-form" else "", slug + ".meta.json")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


# ---------- YouTube API ----------
class QuotaError(Exception):
    pass


def http(req, data=None):
    try:
        with urllib.request.urlopen(req, data=data, timeout=600) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        if e.code in (403, 429) and any(k in body for k in
                ("quotaExceeded", "uploadLimitExceeded", "uploadRateLimitExceeded", "rateLimitExceeded", "dailyLimitExceeded")):
            raise QuotaError(body[:500])
        raise RuntimeError(f"HTTP {e.code} {req.full_url.split('?')[0]}: {body[:800]}")


def access_token():
    data = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode()
    try:
        _, _, body = http(urllib.request.Request("https://oauth2.googleapis.com/token", method="POST"), data)
    except RuntimeError as e:
        if "invalid_grant" in str(e):
            raise SystemExit("::error::Google sign-in expired or revoked (invalid_grant). "
                             "Owner must redo the sign-in step and update YT_REFRESH_TOKEN.")
        raise
    return json.loads(body)["access_token"]


def my_channel(token):
    req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet,contentDetails&mine=true",
                                 headers={"Authorization": f"Bearer {token}"})
    _, _, body = http(req)
    items = json.loads(body).get("items", [])
    return items[0] if items else None


def recent_uploads(token, channel):
    """{title: video_id} for the channel's last 50 uploads (private ones included), to avoid double uploads."""
    pl = channel.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
    if not pl:
        return {}
    req = urllib.request.Request(
        f"https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&maxResults=50&playlistId={pl}",
        headers={"Authorization": f"Bearer {token}"})
    _, _, body = http(req)
    return {i["snippet"]["title"].strip(): i["snippet"]["resourceId"]["videoId"]
            for i in json.loads(body).get("items", [])}


def upload(token, path, meta, publish_at):
    body = {
        "snippet": {"title": meta["title"], "description": meta["description"],
                    "tags": meta.get("tags", []), "categoryId": str(meta.get("category_id", "28"))},
        "status": {"privacyStatus": "private",
                   "publishAt": publish_at.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "selfDeclaredMadeForKids": bool(meta.get("made_for_kids", False))},
    }
    size = os.path.getsize(path)
    init = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/mp4"})
    _, headers, _ = http(init, json.dumps(body).encode())
    location = headers.get("Location") or headers.get("location")
    with open(path, "rb") as f:
        data = f.read()
    put = urllib.request.Request(location, method="PUT",
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "video/mp4",
                                          "Content-Length": str(size)})
    _, _, resp = http(put, data)
    return json.loads(resp)


def set_thumbnail(token, video_id, path):
    """Custom thumbnail (works for Shorts; the channel must be verified at youtube.com/verify)."""
    with open(path, "rb") as f:
        data = f.read()
    req = urllib.request.Request(
        f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video_id}&uploadType=media",
        method="POST", headers={"Authorization": f"Bearer {token}", "Content-Type": "image/jpeg",
                                "Content-Length": str(len(data))})
    return json.loads(http(req, data)[2])


def write_stats(token, rows):
    """Read-only snapshot of public stats (videos.list + channels.list, ~2 quota units)."""
    ids = [r["video_id"] for r in rows if r.get("video_id")]
    auth = {"Authorization": f"Bearer {token}"}
    req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=statistics&mine=true", headers=auth)
    ch = (json.loads(http(req)[2]).get("items") or [{}])[0].get("statistics", {})
    got = {}
    for i in range(0, len(ids), 50):
        req = urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?part=statistics,status,contentDetails"
                                     f"&id={','.join(ids[i:i+50])}", headers=auth)
        for it in json.loads(http(req)[2]).get("items", []):
            got[it["id"]] = it
    stamp = datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ")
    os.makedirs(os.path.join(ROOT, "stats"), exist_ok=True)
    path = os.path.join(ROOT, "stats", stamp[:10] + ".csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["fetched_utc", "slug", "video_id", "privacy", "duration", "views", "likes", "comments", "publish_at"])
        w.writerow([stamp, "_channel", "", "", "", ch.get("viewCount", ""), ch.get("subscriberCount", ""),
                    ch.get("videoCount", ""), ""])
        for r in rows:
            it = got.get(r.get("video_id"))
            if not it:
                continue
            st = it.get("statistics", {})
            w.writerow([stamp, r["slug"], r["video_id"], it.get("status", {}).get("privacyStatus", ""),
                        it.get("contentDetails", {}).get("duration", ""), st.get("viewCount", 0),
                        st.get("likeCount", 0), st.get("commentCount", 0),
                        it.get("status", {}).get("publishAt", "")])  # set only while a go-live time exists
    summary(f"Stats saved: {path} (subscribers {ch.get('subscriberCount')}, {len(got)} videos). "
            "Channel row: views=channel views, likes=subscribers, comments=public video count.")


def video_info(token, video_id):
    req = urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?part=snippet,status,processingDetails"
                                 f"&id={video_id}", headers={"Authorization": f"Bearer {token}"})
    items = json.loads(http(req)[2]).get("items", [])
    return items[0] if items else {}


THUMB_LOG = os.path.join(ROOT, "thumbnails", "set.csv")  # slug,video_id,set_at_utc - one row per thumbnail on YouTube


def set_missing_thumbnails(token, rows):
    """Set thumbnails/<slug>.jpg on every uploaded row not yet in thumbnails/set.csv.
    Never fails the run: anything left over is retried on the next run."""
    import time as _t
    with open(THUMB_LOG, newline="", encoding="utf-8") as f:
        done = {r["video_id"] for r in csv.DictReader(f)}
    todo = [r for r in rows if r["video_id"] and r["video_id"] not in done
            and r["category"] != "long-form" and r["status"] not in FREE_STATUSES
            and os.path.exists(os.path.join(ROOT, "thumbnails", r["slug"] + ".jpg"))]
    todo.sort(key=lambda r: r["publish_at_et"], reverse=True)  # newest first
    n = 0
    for r in todo:
        vid = r["video_id"]
        try:
            for _ in range(20):  # YouTube may ignore a thumbnail set before processing finishes
                state = video_info(token, vid).get("processingDetails", {}).get("processingStatus")
                if state != "processing":
                    break
                _t.sleep(15)
            if state != "succeeded":
                summary(f"::warning::Thumbnail for {r['slug']} skipped: processing status {state}")
                continue
            set_thumbnail(token, vid, os.path.join(ROOT, "thumbnails", r["slug"] + ".jpg"))
        except QuotaError as e:
            summary(f"::warning::Thumbnail limit reached, the rest retry next run: {e}")
            break
        except Exception as e:
            summary(f"::warning::Thumbnail for {r['slug']} failed: {e}")
            continue
        with open(THUMB_LOG, "a", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerow([r["slug"], vid, datetime.now(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ")])
        n += 1
        summary(f"- Thumbnail set: {r['slug']}")
        _t.sleep(3)
    summary(f"{n} of {len(todo)} pending thumbnail(s) set.")


# ---------- scopes ----------
SCOPE_ANALYTICS = "https://www.googleapis.com/auth/yt-analytics.readonly"
SCOPE_EDIT = "https://www.googleapis.com/auth/youtube.force-ssl"


def token_scopes(token):
    try:
        req = urllib.request.Request("https://oauth2.googleapis.com/tokeninfo?access_token=" + urllib.parse.quote(token))
        return set(json.loads(http(req)[2]).get("scope", "").split())
    except Exception as e:
        summary(f"::warning::Could not read token scopes: {e}")
        return set()


# ---------- analytics (YouTube Analytics API v2) ----------
CHANNEL_START = "2026-12-01"
REPORTS = {  # name: (dimensions, metrics, extra params)
    "videos": ("video", "views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,"
                        "likes,comments,shares,subscribersGained", {"sort": "-views", "maxResults": "200"}),
    "daily": ("day", "views,engagedViews,estimatedMinutesWatched,averageViewPercentage,likes,subscribersGained,subscribersLost",
              {"sort": "day"}),
    "traffic": ("insightTrafficSourceType", "views,estimatedMinutesWatched", {"sort": "-views"}),
    "search_terms": ("insightTrafficSourceDetail", "views",
                     {"filters": "insightTrafficSourceType==YT_SEARCH", "sort": "-views", "maxResults": "25"}),
    "country": ("country", "views,estimatedMinutesWatched", {"sort": "-views", "maxResults": "25"}),
    "shorts_vs_long": ("creatorContentType", "views,engagedViews,averageViewPercentage", {}),
}


def analytics_report(token, dims, metrics, extra, start, end):
    q = {"ids": "channel==MINE", "startDate": start, "endDate": end, "dimensions": dims, "metrics": metrics, **extra}
    req = urllib.request.Request("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q),
                                 headers={"Authorization": f"Bearer {token}"})
    d = json.loads(http(req)[2])
    return [h["name"] for h in d.get("columnHeaders", [])], d.get("rows", []) or []


def write_analytics(token, rows):
    end = datetime.now(ZoneInfo("UTC")).date().isoformat()
    outdir = os.path.join(ROOT, "stats", "analytics", end)
    os.makedirs(outdir, exist_ok=True)
    slug_of = {r["video_id"]: r["slug"] for r in rows if r.get("video_id")}
    ok = 0
    for name, (dims, metrics, extra) in REPORTS.items():
        try:
            try:
                head, data = analytics_report(token, dims, metrics, extra, CHANNEL_START, end)
            except RuntimeError as e:  # a metric this report doesn't support -> retry without engagedViews
                if "engagedViews" not in metrics or "HTTP 400" not in str(e):
                    raise
                head, data = analytics_report(token, dims, metrics.replace("engagedViews,", "").replace(",engagedViews", ""),
                                              extra, CHANNEL_START, end)
        except Exception as e:
            summary(f"::warning::Analytics report '{name}' failed: {e}")
            continue
        with open(os.path.join(outdir, name + ".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if dims == "video":
                w.writerow(["slug"] + head)
                for r in data: w.writerow([slug_of.get(r[0], "")] + r)
            else:
                w.writerow(head); w.writerows(data)
        ok += 1
    summary(f"Analytics saved: stats/analytics/{end}/ ({ok} of {len(REPORTS)} reports, {CHANNEL_START} to {end}; "
            "YouTube analytics lag 2-3 days).")


# ---------- edits / pulls (videos.update) ----------
EDITS = os.path.join(ROOT, "edits", "pending.json")
EDIT_LOG = os.path.join(ROOT, "edits", "done.csv")


def apply_edits(token):
    """edits/pending.json: [{"video_id", "slug"?, "reason", "title"?, "description"?, "tags"?, "pull"?: true,
    "publish_at"?: ISO time (reschedule, stays private)}]. Applied entries are removed and logged in edits/done.csv;
    failed ones stay for the next run. "pull" = private with the go-live time removed, then checked."""
    if not os.path.exists(EDITS):
        return
    with open(EDITS, encoding="utf-8") as f:
        todo = json.load(f)
    if not todo:
        return
    auth = {"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"}
    left = []
    for e in todo:
        vid = e["video_id"]
        try:
            cur = video_info(token, vid)
            if not cur:
                raise RuntimeError("video not found on the channel")
            sn, st = cur["snippet"], cur["status"]
            body = {"id": vid, "snippet": {"title": e.get("title", sn["title"]),
                                           "description": e.get("description", sn.get("description", "")),
                                           "tags": e.get("tags", sn.get("tags", [])),
                                           "categoryId": sn.get("categoryId", "28")},
                    "status": {"privacyStatus": st["privacyStatus"],
                               "selfDeclaredMadeForKids": st.get("madeForKids", False)}}
            if st.get("publishAt"):
                body["status"]["publishAt"] = st["publishAt"]
            if e.get("pull"):
                body["status"] = {"privacyStatus": "private", "selfDeclaredMadeForKids": st.get("madeForKids", False)}
            elif e.get("publish_at"):
                body["status"].update(privacyStatus="private", publishAt=datetime.fromisoformat(e["publish_at"])
                                      .astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ"))
            req = urllib.request.Request("https://www.googleapis.com/youtube/v3/videos?part=snippet,status",
                                         method="PUT", headers=auth)
            http(req, json.dumps(body).encode())
            after = video_info(token, vid).get("status", {})
            if e.get("pull") and (after.get("privacyStatus") != "private" or after.get("publishAt")):
                raise RuntimeError(f"pull not confirmed: {after}")
            result = f"{after.get('privacyStatus')} publishAt={after.get('publishAt', '')}"
        except QuotaError as ex:
            summary(f"::warning::Edit quota reached, rest retry next run: {ex}")
            left.append(e); continue
        except Exception as ex:
            summary(f"::warning::Edit {e.get('slug', vid)} failed: {ex}")
            left.append(e); continue
        new = not os.path.exists(EDIT_LOG)
        with open(EDIT_LOG, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f, lineterminator="\n")
            if new: w.writerow(["done_utc", "slug", "video_id", "change", "reason", "result"])
            change = "pull" if e.get("pull") else ",".join(k for k in ("title", "description", "tags", "publish_at") if k in e)
            w.writerow([datetime.now(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ"), e.get("slug", ""), vid, change,
                        e.get("reason", ""), result])
        summary(f"- Edited {e.get('slug', vid)}: {change} -> {result}")
    with open(EDITS, "w", encoding="utf-8") as f:
        json.dump(left, f, indent=1, ensure_ascii=False); f.write("\n")
    summary(f"{len(todo) - len(left)} of {len(todo)} edit(s) applied.")


# ---------- main ----------
def read_rows():
    with open(TRACKER, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def write_rows(fields, rows):
    with open(TRACKER, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def summary(line):
    print(line)
    p = os.environ.get("GITHUB_STEP_SUMMARY")
    if p:
        with open(p, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--upload"
    fields, rows = read_rows()
    todo = plan(rows, now_et())

    if mode == "--dry-run":
        for r, slot in todo:
            moved = "" if fmt_et(slot) == r["publish_at_et"] else f"  (moved from {r['publish_at_et']})"
            print(f"{r['slug']}: {fmt_et(slot)}{moved}")
        print(f"{len(todo)} ready row(s)")
        return

    if not all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")):
        summary("Uploader not set up yet (YT_* secrets missing) - nothing done.")
        return

    token = access_token()
    ch = my_channel(token)
    title = ch["snippet"]["title"] if ch else None
    handle = (ch or {}).get("snippet", {}).get("customUrl", "")
    summary(f"Signed in to channel: {title} {handle}")
    if not ch or EXPECTED_CHANNEL.lower() not in (title or "").lower() + handle.lower():
        raise SystemExit(f"::error::Signed in to the wrong channel ({title} {handle}); expected {EXPECTED_CHANNEL}.")
    scopes = token_scopes(token)
    has_an, has_ed = SCOPE_ANALYTICS in scopes, SCOPE_EDIT in scopes
    if mode == "--check":
        summary(f"Credentials OK. {len(todo)} ready row(s) would upload.")
        summary(f"Scopes: analytics {'YES' if has_an else 'NO'}, edits/pulls {'YES' if has_ed else 'NO'} ({' '.join(sorted(scopes))})")
        return

    if mode == "--analytics":
        if not has_an: raise SystemExit("::error::Sign-in lacks yt-analytics.readonly - owner must redo the sign-in step.")
        write_analytics(token, rows)
        return

    if mode == "--edits":
        if not has_ed: raise SystemExit("::error::Sign-in lacks youtube.force-ssl - owner must redo the sign-in step.")
        apply_edits(token)
        return

    if mode == "--thumbnails":
        set_missing_thumbnails(token, rows)
        return

    if mode == "--stats":
        write_stats(token, rows)
        return

    if mode == "--upload-one":
        todo = todo[:1]
    existing = recent_uploads(token, ch)
    done, err = 0, None
    for r, slot in todo:
        path = os.path.join(ROOT, "videos", r["slug"] + ".mp4")
        try:
            meta = load_meta(r)
            dup = existing.get(meta["title"].strip())
            if dup:  # already on YouTube (e.g. uploaded via Windsor) -> record it, don't upload again
                r.update(status="scheduled", video_id=dup, url=f"https://www.youtube.com/watch?v={dup}")
                r["notes"] += " | found already on YouTube (same title); not re-uploaded - check its schedule"
                write_rows(fields, rows)
                summary(f"- {r['slug']}: already on YouTube as {dup}, skipped upload")
                continue
            res = upload(token, path, meta, slot)
        except QuotaError as e:
            err = f"YouTube quota/limit reached after {done} upload(s): {e}"
            break
        except Exception as e:  # leave row ready, stop so nothing goes out of order
            err = f"{r['slug']}: {e}"
            break
        vid = res["id"]
        moved = fmt_et(slot) != r["publish_at_et"]
        r.update(status="scheduled", video_id=vid, url=f"https://www.youtube.com/watch?v={vid}",
                 publish_at_et=fmt_et(slot))
        r["notes"] = (r["notes"] + f" | uploaded by GitHub Actions {now_et():%Y-%m-%d}"
                      + (" (slot moved)" if moved else "") + f"; YouTube status {res.get('status', {}).get('privacyStatus')}"
                      + f" publishAt {res.get('status', {}).get('publishAt')}")
        write_rows(fields, rows)  # save after each upload so a crash can't cause a double upload
        done += 1
        summary(f"- Uploaded {r['slug']} -> {vid}, goes live {fmt_et(slot)}")

    summary(f"{done} uploaded, {len(todo) - done} still ready.")
    set_missing_thumbnails(token, rows)
    if has_ed:
        apply_edits(token)
    if has_an and os.environ.get("GITHUB_EVENT_NAME") == "schedule":
        write_analytics(token, rows)
    if err:
        raise SystemExit(f"::error::{err}")


if __name__ == "__main__":
    main()
