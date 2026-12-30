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
    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"{value / 1_000:.2f}K"
    return str(value)


def summarize(data):
    totals = data.get("totals") or {}
    models = (data.get("models") or {}).get("breakdown") or []
    return {
        "profile_name": (data.get("user") or {}).get("display_name", "TokenTracker"),
        "rank": (data.get("user") or {}).get("rank"),
        "tokens": totals.get("total_tokens"),
        "tokens_display": format_tokens(totals.get("total_tokens")),
        "cost": round(totals["estimated_cost_usd"], 2) if totals.get("estimated_cost_usd") is not None else None,
        "active_days": totals.get("active_days"),
        "streak": (data.get("streak") or {}).get("current_days"),
        "daily": (data.get("daily_trend") or [])[-7:],
        "models": [{k: m.get(k) for k in ("model_name", "total_tokens")} for m in models[:4]],
    }


def run(input):
    fields = (((input or {}).get("trmnl") or {}).get("plugin_settings") or {}).get("custom_fields_values") or {}
    uid = profile_id(fields.get("profile"))
    url = "https://api.tokentracker.cc/functions/tokentracker-leaderboard-profile?period=week&user_id=" + uid
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "TokenTracker-TRMNL/1.0"})
    with urllib.request.urlopen(req, timeout=3) as response:
        raw = response.read(1_000_001)
    if len(raw) > 1_000_000:
        raise ValueError("Profile response too large")
    result = summarize(json.loads(raw))
    if result["tokens"] is None:
        raise ValueError("Profile has no public usage totals")
    return result
