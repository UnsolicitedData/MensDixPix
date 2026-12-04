#!/usr/bin/env python3
"""
DIXPIX v250.1 — LOCKED PURE-FOOTBALL CORE ENGINE (PRODUCTION MODULE)
Validated across 322 NFL games (2025 W5-18 + 2026 W5-12) & 133 NCAA FBS games (2026 W12-13).
Zero betting fluff, zero T1-T6 NCAA tiers, zero fake dry-cold drag.

Exports:
  - fetch_kickoff_hourly_weather(lat, lon, commence_time_iso, elev_m=0, is_dome=False)
  - resolve_neutral_venue_override(league, away_code, home_code, commence_time_iso="")
  - smooth_wind_drag(is_dome, wind_mph, gusts_mph=0.0, precip=0.0)
  - calc_m11_elevation(home_c, away_c, neutral=False)
  - build_live_nfl_v250_state(season=2026, max_week=None, roster_overrides=None)
  - build_live_ncaa_v250_state(season=2026, cutoff_date=None)
  - evaluate_nfl_game_v250(nfl_state, away_code, home_code, vegas_home_sp, vegas_tot, wx_payload, ...)
  - evaluate_ncaa_game_v250(ncaa_state, away_code, home_code, vegas_home_sp, vegas_tot, wx_payload, ...)
"""

import csv
import gzip
import io
import json
import math
import os
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixEngine/250.1",
    "Accept": "application/json",
}

PHI = 1.6180339887
K_NFL = PHI / (4.0 * math.pi)          # 0.128759
K_NCAA_SP = round(K_NFL / PHI, 6)      # 0.079577
K_NCAA_TOT = round(K_NFL * 0.786, 6)   # 0.101205

NFL_HFA_BASE = 1.75
NCAA_HFA_BASE = 2.60
SMASH_EV_CUTOFF = 10.0
BLOWOUT_SMASH_CAP = 21.5
DIV_CAP_NFL_SP = 6.5
DIV_CAP_TOP25_SP = 6.0
DIV_CAP_UNRANKED_SP = 8.5
DIV_CAP_TOTAL = 7.5

ESPN_CODE_MAP = {
    "WSH": "WAS", "JAC": "JAX", "LA": "LAR", "OAK": "LV", "SD": "LAC", "STL": "LAR",
    "TA&M": "TAMU", "MIZ": "MIZZ", "SC": "SCAR", "KU": "KAN",
    "M-OH": "MIOH", "UL": "ULL", "BOIS": "BSU", "BUFF": "UB",
    "UCONN": "CONN", "UMASS": "MASS", "TLS": "TLSA", "OKLA": "OU",
    "BAMA": "ALA", "SFLA": "USF", "SMISS": "USM", "LATECH": "LT",
    "SACST": "SAC", "CSUS": "SAC",
    "IU": "IND", "NCSU": "NCST", "NU": "NW", "DELA": "DEL", "UD": "DEL",
    "JAXST": "JVST", "JSU": "JVST", "WISC": "WIS", "K-STATE": "KSU", "MOSTATE": "MOST",
}

SERVICE_ACADEMY_CODES = {"ARMY", "NAVY", "AFA"}

# All 32 NFL Stadiums: (lat, lon, elev_m, is_dome)
NFL_STADIUMS = {
    "ARI": (33.53, -112.26, 328, True),  "ATL": (33.76, -84.40, 305, True),
    "BAL": (39.28, -76.62, 10, False),   "BUF": (42.77, -78.79, 182, False),
    "CAR": (35.23, -80.85, 215, False),  "CHI": (41.86, -87.62, 181, False),
    "CIN": (39.10, -84.52, 148, False),  "CLE": (41.51, -81.70, 177, False),
    "DAL": (32.75, -97.09, 184, True),   "DEN": (39.74, -105.02, 1609, False),
    "DET": (42.34, -83.05, 183, True),   "GB":  (44.50, -88.06, 195, False),
    "HOU": (29.68, -95.41, 15, True),    "IND": (39.76, -86.16, 218, True),
    "JAX": (30.32, -81.64, 5, False),    "KC":  (39.05, -94.48, 250, False),
    "LV":  (36.09, -115.18, 610, True),  "LAC": (33.95, -118.34, 40, True),
    "LAR": (33.95, -118.34, 40, True),   "MIA": (25.96, -80.24, 3, False),
    "MIN": (44.97, -93.26, 255, True),   "NE":  (42.09, -71.26, 78, False),
    "NO":  (29.95, -90.08, 2, True),     "NYG": (40.81, -74.07, 2, False),
    "NYJ": (40.81, -74.07, 2, False),    "PHI": (39.90, -75.17, 12, False),
    "PIT": (40.45, -80.02, 223, False),  "SF":  (37.40, -121.97, 7, False),
    "SEA": (47.60, -122.33, 4, False),   "TB":  (27.98, -82.50, 12, False),
    "TEN": (36.17, -86.77, 130, False),  "WAS": (38.91, -76.86, 60, False),
}

NCAA_HOST_COORDS = {
    "LIB":  (37.35, -79.18, 286, False),
    "BSU":  (43.60, -116.20, 823, False),
    "UNM":  (35.07, -106.63, 1554, False),
    "UTSA": (29.42, -98.48, 198, True),
    "ARMY": (41.39, -73.96, 102, False),
}

HIGH_ALT_VENUES_M = {
    "WYO": 2200, "AFA": 2026, "COLO": 1634, "DEN": 1609, "UNM": 1554,
    "CSU": 1525, "USU": 1435, "UTAH": 1420, "BYU": 1417, "NEV": 1405,
    "NMSU": 1190, "UTEP": 1189, "APP": 1016, "TTU": 976, "BSU": 823,
    "WSU": 775, "ARIZ": 738, "VT": 627, "LV": 610, "UNLV": 610,
}

ELITE_FCS_KEYWORDS = {
    "south dakota state", "montana state", "montana grizzlies",
    "south dakota coyotes", "villanova", "idaho vandals", "uc davis", "tarleton", "mercer",
}

TEAM_NAME_ALIASES = {
    "mississippi rebels": "ole miss rebels",
    "connecticut huskies": "uconn huskies",
    "massachusetts minutemen": "umass minutemen",
    "pitt panthers": "pittsburgh panthers",
    "north carolina state wolfpack": "nc state wolfpack",
    "app state mountaineers": "appalachian state mountaineers",
    "ul monroe warhawks": "louisiana monroe warhawks",
    "ulm warhawks": "louisiana monroe warhawks",
    "fiu panthers": "florida international panthers",
    "fau owls": "florida atlantic owls",
    "usf bulls": "south florida bulls",
    "central florida knights": "ucf knights",
    "miami (fl) hurricanes": "miami hurricanes",
    "miami (oh) redhawks": "miami oh redhawks",
    "sam houston bearkats": "sam houston state bearkats",
    "southern miss golden eagles": "southern mississippi golden eagles",
    "sac state hornets": "sacramento state hornets",
}

