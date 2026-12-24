#!/usr/bin/env python3
"""
DIXPIX v250.16 — LOCKED PURE-FOOTBALL CORE ENGINE (+ 2.3 MM/HR HEAVY STORM + METAR/NWS VERIFIED FLAG) (+ GOLD_MINE_CONF_CHAMP TAG) (+ ROSTER TRANSACTIONS, DEPTH-CHART DIFFS, KICKER P3 FIB NET-REPLACEMENT, SPECIAL TEAMS EPA, BAROMETRIC STATION PRESSURE, SYMMETRIC NEUTRAL M11 & PLAYER-OWNERSHIP BOWL WIRE) (PRODUCTION MODULE — HEAVY-STORM PRECIP/WMO OVERHAUL + AUTO BOWL OPT-OUT/PORTAL ENGINE + AUTO NEUTRAL-SITE VENUE LOOKUP)
Validated across 322 NFL games (2025 W5-18 + 2026 W5-12) & 133 NCAA FBS games (2026 W12-13).
v250.3 Upgrades:
  - Fixed Open-Meteo gust hijacking: anchored eff_wind_mph to sustained wind + damped/capped gust
    excess (min(5.0, 0.20 * (gust - sustained))) instead of max(wind, 0.72 * gust)
  - 3-hour game-window weather averaging (kickoff, +1h, +2h weighted 40/35/25)
  - Auto-detected stadium canopy/bowl shelter multiplier (SEA 0.72, MIA 0.75) by code or lat/lon
  - 30-minute TTL on HOURLY_WEATHER_CACHE so live daemons stop serving stale morning forecasts
  - Fixed MNF roster_overrides drop: accepts ov_wk in (eff_max_wk, next_wk) + NFL postseason support
  - Extended NCAA ESPN scoreboard ingestion to Week 16 (Army-Navy) + seasontype=3 (Bowls & CFP)
v250.2 Upgrades:
  - Individual QB Continuous 1-100 Rating + Inverse Rank (#1 best -> #N worst) for BOTH NFL & NCAA
    (Free SportsDataverse espn_cfb_player_box for NCAA QBs + nflverse stats_player for NFL QBs)
  - QB Pressure / Turnover Vulnerability vs. Opposing Defensive Havoc Mismatch Pricing (NCAA & NFL)
  - True M12 Full-Game Turnover Matrix: 1st-Half (Q1+Q2) + 2nd-Half Closing (0.382 Q3 + 0.618 Q4)
  - Real Defensive Havoc Rate (Sacks + TFLs + INTs + Forced Fumbles + PBUs / plays) for M13 M_rise

Exports:
  - fetch_kickoff_hourly_weather(lat, lon, commence_time_iso, elev_m=0, is_dome=False, home_code="")
  - resolve_neutral_venue_override(league, away_code, home_code, commence_time_iso="")
  - resolve_venue_from_espn(espn_venue_info, league, away_code, home_code, commence_time_iso="")
  - compute_effective_wind(wind_mph, gusts_mph=0.0, shelter_mult=1.0)
  - is_heavy_storm_env(precip=0.0, snow=0.0, w_code=0)
  - smooth_wind_drag(is_dome, wind_mph, gusts_mph=0.0, precip=0.0, shelter_mult=1.0, w_code=0, snow=0.0)
  - std_station_pressure_hpa(elev_m=0.0)
  - calc_m11_elevation(home_c, away_c, neutral=False, venue_elev_m=None, home_elev_m=None, away_elev_m=None)
  - build_live_nfl_v250_state(season=2026, max_week=None, roster_overrides=None)
  - parse_ncaa_roster_overrides(roster_overrides=None, ref_date=None)
  - build_live_ncaa_v250_state(season=2026, cutoff_date=None, roster_overrides=None)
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
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixEngine/250.3",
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

# Universal DixPix 61.8% Fibonacci Net-Replacement Ratio (shared 1:1 with Men's CBB)
# Blend of Option B (1/(phi*pi)=0.196726) and Market-Matched ((phi/pi)^2=0.265262) at 1/phi (61.8%)
K_INJ_OPT_B = 1.0 / (PHI * math.pi)                                       # 0.196726
K_INJ_MKT = (PHI / math.pi) ** 2                                          # 0.265262
K_INJ_FIB = K_INJ_OPT_B + (1.0 / PHI) * (K_INJ_MKT - K_INJ_OPT_B)         # 0.239084
K_INJ_RUST_MULT = 1.0 / PHI                                               # 0.618034 (Game-1 Return / Doubtful)
NFL_KICKER_STARTER_BASE_P3 = 7.8
NFL_KICKER_REPL_BASE_P3 = 4.5
NCAA_KICKER_STARTER_BASE_P3 = 7.2
NCAA_KICKER_REPL_BASE_P3 = 4.2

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

# Outdoor stadiums with substantial roof canopies / deep bowls that mute 10m open-air wind
PARTIAL_ROOF_SHELTER = {
    "SEA": 0.72,  # Lumen Field: cantilevered twin canopies + steep enclosed bowl walls
    "MIA": 0.75,  # Hard Rock Stadium: 4-sided open-air canopy shading 92% of seating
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
    frozenset(("ARMY", "NAVY")): {"venue": "MetLife Stadium", "lat": 40.81, "lon": -74.07, "elev_m": 2, "tz": -5, "is_dome": False, "neutral": True, "window": ("2026-12-10", "2026-12-14")},
}

SNOW_WMO_CODES = {71, 73, 75, 77, 85, 86}
RAIN_WMO_CODES = {51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99}
HEAVY_STORM_WMO = {65, 67, 75, 82, 86, 95, 96, 99}
MOD_STORM_WMO   = {63, 66, 73, 81, 85}
WEATHER_CACHE_TTL_SEC = 1800
HOURLY_WEATHER_CACHE = {}


def map_code(raw):
    c = str(raw or "").strip().upper()
    return ESPN_CODE_MAP.get(c, c)


_PLAYER_FIRST_ALIASES_V250 = {
    "mike": "michael", "matt": "matthew", "josh": "joshua", "zach": "zachary", "zack": "zachary",
    "nick": "nicholas", "chris": "christopher", "dan": "daniel", "danny": "daniel", "dave": "david",
    "will": "william", "bill": "william", "billy": "william", "rob": "robert", "bob": "robert",
    "bobby": "robert", "joe": "joseph", "joey": "joseph", "ben": "benjamin", "sam": "samuel",
    "alex": "alexander", "jake": "jacob", "nate": "nathan", "tony": "anthony", "jim": "james",
    "jimmy": "james", "tom": "thomas", "tommy": "thomas", "jon": "jonathan", "greg": "gregory",
    "ken": "kenneth", "kenny": "kenneth", "cam": "cameron", "gabe": "gabriel", "drew": "andrew",
    "andy": "andrew", "pat": "patrick", "tim": "timothy", "timmy": "timothy", "steve": "steven",
    "mitch": "mitchell", "charlie": "charles", "chuck": "charles", "rick": "richard", "ed": "edward",
}


def norm_name(name):
    if not name:
        return ""
    s = re.sub(r"\s+", " ", str(name).lower().replace("é", "e").replace("'", "").replace("’", "").replace(".", "").replace("-", " ")).strip()
    if s in TEAM_NAME_ALIASES:
        return TEAM_NAME_ALIASES[s]
    s = re.sub(r"\s+(?:jr|sr|ii|iii|iv|v)$", "", s).strip()
    parts = s.split()
    if len(parts) >= 2 and parts[0] in _PLAYER_FIRST_ALIASES_V250:
        parts[0] = _PLAYER_FIRST_ALIASES_V250[parts[0]]
        s = " ".join(parts)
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


def calc_kicker_net_replacement_delta(p3_baseline, p3_active, is_return=False, already_baked=False,
                                      status_mult=1.0, outdoor_wind_cold=False):
    """
    Uncapped Kicker Net-Replacement & Inverse Engine (v250.13):
      - Uses exact 61.8% Fibonacci ratio k_fib = 0.239084 (same ratio as Men's CBB).
      - Signed difference dP = p3_active - p3_baseline (negative on downgrade, positive on upgrade/return).
      - ZERO hard cap on kicker spread/total delta so extreme downgrades or upgrades price naturally.
      - Zero double-counting: if kicker already missed/kicked the team's last 3 games, returns 0.00.
      - Game-1 IR return rust (0.618x = 1/phi) scales POSITIVE return upgrades (dp > 0); never softens downgrades (dp < 0).
      - Outdoor cold/windy venues amplify total kicking drag by 1.15x on downgrades.
    """
    if already_baked:
        return {"spread_delta": 0.0, "total_delta": 0.0, "dp": 0.0}
    dp = float(p3_active) - float(p3_baseline)
    mult = K_INJ_FIB * float(status_mult)
    if is_return and dp > 0.0:
        mult *= K_INJ_RUST_MULT
    sp_delta = round(dp * mult, 2)
    wx_mult = 1.15 if (outdoor_wind_cold and sp_delta < 0.0) else 1.0
    tot_delta = round(sp_delta * wx_mult, 2)
    return {"spread_delta": sp_delta, "total_delta": tot_delta, "dp": round(dp, 2)}


def calc_qb_transaction_delta(base_pts, active_qb_name, qb_pts_map, qb_recent_weeks=None,
                              team_last3_weeks=None, is_return=False):
    """
    Continuous 1-100 QB Roster Transaction / Incoming-Player Engine (v250.13):
      - Prices any incoming QB (trade, signing, healthy benching, IR activation, or known backup)
        on the exact same continuous nflverse qb_pts scale as starter baseline_pts.
      - Zero double-counting: if incoming QB already started all 3 of the team's last 3 weeks, returns 0.00.
      - Game-1 IR return rust (0.618x) applies strictly to positive upgrades (raw_d > 0); never softens downgrades.
    """
    ak = norm_name(active_qb_name)
    if not ak:
        return {"qb_delta_pts": 0.0, "active_pts": float(base_pts), "known": False, "already_baked": False}
    last3 = set(team_last3_weeks or [])
    act_wks = set((qb_recent_weeks or {}).get(ak) or [])
    if len(last3) >= 3 and last3.issubset(act_wks):
        return {"qb_delta_pts": 0.0, "active_pts": float(qb_pts_map.get(ak, base_pts)), "known": ak in (qb_pts_map or {}), "already_baked": True}
    known = ak in (qb_pts_map or {})
    act_pts = float((qb_pts_map or {}).get(ak, 0.80))
    raw_d = act_pts - float(base_pts)
    if is_return and raw_d > 0.0:
        raw_d *= K_INJ_RUST_MULT
    return {
        "qb_delta_pts": round(clamp(raw_d, -4.5, 2.5), 2),
        "active_pts": round(act_pts, 2),
        "known": known,
        "already_baked": False,
    }


# Reusable neutral/bowl/CFP/international stadium directory (instant 0-API-call lookup before geocoding)
KNOWN_NEUTRAL_VENUES = {
    "metlife stadium":                 {"venue": "MetLife Stadium", "lat": 40.81, "lon": -74.07, "elev_m": 2, "tz": -5, "is_dome": False},
    "at&t stadium":                    {"venue": "AT&T Stadium", "lat": 32.75, "lon": -97.09, "elev_m": 184, "tz": -6, "is_dome": True},
    "mercedes-benz stadium":           {"venue": "Mercedes-Benz Stadium", "lat": 33.76, "lon": -84.40, "elev_m": 305, "tz": -5, "is_dome": True},
    "lucas oil stadium":               {"venue": "Lucas Oil Stadium", "lat": 39.76, "lon": -86.16, "elev_m": 218, "tz": -5, "is_dome": True},
    "ford field":                      {"venue": "Ford Field", "lat": 42.34, "lon": -83.05, "elev_m": 183, "tz": -5, "is_dome": True},
    "caesars superdome":               {"venue": "Caesars Superdome", "lat": 29.95, "lon": -90.08, "elev_m": 2, "tz": -6, "is_dome": True},
    "hard rock stadium":               {"venue": "Hard Rock Stadium", "lat": 25.96, "lon": -80.24, "elev_m": 3, "tz": -5, "is_dome": False},
    "rose bowl":                       {"venue": "Rose Bowl", "lat": 34.16, "lon": -118.17, "elev_m": 251, "tz": -8, "is_dome": False},
    "state farm stadium":              {"venue": "State Farm Stadium", "lat": 33.53, "lon": -112.26, "elev_m": 328, "tz": -7, "is_dome": True},
    "bank of america stadium":         {"venue": "Bank of America Stadium", "lat": 35.23, "lon": -80.85, "elev_m": 215, "tz": -5, "is_dome": False},
    "camping world stadium":           {"venue": "Camping World Stadium", "lat": 28.54, "lon": -81.40, "elev_m": 30, "tz": -5, "is_dome": False},
    "raymond james stadium":           {"venue": "Raymond James Stadium", "lat": 27.98, "lon": -82.50, "elev_m": 12, "tz": -5, "is_dome": False},
    "everbank stadium":                {"venue": "EverBank Stadium", "lat": 30.32, "lon": -81.64, "elev_m": 5, "tz": -5, "is_dome": False},
    "allegiant stadium":               {"venue": "Allegiant Stadium", "lat": 36.09, "lon": -115.18, "elev_m": 610, "tz": -8, "is_dome": True},
    "sofi stadium":                    {"venue": "SoFi Stadium", "lat": 33.95, "lon": -118.34, "elev_m": 40, "tz": -8, "is_dome": True},
    "nrg stadium":                     {"venue": "NRG Stadium", "lat": 29.68, "lon": -95.41, "elev_m": 15, "tz": -6, "is_dome": True},
    "alamodome":                       {"venue": "Alamodome", "lat": 29.42, "lon": -98.48, "elev_m": 198, "tz": -6, "is_dome": True},
    "cotton bowl":                     {"venue": "Cotton Bowl", "lat": 32.78, "lon": -96.76, "elev_m": 140, "tz": -6, "is_dome": False},
    "sun bowl":                        {"venue": "Sun Bowl", "lat": 31.77, "lon": -106.51, "elev_m": 1189, "tz": -7, "is_dome": False},
    "simmons bank liberty stadium":    {"venue": "Simmons Bank Liberty Stadium", "lat": 35.12, "lon": -89.98, "elev_m": 85, "tz": -6, "is_dome": False},
    "nissan stadium":                  {"venue": "Nissan Stadium", "lat": 36.17, "lon": -86.77, "elev_m": 130, "tz": -6, "is_dome": False},
    "yankee stadium":                  {"venue": "Yankee Stadium", "lat": 40.83, "lon": -73.93, "elev_m": 17, "tz": -5, "is_dome": False},
    "fenway park":                     {"venue": "Fenway Park", "lat": 42.35, "lon": -71.10, "elev_m": 6, "tz": -5, "is_dome": False},
    "chase field":                     {"venue": "Chase Field", "lat": 33.45, "lon": -112.07, "elev_m": 331, "tz": -7, "is_dome": True},
    "snapdragon stadium":              {"venue": "Snapdragon Stadium", "lat": 32.78, "lon": -117.12, "elev_m": 14, "tz": -8, "is_dome": False},
    "albertsons stadium":              {"venue": "Albertsons Stadium", "lat": 43.60, "lon": -116.20, "elev_m": 823, "tz": -7, "is_dome": False},
    "amon g. carter stadium":          {"venue": "Amon G. Carter Stadium", "lat": 32.71, "lon": -97.37, "elev_m": 185, "tz": -6, "is_dome": False},
    "gerald j. ford stadium":          {"venue": "Gerald J. Ford Stadium", "lat": 32.84, "lon": -96.78, "elev_m": 168, "tz": -6, "is_dome": False},
    "protective stadium":              {"venue": "Protective Stadium", "lat": 33.52, "lon": -86.81, "elev_m": 185, "tz": -6, "is_dome": False},
    "cramton bowl":                    {"venue": "Cramton Bowl", "lat": 32.38, "lon": -86.29, "elev_m": 68, "tz": -6, "is_dome": False},
    "hancock whitney stadium":         {"venue": "Hancock Whitney Stadium", "lat": 30.70, "lon": -88.18, "elev_m": 45, "tz": -6, "is_dome": False},
    "fau stadium":                     {"venue": "FAU Stadium", "lat": 26.38, "lon": -80.10, "elev_m": 5, "tz": -5, "is_dome": False},
    "fbc mortgage stadium":            {"venue": "FBC Mortgage Stadium", "lat": 28.61, "lon": -81.19, "elev_m": 20, "tz": -5, "is_dome": False},
    "navy-marine corps memorial stadium": {"venue": "Navy-Marine Corps Memorial Stadium", "lat": 38.98, "lon": -76.51, "elev_m": 12, "tz": -5, "is_dome": False},
    "m&t bank stadium":                {"venue": "M&T Bank Stadium", "lat": 39.28, "lon": -76.62, "elev_m": 10, "tz": -5, "is_dome": False},
    "lincoln financial field":         {"venue": "Lincoln Financial Field", "lat": 39.90, "lon": -75.17, "elev_m": 12, "tz": -5, "is_dome": False},
    "gillette stadium":                {"venue": "Gillette Stadium", "lat": 42.09, "lon": -71.26, "elev_m": 78, "tz": -5, "is_dome": False},
    "championship stadium":            {"venue": "Toyota Stadium", "lat": 33.15, "lon": -96.84, "elev_m": 225, "tz": -6, "is_dome": False},
    "toyota stadium":                  {"venue": "Toyota Stadium", "lat": 33.15, "lon": -96.84, "elev_m": 225, "tz": -6, "is_dome": False},
    "arizona stadium":                 {"venue": "Arizona Stadium", "lat": 32.23, "lon": -110.95, "elev_m": 738, "tz": -7, "is_dome": False},
    "university stadium":              {"venue": "University Stadium", "lat": 35.07, "lon": -106.63, "elev_m": 1554, "tz": -7, "is_dome": False},
    "brooks stadium":                  {"venue": "Brooks Stadium", "lat": 33.79, "lon": -79.01, "elev_m": 18, "tz": -5, "is_dome": False},
    "independence stadium":            {"venue": "Independence Stadium", "lat": 32.48, "lon": -93.79, "elev_m": 67, "tz": -6, "is_dome": False},
    "clarence t.c. ching athletics complex": {"venue": "Clarence T.C. Ching Athletics Complex", "lat": 21.29, "lon": -157.82, "elev_m": 12, "tz": -10, "is_dome": False},
    "tottenham hotspur stadium":       {"venue": "Tottenham Hotspur Stadium", "lat": 51.60, "lon": -0.07, "elev_m": 15, "tz": 0, "is_dome": False},
    "wembley stadium":                 {"venue": "Wembley Stadium", "lat": 51.56, "lon": -0.28, "elev_m": 32, "tz": 0, "is_dome": False},
    "allianz arena":                   {"venue": "Allianz Arena", "lat": 48.22, "lon": 11.62, "elev_m": 502, "tz": 1, "is_dome": False},
    "deutsche bank park":              {"venue": "Deutsche Bank Park", "lat": 50.07, "lon": 8.65, "elev_m": 112, "tz": 1, "is_dome": False},
    "estadio santiago bernabeu":       {"venue": "Estadio Santiago Bernabeu", "lat": 40.45, "lon": -3.69, "elev_m": 710, "tz": 1, "is_dome": True},
    "santiago bernabeu":               {"venue": "Estadio Santiago Bernabeu", "lat": 40.45, "lon": -3.69, "elev_m": 710, "tz": 1, "is_dome": True},
    "arena corinthians":               {"venue": "Arena Corinthians", "lat": -23.55, "lon": -46.47, "elev_m": 760, "tz": -3, "is_dome": False},
    "estadio azteca":                  {"venue": "Estadio Azteca", "lat": 19.30, "lon": -99.15, "elev_m": 2200, "tz": -6, "is_dome": False},
    "aviva stadium":                   {"venue": "Aviva Stadium", "lat": 53.34, "lon": -6.23, "elev_m": 6, "tz": 0, "is_dome": False},
    "ford center at the star":         {"venue": "Ford Center at the Star", "lat": 33.11, "lon": -96.83, "elev_m": 225, "tz": -6, "is_dome": True},
    "hiram bithorn stadium":           {"venue": "Hiram Bithorn Stadium", "lat": 18.42, "lon": -66.07, "elev_m": 15, "tz": -4, "is_dome": False},
}

VENUE_GEOCODE_CACHE = {}

_IANA_STD_TZ_MAP = {
    "America/New_York": -5, "America/Detroit": -5, "America/Indiana/Indianapolis": -5,
    "America/Kentucky/Louisville": -5, "America/Toronto": -5, "America/Nassau": -5,
    "America/Chicago": -6, "America/Mexico_City": -6, "America/Winnipeg": -6,
    "America/Denver": -7, "America/Phoenix": -7, "America/Boise": -7, "America/Edmonton": -7,
    "America/Los_Angeles": -8, "America/Vancouver": -8,
    "America/Anchorage": -9, "Pacific/Honolulu": -10,
    "America/Sao_Paulo": -3, "Europe/London": 0, "Europe/Dublin": 0,
    "Europe/Berlin": 1, "Europe/Madrid": 1, "Europe/Paris": 1,
}


def _tz_offset_from_iana(tz_name, lon=0.0):
    if tz_name and tz_name in _IANA_STD_TZ_MAP:
        return _IANA_STD_TZ_MAP[tz_name]
    try:
        return int(round(float(lon) / 15.0))
    except (TypeError, ValueError):
        return -5


def geocode_venue_open_meteo(city, state="", country=""):
    """$0 Open-Meteo Geocoding fallback for unlisted neutral/bowl/international venues."""
    city_s = str(city or "").strip()
    state_s = str(state or "").strip()
    country_s = str(country or "").strip()
    if not city_s:
        return None
    ck = f"{city_s.lower()}|{state_s.lower()}|{country_s.lower()}"
    if ck in VENUE_GEOCODE_CACHE:
        return VENUE_GEOCODE_CACHE[ck]

    try:
        q = requests.utils.quote(city_s)
        url = f"https://geocoding-api.open-meteo.com/v1/search?name={q}&count=10&language=en&format=json"
        resp = requests.get(url, headers=HEADERS, timeout=6)
        if resp.status_code == 200:
            results = resp.json().get("results") or []
            best = None
            st_low = state_s.lower()
            co_low = country_s.lower()
            us_state_names = {
                "al": "alabama", "ak": "alaska", "az": "arizona", "ar": "arkansas", "ca": "california",
                "co": "colorado", "ct": "connecticut", "de": "delaware", "fl": "florida", "ga": "georgia",
                "hi": "hawaii", "id": "idaho", "il": "illinois", "in": "indiana", "ia": "iowa",
                "ks": "kansas", "ky": "kentucky", "la": "louisiana", "me": "maine", "md": "maryland",
                "ma": "massachusetts", "mi": "michigan", "mn": "minnesota", "ms": "mississippi", "mo": "missouri",
                "mt": "montana", "ne": "nebraska", "nv": "nevada", "nh": "new hampshire", "nj": "new jersey",
                "nm": "new mexico", "ny": "new york", "nc": "north carolina", "nd": "north dakota", "oh": "ohio",
                "ok": "oklahoma", "or": "oregon", "pa": "pennsylvania", "ri": "rhode island", "sc": "south carolina",
                "sd": "south dakota", "tn": "tennessee", "tx": "texas", "ut": "utah", "vt": "vermont",
                "va": "virginia", "wa": "washington", "wv": "west virginia", "wi": "wisconsin", "wy": "wyoming",
                "dc": "district of columbia",
            }
            st_full = us_state_names.get(st_low, st_low)
            for item in results:
                adm1 = str(item.get("admin1") or "").lower()
                cc = str(item.get("country_code") or "").lower()
                cn = str(item.get("country") or "").lower()
                if st_full and st_full == adm1:
                    best = item
                    break
                if co_low and (co_low in (cc, cn) or (co_low in ("usa", "us", "united states") and cc == "us")):
                    if best is None:
                        best = item
            if best is None and results:
                best = results[0]
            if best and best.get("latitude") is not None and best.get("longitude") is not None:
                lat_v = round(float(best["latitude"]), 2)
                lon_v = round(float(best["longitude"]), 2)
                elev_v = int(round(float(best.get("elevation") or 0.0)))
                tz_v = _tz_offset_from_iana(best.get("timezone"), lon_v)
                out = {"lat": lat_v, "lon": lon_v, "elev_m": elev_v, "tz": tz_v}
                VENUE_GEOCODE_CACHE[ck] = out
                return out
    except Exception:
        pass
    VENUE_GEOCODE_CACHE[ck] = None
    return None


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


def resolve_venue_from_espn(espn_venue_info, league, away_code, home_code, commence_time_iso=""):
    """
    Automatic neutral-site & bowl/international venue resolver:
      1. Reads ESPN scoreboard neutralSite + venue metadata (fullName, indoor, city, state, country).
      2. Matches against KNOWN_NEUTRAL_VENUES (0 network calls, exact dome/coords/elev/tz).
      3. Falls back to static NEUTRAL_SITE_OVERRIDES_2026 if ESPN has not posted venue yet.
      4. Falls back to $0 Open-Meteo Geocoding API on ESPN city/state/country for any unlisted venue.
    Returns None for normal non-neutral home games so existing home stadium logic stays untouched.
    """
    info = espn_venue_info if isinstance(espn_venue_info, dict) else {}
    static_ov = resolve_neutral_venue_override(league, away_code, home_code, commence_time_iso)
    is_neutral = bool(info.get("neutral_site")) or bool(static_ov and static_ov.get("neutral"))
    if not is_neutral:
        return None

    v_name = str(info.get("venue_name") or "").strip()
    v_norm = re.sub(r"\s+", " ", v_name.lower().replace("é", "e")).strip()

    if v_norm:
        hit = KNOWN_NEUTRAL_VENUES.get(v_norm)
        if not hit:
            for k_vn, v_rec in KNOWN_NEUTRAL_VENUES.items():
                if k_vn in v_norm or v_norm in k_vn:
                    hit = v_rec
                    break
        if hit:
            res = dict(hit)
            res["venue"] = v_name or hit["venue"]
            res["neutral"] = True
            return res

    if static_ov:
        res = dict(static_ov)
        if v_name:
            res["venue"] = v_name
        return res

    geo = geocode_venue_open_meteo(info.get("city", ""), info.get("state", ""), info.get("country", ""))
    if geo:
        return {
            "venue": v_name or f"{info.get('city', 'Neutral')} Stadium",
            "lat": geo["lat"],
            "lon": geo["lon"],
            "elev_m": geo["elev_m"],
            "tz": geo["tz"],
            "is_dome": bool(info.get("indoor", False)),
            "neutral": True,
        }
    return None


def _download_sdv_release_csv(release_tag, season, fallback_names, timeout=30):
    """Fetches a SportsDataverse CSV/GZ release dynamically by season (zero API key needed)."""
    urls = []
    try:
        r_meta = requests.get(
            f"https://api.github.com/repos/sportsdataverse/sportsdataverse-data/releases/tags/{release_tag}",
            headers=HEADERS, timeout=10,
        )
        if r_meta.status_code == 200:
            yr_s = str(season)
            assets = [
                a for a in (r_meta.json().get("assets") or [])
                if yr_s in (a.get("name") or "") and (a.get("name") or "").endswith((".csv", ".csv.gz"))
            ]
            assets.sort(key=lambda a: 0 if (a.get("name") or "").endswith(".csv") else 1)
            for a in assets:
                if a.get("browser_download_url"):
                    urls.append(a["browser_download_url"])
    except Exception:
        pass

    for fn in fallback_names:
        u = f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/{release_tag}/{fn}"
        if u not in urls:
            urls.append(u)

    for u in urls:
        try:
            r = requests.get(u, headers=HEADERS, timeout=timeout)
            if r.status_code == 200 and len(r.content) > 500:
                raw = gzip.decompress(r.content) if (u.endswith(".gz") or r.content[:2] == b"\x1f\x8b") else r.content
                txt = raw.decode("utf-8", errors="replace")
                if len(txt) > 500 and "," in txt[:500]:
                    return txt
        except Exception:
            continue
    return None


# ==============================================================================
# 1. OPEN-METEO KICKOFF-WINDOW WEATHER (SUSTAINED-ANCHORED + SHELTER + 30M TTL)
# ==============================================================================
def get_stadium_shelter_mult(lat=None, lon=None, home_code=""):
    """Returns field-level wind shelter multiplier (1.0 open; 0.72 SEA Lumen, 0.75 MIA Hard Rock)."""
    hc = map_code(home_code)
    if hc in PARTIAL_ROOF_SHELTER:
        return PARTIAL_ROOF_SHELTER[hc]
    if lat is not None and lon is not None:
        try:
            la, lo = float(lat), float(lon)
            for code, mult in PARTIAL_ROOF_SHELTER.items():
                slat, slon, _, _ = NFL_STADIUMS[code]
                if abs(la - slat) <= 0.05 and abs(lo - slon) <= 0.05:
                    return mult
        except (TypeError, ValueError):
            pass
    return 1.0


def compute_effective_wind(wind_mph, gusts_mph=0.0, shelter_mult=1.0):
    """
    Anchors field-level wind to sustained wind_speed_10m + damped/capped gust excess.
    Prevents single 3-second Open-Meteo 10m gust spikes from hijacking game totals.
    """
    w = max(0.0, float(wind_mph or 0.0))
    g = max(w, float(gusts_mph if gusts_mph not in (None, "") else w))
    gust_add = min(5.0, 0.20 * max(0.0, g - w))
    sh = clamp(float(shelter_mult if shelter_mult is not None else 1.0), 0.50, 1.00)
    return round((w + gust_add) * sh, 1)


def derive_weather_badges(temp_f, wind_mph, gusts_mph=0.0, rain=0.0, snow=0.0, precip=0.0, w_code=0, is_dome=False, shelter_mult=1.0):
    if is_dome:
        return []
    badges = []
    wc = int(w_code or 0)
    if wc in SNOW_WMO_CODES or float(snow or 0.0) > 0.0:
        badges.append("SNOW")
    if wc in RAIN_WMO_CODES or float(rain or 0.0) > 0.0 or (float(precip or 0.0) > 0.0 and "SNOW" not in badges):
        badges.append("RAIN")
    eff_w = compute_effective_wind(wind_mph, gusts_mph, shelter_mult=shelter_mult)
    if eff_w >= 10.5 or float(wind_mph or 0.0) >= 11.0:
        badges.append("WIND")
    if float(temp_f if temp_f is not None else 58.0) <= 32.0:
        badges.append("FREEZE")
    return badges


HEAVY_STORM_PRECIP_MM = 2.3


def is_heavy_storm_env(precip=0.0, snow=0.0, w_code=0):
    """True when kickoff window features heavy rain (>=2.3 mm/h), heavy snow (>=1.5 cm/h), or severe storm WMO."""
    return (
        float(precip or 0.0) >= HEAVY_STORM_PRECIP_MM
        or float(snow or 0.0) >= 1.5
        or int(w_code or 0) in HEAVY_STORM_WMO
    )


def smooth_wind_drag(is_dome, wind_mph, gusts_mph=0.0, precip=0.0, shelter_mult=1.0, w_code=0, snow=0.0):
    """Smooth kickoff wind + heavy-precip/storm curve (v250.7). Zero change on dry or dry-windy games."""
    if is_dome:
        return 0.85
    eff_w = compute_effective_wind(wind_mph, gusts_mph, shelter_mult=shelter_mult)
    w_over = max(0.0, eff_w - 7.0)
    w_drag = -min(4.5, 0.12 * w_over + 0.012 * (w_over ** 2))

    # Open-Meteo default units: precip in mm/hr, snowfall in cm/hr (weighted 1.5x for slick turf)
    eff_p = max(0.0, float(precip or 0.0)) + 1.5 * max(0.0, float(snow or 0.0))
    p_curve = -min(5.0, 1.10 * (eff_p ** 0.65)) if eff_p > 0.0 else 0.0

    # WMO severity floor prevents calm heavy rain / thunderstorms / blizzards from being underpriced
    wc = int(w_code or 0)
    wmo_floor = -3.2 if wc in HEAVY_STORM_WMO else (-1.8 if wc in MOD_STORM_WMO else 0.0)
    p_drag = min(p_curve, wmo_floor)

    # Wet-ball + breeze synergy when steady/heavy precip combines with >= 5 mph effective wind
    synergy = -min(1.0, 0.08 * max(0.0, eff_w - 5.0)) if (eff_p >= 2.0 or wc in HEAVY_STORM_WMO) else 0.0

    return round(max(-7.5, w_drag + p_drag + synergy), 2)


def std_station_pressure_hpa(elev_m=0.0):
    """Standard ICAO barometric station pressure (hPa) adjusted for venue elevation (m)."""
    h = max(0.0, float(elev_m or 0.0))
    return round(1013.25 * ((1.0 - (2.25577e-5 * h)) ** 5.25588), 2)


def fetch_kickoff_hourly_weather(lat, lon, commence_time_iso, elev_m=0, is_dome=False, home_code=""):
    """Pulls 3-hour UTC game-window weather from Open-Meteo /v1/forecast (16-day horizon, 30-min TTL, station pressure & bowl shelter)."""
    std_p = std_station_pressure_hpa(elev_m)
    if is_dome:
        return {
            "temperature_f": 72.0, "wind_mph": 0.0, "wind_gusts_mph": 0.0, "eff_wind_mph": 0.0,
            "shelter_mult": 0.0, "pressure_hpa": std_p, "precipitation": 0.0, "rain": 0.0, "snowfall": 0.0,
            "weather_code": 0, "weather_badges": [], "is_dome": True, "heavy_storm": False, "elevation_m": elev_m,
            "smooth_wind_drag": 0.85, "weather_source": "dome_fixed",
        }

    lat_r, lon_r = round(float(lat), 2), round(float(lon), 2)
    shelter_mult = get_stadium_shelter_mult(lat_r, lon_r, home_code=home_code)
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
    now_ts = datetime.now(timezone.utc).timestamp()
    cached = HOURLY_WEATHER_CACHE.get(ck)
    if (not cached) or ((now_ts - cached.get("ts", 0.0)) >= WEATHER_CACHE_TTL_SEC):
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat_r}&longitude={lon_r}"
            f"&hourly=temperature_2m,wind_speed_10m,wind_gusts_10m,surface_pressure,precipitation,rain,snowfall,weather_code"
            f"&current=temperature_2m,wind_speed_10m,wind_gusts_10m,surface_pressure,precipitation,rain,snowfall,weather_code"
            f"&forecast_days=16&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=GMT"
        )
        try:
            resp = requests.get(url, headers=HEADERS, timeout=10)
            if resp.status_code == 200:
                HOURLY_WEATHER_CACHE[ck] = {"ts": now_ts, "data": resp.json()}
            elif not cached:
                HOURLY_WEATHER_CACHE[ck] = {"ts": now_ts, "data": {}}
        except Exception:
            if not cached:
                HOURLY_WEATHER_CACHE[ck] = {"ts": now_ts, "data": {}}

    data = (HOURLY_WEATHER_CACHE.get(ck) or {}).get("data") or {}
    hr = data.get("hourly") or {}
    times = hr.get("time") or []
    idx = times.index(target_hour) if (target_hour and target_hour in times) else -1

    if idx >= 0:
        # Weighted 3-hour game window (kickoff, +1h, +2h) prevents single-hour gust spikes
        win_pairs = [(i, wt) for i, wt in ((idx, 0.40), (idx + 1, 0.35), (idx + 2, 0.25)) if 0 <= i < len(times)]
        w_sum = sum(wt for _, wt in win_pairs)

        def _wavg(arr_key, default_val):
            arr = hr.get(arr_key) or []
            tot = 0.0
            for i, wt in win_pairs:
                v = arr[i] if i < len(arr) and arr[i] is not None else default_val
                tot += wt * float(v)
            return tot / w_sum

        t_f = _wavg("temperature_2m", 54.0)
        w_m = _wavg("wind_speed_10m", 6.5)
        g_m = _wavg("wind_gusts_10m", w_m)
        p_h = _wavg("surface_pressure", std_p)
        pr = _wavg("precipitation", 0.0)
        rn = _wavg("rain", 0.0)
        sn = _wavg("snowfall", 0.0)

        wc_arr = hr.get("weather_code") or []
        win_codes = [int(wc_arr[i] or 0) for i, _ in win_pairs if i < len(wc_arr)]
        wc = next((c for c in win_codes if c in HEAVY_STORM_WMO), None)
        if wc is None:
            wc = next((c for c in win_codes if c in SNOW_WMO_CODES), None)
        if wc is None:
            wc = next((c for c in win_codes if c in MOD_STORM_WMO), None)
        if wc is None:
            wc = next((c for c in win_codes if c in RAIN_WMO_CODES), win_codes[0] if win_codes else 0)
        src_tag = f"open_meteo_3h_window_{target_hour}"
    else:
        cur = data.get("current") or {}
        t_f = float(cur.get("temperature_2m") if cur.get("temperature_2m") is not None else 54.0)
        w_m = float(cur.get("wind_speed_10m") if cur.get("wind_speed_10m") is not None else 6.5)
        g_m = float(cur.get("wind_gusts_10m") if cur.get("wind_gusts_10m") is not None else w_m)
        p_h = float(cur.get("surface_pressure") if cur.get("surface_pressure") is not None else std_p)
        pr = float(cur.get("precipitation") or 0.0)
        rn = float(cur.get("rain") or 0.0)
        sn = float(cur.get("snowfall") or 0.0)
        wc = int(cur.get("weather_code") or 0)
        src_tag = "open_meteo_current_fallback"

    # Guard against sea-level MSL pressure leaks at high-altitude outdoor venues (>=250m)
    if float(elev_m or 0.0) >= 250.0 and (abs(p_h - 1013.25) < 0.15 or p_h > (std_p + 60.0)):
        p_h = std_p

    eff_w = compute_effective_wind(w_m, g_m, shelter_mult=shelter_mult)
    return {
        "temperature_f": round(t_f, 1),
        "wind_mph": round(w_m, 1),
        "wind_gusts_mph": round(g_m, 1),
        "eff_wind_mph": eff_w,
        "shelter_mult": shelter_mult,
        "pressure_hpa": round(p_h, 2),
        "precipitation": round(pr, 2),
        "rain": round(rn, 2),
        "snowfall": round(sn, 2),
        "weather_code": wc,
        "weather_badges": derive_weather_badges(t_f, w_m, g_m, rn, sn, pr, wc, is_dome=False, shelter_mult=shelter_mult),
        "is_dome": False,
        "heavy_storm": is_heavy_storm_env(pr, sn, wc),
        "elevation_m": elev_m,
        "smooth_wind_drag": smooth_wind_drag(False, w_m, g_m, pr, shelter_mult=shelter_mult, w_code=wc, snow=sn),
        "weather_source": src_tag,
    }


def calc_m11_elevation(home_c, away_c, neutral=False, venue_elev_m=None, home_elev_m=None, away_elev_m=None):
    """
    10-Zone Elevation Physics (v250.14):
      - Campus games (neutral=False): identical away climb/descent into home stadium.
      - Neutral-site games (neutral=True): NEVER zeroes out altitude!
        * Spread (psi_elev): symmetric Net Climb Differential (away_climb - home_climb), so a mountain
          team vs. sea-level team in a neutral bowl keeps full altitude spread edge regardless of home/away
          designation, while two sea-level teams at altitude only price their true campus difference.
        * Total / 4Q Stamina Drag (tot_drag): driven by max(away_climb, home_climb) so both teams feel
          thin-air 4Q oxygen drag at elevated neutral bowls (e.g., Sun Bowl 3,901 ft, New Mexico Bowl 5,098 ft).
    """
    h_home_m = float(home_elev_m) if home_elev_m is not None else float(HIGH_ALT_VENUES_M.get(map_code(home_c), 180))
    h_away_m = float(away_elev_m) if away_elev_m is not None else float(HIGH_ALT_VENUES_M.get(map_code(away_c), 180))
    if venue_elev_m is not None:
        h_venue_m = float(venue_elev_m)
    else:
        h_venue_m = float(HIGH_ALT_VENUES_M.get(map_code(home_c), 180)) if not neutral else 180.0

    vft = h_venue_m * 3.28084
    zones = [
        (100, 0.0, 0.0), (200, 0.0, 0.0), (300, 0.0, 0.0), (500, 0.0, 0.0), (1000, 0.0, 0.0),
        (1500, -0.35, -0.10), (2200, -0.65, -0.20), (3400, -1.10, -0.35),
        (5500, -1.75, -0.55), (99999, -2.60, -0.80),
    ]

    def _lookup_zone(abs_ft):
        for idx, (mf, a, d) in enumerate(zones, 1):
            if abs_ft <= mf:
                return idx, a, d
        return 10, -2.60, -0.80

    away_dft = (h_venue_m - h_away_m) * 3.28084
    home_dft = (h_venue_m - h_home_m) * 3.28084 if neutral else 0.0

    if not neutral:
        dft = away_dft
        zi, ap, dp = _lookup_zone(abs(dft))
        asc = dft >= 0
        psi_elev = ap if asc else dp
        td = -1.80 if (asc and vft >= 6000) else (-0.90 if (asc and zi >= 7 and vft >= 4500) else 0.0)
        q1 = f"Z{zi} {'ASCENT' if asc else 'DESCENT'} ({int(round(dft)):+d}ft): {'2H Road Hypoxia Fade' if asc else '1Q Road Oxygen Burst'}" if zi >= 6 else ""
        return {
            "zone": zi, "spread_zone": zi, "delta_ft": round(dft),
            "away_delta_ft": round(away_dft), "home_delta_ft": 0,
            "both_climbing": False, "psi_elev": round(psi_elev, 2),
            "tot_drag": round(td, 2), "q1_signal": q1,
        }

    # Neutral-site symmetric physics
    away_climb = max(0.0, away_dft)
    home_climb = max(0.0, home_dft)
    max_climb = max(away_climb, home_climb)
    both_climbing = bool(away_climb >= 1300.0 and home_climb >= 1300.0)

    if max_climb > 0.0:
        spread_dft = away_climb - home_climb
        sp_zi, sp_ap, _ = _lookup_zone(abs(spread_dft))
        # Negative psi_elev favors HOME (away climbs more); positive favors AWAY (home climbs more)
        psi_elev = sp_ap if spread_dft >= 0.0 else -sp_ap
    else:
        spread_dft = away_dft - home_dft
        sp_zi, _, sp_dp = _lookup_zone(abs(spread_dft))
        psi_elev = sp_dp if spread_dft <= 0.0 else -sp_dp

    climb_zi, _, _ = _lookup_zone(max_climb) if max_climb > 0.0 else (sp_zi, 0.0, 0.0)
    td = 0.0
    if max_climb >= 1000.0 and vft >= 6000.0:
        td = -2.20 if both_climbing else -1.80
    elif climb_zi >= 7 and vft >= 3500.0:
        td = -1.25 if both_climbing else -0.90

    if both_climbing and climb_zi >= 7:
        q1 = f"Z{climb_zi} DUAL ASCENT (Away {int(round(away_dft)):+d}ft / Home {int(round(home_dft)):+d}ft): 4Q Thin-Air Stamina Drag"
    elif sp_zi >= 6:
        asc_net = spread_dft >= 0.0
        q1 = f"Z{sp_zi} NEUTRAL {'ASCENT' if asc_net else 'HOME ASCENT'} (Net {int(round(spread_dft)):+d}ft): 2H Hypoxia Edge"
    else:
        q1 = ""

    return {
        "zone": climb_zi if max_climb > 0.0 else sp_zi,
        "spread_zone": sp_zi,
        "delta_ft": round(spread_dft),
        "away_delta_ft": round(away_dft),
        "home_delta_ft": round(home_dft),
        "both_climbing": both_climbing,
        "psi_elev": round(psi_elev, 2),
        "tot_drag": round(td, 2),
        "q1_signal": q1,
    }


# ==============================================================================
# 2. NFL v250.3 STATE BUILDER (UNITS + T3 TOTALS + QB 1-100 & INVERSE RANK + 1H/2H M12 + REAL HAVOC M13)
# ==============================================================================
def build_live_nfl_v250_state(season=2026, max_week=None, roster_overrides=None):
    gr = requests.get("https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv", headers=HEADERS, timeout=25)
    gr.raise_for_status()
    completed_games, upcoming_rest = [], {}
    for r in csv.DictReader(io.StringIO(gr.text)):
        gt = (r.get("game_type") or "REG").upper()
        if int(round(fval(r, "season", default=0) or 0)) != season or gt not in ("REG", "WC", "DIV", "CON", "SB", "POST"):
            continue
        wk = int(round(fval(r, "week", default=0) or 0))
        hc, ac = map_code(r.get("home_team")), map_code(r.get("away_team"))
        hr, ar = int(round(fval(r, "home_rest", default=7) or 7)), int(round(fval(r, "away_rest", default=7) or 7))
        hs, as_ = fval(r, "home_score"), fval(r, "away_score")
        if hs is None or as_ is None:
            upcoming_rest.setdefault((ac, hc), {
                "home_rest": hr, "away_rest": ar, "rest_diff": hr - ar, "week": wk,
                "short_week_flag": 1 if (ar <= 5 or hr <= 5) else 0,
                "home_qb": (r.get("home_qb_name") or "").strip(), "away_qb": (r.get("away_qb_name") or "").strip(),
            })
            continue
        if max_week is not None and wk > max_week:
            continue
        completed_games.append({
            "wk": wk, "h": hc, "a": ac, "hp": float(hs), "ap": float(as_),
            "neu": (r.get("location") or "").strip().lower() == "neutral",
        })

    eff_max_wk = max((g["wk"] for g in completed_games), default=1)
    next_wk = eff_max_wk + 1

    # Accept current active week (eff_max_wk, for SNF/MNF after early games finish) AND next_wk
    ov_nfl = {}
    if isinstance(roster_overrides, dict):
        ov_wk = roster_overrides.get("week")
        if ov_wk is None or int(ov_wk) in (eff_max_wk, next_wk):
            ov_nfl = roster_overrides.get("NFL", {})

    pos_by_id, pos_by_name, qb_agg, team_passers, latest_starter, qb_recent_weeks = {}, {}, {}, {}, {}, {}
    kicker_logs, team_kicker_weeks, latest_kicker = {}, {}, {}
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
                    sacks = fval(r, "sacks_suffered", "sacks", default=0.0)
                    ints = fval(r, "passing_interceptions", "interceptions", default=0.0)
                    db = att + sacks + 0.65 * fval(r, "carries", default=0.0)
                    if not disp or not t or db < 1.0:
                        continue
                    k = norm_name(disp)
                    q = qb_agg.setdefault(k, {"name": disp, "db": 0.0, "epa": 0.0, "att": 0.0, "sacks": 0.0, "ints": 0.0})
                    q["db"] += yw * db
                    q["att"] += yw * att
                    q["sacks"] += yw * sacks
                    q["ints"] += yw * ints
                    q["epa"] += yw * (fval(r, "passing_epa", default=0.0) + fval(r, "rushing_epa", default=0.0))
                    if yr == season:
                        team_passers.setdefault(t, []).append((wk, k, db))
                        if db >= 10:
                            qb_recent_weeks.setdefault(k, set()).add(wk)
                        cur = latest_starter.get(t)
                        if db >= 10 and (not cur or wk > cur[0] or (wk == cur[0] and db > cur[1])):
                            latest_starter[t] = (wk, db, k)
                # Track NFL Kicker kicking points per game (3*FG + 1*PAT) for P3 Net-Replacement
                fg_att = fval(r, "fg_att", default=0.0)
                pat_att = fval(r, "pat_att", default=0.0)
                if pos == "K" or (fg_att + pat_att) >= 1.0:
                    fg_m = fval(r, "fg_made", default=0.0)
                    pat_m = fval(r, "pat_made", default=0.0)
                    k_pts = 3.0 * fg_m + 1.0 * pat_m
                    k_disp = (r.get("player_display_name") or pnm).strip()
                    kt = map_code(r.get("team") or r.get("recent_team"))
                    if k_disp and (fg_att + pat_att) >= 1.0:
                        kk = norm_name(k_disp)
                        kicker_logs.setdefault(kk, {"name": k_disp, "games": []})["games"].append((yr, wk, k_pts, fg_m, fg_att, pat_m, pat_att))
                        if yr == season and kt:
                            team_kicker_weeks.setdefault(kt, []).append((wk, kk, k_pts, fg_att + pat_att))
                            ck = latest_kicker.get(kt)
                            if not ck or wk > ck[0] or (wk == ck[0] and (fg_att + pat_att) > ck[1]):
                                latest_kicker[kt] = (wk, fg_att + pat_att, kk)
        except Exception:
            pass

    qb_pts, qb_100, qb_rank_map = {}, {}, {}
    qual_qbs = []
    for k, d in qb_agg.items():
        ep = -0.19 + 0.06 * min(1.0, d["db"] / 60.0)
        shrunk_epa = (d["epa"] + 180.0 * ep) / (d["db"] + 180.0)
        pts = round(clamp((shrunk_epa + 0.22) * 26.0, 0.0, 9.5), 2)
        qb_pts[k] = pts
        qb_100[k] = round(clamp(12.0 + pts * 9.0, 1.0, 99.9), 1)
        if d["db"] >= 25.0:
            qual_qbs.append((pts, k))

    # Inverse QB rank: #1 = highest rated, #N = lowest rated across qualifying NFL QBs
    qual_qbs.sort(key=lambda x: x[0], reverse=True)
    nfl_qb_pool_size = len(qual_qbs)
    for rk_i, (_, qk) in enumerate(qual_qbs, 1):
        qb_rank_map[qk] = rk_i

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
        s_rk = qb_rank_map.get(sk, nfl_qb_pool_size or 32)
        qd = qb_agg.get(sk, {})
        att_s = max(1.0, qd.get("att", 0.0) + qd.get("sacks", 0.0))
        qb_team_wks = sorted({wk for wk, _, db in plist if db >= 10})
        team_qb_info[t] = {
            "starter": sname, "starter_key": sk, "starter_100": s_100, "starter_rank": s_rk, "pool_size": nfl_qb_pool_size,
            "starter_pts": s_pts, "baseline_pts": base_pts,
            "last3_team_weeks": qb_team_wks[-3:],
            "int_rate": round(qd.get("ints", 0.0) / max(1.0, qd.get("att", 1.0)), 4),
            "sack_rate": round(qd.get("sacks", 0.0) / att_s, 4),
            "qb_delta_pts": round(clamp(s_pts - base_pts, -4.5, 2.5), 2), "source": src,
        }

    kicker_p3_map = {}
    for kk, kd in kicker_logs.items():
        gs = sorted(kd["games"], key=lambda x: (x[0], x[1]))
        last3 = gs[-3:]
        if last3:
            kicker_p3_map[kk] = {
                "name": kd["name"],
                "p3": round(sum(x[2] for x in last3) / len(last3), 2),
                "games_count": len(gs),
                "recent_weeks": sorted({x[1] for x in gs if x[0] == season}),
            }

    team_kicker_info = {}
    for t in set(list(team_kicker_weeks.keys()) + list(ov_nfl.keys())):
        tw_list = team_kicker_weeks.get(t) or []
        team_wks = sorted({x[0] for x in tw_list})
        last3_wks = set(team_wks[-3:])
        lk = latest_kicker.get(t)
        base_k_key = lk[2] if lk else ""
        base_k_rec = kicker_p3_map.get(base_k_key) or {}
        base_k_name = base_k_rec.get("name", "Starter K")
        base_k_p3 = float(base_k_rec.get("p3", NFL_KICKER_STARTER_BASE_P3))

        # Check manual roster_overrides.json for NFL kicker override (out/replacement/returning)
        ov_e = ov_nfl.get(t) if isinstance(ov_nfl.get(t), dict) else {}
        ov_k_delta = 0.0
        ov_k_tot_delta = 0.0
        ov_k_note = ""
        ov_backup_flag = False
        if ov_e.get("kicker_out") or ov_e.get("kicker_returning") or ov_e.get("kicker"):
            if ov_e.get("kicker_returning"):
                ret_nm = str(ov_e["kicker_returning"])
                ret_rec = kicker_p3_map.get(norm_name(ret_nm)) or {}
                p3_ret = float(ov_e.get("kicker_p3_ret") or ret_rec.get("p3") or NFL_KICKER_STARTER_BASE_P3)
                p3_cur = float(ov_e.get("kicker_p3_repl") or base_k_p3)
                already_back = bool(last3_wks and (set(ret_rec.get("recent_weeks") or []) & set(team_wks[-2:])))
                kd_res = calc_kicker_net_replacement_delta(p3_cur, p3_ret, is_return=True, already_baked=already_back)
                ov_k_delta = kd_res["spread_delta"]
                ov_k_tot_delta = kd_res["total_delta"]
                ov_k_note = f"{ret_nm} RET 0.618x ({p3_cur:.1f}->{p3_ret:.1f}: {ov_k_delta:+.2f})"
            else:
                out_nm = str(ov_e.get("kicker_out") or base_k_name)
                repl_nm = str(ov_e.get("kicker") or ov_e.get("kicker_repl") or "Backup K")
                out_rec = kicker_p3_map.get(norm_name(out_nm)) or base_k_rec
                repl_rec = kicker_p3_map.get(norm_name(repl_nm)) or {}
                p3_out = float(ov_e.get("kicker_p3_out") or out_rec.get("p3") or base_k_p3)
                p3_repl = float(ov_e.get("kicker_p3_repl") or repl_rec.get("p3") or NFL_KICKER_REPL_BASE_P3)
                already_baked = bool(last3_wks and out_rec.get("recent_weeks") and len(set(out_rec["recent_weeks"]) & last3_wks) == 0)
                kd_res = calc_kicker_net_replacement_delta(p3_out, p3_repl, is_return=False, already_baked=already_baked)
                ov_k_delta = kd_res["spread_delta"]
                ov_k_tot_delta = kd_res["total_delta"]
                ov_backup_flag = (ov_k_delta < 0.0)
                ov_k_note = f"{out_nm} OUT -> {repl_nm} ({p3_out:.1f}->{p3_repl:.1f}: {ov_k_delta:+.2f})"

        team_kicker_info[t] = {
            "starter": base_k_name,
            "starter_key": base_k_key,
            "p3": base_k_p3,
            "last3_team_weeks": sorted(last3_wks),
            "override_delta": ov_k_delta,
            "override_tot_delta": ov_k_tot_delta,
            "override_note": ov_k_note,
            "override_backup": ov_backup_flag,
        }

    pbp_u = {}
    havoc_raw = {}
    st_epa_raw = {}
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
                if pt in ("field_goal", "extra_point", "punt", "kickoff"):
                    ot_st, dt_st = map_code(r.get("posteam")), map_code(r.get("defteam"))
                    epa_st = fval(r, "epa")
                    if ot_st and dt_st and epa_st is not None:
                        ec = clamp(epa_st, -3.5, 3.5)
                        st_epa_raw.setdefault((wk, ot_st), []).append(ec)
                        st_epa_raw.setdefault((wk, dt_st), []).append(-ec)
                    continue
                if pt not in ("pass", "run"):
                    continue
                ot, dt = map_code(r.get("posteam")), map_code(r.get("defteam"))
                epa = fval(r, "epa")
                if not ot or not dt or epa is None:
                    continue

                u = pbp_u.setdefault((wk, ot, dt), {
                    "all_plays": 0, "ng_plays": 0, "succ": 0, "db": 0, "pres": 0,
                    "wrout_n": 0, "wrout_epa": 0.0, "midte_n": 0, "midte_epa": 0.0, "rbchk_n": 0, "rbchk_epa": 0.0,
                    "rush_n": 0, "rush_epa": 0.0, "stuffed": 0,
                    "h1_to": 0.0, "q3_to": 0.0, "q4_to": 0.0,
                })
                u["all_plays"] += 1

                # Real Defensive Havoc tracking (Sacks + TFLs + INTs + Forced Fumbles + PBUs)
                hv = havoc_raw.setdefault(dt, {"plays": 0, "events": 0.0})
                hv["plays"] += 1
                is_int = int(fval(r, "interception", default=0) or 0)
                is_fl = int(fval(r, "fumble_lost", default=0) or 0)
                is_ff = int(fval(r, "fumble_forced", default=0) or 0)
                is_sk = int(fval(r, "sack", default=0) or 0)
                is_tfl = int(fval(r, "tackled_for_loss", default=0) or 0)
                is_pbu = 1 if (r.get("pass_defense_1_player_id") or "").strip() else 0
                if is_int or is_ff or is_sk or is_tfl or is_pbu:
                    hv["events"] += 1.0

                # True M12 Full-Game Turnover Matrix: 1st Half (Q1+Q2) + 2nd Half Closer (Q3 + Q4)
                qtr, wp_v = int(fval(r, "qtr", default=0) or 0), fval(r, "wp", default=0.5)
                is_to = is_int or is_fl
                if is_to and qtr >= 1:
                    ep_m = clamp(abs(epa), 1.5, 7.0)
                    if qtr <= 2:
                        u["h1_to"] += ep_m
                    elif qtr == 3:
                        u["q3_to"] += ep_m
                    else:
                        u["q4_to"] += ep_m

                if qtr >= 4 and (wp_v < 0.05 or wp_v > 0.95):
                    continue
                epa_c = clamp(epa, -4.5, 4.5)
                u["ng_plays"] += 1
                if epa > 0: u["succ"] += 1

                if pt == "pass":
                    u["db"] += 1
                    qh = int(fval(r, "qb_hit", default=0) or 0)
                    if is_sk or qh: u["pres"] += 1
                    if not is_sk:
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
                    if fval(r, "yards_gained", default=1.0) <= 0 or is_tfl:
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
                "wk": g["wk"], "opp": opp, "w": w, "pf": pfe, "pa": pae,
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
                "h1_net": o["h1_to"] - m["h1_to"],
                "q3_net": o["q3_to"] - m["q3_to"], "q4_net": o["q4_to"] - m["q4_to"],
            })

    tms = sorted(logs.keys())
    lg_ppg = (sum(all_pts) / len(all_pts)) if all_pts else 22.8
    lg_tot = round(lg_ppg * 2.0, 2)
    avg_hv = sum(v["events"] / max(1, v["plays"]) for v in havoc_raw.values()) / max(1, len(havoc_raw))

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
        shrink_to = gp / (gp + 8.0)
        h1_to = (sum(g["h1_net"] for g in gl) / gp) * shrink_to
        h2_cl = (0.382 * (sum(g["q3_net"] for g in gl) / gp) + 0.618 * (sum(g["q4_net"] for g in gl) / gp)) * shrink_to
        m12_full = (0.382 * h1_to) + (0.618 * h2_cl)
        hv_rec = havoc_raw.get(t, {"plays": 1, "events": 0.0})
        hv_rate = hv_rec["events"] / max(1, hv_rec["plays"])
        hv_ratio = round(clamp(hv_rate / max(0.05, avg_hv), 0.70, 1.35), 3)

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
            "h1_to_epa": round(h1_to, 3),
            "h2_epa_shrunk": round(h2_cl, 3),
            "m12_full_to_epa": round(m12_full, 3),
            "closer_100": rating_to_100(h2_cl, scale=1.4),
            "def_havoc_rate": round(hv_rate, 4),
            "havoc_ratio": hv_ratio,
            "st_epa_pg": round(
                (sum((0.92 ** max(0, eff_max_wk - g["wk"])) * sum(st_epa_raw.get((g["wk"], t), [])) for g in gl) / (ws + 4.0)),
                3,
            ),
            "kicker": team_kicker_info.get(t, {"starter": "Starter K", "starter_key": "", "p3": NFL_KICKER_STARTER_BASE_P3, "last3_team_weeks": [], "override_delta": 0.0, "override_tot_delta": 0.0, "override_note": "", "override_backup": False}),
            "qb": team_qb_info.get(t, {"starter": "Unknown", "starter_100": 50.0, "starter_rank": 16, "pool_size": nfl_qb_pool_size, "qb_delta_pts": 0.0, "source": "fallback"}),
        })
        teams_out[t] = rec

    return {
        "season": season, "max_week": eff_max_wk, "lg_tot": lg_tot,
        "lg_sh": lg_sh, "teams": teams_out, "upcoming_rest": upcoming_rest,
        "kicker_p3_map": kicker_p3_map,
        "qb_pts": qb_pts, "qb_100": qb_100, "qb_rank_map": qb_rank_map,
        "qb_recent_weeks": {k: sorted(v) for k, v in qb_recent_weeks.items()},
    }


def evaluate_nfl_game_v250(nfl_state, away_code, home_code, vegas_home_sp, vegas_tot, wx_payload,
                           rest_diff=None, neutral=False, active_qb_diff=None,
                           espn_home_qb_delta=0.0, espn_away_qb_delta=0.0,
                           espn_home_k_info=None, espn_away_k_info=None,
                           espn_home_txn_info=None, espn_away_txn_info=None):
    """Evaluates an NFL game using the 322-game validated v250.3 Position-Unit + 1H/2H M12 + T3 Totals core."""
    ac, hc = map_code(away_code), map_code(home_code)
    teams = nfl_state["teams"]
    if ac not in teams or hc not in teams:
        return None
    au, hu = teams[ac], teams[hc]
    lg_sh, lg_tot = nfl_state["lg_sh"], nfl_state["lg_tot"]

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

    lin_pass_trench = (-56.0 * hu["p_pass"] * 1.35 * (hu["o_pres"] + au["d_pres"])) - (-56.0 * au["p_pass"] * 1.35 * (au["o_pres"] + hu["d_pres"]))

    rest_info = nfl_state["upcoming_rest"].get((ac, hc)) or {}
    if rest_diff is None:
        rest_diff = rest_info.get("rest_diff", 0)
    rest_home_pts = clamp(float(rest_diff) * 0.28, -1.5, 1.5)

    is_dome = bool(wx_payload.get("is_dome", False))
    sh_raw = wx_payload.get("shelter_mult")
    sh_mult = float(sh_raw) if sh_raw is not None else PARTIAL_ROOF_SHELTER.get(hc, 1.0)
    eff_w = float(
        wx_payload.get(
            "eff_wind_mph",
            compute_effective_wind(wx_payload.get("wind_mph", 0.0), wx_payload.get("wind_gusts_mph", 0.0), shelter_mult=sh_mult),
        ) or 0.0
    )
    w_comp_away = 0.0
    if (not is_dome) and eff_w >= 9.0 and abs(vegas_home_sp) >= 3.0:
        w_comp_away = (1.0 if vegas_home_sp < 0 else -1.0) * clamp((eff_w - 8.0) * 0.15, 0.0, 1.5)

    qb_pts_map = nfl_state.get("qb_pts") or {}
    qb_wks_map = nfl_state.get("qb_recent_weeks") or {}
    home_txn_notes, away_txn_notes = [], []

    def _resolve_nfl_qb(tu, espn_qb_d, espn_inj, txn_info, notes_out):
        q_meta = tu.get("qb") or {}
        base_v = float(q_meta.get("qb_delta_pts", 0.0) or 0.0)
        base_pts = float(q_meta.get("baseline_pts", q_meta.get("starter_pts", 2.0)) or 2.0)
        base_starter = str(q_meta.get("starter") or "Unknown")
        base_key = norm_name(base_starter)
        last3_q_wks = q_meta.get("last3_team_weeks") or []
        tx = txn_info if isinstance(txn_info, dict) else {}
        ek = espn_inj if isinstance(espn_inj, dict) else {}

        # Priority 1: Manual roster_overrides.json always wins
        if q_meta.get("source") == "override":
            return base_v, base_starter

        # Check incoming QB from depth chart / 7-day transaction wire (trades, benchings, IR activations, signings)
        repl_qb = str(ek.get("qb_repl_name") or tx.get("qb_active") or "").strip()
        repl_key = norm_name(repl_qb)
        is_qb_ret = bool(tx.get("qb_is_return", False))
        espn_d = float(espn_qb_d or 0.0)

        # Guard against non-starter QB2/QB3 scratches (e.g., emergency QB3 Carson Wentz OUT while QB1 Kirk Cousins is healthy!)
        qb_outs_list = ek.get("qb_outs") or []
        if espn_d <= -2.0 and qb_outs_list and base_key and base_key != "unknown":
            d1_key = norm_name(tx.get("qb_depth1") or "")
            starter_keys = {k for k in (base_key, d1_key) if k}
            out_keys = {norm_name(item[0]) for item in qb_outs_list if item and item[0]}
            if out_keys and not (out_keys & starter_keys):
                notes_out.append(f"QB3/Bak OUT ignored ({', '.join(item[0] for item in qb_outs_list[:2])}; {base_starter} active)")
                espn_d = 0.0

        # Priority 2: Active injury scratch enriched with actual incoming replacement QB (including 0-start rookies at 0.80 floor!)
        if espn_d <= -2.0:
            is_doubtful = (espn_d > -3.0)
            if not repl_qb or repl_key == base_key:
                for cand_q in (tx.get("qb_active"), tx.get("qb_depth1"), tx.get("qb_depth2")):
                    c_s = str(cand_q or "").strip()
                    if c_s and norm_name(c_s) != base_key:
                        repl_qb = c_s
                        repl_key = norm_name(c_s)
                        break
            if repl_qb and repl_key and repl_key != base_key:
                qd = calc_qb_transaction_delta(base_pts, repl_qb, qb_pts_map, qb_wks_map, last3_q_wks, is_return=is_qb_ret)
                eff_d = round(qd["qb_delta_pts"] * (K_INJ_RUST_MULT if is_doubtful else 1.0), 2)
                tag_flr = " [0-START 0.80]" if not qd["known"] else ""
                tag_ret = " [IR RET 0.618x]" if (is_qb_ret and eff_d > 0.0) else (" [DOUBTFUL 0.618x]" if is_doubtful else "")
                notes_out.append(f"QB IN: {base_starter} -> {repl_qb}{tag_flr}{tag_ret} ({eff_d:+.2f} raw)")
                return eff_d, repl_qb
            # Fallback when no replacement name posted yet: use unproven 0.80 floor for elite QBs if steeper than flat -3.75
            flr_d = round(clamp(0.80 - base_pts, -4.5, 0.0) * (K_INJ_RUST_MULT if is_doubtful else 1.0), 2)
            return min(base_v, espn_d, flr_d), base_starter

        # Priority 3: Non-injury depth-chart / transaction switch (healthy benching, trade, signing, IR activation)
        if repl_qb and repl_key and base_key and repl_key != base_key and (tx.get("qb_changed") or tx.get("qb_txn_note")):
            qd = calc_qb_transaction_delta(base_pts, repl_qb, qb_pts_map, qb_wks_map, last3_q_wks, is_return=is_qb_ret)
            if not qd["already_baked"] and abs(qd["qb_delta_pts"]) >= 0.15:
                eff_d = qd["qb_delta_pts"]
                tag_ret = " [IR RET 0.618x]" if (is_qb_ret and eff_d > 0.0) else ""
                tx_lbl = tx.get("qb_txn_note") or "Depth Chart #1"
                notes_out.append(f"QB TXN ({tx_lbl}): {base_starter} -> {repl_qb}{tag_ret} ({eff_d:+.2f} raw)")
                return eff_d, repl_qb
        return base_v, base_starter

    hq_d, home_active_qb = _resolve_nfl_qb(hu, espn_home_qb_delta, espn_home_k_info, espn_home_txn_info, home_txn_notes)
    aq_d, away_active_qb = _resolve_nfl_qb(au, espn_away_qb_delta, espn_away_k_info, espn_away_txn_info, away_txn_notes)
    qb_home_edge = (hq_d - aq_d) if active_qb_diff is None else float(active_qb_diff)

    # Record OL / Trench transaction notes & compute Matchup-Scaled Live OL Trench Injury Penalty
    for _tx_side, _notes_side in ((espn_home_txn_info, home_txn_notes), (espn_away_txn_info, away_txn_notes)):
        if isinstance(_tx_side, dict) and _tx_side.get("ol_txn_note"):
            _notes_side.append(str(_tx_side["ol_txn_note"]))

    def _calc_live_ol_trench_pen(espn_inj, txn_info, opp_u):
        ek = espn_inj if isinstance(espn_inj, dict) else {}
        tx = txn_info if isinstance(txn_info, dict) else {}
        ot_eff = float(ek.get("ot_out_eff", 0.0) or 0.0)
        iol_eff = float(ek.get("iol_out_eff", 0.0) or 0.0)
        # Fallback if only boolean lt_or_rb_pass_pro_out or OL txn out is set
        if ot_eff == 0.0 and (ek.get("lt_or_rb_pass_pro_out") or tx.get("ol_txn_out")):
            ot_eff = 1.0
        if ot_eff <= 0.0 and iol_eff <= 0.0:
            return 0.0, ""
        # Scale OL attrition by opposing pass rush pressure (opp d_pres > 0 = elite blitz/rush like Brian Flores!)
        opp_rush_mult = clamp(1.0 + 3.5 * float(opp_u.get("d_pres", 0.0) or 0.0), 0.85, 1.45)
        raw_pen = (0.75 * ot_eff + 0.45 * iol_eff) * opp_rush_mult
        pen = round(-min(2.25, raw_pen), 2)
        ol_names = list(ek.get("ol_out_names") or [])
        nm_s = ", ".join(ol_names[:3]) if ol_names else f"{ot_eff:.1f} OT / {iol_eff:.1f} iOL"
        return pen, f"OL Trench ({nm_s} vs {opp_rush_mult:.2f}x rush: {pen:+.2f})"

    home_ol_pen, home_ol_note = _calc_live_ol_trench_pen(espn_home_k_info, espn_home_txn_info, au)
    away_ol_pen, away_ol_note = _calc_live_ol_trench_pen(espn_away_k_info, espn_away_txn_info, hu)
    # Positive favors HOME (e.g. away DET loses both OTs -> away_ol_pen = -1.9 -> ol_trench_home_edge = +1.9 for MIN)
    ol_trench_home_edge = round(home_ol_pen - away_ol_pen, 2)
    ol_tot_drag = round(0.45 * (home_ol_pen + away_ol_pen), 2)

    # True M12 1H + 2H Turnover Differential Edge (positive favors Home)
    m12_home_edge = round(clamp((hu.get("m12_full_to_epa", 0.0) - au.get("m12_full_to_epa", 0.0)) * 0.35, -0.85, 0.85), 2)

    # Special Teams Net EPA Differential (punts, kickoffs, returns & season kicking — shrunk continuous)
    st_home_edge = round((float(hu.get("st_epa_pg", 0.0) or 0.0) - float(au.get("st_epa_pg", 0.0) or 0.0)) * 0.25, 2)

    # Uncapped Kicker P3 Net-Replacement & Inverse Delta (k_fib = 0.239084, zero hard cap!)
    k_p3_map = nfl_state.get("kicker_p3_map") or {}
    outdoor_wind_cold = (not is_dome) and (eff_w >= 10.0 or float(wx_payload.get("temperature_f", 58.0) or 58.0) <= 42.0)

    def _resolve_nfl_kicker(tu, espn_k, txn_info, notes_out):
        k_meta = tu.get("kicker") or {}
        # Priority 1: Manual roster_overrides.json always wins
        if abs(float(k_meta.get("override_delta", 0.0) or 0.0)) >= 0.01 or k_meta.get("override_note"):
            sp_d = float(k_meta.get("override_delta", 0.0) or 0.0)
            tot_d = round(sp_d * (1.15 if (outdoor_wind_cold and sp_d < 0.0) else 1.0), 2)
            return sp_d, tot_d, str(k_meta.get("override_note") or ""), bool(k_meta.get("override_backup", sp_d < 0.0))

        ek = espn_k if isinstance(espn_k, dict) else {}
        tx = txn_info if isinstance(txn_info, dict) else {}
        last3_team_wks = set(k_meta.get("last3_team_weeks") or [])
        st_key = k_meta.get("starter_key", "")
        base_k_name = str(k_meta.get("starter") or "Starter K")
        base_k_p3 = float(k_meta.get("p3") or NFL_KICKER_STARTER_BASE_P3)

        # Priority 2: ESPN Injury Wire (OUT / DOUBTFUL / IR / SUSPENDED) enriched with real incoming K name from depth/txn wire
        out_nm = str(ek.get("kicker_out_name") or "").strip()
        out_st = str(ek.get("kicker_out_status") or "").strip().lower()
        if out_nm and out_st in ("out", "doubtful", "injured reserve", "ir", "suspended"):
            out_key = norm_name(out_nm)
            out_rec = k_p3_map.get(out_key) or {}
            out_wks = set(out_rec.get("recent_weeks") or [])
            # Zero double-counting: if OUT kicker already missed team's last 3 games, delta = 0.00!
            if last3_team_wks and out_rec and len(out_wks & last3_team_wks) == 0:
                return 0.0, 0.0, f"{out_nm} OUT (0.00 baked in)", False
            if st_key and out_key != st_key and out_rec and len(out_wks & last3_team_wks) == 0:
                return 0.0, 0.0, "", False
            p3_out = float(out_rec.get("p3") or base_k_p3)
            # Resolve actual incoming replacement kicker (injury wire -> elevated/signed txn -> depth chart #1/#2)
            repl_nm = str(ek.get("kicker_repl_name") or "").strip()
            if not repl_nm or norm_name(repl_nm) == out_key:
                for cand in (tx.get("kicker_elevated"), tx.get("kicker_active"), tx.get("kicker_depth1"), tx.get("kicker_depth2")):
                    c_s = str(cand or "").strip()
                    if c_s and norm_name(c_s) != out_key:
                        repl_nm = c_s
                        break
            repl_rec = k_p3_map.get(norm_name(repl_nm)) if repl_nm else None
            p3_repl = float(repl_rec["p3"]) if repl_rec else NFL_KICKER_REPL_BASE_P3
            st_mult = K_INJ_RUST_MULT if out_st == "doubtful" else 1.0
            kd = calc_kicker_net_replacement_delta(p3_out, p3_repl, is_return=False, already_baked=False,
                                                   status_mult=st_mult, outdoor_wind_cold=outdoor_wind_cold)
            lbl_repl = repl_nm or "Backup K"
            note_s = f"{out_nm} ({out_st.upper()}) -> {lbl_repl} ({p3_out:.1f}->{p3_repl:.1f}: {kd['spread_delta']:+.2f} sp / {kd['total_delta']:+.2f} tot)"
            if tx.get("kicker_txn_note"):
                notes_out.append(f"K TXN: {note_s}")
            return kd["spread_delta"], kd["total_delta"], note_s, (kd["spread_delta"] < 0.0)

        # Priority 3 (NEW v250.13): Non-injury Depth-Chart / Transaction Kicker Swap (e.g., cut/waived/released + IR activation/signing!)
        act_k = str(tx.get("kicker_active") or tx.get("kicker_depth1") or "").strip()
        act_key = norm_name(act_k)
        if act_k and act_key and st_key and act_key != st_key and (tx.get("kicker_changed") or tx.get("kicker_txn_note")):
            act_rec = k_p3_map.get(act_key) or {}
            act_wks = set(act_rec.get("recent_weeks") or [])
            # Zero double-counting: if incoming kicker already kicked all 3 of the team's last 3 weeks, delta = 0.00!
            already_baked = bool(len(last3_team_wks) >= 3 and last3_team_wks.issubset(act_wks))
            p3_act = float(act_rec["p3"]) if act_rec else NFL_KICKER_REPL_BASE_P3
            is_k_ret = bool(tx.get("kicker_is_return", False))
            kd = calc_kicker_net_replacement_delta(base_k_p3, p3_act, is_return=is_k_ret, already_baked=already_baked,
                                                   status_mult=1.0, outdoor_wind_cold=outdoor_wind_cold)
            if abs(kd["spread_delta"]) >= 0.05 or abs(kd["total_delta"]) >= 0.05:
                tx_lbl = tx.get("kicker_txn_note") or "Depth Chart #1"
                rust_tag = " [0.618x RET]" if (is_k_ret and kd["dp"] > 0.0) else (" [IR ACT]" if is_k_ret else "")
                note_s = f"{base_k_name} -> {act_k}{rust_tag} ({base_k_p3:.1f}->{p3_act:.1f}: {kd['spread_delta']:+.2f} sp / {kd['total_delta']:+.2f} tot)"
                notes_out.append(f"K TXN ({tx_lbl}): {note_s}")
                return kd["spread_delta"], kd["total_delta"], note_s, (kd["spread_delta"] < 0.0)
        return 0.0, 0.0, "", False

    hk_sp, hk_tot, hk_note, hk_bak = _resolve_nfl_kicker(hu, espn_home_k_info, espn_home_txn_info, home_txn_notes)
    ak_sp, ak_tot, ak_note, ak_bak = _resolve_nfl_kicker(au, espn_away_k_info, espn_away_txn_info, away_txn_notes)
    # Positive kicker_home_edge favors HOME (e.g. away kicker out -> -(-1.5) = +1.5 for home)
    kicker_home_edge = round(hk_sp - ak_sp, 2)
    kicker_tot_delta = round(hk_tot + ak_tot, 2)

    # Core edge capped at ±6.0; uncapped kicker_home_edge added cleanly on top so kicker swings are never clipped!
    core_home_edge = clamp(style_home_edge + rest_home_pts - w_comp_away + 0.20 * lin_pass_trench + 0.50 * qb_home_edge + ol_trench_home_edge + m12_home_edge + st_home_edge, -6.0, 6.0)
    net_home_edge = round(core_home_edge + kicker_home_edge, 2)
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

    bt = lg_tot / 2.0
    sc_dev = (hu["adj_off_ppg"] - bt) + (au["adj_def_ppg"] - bt) + (au["adj_off_ppg"] - bt) + (hu["adj_def_ppg"] - bt)
    sr_dev = (hu["o_sr"] + au["d_sr"] + au["o_sr"] + hu["d_sr"]) * 85.0
    pace_adj = clamp((((hu["pace_pg"] + au["pace_pg"]) / 2.0) / 62.5 - 1.0) * lg_tot * 0.30, -3.5, 3.5)
    wx_drag = float(
        wx_payload.get(
            "smooth_wind_drag",
            smooth_wind_drag(
                is_dome,
                wx_payload.get("wind_mph", eff_w),
                wx_payload.get("wind_gusts_mph", eff_w),
                wx_payload.get("precipitation", 0.0),
                shelter_mult=sh_mult,
                w_code=wx_payload.get("weather_code", 0),
                snow=wx_payload.get("snowfall", 0.0),
            ),
        )
    )
    has_backup_qb = (hq_d <= -2.0) or (aq_d <= -2.0)
    if is_dome and has_backup_qb:
        wx_drag = 0.0
    qb_tot_drag = 0.75 * (min(0.0, hq_d) + min(0.0, aq_d)) + 0.30 * (max(0.0, hq_d) + max(0.0, aq_d))

    fair_tot = round(clamp(lg_tot + 0.35 * sc_dev + 0.35 * sr_dev + pace_adj + wx_drag + qb_tot_drag + ol_tot_drag, 32.0, 65.0) + kicker_tot_delta, 1)
    tot_dir = "U" if fair_tot < vegas_tot else "O"
    tot_gap = round(abs(fair_tot - vegas_tot), 2)
    tot_prob = win_prob(tot_gap, K_NFL)
    tot_ev = ev_pct(tot_prob, -110)

    if wx_payload.get("heavy_storm_verified") is not None:
        heavy_storm = (not is_dome) and bool(wx_payload.get("heavy_storm", False))
    else:
        heavy_storm = (not is_dome) and (
            bool(wx_payload.get("heavy_storm", False))
            or is_heavy_storm_env(
                wx_payload.get("precipitation", 0.0),
                wx_payload.get("snowfall", 0.0),
                wx_payload.get("weather_code", 0),
            )
        )
    calm_over_hit = (not has_backup_qb) and (is_dome or (eff_w < 7.0 and not heavy_storm)) and (fair_tot >= vegas_tot + 2.0)
    wind_under_hit = (not is_dome) and (eff_w >= 9.0 or heavy_storm) and (fair_tot <= vegas_tot - 1.0)
    raw_tot_smash = (calm_over_hit or wind_under_hit or tot_ev >= SMASH_EV_CUTOFF)
    if tot_dir == "O" and heavy_storm:
        raw_tot_smash = False
    tot_tier = "DIVERGENCE" if tot_gap > DIV_CAP_TOTAL else ("SMASH" if raw_tot_smash else "TOO_CLOSE")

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
        "lg_tot": lg_tot, "smooth_wind_drag": wx_drag, "heavy_storm": heavy_storm,
        "wx_tag": "DOME" if is_dome else f"{int(round(wx_payload.get('temperature_f', 54)))}F/{eff_w:.0f}mph",
        "unit_breakdown": {
            "wr_te_rb_vs_sec_pts": round(h_sec - a_sec, 2),
            "run_trench_fit_pts": round(h_run - a_run, 2),
            "pass_trench_linear_pts": round(lin_pass_trench, 2),
            "rest_home_pts": round(rest_home_pts, 2),
            "wind_comp_pts": round(-w_comp_away, 2),
            "qb_home_edge": round(qb_home_edge, 2),
            "ol_trench_home_edge": ol_trench_home_edge,
            "ol_tot_drag": ol_tot_drag,
            "home_ol_note": home_ol_note, "away_ol_note": away_ol_note,
            "m12_turnover_pts": m12_home_edge,
            "st_home_edge": st_home_edge,
            "kicker_home_edge": kicker_home_edge,
            "kicker_tot_delta": kicker_tot_delta,
            "home_kicker_delta": hk_sp, "away_kicker_delta": ak_sp,
            "home_kicker_tot_delta": hk_tot, "away_kicker_tot_delta": ak_tot,
            "home_kicker_note": hk_note, "away_kicker_note": ak_note,
            "home_backup_kicker": hk_bak, "away_backup_kicker": ak_bak,
            "home_active_qb": home_active_qb, "away_active_qb": away_active_qb,
            "home_txn_notes": home_txn_notes, "away_txn_notes": away_txn_notes,
            "home_txn_alert": bool(home_txn_notes), "away_txn_alert": bool(away_txn_notes),
            "net_home_edge": net_home_edge,
            "calm_over_trigger": calm_over_hit,
            "wind_under_trigger": wind_under_hit,
            "heavy_storm_guard": heavy_storm,
            "backup_qb_guard": has_backup_qb,
        },
    }


# ==============================================================================
# 3. NCAA v250.3 QB RATING & INVERSE RANK ENGINE ($0 SPORTSDATAVERSE PLAYER BOX)
# ==============================================================================
def _build_ncaa_qb_ratings(season=2026, fbs_names=None, fbs_codes=None):
    """
    Pulls 2026 FBS QB game logs from SportsDataverse espn_cfb_player_box ($0, zero API key).
    Computes continuous 1-100 QB Rating AND Inverse Rank (#1 = best, #N = worst) across all
    qualifying FBS QBs, plus INT rate, sack rate, and QB pressure/turnover vulnerability.
    """
    txt = _download_sdv_release_csv(
        "espn_cfb_player_box", season,
        [f"player_box_{season}.csv", f"player_box_{season}.csv.gz", f"espn_cfb_player_box_{season}.csv", f"espn_cfb_player_box_{season}.csv.gz"],
        timeout=35,
    )
    if not txt:
        return {}, {}, {}

    qb_agg = {}
    team_latest_qb = {}  # team_key -> (date_or_gid, att, qb_key)
    player_owner_map = {}  # norm_player_name -> set(team_codes) across ALL positions for zero-bleed bowl verification

    for rr in csv.DictReader(io.StringIO(txt)):
        nr = {re.sub(r"[^a-z0-9]", "", (k or "").lower()): v for k, v in rr.items() if k}
        cat = (nr.get("category") or nr.get("statcategory") or "").strip().lower()
        pos = (nr.get("athletepositionabbreviation") or nr.get("position") or "").strip().upper()
        pname = (nr.get("athletedisplayname") or nr.get("athleteshortname") or nr.get("playername") or nr.get("name") or "").strip()
        t_disp = (nr.get("teamdisplayname") or nr.get("teamname") or nr.get("team") or "").strip()
        t_ab = map_code(nr.get("teamabbreviation") or nr.get("abbreviation") or "")
        if not pname or (not t_disp and not t_ab):
            continue

        tnk_all = norm_name(t_disp)
        if t_ab and (not fbs_names or not fbs_codes or (tnk_all in fbs_names) or (t_ab in fbs_codes)):
            pn_own = norm_name(pname)
            if pn_own and len(pn_own) >= 4:
                player_owner_map.setdefault(pn_own, set()).add(t_ab)

        # Parse passing completions/attempts (handles both separate columns and "C/ATT" or "C-ATT")
        att = fval(nr, "passingattempts", "passattempts", "attempts", default=0.0) or 0.0
        comp = fval(nr, "passingcompletions", "passcompletions", "completions", default=0.0) or 0.0
        if att == 0.0:
            ca_raw = str(nr.get("catt") or nr.get("passingcatt") or nr.get("completionsattempts") or nr.get("completionattempts") or "").strip()
            parts = re.split(r"[/\-]", ca_raw)
            if len(parts) >= 2:
                try:
                    comp = float(parts[0].strip())
                    att = float(parts[1].strip())
                except ValueError:
                    pass

        p_yds = fval(nr, "passingyards", "passyards", "yds" if cat == "passing" else "__none__", default=0.0) or 0.0
        p_tds = fval(nr, "passingtouchdowns", "passingtds", "passtds", "td" if cat == "passing" else "__none__", default=0.0) or 0.0
        p_ints = fval(nr, "passinginterceptions", "interceptions", "int" if cat == "passing" else "__none__", default=0.0) or 0.0
        sacks = fval(nr, "sacks", "passingsacks", "sackstaken", default=0.0) or 0.0
        r_yds = fval(nr, "rushingyards", "rushyards", "yds" if cat == "rushing" else "__none__", default=0.0) or 0.0
        r_tds = fval(nr, "rushingtouchdowns", "rushingtds", "rushtds", "td" if cat == "rushing" else "__none__", default=0.0) or 0.0
        r_att = fval(nr, "rushingattempts", "rushattempts", "carries", "car" if cat == "rushing" else "__none__", default=0.0) or 0.0

        is_passing_row = (att >= 1.0) or (cat == "passing")
        is_qb_rushing = (pos == "QB" and r_att >= 1.0)
        if not (is_passing_row or is_qb_rushing):
            continue

        tnk = norm_name(t_disp)
        if fbs_names and fbs_codes:
            if (tnk not in fbs_names) and (t_ab not in fbs_codes):
                continue

        qk = f"{t_ab or tnk}::{norm_name(pname)}"
        rec = qb_agg.setdefault(qk, {
            "name": pname, "team_nk": tnk, "team_ab": t_ab,
            "comp": 0.0, "att": 0.0, "p_yds": 0.0, "p_tds": 0.0, "ints": 0.0, "sacks": 0.0,
            "r_yds": 0.0, "r_tds": 0.0, "r_att": 0.0, "games": set(),
        })
        gid = str(nr.get("gameid") or nr.get("id") or "").strip()
        dt_k = str(nr.get("gamedate") or nr.get("date") or gid)[:10]
        if gid:
            rec["games"].add(gid)
        if is_passing_row:
            rec["comp"] += comp
            rec["att"] += att
            rec["p_yds"] += p_yds
            rec["p_tds"] += p_tds
            rec["ints"] += p_ints
            rec["sacks"] += sacks
            if att >= 8.0:
                for tk in (tnk, t_ab):
                    if not tk:
                        continue
                    cur = team_latest_qb.get(tk)
                    if not cur or dt_k > cur[0] or (dt_k == cur[0] and att > cur[1]):
                        team_latest_qb[tk] = (dt_k, att, qk)
        if is_qb_rushing or (pos == "QB" and not is_passing_row):
            rec["r_yds"] += r_yds
            rec["r_tds"] += r_tds
            rec["r_att"] += r_att

    # Score every qualifying FBS QB (min 40 attempts) using Adjusted Net Yards / Dropback + Ball Security
    PRIOR_ATT = 95.0
    scored = []
    qb_by_key = {}
    for qk, d in qb_agg.items():
        if d["att"] < 40.0:
            continue
        db = d["att"] + d["sacks"]
        raw_anya = (d["p_yds"] + 20.0 * d["p_tds"] - 50.0 * d["ints"] - 7.5 * d["sacks"] + 0.45 * d["r_yds"] + 12.0 * d["r_tds"]) / max(1.0, db)
        shrunk_anya = (raw_anya * db + 6.15 * PRIOR_ATT) / (db + PRIOR_ATT)
        int_rate = (d["ints"] + 2.55) / (d["att"] + 95.0)
        sack_rate = (d["sacks"] + 5.90) / (db + 95.0)
        comp_pct = d["comp"] / max(1.0, d["att"])

        comp_score = (shrunk_anya - 6.15) - 32.0 * (int_rate - 0.027) - 18.0 * (sack_rate - 0.062)
        q100 = rating_to_100(comp_score, scale=2.6)
        vuln = round(clamp((int_rate - 0.026) * 40.0 + (sack_rate - 0.060) * 22.0, -0.8, 2.2), 3)

        item = {
            "starter": d["name"],
            "team_nk": d["team_nk"],
            "team_ab": d["team_ab"],
            "att": int(round(d["att"])),
            "comp_pct": round(comp_pct * 100.0, 1),
            "p_tds": int(round(d["p_tds"])),
            "ints": int(round(d["ints"])),
            "sacks": int(round(d["sacks"])),
            "int_rate": round(int_rate, 4),
            "sack_rate": round(sack_rate, 4),
            "shrunk_anya": round(shrunk_anya, 2),
            "comp_score": round(comp_score, 3),
            "starter_100": q100,
            "vulnerability": vuln,
        }
        scored.append((comp_score, qk, item))
        qb_by_key[qk] = item

    # Inverse Rank: #1 = highest rated FBS QB, #N = lowest rated FBS QB
    scored.sort(key=lambda x: x[0], reverse=True)
    pool_n = len(scored)
    for rk_i, (_, qk, item) in enumerate(scored, 1):
        item["starter_rank"] = rk_i
        item["pool_size"] = pool_n

    team_qb_by_name, team_qb_by_code = {}, {}
    for tk, (_, _, qk) in team_latest_qb.items():
        if qk in qb_by_key:
            it = qb_by_key[qk]
            if it["team_nk"]:
                team_qb_by_name[it["team_nk"]] = it
            if it["team_ab"]:
                team_qb_by_code[it["team_ab"]] = it

    if pool_n > 0:
        print(f"[v250.3 NCAA QB Engine] Ranked {pool_n} qualifying FBS QBs (#1 {scored[0][2]['starter']} [{scored[0][2]['starter_100']}] -> #{pool_n} {scored[-1][2]['starter']} [{scored[-1][2]['starter_100']}])")
    return team_qb_by_name, team_qb_by_code, {k: sorted(v) for k, v in player_owner_map.items()}


# ==============================================================================
# 4. NCAA v250.3 STATE BUILDER (ZERO TIERS — 15-PASS RIDGE + QB 1-100/RANK + M12 TURNOVERS + REAL HAVOC M13)
# ==============================================================================
def parse_ncaa_roster_overrides(roster_overrides=None, ref_date=None):
    """
    Parses the optional 'NCAA' block from roster_overrides.json for Bowl Season opt-outs,
    transfer portal departures, late QB changes, and coaching changes.
    Supported fields per team key (team code like 'UGA'/'MIA' or full team name):
      - qb_delta_pts (float, e.g. -3.5 to -6.0): QB1 opt-out / portal shock (clamped [-7.5, +2.0])
      - roster_optout_pts (float, e.g. -1.5 to -5.0): Non-QB starter opt-outs/portal drain (clamped [-8.0, 0.0])
      - total_delta_pts (float, optional): Explicit total adjustment; defaults to 0.45*qb + 0.30*roster_optout
      - hc_changed (bool): Triggers M13 Coach/QB Lock (blocks fake underdog spoiler boosts)
      - lt_or_rb_pass_pro_out (bool): Flags compromised O-Line/pass-pro for M5 Sack-Trauma
      - is_third_string_qb (bool): Flags 3rd-string QB guardrail
      - note (str): Short human-readable summary surfaced on Picks cards & Research Inspector
      - expires (str, optional 'YYYY-MM-DD'): Auto-expires override strictly after this date
    Keys starting with '_' are ignored (safe for comments/examples).
    """
    if not isinstance(roster_overrides, dict):
        return {}
    raw_ncaa = roster_overrides.get("NCAA")
    if not isinstance(raw_ncaa, dict):
        return {}

    today_str = str(ref_date or datetime.now(timezone.utc).strftime("%Y-%m-%d"))[:10]
    parsed = {}
    for raw_k, entry in raw_ncaa.items():
        if not raw_k or str(raw_k).startswith("_") or not isinstance(entry, dict):
            continue
        if entry.get("enabled") is False:
            continue
        exp = str(entry.get("expires") or "").strip()[:10]
        if exp and len(exp) == 10 and today_str > exp:
            continue

        qb_d = round(clamp(float(entry.get("qb_delta_pts", 0.0) or 0.0), -7.5, 2.0), 2)
        opt_d = round(clamp(float(entry.get("roster_optout_pts", 0.0) or 0.0), -8.0, 0.0), 2)
        raw_tot_d = entry.get("total_delta_pts")
        tot_d = round(clamp(float(raw_tot_d), -6.5, 2.5), 2) if raw_tot_d not in (None, "") else None
        hc_ch = bool(entry.get("hc_changed", False))
        ol_out = bool(entry.get("lt_or_rb_pass_pro_out", False))
        qb3 = bool(entry.get("is_third_string_qb", False))
        note = str(entry.get("note") or "").strip()

        k_out = str(entry.get("kicker_out") or "").strip()
        k_ret = str(entry.get("kicker_returning") or "").strip()
        k_repl = str(entry.get("kicker_repl") or "").strip()
        txn_notes = list(entry.get("txn_notes") or [])
        watch_notes = list(entry.get("watch_notes") or [])
        if qb_d == 0.0 and opt_d == 0.0 and (tot_d is None or tot_d == 0.0) and not (hc_ch or ol_out or qb3 or note or k_out or k_ret or txn_notes or watch_notes):
            continue

        clean_ov = {
            "raw_key": str(raw_k).strip(),
            "qb_delta_pts": qb_d,
            "roster_optout_pts": opt_d,
            "total_delta_pts": tot_d,
            "hc_changed": hc_ch,
            "lt_or_rb_pass_pro_out": ol_out,
            "is_third_string_qb": qb3,
            "kicker_out": k_out,
            "kicker_returning": k_ret,
            "kicker_repl": k_repl,
            "kicker_p3_out": entry.get("kicker_p3_out"),
            "kicker_p3_repl": entry.get("kicker_p3_repl"),
            "kicker_p3_ret": entry.get("kicker_p3_ret"),
            "txn_notes": txn_notes,
            "watch_notes": watch_notes,
            "note": note,
        }
        code_k = map_code(raw_k)
        name_k = norm_name(raw_k)
        if code_k:
            parsed[f"code:{code_k}"] = clean_ov
        if name_k:
            parsed[f"name:{name_k}"] = clean_ov
    return parsed


def apply_ncaa_overrides_to_state(ncaa_state, roster_overrides=None, ref_date=None):
    """Attaches auto-scraped (plus optional manual) NCAA Bowl opt-out/portal/HC overrides onto a built ncaa_state."""
    if not isinstance(ncaa_state, dict):
        return ncaa_state
    bowl_overrides = parse_ncaa_roster_overrides(roster_overrides, ref_date=ref_date)
    ncaa_state["bowl_overrides"] = bowl_overrides
    for rec in (ncaa_state.get("ranked") or []):
        ov_hit = bowl_overrides.get(f"code:{rec.get('code', '')}") or bowl_overrides.get(f"name:{rec.get('name', '')}")
        if ov_hit:
            rec["bowl_override"] = ov_hit
        else:
            rec.pop("bowl_override", None)
    if bowl_overrides:
        n_ov_teams = len({id(v) for v in bowl_overrides.values()})
        print(f"[v250.6 NCAA Auto Bowl Wire] Attached live opt-out/portal/HC adjustments for {n_ov_teams} FBS team(s).")
    return ncaa_state


def build_live_ncaa_v250_state(season=2026, cutoff_date=None, roster_overrides=None):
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
    def _fwk(pair):
        stype, wk = pair
        out = {}
        try:
            q_wk = f"&week={wk}" if wk is not None else ""
            resp = requests.get(
                f"https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?groups=80&limit=200&dates={season}&seasontype={stype}{q_wk}",
                headers=HEADERS, timeout=12,
            )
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

    # Regular season weeks 1-16 (includes Army-Navy) + Postseason Bowls & CFP (seasontype=3)
    ncaa_queries = [(2, w) for w in range(1, 17)] + [(3, 1), (3, None)]
    with ThreadPoolExecutor(max_workers=8) as pool:
        f_qb = pool.submit(_build_ncaa_qb_ratings, season, fbs_names, fbs_codes)
        f_box = pool.submit(
            _download_sdv_release_csv, "espn_cfb_team_box", season,
            [f"team_box_{season}.csv", f"team_box_{season}.csv.gz"], 30,
        )
        for res in pool.map(_fwk, ncaa_queries):
            scores.update(res)
        qb_by_name, qb_by_code, player_owner_map = f_qb.result()
        box_txt = f_box.result()

    box_by_gid = {}
    if box_txt:
        for rr in csv.DictReader(io.StringIO(box_txt)):
            nr = {re.sub(r"[^a-z0-9]", "", (k or "").lower()): v for k, v in rr.items() if k}
            gid = str(nr.get("gameid") or nr.get("id") or "").strip()
            tn = (nr.get("teamdisplayname") or nr.get("teamname") or nr.get("team") or "").strip()
            if not gid or not tn:
                continue
            pl = fval(nr, "totaloffensiveplays", "scrimmageplays", "totalplays")
            if pl is None or not (25 <= pl <= 120):
                ra, pa = fval(nr, "rushingattempts", "rushattempts", default=0.0), fval(nr, "passingattempts", "passattempts", default=0.0)
                if pa == 0.0:
                    ps = re.split(r"[-/]", str(nr.get("completionattempts") or ""))
                    if len(ps) >= 2:
                        try: pa = float(ps[1])
                        except ValueError: pa = 0.0
                pl = (ra + pa) if (35 <= ra + pa <= 120) else 68.5

            tos = fval(nr, "turnovers", "totalturnovers", default=0.0) or 0.0
            ints = fval(nr, "interceptions", "passinginterceptions", default=0.0) or 0.0
            fuml = fval(nr, "fumbleslost", default=0.0) or 0.0
            if tos == 0.0 and (ints > 0 or fuml > 0):
                tos = ints + fuml
            tfl = fval(nr, "tacklesforloss", default=0.0) or 0.0
            sacks = fval(nr, "sacks", "defensivesacks", default=0.0) or 0.0
            pbu = fval(nr, "passesdefended", "passdeflections", default=0.0) or 0.0

            b_obj = {"plays": pl, "tos": tos, "havoc_box": tfl + sacks + pbu}
            nk, ab = norm_name(tn), map_code(nr.get("teamabbreviation") or nr.get("abbreviation"))
            box_by_gid.setdefault(gid, {})[nk] = b_obj
            if ab:
                box_by_gid[gid][ab] = b_obj

    def is_fbs(nk, ab):
        return (not any(kw in nk for kw in ELITE_FCS_KEYWORDS)) and ((nk in fbs_names) or (ab in fbs_codes))

    gbf, code_map = {}, {}
    for gid, gm in scores.items():
        bm = box_by_gid.get(gid, {})
        sides = [(gm["hn"], gm["ha"], gm["hp"], True), (gm["an"], gm["aa"], gm["ap"], False)]
        for i in (0, 1):
            mn, ma, pf, ish = sides[i]
            on, oa, pa, _ = sides[1 - i]
            if not is_fbs(mn, ma):
                continue
            code_map[mn] = ma
            ha = 0.0 if gm["neu"] else (1.30 if ish else -1.30)
            pfn, pan = max(0.0, pf - ha), max(0.0, pa + ha)
            rm = pfn - pan
            cm = clamp(rm, -35.0, 35.0)
            if rm != cm:
                pfn, pan = max(0.0, pfn - (rm - cm) * 0.5), max(0.0, pan + (rm - cm) * 0.5)

            mb = bm.get(mn) or bm.get(ma) or {}
            ob = bm.get(on) or bm.get(oa) or {}
            opl = mb.get("plays", 68.5)
            dpl = ob.get("plays", 68.5)
            to_diff = ob.get("tos", 0.0) - mb.get("tos", 0.0)
            hv_rate = (mb.get("havoc_box", 4.5) + ob.get("tos", 1.0)) / max(35.0, dpl)

            gbf.setdefault(mn, []).append({
                "opp": on, "ofbs": is_fbs(on, oa), "pf": pfn, "pa": pan,
                "opl": opl, "dpl": dpl, "to_diff": to_diff, "havoc_rate": hv_rate, "dt": gm["dt"],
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
    avg_hv = sum(sum(g["havoc_rate"] for g in gbf[k]) / len(gbf[k]) for k in vf) / max(1, len(vf))

    teams_by_code, teams_by_name, uniq = {}, {}, []
    for k in vf:
        gl = gbf[k]
        ws = sum(g["w"] for g in gl)
        gp = len(gl)
        power_pts = round((aop[k] - adp[k]) * deshrink, 3)
        ab = code_map.get(k, "")

        raw_to_pg = sum(g["w"] * g["to_diff"] for g in gl) / ws
        shrunk_to_epa = raw_to_pg * 3.8 * (gp / (gp + 6.0))
        hv_rate = sum(g["w"] * g["havoc_rate"] for g in gl) / ws
        hv_ratio = round(clamp(hv_rate / max(0.05, avg_hv), 0.70, 1.38), 3)

        qb_obj = qb_by_name.get(k) or (qb_by_code.get(ab) if ab else None) or {
            "starter": "Unknown", "starter_100": 50.0, "starter_rank": None, "pool_size": 0,
            "int_rate": 0.027, "sack_rate": 0.062, "vulnerability": 0.0,
        }

        rec = {
            "name": k, "code": ab, "power_pts": power_pts,
            "rating_100": rating_to_100(power_pts, scale=22.0),
            "adj_off_ppg": round(lg_ppg + aop[k], 2),
            "adj_def_ppg": round(lg_ppg + adp[k], 2),
            "pace_pg": round(sum(g["w"] * (0.60 * g["opl"] + 0.40 * g["dpl"]) for g in gl) / ws, 1),
            "h1_to_epa": round(shrunk_to_epa * 0.45, 3),
            "h2_epa_shrunk": round(shrunk_to_epa * 0.55, 3),
            "m12_full_to_epa": round(shrunk_to_epa, 3),
            "closer_100": rating_to_100(shrunk_to_epa, scale=2.2),
            "def_havoc_rate": round(hv_rate, 4),
            "havoc_ratio": hv_ratio,
            "qb": qb_obj,
        }
        uniq.append(rec)
        teams_by_name[k] = rec
        if ab:
            teams_by_code[ab] = rec

    uniq.sort(key=lambda r: r["power_pts"], reverse=True)
    for idx, rec in enumerate(uniq, 1):
        rec["power_rank"] = idx

    bowl_overrides = parse_ncaa_roster_overrides(roster_overrides, ref_date=cutoff_date)
    if bowl_overrides:
        n_ov_teams = len({id(v) for v in bowl_overrides.values()})
        print(f"[v250.5 NCAA Bowl Overrides] Active portal/opt-out/HC overrides loaded for {n_ov_teams} team(s).")
        for rec in uniq:
            ov_hit = bowl_overrides.get(f"code:{rec.get('code', '')}") or bowl_overrides.get(f"name:{rec.get('name', '')}")
            if ov_hit:
                rec["bowl_override"] = ov_hit

    return {
        "season": season, "lg_tot": lg_tot,
        "by_code": teams_by_code, "by_name": teams_by_name, "ranked": uniq,
        "bowl_overrides": bowl_overrides,
        "player_owner_map": player_owner_map,
    }


def evaluate_ncaa_game_v250(ncaa_state, away_code, home_code, vegas_home_sp, vegas_tot, wx_payload,
                            is_top25=False, neutral=False, away_tz_shift=0, away_name="", home_name="",
                            espn_home_qb_delta=0.0, espn_away_qb_delta=0.0,
                            espn_home_k_info=None, espn_away_k_info=None,
                            home_elev_m=None, away_elev_m=None, is_conf_champ=False):
    """Evaluates an NCAA FBS game with 15-pass Ridge + Individual QB-vs-Havoc Mismatch + Real M12/M13."""
    ac, hc = map_code(away_code), map_code(home_code)
    am = ncaa_state["by_name"].get(norm_name(away_name)) or ncaa_state["by_code"].get(ac)
    hm = ncaa_state["by_name"].get(norm_name(home_name)) or ncaa_state["by_code"].get(hc)
    if not am or not hm:
        return None

    hfa = 0.0 if neutral else NCAA_HFA_BASE
    elev = calc_m11_elevation(
        hc, ac, neutral=neutral,
        venue_elev_m=wx_payload.get("elevation_m"),
        home_elev_m=home_elev_m,
        away_elev_m=away_elev_m,
    )
    is_dome = bool(wx_payload.get("is_dome", False))
    sh_raw = wx_payload.get("shelter_mult")
    sh_mult = float(sh_raw) if sh_raw is not None else 1.0
    eff_w = float(
        wx_payload.get(
            "eff_wind_mph",
            compute_effective_wind(wx_payload.get("wind_mph", 0.0), wx_payload.get("wind_gusts_mph", 0.0), shelter_mult=sh_mult),
        ) or 0.0
    )
    w_comp_away = (1.0 if vegas_home_sp < 0 else -1.0) * clamp((eff_w - 8.0) * 0.15, 0.0, 1.5) if ((not is_dome) and eff_w >= 9.0 and abs(vegas_home_sp) >= 3.0) else 0.0
    tz_home_pts = round(min(0.85, 0.24 * abs(int(away_tz_shift or 0)) * (1.25 if int(away_tz_shift or 0) > 0 else 0.80)), 2) if (away_tz_shift and not neutral) else 0.0

    # Bowl Season / Transfer Portal / Opt-Out Overrides (zero effect when no override is configured)
    ov_map = ncaa_state.get("bowl_overrides") or {}
    h_ov = ov_map.get(f"code:{hc}") or ov_map.get(f"name:{norm_name(home_name)}") or hm.get("bowl_override") or {}
    a_ov = ov_map.get(f"code:{ac}") or ov_map.get(f"name:{norm_name(away_name)}") or am.get("bowl_override") or {}

    h_qb_ov = float(h_ov.get("qb_delta_pts", 0.0) or 0.0)
    a_qb_ov = float(a_ov.get("qb_delta_pts", 0.0) or 0.0)
    h_qb_espn = float(espn_home_qb_delta or 0.0)
    a_qb_espn = float(espn_away_qb_delta or 0.0)
    # Never double-count if ESPN medical wire and manual override flag the same QB out
    eff_home_qb = min(h_qb_espn, h_qb_ov) if h_qb_ov < 0 else (h_qb_ov if h_qb_ov > 0 else h_qb_espn)
    eff_away_qb = min(a_qb_espn, a_qb_ov) if a_qb_ov < 0 else (a_qb_ov if a_qb_ov > 0 else a_qb_espn)
    qb_inj_diff = round(eff_away_qb - eff_home_qb, 2)

    h_optout_pts = float(h_ov.get("roster_optout_pts", 0.0) or 0.0)
    a_optout_pts = float(a_ov.get("roster_optout_pts", 0.0) or 0.0)
    optout_home_diff = round(a_optout_pts - h_optout_pts, 2)

    # 1. QB Pressure/Turnover Vulnerability vs. Opposing Defensive Havoc Mismatch (capped ±2.50 pts)
    h_qb = hm.get("qb") or {}
    a_qb = am.get("qb") or {}
    a_vuln = max(0.0, float(a_qb.get("vulnerability", 0.0)))
    h_vuln = max(0.0, float(h_qb.get("vulnerability", 0.0)))
    h_hv = float(hm.get("havoc_ratio", 1.0))
    a_hv = float(am.get("havoc_ratio", 1.0))
    a_qb_penalty = a_vuln * max(0.75, h_hv ** 1.6) * 1.45
    h_qb_penalty = h_vuln * max(0.75, a_hv ** 1.6) * 1.45
    qb_tier_nudge = (float(h_qb.get("starter_100", 50.0)) - float(a_qb.get("starter_100", 50.0))) * 0.025
    qb_havoc_home_pts = round(clamp((a_qb_penalty - h_qb_penalty) + qb_tier_nudge, -2.50, 2.50), 2)

    # 2. Real M12 1H + 2H Turnover Differential Edge (capped ±1.25 pts; positive favors HOME)
    m12_home_pts = round(clamp((float(hm.get("m12_full_to_epa", 0.0)) - float(am.get("m12_full_to_epa", 0.0))) * 0.28, -1.25, 1.25), 2)

    # 3. Real-Havoc M13 Spoiler/Trap Overlay (capped ±1.25 pts; locked out if underdog hc_changed is True)
    home_is_dog = vegas_home_sp > 0
    dog_hv = h_hv if home_is_dog else a_hv
    dog_hc_changed = bool(h_ov.get("hc_changed")) if home_is_dog else bool(a_ov.get("hc_changed"))
    m13_home_pts = 0.0
    dog_unilateral_hypoxia = ((not home_is_dog) and elev["psi_elev"] <= -0.65) or (home_is_dog and elev["psi_elev"] >= 0.65)
    if (not dog_hc_changed) and dog_hv > 1.08 and abs(vegas_home_sp) <= 10.5 and not dog_unilateral_hypoxia:
        m13_home_pts = round((1.0 if home_is_dog else -1.0) * clamp((dog_hv - 1.0) * 3.0, 0.0, 1.25), 2)

    # Uncapped NCAA Kicker P3 Net-Replacement & Inverse Delta (k_fib = 0.239084)
    outdoor_wc_ncaa = (not is_dome) and (eff_w >= 10.0 or float(wx_payload.get("temperature_f", 58.0) or 58.0) <= 42.0)

    def _resolve_ncaa_kicker(ov_side, espn_k):
        ov_s = ov_side if isinstance(ov_side, dict) else {}
        ek = espn_k if isinstance(espn_k, dict) else {}
        if ov_s.get("kicker_returning"):
            p3_ret = float(ov_s.get("kicker_p3_ret") or NCAA_KICKER_STARTER_BASE_P3)
            p3_cur = float(ov_s.get("kicker_p3_repl") or NCAA_KICKER_REPL_BASE_P3)
            kd = calc_kicker_net_replacement_delta(p3_cur, p3_ret, is_return=True, outdoor_wind_cold=outdoor_wc_ncaa)
            return kd["spread_delta"], kd["total_delta"], f"{ov_s['kicker_returning']} RET 0.618x ({p3_cur:.1f}->{p3_ret:.1f}: {kd['spread_delta']:+.2f})", False
        out_nm = str(ov_s.get("kicker_out") or ek.get("kicker_out_name") or "").strip()
        out_st = "out" if ov_s.get("kicker_out") else str(ek.get("kicker_out_status") or "").strip().lower()
        if not out_nm or out_st not in ("out", "doubtful", "injured reserve", "ir", "suspended"):
            return 0.0, 0.0, "", False
        p3_out = float(ov_s.get("kicker_p3_out") or NCAA_KICKER_STARTER_BASE_P3)
        p3_repl = float(ov_s.get("kicker_p3_repl") or NCAA_KICKER_REPL_BASE_P3)
        st_mult = K_INJ_RUST_MULT if out_st == "doubtful" else 1.0
        kd = calc_kicker_net_replacement_delta(p3_out, p3_repl, is_return=False, status_mult=st_mult, outdoor_wind_cold=outdoor_wc_ncaa)
        repl_lbl = str(ov_s.get("kicker_repl") or ek.get("kicker_repl_name") or "Backup K")
        return kd["spread_delta"], kd["total_delta"], f"{out_nm} ({out_st.upper()}) -> {repl_lbl} ({p3_out:.1f}->{p3_repl:.1f}: {kd['spread_delta']:+.2f})", (kd["spread_delta"] < 0.0)

    nhk_sp, nhk_tot, nhk_note, nhk_bak = _resolve_ncaa_kicker(h_ov, espn_home_k_info)
    nak_sp, nak_tot, nak_note, nak_bak = _resolve_ncaa_kicker(a_ov, espn_away_k_info)
    ncaa_k_home_diff = round(nak_sp - nhk_sp, 2)  # spread sign: home kicker out (nhk_sp < 0) -> positive (worse for home)
    ncaa_k_tot_delta = round(nhk_tot + nak_tot, 2)

    fair_home_sp = round(
        (am["power_pts"] - hm["power_pts"]) + qb_inj_diff + optout_home_diff + ncaa_k_home_diff - hfa - tz_home_pts
        + elev["psi_elev"] + w_comp_away - qb_havoc_home_pts - m12_home_pts - m13_home_pts,
        2,
    )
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
    sp_is_gold_mine = bool(is_conf_champ and sp_tier == "SMASH")
    sp_gold_mine_tier = "GOLD_MINE_CONF_CHAMP" if sp_is_gold_mine else ""
    sp_gold_mine_label = (
        f"[GOLD MINE] CONF CHAMP SMASH ({'Fav 4-0' if pick_line < 0 else '8-2 CC'} | 80.0% | n=10 | EB 54.9%)"
        if sp_is_gold_mine else ""
    )
    sp_gold_mine_meta = (
        {
            "hit_5yr_pct": 80.0, "record_5yr": "8-2-1BB (All CC SMASH) | 4-0 (Favs)",
            "eb_pct": 54.89, "n_5yr": 10, "roi_full_pct": 52.73,
            "sample_note": "Ultra-rare (n=10, ~2/yr); 80.0% straight (+52.7% ROI), EB-shrunk 54.9%",
            "rule": "CONF_CHAMP regime + frozen v250.14 SMASH (|gap| >= 3.50, zero alt lines)",
        } if sp_is_gold_mine else None
    )

    lg_tot = ncaa_state["lg_tot"]
    bt = lg_tot / 2.0
    sc_dev = (hm["adj_off_ppg"] - bt) + (am["adj_def_ppg"] - bt) + (am["adj_off_ppg"] - bt) + (hm["adj_def_ppg"] - bt)
    pace_adj = clamp((((hm["pace_pg"] + am["pace_pg"]) / 2.0) / 68.5 - 1.0) * lg_tot * 0.30, -3.5, 3.5)
    both_svc = (hc in SERVICE_ACADEMY_CODES and ac in SERVICE_ACADEMY_CODES)
    one_svc = (hc in SERVICE_ACADEMY_CODES or ac in SERVICE_ACADEMY_CODES)
    run_bleed = -9.5 if both_svc else (-3.5 if one_svc else 0.0)
    wx_drag = float(
        wx_payload.get(
            "smooth_wind_drag",
            smooth_wind_drag(
                is_dome,
                wx_payload.get("wind_mph", eff_w),
                wx_payload.get("wind_gusts_mph", eff_w),
                wx_payload.get("precipitation", 0.0),
                shelter_mult=sh_mult,
                w_code=wx_payload.get("weather_code", 0),
                snow=wx_payload.get("snowfall", 0.0),
            ),
        )
    )
    has_backup_qb = (eff_home_qb <= -2.0) or (eff_away_qb <= -2.0)
    if is_dome and has_backup_qb:
        wx_drag = 0.0
    qb_tot_drag = 0.75 * (min(0.0, eff_home_qb) + min(0.0, eff_away_qb)) + 0.30 * (max(0.0, eff_home_qb) + max(0.0, eff_away_qb))
    h_tot_ov = float(h_ov["total_delta_pts"]) if (h_ov.get("total_delta_pts") is not None) else (0.30 * min(0.0, h_optout_pts))
    a_tot_ov = float(a_ov["total_delta_pts"]) if (a_ov.get("total_delta_pts") is not None) else (0.30 * min(0.0, a_optout_pts))
    optout_tot_drag = round(clamp(h_tot_ov + a_tot_ov, -8.0, 4.0), 2)

    fair_tot = round(clamp(lg_tot + 0.72 * sc_dev + pace_adj + run_bleed + wx_drag + elev["tot_drag"] + qb_tot_drag + optout_tot_drag, 30.0, 78.0) + ncaa_k_tot_delta, 1)
    tot_dir = "U" if fair_tot < vegas_tot else "O"
    tot_gap = round(abs(fair_tot - vegas_tot), 2)
    tot_prob = win_prob(tot_gap, K_NCAA_TOT)
    tot_ev = ev_pct(tot_prob, -110)
    if wx_payload.get("heavy_storm_verified") is not None:
        heavy_storm = (not is_dome) and bool(wx_payload.get("heavy_storm", False))
    else:
        heavy_storm = (not is_dome) and (
            bool(wx_payload.get("heavy_storm", False))
            or is_heavy_storm_env(
                wx_payload.get("precipitation", 0.0),
                wx_payload.get("snowfall", 0.0),
                wx_payload.get("weather_code", 0),
            )
        )
    raw_tot_smash = (tot_ev >= SMASH_EV_CUTOFF)
    if tot_dir == "O" and heavy_storm:
        raw_tot_smash = False
    tot_tier = "DIVERGENCE" if tot_gap > DIV_CAP_TOTAL else ("SMASH" if raw_tot_smash else "TOO_CLOSE")

    return {
        "league": "NCAA", "away": ac, "home": hc, "neutral": neutral,
        "fair_home_sp": fair_home_sp, "vegas_home_sp": vegas_home_sp,
        "sp_pick": f"{pick_team} {pick_line:+.1f}", "pick_fair": pick_fair, "sp_gap": sp_gap,
        "sp_tier": sp_tier, "sp_is_gold_mine": sp_is_gold_mine,
        "sp_gold_mine_tier": sp_gold_mine_tier, "sp_gold_mine_label": sp_gold_mine_label,
        "sp_gold_mine_meta": sp_gold_mine_meta,
        "sp_win_prob": round(sp_prob, 4), "sp_ev_pct": sp_ev,
        "divergence_quarantined": is_div, "top25_spread_quarantined": bool(is_top25 and is_div),
        "fair_tot": fair_tot, "vegas_tot": vegas_tot,
        "tot_pick": f"{tot_dir} {vegas_tot}", "tot_tier": tot_tier,
        "tot_win_prob": round(tot_prob, 4), "tot_ev_pct": tot_ev,
        "tot_divergence_quarantined": (tot_tier == "DIVERGENCE"),
        "lg_tot": lg_tot, "smooth_wind_drag": wx_drag, "heavy_storm": heavy_storm,
        "wx_tag": "DOME" if is_dome else f"{int(round(wx_payload.get('temperature_f', 54)))}F/{eff_w:.0f}mph",
        "elev_1q_signal": elev["q1_signal"],
        "bowl_overrides": {
            "has_override": bool(h_ov or a_ov),
            "home_qb_delta": round(h_qb_ov, 2),
            "away_qb_delta": round(a_qb_ov, 2),
            "home_optout_pts": round(h_optout_pts, 2),
            "away_optout_pts": round(a_optout_pts, 2),
            "optout_tot_drag": optout_tot_drag,
            "home_hc_changed": bool(h_ov.get("hc_changed", False)),
            "away_hc_changed": bool(a_ov.get("hc_changed", False)),
            "home_note": h_ov.get("note", ""),
            "away_note": a_ov.get("note", ""),
        },
        "ncaa_breakdown": {
            "qb_havoc_home_pts": qb_havoc_home_pts,
            "m12_turnover_home_pts": m12_home_pts,
            "m13_havoc_home_pts": m13_home_pts,
            "kicker_home_edge": round(-ncaa_k_home_diff, 2),
            "kicker_tot_delta": ncaa_k_tot_delta,
            "home_kicker_delta": nhk_sp, "away_kicker_delta": nak_sp,
            "home_kicker_tot_delta": nhk_tot, "away_kicker_tot_delta": nak_tot,
            "home_kicker_note": nhk_note, "away_kicker_note": nak_note,
            "home_backup_kicker": nhk_bak, "away_backup_kicker": nak_bak,
            "home_txn_notes": list(h_ov.get("txn_notes") or []) + ([f"K: {nhk_note}"] if nhk_note else []),
            "away_txn_notes": list(a_ov.get("txn_notes") or []) + ([f"K: {nak_note}"] if nak_note else []),
            "home_txn_alert": bool(h_ov.get("txn_notes") or nhk_note),
            "away_txn_alert": bool(a_ov.get("txn_notes") or nak_note),
            "sp_is_gold_mine": sp_is_gold_mine,
            "sp_gold_mine_tier": sp_gold_mine_tier,
            "sp_gold_mine_label": sp_gold_mine_label,
            "sp_gold_mine_meta": sp_gold_mine_meta,
            "optout_home_diff": optout_home_diff,
            "home_qb": f"{h_qb.get('starter', 'Unknown')} (#{h_qb.get('starter_rank') or '--'}/{h_qb.get('pool_size') or '--'} | {h_qb.get('starter_100', 50.0)})",
            "away_qb": f"{a_qb.get('starter', 'Unknown')} (#{a_qb.get('starter_rank') or '--'}/{a_qb.get('pool_size') or '--'} | {a_qb.get('starter_100', 50.0)})",
        },
    }


if __name__ == "__main__":
    print("[v250.7 Smoke Test] Verifying heavy-storm precip curve + dry parity + MNF/Postseason ingestion...")
    print(f"  SEA 13.0/30.9 dry  -> eff_wind={compute_effective_wind(13.0, 30.9, 0.72)} mph | drag={smooth_wind_drag(False, 13.0, 30.9, 0.0, 0.72)} pts")
    print(f"  BUF 15.0/25.0 dry  -> eff_wind={compute_effective_wind(15.0, 25.0, 1.0)} mph | drag={smooth_wind_drag(False, 15.0, 25.0, 0.0, 1.0)} pts")
    print(f"  JAX 8/14 6mm WMO65 -> eff_wind={compute_effective_wind(8.0, 14.0, 1.0)} mph | drag={smooth_wind_drag(False, 8.0, 14.0, 6.0, 1.0, w_code=65)} pts")
    ov = json.load(open("roster_overrides.json", encoding="utf-8")) if os.path.exists("roster_overrides.json") else {}
    nfl = build_live_nfl_v250_state(2026, roster_overrides=ov)
    ncaa = build_live_ncaa_v250_state(2026, roster_overrides=ov)
    print(f"  NFL Core Ready:  {len(nfl['teams'])} teams (through W{nfl['max_week']}) | Live Avg Total: {nfl['lg_tot']:.2f}")
    print(f"  NCAA Core Ready: {len(ncaa['ranked'])} FBS teams (W1-16 + Bowls/CFP) | Live Avg Total: {ncaa['lg_tot']:.2f}")
# === END OF V250_CORE_ENGINE.PY ===
