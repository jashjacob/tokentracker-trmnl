import json
import re
import urllib.request


UUID = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")


def profile_id(value):
    value = str(value or "").strip()
    if value.startswith("https://www.tokentracker.cc/u/"):
        value = value.split("/u/", 1)[1].split("?")[0].strip("/")
    if not UUID.fullmatch(value):
        raise ValueError("Enter a TokenTracker profile URL or UUID")
    return value.lower()


def format_tokens(value):
    if value is None:
        return "—"
    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f}B"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"{value / 1_000:.2f}K"
    return str(value)


def summarize(data):
    totals = data.get("totals") or {}
    models = (data.get("models") or {}).get("breakdown") or []
    best = data.get("best_day") or {}
    daily = []
    for day in (data.get("daily_trend") or [])[-7:]:
        tokens = day.get("total_tokens")
        cost = day.get("estimated_cost_usd")
        if cost is None and day.get("date") == best.get("date"):
            cost = best.get("estimated_cost_usd")
        daily.append({
            "date": day.get("date"),
            "total_tokens": tokens,
            "tokens_display": format_tokens(tokens),
            "cost_display": f"${cost:.2f}" if cost is not None else ("$0.00" if tokens == 0 else "—"),
        })
    peak = max([d["total_tokens"] or 0 for d in daily] + [1])
    for day in daily:
        day["bar_height"] = round(52 * (day["total_tokens"] or 0) / peak)
        day["bar_percent"] = round(100 * (day["total_tokens"] or 0) / peak, 2)
    sparkline = "".join("▁▂▃▄▅▆▇█"[min(7, int(7 * (d["total_tokens"] or 0) / peak))] if d["total_tokens"] else "·" for d in daily)
    return {
        "sparkline": sparkline,
        "profile_name": (data.get("user") or {}).get("display_name", "TokenTracker"),
        "rank": (data.get("user") or {}).get("rank"),
        "tokens": totals.get("total_tokens"),
        "tokens_display": format_tokens(totals.get("total_tokens")),
        "cost": round(totals["estimated_cost_usd"], 2) if totals.get("estimated_cost_usd") is not None else None,
        "active_days": totals.get("active_days"),
        "streak": (data.get("streak") or {}).get("current_days"),
        "daily": daily,
        "models": [{**{k: m.get(k) for k in ("model_name", "total_tokens")},
                    "tokens_display": format_tokens(m.get("total_tokens"))} for m in models[:4]],
    }


def fetch_profile(uid, period):
    url = ("https://api.tokentracker.cc/functions/tokentracker-leaderboard-profile"
           "?period=" + period + "&user_id=" + uid)
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "TokenTracker-TRMNL/1.0"})
    with urllib.request.urlopen(req, timeout=5) as response:
        raw = response.read(1_000_001)
    if len(raw) > 1_000_000:
        raise ValueError("Profile response too large")
    data = json.loads(raw)
    if (data.get("period") or {}).get("kind") != period:
        raise ValueError("Unsupported TokenTracker period")
    return data


def combine(week, month):
    result = summarize(week)
    monthly = summarize(month)
    if result["tokens"] is None or monthly["tokens"] is None:
        raise ValueError("Profile has no public usage totals")
    result.update({
        "month_tokens_display": monthly["tokens_display"],
        "month_cost": monthly["cost"],
        "month_active_days": monthly["active_days"],
        "month_streak": monthly["streak"],
        "month_longest_streak": (month.get("streak") or {}).get("longest_days"),
        "generated_at": (week.get("period") or {}).get("generated_at"),
    })
    return result


def run(input):
    fields = (((input or {}).get("trmnl") or {}).get("plugin_settings") or {}).get("custom_fields_values") or {}
    uid = profile_id(fields.get("profile"))
    return combine(fetch_profile(uid, "week"), fetch_profile(uid, "month"))