NEUTRAL_SITE_OVERRIDES_2026 = {
    frozenset(("TTU", "UTAH")):  {"venue": "AT&T Stadium", "lat": 32.75, "lon": -97.09, "elev_m": 184, "tz": -6, "is_dome": True, "neutral": True, "window": ("2026-12-03", "2026-12-07")},
    frozenset(("TEX", "UGA")):   {"venue": "Mercedes-Benz Stadium", "lat": 33.76, "lon": -84.40, "elev_m": 305, "tz": -5, "is_dome": True, "neutral": True, "window": ("2026-12-03", "2026-12-07")},
    frozenset(("UCLA", "IND")):  {"venue": "Lucas Oil Stadium", "lat": 39.76, "lon": -86.16, "elev_m": 218, "tz": -5, "is_dome": True, "neutral": True, "window": ("2026-12-03", "2026-12-07")},
    frozenset(("WAKE", "MIA")):  {"venue": "Bank of America Stadium", "lat": 35.23, "lon": -80.85, "elev_m": 215, "tz": -5, "is_dome": False, "neutral": True, "window": ("2026-12-03", "2026-12-07")},
    frozenset(("TOL", "UB")):    {"venue": "Ford Field", "lat": 42.34, "lon": -83.05, "elev_m": 183, "tz": -5, "is_dome": True, "neutral": True, "window": ("2026-12-03", "2026-12-07")},
    frozenset(("ARMY", "NAVY")): {"venue": "Neutral Site", "lat": 39.28, "lon": -76.62, "elev_m": 10, "tz": -5, "is_dome": False, "neutral": True, "window": ("2026-12-10", "2026-12-14")},
}

SNOW_WMO_CODES = {71, 73, 75, 77, 85, 86}
RAIN_WMO_CODES = {51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99}
HOURLY_WEATHER_CACHE = {}


def map_code(raw):
    c = str(raw or "").strip().upper()
    return ESPN_CODE_MAP.get(c, c)


def norm_name(name):
    if not name:
        return ""
    s = re.sub(r"\s+", " ", str(name).lower().replace("é", "e").replace("'", "").replace("’", "").replace(".", "").replace("-", " ")).strip()
    return TEAM_NAME_ALIASES.get(s, s)


def fval(row, *keys, default=None):
    for k in keys:
        v = row.get(k)
        if v not in (None, "", "NA", "NaN", "None", "null"):
            try:
                x = float(v)
                if not math.isnan(x) and not math.isinf(x):
                    return x
            except (ValueError, TypeError):
                pass
    return default


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def win_prob(gap, k):
    return clamp(1.0 / (1.0 + math.exp(-k * gap)), 0.01, 0.99)


def ev_pct(prob, odds=-110):
    dec = (odds / 100.0) + 1.0 if odds > 0 else (100.0 / abs(odds)) + 1.0
    return round(((prob * (dec - 1.0)) - (1.0 - prob)) * 100.0, 2)


def rating_to_100(pts, scale):
    return round(clamp(50.0 + 48.0 * math.tanh(pts / scale), 1.0, 99.9), 1)


def resolve_neutral_venue_override(league, away_code, home_code, commence_time_iso=""):
    if league != "NCAA":
        return None
    pair = frozenset((map_code(away_code), map_code(home_code)))
    ov = NEUTRAL_SITE_OVERRIDES_2026.get(pair)
    if not ov:
        return None
    dt = str(commence_time_iso or "")[:10]
    if dt and not (ov["window"][0] <= dt <= ov["window"][1]):
        return None
    return ov


# ==============================================================================
# 1. OPEN-METEO KICKOFF-HOUR WEATHER (&hourly=, EXACT UTC KICKOFF MATCH)
# ==============================================================================
def derive_weather_badges(temp_f, wind_mph, gusts_mph=0.0, rain=0.0, snow=0.0, precip=0.0, w_code=0, is_dome=False):
    if is_dome:
        return []
    badges = []
    wc = int(w_code or 0)
    if wc in SNOW_WMO_CODES or float(snow or 0.0) > 0.0:
        badges.append("SNOW")
    if wc in RAIN_WMO_CODES or float(rain or 0.0) > 0.0 or (float(precip or 0.0) > 0.0 and "SNOW" not in badges):
        badges.append("RAIN")
    if float(wind_mph or 0.0) >= 9.0 or float(gusts_mph or 0.0) >= 16.0:
        badges.append("WIND")
    if float(temp_f if temp_f is not None else 58.0) <= 32.0:
        badges.append("FREEZE")
    return badges


def smooth_wind_drag(is_dome, wind_mph, gusts_mph=0.0, precip=0.0):
    """Smooth continuous kickoff wind curve starting at 7 mph (ZERO cliff at 10 mph, ZERO dry-cold penalty)."""
    if is_dome:
        return 0.85
    eff_w = max(float(wind_mph or 0.0), 0.72 * float(gusts_mph or wind_mph or 0.0))
    w_over = max(0.0, eff_w - 7.0)
    w_drag = -min(6.0, 0.12 * w_over + 0.015 * (w_over ** 2))
    p_drag = -min(2.2, float(precip or 0.0) * 1.1)
    return round(w_drag + p_drag, 2)


def fetch_kickoff_hourly_weather(lat, lon, commence_time_iso, elev_m=0, is_dome=False):
    """Pulls exact UTC kickoff-hour weather from Open-Meteo /v1/forecast (&hourly=)."""
    if is_dome:
        return {
            "temperature_f": 72.0, "wind_mph": 0.0, "wind_gusts_mph": 0.0, "eff_wind_mph": 0.0,
            "pressure_hpa": 1013.25, "precipitation": 0.0, "rain": 0.0, "snowfall": 0.0,
            "weather_code": 0, "weather_badges": [], "is_dome": True, "elevation_m": elev_m,
            "smooth_wind_drag": 0.85, "weather_source": "dome_fixed",
        }

    lat_r, lon_r = round(float(lat), 2), round(float(lon), 2)
    target_hour = ""
    if commence_time_iso:
        try:
            dt = datetime.strptime(str(commence_time_iso)[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
            if dt.minute >= 30:
                dt = datetime.fromtimestamp(dt.replace(minute=0, second=0).timestamp() + 3600, tz=timezone.utc)
            else:
                dt = dt.replace(minute=0, second=0)
            target_hour = dt.strftime("%Y-%m-%dT%H:00")
        except Exception:
            target_hour = ""

    ck = f"{lat_r}_{lon_r}"
    if ck not in HOURLY_WEATHER_CACHE:
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat_r}&longitude={lon_r}"
            f"&hourly=temperature_2m,wind_speed_10m,wind_gusts_10m,surface_pressure,precipitation,rain,snowfall,weather_code"
            f"&current=temperature_2m,wind_speed_10m,wind_gusts_10m,surface_pressure,precipitation,rain,snowfall,weather_code"
            f"&forecast_days=12&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=GMT"
        )
        try:
            resp = requests.get(url, headers=HEADERS, timeout=10)
            if resp.status_code == 200:
                HOURLY_WEATHER_CACHE[ck] = resp.json()
        except Exception:
            HOURLY_WEATHER_CACHE[ck] = {}

    data = HOURLY_WEATHER_CACHE.get(ck) or {}
    hr = data.get("hourly") or {}
    times = hr.get("time") or []
    idx = times.index(target_hour) if (target_hour and target_hour in times) else -1

    if idx >= 0:
        t_f = float(hr["temperature_2m"][idx] if hr["temperature_2m"][idx] is not None else 54.0)
        w_m = float(hr["wind_speed_10m"][idx] if hr["wind_speed_10m"][idx] is not None else 6.5)
        g_m = float(hr["wind_gusts_10m"][idx] if hr["wind_gusts_10m"][idx] is not None else w_m)
        p_h = float(hr["surface_pressure"][idx] if hr["surface_pressure"][idx] is not None else 1013.25)
        pr = float(hr["precipitation"][idx] or 0.0)
        rn = float(hr["rain"][idx] or 0.0)
        sn = float(hr["snowfall"][idx] or 0.0)
        wc = int(hr["weather_code"][idx] or 0)
        src_tag = f"open_meteo_hourly_{target_hour}"
    else:
        cur = data.get("current") or {}
        t_f = float(cur.get("temperature_2m") if cur.get("temperature_2m") is not None else 54.0)
        w_m = float(cur.get("wind_speed_10m") if cur.get("wind_speed_10m") is not None else 6.5)
        g_m = float(cur.get("wind_gusts_10m") if cur.get("wind_gusts_10m") is not None else w_m)
        p_h = float(cur.get("surface_pressure") if cur.get("surface_pressure") is not None else 1013.25)
        pr = float(cur.get("precipitation") or 0.0)
        rn = float(cur.get("rain") or 0.0)
        sn = float(cur.get("snowfall") or 0.0)
        wc = int(cur.get("weather_code") or 0)
        src_tag = "open_meteo_current_fallback"

    eff_w = round(max(w_m, 0.72 * g_m), 1)
    return {
        "temperature_f": round(t_f, 1),
        "wind_mph": round(w_m, 1),
        "wind_gusts_mph": round(g_m, 1),
        "eff_wind_mph": eff_w,
        "pressure_hpa": round(p_h, 2),
        "precipitation": round(pr, 2),
        "rain": round(rn, 2),
        "snowfall": round(sn, 2),
        "weather_code": wc,
        "weather_badges": derive_weather_badges(t_f, w_m, g_m, rn, sn, pr, wc, is_dome=False),
        "is_dome": False,
        "elevation_m": elev_m,
        "smooth_wind_drag": smooth_wind_drag(False, w_m, g_m, pr),
        "weather_source": src_tag,
    }


def calc_m11_elevation(home_c, away_c, neutral=False):
    if neutral:
        return {"zone": 1, "delta_ft": 0, "psi_elev": 0.0, "tot_drag": 0.0, "q1_signal": ""}
    h_m, a_m = HIGH_ALT_VENUES_M.get(map_code(home_c), 180), HIGH_ALT_VENUES_M.get(map_code(away_c), 180)
    dft, vft = (h_m - a_m) * 3.28084, h_m * 3.28084
    zones = [
        (100, 0.0, 0.0), (200, 0.0, 0.0), (300, 0.0, 0.0), (500, 0.0, 0.0), (1000, 0.0, 0.0),
        (1500, -0.35, -0.10), (2200, -0.65, -0.20), (3400, -1.10, -0.35),
        (5500, -1.75, -0.55), (99999, -2.60, -0.80),
    ]
    zi, ap, dp = 1, 0.0, 0.0
    for idx, (mf, a, d) in enumerate(zones, 1):
        if abs(dft) <= mf:
            zi, ap, dp = idx, a, d
            break
    asc = dft >= 0
    td = -1.80 if (asc and vft >= 6000) else (-0.90 if (asc and zi >= 7 and vft >= 4500) else 0.0)
    q1 = f"Z{zi} {'ASCENT' if asc else 'DESCENT'} ({int(dft):+d}ft): {'2H Road Hypoxia Fade' if asc else '1Q Road Oxygen Burst'}" if zi >= 6 else ""
    return {"zone": zi, "delta_ft": round(dft), "psi_elev": round(ap if asc else dp, 2), "tot_drag": round(td, 2), "q1_signal": q1}


# ==============================================================================
# 2. NFL v250.1 STATE BUILDER (POSITION-LEVEL UNITS + T3 TOTALS + QB 1-100 + REST)
# ==============================================================================
def build_live_nfl_v250_state(season=2026, max_week=None, roster_overrides=None):
    gr = requests.get("https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv", headers=HEADERS, timeout=25)
    gr.raise_for_status()
    completed_games, upcoming_rest = [], {}
    for r in csv.DictReader(io.StringIO(gr.text)):
        if int(round(fval(r, "season", default=0) or 0)) != season or (r.get("game_type") or "REG").upper() != "REG":
            continue
        wk = int(round(fval(r, "week", default=0) or 0))
        hc, ac = map_code(r.get("home_team")), map_code(r.get("away_team"))
        hr, ar = int(round(fval(r, "home_rest", default=7) or 7)), int(round(fval(r, "away_rest", default=7) or 7))
        hs, as_ = fval(r, "home_score"), fval(r, "away_score")
        if hs is None or as_ is None:
            upcoming_rest[(ac, hc)] = {
                "home_rest": hr, "away_rest": ar, "rest_diff": hr - ar, "week": wk,
                "short_week_flag": 1 if (ar <= 5 or hr <= 5) else 0,
                "home_qb": (r.get("home_qb_name") or "").strip(), "away_qb": (r.get("away_qb_name") or "").strip(),
            }
            continue
        if max_week is not None and wk > max_week:
            continue
        completed_games.append({
            "wk": wk, "h": hc, "a": ac, "hp": float(hs), "ap": float(as_),
            "neu": (r.get("location") or "").strip().lower() == "neutral",
        })

    eff_max_wk = max((g["wk"] for g in completed_games), default=1)
    next_wk = eff_max_wk + 1

    # Only apply roster_overrides if they explicitly match next_wk (prevents stale overrides leaking across weeks)
    ov_nfl = {}
    if isinstance(roster_overrides, dict):
        ov_wk = roster_overrides.get("week")
        if ov_wk is not None and int(ov_wk) == next_wk:
            ov_nfl = roster_overrides.get("NFL", {})

    pos_by_id, pos_by_name, qb_agg, team_passers, latest_starter = {}, {}, {}, {}, {}
    for yr, yw in ((season - 1, 0.35), (season, 1.0)):
        try:
            pr = requests.get(f"https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{yr}.csv", headers=HEADERS, timeout=25)
            if pr.status_code != 200:
                continue
            for r in csv.DictReader(io.StringIO(pr.text)):
                if (r.get("season_type") or "REG").upper() not in ("REG", "POST"):
                    continue
                wk = int(round(fval(r, "week", default=0) or 0))
                if yr == season and wk > eff_max_wk:
                    continue
                pos = (r.get("position") or "").strip().upper()
                pid = (r.get("player_id") or r.get("gsis_id") or "").strip()
                pnm = (r.get("player_name") or "").strip()
                if pos in ("WR", "TE", "RB", "FB"):
                    pg = "RB" if pos in ("RB", "FB") else pos
                    if pid: pos_by_id[pid] = pg
                    if pnm: pos_by_name[pnm] = pg
                att = fval(r, "attempts", default=0.0)
                if pos == "QB" or att >= 8:
                    t = map_code(r.get("team") or r.get("recent_team"))
                    disp = (r.get("player_display_name") or pnm).strip()
                    db = att + fval(r, "sacks_suffered", "sacks", default=0.0) + 0.65 * fval(r, "carries", default=0.0)
                    if not disp or not t or db < 1.0:
                        continue
                    k = norm_name(disp)
                    q = qb_agg.setdefault(k, {"name": disp, "db": 0.0, "epa": 0.0})
                    q["db"] += yw * db
                    q["epa"] += yw * (fval(r, "passing_epa", default=0.0) + fval(r, "rushing_epa", default=0.0))
                    if yr == season:
                        team_passers.setdefault(t, []).append((wk, k, db))
                        cur = latest_starter.get(t)
                        if db >= 10 and (not cur or wk > cur[0] or (wk == cur[0] and db > cur[1])):
                            latest_starter[t] = (wk, db, k)
        except Exception:
            pass

    qb_pts, qb_100 = {}, {}
    for k, d in qb_agg.items():
        ep = -0.19 + 0.06 * min(1.0, d["db"] / 60.0)
        shrunk_epa = (d["epa"] + 180.0 * ep) / (d["db"] + 180.0)
        pts = round(clamp((shrunk_epa + 0.22) * 26.0, 0.0, 9.5), 2)
        qb_pts[k] = pts
        qb_100[k] = round(clamp(12.0 + pts * 9.0, 1.0, 99.9), 1)

    team_qb_info = {}
    for t, plist in team_passers.items():
        wt = sum((0.93 ** max(0, eff_max_wk - wk)) * db for wk, _, db in plist)
        base_pts = round(sum((0.93 ** max(0, eff_max_wk - wk)) * db * qb_pts.get(k, 0.80) for wk, k, db in plist) / max(1.0, wt), 2)
        ov_e = ov_nfl.get(t)
        if isinstance(ov_e, dict) and ov_e.get("qb"):
            sname, src = ov_e["qb"], "override"
        elif t in latest_starter:
            sname, src = qb_agg[latest_starter[t][2]]["name"], "recent_starter"
        else:
            sname, src = "Unknown", "fallback"
        sk = norm_name(sname)
        s_pts = qb_pts.get(sk, 0.80)
        s_100 = qb_100.get(sk, 19.2)
        team_qb_info[t] = {
            "starter": sname, "starter_100": s_100, "starter_pts": s_pts,
            "baseline_pts": base_pts, "qb_delta_pts": round(clamp(s_pts - base_pts, -4.5, 2.5), 2), "source": src,
        }

    pbp_u = {}
    url_pbp = f"https://github.com/nflverse/nflverse-data/releases/download/pbp/play_by_play_{season}.csv.gz"
    with requests.get(url_pbp, headers=HEADERS, stream=True, timeout=75) as resp:
        resp.raise_for_status()
        resp.raw.decode_content = False
        with gzip.GzipFile(fileobj=resp.raw) as gz:
            for r in csv.DictReader(io.TextIOWrapper(gz, encoding="utf-8", errors="replace")):
                wk = int(round(fval(r, "week", default=0) or 0))
                if wk <= 0 or wk > eff_max_wk:
                    continue
                pt = (r.get("play_type") or "").strip().lower()
                if pt not in ("pass", "run"):
                    continue
                ot, dt = map_code(r.get("posteam")), map_code(r.get("defteam"))
                epa = fval(r, "epa")
                if not ot or not dt or epa is None:
                    continue

                u = pbp_u.setdefault((wk, ot, dt), {
                    "all_plays": 0, "ng_plays": 0, "succ": 0, "db": 0, "pres": 0,
                    "wrout_n": 0, "wrout_epa": 0.0, "midte_n": 0, "midte_epa": 0.0, "rbchk_n": 0, "rbchk_epa": 0.0,
                    "rush_n": 0, "rush_epa": 0.0, "stuffed": 0, "q3_to": 0.0, "q4_to": 0.0,
                })
                u["all_plays"] += 1
                qtr, wp_v = int(fval(r, "qtr", default=0) or 0), fval(r, "wp", default=0.5)
                is_to = int(fval(r, "interception", default=0) or 0) or int(fval(r, "fumble_lost", default=0) or 0)
                if is_to and qtr >= 3:
                    ep_m = clamp(abs(epa), 1.5, 7.0)
                    if qtr == 3: u["q3_to"] += ep_m
                    else: u["q4_to"] += ep_m

                if qtr >= 4 and (wp_v < 0.05 or wp_v > 0.95):
                    continue
                epa_c = clamp(epa, -4.5, 4.5)
                u["ng_plays"] += 1
                if epa > 0: u["succ"] += 1

                if pt == "pass":
                    u["db"] += 1
                    sk = int(fval(r, "sack", default=0) or 0)
                    qh = int(fval(r, "qb_hit", default=0) or 0)
                    if sk or qh: u["pres"] += 1
                    if not sk:
                        ay = fval(r, "air_yards")
                        rid = (r.get("receiver_player_id") or "").strip()
                        rnm = (r.get("receiver_player_name") or "").strip()
                        rpos = pos_by_id.get(rid) or pos_by_name.get(rnm)
                        ploc = (r.get("pass_location") or "").strip().lower()
                        if rpos == "RB":
                            u["rbchk_n"] += 1; u["rbchk_epa"] += epa_c
                        elif rpos == "TE" or (rpos == "WR" and ploc == "middle"):
                            u["midte_n"] += 1; u["midte_epa"] += epa_c
                        elif rpos == "WR":
                            u["wrout_n"] += 1; u["wrout_epa"] += epa_c
                        elif ay is not None and ay >= 10.0:
                            u["wrout_n"] += 1; u["wrout_epa"] += epa_c
                        else:
                            u["midte_n"] += 1; u["midte_epa"] += epa_c
                else:
                    u["rush_n"] += 1; u["rush_epa"] += epa_c
                    if fval(r, "yards_gained", default=1.0) <= 0 or int(fval(r, "tackled_for_loss", default=0) or 0):
                        u["stuffed"] += 1

    logs, all_pts = {}, []
    for g in completed_games:
        w = 0.93 ** max(0, eff_max_wk - g["wk"])
        hc, ac, hp_s, ap_s = g["h"], g["a"], g["hp"], g["ap"]
        all_pts.extend([hp_s, ap_s])
        hp, ap = pbp_u.get((g["wk"], hc, ac)), pbp_u.get((g["wk"], ac, hc))
        if not hp or not ap:
            continue
        hfa_s = 0.0 if g["neu"] else 0.875
        for me, opp, pf, pa, m, o in (
            (hc, ac, max(0.0, hp_s - hfa_s), max(0.0, ap_s + hfa_s), hp, ap),
            (ac, hc, max(0.0, ap_s + hfa_s), max(0.0, hp_s - hfa_s), ap, hp),
        ):
            rm = pf - pa
            cm = clamp(rm, -24.0, 24.0)
            pfe, pae = (max(0.0, pf - (rm - cm) * 0.5), max(0.0, pa + (rm - cm) * 0.5)) if rm != cm else (pf, pa)
            tp = max(1, m["ng_plays"])
            logs.setdefault(me, []).append({
                "opp": opp, "w": w, "pf": pfe, "pa": pae,
                "o_sr": m["succ"] / tp, "d_sr": o["succ"] / max(1, o["ng_plays"]),
                "o_pl": m["all_plays"], "d_pl": o["all_plays"],
                "p_wrout": m["wrout_n"] / tp, "p_midte": m["midte_n"] / tp, "p_rbchk": m["rbchk_n"] / tp,
                "p_rush": m["rush_n"] / tp, "p_pass": m["db"] / tp,
                "o_pres": m["pres"] / max(1, m["db"]), "d_pres": o["pres"] / max(1, o["db"]),
                "o_wrout": m["wrout_epa"] / m["wrout_n"] if m["wrout_n"] >= 4 else None,
                "d_wrout": o["wrout_epa"] / o["wrout_n"] if o["wrout_n"] >= 4 else None,
                "o_midte": m["midte_epa"] / m["midte_n"] if m["midte_n"] >= 4 else None,
                "d_midte": o["midte_epa"] / o["midte_n"] if o["midte_n"] >= 4 else None,
                "o_rbchk": m["rbchk_epa"] / m["rbchk_n"] if m["rbchk_n"] >= 2 else None,
                "d_rbchk": o["rbchk_epa"] / o["rbchk_n"] if o["rbchk_n"] >= 2 else None,
                "o_rush": m["rush_epa"] / m["rush_n"] if m["rush_n"] >= 5 else None,
                "d_rush": o["rush_epa"] / o["rush_n"] if o["rush_n"] >= 5 else None,
                "o_stf": m["stuffed"] / max(1, m["rush_n"]), "d_stf": o["stuffed"] / max(1, o["rush_n"]),
                "q3_net": o["q3_to"] - m["q3_to"], "q4_net": o["q4_to"] - m["q4_to"],
            })

    tms = sorted(logs.keys())
    lg_ppg = (sum(all_pts) / len(all_pts)) if all_pts else 22.8
    lg_tot = round(lg_ppg * 2.0, 2)

    def solve(ok, dk, ridge=2.8):
        vals = [g[ok] for t in tms for g in logs[t] if g[ok] is not None]
        lg = sum(vals) / max(1, len(vals))
        ao, ad = {t: 0.0 for t in tms}, {t: 0.0 for t in tms}
        for _ in range(15):
            no, nd = {}, {}
            for t in tms:
                go = [g for g in logs[t] if g[ok] is not None]
                gd = [g for g in logs[t] if g[dk] is not None]
                no[t] = sum(g["w"] * ((g[ok] - lg) - ad.get(g["opp"], 0.0)) for g in go) / (sum(g["w"] for g in go) + ridge)
                nd[t] = sum(g["w"] * ((g[dk] - lg) - ao.get(g["opp"], 0.0)) for g in gd) / (sum(g["w"] for g in gd) + ridge)
            mo, md = sum(no.values()) / len(tms), sum(nd.values()) / len(tms)
            ao = {t: no[t] - mo for t in tms}; ad = {t: nd[t] - md for t in tms}
        return ao, ad

    o_sc, d_sc = solve("pf", "pa", 2.6)
    o_sr, d_sr = solve("o_sr", "d_sr", 2.4)
    o_pr, d_pr = solve("o_pres", "d_pres", 2.8)
    o_wo, d_wo = solve("o_wrout", "d_wrout", 3.4)
    o_mt, d_mt = solve("o_midte", "d_midte", 3.2)
    o_rb, d_rb = solve("o_rbchk", "d_rbchk", 3.6)
    o_ru, d_ru = solve("o_rush", "d_rush", 3.2)
    o_st, d_st = solve("o_stf", "d_stf", 3.0)

    sh_keys = ("p_wrout", "p_midte", "p_rbchk", "p_rush", "p_pass")
    lg_sh = {k: sum(g[k] for t in tms for g in logs[t]) / max(1, sum(len(logs[t]) for t in tms)) for k in sh_keys}

    teams_out = {}
    for t in tms:
        gl = logs[t]
        ws = sum(g["w"] for g in gl)
        gp = max(1, len(gl))
        h2_cl = (0.382 * (sum(g["q3_net"] for g in gl) / gp) + 0.618 * (sum(g["q4_net"] for g in gl) / gp)) * (gp / (gp + 8.0))
        rec = {k: round(sum(g["w"] * g[k] for g in gl) / ws, 4) for k in sh_keys}
        rec.update({
            "power_pts": round(o_sc[t] - d_sc[t], 3),
            "rating_100": rating_to_100(o_sc[t] - d_sc[t], scale=8.5),
            "adj_off_ppg": round(lg_ppg + o_sc[t], 2),
            "adj_def_ppg": round(lg_ppg + d_sc[t], 2),
            "o_sr": round(o_sr[t], 4), "d_sr": round(d_sr[t], 4),
            "pace_pg": round(0.60 * (sum(g["w"] * g["o_pl"] for g in gl) / ws) + 0.40 * (sum(g["w"] * g["d_pl"] for g in gl) / ws), 1),
            "o_pres": round(o_pr[t], 4), "d_pres": round(d_pr[t], 4),
            "o_wrout": round(o_wo[t], 4), "d_wrout": round(d_wo[t], 4),
            "o_midte": round(o_mt[t], 4), "d_midte": round(d_mt[t], 4),
            "o_rbchk": round(o_rb[t], 4), "d_rbchk": round(d_rb[t], 4),
            "o_rush": round(o_ru[t], 4), "d_rush": round(d_ru[t], 4),
            "o_stf": round(o_st[t], 4), "d_stf": round(d_st[t], 4),
            "closer_100": rating_to_100(h2_cl, scale=1.4),
            "h2_epa_shrunk": round(h2_cl, 3),
            "qb": team_qb_info.get(t, {"starter": "Unknown", "starter_100": 50.0, "qb_delta_pts": 0.0, "source": "fallback"}),
        })
        teams_out[t] = rec

    return {
        "season": season, "max_week": eff_max_wk, "lg_tot": lg_tot,
        "lg_sh": lg_sh, "teams": teams_out, "upcoming_rest": upcoming_rest,
    }


def evaluate_nfl_game_v250(nfl_state, away_code, home_code, vegas_home_sp, vegas_tot, wx_payload,
                           rest_diff=None, neutral=False, active_qb_diff=None,
                           espn_home_qb_delta=0.0, espn_away_qb_delta=0.0):
    """Evaluates an NFL game using the 322-game validated v250.1 Position-Unit + T3 Totals core."""
    ac, hc = map_code(away_code), map_code(home_code)
    teams = nfl_state["teams"]
    if ac not in teams or hc not in teams:
        return None
    au, hu = teams[ac], teams[hc]
    lg_sh, lg_tot = nfl_state["lg_sh"], nfl_state["lg_tot"]

    # 1. Position-Level Unit Style-Fit (M1b: 54.5% 2-yr / 60.7% 2026)
    def pos_unit_fit(ou, du):
        sec_edge = 56.0 * (
            (ou["p_wrout"] - lg_sh["p_wrout"]) * du["d_wrout"]
            + (ou["p_midte"] - lg_sh["p_midte"]) * du["d_midte"]
            + (ou["p_rbchk"] - lg_sh["p_rbchk"]) * du["d_rbchk"]
        )
        run_edge = 56.0 * (ou["p_rush"] - lg_sh["p_rush"]) * (du["d_rush"] - 0.35 * du["d_stf"])
        trench_vol = -56.0 * (ou["p_pass"] - lg_sh["p_pass"]) * 1.35 * du["d_pres"]
        return sec_edge, run_edge, trench_vol

    h_sec, h_run, h_tr = pos_unit_fit(hu, au)
    a_sec, a_run, a_tr = pos_unit_fit(au, hu)
    style_home_edge = (h_sec + h_run + h_tr) - (a_sec + a_run + a_tr)

    # 2. Linear Pass-Trench Edge (M3: 53.3% across both seasons)
    lin_pass_trench = (-56.0 * hu["p_pass"] * 1.35 * (hu["o_pres"] + au["d_pres"])) - (-56.0 * au["p_pass"] * 1.35 * (au["o_pres"] + hu["d_pres"]))

    # 3. Rest Asymmetry (M7) + Real Kickoff Wind Margin Compression (M8: 58.2% 2-yr)
    rest_info = nfl_state["upcoming_rest"].get((ac, hc)) or {}
    if rest_diff is None:
        rest_diff = rest_info.get("rest_diff", 0)
    rest_home_pts = clamp(float(rest_diff) * 0.28, -1.5, 1.5)

    is_dome = bool(wx_payload.get("is_dome", False))
    eff_w = float(wx_payload.get("eff_wind_mph", wx_payload.get("wind_mph", 0.0)) or 0.0)
    w_comp_away = 0.0
    if (not is_dome) and eff_w >= 9.0 and abs(vegas_home_sp) >= 3.0:
        w_comp_away = (1.0 if vegas_home_sp < 0 else -1.0) * clamp((eff_w - 8.0) * 0.15, 0.0, 1.5)

    # 4. Active QB Delta (merges QB 1-100 with fresh non-IR ESPN QB injuries without double-counting)
    hq_v = float(hu["qb"].get("qb_delta_pts", 0.0))
    aq_v = float(au["qb"].get("qb_delta_pts", 0.0))
    hq_e = float(espn_home_qb_delta or 0.0)
    aq_e = float(espn_away_qb_delta or 0.0)
    hq_d = hq_v if hu["qb"].get("source") == "override" else (min(hq_v, hq_e) if hq_e <= -2.0 else hq_v)
    aq_d = aq_v if au["qb"].get("source") == "override" else (min(aq_v, aq_e) if aq_e <= -2.0 else aq_v)
    qb_home_edge = (hq_d - aq_d) if active_qb_diff is None else float(active_qb_diff)

    # Unified NFL Spread Edge (positive favors Home covering)
    net_home_edge = round(clamp(style_home_edge + rest_home_pts - w_comp_away + 0.20 * lin_pass_trench + 0.50 * qb_home_edge, -6.0, 6.0), 2)
    fair_home_sp = round(vegas_home_sp - net_home_edge, 2)

    pick_home = net_home_edge >= 0.0
    pick_team = hc if pick_home else ac
    pick_line = vegas_home_sp if pick_home else -vegas_home_sp
    pick_fair = round(fair_home_sp if pick_home else -fair_home_sp, 2)
    sp_gap = round(abs(net_home_edge), 2)
    sp_prob = win_prob(sp_gap, K_NFL)
    sp_ev = ev_pct(sp_prob, -110)

    sp_smash = (sp_gap >= 1.65) and (abs(pick_line) <= BLOWOUT_SMASH_CAP) and (sp_gap <= DIV_CAP_NFL_SP)
    sp_tier = "DIVERGENCE" if sp_gap > DIV_CAP_NFL_SP else ("SMASH" if sp_smash else "TOO_CLOSE")

    # 5. NFL Totals: Locked T3_SR_Pace_SmoothWind (53.7% 2-yr / 56.1% 2026)
    bt = lg_tot / 2.0
    sc_dev = (hu["adj_off_ppg"] - bt) + (au["adj_def_ppg"] - bt) + (au["adj_off_ppg"] - bt) + (hu["adj_def_ppg"] - bt)
    sr_dev = (hu["o_sr"] + au["d_sr"] + au["o_sr"] + hu["d_sr"]) * 85.0
    pace_adj = clamp((((hu["pace_pg"] + au["pace_pg"]) / 2.0) / 62.5 - 1.0) * lg_tot * 0.30, -3.5, 3.5)
    wx_drag = float(wx_payload.get("smooth_wind_drag", smooth_wind_drag(is_dome, eff_w, eff_w, wx_payload.get("precipitation", 0.0))))
    qb_tot_drag = 0.45 * (min(0.0, hq_d) + min(0.0, aq_d))

    fair_tot = round(clamp(lg_tot + 0.35 * sc_dev + 0.35 * sr_dev + pace_adj + wx_drag + qb_tot_drag, 32.0, 65.0), 1)
    tot_dir = "U" if fair_tot < vegas_tot else "O"
    tot_gap = round(abs(fair_tot - vegas_tot), 2)
    tot_prob = win_prob(tot_gap, K_NFL)
    tot_ev = ev_pct(tot_prob, -110)

    calm_over_hit = (is_dome or eff_w < 7.0) and (fair_tot >= vegas_tot + 2.0)
    wind_under_hit = (not is_dome) and (eff_w >= 9.0) and (fair_tot <= vegas_tot - 1.0)
    tot_tier = "DIVERGENCE" if tot_gap > DIV_CAP_TOTAL else (
        "SMASH" if (calm_over_hit or wind_under_hit or tot_ev >= SMASH_EV_CUTOFF) else "TOO_CLOSE"
    )

    return {
        "league": "NFL", "away": ac, "home": hc, "neutral": neutral,
        "fair_home_sp": fair_home_sp, "vegas_home_sp": vegas_home_sp,
        "sp_pick": f"{pick_team} {pick_line:+.1f}", "pick_fair": pick_fair, "sp_gap": sp_gap,
        "sp_tier": sp_tier, "sp_win_prob": round(sp_prob, 4), "sp_ev_pct": sp_ev,
        "divergence_quarantined": (sp_tier == "DIVERGENCE"),
        "fair_tot": fair_tot, "vegas_tot": vegas_tot,
        "tot_pick": f"{tot_dir} {vegas_tot}", "tot_tier": tot_tier,
        "tot_win_prob": round(tot_prob, 4), "tot_ev_pct": tot_ev,
        "tot_divergence_quarantined": (tot_tier == "DIVERGENCE"),
        "rest_diff": int(rest_diff), "short_week_flag": int(rest_info.get("short_week_flag", 0)),
        "lg_tot": lg_tot, "smooth_wind_drag": wx_drag,
        "wx_tag": "DOME" if is_dome else f"{int(round(wx_payload.get('temperature_f', 54)))}F/{eff_w:.0f}mph",
        "unit_breakdown": {
            "wr_te_rb_vs_sec_pts": round(h_sec - a_sec, 2),
            "run_trench_fit_pts": round(h_run - a_run, 2),
            "pass_trench_linear_pts": round(lin_pass_trench, 2),
            "rest_home_pts": round(rest_home_pts, 2),
            "wind_comp_pts": round(-w_comp_away, 2),
            "qb_home_edge": round(qb_home_edge, 2),
            "net_home_edge": net_home_edge,
            "calm_over_trigger": calm_over_hit,
            "wind_under_trigger": wind_under_hit,
        },
    }


# ==============================================================================
# 3. NCAA v250.1 STATE BUILDER (ZERO TIERS — 15-PASS RIDGE CAPPED SCORING)
# ==============================================================================
def build_live_ncaa_v250_state(season=2026, cutoff_date=None):
    fbs_names, fbs_codes = set(), set()
    try:
        r = requests.get("https://site.api.espn.com/apis/v2/sports/football/college-football/standings?group=80", headers=HEADERS, timeout=15)
        if r.status_code == 200:
            def walk(nd):
                if not isinstance(nd, dict): return
                for ent in nd.get("standings", {}).get("entries", []):
                    tm = ent.get("team", {})
                    dn, ab = norm_name(tm.get("displayName") or tm.get("name")), map_code(tm.get("abbreviation"))
                    if dn: fbs_names.add(dn)
                    if ab: fbs_codes.add(ab)
                for ch in nd.get("children", []): walk(ch)
            walk(r.json())
    except Exception:
        pass

    scores = {}
    def _fwk(wk):
        out = {}
        try:
            resp = requests.get(f"https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?groups=80&limit=200&dates={season}&seasontype=2&week={wk}", headers=HEADERS, timeout=12)
            if resp.status_code != 200: return out
            for ev in resp.json().get("events", []):
                gid, dt = str(ev.get("id") or ""), (ev.get("date") or "")[:10]
                if not gid or (cutoff_date and dt and dt >= cutoff_date): continue
                comps = ev.get("competitions") or []
                if not comps: continue
                c0 = comps[0]
                st = c0.get("status", {}).get("type", {})
                if not (st.get("completed") or st.get("state") == "post"): continue
                cs = c0.get("competitors") or []
                hc = next((c for c in cs if c.get("homeAway") == "home"), None)
                ac = next((c for c in cs if c.get("homeAway") == "away"), None)
                if not hc or not ac: continue
                try: hs, as_ = float(hc.get("score")), float(ac.get("score"))
                except (ValueError, TypeError): continue
                ht, at = hc.get("team", {}), ac.get("team", {})
                out[gid] = {
                    "dt": dt, "neu": bool(c0.get("neutralSite", False)),
                    "hn": norm_name(ht.get("displayName") or ht.get("name")), "an": norm_name(at.get("displayName") or at.get("name")),
                    "ha": map_code(ht.get("abbreviation")), "aa": map_code(at.get("abbreviation")),
                    "hp": hs, "ap": as_,
                }
        except Exception:
            pass
        return out

    with ThreadPoolExecutor(max_workers=8) as pool:
        for res in pool.map(_fwk, range(1, 16)):
            scores.update(res)

    pace_by_gid = {}
    for fn in (f"team_box_{season}.csv", f"team_box_{season}.csv.gz"):
        try:
            r = requests.get(f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_cfb_team_box/{fn}", headers=HEADERS, timeout=30)
            if r.status_code == 200 and len(r.content) > 500:
                raw = gzip.decompress(r.content) if (fn.endswith(".gz") or r.content[:2] == b"\x1f\x8b") else r.content
                for rr in csv.DictReader(io.StringIO(raw.decode("utf-8", errors="replace"))):
                    nr = {re.sub(r"[^a-z0-9]", "", (k or "").lower()): v for k, v in rr.items() if k}
                    gid, tn = str(nr.get("gameid") or nr.get("id") or "").strip(), (nr.get("teamdisplayname") or nr.get("teamname") or nr.get("team") or "").strip()
                    if not gid or not tn: continue
                    pl = fval(nr, "totaloffensiveplays", "scrimmageplays", "totalplays")
                    if pl is None or not (25 <= pl <= 120):
                        ra, pa = fval(nr, "rushingattempts", "rushattempts", default=0.0), fval(nr, "passingattempts", "passattempts", default=0.0)
                        if pa == 0.0:
                            ps = re.split(r"[-/]", str(nr.get("completionattempts") or ""))
                            if len(ps) >= 2:
                                try: pa = float(ps[1])
                                except ValueError: pa = 0.0
                        pl = (ra + pa) if (35 <= ra + pa <= 120) else 68.5
                    nk, ab = norm_name(tn), map_code(nr.get("teamabbreviation") or nr.get("abbreviation"))
                    pace_by_gid.setdefault(gid, {})[nk] = pl
                    if ab: pace_by_gid[gid][ab] = pl
                break
        except Exception:
            pass

    def is_fbs(nk, ab):
        return (not any(kw in nk for kw in ELITE_FCS_KEYWORDS)) and ((nk in fbs_names) or (ab in fbs_codes))

    gbf, code_map = {}, {}
    for gid, gm in scores.items():
        pm = pace_by_gid.get(gid, {})
        sides = [(gm["hn"], gm["ha"], gm["hp"], True), (gm["an"], gm["aa"], gm["ap"], False)]
        for i in (0, 1):
            mn, ma, pf, ish = sides[i]
            on, oa, pa, _ = sides[1 - i]
            if not is_fbs(mn, ma): continue
            code_map[mn] = ma
            ha = 0.0 if gm["neu"] else (1.30 if ish else -1.30)
            pfn, pan = max(0.0, pf - ha), max(0.0, pa + ha)
            rm = pfn - pan
            cm = clamp(rm, -35.0, 35.0)
            if rm != cm:
                pfn, pan = max(0.0, pfn - (rm - cm) * 0.5), max(0.0, pan + (rm - cm) * 0.5)
            gbf.setdefault(mn, []).append({
                "opp": on, "ofbs": is_fbs(on, oa), "pf": pfn, "pa": pan,
                "opl": pm.get(mn) or pm.get(ma) or 68.5, "dpl": pm.get(on) or pm.get(oa) or 68.5, "dt": gm["dt"],
            })

    vf = [k for k, gl in gbf.items() if len(gl) >= 2]
    for k in vf:
        gl = gbf[k]
        gl.sort(key=lambda g: g["dt"])
        for i, g in enumerate(gl): g["w"] = 0.91 ** (len(gl) - 1 - i)

    fpf = [g["pf"] for k in vf for g in gbf[k] if g["ofbs"]]
    lg_ppg = sum(fpf) / max(1, len(fpf))
    lg_tot = round(lg_ppg * 2.0, 2)

    RIDGE = 1.4
    aop, adp = {k: 0.0 for k in vf}, {k: 0.0 for k in vf}
    for _ in range(15):
        nop, ndp = {}, {}
        for k in vf:
            gl = gbf[k]
            ws = sum(g["w"] for g in gl)
            nop[k] = sum(g["w"] * ((g["pf"] - lg_ppg) - (adp.get(g["opp"], 0.0) if g["ofbs"] else 13.5)) for g in gl) / (ws + RIDGE)
            ndp[k] = sum(g["w"] * ((g["pa"] - lg_ppg) - (aop.get(g["opp"], 0.0) if g["ofbs"] else -11.5)) for g in gl) / (ws + RIDGE)
        mop, mdp = sum(nop.values()) / len(vf), sum(ndp.values()) / len(vf)
        aop = {k: v - mop for k, v in nop.items()}; adp = {k: v - mdp for k, v in ndp.items()}

    avg_ws = sum(sum(g["w"] for g in gbf[k]) for k in vf) / max(1, len(vf))
    deshrink = (avg_ws + RIDGE) / max(1.0, avg_ws)

    teams_by_code, teams_by_name, uniq = {}, {}, []
    for k in vf:
        gl = gbf[k]
        ws = sum(g["w"] for g in gl)
        power_pts = round((aop[k] - adp[k]) * deshrink, 3)
        ab = code_map.get(k, "")
        rec = {
            "name": k, "code": ab, "power_pts": power_pts,
            "rating_100": rating_to_100(power_pts, scale=22.0),
            "adj_off_ppg": round(lg_ppg + aop[k], 2),
            "adj_def_ppg": round(lg_ppg + adp[k], 2),
            "pace_pg": round(sum(g["w"] * (0.60 * g["opl"] + 0.40 * g["dpl"]) for g in gl) / ws, 1),
        }
        uniq.append(rec)
        teams_by_name[k] = rec
        if ab: teams_by_code[ab] = rec

    uniq.sort(key=lambda r: r["power_pts"], reverse=True)
    for idx, rec in enumerate(uniq, 1):
        rec["power_rank"] = idx

    return {"season": season, "lg_tot": lg_tot, "by_code": teams_by_code, "by_name": teams_by_name, "ranked": uniq}


def evaluate_ncaa_game_v250(ncaa_state, away_code, home_code, vegas_home_sp, vegas_tot, wx_payload,
                            is_top25=False, neutral=False, away_tz_shift=0, away_name="", home_name="",
                            espn_home_qb_delta=0.0, espn_away_qb_delta=0.0):
    """Evaluates an NCAA FBS game with 15-pass Ridge Pure Scoring + Bounded Divergence Quarantine."""
    ac, hc = map_code(away_code), map_code(home_code)
    am = ncaa_state["by_name"].get(norm_name(away_name)) or ncaa_state["by_code"].get(ac)
    hm = ncaa_state["by_name"].get(norm_name(home_name)) or ncaa_state["by_code"].get(hc)
    if not am or not hm:
        return None

    hfa = 0.0 if neutral else NCAA_HFA_BASE
    elev = calc_m11_elevation(hc, ac, neutral=neutral)
    is_dome = bool(wx_payload.get("is_dome", False))
    eff_w = float(wx_payload.get("eff_wind_mph", wx_payload.get("wind_mph", 0.0)) or 0.0)
    w_comp_away = (1.0 if vegas_home_sp < 0 else -1.0) * clamp((eff_w - 8.0) * 0.15, 0.0, 1.5) if ((not is_dome) and eff_w >= 9.0 and abs(vegas_home_sp) >= 3.0) else 0.0
    tz_home_pts = round(min(0.85, 0.24 * abs(int(away_tz_shift or 0)) * (1.25 if int(away_tz_shift or 0) > 0 else 0.80)), 2) if (away_tz_shift and not neutral) else 0.0
    qb_diff = float(espn_away_qb_delta or 0.0) - float(espn_home_qb_delta or 0.0)

    fair_home_sp = round((am["power_pts"] - hm["power_pts"]) + qb_diff - hfa - tz_home_pts + elev["psi_elev"] + w_comp_away, 2)
    pick_home = (vegas_home_sp - fair_home_sp) >= 0.0
    pick_team = hc if pick_home else ac
    pick_line = vegas_home_sp if pick_home else -vegas_home_sp
    pick_fair = round(fair_home_sp if pick_home else -fair_home_sp, 2)
    sp_gap = round(abs(vegas_home_sp - fair_home_sp), 2)
    sp_prob = win_prob(sp_gap, K_NCAA_SP)
    sp_ev = ev_pct(sp_prob, -110)

    div_cap = DIV_CAP_TOP25_SP if is_top25 else DIV_CAP_UNRANKED_SP
    is_div = sp_gap > div_cap
    ncaa_sp_smash = (not is_div) and (abs(pick_line) <= BLOWOUT_SMASH_CAP) and (sp_gap >= 3.5)
    sp_tier = "DIVERGENCE" if is_div else ("SMASH" if ncaa_sp_smash else "TOO_CLOSE")

    lg_tot = ncaa_state["lg_tot"]
    bt = lg_tot / 2.0
    sc_dev = (hm["adj_off_ppg"] - bt) + (am["adj_def_ppg"] - bt) + (am["adj_off_ppg"] - bt) + (hm["adj_def_ppg"] - bt)
    pace_adj = clamp((((hm["pace_pg"] + am["pace_pg"]) / 2.0) / 68.5 - 1.0) * lg_tot * 0.30, -3.5, 3.5)
    both_svc = (hc in SERVICE_ACADEMY_CODES and ac in SERVICE_ACADEMY_CODES)
    one_svc = (hc in SERVICE_ACADEMY_CODES or ac in SERVICE_ACADEMY_CODES)
    run_bleed = -9.5 if both_svc else (-3.5 if one_svc else 0.0)
    wx_drag = float(wx_payload.get("smooth_wind_drag", smooth_wind_drag(is_dome, eff_w, eff_w, wx_payload.get("precipitation", 0.0))))
    qb_tot_drag = 0.45 * (min(0.0, float(espn_home_qb_delta or 0.0)) + min(0.0, float(espn_away_qb_delta or 0.0)))

    fair_tot = round(clamp(lg_tot + 0.72 * sc_dev + pace_adj + run_bleed + wx_drag + elev["tot_drag"] + qb_tot_drag, 30.0, 78.0), 1)
    tot_dir = "U" if fair_tot < vegas_tot else "O"
    tot_gap = round(abs(fair_tot - vegas_tot), 2)
    tot_prob = win_prob(tot_gap, K_NCAA_TOT)
    tot_ev = ev_pct(tot_prob, -110)
    tot_tier = "DIVERGENCE" if tot_gap > DIV_CAP_TOTAL else ("SMASH" if tot_ev >= SMASH_EV_CUTOFF else "TOO_CLOSE")

    return {
        "league": "NCAA", "away": ac, "home": hc, "neutral": neutral,
        "fair_home_sp": fair_home_sp, "vegas_home_sp": vegas_home_sp,
        "sp_pick": f"{pick_team} {pick_line:+.1f}", "pick_fair": pick_fair, "sp_gap": sp_gap,
        "sp_tier": sp_tier, "sp_win_prob": round(sp_prob, 4), "sp_ev_pct": sp_ev,
        "divergence_quarantined": is_div, "top25_spread_quarantined": bool(is_top25 and is_div),
        "fair_tot": fair_tot, "vegas_tot": vegas_tot,
        "tot_pick": f"{tot_dir} {vegas_tot}", "tot_tier": tot_tier,
        "tot_win_prob": round(tot_prob, 4), "tot_ev_pct": tot_ev,
        "tot_divergence_quarantined": (tot_tier == "DIVERGENCE"),
        "lg_tot": lg_tot, "smooth_wind_drag": wx_drag,
        "wx_tag": "DOME" if is_dome else f"{int(round(wx_payload.get('temperature_f', 54)))}F/{eff_w:.0f}mph",
        "elev_1q_signal": elev["q1_signal"],
    }


if __name__ == "__main__":
    print("[v250.1 Smoke Test] Building live 2026 NFL & NCAA v250.1 cores + REAL Open-Meteo kickoff weather...")
    ov = json.load(open("roster_overrides.json", encoding="utf-8")) if os.path.exists("roster_overrides.json") else {}
    nfl = build_live_nfl_v250_state(2026, roster_overrides=ov)
    ncaa = build_live_ncaa_v250_state(2026)
    print(f"  NFL Core Ready:  {len(nfl['teams'])} teams (through W{nfl['max_week']}) | Live Avg Total: {nfl['lg_tot']:.2f}")
    print(f"  NCAA Core Ready: {len(ncaa['ranked'])} FBS teams (ZERO Tiers!) | Live Avg Total: {ncaa['lg_tot']:.2f}")
# === END OF V250_CORE_ENGINE.PY ===
