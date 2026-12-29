"""
DIXPIX QUANTITATIVE ENGINE -- DUAL-LEAGUE NFL + NCAA LIVE TELEMETRY MASTER SCRAPER (v254.3 -- BACKEND TRUTH PARITY + FOOTBALL CLV + LOCK INTEGRITY + LIVING META-GATE SHADOW + PRE-FREEZE RECEIPT PARITY + WX-REFRESH SYNC + IMMUTABLE THURSDAY 6-PACK LOCK + SMASH-ONLY VAULT GUARD + SELF-HEALING 6-PACK AUDIT + ALL-3-LEAGUE BREAKING WIRE (NFL + NCAAF PER-TEAM ESPN NEWS + GOOGLE NEWS RSS + ACTIVE CLEARED OVERRIDE + MARKET-SANITY QB GUARD) (PER-TEAM ESPN NEWS + GOOGLE NEWS RSS + ACTIVE CLEARED OVERRIDE + MARKET-SANITY QB GUARD) + TRADE-WIND/SHOWER WEATHER FIX + TRI-ENGINE BREAD-AND-BUTTER SMASH + TOL@GASO BADGE-SIDE LOCK + APEX/GM PROPS FORWARD + T-3M PRE-KICKOFF CARD & LEDGER LOCK FIREWALL + PRESERVED PRE-KICK LOCK TIMESTAMPS + TIER-FIRST SWEET-SPOT 6-PACK & ZERO-DUP SLOT LOCK +  30-MIN NOAA METAR/SPECI & NWS ALERTS LOCAL WEATHER VERIFY + 2.3MM/HR STORM RULE + --WEATHER-REFRESH | FAIL-CLOSED ESPN-ROSTER BOWL WIRE + STALE GHOST PURGE + ZERO-BLEED FOOTBALL FIREWALL | 25-YR EB CLIFFS + CALIBRATED DIAMOND DOG ML + COMBINATORIC ANCHOR + k_ML=0.140 | NCAAF v253.1 UNTOUCHED + PLAYER-VERIFIED TIERED BOWL WIRE + BAROMETRIC STATION PRESSURE + SYMMETRIC NEUTRAL M11 + LIVE ROSTER TRANSACTIONS & DEPTH-CHART DIFFS + KICKER P3 FIB NET-REPLACEMENT + SPECIAL TEAMS EPA)
Zero-MD5-Hash, Zero-Vegas-Crutch Live Data Architecture:
  1. The Odds API: Live NFL (2 credits) & NCAA (2 credits) spreads & totals (4 credits/run).
  2. Live 2026 NFL EPA/Play & Turnovers: Pulls real 2026 weekly team stats CSV directly from nflverse-data
     (true Offensive EPA/play - Defensive EPA/play allowed, turnover regression, red-zone defense proxy).
  3. Live 2026 NCAA FBS Raw EPA: Pulls SportsDataverse (cfbfastR) play-by-play Off/Def EPA + ESPN Standings
     (active win streaks) + True FCS Tiering (100% ESPN FPI purged from both NFL and NCAA).
  4. Live 2026 AP/CFP Top-25 Rankings: Pulls real weekly poll_rank for M13 divergence & Ranked NCAA filter.
  5. Live 2026 NFL Injury Reports: Pulls ESPN game summary injuries to populate qb_replacement_delta,
     lt_or_rb_pass_pro_out, and injuries_summary automatically.
  6. 3-Strike Open-Meteo Synoptic Weather + Zero-Credit ESPN Scoreboard Auto-Grader (NFL + NCAA).
"""

import csv
import gzip
import html
import io
import json
import math
import os
import re
import time
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
import requests

try:
    import v250_core_engine as v250
    HAS_V250_CORE = True
except Exception as _v250_err:
    v250 = None
    HAS_V250_CORE = False
    print(f"[v250 Notice] v250_core_engine unavailable ({_v250_err}); using legacy v241 core.")

try:
    import nfl_core_engine_v253_2 as nfl_core
    HAS_NFL_CORE = True
except Exception:
    try:
        import nfl_core_engine as nfl_core
        HAS_NFL_CORE = True
    except Exception as _nfl_core_err:
        nfl_core = None
        HAS_NFL_CORE = False
        print(f"[v253.2 NFL Core Notice] nfl_core_engine unavailable ({_nfl_core_err}); falling back to v250 NFL.")

try:
    import ncaa_core_engine as ncaa_core
    HAS_NCAA_CORE = True
except Exception as _ncaa_core_err:
    ncaa_core = None
    HAS_NCAA_CORE = False
    print(f"[v1.0 NCAA Core Notice] ncaa_core_engine unavailable ({_ncaa_core_err}); falling back to v250 NCAA.")

try:
    import why_engine as why_eng
    HAS_WHY_ENGINE = True
except Exception as _why_err:
    why_eng = None
    HAS_WHY_ENGINE = False
    print(f"[WHY Engine Notice] why_engine unavailable ({_why_err}); client fallback remains active.")

try:
    import davinci_calibrator as dv_cal
    HAS_DV_CAL = True
except Exception as _dv_cal_err:
    dv_cal = None
    HAS_DV_CAL = False
    print(f"[DaVinci Calibrator Notice] davinci_calibrator unavailable ({_dv_cal_err}); live baseline slopes active.")

try:
    import living_meta_gate as living_gate
    HAS_LIVING_GATE = True
except Exception as _lg_err:
    living_gate = None
    HAS_LIVING_GATE = False
    print(f"[Living Meta-Gate Notice] living_meta_gate unavailable ({_lg_err}); shadow Layer-2 skipped.")

DATA_FILE = "data.json"
POLL_INTERVAL_SECONDS = 14400  # 4 hours

ODDS_API_KEY = os.environ.get("DIXPIX_ODDS_API_KEY", "").strip()
ODDS_API_KEY_2 = os.environ.get("DIXPIX_ODDS_API_KEY_2", "").strip()
API_KEY = ODDS_API_KEY
ODDS_API_KEYS = []
for _raw_k in (ODDS_API_KEY, ODDS_API_KEY_2):
    for _part in str(_raw_k or "").split(","):
        _clean_k = _part.strip()
        if _clean_k and _clean_k != "PASTE_YOUR_API_KEY_HERE" and _clean_k not in ODDS_API_KEYS:
            ODDS_API_KEYS.append(_clean_k)
ODDS_API_STATUS = {
    "key_slot": None, "credits_remaining": None, "credits_used": None,
    "key_1_remaining": None, "key_2_remaining": None
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixQuantEngine/4.0",
    "Accept": "application/json"
}

THESCORE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json"
}

NWS_HEADERS = {
    "User-Agent": "DixPixQuantEngine/250.11 (https://unsoliciteddata.github.io/MensDixPix/, ops@dixpix.app)",
    "Accept": "application/geo+json"
}
NWS_POINTS_CACHE = {}
NWS_HOURLY_CACHE = {}
LOCAL_METAR_CACHE = {}
NWS_ALERTS_CACHE = {}
HEAVY_STORM_PRECIP_MM = 2.3
HEAVY_STORM_WMO_SET = {65, 67, 75, 82, 86, 95, 96, 99}

GOLDEN_RATIO_PHI = 1.6180339887
GOLDEN_PLAY_SCALER = 38.5145
MODEL_TOTAL_INTERCEPT = 42.986
NCAA_TOTAL_INTERCEPT = 51.450
PI_OVER_PHI_HFA = 1.9416110252
NCAA_HFA_BASE = 2.6180339887  # Phi + 1.0 for College Campus Hostile Environments
LOGISTIC_K_TIGHT = GOLDEN_RATIO_PHI / (4.0 * math.pi)  # ~0.12875903
SMASH_EV_THRESHOLD = 10.0  # +10.0% EV cutoff (~57.62% Win Prob at -110)
ML_DOG_SMASH_FLOOR = 0.587  # 58.7% minimum win prob for NFL & NCAA underdog ML SMASH badge ONLY (every >50% dog in both leagues is a Raw Dog)
PRE_KICK_LOCK_LEAD_MINUTES = 3  # Freeze cards, weather-refresh & ledger receipts 3 min before kickoff


def _is_inside_kick_lock_window(dt_kick, ref_utc=None):
    """True once live UTC wall-clock reaches T - PRE_KICK_LOCK_LEAD_MINUTES before kickoff."""
    if not dt_kick:
        return False
    now_chk = datetime.now(timezone.utc)
    if ref_utc and ref_utc > now_chk:
        now_chk = ref_utc
    return now_chk >= (dt_kick - timedelta(minutes=PRE_KICK_LOCK_LEAD_MINUTES))

# ==============================================================================
# 1. MASTER 32-TEAM NFL STADIUM & BASELINE FALLBACK REGISTRY
#    (Live nflverse 2026 EPA/Turnovers + ESPN Standings/FPI override baseline stats)
# ==============================================================================
NFL_TEAM_REGISTRY = {
    "Arizona Cardinals":     {"code": "ARI", "lat": 33.5276, "lon": -112.2626, "elev_m": 328,  "is_dome": True,  "tz": -7, "epa": -0.015, "to_reg": 0.1,  "close_pct": 0.480, "streak": 1, "rz_dvoa": 0.02},
    "Atlanta Falcons":       {"code": "ATL", "lat": 33.7554, "lon": -84.4010,  "elev_m": 305,  "is_dome": True,  "tz": -5, "epa": 0.035,  "to_reg": -0.2, "close_pct": 0.610, "streak": 2, "rz_dvoa": -0.05},
    "Baltimore Ravens":      {"code": "BAL", "lat": 39.2780, "lon": -76.6227,  "elev_m": 10,   "is_dome": False, "tz": -5, "epa": 0.145,  "to_reg": -0.3, "close_pct": 0.890, "streak": 3, "rz_dvoa": -0.18},
    "Buffalo Bills":         {"code": "BUF", "lat": 42.7738, "lon": -78.7870,  "elev_m": 182,  "is_dome": False, "tz": -5, "epa": 0.125,  "to_reg": -0.4, "close_pct": 0.865, "streak": 4, "rz_dvoa": -0.16},
    "Carolina Panthers":     {"code": "CAR", "lat": 35.2258, "lon": -80.8528,  "elev_m": 215,  "is_dome": False, "tz": -5, "epa": -0.110, "to_reg": 0.6,  "close_pct": 0.220, "streak": 0, "rz_dvoa": 0.14},
    "Chicago Bears":         {"code": "CHI", "lat": 41.8623, "lon": -87.6167,  "elev_m": 181,  "is_dome": False, "tz": -6, "epa": 0.012,  "to_reg": 0.5,  "close_pct": 0.450, "streak": 0, "rz_dvoa": 0.04},
    "Cincinnati Bengals":    {"code": "CIN", "lat": 39.0955, "lon": -84.5161,  "elev_m": 148,  "is_dome": False, "tz": -5, "epa": 0.068,  "to_reg": -0.1, "close_pct": 0.640, "streak": 1, "rz_dvoa": -0.08},
    "Cleveland Browns":      {"code": "CLE", "lat": 41.5061, "lon": -81.6995,  "elev_m": 177,  "is_dome": False, "tz": -5, "epa": -0.075, "to_reg": 0.4,  "close_pct": 0.350, "streak": 0, "rz_dvoa": 0.09},
    "Dallas Cowboys":        {"code": "DAL", "lat": 32.7473, "lon": -97.0945,  "elev_m": 184,  "is_dome": True,  "tz": -6, "epa": -0.020, "to_reg": 0.3,  "close_pct": 0.490, "streak": 0, "rz_dvoa": 0.06},
    "Denver Broncos":        {"code": "DEN", "lat": 39.7439, "lon": -105.0201, "elev_m": 1609, "is_dome": False, "tz": -7, "epa": 0.042,  "to_reg": 0.2,  "close_pct": 0.781, "streak": 2, "rz_dvoa": -0.18},
    "Detroit Lions":         {"code": "DET", "lat": 42.3400, "lon": -83.0456,  "elev_m": 183,  "is_dome": True,  "tz": -5, "epa": 0.155,  "to_reg": -0.5, "close_pct": 0.920, "streak": 5, "rz_dvoa": -0.21},
    "Green Bay Packers":     {"code": "GB",  "lat": 44.5013, "lon": -88.0622,  "elev_m": 195,  "is_dome": False, "tz": -6, "epa": 0.078,  "to_reg": -0.2, "close_pct": 0.740, "streak": 1, "rz_dvoa": -0.11},
    "Houston Texans":        {"code": "HOU", "lat": 29.6847, "lon": -95.4107,  "elev_m": 15,   "is_dome": True,  "tz": -6, "epa": 0.052,  "to_reg": -0.3, "close_pct": 0.710, "streak": 1, "rz_dvoa": -0.09},
    "Indianapolis Colts":    {"code": "IND", "lat": 39.7601, "lon": -86.1639,  "elev_m": 218,  "is_dome": True,  "tz": -5, "epa": -0.010, "to_reg": 0.1,  "close_pct": 0.520, "streak": 0, "rz_dvoa": 0.01},
    "Jacksonville Jaguars":  {"code": "JAX", "lat": 30.3240, "lon": -81.6373,  "elev_m": 5,    "is_dome": False, "tz": -5, "epa": -0.045, "to_reg": 0.4,  "close_pct": 0.380, "streak": 0, "rz_dvoa": 0.08},
    "Kansas City Chiefs":    {"code": "KC",  "lat": 39.0489, "lon": -94.4839,  "elev_m": 250,  "is_dome": False, "tz": -6, "epa": 0.115,  "to_reg": -0.1, "close_pct": 0.906, "streak": 4, "rz_dvoa": -0.14},
    "Las Vegas Raiders":     {"code": "LV",  "lat": 36.0909, "lon": -115.1833, "elev_m": 610,  "is_dome": True,  "tz": -8, "epa": -0.085, "to_reg": 0.5,  "close_pct": 0.290, "streak": 0, "rz_dvoa": 0.11},
    "Los Angeles Chargers":  {"code": "LAC", "lat": 33.9535, "lon": -118.3390, "elev_m": 40,   "is_dome": True,  "tz": -8, "epa": 0.048,  "to_reg": -0.4, "close_pct": 0.760, "streak": 3, "rz_dvoa": -0.15},
    "Los Angeles Rams":      {"code": "LAR", "lat": 33.9535, "lon": -118.3390, "elev_m": 40,   "is_dome": True,  "tz": -8, "epa": 0.038,  "to_reg": 0.0,  "close_pct": 0.620, "streak": 2, "rz_dvoa": -0.04},
    "Miami Dolphins":        {"code": "MIA", "lat": 25.9580, "lon": -80.2389,  "elev_m": 3,    "is_dome": False, "tz": -5, "epa": 0.025,  "to_reg": 0.1,  "close_pct": 0.550, "streak": 1, "rz_dvoa": -0.03},
    "Minnesota Vikings":     {"code": "MIN", "lat": 44.9736, "lon": -93.2575,  "elev_m": 255,  "is_dome": True,  "tz": -6, "epa": 0.092,  "to_reg": -0.3, "close_pct": 0.830, "streak": 2, "rz_dvoa": -0.17},
    "New England Patriots":  {"code": "NE",  "lat": 42.0909, "lon": -71.2643,  "elev_m": 78,   "is_dome": False, "tz": -5, "epa": -0.095, "to_reg": 0.2,  "close_pct": 0.310, "streak": 0, "rz_dvoa": 0.10},
    "New Orleans Saints":    {"code": "NO",  "lat": 29.9511, "lon": -90.0812,  "elev_m": 2,    "is_dome": True,  "tz": -6, "epa": -0.055, "to_reg": 0.2,  "close_pct": 0.410, "streak": 0, "rz_dvoa": 0.05},
    "New York Giants":       {"code": "NYG", "lat": 40.8128, "lon": -74.0742,  "elev_m": 2,    "is_dome": False, "tz": -5, "epa": -0.088, "to_reg": 0.3,  "close_pct": 0.280, "streak": 0, "rz_dvoa": 0.09},
    "New York Jets":         {"code": "NYJ", "lat": 40.8128, "lon": -74.0742,  "elev_m": 2,    "is_dome": False, "tz": -5, "epa": -0.030, "to_reg": 0.1,  "close_pct": 0.460, "streak": 0, "rz_dvoa": 0.02},
    "Philadelphia Eagles":   {"code": "PHI", "lat": 39.9008, "lon": -75.1675,  "elev_m": 12,   "is_dome": False, "tz": -5, "epa": 0.118,  "to_reg": -0.2, "close_pct": 0.850, "streak": 4, "rz_dvoa": -0.15},
    "Pittsburgh Steelers":   {"code": "PIT", "lat": 40.4468, "lon": -80.0158,  "elev_m": 223,  "is_dome": False, "tz": -5, "epa": 0.065,  "to_reg": -0.6, "close_pct": 0.840, "streak": 3, "rz_dvoa": -0.19},
    "San Francisco 49ers":   {"code": "SF",  "lat": 37.4032, "lon": -121.9698, "elev_m": 7,    "is_dome": False, "tz": -8, "epa": 0.105,  "to_reg": 0.1,  "close_pct": 0.790, "streak": 2, "rz_dvoa": -0.12},
    "Seattle Seahawks":      {"code": "SEA", "lat": 47.5952, "lon": -122.3316, "elev_m": 4,    "is_dome": False, "tz": -8, "epa": 0.015,  "to_reg": 0.2,  "close_pct": 0.560, "streak": 1, "rz_dvoa": 0.01},
    "Tampa Bay Buccaneers":  {"code": "TB",  "lat": 27.9759, "lon": -82.5033,  "elev_m": 12,   "is_dome": False, "tz": -5, "epa": 0.085,  "to_reg": -0.4, "close_pct": 0.812, "streak": 2, "rz_dvoa": -0.12},
    "Tennessee Titans":      {"code": "TEN", "lat": 36.1665, "lon": -86.7713,  "elev_m": 130,  "is_dome": False, "tz": -6, "epa": -0.090, "to_reg": 0.5,  "close_pct": 0.260, "streak": 0, "rz_dvoa": 0.12},
    "Washington Commanders": {"code": "WAS", "lat": 38.9076, "lon": -76.8645,  "elev_m": 60,   "is_dome": False, "tz": -5, "epa": 0.110,  "to_reg": -0.3, "close_pct": 0.805, "streak": 3, "rz_dvoa": -0.13}
}

# ==============================================================================
# 2. NCAA STADIUM COORDINATES, ALTITUDE & TIMEZONE REGISTRY
#    (Live ESPN FPI + ESPN Standings override performance metrics; zero MD5 hashes!)
# ==============================================================================
NCAA_TEAM_REGISTRY = {
    # High-Altitude Mountain West / Big 12 Venues (Zones 7-10)
    "Wyoming Cowboys":            {"code": "WYO",  "lat": 41.3119, "lon": -105.5681, "elev_m": 2200, "is_dome": False, "tz": -7, "epa": -0.025, "to_reg": 0.2,  "close_pct": 0.460, "streak": 1, "rz_dvoa": 0.02},
    "Air Force Falcons":          {"code": "AFA",  "lat": 38.9969, "lon": -104.8436, "elev_m": 2026, "is_dome": False, "tz": -7, "epa": 0.015,  "to_reg": -0.2, "close_pct": 0.580, "streak": 2, "rz_dvoa": -0.06},
    "Colorado Buffaloes":         {"code": "COLO", "lat": 40.0094, "lon": -105.2669, "elev_m": 1634, "is_dome": False, "tz": -7, "epa": 0.095,  "to_reg": -0.4, "close_pct": 0.790, "streak": 3, "rz_dvoa": -0.14},
    "New Mexico Lobos":           {"code": "UNM",  "lat": 35.0672, "lon": -106.6283, "elev_m": 1554, "is_dome": False, "tz": -7, "epa": -0.010, "to_reg": 0.3,  "close_pct": 0.490, "streak": 1, "rz_dvoa": 0.05},
    "Colorado State Rams":        {"code": "CSU",  "lat": 40.5700, "lon": -105.0886, "elev_m": 1525, "is_dome": False, "tz": -7, "epa": 0.032,  "to_reg": -0.1, "close_pct": 0.620, "streak": 2, "rz_dvoa": -0.05},
    "Utah State Aggies":          {"code": "USU",  "lat": 41.7516, "lon": -111.8116, "elev_m": 1435, "is_dome": False, "tz": -7, "epa": -0.040, "to_reg": 0.3,  "close_pct": 0.390, "streak": 0, "rz_dvoa": 0.08},
    "Utah Utes":                  {"code": "UTAH", "lat": 40.7600, "lon": -111.8489, "elev_m": 1420, "is_dome": False, "tz": -7, "epa": 0.045,  "to_reg": -0.2, "close_pct": 0.680, "streak": 1, "rz_dvoa": -0.11},
    "BYU Cougars":                {"code": "BYU",  "lat": 40.2575, "lon": -111.6545, "elev_m": 1417, "is_dome": False, "tz": -7, "epa": 0.110,  "to_reg": -0.4, "close_pct": 0.840, "streak": 3, "rz_dvoa": -0.15},
    "Nevada Wolf Pack":           {"code": "NEV",  "lat": 39.5469, "lon": -119.8175, "elev_m": 1405, "is_dome": False, "tz": -8, "epa": -0.055, "to_reg": 0.2,  "close_pct": 0.360, "streak": 0, "rz_dvoa": 0.07},
    "New Mexico State Aggies":    {"code": "NMSU", "lat": 32.2797, "lon": -106.7411, "elev_m": 1190, "is_dome": False, "tz": -7, "epa": -0.120, "to_reg": 0.2,  "close_pct": 0.350, "streak": 0, "rz_dvoa": 0.08},
    "UTEP Miners":                {"code": "UTEP", "lat": 31.7733, "lon": -106.5078, "elev_m": 1189, "is_dome": False, "tz": -7, "epa": -0.075, "to_reg": 0.4,  "close_pct": 0.310, "streak": 0, "rz_dvoa": 0.10},
    "Appalachian State Mountaineers": {"code": "APP", "lat": 36.2114, "lon": -81.6856, "elev_m": 1016, "is_dome": False, "tz": -5, "epa": 0.025, "to_reg": 0.0, "close_pct": 0.590, "streak": 1, "rz_dvoa": -0.03},
    "Texas Tech Red Raiders":     {"code": "TTU",  "lat": 33.5911, "lon": -101.8728, "elev_m": 976,  "is_dome": False, "tz": -6, "epa": 0.048,  "to_reg": -0.1, "close_pct": 0.650, "streak": 1, "rz_dvoa": -0.04},
    "Boise State Broncos":        {"code": "BSU",  "lat": 43.6028, "lon": -116.1958, "elev_m": 823,  "is_dome": False, "tz": -7, "epa": 0.142,  "to_reg": -0.4, "close_pct": 0.885, "streak": 5, "rz_dvoa": -0.18},
    "Arizona Wildcats":           {"code": "ARIZ", "lat": 32.2289, "lon": -110.9489, "elev_m": 738,  "is_dome": False, "tz": -7, "epa": 0.060,  "to_reg": 0.0,  "close_pct": 0.600, "streak": 1, "rz_dvoa": -0.05},
    "Arizona State Sun Devils":   {"code": "ASU",  "lat": 33.4264, "lon": -111.9325, "elev_m": 355,  "is_dome": False, "tz": -7, "epa": 0.050,  "to_reg": 0.0,  "close_pct": 0.620, "streak": 1, "rz_dvoa": -0.05},
    # Power-4 & Major FBS Programs
    "Ohio State Buckeyes":        {"code": "OSU",  "lat": 40.0017, "lon": -83.0197,  "elev_m": 217,  "is_dome": False, "tz": -5, "epa": 0.185,  "to_reg": -0.4, "close_pct": 0.945, "streak": 4, "rz_dvoa": -0.22},
    "Oregon Ducks":               {"code": "ORE",  "lat": 44.0583, "lon": -123.0686, "elev_m": 130,  "is_dome": False, "tz": -8, "epa": 0.178,  "to_reg": -0.4, "close_pct": 0.935, "streak": 6, "rz_dvoa": -0.20},
    "Texas Longhorns":            {"code": "TEX",  "lat": 30.2836, "lon": -97.7325,  "elev_m": 165,  "is_dome": False, "tz": -6, "epa": 0.168,  "to_reg": -0.3, "close_pct": 0.915, "streak": 3, "rz_dvoa": -0.19},
    "Georgia Bulldogs":           {"code": "UGA",  "lat": 33.9497, "lon": -83.3733,  "elev_m": 214,  "is_dome": False, "tz": -5, "epa": 0.162,  "to_reg": -0.3, "close_pct": 0.910, "streak": 2, "rz_dvoa": -0.18},
    "Alabama Crimson Tide":       {"code": "ALA",  "lat": 33.2083, "lon": -87.5503,  "elev_m": 68,   "is_dome": False, "tz": -6, "epa": 0.155,  "to_reg": -0.3, "close_pct": 0.895, "streak": 3, "rz_dvoa": -0.17},
    "Penn State Nittany Lions":   {"code": "PSU",  "lat": 40.8122, "lon": -77.8561,  "elev_m": 354,  "is_dome": False, "tz": -5, "epa": 0.148,  "to_reg": -0.3, "close_pct": 0.880, "streak": 2, "rz_dvoa": -0.17},
    "Notre Dame Fighting Irish":  {"code": "ND",   "lat": 41.6983, "lon": -86.2339,  "elev_m": 222,  "is_dome": False, "tz": -5, "epa": 0.152,  "to_reg": -0.5, "close_pct": 0.890, "streak": 5, "rz_dvoa": -0.19},
    "Indiana Hoosiers":           {"code": "IND",  "lat": 39.1808, "lon": -86.5256,  "elev_m": 235,  "is_dome": False, "tz": -5, "epa": 0.145,  "to_reg": -0.4, "close_pct": 0.870, "streak": 4, "rz_dvoa": -0.16},
    "Tennessee Volunteers":       {"code": "TENN", "lat": 35.9550, "lon": -83.9250,  "elev_m": 271,  "is_dome": False, "tz": -5, "epa": 0.138,  "to_reg": -0.3, "close_pct": 0.860, "streak": 2, "rz_dvoa": -0.16},
    "Ole Miss Rebels":            {"code": "MISS", "lat": 34.3619, "lon": -89.5342,  "elev_m": 152,  "is_dome": False, "tz": -6, "epa": 0.144,  "to_reg": -0.3, "close_pct": 0.865, "streak": 3, "rz_dvoa": -0.15},
    "Miami Hurricanes":           {"code": "MIA",  "lat": 25.9580, "lon": -80.2389,  "elev_m": 3,    "is_dome": False, "tz": -5, "epa": 0.135,  "to_reg": -0.2, "close_pct": 0.845, "streak": 2, "rz_dvoa": -0.13},
    "SMU Mustangs":               {"code": "SMU",  "lat": 32.8369, "lon": -96.7828,  "elev_m": 168,  "is_dome": False, "tz": -6, "epa": 0.122,  "to_reg": -0.3, "close_pct": 0.825, "streak": 4, "rz_dvoa": -0.12},
    "Clemson Tigers":             {"code": "CLEM", "lat": 34.6786, "lon": -82.8431,  "elev_m": 205,  "is_dome": False, "tz": -5, "epa": 0.108,  "to_reg": -0.2, "close_pct": 0.795, "streak": 2, "rz_dvoa": -0.11},
    "Texas A&M Aggies":           {"code": "TAMU", "lat": 30.6103, "lon": -96.3397,  "elev_m": 103,  "is_dome": False, "tz": -6, "epa": 0.105,  "to_reg": -0.2, "close_pct": 0.790, "streak": 2, "rz_dvoa": -0.12},
    "Iowa State Cyclones":        {"code": "ISU",  "lat": 42.0140, "lon": -93.6358,  "elev_m": 282,  "is_dome": False, "tz": -6, "epa": 0.088,  "to_reg": -0.2, "close_pct": 0.750, "streak": 1, "rz_dvoa": -0.10},
    "Kansas State Wildcats":      {"code": "KSU",  "lat": 39.2019, "lon": -96.5939,  "elev_m": 330,  "is_dome": False, "tz": -6, "epa": 0.085,  "to_reg": -0.1, "close_pct": 0.740, "streak": 1, "rz_dvoa": -0.09},
    "LSU Tigers":                 {"code": "LSU",  "lat": 30.4119, "lon": -91.1836,  "elev_m": 15,   "is_dome": False, "tz": -6, "epa": 0.092,  "to_reg": 0.1,  "close_pct": 0.755, "streak": 1, "rz_dvoa": -0.08},
    "South Carolina Gamecocks":   {"code": "SCAR", "lat": 33.9731, "lon": -81.0192,  "elev_m": 55,   "is_dome": False, "tz": -5, "epa": 0.112,  "to_reg": -0.4, "close_pct": 0.815, "streak": 3, "rz_dvoa": -0.15},
    "Louisville Cardinals":       {"code": "LOU",  "lat": 38.2058, "lon": -85.7589,  "elev_m": 142,  "is_dome": False, "tz": -5, "epa": 0.090,  "to_reg": -0.1, "close_pct": 0.735, "streak": 1, "rz_dvoa": -0.09},
    "Pittsburgh Panthers":        {"code": "PITT", "lat": 40.4468, "lon": -80.0158,  "elev_m": 223,  "is_dome": False, "tz": -5, "epa": 0.042,  "to_reg": 0.1,  "close_pct": 0.640, "streak": 0, "rz_dvoa": -0.05},
    "West Virginia Mountaineers": {"code": "WVU",  "lat": 39.6503, "lon": -79.9547,  "elev_m": 325,  "is_dome": False, "tz": -5, "epa": 0.028,  "to_reg": 0.1,  "close_pct": 0.595, "streak": 1, "rz_dvoa": -0.03},
    "Michigan Wolverines":        {"code": "MICH", "lat": 42.2658, "lon": -83.7486,  "elev_m": 268,  "is_dome": False, "tz": -5, "epa": 0.018,  "to_reg": 0.1,  "close_pct": 0.610, "streak": 1, "rz_dvoa": -0.06},
    "Michigan State Spartans":    {"code": "MSU",  "lat": 42.7281, "lon": -84.4847,  "elev_m": 258,  "is_dome": False, "tz": -5, "epa": 0.005,  "to_reg": 0.0,  "close_pct": 0.500, "streak": 0, "rz_dvoa": 0.00},
    "USC Trojans":                {"code": "USC",  "lat": 34.0142, "lon": -118.2878, "elev_m": 52,   "is_dome": False, "tz": -8, "epa": 0.065,  "to_reg": 0.1,  "close_pct": 0.680, "streak": 1, "rz_dvoa": -0.07},
    "UCLA Bruins":                {"code": "UCLA", "lat": 34.1613, "lon": -118.1676, "elev_m": 251,  "is_dome": False, "tz": -8, "epa": -0.010, "to_reg": 0.0,  "close_pct": 0.480, "streak": 0, "rz_dvoa": 0.02},
    "Washington Huskies":         {"code": "WASH", "lat": 47.6503, "lon": -122.3017, "elev_m": 12,   "is_dome": False, "tz": -8, "epa": 0.040,  "to_reg": 0.0,  "close_pct": 0.630, "streak": 1, "rz_dvoa": -0.05},
    "Nebraska Cornhuskers":       {"code": "NEB",  "lat": 40.8206, "lon": -96.7056,  "elev_m": 358,  "is_dome": False, "tz": -6, "epa": 0.045,  "to_reg": 0.0,  "close_pct": 0.580, "streak": 1, "rz_dvoa": -0.04},
    "Iowa Hawkeyes":              {"code": "IOWA", "lat": 41.6586, "lon": -91.5511,  "elev_m": 204,  "is_dome": False, "tz": -6, "epa": 0.060,  "to_reg": -0.1, "close_pct": 0.680, "streak": 1, "rz_dvoa": -0.10},
    "Illinois Fighting Illini":   {"code": "ILL",  "lat": 40.0992, "lon": -88.2359,  "elev_m": 225,  "is_dome": False, "tz": -6, "epa": 0.055,  "to_reg": 0.0,  "close_pct": 0.650, "streak": 1, "rz_dvoa": -0.05},
    "Wisconsin Badgers":          {"code": "WIS",  "lat": 43.0700, "lon": -89.4128,  "elev_m": 265,  "is_dome": False, "tz": -6, "epa": 0.030,  "to_reg": 0.0,  "close_pct": 0.550, "streak": 0, "rz_dvoa": -0.03},
    "Minnesota Golden Gophers":   {"code": "MINN", "lat": 44.9765, "lon": -93.2246,  "elev_m": 255,  "is_dome": False, "tz": -6, "epa": 0.035,  "to_reg": 0.0,  "close_pct": 0.560, "streak": 0, "rz_dvoa": -0.04},
    "Purdue Boilermakers":        {"code": "PUR",  "lat": 40.4344, "lon": -86.9184,  "elev_m": 195,  "is_dome": False, "tz": -5, "epa": -0.080, "to_reg": 0.2,  "close_pct": 0.350, "streak": 0, "rz_dvoa": 0.08},
    "Maryland Terrapins":         {"code": "MD",   "lat": 38.9903, "lon": -76.9475,  "elev_m": 41,   "is_dome": False, "tz": -5, "epa": -0.015, "to_reg": 0.1,  "close_pct": 0.480, "streak": 0, "rz_dvoa": 0.02},
    "Rutgers Scarlet Knights":    {"code": "RUTG", "lat": 40.5138, "lon": -74.4649,  "elev_m": 26,   "is_dome": False, "tz": -5, "epa": 0.010,  "to_reg": 0.0,  "close_pct": 0.520, "streak": 0, "rz_dvoa": 0.00},
    "Northwestern Wildcats":      {"code": "NW",   "lat": 42.0653, "lon": -87.6924,  "elev_m": 182,  "is_dome": False, "tz": -6, "epa": -0.025, "to_reg": 0.1,  "close_pct": 0.450, "streak": 0, "rz_dvoa": 0.03},
    "Oklahoma Sooners":           {"code": "OU",   "lat": 35.2059, "lon": -97.4424,  "elev_m": 357,  "is_dome": False, "tz": -6, "epa": 0.065,  "to_reg": 0.0,  "close_pct": 0.660, "streak": 1, "rz_dvoa": -0.07},
    "Missouri Tigers":            {"code": "MIZZ", "lat": 38.9358, "lon": -92.3332,  "elev_m": 225,  "is_dome": False, "tz": -6, "epa": 0.075,  "to_reg": -0.1, "close_pct": 0.700, "streak": 1, "rz_dvoa": -0.08},
    "Florida Gators":             {"code": "FLA",  "lat": 29.6500, "lon": -82.3486,  "elev_m": 48,   "is_dome": False, "tz": -5, "epa": 0.045,  "to_reg": 0.0,  "close_pct": 0.580, "streak": 1, "rz_dvoa": -0.04},
    "Auburn Tigers":              {"code": "AUB",  "lat": 32.6023, "lon": -85.4892,  "elev_m": 216,  "is_dome": False, "tz": -6, "epa": 0.040,  "to_reg": 0.0,  "close_pct": 0.560, "streak": 0, "rz_dvoa": -0.04},
    "Arkansas Razorbacks":        {"code": "ARK",  "lat": 36.0681, "lon": -94.1789,  "elev_m": 408,  "is_dome": False, "tz": -6, "epa": 0.025,  "to_reg": 0.0,  "close_pct": 0.530, "streak": 0, "rz_dvoa": -0.02},
    "Kentucky Wildcats":          {"code": "UK",   "lat": 38.0227, "lon": -84.5053,  "elev_m": 298,  "is_dome": False, "tz": -5, "epa": 0.015,  "to_reg": 0.0,  "close_pct": 0.520, "streak": 0, "rz_dvoa": -0.02},
    "Vanderbilt Commodores":      {"code": "VAN",  "lat": 36.1440, "lon": -86.8087,  "elev_m": 173,  "is_dome": False, "tz": -6, "epa": 0.020,  "to_reg": 0.0,  "close_pct": 0.540, "streak": 0, "rz_dvoa": -0.02},
    "Mississippi State Bulldogs": {"code": "MSST", "lat": 33.4563, "lon": -88.7934,  "elev_m": 115,  "is_dome": False, "tz": -6, "epa": -0.030, "to_reg": 0.1,  "close_pct": 0.420, "streak": 0, "rz_dvoa": 0.04},
    "Kansas Jayhawks":            {"code": "KAN",  "lat": 38.9628, "lon": -95.2464,  "elev_m": 265,  "is_dome": False, "tz": -6, "epa": 0.040,  "to_reg": 0.0,  "close_pct": 0.550, "streak": 0, "rz_dvoa": -0.03},
    "TCU Horned Frogs":           {"code": "TCU",  "lat": 32.7097, "lon": -97.3681,  "elev_m": 185,  "is_dome": False, "tz": -6, "epa": 0.035,  "to_reg": 0.0,  "close_pct": 0.560, "streak": 0, "rz_dvoa": -0.03},
    "Baylor Bears":               {"code": "BAY",  "lat": 31.5582, "lon": -97.1157,  "elev_m": 122,  "is_dome": False, "tz": -6, "epa": 0.025,  "to_reg": 0.0,  "close_pct": 0.540, "streak": 0, "rz_dvoa": -0.02},
    "Houston Cougars":            {"code": "HOU",  "lat": 29.7219, "lon": -95.3491,  "elev_m": 15,   "is_dome": False, "tz": -6, "epa": 0.030,  "to_reg": 0.0,  "close_pct": 0.550, "streak": 0, "rz_dvoa": -0.02},
    "Oklahoma State Cowboys":     {"code": "OKST", "lat": 36.1257, "lon": -97.0665,  "elev_m": 295,  "is_dome": False, "tz": -6, "epa": 0.015,  "to_reg": 0.0,  "close_pct": 0.500, "streak": 0, "rz_dvoa": 0.00},
    "UCF Knights":                {"code": "UCF",  "lat": 28.6080, "lon": -81.1924,  "elev_m": 20,   "is_dome": False, "tz": -5, "epa": 0.020,  "to_reg": 0.0,  "close_pct": 0.520, "streak": 0, "rz_dvoa": -0.01},
    "Cincinnati Bearcats":        {"code": "CIN",  "lat": 39.1312, "lon": -84.5162,  "elev_m": 250,  "is_dome": False, "tz": -5, "epa": 0.030,  "to_reg": 0.0,  "close_pct": 0.540, "streak": 0, "rz_dvoa": -0.02},
    "Georgia Tech Yellow Jackets":{"code": "GT",   "lat": 33.7724, "lon": -84.3928,  "elev_m": 286,  "is_dome": False, "tz": -5, "epa": 0.040,  "to_reg": 0.0,  "close_pct": 0.580, "streak": 1, "rz_dvoa": -0.03},
    "Wake Forest Demon Deacons":  {"code": "WAKE", "lat": 36.1306, "lon": -80.2553,  "elev_m": 272,  "is_dome": False, "tz": -5, "epa": 0.000,  "to_reg": 0.0,  "close_pct": 0.480, "streak": 0, "rz_dvoa": 0.01},
    "Duke Blue Devils":           {"code": "DUKE", "lat": 35.9953, "lon": -78.9417,  "elev_m": 115,  "is_dome": False, "tz": -5, "epa": 0.045,  "to_reg": -0.1, "close_pct": 0.620, "streak": 1, "rz_dvoa": -0.05},
    "North Carolina Tar Heels":   {"code": "UNC",  "lat": 35.9069, "lon": -79.0479,  "elev_m": 146,  "is_dome": False, "tz": -5, "epa": 0.020,  "to_reg": 0.0,  "close_pct": 0.530, "streak": 0, "rz_dvoa": -0.01},
    "NC State Wolfpack":          {"code": "NCST", "lat": 35.8008, "lon": -78.7195,  "elev_m": 122,  "is_dome": False, "tz": -5, "epa": 0.020,  "to_reg": 0.0,  "close_pct": 0.530, "streak": 0, "rz_dvoa": -0.01},
    "Virginia Tech Hokies":       {"code": "VT",   "lat": 37.2200, "lon": -80.4180,  "elev_m": 627,  "is_dome": False, "tz": -5, "epa": 0.035,  "to_reg": 0.0,  "close_pct": 0.560, "streak": 0, "rz_dvoa": -0.03},
    "Virginia Cavaliers":         {"code": "UVA",  "lat": 38.0311, "lon": -78.5137,  "elev_m": 168,  "is_dome": False, "tz": -5, "epa": 0.005,  "to_reg": 0.0,  "close_pct": 0.500, "streak": 0, "rz_dvoa": 0.00},
    "Boston College Eagles":      {"code": "BC",   "lat": 42.3351, "lon": -71.1664,  "elev_m": 56,   "is_dome": False, "tz": -5, "epa": 0.010,  "to_reg": 0.0,  "close_pct": 0.520, "streak": 0, "rz_dvoa": 0.00},
    "Florida State Seminoles":    {"code": "FSU",  "lat": 30.4381, "lon": -84.3044,  "elev_m": 32,   "is_dome": False, "tz": -5, "epa": 0.020,  "to_reg": 0.0,  "close_pct": 0.520, "streak": 0, "rz_dvoa": -0.01},
    "California Golden Bears":    {"code": "CAL",  "lat": 37.8710, "lon": -122.2508, "elev_m": 135,  "is_dome": False, "tz": -8, "epa": 0.025,  "to_reg": 0.0,  "close_pct": 0.540, "streak": 0, "rz_dvoa": -0.02},
    "Stanford Cardinal":          {"code": "STAN", "lat": 37.4345, "lon": -122.1611, "elev_m": 25,   "is_dome": False, "tz": -8, "epa": -0.045, "to_reg": 0.1,  "close_pct": 0.400, "streak": 0, "rz_dvoa": 0.04},
    "Tulane Green Wave":          {"code": "TULN", "lat": 29.9447, "lon": -90.1167,  "elev_m": 2,    "is_dome": False, "tz": -6, "epa": 0.118,  "to_reg": -0.4, "close_pct": 0.835, "streak": 4, "rz_dvoa": -0.14},
    "Army Black Knights":         {"code": "ARMY", "lat": 41.3875, "lon": -73.9642,  "elev_m": 102,  "is_dome": False, "tz": -5, "epa": 0.115,  "to_reg": -0.5, "close_pct": 0.840, "streak": 4, "rz_dvoa": -0.15},
    "Navy Midshipmen":            {"code": "NAVY", "lat": 38.9847, "lon": -76.5072,  "elev_m": 12,   "is_dome": False, "tz": -5, "epa": 0.060,  "to_reg": -0.2, "close_pct": 0.700, "streak": 2, "rz_dvoa": -0.06},
    "UNLV Rebels":                {"code": "UNLV", "lat": 36.0909, "lon": -115.1833, "elev_m": 610,  "is_dome": True,  "tz": -8, "epa": 0.098,  "to_reg": -0.3, "close_pct": 0.805, "streak": 2, "rz_dvoa": -0.12},
    "Syracuse Orange":            {"code": "SYR",  "lat": 43.0361, "lon": -76.1364,  "elev_m": 165,  "is_dome": True,  "tz": -5, "epa": 0.038,  "to_reg": 0.1,  "close_pct": 0.625, "streak": 1, "rz_dvoa": -0.04},
    "San Diego State Aztecs":     {"code": "SDSU", "lat": 32.7844, "lon": -117.1228, "elev_m": 14,   "is_dome": False, "tz": -8, "epa": -0.025, "to_reg": 0.1,  "close_pct": 0.450, "streak": 0, "rz_dvoa": 0.02},
    "Fresno State Bulldogs":      {"code": "FRES", "lat": 36.8143, "lon": -119.7580, "elev_m": 99,   "is_dome": False, "tz": -8, "epa": 0.030,  "to_reg": 0.0,  "close_pct": 0.560, "streak": 0, "rz_dvoa": -0.02},
    "San Jose State Spartans":    {"code": "SJSU", "lat": 37.3197, "lon": -121.8683, "elev_m": 29,   "is_dome": False, "tz": -8, "epa": 0.010,  "to_reg": 0.0,  "close_pct": 0.520, "streak": 0, "rz_dvoa": 0.00},
    "Hawaii Rainbow Warriors":    {"code": "HAW",  "lat": 21.2943, "lon": -157.8160, "elev_m": 12,   "is_dome": False, "tz": -10,"epa": -0.050, "to_reg": 0.1,  "close_pct": 0.400, "streak": 0, "rz_dvoa": 0.05},
    "Oregon State Beavers":       {"code": "ORST", "lat": 44.5594, "lon": -123.2814, "elev_m": 72,   "is_dome": False, "tz": -8, "epa": 0.010,  "to_reg": 0.0,  "close_pct": 0.500, "streak": 0, "rz_dvoa": 0.00},
    "Washington State Cougars":   {"code": "WSU",  "lat": 46.7319, "lon": -117.1604, "elev_m": 775,  "is_dome": False, "tz": -8, "epa": 0.045,  "to_reg": -0.1, "close_pct": 0.620, "streak": 1, "rz_dvoa": -0.04},
    "Memphis Tigers":             {"code": "MEM",  "lat": 35.1209, "lon": -89.9771,  "elev_m": 85,   "is_dome": False, "tz": -6, "epa": 0.070,  "to_reg": -0.1, "close_pct": 0.720, "streak": 1, "rz_dvoa": -0.06},
    "South Florida Bulls":        {"code": "USF",  "lat": 27.9759, "lon": -82.5033,  "elev_m": 12,   "is_dome": False, "tz": -5, "epa": 0.015,  "to_reg": 0.0,  "close_pct": 0.520, "streak": 0, "rz_dvoa": -0.01},
    "East Carolina Pirates":      {"code": "ECU",  "lat": 35.5964, "lon": -77.3652,  "elev_m": 17,   "is_dome": False, "tz": -5, "epa": 0.005,  "to_reg": 0.0,  "close_pct": 0.500, "streak": 0, "rz_dvoa": 0.00},
    "UTSA Roadrunners":           {"code": "UTSA", "lat": 29.4169, "lon": -98.4789,  "elev_m": 198,  "is_dome": True,  "tz": -6, "epa": 0.025,  "to_reg": 0.0,  "close_pct": 0.550, "streak": 0, "rz_dvoa": -0.02},
    "UConn Huskies":              {"code": "CONN", "lat": 41.7596, "lon": -72.6188,  "elev_m": 17,   "is_dome": False, "tz": -5, "epa": 0.010,  "to_reg": 0.0,  "close_pct": 0.520, "streak": 0, "rz_dvoa": 0.00},
    "UMass Minutemen":            {"code": "MASS", "lat": 42.3774, "lon": -72.5361,  "elev_m": 58,   "is_dome": False, "tz": -5, "epa": -0.180, "to_reg": 0.2,  "close_pct": 0.250, "streak": 0, "rz_dvoa": 0.14},
    "Liberty Flames":             {"code": "LIB",  "lat": 37.3544, "lon": -79.1753,  "elev_m": 286,  "is_dome": False, "tz": -5, "epa": 0.055,  "to_reg": -0.1, "close_pct": 0.680, "streak": 1, "rz_dvoa": -0.05},
    "James Madison Dukes":        {"code": "JMU",  "lat": 38.4354, "lon": -78.8732,  "elev_m": 412,  "is_dome": False, "tz": -5, "epa": 0.075,  "to_reg": -0.2, "close_pct": 0.740, "streak": 2, "rz_dvoa": -0.08},
    "North Dakota State Bison":   {"code": "NDSU", "lat": 46.9033, "lon": -96.8017,  "elev_m": 275,  "is_dome": True,  "tz": -6, "epa": 0.055,  "to_reg": -0.1, "close_pct": 0.720, "streak": 2, "rz_dvoa": -0.05},
    "Wofford Terriers":           {"code": "WOF",  "lat": 34.9616, "lon": -81.9333,  "elev_m": 245,  "is_dome": False, "tz": -5, "epa": -0.600, "to_reg": 0.2,  "close_pct": 0.300, "streak": 0, "rz_dvoa": 0.15},
    "Chattanooga Mocs":           {"code": "UTC",  "lat": 35.0365, "lon": -85.3156,  "elev_m": 206,  "is_dome": False, "tz": -5, "epa": -0.580, "to_reg": 0.2,  "close_pct": 0.350, "streak": 0, "rz_dvoa": 0.14},
    "Samford Bulldogs":           {"code": "SAM",  "lat": 33.4658, "lon": -86.7950,  "elev_m": 215,  "is_dome": False, "tz": -6, "epa": -0.600, "to_reg": 0.2,  "close_pct": 0.300, "streak": 0, "rz_dvoa": 0.15},
    "Tennessee Tech Golden Eagles":{"code": "TNTC","lat": 36.1783, "lon": -85.5078,  "elev_m": 340,  "is_dome": False, "tz": -6, "epa": -0.580, "to_reg": 0.2,  "close_pct": 0.320, "streak": 0, "rz_dvoa": 0.14}
,
    "Texas State Bobcats": {'code': 'TXST', 'lat': 29.8884, 'lon': -97.9344, 'elev_m': 185, 'is_dome': False, 'tz': -6, 'epa': 0.045, 'to_reg': -0.1, 'close_pct': 0.61, 'streak': 1, 'rz_dvoa': -0.04},
    "Georgia State Panthers": {'code': 'GAST', 'lat': 33.753, 'lon': -84.389, 'elev_m': 286, 'is_dome': False, 'tz': -5, 'epa': -0.03, 'to_reg': 0.1, 'close_pct': 0.42, 'streak': 0, 'rz_dvoa': 0.03},
    "Georgia Southern Eagles": {'code': 'GASO', 'lat': 32.4368, 'lon': -81.7878, 'elev_m': 72, 'is_dome': False, 'tz': -5, 'epa': 0.02, 'to_reg': 0.0, 'close_pct': 0.54, 'streak': 1, 'rz_dvoa': -0.02},
    "Coastal Carolina Chanticleers": {'code': 'CCU', 'lat': 33.7945, 'lon': -79.0136, 'elev_m': 18, 'is_dome': False, 'tz': -5, 'epa': 0.015, 'to_reg': 0.0, 'close_pct': 0.52, 'streak': 0, 'rz_dvoa': -0.01},
    "Marshall Thundering Herd": {'code': 'MRSH', 'lat': 38.4257, 'lon': -82.4216, 'elev_m': 173, 'is_dome': False, 'tz': -5, 'epa': 0.04, 'to_reg': -0.1, 'close_pct': 0.6, 'streak': 1, 'rz_dvoa': -0.04},
    "Western Kentucky Hilltoppers": {'code': 'WKU', 'lat': 36.9852, 'lon': -86.4596, 'elev_m': 152, 'is_dome': False, 'tz': -6, 'epa': 0.048, 'to_reg': -0.1, 'close_pct': 0.63, 'streak': 1, 'rz_dvoa': -0.04},
    "Louisiana Tech Bulldogs": {'code': 'LT', 'lat': 32.5322, 'lon': -92.6562, 'elev_m': 95, 'is_dome': False, 'tz': -6, 'epa': -0.02, 'to_reg': 0.1, 'close_pct': 0.45, 'streak': 0, 'rz_dvoa': 0.02},
    "Jacksonville State Gamecocks": {'code': 'JVST', 'lat': 33.8206, 'lon': -85.7647, 'elev_m': 215, 'is_dome': False, 'tz': -6, 'epa': 0.035, 'to_reg': -0.1, 'close_pct': 0.58, 'streak': 1, 'rz_dvoa': -0.03},
    "Sam Houston Bearkats": {'code': 'SHSU', 'lat': 30.7135, 'lon': -95.5455, 'elev_m': 100, 'is_dome': False, 'tz': -6, 'epa': 0.03, 'to_reg': 0.0, 'close_pct': 0.56, 'streak': 1, 'rz_dvoa': -0.03},
    "Middle Tennessee Blue Raiders": {'code': 'MTSU', 'lat': 35.8511, 'lon': -86.3686, 'elev_m': 185, 'is_dome': False, 'tz': -6, 'epa': -0.05, 'to_reg': 0.1, 'close_pct': 0.38, 'streak': 0, 'rz_dvoa': 0.05},
    "Florida Atlantic Owls": {'code': 'FAU', 'lat': 26.3755, 'lon': -80.1018, 'elev_m': 5, 'is_dome': False, 'tz': -5, 'epa': -0.035, 'to_reg': 0.1, 'close_pct': 0.42, 'streak': 0, 'rz_dvoa': 0.04},
    "Florida International Panthers": {'code': 'FIU', 'lat': 25.7525, 'lon': -80.3782, 'elev_m': 3, 'is_dome': False, 'tz': -5, 'epa': -0.055, 'to_reg': 0.1, 'close_pct': 0.36, 'streak': 0, 'rz_dvoa': 0.06},
    "Miami (OH) RedHawks": {'code': 'MIOH', 'lat': 39.5087, 'lon': -84.7332, 'elev_m': 250, 'is_dome': False, 'tz': -5, 'epa': 0.045, 'to_reg': -0.1, 'close_pct': 0.62, 'streak': 1, 'rz_dvoa': -0.04},
    "Ohio Bobcats": {'code': 'OHIO', 'lat': 39.3226, 'lon': -82.1013, 'elev_m': 210, 'is_dome': False, 'tz': -5, 'epa': 0.055, 'to_reg': -0.1, 'close_pct': 0.66, 'streak': 2, 'rz_dvoa': -0.05},
    "Toledo Rockets": {'code': 'TOL', 'lat': 41.6579, 'lon': -83.6143, 'elev_m': 187, 'is_dome': False, 'tz': -5, 'epa': 0.06, 'to_reg': -0.2, 'close_pct': 0.68, 'streak': 2, 'rz_dvoa': -0.06},
    "Northern Illinois Huskies": {'code': 'NIU', 'lat': 41.9339, 'lon': -88.7778, 'elev_m': 268, 'is_dome': False, 'tz': -6, 'epa': 0.025, 'to_reg': 0.0, 'close_pct': 0.55, 'streak': 1, 'rz_dvoa': -0.02},
    "Bowling Green Falcons": {'code': 'BGSU', 'lat': 41.3781, 'lon': -83.6297, 'elev_m': 205, 'is_dome': False, 'tz': -5, 'epa': 0.015, 'to_reg': 0.0, 'close_pct': 0.52, 'streak': 0, 'rz_dvoa': -0.01},
    "Buffalo Bulls": {'code': 'UB', 'lat': 43.0008, 'lon': -78.7867, 'elev_m': 180, 'is_dome': False, 'tz': -5, 'epa': 0.02, 'to_reg': 0.0, 'close_pct': 0.54, 'streak': 1, 'rz_dvoa': -0.02},
    "Louisiana Ragin' Cajuns": {'code': 'ULL', 'lat': 30.2155, 'lon': -92.0419, 'elev_m': 11, 'is_dome': False, 'tz': -6, 'epa': 0.05, 'to_reg': -0.1, 'close_pct': 0.64, 'streak': 1, 'rz_dvoa': -0.04},
    "Louisiana Monroe Warhawks": {'code': 'ULM', 'lat': 32.5308, 'lon': -92.0672, 'elev_m': 24, 'is_dome': False, 'tz': -6, 'epa': -0.02, 'to_reg': 0.1, 'close_pct': 0.45, 'streak': 0, 'rz_dvoa': 0.02},
    "South Alabama Jaguars": {'code': 'USA', 'lat': 30.6954, 'lon': -88.1819, 'elev_m': 45, 'is_dome': False, 'tz': -6, 'epa': 0.03, 'to_reg': 0.0, 'close_pct': 0.56, 'streak': 1, 'rz_dvoa': -0.02},
    "Troy Trojans": {'code': 'TROY', 'lat': 31.7971, 'lon': -85.9522, 'elev_m': 140, 'is_dome': False, 'tz': -6, 'epa': 0.01, 'to_reg': 0.0, 'close_pct': 0.5, 'streak': 0, 'rz_dvoa': 0.0},
    "Arkansas State Red Wolves": {'code': 'ARST', 'lat': 35.8478, 'lon': -90.6744, 'elev_m': 82, 'is_dome': False, 'tz': -6, 'epa': 0.02, 'to_reg': 0.0, 'close_pct': 0.54, 'streak': 0, 'rz_dvoa': -0.01},
    "Old Dominion Monarchs": {'code': 'ODU', 'lat': 36.8866, 'lon': -76.3064, 'elev_m': 4, 'is_dome': False, 'tz': -5, 'epa': -0.01, 'to_reg': 0.1, 'close_pct': 0.46, 'streak': 0, 'rz_dvoa': 0.01},
    "Charlotte 49ers": {'code': 'CLT', 'lat': 35.3102, 'lon': -80.7405, 'elev_m': 215, 'is_dome': False, 'tz': -5, 'epa': -0.045, 'to_reg': 0.1, 'close_pct': 0.38, 'streak': 0, 'rz_dvoa': 0.04},
    "Rice Owls": {'code': 'RICE', 'lat': 29.7166, 'lon': -95.4094, 'elev_m': 15, 'is_dome': False, 'tz': -6, 'epa': -0.025, 'to_reg': 0.1, 'close_pct': 0.44, 'streak': 0, 'rz_dvoa': 0.02},
    "Tulsa Golden Hurricane": {'code': 'TLSA', 'lat': 36.1486, 'lon': -95.9436, 'elev_m': 215, 'is_dome': False, 'tz': -6, 'epa': -0.055, 'to_reg': 0.1, 'close_pct': 0.36, 'streak': 0, 'rz_dvoa': 0.05},
    "UAB Blazers": {'code': 'UAB', 'lat': 33.5072, 'lon': -86.8094, 'elev_m': 185, 'is_dome': False, 'tz': -6, 'epa': -0.04, 'to_reg': 0.1, 'close_pct': 0.4, 'streak': 0, 'rz_dvoa': 0.04},
    "Kennesaw State Owls": {'code': 'KENN', 'lat': 34.0342, 'lon': -84.5819, 'elev_m': 325, 'is_dome': False, 'tz': -5, 'epa': -0.06, 'to_reg': 0.1, 'close_pct': 0.35, 'streak': 0, 'rz_dvoa': 0.05},
    "Eastern Michigan Eagles": {'code': 'EMU', 'lat': 42.2562, 'lon': -83.6475, 'elev_m': 240, 'is_dome': False, 'tz': -5, 'epa': -0.02, 'to_reg': 0.0, 'close_pct': 0.45, 'streak': 0, 'rz_dvoa': 0.02},
    "Kent State Golden Flashes": {'code': 'KENT', 'lat': 41.1391, 'lon': -81.3134, 'elev_m': 320, 'is_dome': False, 'tz': -5, 'epa': -0.14, 'to_reg': 0.2, 'close_pct': 0.25, 'streak': 0, 'rz_dvoa': 0.12},
    "Western Michigan Broncos": {'code': 'WMU', 'lat': 42.2858, 'lon': -85.6008, 'elev_m': 241, 'is_dome': False, 'tz': -5, 'epa': 0.01, 'to_reg': 0.0, 'close_pct': 0.52, 'streak': 0, 'rz_dvoa': 0.0},
    "Akron Zips": {'code': 'AKR', 'lat': 41.0725, 'lon': -81.5083, 'elev_m': 306, 'is_dome': False, 'tz': -5, 'epa': -0.08, 'to_reg': 0.1, 'close_pct': 0.34, 'streak': 0, 'rz_dvoa': 0.07},
    "Ball State Cardinals": {'code': 'BALL', 'lat': 40.2159, 'lon': -85.4170, 'elev_m': 285, 'is_dome': False, 'tz': -5, 'epa': -0.05, 'to_reg': 0.1, 'close_pct': 0.38, 'streak': 0, 'rz_dvoa': 0.05},
    "Central Michigan Chippewas": {'code': 'CMU', 'lat': 43.5778, 'lon': -84.7711, 'elev_m': 242, 'is_dome': False, 'tz': -5, 'epa': -0.04, 'to_reg': 0.1, 'close_pct': 0.42, 'streak': 0, 'rz_dvoa': 0.04},
    "Delaware Blue Hens": {'code': 'DEL', 'lat': 39.6620, 'lon': -75.7497, 'elev_m': 35, 'is_dome': False, 'tz': -5, 'epa': -0.02, 'to_reg': 0.0, 'close_pct': 0.50, 'streak': 0, 'rz_dvoa': 0.02},
    "Missouri State Bears": {'code': 'MOST', 'lat': 37.1979, 'lon': -93.2797, 'elev_m': 396, 'is_dome': False, 'tz': -6, 'epa': -0.03, 'to_reg': 0.0, 'close_pct': 0.48, 'streak': 0, 'rz_dvoa': 0.02},
    "North Texas Mean Green": {'code': 'UNT', 'lat': 33.2039, 'lon': -97.1592, 'elev_m': 195, 'is_dome': False, 'tz': -6, 'epa': 0.02, 'to_reg': 0.0, 'close_pct': 0.54, 'streak': 0, 'rz_dvoa': 0.01},
    "Temple Owls": {'code': 'TEM', 'lat': 39.9008, 'lon': -75.1675, 'elev_m': 12, 'is_dome': False, 'tz': -5, 'epa': -0.09, 'to_reg': 0.1, 'close_pct': 0.32, 'streak': 0, 'rz_dvoa': 0.08},
    "Southern Mississippi Golden Eagles": {'code': 'USM', 'lat': 31.3289, 'lon': -89.3318, 'elev_m': 55, 'is_dome': False, 'tz': -6, 'epa': -0.06, 'to_reg': 0.1, 'close_pct': 0.36, 'streak': 0, 'rz_dvoa': 0.06},
    "UL Monroe Warhawks": {'code': 'ULM', 'lat': 32.5308, 'lon': -92.0672, 'elev_m': 24, 'is_dome': False, 'tz': -6, 'epa': -0.02, 'to_reg': 0.1, 'close_pct': 0.45, 'streak': 0, 'rz_dvoa': 0.02},
    "Louisiana Ragin Cajuns": {'code': 'ULL', 'lat': 30.2155, 'lon': -92.0419, 'elev_m': 11, 'is_dome': False, 'tz': -6, 'epa': 0.05, 'to_reg': -0.1, 'close_pct': 0.64, 'streak': 1, 'rz_dvoa': -0.04},
    "Sam Houston State Bearkats": {'code': 'SHSU', 'lat': 30.7135, 'lon': -95.5455, 'elev_m': 100, 'is_dome': False, 'tz': -6, 'epa': 0.03, 'to_reg': 0.0, 'close_pct': 0.56, 'streak': 1, 'rz_dvoa': -0.03},
    "Sacramento State Hornets": {'code': 'SAC', 'lat': 38.5553, 'lon': -121.4241, 'elev_m': 10, 'is_dome': False, 'tz': -8, 'epa': -0.06, 'to_reg': 0.1, 'close_pct': 0.40, 'streak': 0, 'rz_dvoa': 0.05}
}

# Known elite FCS programs (when playing FBS opponents, closer to -12 FPI than generic -23 FPI)
ELITE_FCS_KEYWORDS = {
    "south dakota state", "montana state", "montana grizzlies",
    "south dakota coyotes", "villanova", "idaho vandals", "uc davis", "tarleton", "mercer"
}

ESPN_CODE_MAP = {
    "WSH": "WAS", "JAC": "JAX", "LA": "LAR",
    "TA&M": "TAMU", "MIZ": "MIZZ", "SC": "SCAR", "KU": "KAN",
    "M-OH": "MIOH", "UL": "ULL", "BOIS": "BSU", "BUFF": "UB",
    "UCONN": "CONN", "UMASS": "MASS", "TLS": "TLSA", "OKLA": "OU",
    "BAMA": "ALA", "SFLA": "USF", "SMISS": "USM", "LATECH": "LT",
    "SACST": "SAC", "CSUS": "SAC"
}
WEATHER_CACHE = {}

# Name aliases for matching Odds API team names to ESPN FPI / Standings names
TEAM_NAME_ALIASES = {
    "ole miss rebels": "ole miss rebels",
    "mississippi rebels": "ole miss rebels",
    "uconn huskies": "uconn huskies",
    "connecticut huskies": "uconn huskies",
    "umass minutemen": "umass minutemen",
    "massachusetts minutemen": "umass minutemen",
    "pitt panthers": "pittsburgh panthers",
    "nc state wolfpack": "nc state wolfpack",
    "north carolina state wolfpack": "nc state wolfpack",
    "app state mountaineers": "appalachian state mountaineers",
    "appalachian state mountaineers": "appalachian state mountaineers",
    "ul monroe warhawks": "louisiana monroe warhawks",
    "louisiana monroe warhawks": "louisiana monroe warhawks",
    "ulm warhawks": "louisiana monroe warhawks",
    "louisiana ragin cajuns": "louisiana ragin cajuns",
    "fiu panthers": "florida international panthers",
    "florida international golden panthers": "florida international panthers",
    "fau owls": "florida atlantic owls",
    "usf bulls": "south florida bulls",
    "ucf knights": "ucf knights",
    "central florida knights": "ucf knights",
    "uab blazers": "uab blazers",
    "utsa roadrunners": "utsa roadrunners",
    "utep miners": "utep miners",
    "unlv rebels": "unlv rebels",
    "smu mustangs": "smu mustangs",
    "tcu horned frogs": "tcu horned frogs",
    "byu cougars": "byu cougars",
    "lsu tigers": "lsu tigers",
    "usc trojans": "usc trojans",
    "ucla bruins": "ucla bruins",
    "miami hurricanes": "miami hurricanes",
    "miami (fl) hurricanes": "miami hurricanes",
    "miami oh redhawks": "miami oh redhawks",
    "miami (oh) redhawks": "miami oh redhawks",
    "hawaii rainbow warriors": "hawaii rainbow warriors",
    "san jose state spartans": "san jose state spartans",
    "sam houston bearkats": "sam houston state bearkats",
    "sam houston state bearkats": "sam houston state bearkats",
    "southern miss golden eagles": "southern mississippi golden eagles",
    "southern mississippi golden eagles": "southern mississippi golden eagles",
    "ut martin skyhawks": "tennessee martin skyhawks",
    "sacramento state hornets": "sacramento state hornets",
    "sac state hornets": "sacramento state hornets"
}

def normalize_team_key(name):
    if not name:
        return ""
    cleaned = name.lower().replace("é", "e").replace("'", "").replace("’", "").replace(".", "").replace("-", " ")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if cleaned in TEAM_NAME_ALIASES:
        cleaned = TEAM_NAME_ALIASES[cleaned]
    return cleaned

def lookup_by_name(lookup_dict, full_name, code="", allow_code=True):
    """Strict exact-match lookup (normalized full name, school-only key if present, or verified team code).
    NEVER uses prefix/first-word fuzzy matching so 'Florida Atlantic' / 'Florida International' /
    'Texas State' / 'Georgia State' can NEVER falsely inherit 'Florida' / 'Texas' / 'Georgia'.
    """
    if not lookup_dict:
        return None
    norm = normalize_team_key(full_name)
    if norm in lookup_dict:
        return lookup_dict[norm]
    if f"school:{norm}" in lookup_dict:
        return lookup_dict[f"school:{norm}"]
    # Safe mascot-drop: match school-only SDV keys (e.g. "south carolina gamecocks" -> "south carolina")
    # ONLY against keys explicitly stored under "school:" or exact full-school keys, and never reduce to 1 word
    # if the 2nd word is a geographic/qualifier word like state/tech/atlantic/international/southern/northern/western/eastern/central.
    tokens = norm.split()
    if len(tokens) >= 2:
        for drop_n in (1, 2):
            if len(tokens) - drop_n >= 1:
                cand = " ".join(tokens[:-drop_n])
                if cand in lookup_dict and cand not in ("florida", "georgia", "texas", "michigan", "mississippi", "north", "south", "east", "west", "central", "northern", "southern", "eastern", "western", "new", "san", "la", "louisiana"):
                    return lookup_dict[cand]
                if f"school:{cand}" in lookup_dict:
                    return lookup_dict[f"school:{cand}"]
    if allow_code and code and f"code:{code.upper()}" in lookup_dict:
        return lookup_dict[f"code:{code.upper()}"]
    return None

# ==============================================================================
# 3. LIVE 2026 DATA FEEDS (NFLVERSE + ESPN FPI + ESPN STANDINGS + RANKINGS + INJURIES)
# ==============================================================================
def fetch_nflverse_live_team_epa(season_year=2026):
    """
    v241 QUANT CORE REVAMP — Live 2026 NFL Weekly Team Telemetry (nflverse-data, zero API key):
      1. Exponential recency weighting (0.88^(max_wk - wk)) so November form outweighs Week 1.
      2. 3-Pass Iterative Opponent-Adjusted SOS on Off/Def EPA/play AND Off/Def Points/Game.
      3. Bayesian sample-size shrinkage n/(n + 3.5) eliminating raw-EPA spread over-dispersion.
      4. Real Team Pace (off + def plays/game) & SOS-adjusted scoring for Vegas-independent totals.
    """
    url = f"https://github.com/nflverse/nflverse-data/releases/download/stats_team/stats_team_week_{season_year}.csv"
    team_stats = {}
    try:
        resp = requests.get(url, headers=HEADERS, timeout=18)
        if resp.status_code != 200:
            print(f"[nflverse Notice] HTTP {resp.status_code} for {season_year} weekly team stats.")
            return {}

        reader = csv.DictReader(io.StringIO(resp.text))
        rows_clean = []

        def fval(row, *keys):
            for k in keys:
                v = row.get(k)
                if v not in (None, "", "NA", "NaN"):
                    try:
                        val = float(v)
                        if not math.isnan(val) and not math.isinf(val):
                            return val
                    except ValueError:
                        pass
            return 0.0

        max_wk = 1
        for row in reader:
            stype = (row.get("season_type") or "REG").upper()
            if stype not in ("REG", "POST"):
                continue
            raw_t = (row.get("team") or "").strip().upper()
            raw_opp = (row.get("opponent_team") or "").strip().upper()
            if not raw_t:
                continue
            t = ESPN_CODE_MAP.get(raw_t, raw_t)
            opp = ESPN_CODE_MAP.get(raw_opp, raw_opp)
            wk = int(round(fval(row, "week") or 1))
            if wk > max_wk:
                max_wk = wk

            att = fval(row, "attempts")
            car = fval(row, "carries")
            sacks = fval(row, "sacks_suffered", "sacks")
            plays = att + car + sacks
            if plays <= 0:
                continue

            pass_epa = fval(row, "passing_epa")
            rush_epa = fval(row, "rushing_epa")
            tot_epa = pass_epa + rush_epa
            epa_pp = tot_epa / plays

            # Derive team game points from nflverse scoring stats (cross-checked later with ESPN standings)
            pts_direct = fval(row, "points_scored", "team_score", "points")
            if pts_direct > 0:
                pts = pts_direct
            else:
                tds = (
                    fval(row, "passing_tds") + fval(row, "rushing_tds")
                    + fval(row, "special_teams_tds") + fval(row, "def_tds")
                    + fval(row, "fumble_recovery_tds")
                )
                fgs = fval(row, "fg_made")
                pats = fval(row, "pat_made")
                two_pts = fval(row, "passing_2pt_conversions") + fval(row, "rushing_2pt_conversions")
                saf = fval(row, "def_safeties")
                pts = (6.0 * tds) + (3.0 * fgs) + (1.0 * pats) + (2.0 * (two_pts + saf))

            giveaways = (
                fval(row, "passing_interceptions", "interceptions")
                + fval(row, "rushing_fumbles_lost")
                + fval(row, "receiving_fumbles_lost")
                + fval(row, "sack_fumbles_lost")
            )

            rows_clean.append({
                "t": t, "opp": opp, "wk": wk, "plays": plays,
                "epa_pp": epa_pp, "tot_epa": tot_epa, "pts": pts, "giveaways": giveaways
            })

        if not rows_clean:
            return {}

        # Pair games by (wk, team, opp) to attach opponent plays/EPA/points allowed cleanly
        by_wk_team = {(r["wk"], r["t"]): r for r in rows_clean}
        games_by_t = {}
        agg = {}

        for r in rows_clean:
            t, opp, wk = r["t"], r["opp"], r["wk"]
            w = 0.88 ** max(0, max_wk - wk)  # Exponential recency weight (~1.6x recent vs Week 1)
            opp_row = by_wk_team.get((wk, opp)) if opp else None
            def_epa_pp = opp_row["epa_pp"] if opp_row else 0.0
            def_plays = opp_row["plays"] if opp_row else 62.5
            pts_allowed = opp_row["pts"] if opp_row else 21.5
            takeaways = opp_row["giveaways"] if opp_row else r["giveaways"]

            # Cap extreme blowout garbage time at +/- 24 pts for scoring stability
            raw_margin = r["pts"] - pts_allowed
            capped_margin = max(-24.0, min(24.0, raw_margin))
            if raw_margin != capped_margin and r["pts"] > 0 and pts_allowed > 0:
                excess = (raw_margin - capped_margin) * 0.5
                pts_eff = max(0.0, r["pts"] - excess)
                pa_eff = max(0.0, pts_allowed + excess)
            else:
                pts_eff, pa_eff = r["pts"], pts_allowed

            rec = agg.setdefault(t, {
                "games": 0, "w_sum": 0.0, "w_off_plays": 0.0, "w_def_plays": 0.0,
                "w_off_epa": 0.0, "w_def_epa": 0.0, "w_pts_for": 0.0, "w_pts_ag": 0.0,
                "giveaways": 0.0, "takeaways": 0.0, "has_pts": 0
            })
            rec["games"] += 1
            rec["w_sum"] += w
            rec["w_off_plays"] += w * r["plays"]
            rec["w_def_plays"] += w * def_plays
            rec["w_off_epa"] += w * r["epa_pp"]
            rec["w_def_epa"] += w * def_epa_pp
            rec["w_pts_for"] += w * pts_eff
            rec["w_pts_ag"] += w * pa_eff
            rec["giveaways"] += r["giveaways"]
            rec["takeaways"] += takeaways
            if r["pts"] > 0:
                rec["has_pts"] += 1

            games_by_t.setdefault(t, []).append({
                "opp": opp, "w": w, "off_epa": r["epa_pp"], "def_epa": def_epa_pp,
                "pf": pts_eff, "pa": pa_eff
            })

        valid_teams = [t for t, d in agg.items() if d["games"] >= 1 and d["w_sum"] > 0]
        if not valid_teams:
            return {}

        # League baselines (recency-weighted)
        lg_off_epa = sum(agg[t]["w_off_epa"] / agg[t]["w_sum"] for t in valid_teams) / len(valid_teams)
        lg_def_epa = sum(agg[t]["w_def_epa"] / agg[t]["w_sum"] for t in valid_teams) / len(valid_teams)
        lg_ppg = sum(agg[t]["w_pts_for"] / agg[t]["w_sum"] for t in valid_teams) / len(valid_teams)
        pts_reliable = (14.0 <= lg_ppg <= 32.0)

        # 3-Pass Iterative Opponent-Adjusted SOS on Off/Def EPA & Scoring
        adj_off_e = {t: (agg[t]["w_off_epa"] / agg[t]["w_sum"]) - lg_off_epa for t in valid_teams}
        adj_def_e = {t: (agg[t]["w_def_epa"] / agg[t]["w_sum"]) - lg_def_epa for t in valid_teams}
        adj_off_p = {t: (agg[t]["w_pts_for"] / agg[t]["w_sum"]) - lg_ppg for t in valid_teams}
        adj_def_p = {t: (agg[t]["w_pts_ag"] / agg[t]["w_sum"]) - lg_ppg for t in valid_teams}

        for _ in range(3):
            nxt_oe, nxt_de, nxt_op, nxt_dp = {}, {}, {}, {}
            for t in valid_teams:
                glist = games_by_t.get(t, [])
                ws = sum(g["w"] for g in glist) or 1.0
                nxt_oe[t] = sum(g["w"] * ((g["off_epa"] - lg_off_epa) - 0.65 * adj_def_e.get(g["opp"], 0.0)) for g in glist) / ws
                nxt_de[t] = sum(g["w"] * ((g["def_epa"] - lg_def_epa) - 0.65 * adj_off_e.get(g["opp"], 0.0)) for g in glist) / ws
                nxt_op[t] = sum(g["w"] * ((g["pf"] - lg_ppg) - 0.65 * adj_def_p.get(g["opp"], 0.0)) for g in glist) / ws
                nxt_dp[t] = sum(g["w"] * ((g["pa"] - lg_ppg) - 0.65 * adj_off_p.get(g["opp"], 0.0)) for g in glist) / ws
            m_oe = sum(nxt_oe.values()) / len(valid_teams)
            m_de = sum(nxt_de.values()) / len(valid_teams)
            m_op = sum(nxt_op.values()) / len(valid_teams)
            m_dp = sum(nxt_dp.values()) / len(valid_teams)
            adj_off_e = {t: nxt_oe[t] - m_oe for t in valid_teams}
            adj_def_e = {t: nxt_de[t] - m_de for t in valid_teams}
            adj_off_p = {t: nxt_op[t] - m_op for t in valid_teams}
            adj_def_p = {t: nxt_dp[t] - m_dp for t in valid_teams}

        ranked_list = []
        base_team_ppg = MODEL_TOTAL_INTERCEPT / 2.0  # ~21.493
        for t in valid_teams:
            d = agg[t]
            gp = d["games"]
            # Bayesian sample-size shrinkage: kills raw-EPA over-dispersion (Model std ~6.8 vs Vegas 6.7)
            shrink_sp = gp / (gp + 3.5)
            shrink_tot = gp / (gp + 2.5)

            off_epa_pp = adj_off_e[t] * shrink_sp
            def_epa_pp = adj_def_e[t] * shrink_sp
            net_epa_pp = off_epa_pp - def_epa_pp

            off_pace = d["w_off_plays"] / d["w_sum"]
            def_pace = d["w_def_plays"] / d["w_sum"]
            pace_pg = round(max(50.0, min(78.0, 0.60 * off_pace + 0.40 * def_pace)), 1)

            to_margin_pg = (d["takeaways"] - d["giveaways"]) / gp
            to_reg = max(-0.85, min(0.85, -0.35 * to_margin_pg))
            rz_dvoa = max(-0.25, min(0.25, def_epa_pp * 1.45))

            rec_out = {
                "net_epa_per_play": round(net_epa_pp, 4),
                "off_epa_per_play": round(off_epa_pp, 4),
                "def_epa_per_play": round(def_epa_pp, 4),
                "pace_pg": pace_pg,
                "to_reg": round(to_reg, 2),
                "rz_dvoa": round(rz_dvoa, 3),
                "games_played": gp
            }
            if pts_reliable and d["has_pts"] >= max(1, gp - 1):
                rec_out["adj_off_ppg"] = round(max(10.0, min(38.0, base_team_ppg + adj_off_p[t] * shrink_tot)), 2)
                rec_out["adj_def_ppg"] = round(max(10.0, min(38.0, base_team_ppg + adj_def_p[t] * shrink_tot)), 2)

            team_stats[f"code:{t}"] = rec_out
            ranked_list.append((net_epa_pp, f"code:{t}"))

        ranked_list.sort(reverse=True)
        for rank_idx, (_, key) in enumerate(ranked_list, start=1):
            team_stats[key]["epa_rank"] = rank_idx

        print(f"[nflverse Live {season_year} v241] Loaded SOS+Recency+Shrunk EPA, Pace & Scoring for {len(ranked_list)} NFL teams (max_wk={max_wk}).")
    except Exception as e:
        print(f"[nflverse Notice] Live fetch skipped ({e}); falling back to registry.")
    return team_stats

def _download_sdv_csv_text(release_tag, season_year, fallback_names):
    """Dynamically resolves the exact .csv or .csv.gz asset URL from SportsDataverse GitHub releases
    (zero API key needed) and transparently gunzips compressed feeds."""
    candidate_urls = []
    try:
        api_url = f"https://api.github.com/repos/sportsdataverse/sportsdataverse-data/releases/tags/{release_tag}"
        r_meta = requests.get(api_url, headers=HEADERS, timeout=10)
        if r_meta.status_code == 200:
            assets = r_meta.json().get("assets", [])
            yr_str = str(season_year)
            csv_assets = [a for a in assets if yr_str in (a.get("name") or "") and (a.get("name") or "").endswith((".csv", ".csv.gz"))]
            # Prefer plain .csv first, then .csv.gz
            csv_assets.sort(key=lambda a: 0 if (a.get("name") or "").endswith(".csv") else 1)
            for a in csv_assets:
                dl = a.get("browser_download_url")
                if dl:
                    candidate_urls.append(dl)
    except Exception:
        pass

    for fname in fallback_names:
        url = f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/{release_tag}/{fname}"
        if url not in candidate_urls:
            candidate_urls.append(url)

    for dl_url in candidate_urls:
        try:
            resp = requests.get(dl_url, headers=HEADERS, timeout=22)
            if resp.status_code == 200 and len(resp.content) > 250:
                raw_bytes = resp.content
                if dl_url.endswith(".gz") or raw_bytes[:2] == b"\x1f\x8b":
                    raw_bytes = gzip.decompress(raw_bytes)
                text = raw_bytes.decode("utf-8", errors="replace")
                if len(text) > 500 and "," in text[:500]:
                    return text, dl_url
        except Exception:
            continue
    return None, None

def _is_verified_fbs_team(norm_name, school_name, abbr, fbs_standings_map=None):
    """Strict 138-team FBS membership check (ESPN Group 80 standings + verified NCAA_TEAM_REGISTRY)
    so FCS teams NEVER pollute FBS mean-centering or Tier 6."""
    if norm_name in ELITE_FCS_KEYWORDS or any(kw in norm_name for kw in ELITE_FCS_KEYWORDS):
        return False
    if fbs_standings_map:
        if norm_name in fbs_standings_map:
            return True
        if school_name and f"school:{school_name}" in fbs_standings_map:
            return True
        if abbr and f"code:{abbr}" in fbs_standings_map:
            return True
        # Safe mascot drop against standings keys
        toks = norm_name.split()
        if len(toks) >= 2:
            for dn in (1, 2):
                if len(toks) - dn >= 1:
                    cand = " ".join(toks[:-dn])
                    if cand in fbs_standings_map:
                        return True
        # If ESPN Group 80 standings loaded >= 120 FBS programs, trust it as authoritative
        st_count = sum(1 for k in fbs_standings_map if not k.startswith(("code:", "school:")))
        if st_count >= 120:
            # Also allow verified non-FCS teams in NCAA_TEAM_REGISTRY
            for reg_nm, reg_m in NCAA_TEAM_REGISTRY.items():
                if reg_m.get("epa", 0.0) <= -0.50:
                    continue  # skip hardcoded FCS entries (Wofford, Chattanooga, Samford, Tenn Tech)
                if normalize_team_key(reg_nm) == norm_name or (abbr and reg_m.get("code") == abbr):
                    return True
            return False
    # Fallback if standings unavailable: check non-FCS registry entries
    for reg_nm, reg_m in NCAA_TEAM_REGISTRY.items():
        if reg_m.get("epa", 0.0) <= -0.50:
            continue
        if normalize_team_key(reg_nm) == norm_name or (abbr and reg_m.get("code") == abbr):
            return True
    return True


def fetch_sportsdataverse_cfb_live_epa(season_year=2026, fbs_standings_map=None):
    """
    v241 QUANT CORE REVAMP — Pure On-Field 2026 NCAA FBS Rating & Scoring-Pace Engine (ZERO ESPN FPI):
      1. STRICT 138-Team FBS Filter BEFORE SOS & mean-centering (FCS opponents receive a calibrated
         fixed -16.5 pt SOS offset and NEVER enter the FBS mean or Tier 6 pool).
      2. Exponential recency weighting (last 4-5 games weighted ~1.6x over September cupcakes).
      3. Composite Spread Rating: 60% 3-Pass SOS Capped Scoring Margin (±28 cap) + 40% SOS YPP/EPA,
         restoring realistic 20–32 pt separation on elite favorites vs mid/lower FBS opponents.
      4. Real Team Pace (plays/game) + 3-Pass SOS Off/Def PPG (adj_off_ppg, adj_def_ppg) so NCAA
         Over/Unders reflect real scoring environments (34–75 pts) instead of cancelling out at 51.5.
    """
    cfb_map = {}

    def _norm_row(row):
        return {re.sub(r"[^a-z0-9]", "", (k or "").lower()): v for k, v in row.items() if k}

    def _fval(nrow, *norm_keys):
        for k in norm_keys:
            v = nrow.get(k)
            if v not in (None, "", "NA", "NaN", "None", "null"):
                s = str(v).strip()
                if "-" in s and not s.startswith("-"):
                    continue
                try:
                    val = float(s)
                    if not math.isnan(val) and not math.isinf(val):
                        return val
                except (ValueError, TypeError):
                    pass
        return None

    def _extract_team_name(nrow):
        for k in ("teamdisplayname", "teamname", "team", "school", "displayname", "teamshortdisplayname", "teamlocation"):
            val = (nrow.get(k) or "").strip()
            if val:
                return val
        return ""

    def _extract_school_loc(nrow):
        for k in ("teamlocation", "school", "teamshortdisplayname"):
            val = (nrow.get(k) or "").strip()
            if val:
                return val
        return ""

    def _extract_abbr(nrow):
        for k in ("teamabbreviation", "abbreviation", "teamabbr", "abbr"):
            val = (nrow.get(k) or "").strip().upper()
            if val:
                return ESPN_CODE_MAP.get(val, val)
        return ""

    def _extract_date_key(nrow):
        for k in ("gamedate", "gamedatetime", "date", "startdate", "week"):
            v = (nrow.get(k) or "").strip()
            if v:
                return v[:10]
        return ""

    def _enrich_standings_ppg(norm_k, school_k, abbr):
        if not fbs_standings_map:
            return None, None
        st = fbs_standings_map.get(norm_k) or (fbs_standings_map.get(f"school:{school_k}") if school_k else None) or (fbs_standings_map.get(f"code:{abbr}") if abbr else None)
        if st and st.get("ppg_for") is not None and st.get("ppg_against") is not None:
            return float(st["ppg_for"]), float(st["ppg_against"])
        return None, None

    def _validate_and_index(ranked_entries, source_label):
        if len(ranked_entries) < 60:
            return False
        non_zero = sum(1 for x in ranked_entries if abs(x[0]) > 0.0005)
        if non_zero < int(len(ranked_entries) * 0.70):
            print(f"[SDV Sanity Guard REJECTED {source_label}] Only {non_zero}/{len(ranked_entries)} teams had non-zero Net EPA.")
            return False
        ranked_entries.sort(key=lambda x: x[0], reverse=True)
        total_n = len(ranked_entries)
        for idx, (_, norm_k, school_k, abbr, entry) in enumerate(ranked_entries, start=1):
            entry["epa_rank"] = idx
            entry["epa_pool_size"] = total_n
            cfb_map[norm_k] = entry
            if school_k:
                cfb_map[f"school:{school_k}"] = entry
            if abbr:
                cfb_map[f"code:{abbr}"] = entry
        return True

    # 1. Primary: SportsDataverse Team Box Scores CSV/GZ (contains full game pairs, points, yards, plays, dates, turnovers!)
    #    Note: We also check adv_team if available, but team_box has complete FBS game-by-game points + plays + YPP!
    try:
        box_text, box_src = _download_sdv_csv_text(
            "espn_cfb_team_box", season_year,
            [f"team_box_{season_year}.csv", f"team_box_{season_year}.csv.gz", f"espn_cfb_team_box_{season_year}.csv", f"espn_cfb_team_box_{season_year}.csv.gz"]
        )
        if box_text:
            reader = csv.DictReader(io.StringIO(box_text))
            box_headers_preview = (reader.fieldnames or [])[:25]
            by_game = {}
            for raw_row in reader:
                nrow = _norm_row(raw_row)
                gid_b = (nrow.get("gameid") or nrow.get("id") or "").strip()
                t_name = _extract_team_name(nrow)
                if not gid_b or not t_name:
                    continue

                ypp_direct = _fval(nrow, "yardsperplay", "ypp", "avgydsperplay")
                yds = _fval(nrow, "totalyards", "nettotalyards", "offenseyards", "yards")
                if yds is None or yds <= 0:
                    py = _fval(nrow, "netpassingyards", "passingyards", "passyards") or 0.0
                    ry = _fval(nrow, "rushingyards", "rushyards") or 0.0
                    yds = py + ry

                plays = _fval(nrow, "totaloffensiveplays", "scrimmageplays", "totalplays", "offensiveplays", "plays")
                plays_parsed = bool(plays is not None and 25.0 <= plays <= 120.0)
                if not plays_parsed:
                    ratt = _fval(nrow, "rushingattempts", "rushattempts", "carries") or 0.0
                    patt = _fval(nrow, "passingattempts", "passattempts") or 0.0
                    if patt == 0.0:
                        ca_str = str(nrow.get("completionattempts") or nrow.get("completionsattempts") or "").strip()
                        ca_parts = re.split(r"[-/]", ca_str)
                        if len(ca_parts) >= 2:
                            try:
                                patt = float(ca_parts[1].strip())
                            except Exception:
                                patt = 0.0
                    if ratt >= 5.0 and patt >= 5.0 and 35.0 <= (ratt + patt) <= 120.0:
                        plays = ratt + patt
                        plays_parsed = True
                    else:
                        plays = 68.5

                if ypp_direct is not None and 1.5 <= ypp_direct <= 14.0:
                    ypp_val = ypp_direct
                elif yds is not None and yds > 20.0:
                    ypp_val = yds / max(20.0, plays)
                else:
                    continue

                score_val = _fval(nrow, "teamscore", "points", "score", "totalpoints")
                opp_score_val = _fval(nrow, "opponentteamscore", "opponentscore", "pointsallowed")
                tos = _fval(nrow, "turnovers", "totalturnovers", "giveaways") or 0.0
                norm_k = normalize_team_key(t_name)
                school_k = normalize_team_key(_extract_school_loc(nrow))
                abbr = _extract_abbr(nrow)
                is_fbs_flag = _is_verified_fbs_team(norm_k, school_k, abbr, fbs_standings_map)

                by_game.setdefault(gid_b, []).append({
                    "norm": norm_k,
                    "school": school_k,
                    "abbr": abbr,
                    "is_fbs": is_fbs_flag,
                    "ypp": ypp_val,
                    "plays": plays,
                    "plays_parsed": plays_parsed,
                    "score": score_val,
                    "opp_score": opp_score_val,
                    "tos": tos,
                    "date_k": _extract_date_key(nrow)
                })

            # Build per-FBS-team chronological game logs (FCS teams NEVER enter FBS pool!)
            games_by_fbs = {}
            meta_by_fbs = {}
            for gid_b, sides in by_game.items():
                if len(sides) != 2:
                    continue
                for i_s in (0, 1):
                    me_s = sides[i_s]
                    opp_s = sides[1 - i_s]
                    if not me_s["is_fbs"]:
                        continue
                    nk = me_s["norm"]
                    meta_by_fbs.setdefault(nk, {"school": me_s["school"], "abbr": me_s["abbr"]})
                    if me_s["abbr"] and not meta_by_fbs[nk]["abbr"]:
                        meta_by_fbs[nk]["abbr"] = me_s["abbr"]

                    pf = me_s["score"]
                    pa = opp_s["score"] if opp_s["score"] is not None else me_s["opp_score"]
                    has_sc = (pf is not None and pa is not None and 0.0 <= pf <= 110.0 and 0.0 <= pa <= 110.0)

                    # Soft-cap extreme blowout margin at ±28 pts to strip garbage time
                    if has_sc:
                        raw_m = pf - pa
                        cap_m = max(-28.0, min(28.0, raw_m))
                        adj_pf, adj_pa = pf, pa
                        if raw_m != cap_m:
                            ex = (raw_m - cap_m) * 0.5
                            adj_pf = max(0.0, pf - ex)
                            adj_pa = max(0.0, pa + ex)
                        # Cap single-game total gently to [10, 86] so 77-0 FCS games don't blow up totals
                        tot_g = adj_pf + adj_pa
                        if tot_g > 86.0:
                            sc_f = 86.0 / tot_g
                            adj_pf *= sc_f
                            adj_pa *= sc_f
                    else:
                        adj_pf = adj_pa = cap_m = None

                    games_by_fbs.setdefault(nk, []).append({
                        "opp": opp_s["norm"],
                        "opp_fbs": opp_s["is_fbs"],
                        "off_ypp": me_s["ypp"],
                        "def_ypp": opp_s["ypp"],
                        "off_plays": me_s["plays"],
                        "def_plays": opp_s["plays"],
                        "plays_parsed": me_s["plays_parsed"],
                        "pf": adj_pf,
                        "pa": adj_pa,
                        "margin": cap_m,
                        "has_sc": has_sc,
                        "to_diff": opp_s["tos"] - me_s["tos"],
                        "date_k": me_s["date_k"] or gid_b
                    })

            # Filter to FBS teams with >= 2 games and assign exponential recency weights (recent games ~1.6x)
            valid_fbs = []
            for nk, glist in games_by_fbs.items():
                if len(glist) < 2:
                    continue
                glist.sort(key=lambda g: g["date_k"])
                n_g = len(glist)
                for gi, g in enumerate(glist):
                    # Latest game = weight 1.0; 10 games ago = 0.87^10 (~0.25) -> last 4 games carry heavy signal
                    g["w"] = 0.87 ** (n_g - 1 - gi)
                valid_fbs.append(nk)

            if len(valid_fbs) >= 60:
                # League averages strictly across FBS-vs-FBS games (ZERO FCS skew!)
                fbs_ypp_vals, fbs_pf_vals = [], []
                for nk in valid_fbs:
                    for g in games_by_fbs[nk]:
                        if g["opp_fbs"]:
                            fbs_ypp_vals.append(g["off_ypp"])
                            if g["has_sc"]:
                                fbs_pf_vals.append(g["pf"])

                lg_ypp = (sum(fbs_ypp_vals) / len(fbs_ypp_vals)) if fbs_ypp_vals else 5.65
                has_box_scores = (len(fbs_pf_vals) >= 200)
                lg_ppg = (sum(fbs_pf_vals) / len(fbs_pf_vals)) if has_box_scores else (NCAA_TOTAL_INTERCEPT / 2.0)

                # Fixed calibrated FCS opponent offsets (never enter FBS mean; prevent cupcake inflation!)
                FCS_OFF_YPP_DEV = -1.25   # FCS offense is ~1.25 YPP below average FBS
                FCS_DEF_YPP_DEV = +1.35   # FCS defense allows ~1.35 YPP more than average FBS
                FCS_OFF_PPG_DEV = -9.5    # FCS scores ~9.5 pts less vs avg FBS
                FCS_DEF_PPG_DEV = +11.5   # FCS allows ~11.5 pts more vs avg FBS

                # Initialize 3-pass SOS ratings
                adj_oy = {}
                adj_dy = {}
                adj_op = {}
                adj_dp = {}
                for nk in valid_fbs:
                    gl = games_by_fbs[nk]
                    ws = sum(g["w"] for g in gl) or 1.0
                    adj_oy[nk] = sum(g["w"] * (g["off_ypp"] - lg_ypp) for g in gl) / ws
                    adj_dy[nk] = sum(g["w"] * (g["def_ypp"] - lg_ypp) for g in gl) / ws
                    if has_box_scores:
                        sc_gl = [g for g in gl if g["has_sc"]]
                        ws_s = sum(g["w"] for g in sc_gl) or 1.0
                        adj_op[nk] = sum(g["w"] * (g["pf"] - lg_ppg) for g in sc_gl) / ws_s if sc_gl else 0.0
                        adj_dp[nk] = sum(g["w"] * (g["pa"] - lg_ppg) for g in sc_gl) / ws_s if sc_gl else 0.0
                    else:
                        adj_op[nk] = adj_dp[nk] = 0.0

                # 3-Pass Iterative Opponent-Adjusted SOS (FBS-only centering!)
                for _ in range(3):
                    n_oy, n_dy, n_op, n_dp = {}, {}, {}, {}
                    for nk in valid_fbs:
                        gl = games_by_fbs[nk]
                        ws = sum(g["w"] for g in gl) or 1.0
                        oy_acc = dy_acc = op_acc = dp_acc = 0.0
                        ws_s = 0.0
                        for g in gl:
                            op = g["opp"]
                            opp_dy = adj_dy.get(op, 0.0) if g["opp_fbs"] else FCS_DEF_YPP_DEV
                            opp_oy = adj_oy.get(op, 0.0) if g["opp_fbs"] else FCS_OFF_YPP_DEV
                            oy_acc += g["w"] * ((g["off_ypp"] - lg_ypp) - 0.72 * opp_dy)
                            dy_acc += g["w"] * ((g["def_ypp"] - lg_ypp) - 0.72 * opp_oy)
                            if has_box_scores and g["has_sc"]:
                                opp_dp = adj_dp.get(op, 0.0) if g["opp_fbs"] else FCS_DEF_PPG_DEV
                                opp_op = adj_op.get(op, 0.0) if g["opp_fbs"] else FCS_OFF_PPG_DEV
                                op_acc += g["w"] * ((g["pf"] - lg_ppg) - 0.72 * opp_dp)
                                dp_acc += g["w"] * ((g["pa"] - lg_ppg) - 0.72 * opp_op)
                                ws_s += g["w"]
                        n_oy[nk] = oy_acc / ws
                        n_dy[nk] = dy_acc / ws
                        n_op[nk] = (op_acc / ws_s) if ws_s > 0 else 0.0
                        n_dp[nk] = (dp_acc / ws_s) if ws_s > 0 else 0.0

                    m_oy = sum(n_oy.values()) / len(valid_fbs)
                    m_dy = sum(n_dy.values()) / len(valid_fbs)
                    m_op = sum(n_op.values()) / len(valid_fbs)
                    m_dp = sum(n_dp.values()) / len(valid_fbs)
                    adj_oy = {k: v - m_oy for k, v in n_oy.items()}
                    adj_dy = {k: v - m_dy for k, v in n_dy.items()}
                    adj_op = {k: v - m_op for k, v in n_op.items()}
                    adj_dp = {k: v - m_dp for k, v in n_dp.items()}

                ranked = []
                base_team_ppg = NCAA_TOTAL_INTERCEPT / 2.0  # ~25.725
                for nk in valid_fbs:
                    gl = games_by_fbs[nk]
                    gp = len(gl)
                    ws = sum(g["w"] for g in gl) or 1.0
                    meta_i = meta_by_fbs[nk]

                    # Real Team Pace (plays/game)
                    parsed_gl = [g for g in gl if g["plays_parsed"]]
                    if parsed_gl:
                        ws_p = sum(g["w"] for g in parsed_gl) or 1.0
                        off_pace = sum(g["w"] * g["off_plays"] for g in parsed_gl) / ws_p
                        def_pace = sum(g["w"] * g["def_plays"] for g in parsed_gl) / ws_p
                        pace_pg = round(max(54.0, min(86.0, 0.60 * off_pace + 0.40 * def_pace)), 1)
                    else:
                        pace_pg = 68.5

                    # Bayesian shrinkage on sample size
                    shrink = gp / (gp + 2.2)

                    # Pure YPP -> EPA/play (~0.105 EPA per 1.0 YPP -> ~6.5 pts/game per 1.0 YPP diff)
                    ypp_off_epa = adj_oy[nk] * 0.105 * shrink
                    ypp_def_epa = adj_dy[nk] * 0.105 * shrink

                    # Scoring -> EPA/play equivalent (1.0 SOS PPG / 62.32 plays = 0.016046 EPA/play)
                    if has_box_scores:
                        off_ppg_dev = adj_op[nk] * shrink
                        def_ppg_dev = adj_dp[nk] * shrink
                    else:
                        st_pf, st_pa = _enrich_standings_ppg(nk, meta_i["school"], meta_i["abbr"])
                        if st_pf is not None and st_pa is not None:
                            off_ppg_dev = (st_pf - base_team_ppg) * 0.72 * shrink
                            def_ppg_dev = (st_pa - base_team_ppg) * 0.72 * shrink
                        else:
                            off_ppg_dev = ypp_off_epa * 62.32
                            def_ppg_dev = ypp_def_epa * 62.32

                    sc_off_epa = off_ppg_dev / (GOLDEN_PLAY_SCALER * GOLDEN_RATIO_PHI)
                    sc_def_epa = def_ppg_dev / (GOLDEN_PLAY_SCALER * GOLDEN_RATIO_PHI)

                    # Composite Off/Def EPA: 60% SOS Capped Scoring + 40% SOS YPP Efficiency
                    off_epa_pp = (0.60 * sc_off_epa) + (0.40 * ypp_off_epa)
                    def_epa_pp = (0.60 * sc_def_epa) + (0.40 * ypp_def_epa)
                    net_epa_pp = off_epa_pp - def_epa_pp

                    adj_off_ppg = round(max(10.0, min(48.0, base_team_ppg + off_ppg_dev)), 2)
                    adj_def_ppg = round(max(8.0, min(48.0, base_team_ppg + def_ppg_dev)), 2)

                    to_reg = max(-0.85, min(0.85, -0.35 * (sum(g["to_diff"] for g in gl) / gp)))
                    rz_dvoa = max(-0.24, min(0.24, def_epa_pp * 1.45))

                    entry = {
                        "off_epa_per_play": round(off_epa_pp, 4),
                        "def_epa_per_play": round(def_epa_pp, 4),
                        "net_epa_per_play": round(net_epa_pp, 4),
                        "adj_off_ppg": adj_off_ppg,
                        "adj_def_ppg": adj_def_ppg,
                        "pace_pg": pace_pg,
                        "to_reg": round(to_reg, 2),
                        "rz_dvoa": round(rz_dvoa, 3),
                        "games_played": gp,
                        "is_fbs": True
                    }
                    ranked.append((net_epa_pp, nk, meta_i["school"], meta_i["abbr"], entry))

                if _validate_and_index(ranked, "espn_cfb_team_box_v241"):
                    print(f"[SportsDataverse TeamBox {season_year} v241] Loaded FBS-only SOS+Recency Composite (60% Score / 40% YPP) + Pace for {len(ranked)} FBS teams (has_box_scores={has_box_scores}, ZERO FCS pollution).")
                    return cfb_map
            else:
                print(f"[SportsDataverse team_box Schema Notice] Only {len(valid_fbs)} FBS teams parsed. Headers: {box_headers_preview}")
    except Exception as e:
        print(f"[SportsDataverse team_box Notice] {e}")

    print("[SportsDataverse Notice] Live CFB release unavailable; using verified standings PPG / registry baselines (ZERO ESPN FPI).")
    return cfb_map


def apply_ncaa_six_stage_tiering(cfb_map, poll_map=None):
    """
    v241 SMOOTH MONOTONIC FBS CALIBRATION (KILLS THE BROKEN TIER-6 STEP-CLIFF!):
      - Keeps fbs_tier (1..6) & fbs_tier_label metadata intact for the 13-Module Dossier.
      - Tier 1 (Ranks 1–35 + any live AP/CFP Top-25): 100% full individual SOS composite rating.
      - Ranks 36–138: Smooth continuous shrinkage (0% at #35 ramping smoothly to 16% at #138 toward
        a local 11-team sliding neighborhood mean) — ZERO discontinuous cliffs between #100 and #102!
    """
    if not cfb_map:
        return cfb_map

    unique_by_id = {}
    keys_by_id = {}
    for k, entry in cfb_map.items():
        if not isinstance(entry, dict):
            continue
        eid = id(entry)
        unique_by_id[eid] = entry
        keys_by_id.setdefault(eid, []).append(k)

    teams = list(unique_by_id.values())
    if len(teams) < 40:
        return cfb_map

    teams.sort(key=lambda e: float(e.get("net_epa_per_play", 0.0)), reverse=True)
    total_n = len(teams)

    TIER_BANDS = [
        (1, 35,  "T1 (1-35)"),
        (2, 50,  "T2 (36-50)"),
        (3, 65,  "T3 (51-65)"),
        (4, 80,  "T4 (66-80)"),
        (5, 100, "T5 (81-100)"),
        (6, 999, "T6 (101-138)"),
    ]

    raw_offs = [float(e.get("off_epa_per_play", 0.0)) for e in teams]
    raw_defs = [float(e.get("def_epa_per_play", 0.0)) for e in teams]
    t1_cnt = 0

    for idx0, entry in enumerate(teams):
        rank_idx = idx0 + 1
        is_poll_top25 = False
        if poll_map:
            for lk in keys_by_id.get(id(entry), []):
                clean_lk = lk[7:] if lk.startswith("school:") else lk
                prk = poll_map.get(lk) or poll_map.get(clean_lk)
                if prk and int(prk) <= 25:
                    is_poll_top25 = True
                    break

        assigned_tier, assigned_lbl = 6, "T6 (101-138)"
        if is_poll_top25 or rank_idx <= 35:
            assigned_tier, assigned_lbl = 1, "T1 (1-35)"
            t1_cnt += 1
        else:
            for t_num, max_rk, lbl in TIER_BANDS:
                if rank_idx <= max_rk:
                    assigned_tier, assigned_lbl = t_num, lbl
                    break

        entry["raw_sos_net_epa"] = round(float(entry.get("net_epa_per_play", 0.0)), 4)
        entry["fbs_tier"] = assigned_tier
        entry["fbs_tier_label"] = assigned_lbl

        # Smooth monotonic local-neighborhood shrinkage for ranks > 35 (ZERO step cliffs!)
        if assigned_tier > 1:
            # Ramp shrinkage smoothly from 0.04 at #36 up to 0.18 at #138
            frac = min(1.0, max(0.0, (rank_idx - 35) / max(1.0, float(total_n - 35))))
            w_smooth = 0.04 + (0.14 * frac)
            lo_i = max(0, idx0 - 5)
            hi_i = min(total_n, idx0 + 6)
            nb_off = sum(raw_offs[lo_i:hi_i]) / (hi_i - lo_i)
            nb_def = sum(raw_defs[lo_i:hi_i]) / (hi_i - lo_i)
            g_off = ((1.0 - w_smooth) * raw_offs[idx0]) + (w_smooth * nb_off)
            g_def = ((1.0 - w_smooth) * raw_defs[idx0]) + (w_smooth * nb_def)
            g_net = g_off - g_def
            entry["off_epa_per_play"] = round(g_off, 4)
            entry["def_epa_per_play"] = round(g_def, 4)
            entry["net_epa_per_play"] = round(g_net, 4)
            entry["rz_dvoa"] = round(max(-0.24, min(0.24, g_def * 1.45)), 3)

    teams.sort(key=lambda e: float(e.get("net_epa_per_play", 0.0)), reverse=True)
    for idx, e in enumerate(teams, start=1):
        e["epa_rank"] = idx
        e["epa_pool_size"] = total_n

    print(f"[NCAA Smooth Calibration v241] Calibrated {total_n} FBS programs (T1 exact: {t1_cnt}, T2-T6 smooth monotonic: {total_n - t1_cnt}, ZERO step cliffs).")
    return cfb_map

def parse_record_games(record_str):
    """Parses an ESPN W-L or W-L-T string (e.g. '8-2', '7-2-1') into (wins, losses, ties, gp)."""
    if not record_str or not isinstance(record_str, str):
        return None
    m = re.match(r"^\s*(\d+)\s*-\s*(\d+)(?:\s*-\s*(\d+))?\s*$", record_str)
    if not m:
        return None
    w = int(m.group(1))
    l = int(m.group(2))
    t = int(m.group(3)) if m.group(3) else 0
    return (w, l, t, w + l + t)

def fetch_espn_standings(league="NFL"):
    """
    Pulls live 2026 ESPN Standings (avgPointsFor/Against, overall record W-L, gamesPlayed, winPercent, streak).
    Safeguards against ESPN college-football duplicate stat names (where conference/home/road splits share
    'wins'/'losses' or omit 'gamesPlayed') and enforces strict physical PPG bounds [8.0, 55.0].
    """
    if league == "NFL":
        url = "https://site.api.espn.com/apis/v2/sports/football/nfl/standings"
    else:
        url = "https://site.api.espn.com/apis/v2/sports/football/college-football/standings?group=80"

    standings_map = {}

    def walk_node(node):
        if not isinstance(node, dict):
            return
        st = node.get("standings", {})
        for ent in st.get("entries", []):
            team = ent.get("team", {})
            dname = team.get("displayName") or team.get("name") or ""
            abbr = ESPN_CODE_MAP.get((team.get("abbreviation") or "").upper(), (team.get("abbreviation") or "").upper())
            if not dname:
                continue

            # Keep FIRST occurrence per stat name (ESPN lists overall before conference/split duplicates)
            # and also parse explicit overall record string ('overall' / type=='total') for true full-season GP
            smap = {}
            overall_parsed = None
            max_record_gp = 0
            for s in ent.get("stats", []):
                sname = s.get("name", "")
                stype = (s.get("type") or "").lower()
                disp = s.get("summary") or s.get("displayValue") or ""

                if sname.lower() == "overall" or stype == "total":
                    parsed = parse_record_games(disp)
                    if parsed and parsed[3] > 0:
                        overall_parsed = parsed

                # Track largest W-L string as a secondary lower bound on games played
                if sname.lower() in ("overall", "total"):
                    p2 = parse_record_games(disp)
                    if p2:
                        max_record_gp = max(max_record_gp, p2[3])

                if sname and sname not in smap and s.get("value") is not None:
                    try:
                        smap[sname] = float(s["value"])
                    except (ValueError, TypeError):
                        pass

            if overall_parsed:
                wins, losses, ties, rec_gp = overall_parsed
            else:
                wins = smap.get("wins", 0.0)
                losses = smap.get("losses", 0.0)
                ties = smap.get("ties", 0.0)
                rec_gp = wins + losses + ties

            gp = max(1.0, float(smap.get("gamesPlayed", 0.0)), float(rec_gp), float(max_record_gp))
            pf = smap.get("pointsFor", 0.0)
            pa = smap.get("pointsAgainst", 0.0)

            # Prefer ESPN's direct per-game averages when present; otherwise divide season totals by true overall GP
            raw_avg_pf = smap.get("avgPointsFor")
            raw_avg_pa = smap.get("avgPointsAgainst")

            if raw_avg_pf is not None and 8.0 <= raw_avg_pf <= 55.0:
                ppg_for = round(raw_avg_pf, 2)
            elif pf > 0 and gp >= 3:
                cand_pf = round(pf / gp, 2)
                ppg_for = cand_pf if (8.0 <= cand_pf <= 55.0) else None
            else:
                ppg_for = None

            if raw_avg_pa is not None and 8.0 <= raw_avg_pa <= 55.0:
                ppg_against = round(raw_avg_pa, 2)
            elif pa > 0 and gp >= 3:
                cand_pa = round(pa / gp, 2)
                ppg_against = cand_pa if (8.0 <= cand_pa <= 55.0) else None
            else:
                ppg_against = None

            # Final sanity pair check: never emit half-valid PPG or impossible scoring paces
            if ppg_for is None or ppg_against is None:
                ppg_for = None
                ppg_against = None

            win_pct = smap.get("winPercent", wins / gp)
            if overall_parsed and gp > 0:
                win_pct = wins / gp
            streak_val = smap.get("streak", 0.0)
            active_win_streak = int(streak_val) if streak_val > 0 else 0

            point_diff_pg = round(ppg_for - ppg_against, 2) if (ppg_for is not None and ppg_against is not None) else (
                round((pf - pa) / gp, 2) if (gp >= 3 and (pf > 0 or pa > 0)) else 0.0
            )

            rec = {
                "games_played": int(gp),
                "win_pct": round(max(0.05, min(0.95, win_pct)), 3),
                "active_win_streak": active_win_streak,
                "ppg_for": ppg_for,
                "ppg_against": ppg_against,
                "point_diff_pg": point_diff_pg,
                "is_fbs": True
            }
            standings_map[normalize_team_key(dname)] = rec
            if abbr:
                standings_map[f"code:{abbr}"] = rec

        for child in node.get("children", []):
            walk_node(child)

    try:
        resp = requests.get(url, headers=HEADERS, timeout=14)
        if resp.status_code == 200:
            walk_node(resp.json())
            valid_ppg = sum(1 for k, v in standings_map.items() if not k.startswith("code:") and v.get("ppg_for") is not None)
            total_tm = sum(1 for k in standings_map if not k.startswith("code:"))
            print(f"[ESPN Standings {league}] Loaded {total_tm} teams ({valid_ppg} with verified PPG in [8, 55]).")
    except Exception as e:
        print(f"[ESPN Standings {league} Notice] {e}")

    return standings_map

def fetch_espn_ncaa_rankings():
    """Pulls live weekly CFP / AP Top-25 poll_rank for NCAA M13 divergence & Ranked board filter."""
    url = "https://site.api.espn.com/apis/site/v2/sports/football/college-football/rankings"
    poll_map = {}
    ranked_names = []
    try:
        resp = requests.get(url, headers=HEADERS, timeout=12)
        if resp.status_code != 200:
            return poll_map, ranked_names
        rankings = resp.json().get("rankings", [])
        if not rankings:
            return poll_map, ranked_names

        # Prefer CFP Poll if active in November, else AP Top 25
        chosen = next((r for r in rankings if "playoff" in (r.get("name", "").lower())), None) or \
                 next((r for r in rankings if "ap" in (r.get("name", "").lower())), rankings[0])

        for item in chosen.get("ranks", []):
            rk = int(item.get("current", 0) or 0)
            team = item.get("team", {})
            loc = team.get("location", "")
            nick = team.get("name", "")
            full_nm = f"{loc} {nick}".strip() if loc and nick else (team.get("displayName") or loc or nick)
            abbr = (team.get("abbreviation") or "").upper()
            if rk > 0 and full_nm:
                ranked_names.append(full_nm)
                poll_map[normalize_team_key(full_nm)] = rk
                if abbr:
                    poll_map[f"code:{abbr}"] = rk
        print(f"[ESPN Rankings NCAA] Loaded {len(ranked_names)} live Top-25 teams ({chosen.get('name', 'Poll')}).")
    except Exception as e:
        print(f"[ESPN Rankings Notice] {e}")
    return poll_map, ranked_names

def fetch_espn_game_injuries(event_id, league="NFL"):
    """
    Pulls live ESPN game summary injury report for an upcoming game.
    Computes realistic qb_replacement_delta (negative pts = missing starters),
    lt_or_rb_pass_pro_out flag (for M5 Sack-Trauma), and human-readable injuries_summary.
    """
    sport_path = "nfl" if league == "NFL" else "college-football"
    url = f"https://site.api.espn.com/apis/site/v2/sports/football/{sport_path}/summary?event={event_id}"
    out_by_abbr = {}

    POS_WEIGHTS = {
        "QB": 3.50,
        "OT": 0.90, "LT": 1.00, "RT": 0.85, "T": 0.85,
        "OG": 0.45, "G": 0.45, "C": 0.55, "OL": 0.50,
        "CB": 0.70, "DB": 0.45, "S": 0.45, "FS": 0.45, "SS": 0.45,
        "DE": 0.65, "EDGE": 0.75, "OLB": 0.55, "LB": 0.45, "ILB": 0.45, "DT": 0.45, "DL": 0.45,
        "WR": 0.60, "TE": 0.45, "RB": 0.50
    }

    try:
        resp = requests.get(url, headers=HEADERS, timeout=8)
        if resp.status_code != 200:
            return out_by_abbr
        data = resp.json()
        for team_block in data.get("injuries", []):
            t_info = team_block.get("team", {})
            abbr = ESPN_CODE_MAP.get((t_info.get("abbreviation") or "").upper(), (t_info.get("abbreviation") or "").upper())
            if not abbr:
                continue

            total_impact = 0.0
            pass_pro_compromised = False
            qb_out_count = 0
            qb_outs = []
            ot_out_eff = 0.0
            iol_out_eff = 0.0
            ol_out_names = []
            kicker_out_name = ""
            kicker_out_status = ""
            key_outs = []
            all_player_outs = []

            for inj in team_block.get("injuries", []):
                status = (inj.get("status") or "").strip().lower()
                det_obj = inj.get("details") or {}
                inj_note_blob = " ".join([
                    str(inj.get("shortComment") or ""),
                    str(inj.get("longComment") or ""),
                    str(det_obj.get("type") or ""),
                    str(det_obj.get("detail") or ""),
                ]).lower()
                is_optout_portal_tag = any(kw in inj_note_blob for kw in (
                    "opt out", "opted out", "opting out", "transfer portal", "entered the portal",
                    "nfl draft", "declared for", "skip bowl", "sit out"
                ))
                if status not in ("out", "doubtful", "injured reserve", "ir", "suspended") and not is_optout_portal_tag:
                    continue
                status_mult = 0.75 if status == "doubtful" else 1.0
                athlete = inj.get("athlete", {})
                pname = athlete.get("displayName") or athlete.get("shortName") or ""
                pos_obj = athlete.get("position") or {}
                pos = (pos_obj.get("abbreviation") or "").upper()

                # BACK-TO-OUR-ROOTS ΔQB-ONLY GUARDRAIL:
                # Non-QB IR/Out players NEVER pollute qb_replacement_delta; OL trench outs tracked separately for matchup-scaled trench drag!
                if pos in ("OT", "LT", "RT", "T"):
                    pass_pro_compromised = True
                    ol_w = 0.50 if status in ("injured reserve", "ir") else ((0.95 if league == "NFL" else 0.618) if status == "doubtful" else 1.0)
                    ot_out_eff += ol_w
                    if pname and len(ol_out_names) < 5:
                        ol_out_names.append(f"{pname} ({pos})")
                elif pos in ("C", "OG", "G", "OL"):
                    ol_w = 0.45 if status in ("injured reserve", "ir") else ((0.95 if league == "NFL" else 0.618) if status == "doubtful" else 1.0)
                    iol_out_eff += ol_w
                    if pname and len(ol_out_names) < 5:
                        ol_out_names.append(f"{pname} ({pos})")
                if pos == "QB":
                    if status in ("out", "injured reserve", "ir"):
                        qb_out_count += 1
                    # v241 ACTIVE-QB SHOCK GUARDRAIL:
                    # Fresh OUT/SUSPENDED starter = full shock (-3.75 NFL / -3.50 NCAA);
                    # Long-term IR QBs are already heavily priced into recency-weighted EPA (damp to -0.85 so backup-QB IR never nukes a team!)
                    if status in ("injured reserve", "ir"):
                        qb_weight = 0.85
                    elif status == "doubtful":
                        qb_weight = 2.40
                    else:
                        qb_weight = 3.75 if league == "NFL" else 3.50
                    qb_outs.append((pname, status, qb_weight))
                    total_impact = max(total_impact, qb_weight)
                if pos in ("K", "PK") and not kicker_out_name:
                    kicker_out_name = pname
                    kicker_out_status = status
                if pname and pos:
                    all_player_outs.append({"name": pname, "pos": pos, "status": status})
                if pos in ("QB", "K", "PK", "OT", "LT", "RT", "T", "G", "OG", "LG", "RG", "C", "CB", "WR", "RB", "TE", "DE", "EDGE", "LB", "ILB", "MLB", "OLB") and len(key_outs) < 8:
                    key_outs.append(f"{pname} ({pos}, {status.upper()})")

            # Strictly QB replacement shock only; kicker net-replacement delta is computed uncapped via P3 * k_fib (0.239084) in v250_core_engine.py!
            capped_delta = round(-min(4.0, total_impact), 2)
            out_by_abbr[abbr] = {
                "qb_replacement_delta": capped_delta,
                "qb_outs": qb_outs,
                "lt_or_rb_pass_pro_out": pass_pro_compromised,
                "ot_out_eff": round(ot_out_eff, 2),
                "iol_out_eff": round(iol_out_eff, 2),
                "ol_out_names": ol_out_names,
                "is_third_string_qb": (qb_out_count >= 2),
                "kicker_out_name": kicker_out_name,
                "kicker_out_status": kicker_out_status,
                "backup_kicker_alert": bool(kicker_out_name),
                "injuries_summary": key_outs,
                "all_player_outs": all_player_outs
            }
    except Exception:
        pass
    return out_by_abbr




def fetch_rotowire_rss_items(sport_codes, now_utc=None, max_age_days=7, limit=60):
    """
    Isolated RotoWire RSS Breaking-Wire adapter (NFL / CFB / CBB).
    Kept as one self-contained function so switching to a licensed commercial wire later is a 1-function swap.
    Returns list of dicts: {player, headline, description, status_hint, published, _pub_ts, _src, _src_tag}.
    """
    ref_now = now_utc or datetime.now(timezone.utc)
    cutoff_ts = (ref_now - timedelta(days=max_age_days)).timestamp()
    codes = [sport_codes] if isinstance(sport_codes, str) else list(sport_codes or [])
    items_out = []
    for sp_code in codes:
        url = f"https://www.rotowire.com/rss/news.php?sport={requests.utils.quote(str(sp_code))}"
        try:
            rr = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (compatible; DixPixNewsBot/1.0)"}, timeout=7)
            if rr.status_code != 200 or "<item>" not in rr.text:
                continue
            for m_item in re.findall(r"(?is)<item>(.*?)</item>", rr.text)[:limit]:
                m_t = re.search(r"(?is)<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", m_item)
                m_d = re.search(r"(?is)<description>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</description>", m_item)
                m_p = re.search(r"(?is)<pubDate>(.*?)</pubDate>", m_item)
                hl = html.unescape(re.sub(r"<[^>]+>", " ", m_t.group(1) if m_t else "")).strip()
                ds = html.unescape(re.sub(r"<[^>]+>", " ", m_d.group(1) if m_d else "")).strip()
                if not hl:
                    continue
                pub_ts = 0.0
                pub_iso = ""
                if m_p:
                    try:
                        pdt = parsedate_to_datetime(m_p.group(1).strip())
                        pdt = pdt.replace(tzinfo=timezone.utc) if pdt.tzinfo is None else pdt.astimezone(timezone.utc)
                        pub_ts = pdt.timestamp()
                        pub_iso = pdt.strftime("%Y-%m-%dT%H:%M:%SZ")
                    except Exception:
                        pass
                if pub_ts > 0.0 and pub_ts < cutoff_ts:
                    continue
                p_name = ""
                action_txt = hl
                if ":" in hl:
                    left_p, right_p = hl.split(":", 1)
                    cand_p = re.sub(r"\s*\([^)]*\)\s*$", "", left_p).strip()
                    if 2 <= len(cand_p.split()) <= 4 and re.match(r"^[A-Z][a-zA-Z'’-]+(?:\s+[A-Za-z'’.-]+){1,3}$", cand_p):
                        p_name = cand_p
                        action_txt = right_p.strip()
                items_out.append({
                    "player": p_name,
                    "headline": hl,
                    "action": action_txt,
                    "description": ds,
                    "published": pub_iso,
                    "_pub_ts": pub_ts,
                    "_src": "RotoWire",
                    "_src_tag": "RotoWire",
                })
            if items_out:
                break
        except Exception:
            continue
    return items_out


def fetch_nfl_roster_transactions_and_depth(active_nfl_codes, now_utc=None):
    """
    v250.13 $0 NFL LIVE DEPTH CHARTS + 7-DAY TRANSACTION WIRE ENGINE:
      1. Pulls ESPN NFL Teams directory to map canonical abbreviations -> ESPN team IDs.
      2. Pulls ESPN live Depth Charts for every active-slate NFL team (QB1/QB2, K1/K2, LT1/RT1).
      3. Pulls ESPN NFL official Transactions wire (last 7 days) catching cuts, releases, waivers,
         trades, signings, suspensions, practice-squad elevations (e.g., Badgley), and IR activations
         (e.g., Loop replacing released Patterson) even when the injury report is 100% clean.
    Returns {team_code: {qb_depth1, qb_depth2, qb_active, qb_changed, qb_is_return, qb_txn_note,
                         kicker_depth1, kicker_depth2, kicker_active, kicker_elevated, kicker_changed,
                         kicker_is_return, kicker_txn_note, ol_txn_out, ol_txn_in, ol_txn_note, txn_notes}}.
    """
    codes_wanted = {ESPN_CODE_MAP.get(str(c or "").upper(), str(c or "").upper()) for c in (active_nfl_codes or []) if c}
    if not codes_wanted:
        return {}
    ref_now = now_utc or datetime.now(timezone.utc)
    cutoff_dt = ref_now - timedelta(days=7)

    out = {
        c: {
            "qb_depth1": "", "qb_depth2": "", "qb_active": "", "qb_changed": False, "qb_is_return": False, "qb_txn_note": "",
            "kicker_depth1": "", "kicker_depth2": "", "kicker_active": "", "kicker_elevated": "",
            "kicker_changed": False, "kicker_is_return": False, "kicker_txn_note": "",
            "qb_cleared": False, "qb_cleared_note": "", "qb_verified_recent": False,
            "cleared_players": [], "watch_notes": [],
            "ol_txn_out": False, "ol_txn_in": False, "ol_txn_note": "",
            "depth_units": {"off": [], "ol": [], "def": [], "st": []},
            "rotowire_wire": [],
            "txn_notes": [],
        }
        for c in codes_wanted
    }

    # 1. Resolve NFL team IDs & name aliases from ESPN ($0)
    code_to_id = {}
    name_to_code = {}
    try:
        rt = requests.get("https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams?limit=40", headers=HEADERS, timeout=8)
        if rt.status_code == 200:
            for sp in (rt.json().get("sports") or []):
                for lg in (sp.get("leagues") or []):
                    for tw in (lg.get("teams") or []):
                        t = tw.get("team") or {}
                        ab = ESPN_CODE_MAP.get(str(t.get("abbreviation") or "").upper(), str(t.get("abbreviation") or "").upper())
                        tid = str(t.get("id") or "").strip()
                        if ab and tid:
                            code_to_id[ab] = tid
                            for nk_field in ("displayName", "shortDisplayName", "name", "nickname", "location"):
                                nv = normalize_team_key(t.get(nk_field) or "")
                                if nv and len(nv) >= 3:
                                    name_to_code[nv] = ab
    except Exception as _te:
        print(f"[NFL Depth/Txn Teams Notice] {_te}")

    def _fetch_team_depth(code_tid):
        tc, tid = code_tid
        res = {
            "qb1": "", "qb2": "", "k1": "", "k2": "", "lt1": "", "rt1": "",
            "depth_units": {"off": [], "ol": [], "def": [], "st": []},
        }
        try:
            rd = requests.get(
                f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams/{tid}/depthcharts",
                headers=HEADERS, timeout=8,
            )
            if rd.status_code != 200:
                return tc, res
            dj = rd.json()
            charts = dj.get("depthchart") or dj.get("items") or []
            seen_slots = {"off": set(), "ol": set(), "def": set(), "st": set()}
            _OFF_KEYS = ("QB", "RB", "RB1", "WR", "WR1", "WR2", "WR3", "LWR", "RWR", "SWR", "TE", "TE1")
            _OL_KEYS  = ("LT", "LG", "C", "RG", "RT")
            _DEF_KEYS = ("LDE", "RDE", "DE", "EDGE", "LDT", "RDT", "DT", "NT", "MLB", "WLB", "SLB", "LILB", "RILB", "LOLB", "ROLB", "LB", "LCB", "RCB", "CB", "NB", "FS", "SS", "S")
            _ST_KEYS  = ("PK", "K", "P")
            for ch in charts:
                ch_nm = str(ch.get("name") or "").lower()
                pos_map = ch.get("positions") or {}
                if not isinstance(pos_map, dict):
                    continue
                for pk, pblk in pos_map.items():
                    p_u = str(pk or "").strip().upper()
                    pos_abbr = str((pblk.get("position") or {}).get("abbreviation") or p_u).strip().upper()
                    aths = pblk.get("athletes") or []
                    names = []
                    for a in aths:
                        nm = str(a.get("displayName") or a.get("shortName") or (a.get("athlete") or {}).get("displayName") or "").strip()
                        if nm and nm not in names:
                            names.append(nm)
                    if not names:
                        continue
                    if pos_abbr == "QB" and not res["qb1"]:
                        res["qb1"] = names[0]
                        if len(names) >= 2:
                            res["qb2"] = names[1]
                    elif pos_abbr in ("PK", "K") and not res["k1"]:
                        res["k1"] = names[0]
                        if len(names) >= 2:
                            res["k2"] = names[1]
                    elif pos_abbr == "LT" and not res["lt1"]:
                        res["lt1"] = names[0]
                    elif pos_abbr == "RT" and not res["rt1"]:
                        res["rt1"] = names[0]
                    slot_entry = {"pos": pos_abbr or p_u, "names": names[:3]}
                    first_k = names[0].lower()
                    if (p_u in _OL_KEYS or pos_abbr in _OL_KEYS) and p_u not in seen_slots["ol"]:
                        seen_slots["ol"].add(p_u)
                        res["depth_units"]["ol"].append({"pos": p_u if p_u in _OL_KEYS else pos_abbr, "names": names[:2]})
                    elif ("special" in ch_nm or p_u in _ST_KEYS or pos_abbr in _ST_KEYS) and (p_u in _ST_KEYS or pos_abbr in _ST_KEYS):
                        st_k = "K" if (pos_abbr in ("PK", "K") or p_u in ("PK", "K")) else "P"
                        if st_k not in seen_slots["st"]:
                            seen_slots["st"].add(st_k)
                            res["depth_units"]["st"].append({"pos": st_k, "names": names[:2]})
                    elif ("defense" in ch_nm or "3-4" in ch_nm or "4-3" in ch_nm or p_u in _DEF_KEYS or pos_abbr in _DEF_KEYS) and (p_u in _DEF_KEYS or pos_abbr in _DEF_KEYS):
                        if first_k not in seen_slots["def"] and len(res["depth_units"]["def"]) < 10:
                            seen_slots["def"].add(first_k)
                            res["depth_units"]["def"].append(slot_entry)
                    elif (p_u in _OFF_KEYS or pos_abbr in _OFF_KEYS) and first_k not in seen_slots["off"] and len(res["depth_units"]["off"]) < 7:
                        seen_slots["off"].add(first_k)
                        res["depth_units"]["off"].append(slot_entry)
        except Exception:
            pass
        return tc, res

    def _fetch_nfl_transactions():
        urls = [
            "https://site.api.espn.com/apis/site/v2/sports/football/nfl/transactions?limit=150",
            "https://sports.core.api.espn.com/v2/sports/football/leagues/nfl/transactions?limit=150",
        ]
        for u in urls:
            try:
                r = requests.get(u, headers=HEADERS, timeout=9)
                if r.status_code == 200:
                    j = r.json()
                    items = j.get("transactions") or j.get("items") or []
                    if items:
                        return items
            except Exception:
                continue
        return []

    depth_tasks = [(c, code_to_id[c]) for c in sorted(codes_wanted) if c in code_to_id]
    with ThreadPoolExecutor(max_workers=10) as pool:
        f_txns = pool.submit(_fetch_nfl_transactions)
        depth_results = list(pool.map(_fetch_team_depth, depth_tasks))
        raw_txns = f_txns.result()

    # Apply live Depth Chart #1/#2
    depth_loaded = 0
    for tc, d in depth_results:
        rec = out[tc]
        if d["qb1"]:
            depth_loaded += 1
            rec["qb_depth1"] = d["qb1"]
            rec["qb_depth2"] = d["qb2"]
            rec["qb_active"] = d["qb1"]
            rec["qb_changed"] = True
        if d["k1"]:
            rec["kicker_depth1"] = d["k1"]
            rec["kicker_depth2"] = d["k2"]
            rec["kicker_active"] = d["k1"]
            rec["kicker_changed"] = True
        if d.get("depth_units"):
            rec["depth_units"] = d["depth_units"]

    # Apply 7-day official NFL transaction wire
    txn_hits = 0
    for tx in raw_txns:
        if not isinstance(tx, dict):
            continue
        dt_s = str(tx.get("date") or tx.get("timestamp") or "")[:19]
        if dt_s:
            try:
                t_dt = datetime.strptime(dt_s, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
                if t_dt < cutoff_dt:
                    continue
            except Exception:
                pass
        desc = str(tx.get("description") or tx.get("text") or "").strip()
        if not desc:
            continue
        desc_low = desc.lower()
        t_obj = tx.get("team") or {}
        t_ab = ESPN_CODE_MAP.get(str(t_obj.get("abbreviation") or "").upper(), str(t_obj.get("abbreviation") or "").upper())
        if not t_ab:
            t_nm = normalize_team_key(t_obj.get("displayName") or t_obj.get("name") or "")
            t_ab = name_to_code.get(t_nm, "")
        if not t_ab or t_ab not in out:
            continue

        rec = out[t_ab]
        is_activate = any(k in desc_low for k in ("activated", "reinstated", "designated to return", "returned from"))
        is_add = is_activate or any(k in desc_low for k in ("signed", "elevated", "claimed", "acquired", "traded for", "promoted"))
        is_drop = any(k in desc_low for k in ("released", "waived", "cut", "placed on injured reserve", "placed on ir", "suspended", "traded ", "benched"))

        # Extract position + player name patterns like "K Michael Badgley", "PK Tyler Loop", "QB Tommy DeVito", "OT Penei Sewell"
        hits = re.findall(r"\b(QB|PK|K|OT|LT|RT|OL)\s+([A-Z][a-zA-Z'’-]+\s+[A-Z][a-zA-Z'’-]+(?:\s+(?:Jr\.?|Sr\.?|II|III|IV))?)", desc)
        for pos_raw, pnm in hits:
            pos_u = pos_raw.upper()
            pnm_c = pnm.strip().rstrip(".,;")
            if pos_u in ("K", "PK"):
                txn_hits += 1
                if is_add:
                    if "elevated" in desc_low or "signed" in desc_low or "claimed" in desc_low:
                        rec["kicker_elevated"] = pnm_c
                    rec["kicker_active"] = pnm_c
                    rec["kicker_changed"] = True
                    if is_activate:
                        rec["kicker_is_return"] = True
                    rec["kicker_txn_note"] = "IR Activated" if is_activate else ("Elevated/Signed" if ("elevated" in desc_low or "signed" in desc_low) else "Roster Add")
                elif is_drop:
                    rec["kicker_changed"] = True
                    if not rec["kicker_txn_note"]:
                        rec["kicker_txn_note"] = f"Cut/IR {pnm_c}"
                rec["txn_notes"].append(f"{pos_u} {pnm_c}: {desc[:90]}")
            elif pos_u == "QB":
                txn_hits += 1
                if is_activate:
                    rec["qb_active"] = pnm_c
                    rec["qb_is_return"] = True
                    rec["qb_changed"] = True
                    rec["qb_txn_note"] = "IR Activated"
                elif is_add and ("traded for" in desc_low or "acquired" in desc_low or "claimed" in desc_low):
                    rec["qb_changed"] = True
                    rec["qb_txn_note"] = "Trade/Add"
                elif is_drop:
                    rec["qb_changed"] = True
                    if not rec["qb_txn_note"]:
                        rec["qb_txn_note"] = f"Cut/Benched/IR {pnm_c}"
                rec["txn_notes"].append(f"QB {pnm_c}: {desc[:90]}")
            elif pos_u in ("OT", "LT", "RT", "OL"):
                txn_hits += 1
                if is_drop:
                    rec["ol_txn_out"] = True
                    rec["ol_txn_note"] = f"OL TXN OUT: {pos_u} {pnm_c}"
                    rec["txn_notes"].append(f"{pos_u} {pnm_c}: {desc[:90]}")
                elif is_activate:
                    rec["ol_txn_in"] = True
                    rec["ol_txn_note"] = f"OL TXN RET: {pos_u} {pnm_c}"
                    rec["txn_notes"].append(f"{pos_u} {pnm_c}: {desc[:90]}")

    # v254.0 NFL BREAKING NEWS WIRE ($0 Per-Team ESPN NFL News + $0 4-Day Google News RSS)
    _NFL_CLEARED_KWS = (
        "cleared to play", "expected to play", "expected to start", "expected to return", "expected back",
        "likely to play", "probable to play", "trending toward playing", "slated to start", "set to start",
        "set to play", "will play", "will start", "plans to play", "full participant", "no injury designation",
        "removed from injury report", "off the injury report", "good to go", "full go", "active for",
        "activated off ir", "activated from ir", "reinstated", "cleared concussion protocol",
        "locked in for", "set to move into starting", "expected to draw", "expected to return to practice",
    )
    _NFL_OUT_KWS = (
        "ruled out", "will not play", "won't play", "placed on injured reserve", "placed on ir",
        "season-ending", "season ending", "out for the season", "out for sunday", "out for monday",
        "out for thursday", "out for saturday", "out for week", "benched", "inactive", "suspended",
        "remaining out", "out 'multiple weeks'", "out multiple weeks", "may not return from ir",
        "ceding starting gig", "won't play", "will miss",
    )
    _NFL_WATCH_KWS = (
        "questionable", "game-time decision", "game time decision", "uncertain", "undecided", "50/50", "monitoring",
        "day-to-day", "day to day", "concussion protocol", "status tbd", "status unclear",
    )
    _code_to_full_nfl = {m["code"]: nm for nm, m in NFL_TEAM_REGISTRY.items()}

    def _pull_nfl_tnews(item):
        tc_n, tid_n = item
        arts = []
        try:
            rn = requests.get(f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/news?team={tid_n}&limit=10", headers=HEADERS, timeout=6)
            if rn.status_code == 200:
                for a in (rn.json().get("articles") or []):
                    if isinstance(a, dict):
                        ac = dict(a); ac["_tc"] = tc_n; ac["_src"] = "ESPN-NFL-News"
                        arts.append(ac)
        except Exception:
            pass
        return arts

    def _pull_nfl_rss(tc_n):
        res = []
        full_t = _code_to_full_nfl.get(tc_n, tc_n)
        qb1_n = out[tc_n].get("qb_depth1", "")
        q_parts = [f'"{full_t}" NFL ("expected to play" OR "cleared" OR "ruled out" OR "will start" OR "inactive")']
        if qb1_n and len(qb1_n) >= 5:
            q_parts.append(f'"{qb1_n}" NFL')
        q_str = " OR ".join(q_parts) + " when:4d"
        try:
            url_r = f"https://news.google.com/rss/search?q={requests.utils.quote(q_str)}&hl=en-US&gl=US&ceid=US:en"
            rr = requests.get(url_r, headers={"User-Agent": "Mozilla/5.0 (compatible; DixPixNewsBot/1.0)"}, timeout=6)
            if rr.status_code != 200 or "<item>" not in rr.text:
                return res
            for m_item in re.findall(r"(?is)<item>(.*?)</item>", rr.text)[:8]:
                m_t = re.search(r"(?is)<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", m_item)
                m_d = re.search(r"(?is)<description>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</description>", m_item)
                m_p = re.search(r"(?is)<pubDate>(.*?)</pubDate>", m_item)
                hl_r = html.unescape(re.sub(r"<[^>]+>", " ", m_t.group(1) if m_t else "")).strip()
                ds_r = html.unescape(re.sub(r"<[^>]+>", " ", m_d.group(1) if m_d else "")).strip()
                pub_ts = 0.0
                if m_p:
                    try:
                        pdt = parsedate_to_datetime(m_p.group(1).strip())
                        pdt = pdt.replace(tzinfo=timezone.utc) if pdt.tzinfo is None else pdt.astimezone(timezone.utc)
                        pub_ts = pdt.timestamp()
                    except Exception:
                        pass
                if hl_r:
                    res.append({"headline": hl_r, "description": ds_r, "_pub_ts": pub_ts, "_tc": tc_n, "_src": "BreakingRSS"})
        except Exception:
            pass
        return res

    # Build active NFL player -> team lookup from live depth charts for exact RotoWire attribution
    nfl_player_to_tc = {}
    for _tc_p, _rec_p in out.items():
        for _k_p in ("qb_depth1", "qb_depth2", "kicker_depth1", "kicker_depth2"):
            _nk_p = normalize_team_key(_rec_p.get(_k_p) or "")
            if _nk_p and len(_nk_p) >= 4:
                nfl_player_to_tc[_nk_p] = _tc_p
        _du_p = _rec_p.get("depth_units") or {}
        for _sec_p in ("off", "ol", "def", "st"):
            for _sl_p in (_du_p.get(_sec_p) or []):
                for _nm_p in (_sl_p.get("names") or []):
                    _nk_p = normalize_team_key(_nm_p)
                    if _nk_p and len(_nk_p) >= 4:
                        nfl_player_to_tc.setdefault(_nk_p, _tc_p)

    nfl_news_all = []
    with ThreadPoolExecutor(max_workers=11) as npool:
        f_rw = npool.submit(fetch_rotowire_rss_items, "NFL", ref_now, 7, 80)
        f_tn = [npool.submit(_pull_nfl_tnews, it) for it in depth_tasks]
        f_rs = [npool.submit(_pull_nfl_rss, c) for c in sorted(codes_wanted)]
        for f_x in f_tn + f_rs:
            try:
                nfl_news_all.extend(f_x.result() or [])
            except Exception:
                pass
        rw_nfl_raw = []
        try:
            rw_nfl_raw = f_rw.result() or []
        except Exception:
            rw_nfl_raw = []

    rw_nfl_matched = 0
    for rw_it in rw_nfl_raw:
        p_rw = rw_it.get("player") or ""
        tc_hit = nfl_player_to_tc.get(normalize_team_key(p_rw)) if p_rw else None
        if not tc_hit:
            blob_rw_low = f"{rw_it.get('headline', '')} {rw_it.get('description', '')}".lower()
            for nv_k, ab_v in sorted(name_to_code.items(), key=lambda kv: len(kv[0]), reverse=True):
                if ab_v in out and len(nv_k) >= 4 and re.search(rf"\b{re.escape(nv_k)}\b", blob_rw_low):
                    tc_hit = ab_v
                    break
        if tc_hit and tc_hit in out:
            rw_copy = dict(rw_it)
            rw_copy["_tc"] = tc_hit
            nfl_news_all.append(rw_copy)
            rw_nfl_matched += 1

    recent_48h_ts = (ref_now - timedelta(hours=48)).timestamp()
    nfl_timed = []
    for art in nfl_news_all:
        pts = float(art.get("_pub_ts") or 0.0)
        if pts <= 0.0:
            ps = str(art.get("published") or "")[:19]
            if ps:
                try:
                    pts = datetime.strptime(ps, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
                except Exception:
                    pts = 0.0
        if pts > 0.0 and pts < cutoff_dt.timestamp():
            continue
        nfl_timed.append((pts, art))
    nfl_timed.sort(key=lambda x: x[0])

    nfl_clr_hits = 0
    qb_out_ts_by_tm, qb_clr_ts_by_tm = {}, {}
    for pts, art in nfl_timed:
        tc_a = art.get("_tc")
        if tc_a not in out:
            continue
        rec = out[tc_a]
        src_a = str(art.get("_src") or "ESPN-NFL-News")
        hl_a = str(art.get("headline") or "").strip()
        ds_a = str(art.get("description") or "").strip()
        txt_a = f"{hl_a}. {ds_a}"
        low_a = txt_a.lower()
        is_clr = any(k in low_a for k in _NFL_CLEARED_KWS)
        is_out = (not is_clr) and any(k in low_a for k in _NFL_OUT_KWS)
        is_wat = (not is_clr) and (not is_out) and any(k in low_a for k in _NFL_WATCH_KWS)
        if not (is_clr or is_out or is_wat):
            continue
        qb1_nm = rec.get("qb_depth1", "")
        qb1_low = qb1_nm.lower()
        qb1_last = qb1_low.split()[-1] if (qb1_low and len(qb1_low.split()) >= 2) else ""
        mentions_qb1 = bool(
            (qb1_low and qb1_low in low_a)
            or (qb1_last and len(qb1_last) >= 5 and re.search(rf"\b{re.escape(qb1_last)}\b", low_a) and re.search(r"\b(qb|quarterback|signal[- ]caller)\b", low_a))
            or re.search(r"\b(starting\s+qb|starting\s+quarterback|qb1)\b", low_a)
        )
        if mentions_qb1:
            if is_clr:
                if pts == 0.0 or pts >= qb_out_ts_by_tm.get(tc_a, 0.0):
                    rec["qb_cleared"] = True
                    rec["qb_verified_recent"] = False
                    qb_clr_ts_by_tm[tc_a] = max(pts, qb_clr_ts_by_tm.get(tc_a, 0.0))
                    rec["qb_cleared_note"] = f"QB1 {qb1_nm or 'Starter'} CLEARED/expected to play [{src_a}]"
                    if qb1_nm and qb1_nm not in rec["cleared_players"]:
                        rec["cleared_players"].append(qb1_nm)
                    nfl_clr_hits += 1
            elif is_out:
                if pts > qb_clr_ts_by_tm.get(tc_a, 0.0):
                    rec["qb_cleared"] = False
                    qb_out_ts_by_tm[tc_a] = max(pts, qb_out_ts_by_tm.get(tc_a, 0.0))
                    if pts >= recent_48h_ts:
                        rec["qb_verified_recent"] = True
            elif is_wat and not rec.get("qb_cleared"):
                wn_s = f"QB1 {qb1_nm or 'Starter'} questionable/GTD [{src_a}]"
                if wn_s not in rec["watch_notes"]:
                    rec["watch_notes"].append(wn_s)
        if is_clr:
            if src_a == "RotoWire" and art.get("player"):
                pc_rw = str(art["player"]).strip()
                if pc_rw and pc_rw not in rec["cleared_players"]:
                    rec["cleared_players"].append(pc_rw)
                    nfl_clr_hits += 1
            for _, p_hit in re.findall(r"\b(QB|WR|RB|TE|OT|LT|RT|OG|OL|DE|EDGE|DT|LB|ILB|OLB|CB|S|K|PK)\s+([A-Z][a-zA-Z'’-]+\s+[A-Z][a-zA-Z'’-]+)", txt_a):
                pc = p_hit.strip().rstrip(".,;")
                if pc and pc not in rec["cleared_players"]:
                    rec["cleared_players"].append(pc)
                    nfl_clr_hits += 1
        if src_a == "RotoWire":
            rw_st = "CLEARED" if is_clr else ("OUT" if is_out else "WATCH")
            rw_entry = {
                "player": str(art.get("player") or "").strip(),
                "headline": hl_a[:120],
                "status": rw_st,
                "pub_utc": str(art.get("published") or ""),
                "source": "RotoWire",
            }
            if not any(x.get("headline") == rw_entry["headline"] for x in rec["rotowire_wire"]):
                rec["rotowire_wire"].append(rw_entry)
                rec["rotowire_wire"] = rec["rotowire_wire"][-4:]

    print(f"[NFL Depth & Breaking Wire v254.2] Synced {depth_loaded}/{len(codes_wanted)} depth charts + {txn_hits} txn(s) + {rw_nfl_matched} RotoWire + {nfl_clr_hits} CLEARED ($0).", flush=True)
    return out


def fetch_auto_ncaa_bowl_intel(ncaa_odds, ncaa_v250_state=None, season_year=2026, now_utc=None, espn_scores=None):
    """
    v253.1 100% AUTOMATED BOWL OPT-OUT, TRANSFER PORTAL & COACHING-CHANGE SCRAPER ($0, ZERO MANUAL EDITING).
    Upgrades over v250.7:
      1. 3-Letter School Alias Fix: Preserves SMU, LSU, BYU, TCU, USC, UCF, UAB, USF, FAU, FIU, Cal, etc.
         on headings & table cells so short-name programs never get skipped or bleed into opponents.
      2. Strict HTML Structural Scoping: Keeps table rows (<tr>) on a single pipe-delimited line, marks
         HTML headings (<h1>-<h4>, <strong>, <b>) as section headers, and blocks body-sentence team mentions
         ("injured against UCLA", "at UCLA") from hijacking active_tc.
      3. Player-Ownership Cross-Verification: Cross-checks every scraped player against SportsDataverse's
         player_owner_map + scheduled QB1 map; automatically re-attributes mismatched players to their true
         school (or drops non-slate mismatches) so a player can NEVER poison the wrong team.
      4. 4-Tier Status Weighting:
         - CLEARED (0.00x ignore): plans to play, expected to play/start, cleared, eligible, reinstated
         - WATCH   (0.00x math + yellow card alert): undecided, questionable, uncertain, GTD, day-to-day
         - DOUBTFUL (0.618x Fibonacci weight): doubtful, unlikely to play, leaning toward sitting
         - OUT     (1.00x full weight): confirmed out, opted out, transfer portal, NFL draft, surgery, suspended
    """
    if not ncaa_odds:
        return {}
    now_dt = now_utc or datetime.now(timezone.utc)

    scheduled_teams = {}
    alias_to_code = {}
    heading_alias_to_code = {}
    qb1_owner_map = {}

    ambiguous = {
        "florida", "georgia", "texas", "michigan", "mississippi", "north", "south",
        "east", "west", "louisiana", "new", "san", "central", "miami", "ohio",
        "arizona", "utah", "oklahoma", "oregon", "washington", "kansas", "iowa",
        "indiana", "colorado", "north carolina", "south carolina", "virginia"
    }
    short_school_aliases = {
        "asu", "smu", "lsu", "byu", "tcu", "usc", "ucf", "uab", "usf", "fau", "fiu",
        "cal", "unc", "pitt", "ucla", "unlv", "utep", "utsa", "army", "navy",
        "duke", "rice", "troy", "uconn", "umass", "utah", "iowa", "ohio", "ole miss",
        "wsu", "osu", "fsu", "wvu", "ksu", "isu", "msu", "bsu", "csu", "usu",
        "unm", "niu", "wmu", "emu", "cmu", "bgsu", "wku", "odu", "jmu", "ecu",
        "mtsu", "shsu", "txst", "usm", "ulm", "ull", "nd", "ou", "uk", "gt",
        "vt", "bc", "uva", "syr", "orst", "wash", "uw"
    }

    for g in ncaa_odds:
        for fk in ("home_team", "away_team"):
            full_nm = (g.get(fk) or "").strip()
            if not full_nm:
                continue
            norm_nm = normalize_team_key(full_nm)
            reg_m = NCAA_TEAM_REGISTRY.get(full_nm)
            t_code = reg_m["code"] if reg_m else ""
            qb_starter = ""
            qb_100 = 55.0
            if ncaa_v250_state:
                _n_fn = v250.norm_name if HAS_V250_CORE else normalize_team_key
                _c_fn = v250.map_code if HAS_V250_CORE else (lambda c: ESPN_CODE_MAP.get(str(c or "").upper(), str(c or "").upper()))
                rec = (ncaa_v250_state.get("by_name") or {}).get(_n_fn(full_nm))
                if not rec and t_code:
                    rec = (ncaa_v250_state.get("by_code") or {}).get(_c_fn(t_code))
                if rec:
                    if not t_code and rec.get("code"):
                        t_code = rec["code"]
                    qb_obj = rec.get("qb") or {}
                    qb_starter = str(qb_obj.get("starter") or "").strip()
                    qb_100 = float(qb_obj.get("starter_100", 55.0) or 55.0)
            if not t_code:
                words = [w for w in full_nm.replace("&", "").replace("(", "").replace(")", "").split() if w]
                t_code = (words[0][:2] + words[1][:2]).upper() if len(words) >= 2 else full_nm[:4].upper()
            t_code = ESPN_CODE_MAP.get(t_code, t_code)

            toks = norm_nm.split()
            school_nm = " ".join(toks[:-1]) if len(toks) >= 2 else norm_nm
            if len(toks) >= 3 and toks[-2] in (
                "crimson", "fighting", "demon", "red", "golden", "blue", "yellow", "green",
                "tar", "sun", "horned", "nittany", "mean", "ragin", "black", "scarlet", "wake"
            ):
                school_nm = " ".join(toks[:-2])

            aliases = {norm_nm}
            heading_aliases = {norm_nm, school_nm}
            if school_nm not in ambiguous:
                if len(school_nm) >= 4 or school_nm in short_school_aliases:
                    aliases.add(school_nm)
            if t_code.lower() in short_school_aliases:
                aliases.add(t_code.lower())
                heading_aliases.add(t_code.lower())
            if full_nm.lower() == "miami hurricanes":
                aliases.add("miami (fl)")
                heading_aliases.add("miami (fl)")
            if full_nm.lower() == "ole miss rebels":
                aliases.add("ole miss")
                heading_aliases.add("ole miss")
            if full_nm.lower() == "california golden bears":
                aliases.add("cal")
                heading_aliases.add("cal")

            clean_qb = qb_starter if qb_starter.lower() != "unknown" else ""
            if clean_qb:
                qb_norm = re.sub(r"[^a-z0-9 ]", "", clean_qb.lower()).strip()
                if qb_norm:
                    qb1_owner_map.setdefault(qb_norm, set()).add(t_code)

            scheduled_teams[t_code] = {
                "code": t_code, "full": full_nm, "norm": norm_nm, "school": school_nm,
                "qb_starter": clean_qb, "qb_100": qb_100,
                "aliases": sorted([a for a in aliases if len(a) >= 3], key=len, reverse=True),
                "heading_aliases": sorted([a for a in heading_aliases if len(a) >= 3], key=len, reverse=True),
            }
            for al in scheduled_teams[t_code]["aliases"]:
                alias_to_code[al] = t_code
            for hal in scheduled_teams[t_code]["heading_aliases"]:
                heading_alias_to_code[hal] = t_code
            alias_to_code[f"code:{t_code}"] = t_code

    if not scheduled_teams:
        return {}

    # Build complete 138-team FBS alias registry so ANY unscheduled team heading resets active_tc immediately (zero bleed!)
    all_fbs_alias_to_code = dict(heading_alias_to_code)
    for _reg_nm, _reg_m in NCAA_TEAM_REGISTRY.items():
        _rc = ESPN_CODE_MAP.get(str(_reg_m.get("code") or "").upper(), str(_reg_m.get("code") or "").upper())
        if not _rc:
            continue
        _rn = normalize_team_key(_reg_nm)
        _rt = _rn.split()
        _rsch = " ".join(_rt[:-1]) if len(_rt) >= 2 else _rn
        if len(_rt) >= 3 and _rt[-2] in (
            "crimson", "fighting", "demon", "red", "golden", "blue", "yellow", "green",
            "tar", "sun", "horned", "nittany", "mean", "ragin", "black", "scarlet", "wake"
        ):
            _rsch = " ".join(_rt[:-2])
        for _cand_a in (_rn, _rsch, _rc.lower()):
            if _cand_a and (len(_cand_a) >= 4 or _cand_a in short_school_aliases):
                all_fbs_alias_to_code.setdefault(_cand_a, _rc)
    if ncaa_v250_state:
        for _snm, _srec in (ncaa_v250_state.get("by_name") or {}).items():
            _sc = ESPN_CODE_MAP.get(str((_srec or {}).get("code") or "").upper(), str((_srec or {}).get("code") or "").upper())
            if _sc and _snm and len(_snm) >= 4:
                all_fbs_alias_to_code.setdefault(_snm, _sc)

    raw_owner_map = (ncaa_v250_state or {}).get("player_owner_map") or {}
    player_owner_map = {}
    for p_k, codes in raw_owner_map.items():
        clean_pk = re.sub(r"[^a-z0-9 ]", "", str(p_k or "").lower()).strip()
        if clean_pk:
            player_owner_map[clean_pk] = {ESPN_CODE_MAP.get(str(c).upper(), str(c).upper()) for c in (codes or []) if c}
    for q_k, q_codes in qb1_owner_map.items():
        player_owner_map.setdefault(q_k, set()).update(q_codes)

    # Fetch official $0 ESPN 2026 active rosters for scheduled bowl teams so player ownership is 100% fail-closed!
    verified_roster_teams = set()
    def _fetch_espn_scheduled_rosters():
        code_to_tid = {}
        try:
            rt = requests.get("https://site.api.espn.com/apis/site/v2/sports/football/college-football/teams?groups=80&limit=200", headers=HEADERS, timeout=9)
            if rt.status_code == 200:
                for sp_b in (rt.json().get("sports") or []):
                    for lg_b in (sp_b.get("leagues") or []):
                        for tw in (lg_b.get("teams") or []):
                            t = tw.get("team") or {}
                            ab = ESPN_CODE_MAP.get(str(t.get("abbreviation") or "").upper(), str(t.get("abbreviation") or "").upper())
                            tid = str(t.get("id") or "").strip()
                            if ab and tid and ab in scheduled_teams:
                                code_to_tid[ab] = tid
                            elif tid:
                                dn = normalize_team_key(t.get("displayName") or t.get("name") or "")
                                hit_tc = alias_to_code.get(dn) or heading_alias_to_code.get(dn)
                                if hit_tc and hit_tc in scheduled_teams:
                                    code_to_tid[hit_tc] = tid
        except Exception:
            pass
        if not code_to_tid:
            return {}, set(), {}

        def _pull_one_roster(item):
            tc_r, tid_r = item
            p_set = set()
            try:
                rr = requests.get(f"https://site.api.espn.com/apis/site/v2/sports/football/college-football/teams/{tid_r}/roster", headers=HEADERS, timeout=7)
                if rr.status_code != 200:
                    return tc_r, p_set
                for grp in (rr.json().get("athletes") or []):
                    for ath in (grp.get("items") or []):
                        for nm_k in ("fullName", "displayName", "shortName"):
                            nv = re.sub(r"[^a-z0-9 ]", "", str(ath.get(nm_k) or "").lower()).strip()
                            if nv and len(nv) >= 4:
                                p_set.add(nv)
            except Exception:
                pass
            return tc_r, p_set

        roster_owners = {}
        loaded_tcs = set()
        with ThreadPoolExecutor(max_workers=10) as rpool:
            for tc_r, p_set in rpool.map(_pull_one_roster, list(code_to_tid.items())):
                if len(p_set) >= 25:
                    loaded_tcs.add(tc_r)
                    for pn_r in p_set:
                        roster_owners.setdefault(pn_r, set()).add(tc_r)
        return roster_owners, loaded_tcs, code_to_tid

    team_intel = {
        tc: {
            "qb_out_names": {},
            "qb_out_ts": {},
            "qb_cleared_names": {},
            "qb_watch_names": set(),
            "kicker_out_names": set(),
            "kicker_ret_names": set(),
            "txn_notes": [],
            "watch_notes": [],
            "rotowire_wire": [],
            "non_qb_optouts": {},
            "non_qb_cleared": set(),
            "ol_out": False,
            "hc_changed": False,
            "hc_reason": "",
            "sources": set(),
        }
        for tc in scheduled_teams
    }

    CLEARED_KWS = (
        "cleared to play", "restraining order", "tro granted", "granted tro",
        "expected to start", "expected to play", "expected to return", "expected back",
        "likely to play", "probable to play", "trending toward playing", "slated to start",
        "set to start", "set to return", "returning to action", "back in the lineup",
        "will play", "will start", "plans to play", "planning to play", "intends to play",
        "set to play", "available to play", "full go", "good to go", "ready to play",
        "returning for bowl", "returning for the bowl", "active for bowl", "playing in the bowl",
        "playing in bowl", "reinstated", "eligible to play", "denied the ncaa",
        "injunction granted", "plans to return", "will return", "coming back",
        "staying at", "not entering the portal", "not opting out", "will not opt out",
    )
    WATCH_KWS = (
        "undecided", "questionable", "uncertain", "game-time decision", "game time decision",
        "day-to-day", "day to day", "50/50", "50-50", "monitoring", "status unclear",
        "yet to decide", "has not decided", "hasn't decided", "tbd", "to be determined",
        "could enter", "might enter", "weighing", "considering", "evaluating", "decision looms",
        "draft stock", "draft projection", "mock draft", "draft buzz", "after the season",
        "next season", "if he enters", "rumored", "speculation", "potential portal", "potential opt",
        "2027 nfl draft", "2028 nfl draft",
    )
    DOUBTFUL_KWS = (
        "doubtful", "unlikely to play", "not expected to play", "leaning toward sitting",
        "leaning toward opting out", "long shot to play",
    )
    OPT_OUT_KWS = (
        "opted out", "opting out", "opts out", "has opted out", "decided to opt out",
        "entered the transfer portal", "entered the portal", "entering the transfer portal",
        "entering the portal", "into the portal", "in the transfer portal", "in the portal",
        "hits the portal", "hit the portal", "plans to enter the portal", "intends to enter the portal",
        "declared for the nfl draft", "declaring for the nfl draft", "declared for the draft",
        "skip bowl", "skipping bowl", "skip the bowl", "skipping the bowl", "sit out the bowl",
        "sitting out the bowl", "sitting out", "will not play", "won't play", "ruled out",
        "out for the bowl", "out for bowl", "out for the season", "will miss the bowl", "will miss",
        "season-ending", "season ending", "undergoing surgery", "had surgery", "torn acl",
        "suspended for", "suspended indefinitely", "dismissed from",
    )
    INJURY_OUT_KWS = (
        "ruled out", "season-ending", "season ending", "undergoing surgery", "had surgery",
        "torn acl", "suspended for", "suspended indefinitely", "dismissed from", "out for the season",
    )
    HC_CHANGE_KWS = (
        "fired head coach", "fires head coach", "part ways with head coach", "parted ways with",
        "interim head coach", "interim coach", "named head coach at", "hired as head coach",
        "leaves for", "leaving for", "resigns as head coach", "steps down as head coach",
        "coaching change", "dismissed head coach",
    )
    KEY_POS_MAP = {
        "QB": "QB", "QUARTERBACK": "QB",
        "K": "K", "PK": "K", "KICKER": "K",
        "RB": "RB", "WR": "WR", "TE": "TE",
        "OT": "OT", "OL": "OT", "LT": "OT", "RT": "OT", "OG": "OL", "LG": "OL", "RG": "OL", "C": "OL",
        "DE": "EDGE", "EDGE": "EDGE", "DT": "DL", "DL": "DL",
        "LB": "LB", "ILB": "LB", "OLB": "LB",
        "CB": "CB", "DB": "DB", "S": "S", "FS": "S", "SS": "S",
    }

    # Identify CFP / Playoff teams so non-injury portal/draft chatter NEVER penalizes active CFP starters
    cfp_exempt_teams = set()
    _CFP_BOWL_KWS = ("college football playoff", "cfp", "rose bowl", "sugar bowl", "orange bowl", "cotton bowl", "fiesta bowl", "peach bowl", "quarterfinal", "semifinal", "national championship")
    if isinstance(espn_scores, dict):
        for _g_cfp in ncaa_odds:
            _h_f = str(_g_cfp.get("home_team") or "")
            _a_f = str(_g_cfp.get("away_team") or "")
            _h_c = alias_to_code.get(normalize_team_key(_h_f), "")
            _a_c = alias_to_code.get(normalize_team_key(_a_f), "")
            if not (_h_c and _a_c):
                continue
            _ev_cfp = lookup_espn_event(espn_scores, "NCAA", _a_c, _h_c, _a_f, _h_f, commence_str=str(_g_cfp.get("commence_time") or ""))
            _hl_cfp = str((_ev_cfp or {}).get("bowl_headline") or (_ev_cfp or {}).get("event_name") or "").lower()
            if any(kw in _hl_cfp for kw in _CFP_BOWL_KWS):
                cfp_exempt_teams.add(_h_c)
                cfp_exempt_teams.add(_a_c)

    def _classify_bowl_status(text_low, is_cfp_team=False):
        """4-tier classifier: CLEARED (0.0 ignore) -> WATCH (0.0 alert) -> DOUBTFUL (0.618) -> OUT (1.0).
        Blocks bare 'draft'/'portal'/'out' speculation false positives and exempts CFP teams from non-injury portal chatter."""
        if any(ckw in text_low for ckw in CLEARED_KWS):
            return "CLEARED", 0.0
        if any(wkw in text_low for wkw in WATCH_KWS) or bool(re.search(r"\bgtd\b", text_low)):
            return "WATCH", 0.0
        if any(dkw in text_low for dkw in DOUBTFUL_KWS):
            return "DOUBTFUL", 0.618
        if is_cfp_team:
            if any(ikw in text_low for ikw in INJURY_OUT_KWS):
                return "OUT", 1.0
            if any(okw in text_low for okw in OPT_OUT_KWS):
                return "WATCH", 0.0
            return "NONE", 0.0
        if any(okw in text_low for okw in OPT_OUT_KWS):
            return "OUT", 1.0
        if re.search(r"\b(injured|injury|ankle|knee|shoulder|hamstring|concussion)\b", text_low):
            return "WATCH", 0.0
        return "NONE", 0.0

    def _matches_qb1(tc, text_low):
        qb_s = scheduled_teams[tc]["qb_starter"]
        if not qb_s or len(qb_s) < 4:
            return False
        qb_low = qb_s.lower()
        if qb_low in text_low:
            return True
        parts = qb_low.split()
        if len(parts) >= 2 and len(parts[-1]) >= 5:
            if re.search(rf"\b{re.escape(parts[-1])}\b", text_low) and re.search(r"\b(qb|quarterback|signal[- ]caller|passer)\b", text_low):
                return True
        return False

    def _verify_player_team(tc, pname, strict_html_tracker=False):
        """v253.3 FAIL-CLOSED Roster Verification:
        Cross-checks player against SportsDataverse stats + live 2026 ESPN team rosters.
        On HTML tracker pages (ActionNet/Covers/RosterWatch/PFN/SBD/Fox), a player MUST be
        verified on tc's 2026 roster/stats (or unambiguously on one scheduled team's roster);
        unverified/other-school players (e.g. Minnesota QB or Auburn K) are DROPPED immediately."""
        p_norm = re.sub(r"[^a-z0-9 ]", "", str(pname or "").lower()).strip()
        if not p_norm or p_norm in ("qb1", "k1"):
            return None if strict_html_tracker else tc
        owners = player_owner_map.get(p_norm)
        if owners:
            if tc in owners:
                return tc
            sched_owners = sorted(o for o in owners if o in scheduled_teams)
            if len(sched_owners) == 1:
                return sched_owners[0]
            return None
        # Fail-CLOSED on public HTML trackers whenever ESPN rosters OR SportsDataverse map is available!
        if strict_html_tracker and (tc in verified_roster_teams or len(player_owner_map) >= 100):
            return None
        return tc

    def _record_player(tc, pname, pos, source_tag, is_qb_flag=False, status_tier="OUT", status_weight=1.0, strict_html_tracker=False, event_ts=0.0):
        if status_tier == "NONE":
            return
        p_clean = re.sub(r"\s+", " ", str(pname or "").strip())
        verified_tc = _verify_player_team(tc, p_clean, strict_html_tracker=strict_html_tracker)
        if not verified_tc:
            return
        tc = verified_tc
        intel = team_intel.get(tc)
        if not intel:
            return

        p_norm = re.sub(r"[^a-z0-9 ]", "", p_clean.lower()).strip()
        pos_u = KEY_POS_MAP.get(str(pos or "").upper(), str(pos or "").upper())
        has_known_qb1 = bool(scheduled_teams[tc]["qb_starter"])
        matches_actual_qb1 = bool(p_clean and _matches_qb1(tc, p_clean.lower()))
        # STRICT QB1 GUARD: Never stamp a backup/0-snap QB as QB1 when team's actual QB1 is known!
        if pos_u == "QB":
            if has_known_qb1:
                is_qb1_actual = matches_actual_qb1
                if not is_qb1_actual:
                    return  # Backup QB entering portal does NOT trigger QB1 shock or non-QB opt-out penalty!
            else:
                is_qb1_actual = bool(is_qb_flag)
        else:
            is_qb1_actual = bool(matches_actual_qb1)

        ev_ts = float(event_ts or 0.0)

        # v253.9 ACTIVE CLEARED OVERRIDE: Fresh "expected to play / return / will start" actively
        # erases stale OUT / DOUBTFUL / WATCH flags from older ESPN injury blurbs or static trackers!
        if status_tier == "CLEARED":
            intel["sources"].add(source_tag)
            if is_qb1_actual:
                qb_lbl = p_clean or scheduled_teams[tc]["qb_starter"] or "QB1"
                key_q = p_norm or "qb1"
                prev_out_ts = float(intel["qb_out_ts"].get(key_q, 0.0))
                if ev_ts == 0.0 or ev_ts >= prev_out_ts:
                    intel["qb_cleared_names"][key_q] = (qb_lbl, ev_ts, source_tag)
                    intel["qb_out_names"].pop(key_q, None)
                    intel["qb_out_names"].pop("qb1", None)
                    intel["qb_watch_names"] = {nm for nm in intel["qb_watch_names"] if re.sub(r"[^a-z0-9 ]", "", nm.lower()).strip() != key_q}
                    intel["watch_notes"] = [wn for wn in intel["watch_notes"] if key_q not in re.sub(r"[^a-z0-9 ]", "", wn.lower())]
                    cn = f"QB1 {qb_lbl} CLEARED/expected to play [{source_tag}]"
                    if cn not in intel["txn_notes"]:
                        intel["txn_notes"].append(cn)
            elif p_norm:
                intel["non_qb_cleared"].add(p_norm)
                intel["non_qb_optouts"].pop(p_norm, None)
            return

        if status_tier == "WATCH":
            if is_qb1_actual:
                key_q = p_norm or "qb1"
                clr = intel["qb_cleared_names"].get(key_q)
                if clr and (clr[1] == 0.0 or ev_ts <= clr[1]):
                    return
                intel["sources"].add(source_tag)
                qb_lbl = p_clean or scheduled_teams[tc]["qb_starter"] or "QB1"
                intel["qb_watch_names"].add(qb_lbl)
                wn = f"QB1 {qb_lbl} undecided/questionable [{source_tag}]"
                if wn not in intel["watch_notes"]:
                    intel["watch_notes"].append(wn)
            return

        intel["sources"].add(source_tag)
        w = float(status_weight or 1.0)
        if is_qb1_actual:
            qb_lbl = p_clean or scheduled_teams[tc]["qb_starter"] or "QB1"
            key_q = p_norm or "qb1"
            clr = intel["qb_cleared_names"].get(key_q)
            if clr and (ev_ts == 0.0 or ev_ts <= clr[1]):
                return
            if clr and ev_ts > clr[1]:
                intel["qb_cleared_names"].pop(key_q, None)
            prev = intel["qb_out_names"].get(key_q)
            if not prev or w > prev[1] or ev_ts > float(intel["qb_out_ts"].get(key_q, 0.0)):
                intel["qb_out_names"][key_q] = (qb_lbl, w)
                intel["qb_out_ts"][key_q] = max(ev_ts, float(intel["qb_out_ts"].get(key_q, 0.0)))
        elif pos_u == "K":
            intel["kicker_out_names"].add(p_clean or "K1")
        elif pos_u in ("RB", "WR", "TE", "OT", "OL", "EDGE", "DL", "LB", "CB", "DB", "S"):
            if p_norm and p_norm in intel["non_qb_cleared"]:
                return
            key_p = p_norm or f"{pos_u}_{len(intel['non_qb_optouts']) + 1}"
            prev = intel["non_qb_optouts"].get(key_p)
            if not prev or w > prev[2]:
                intel["non_qb_optouts"][key_p] = (p_clean or pos_u, pos_u, w)
            if pos_u in ("OT", "OL") and w >= 0.60:
                intel["ol_out"] = True

    def _match_heading_team(segment_low):
        """Matches a team name ONLY when the segment looks like a standalone team header or table cell,
        never when a team is merely mentioned inside a body sentence (e.g. 'injured against UCLA')."""
        seg = re.sub(r"\s+", " ", segment_low).strip(" :|-–—•*")
        if not seg or len(seg) > 72:
            return None
        if re.search(r"\b(against|vs\.?|versus|at|from|over|to|beat|lost to|defeated)\s+", seg):
            return None
        if seg in heading_alias_to_code:
            return heading_alias_to_code[seg]
        hits = []
        for tc_k, t_meta in scheduled_teams.items():
            for hal in t_meta["heading_aliases"]:
                if re.search(rf"(?:^|\b){re.escape(hal)}(?:\b|$)", seg):
                    hits.append((len(hal), tc_k))
                    break
        if len(hits) == 1:
            return hits[0][1]
        if len(hits) > 1:
            return None
        return None

    def _match_any_fbs_heading(segment_low):
        """Returns canonical code of ANY of the 138 FBS teams (scheduled or unscheduled) when a
        heading or table cell names a team, so unscheduled schools reset active_tc cleanly."""
        seg = re.sub(r"\s+", " ", segment_low).strip(" :|-–—•*")
        if not seg or len(seg) > 65:
            return None
        if re.search(r"\b(against|vs\.?|versus|at|from|over|to|beat|lost to|defeated)\s+", seg):
            return None
        if seg in all_fbs_alias_to_code:
            return all_fbs_alias_to_code[seg]
        for al_k, tc_v in all_fbs_alias_to_code.items():
            if len(al_k) >= 4 and re.search(rf"(?:^|\b){re.escape(al_k)}(?:\b|$)", seg):
                return tc_v
        return None

    def _fetch_espn_league_injuries():
        try:
            r = requests.get(
                "https://site.api.espn.com/apis/site/v2/sports/football/college-football/injuries",
                headers=HEADERS, timeout=10,
            )
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return None

    def _fetch_espn_cfb_news():
        try:
            r = requests.get(
                "https://site.api.espn.com/apis/site/v2/sports/football/college-football/news?limit=100",
                headers=HEADERS, timeout=10,
            )
            if r.status_code == 200:
                return r.json()
        except Exception:
            pass
        return None

    def _fetch_tracker_page(tag, url):
        try:
            r = requests.get(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                    "Accept-Language": "en-US,en;q=0.9",
                },
                timeout=8,
            )
            if r.status_code == 200 and len(r.text) > 1500:
                return tag, r.text
        except Exception:
            pass
        return tag, ""

    tracker_urls = [
        ("ActionNet", f"https://www.actionnetwork.com/ncaaf/{season_year}-college-football-bowl-news-tracker-opt-outs-transfer-portal-injuries-coaching-changes-updates"),
        ("RosterWatch", "https://cfbrosterwatch.com/opt-outs"),
        ("PFN", "https://www.profootballnetwork.com/cfb-hq/bowls/player-opt-outs"),
        ("SBD", f"https://www.sportsbettingdime.com/news/college-football/{season_year}-bowl-opt-out-tracker-players-injuries/"),
        ("Covers", "https://www.covers.com/ncaaf/bowl-game-opt-out-tracker"),
        ("Fox", f"https://www.foxsports.com/stories/college-football/college-football-transfer-portal-tracker-bowl-skip-{season_year}"),
    ]

    def _fetch_espn_team_news_batch(code_to_tid_map):
        if not code_to_tid_map:
            return []
        def _pull_tnews(item):
            tc_n, tid_n = item
            arts = []
            try:
                rn = requests.get(
                    f"https://site.api.espn.com/apis/site/v2/sports/football/college-football/news?team={tid_n}&limit=12",
                    headers=HEADERS, timeout=6,
                )
                if rn.status_code == 200:
                    for a in (rn.json().get("articles") or []):
                        if isinstance(a, dict):
                            a_copy = dict(a)
                            a_copy["_forced_tc"] = tc_n
                            a_copy["_src_tag"] = "ESPN-TeamNews"
                            arts.append(a_copy)
            except Exception:
                pass
            return arts
        out_arts = []
        with ThreadPoolExecutor(max_workers=8) as tnpool:
            for chunk in tnpool.map(_pull_tnews, list(code_to_tid_map.items())[:36]):
                out_arts.extend(chunk)
        return out_arts

    def _fetch_google_news_rss_breaking():
        """$0 Real-Time Beat-Writer Breaking Wire via Google News RSS (last 4 days, zero API key)."""
        items_out = []
        rss_tasks = []
        for tc_g, t_meta in list(scheduled_teams.items())[:24]:
            sch = t_meta["school"]
            qb1 = t_meta["qb_starter"]
            q_parts = [f'"{sch}" football (bowl OR portal OR "expected to play" OR "will play" OR "opt out" OR "ruled out")']
            if qb1 and len(qb1) >= 5:
                q_parts.append(f'"{qb1}" "{sch}"')
            query = " OR ".join(q_parts) + " when:4d"
            rss_tasks.append((tc_g, query))

        def _pull_rss(pair):
            tc_g, q_str = pair
            res = []
            try:
                url_r = f"https://news.google.com/rss/search?q={requests.utils.quote(q_str)}&hl=en-US&gl=US&ceid=US:en"
                rr = requests.get(url_r, headers={"User-Agent": "Mozilla/5.0 (compatible; DixPixNewsBot/1.0)"}, timeout=6)
                if rr.status_code != 200 or "<item>" not in rr.text:
                    return res
                for m_item in re.findall(r"(?is)<item>(.*?)</item>", rr.text)[:10]:
                    m_t = re.search(r"(?is)<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", m_item)
                    m_d = re.search(r"(?is)<description>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</description>", m_item)
                    m_p = re.search(r"(?is)<pubDate>(.*?)</pubDate>", m_item)
                    hl_r = html.unescape(re.sub(r"<[^>]+>", " ", m_t.group(1) if m_t else "")).strip()
                    ds_r = html.unescape(re.sub(r"<[^>]+>", " ", m_d.group(1) if m_d else "")).strip()
                    pub_ts = 0.0
                    pub_iso = ""
                    if m_p:
                        try:
                            pdt = parsedate_to_datetime(m_p.group(1).strip())
                            if pdt.tzinfo is None:
                                pdt = pdt.replace(tzinfo=timezone.utc)
                            else:
                                pdt = pdt.astimezone(timezone.utc)
                            pub_ts = pdt.timestamp()
                            pub_iso = pdt.strftime("%Y-%m-%dT%H:%M:%SZ")
                        except Exception:
                            pass
                    if hl_r:
                        res.append({
                            "headline": hl_r,
                            "description": ds_r,
                            "published": pub_iso,
                            "_pub_ts": pub_ts,
                            "_forced_tc": tc_g,
                            "_src_tag": "BreakingRSS",
                        })
            except Exception:
                pass
            return res

        with ThreadPoolExecutor(max_workers=8) as rpool:
            for chunk in rpool.map(_pull_rss, rss_tasks):
                items_out.extend(chunk)
        return items_out

    with ThreadPoolExecutor(max_workers=11) as pool:
        f_rosters = pool.submit(_fetch_espn_scheduled_rosters)
        f_inj = pool.submit(_fetch_espn_league_injuries)
        f_news = pool.submit(_fetch_espn_cfb_news)
        f_rss = pool.submit(_fetch_google_news_rss_breaking)
        f_rw_cfb = pool.submit(fetch_rotowire_rss_items, ["CFB", "NCAAF", "CFOOT"], now_dt, 14, 100)
        f_trackers = [pool.submit(_fetch_tracker_page, tag, u) for tag, u in tracker_urls]

        espn_roster_owners, verified_roster_teams, espn_code_to_tid = f_rosters.result()
        for _rpn, _rtcs in (espn_roster_owners or {}).items():
            player_owner_map.setdefault(_rpn, set()).update(_rtcs)
        espn_team_news_list = _fetch_espn_team_news_batch(espn_code_to_tid)
        espn_inj_json = f_inj.result()
        espn_news_json = f_news.result()
        breaking_rss_list = f_rss.result()
        rw_cfb_raw = f_rw_cfb.result() or []
        tracker_pages = [ft.result() for ft in f_trackers]

    # Source 1: ESPN League-Wide CFB Injuries JSON
    if isinstance(espn_inj_json, dict):
        for blk in (espn_inj_json.get("injuries") or []):
            t_disp = str(blk.get("displayName") or (blk.get("team") or {}).get("displayName") or "").strip()
            t_ab = ESPN_CODE_MAP.get(str((blk.get("team") or {}).get("abbreviation") or "").upper(), str((blk.get("team") or {}).get("abbreviation") or "").upper())
            tc = alias_to_code.get(normalize_team_key(t_disp)) or alias_to_code.get(f"code:{t_ab}")
            if not tc:
                continue
            for inj in (blk.get("injuries") or []):
                st_low = str(inj.get("status") or "").strip().lower()
                det = inj.get("details") or {}
                blob = " ".join([
                    str(inj.get("shortComment") or ""), str(inj.get("longComment") or ""),
                    str(det.get("type") or ""), str(det.get("detail") or ""),
                ]).lower()
                s_tier, s_wt = _classify_bowl_status(f"{st_low} {blob}")
                if st_low in ("out", "suspended"):
                    s_tier, s_wt = "OUT", 1.0
                elif st_low == "doubtful" and s_tier != "OUT":
                    s_tier, s_wt = "DOUBTFUL", 0.618
                elif st_low == "questionable" and s_tier not in ("OUT", "DOUBTFUL"):
                    s_tier, s_wt = "WATCH", 0.0
                if s_tier in ("CLEARED", "NONE"):
                    continue
                ath = inj.get("athlete") or {}
                pname = str(ath.get("displayName") or ath.get("shortName") or "").strip()
                pos = str((ath.get("position") or {}).get("abbreviation") or "").upper()
                is_opt = any(kw in blob for kw in OPT_OUT_KWS)
                if is_opt or s_tier in ("OUT", "DOUBTFUL"):
                    if is_opt or (pos == "QB" and _matches_qb1(tc, pname.lower())):
                        _record_player(tc, pname, pos, "ESPN-Inj", is_qb_flag=(pos == "QB" and _matches_qb1(tc, pname.lower())), status_tier=s_tier, status_weight=s_wt)
                elif s_tier == "WATCH" and pos == "QB" and _matches_qb1(tc, pname.lower()):
                    _record_player(tc, pname, "QB", "ESPN-Inj", is_qb_flag=True, status_tier="WATCH", status_weight=0.0)

    # Source 2 (v253.9): Unified Timestamp-Ordered Breaking Wire (ESPN General + Per-Team ESPN News + Google News RSS)
    all_news_articles = []
    if isinstance(espn_news_json, dict):
        for a in (espn_news_json.get("articles") or []):
            if isinstance(a, dict):
                ac = dict(a)
                ac.setdefault("_src_tag", "ESPN-News")
                all_news_articles.append(ac)
    all_news_articles.extend(espn_team_news_list or [])
    all_news_articles.extend(breaking_rss_list or [])
    for _rwi in (rw_cfb_raw or []):
        _rwi_c = dict(_rwi)
        _p_rw_n = re.sub(r"[^a-z0-9 ]", "", str(_rwi_c.get("player") or "").lower()).strip()
        if _p_rw_n and _p_rw_n in player_owner_map:
            _sched_own = sorted(o for o in player_owner_map[_p_rw_n] if o in scheduled_teams)
            if len(_sched_own) == 1:
                _rwi_c["_forced_tc"] = _sched_own[0]
        all_news_articles.append(_rwi_c)

    cutoff_news_dt = now_dt - timedelta(days=21)
    timed_articles = []
    for art in all_news_articles:
        pub_ts = float(art.get("_pub_ts") or 0.0)
        pub_str = str(art.get("published") or "")[:19]
        if pub_ts <= 0.0 and pub_str:
            try:
                pub_dt = datetime.strptime(pub_str, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
                if pub_dt < cutoff_news_dt:
                    continue
                pub_ts = pub_dt.timestamp()
            except Exception:
                pass
        elif pub_ts > 0.0 and pub_ts < cutoff_news_dt.timestamp():
            continue
        timed_articles.append((pub_ts, art))
    timed_articles.sort(key=lambda x: x[0])  # Strict oldest -> newest!

    for pub_ts, art in timed_articles:
        src_lbl = str(art.get("_src_tag") or "ESPN-News")
        hl = str(art.get("headline") or "").strip()
        desc = str(art.get("description") or "").strip()
        txt_full = f"{hl}. {desc}"
        txt_low = txt_full.lower()

        s_tier, s_wt = _classify_bowl_status(txt_low, is_cfp_team=False)
        has_sig = s_tier in ("CLEARED", "OUT", "DOUBTFUL", "WATCH")
        has_hc = any(kw in txt_low for kw in HC_CHANGE_KWS)
        if not (has_sig or has_hc):
            continue

        matched_codes = set()
        forced_tc = art.get("_forced_tc")
        if forced_tc and forced_tc in scheduled_teams:
            matched_codes.add(forced_tc)
        else:
            for cat in (art.get("categories") or []):
                t_cat = cat.get("team") or {}
                c_desc = str(t_cat.get("description") or cat.get("description") or "").strip()
                if c_desc:
                    hit_c = alias_to_code.get(normalize_team_key(c_desc))
                    if hit_c:
                        matched_codes.add(hit_c)
            if not matched_codes:
                for tc_k, t_meta in scheduled_teams.items():
                    if any(re.search(rf"\b{re.escape(al)}\b", txt_low) for al in t_meta["aliases"]):
                        matched_codes.add(tc_k)

        for tc in matched_codes:
            if tc in cfp_exempt_teams:
                s_tier_tc, s_wt_tc = _classify_bowl_status(txt_low, is_cfp_team=True)
            else:
                s_tier_tc, s_wt_tc = s_tier, s_wt
            if has_hc and s_tier_tc != "CLEARED":
                team_intel[tc]["hc_changed"] = True
                team_intel[tc]["hc_reason"] = "HC change"
                team_intel[tc]["sources"].add(src_lbl)
            if has_sig and s_tier_tc in ("CLEARED", "OUT", "DOUBTFUL", "WATCH"):
                if src_lbl == "RotoWire":
                    rw_ent_c = {
                        "player": str(art.get("player") or "").strip(),
                        "headline": hl[:120],
                        "status": s_tier_tc,
                        "pub_utc": str(art.get("published") or ""),
                        "source": "RotoWire",
                    }
                    if not any(x.get("headline") == rw_ent_c["headline"] for x in team_intel[tc]["rotowire_wire"]):
                        team_intel[tc]["rotowire_wire"].append(rw_ent_c)
                        team_intel[tc]["rotowire_wire"] = team_intel[tc]["rotowire_wire"][-4:]
                        team_intel[tc]["sources"].add("RotoWire")
                if _matches_qb1(tc, txt_low) or re.search(r"\b(starting\s+qb|starting\s+quarterback|qb1)\b", txt_low):
                    _record_player(tc, scheduled_teams[tc]["qb_starter"] or "QB1", "QB", src_lbl, is_qb_flag=True, status_tier=s_tier_tc, status_weight=s_wt_tc, event_ts=pub_ts)
                if s_tier_tc in ("CLEARED", "OUT", "DOUBTFUL"):
                    pos_hits = re.findall(r"\b(QB|RB|WR|TE|OT|OL|DE|EDGE|DT|DL|LB|CB|DB|S)\s+([A-Z][a-z'’-]+\s+[A-Z][a-z'’-]+)", txt_full)
                    for p_pos, p_nm in pos_hits:
                        _record_player(tc, p_nm, p_pos, src_lbl, is_qb_flag=(p_pos == "QB"), status_tier=s_tier_tc, status_weight=s_wt_tc, event_ts=pub_ts)

    # Source 3: Public Bowl Opt-Out & Transfer Portal Trackers (v253.1 Section-Inherited Scoping)
    def _section_status_from_header(hdr_low):
        if any(k in hdr_low for k in ("potential transfer portal", "potential portal", "potential opt", "questionable", "watch list")):
            return "WATCH", 0.0
        if any(k in hdr_low for k in ("also out", "ruled out", "transfer portal", "opt-out", "opt out", "opt-outs", "opt outs", "nfl draft", "not playing", "inactive", "injuries")):
            return "OUT", 1.0
        return "NONE", 0.0

    POS_PAT = r"(?:QB|RB|WR|TE|OT|OL|LT|RT|OG|LG|RG|C|DE|EDGE|DT|DL|LB|ILB|OLB|CB|DB|S|FS|SS|K|PK)"
    NAME_PAT = r"[A-Z][a-zA-Z'’-]+(?:\s+[A-Z][a-zA-Z'’-]+)"

    for tag, raw_html in tracker_pages:
        if not raw_html:
            continue
        cleaned = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", raw_html)
        cleaned = re.sub(r"(?i)</table[^>]*>", "\n__TBL_END__\n", cleaned)
        cleaned = re.sub(r"(?i)</(td|th)[^>]*>", " | ", cleaned)
        cleaned = re.sub(r"(?i)<(h[1-6]|caption)[^>]*>", "\n__HDR__ ", cleaned)
        cleaned = re.sub(r"(?i)</(h[1-6]|caption)[^>]*>", "\n", cleaned)
        cleaned = re.sub(r"(?i)<(strong|b)[^>]*>\s*([^<]{2,65}?)\s*</\1>", r"\n__LBL__ \2\n", cleaned)
        cleaned = re.sub(r"(?i)</(tr|li|p|div|br)[^>]*>", "\n", cleaned)
        cleaned = re.sub(r"<[^>]+>", " ", cleaned)
        cleaned = html.unescape(cleaned)
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in cleaned.splitlines() if len(ln.strip()) >= 3]

        active_tc = None
        active_ttl = 0
        active_sec_tier = "NONE"
        active_sec_wt = 0.0
        for ln in lines:
            if ln.strip() == "__TBL_END__":
                active_tc = None
                active_ttl = 0
                active_sec_tier, active_sec_wt = "NONE", 0.0
                continue
            is_hdr = ln.startswith("__HDR__") or ln.startswith("__LBL__")
            body_ln = re.sub(r"^__(?:HDR|LBL)__\s*", "", ln).strip()
            if not body_ln or len(body_ln) < 3:
                continue
            body_low = body_ln.lower()

            row_tc = None
            if "|" in body_ln:
                cells = [c.strip() for c in body_ln.split("|") if c.strip()]
                if cells:
                    row_tc = _match_heading_team(cells[0].lower())
                    if not row_tc and len(cells) >= 2:
                        row_tc = _match_heading_team(cells[1].lower())
                    if row_tc:
                        active_tc = row_tc
                        active_ttl = 6
                    else:
                        # Table row belongs to an UNSCHEDULED FBS team -> clear context immediately!
                        _unsched_c = _match_any_fbs_heading(cells[0].lower()) or (len(cells) >= 2 and _match_any_fbs_heading(cells[1].lower()))
                        if _unsched_c and _unsched_c not in scheduled_teams:
                            active_tc = None
                            active_ttl = 0
                            active_sec_tier, active_sec_wt = "NONE", 0.0
                            continue

            if is_hdr:
                sec_t, sec_w = _section_status_from_header(body_low)
                hdr_team_probe = re.sub(
                    r"\b(potential\s+transfer\s+portal|transfer\s+portal|potential\s+portal|also\s+out|opt[- ]?outs?|injuries|coaching\s+changes?|not\s+playing|inactive)\b.*$",
                    "", body_low
                ).strip(" :|-–—•*")
                hdr_tc = _match_heading_team(hdr_team_probe) or _match_heading_team(body_low)
                if hdr_tc:
                    active_tc = hdr_tc
                    active_ttl = 12
                    if sec_t != "NONE":
                        active_sec_tier, active_sec_wt = sec_t, sec_w
                    else:
                        active_sec_tier, active_sec_wt = "NONE", 0.0
                    continue
                # CRITICAL ZERO-BLEED RESET: Heading names an unscheduled FBS team (e.g. Minnesota, Auburn) -> clear active_tc!
                _any_hdr_tc = _match_any_fbs_heading(hdr_team_probe) or _match_any_fbs_heading(body_low)
                if _any_hdr_tc and _any_hdr_tc not in scheduled_teams:
                    active_tc = None
                    active_ttl = 0
                    active_sec_tier, active_sec_wt = "NONE", 0.0
                    continue
                if sec_t != "NONE" and active_tc:
                    active_sec_tier, active_sec_wt = sec_t, sec_w
                    active_ttl = max(active_ttl, 10)
                    continue
                if ln.startswith("__HDR__"):
                    active_tc = None
                    active_ttl = 0
                    active_sec_tier, active_sec_wt = "NONE", 0.0
                    continue
            elif not row_tc:
                if len(body_ln) <= 55 and "|" not in body_ln:
                    sec_t_s, sec_w_s = _section_status_from_header(body_low)
                    solo_probe = re.sub(
                        r"\b(potential\s+transfer\s+portal|transfer\s+portal|potential\s+portal|also\s+out|opt[- ]?outs?|injuries|coaching\s+changes?)\b.*$",
                        "", body_low
                    ).strip(" :|-–—•*")
                    solo_tc = _match_heading_team(solo_probe) or _match_heading_team(body_low)
                    if solo_tc and (len(solo_probe) <= 36 or sec_t_s != "NONE"):
                        active_tc = solo_tc
                        active_ttl = 8
                        if sec_t_s != "NONE":
                            active_sec_tier, active_sec_wt = sec_t_s, sec_w_s
                        continue
                    _any_solo_tc = _match_any_fbs_heading(solo_probe) or _match_any_fbs_heading(body_low)
                    if _any_solo_tc and _any_solo_tc not in scheduled_teams and len(solo_probe) <= 36:
                        active_tc = None
                        active_ttl = 0
                        active_sec_tier, active_sec_wt = "NONE", 0.0
                        continue
                if active_ttl > 0:
                    active_ttl -= 1
                else:
                    active_tc = None
                    active_sec_tier, active_sec_wt = "NONE", 0.0

            line_tc = row_tc or active_tc
            if not line_tc:
                continue

            if any(hkw in body_low for hkw in HC_CHANGE_KWS) or re.search(r"\b(interim\s+(?:head\s+)?coach|without\s+head\s+coach|head\s+coach\s+.*\bleft\b)\b", body_low):
                team_intel[line_tc]["hc_changed"] = True
                team_intel[line_tc]["hc_reason"] = "HC departed/interim"
                team_intel[line_tc]["sources"].add(tag)

            _is_cfp_line = (line_tc in cfp_exempt_teams)
            s_tier, s_wt = _classify_bowl_status(body_low, is_cfp_team=_is_cfp_line)
            if s_tier == "CLEARED":
                if _matches_qb1(line_tc, body_low):
                    _record_player(line_tc, scheduled_teams[line_tc]["qb_starter"], "QB", tag, is_qb_flag=True, status_tier="CLEARED", status_weight=0.0, strict_html_tracker=True)
                continue
            if s_tier == "NONE":
                if active_sec_tier in ("OUT", "DOUBTFUL", "WATCH"):
                    if _is_cfp_line and active_sec_tier == "OUT":
                        s_tier, s_wt = "WATCH", 0.0
                    else:
                        s_tier, s_wt = active_sec_tier, active_sec_wt
                else:
                    continue

            if _matches_qb1(line_tc, body_low):
                _record_player(line_tc, scheduled_teams[line_tc]["qb_starter"], "QB", tag, is_qb_flag=True, status_tier=s_tier, status_weight=s_wt, strict_html_tracker=True)
                continue

            m_list_a = re.findall(rf"\b({NAME_PAT})\s*(?:,|\(|\|)\s*({POS_PAT})\b", body_ln)
            m_list_b = re.findall(rf"\b(?:(?:Starting|Leading|Top|Backup|Slot|Stud|Original\s+starting)\s+)?({POS_PAT})(?:/[A-Z]+)?\s+(?:\|\s*)?({NAME_PAT})\b", body_ln)
            _BAD_NAMES = {"bowl game", "transfer portal", "nfl draft", "college football", "head coach", "offensive coordinator", "defensive coordinator", "will not", "plans to", "expected to"}
            for p_nm, p_pos in m_list_a:
                if p_nm.lower() not in _BAD_NAMES:
                    is_st_qb_a = (p_pos == "QB" and ("starting qb" in body_low or _matches_qb1(line_tc, p_nm.lower())))
                    _record_player(line_tc, p_nm, p_pos, tag, is_qb_flag=is_st_qb_a, status_tier=s_tier, status_weight=s_wt, strict_html_tracker=True)
            for p_pos, p_nm in m_list_b:
                if p_nm.lower() not in _BAD_NAMES:
                    is_st_qb_b = (p_pos == "QB" and ("starting qb" in body_low or _matches_qb1(line_tc, p_nm.lower())))
                    _record_player(line_tc, p_nm, p_pos, tag, is_qb_flag=is_st_qb_b, status_tier=s_tier, status_weight=s_wt, strict_html_tracker=True)

    auto_ncaa = {}
    recent_48h_cut = (now_dt - timedelta(hours=48)).timestamp()
    for tc, intel in team_intel.items():
        has_qb1 = bool(intel["qb_out_names"])
        has_qb_cleared = bool(intel["qb_cleared_names"]) and (not has_qb1)
        has_qb_watch = bool(intel["qb_watch_names"]) or bool(intel["watch_notes"])
        has_k_out = bool(intel["kicker_out_names"])
        has_k_ret = bool(intel["kicker_ret_names"])
        n_non_qb = len(intel["non_qb_optouts"])
        has_hc = bool(intel["hc_changed"])
        has_rw_wire = bool(intel["rotowire_wire"])
        if not (has_qb1 or has_qb_cleared or has_qb_watch or has_k_out or has_k_ret or n_non_qb > 0 or has_hc or has_rw_wire):
            continue

        qb_100 = scheduled_teams[tc]["qb_100"]
        qb_delta = 0.0
        qb_max_w = 0.0
        qb_lbl = ""
        if has_qb1:
            qb_lbl, qb_max_w = max(intel["qb_out_names"].values(), key=lambda x: x[1])
            base_qb_shock = max(3.50, min(5.25, 2.75 + (qb_100 / 100.0) * 2.50))
            qb_delta = round(-base_qb_shock * qb_max_w, 2)

        non_qb_eff = sum(w for _, _, w in intel["non_qb_optouts"].values())
        hc_pen = -2.0 if has_hc else 0.0
        optout_pts = round(-min(6.0, (non_qb_eff * 0.90) + abs(hc_pen)), 2) if (non_qb_eff > 0 or has_hc) else 0.0

        optout_players = []
        if has_qb1:
            optout_players.append({
                "name": qb_lbl,
                "pos": "QB",
                "status": "DOUBTFUL 0.62x" if qb_max_w < 0.99 else "OPT-OUT/PORTAL",
                "weight": round(float(qb_max_w), 3),
            })
        for p_nm_o, p_pos_o, p_w_o in sorted(intel["non_qb_optouts"].values(), key=lambda x: (-x[2], x[1], x[0])):
            optout_players.append({
                "name": p_nm_o,
                "pos": p_pos_o,
                "status": "DOUBTFUL 0.62x" if p_w_o < 0.99 else "OPT-OUT/PORTAL",
                "weight": round(float(p_w_o), 3),
            })
        for k_nm_o in sorted(intel["kicker_out_names"]):
            optout_players.append({
                "name": k_nm_o,
                "pos": "K",
                "status": "OPT-OUT/PORTAL",
                "weight": 1.0,
            })

        note_parts = []
        if has_qb1:
            st_lbl = "doubtful 0.618x" if qb_max_w < 0.99 else "out/portal"
            note_parts.append(f"QB1 {qb_lbl} {st_lbl}")
        if n_non_qb > 0:
            non_qb_sorted = sorted(intel["non_qb_optouts"].values(), key=lambda x: (-x[2], x[1], x[0]))
            pos_list = sorted({pos for _, pos, _ in non_qb_sorted})
            named_preview = ", ".join(f"{nm} ({pos})" for nm, pos, _ in non_qb_sorted[:6])
            if n_non_qb > 6:
                named_preview += f", +{n_non_qb - 6} more"
            note_parts.append(f"{n_non_qb} opt-out/portal ({'/'.join(pos_list[:4])}): {named_preview}")
        if has_hc:
            note_parts.append("HC changed")
        if has_k_out:
            note_parts.append(f"K {next(iter(intel['kicker_out_names']))} out/portal")
        if (not has_qb1) and intel["watch_notes"]:
            note_parts.append(f"WATCH: {intel['watch_notes'][0]}")
        src_tag = "/".join(sorted(intel["sources"])) if intel["sources"] else "Auto"

        qb_max_ts = max(intel["qb_out_ts"].values(), default=0.0)
        qb_verified_recent = bool(has_qb1 and qb_max_ts >= recent_48h_cut)
        if has_qb_cleared and not has_qb1:
            _clr_nm = next(iter(intel["qb_cleared_names"].values()))[0]
            note_parts.insert(0, f"QB1 {_clr_nm} expected to play (CLEARED)")
        auto_ncaa[tc] = {
            "qb_delta_pts": qb_delta,
            "qb_out_name": qb_lbl if has_qb1 else "",
            "qb_cleared": has_qb_cleared,
            "qb_verified_recent": qb_verified_recent,
            "roster_optout_pts": optout_pts,
            "optout_players": optout_players,
            "hc_changed": has_hc,
            "lt_or_rb_pass_pro_out": bool(intel["ol_out"]),
            "is_third_string_qb": False,
            "kicker_out": next(iter(intel["kicker_out_names"])) if has_k_out else "",
            "kicker_returning": next(iter(intel["kicker_ret_names"])) if has_k_ret else "",
            "txn_notes": list(intel["txn_notes"]) + ([f"Auto K OUT: {next(iter(intel['kicker_out_names']))}"] if has_k_out else []),
            "non_qb_optout_count": int(n_non_qb),
            "watch_notes": list(intel["watch_notes"]),
            "rotowire_wire": list(intel["rotowire_wire"]),
            "note": (f"Auto: {' + '.join(note_parts)} [{src_tag}]" if note_parts else ""),
        }

    if auto_ncaa:
        print(f"[Auto Bowl Wire v253.1] Auto-detected live opt-outs/portal/watch/HC intel for {len(auto_ncaa)} NCAA team(s): {', '.join(sorted(auto_ncaa.keys()))}")
    else:
        print(f"[Auto Bowl Wire v253.1] Scanned {len(scheduled_teams)} scheduled NCAA teams across ESPN + public trackers — 0 active alerts.")
    return {"NCAA": auto_ncaa} if auto_ncaa else {}

def get_team_meta(full_name, league="NFL", nflverse_map=None, cfb_epa_map=None, standings_map=None, poll_map=None):
    # 1. Start from Stadium/Geography Registry (or clean regional neutral fallback — ZERO MD5 HASHES!)
    is_verified_code = False
    if league == "NFL" and full_name in NFL_TEAM_REGISTRY:
        meta = dict(NFL_TEAM_REGISTRY[full_name])
        is_verified_code = True
    elif league == "NCAA" and full_name in NCAA_TEAM_REGISTRY:
        meta = dict(NCAA_TEAM_REGISTRY[full_name])
        is_verified_code = True
    else:
        words = [w for w in full_name.replace("&", "").replace("(", "").replace(")", "").split() if w]
        code = (words[0][:2] + words[1][:2]).upper() if len(words) >= 2 else full_name[:4].upper()
        meta = {
            "code": code,
            "lat": 37.5,
            "lon": -88.0,
            "elev_m": 220,
            "is_dome": False,
            "tz": -6,
            "epa": 0.0,
            "to_reg": 0.0,
            "close_pct": 0.500,
            "streak": 0,
            "rz_dvoa": 0.0
        }

    code = meta["code"]
    meta["epa_rank"] = None
    meta["poll_rank"] = None
    meta["off_eff"] = None
    meta["def_eff"] = None
    meta["off_epa_per_play"] = None
    meta["def_epa_per_play"] = None
    meta["adj_off_ppg"] = None
    meta["adj_def_ppg"] = None
    meta["pace_pg"] = None
    meta["is_fcs"] = False
    meta["fbs_tier"] = None
    meta["fbs_tier_label"] = None
    meta["telemetry_source"] = "registry_fallback"

    # 2. Overlay Live Standings ONLY for verified full-season win streak / NFL win_pct (NEVER broken CFB PPG!)
    st_hit = lookup_by_name(standings_map, full_name, code, allow_code=is_verified_code) if standings_map else None
    if st_hit and st_hit.get("games_played", 0) >= 3:
        meta["streak"] = st_hit["active_win_streak"]
        if league == "NFL":
            meta["close_pct"] = st_hit["win_pct"]

    # 3. Overlay 100% Pure Live Play-by-Play Performance Efficiency (ZERO ESPN FPI!)
    if league == "NFL":
        nv_hit = nflverse_map.get(f"code:{code}") if nflverse_map else None
        if nv_hit:
            # NFL teams run ~62.32 plays/game (= GOLDEN_PLAY_SCALER * PHI).
            # 100% pure nflverse Net EPA/play — ZERO ESPN FPI blend!
            meta["epa"] = round(nv_hit["net_epa_per_play"] * GOLDEN_RATIO_PHI, 4)
            meta["epa_scaled_62"] = True
            meta["off_epa_per_play"] = nv_hit.get("off_epa_per_play")
            meta["def_epa_per_play"] = nv_hit.get("def_epa_per_play")
            meta["pace_pg"] = nv_hit.get("pace_pg")
            # Prefer SOS-adjusted scoring from nflverse; blend with verified ESPN standings PPG if available
            nv_op = nv_hit.get("adj_off_ppg")
            nv_dp = nv_hit.get("adj_def_ppg")
            st_op = st_hit.get("ppg_for") if st_hit else None
            st_dp = st_hit.get("ppg_against") if st_hit else None
            if nv_op is not None and nv_dp is not None and st_op is not None and st_dp is not None:
                meta["adj_off_ppg"] = round(0.65 * nv_op + 0.35 * st_op, 2)
                meta["adj_def_ppg"] = round(0.65 * nv_dp + 0.35 * st_dp, 2)
            elif nv_op is not None and nv_dp is not None:
                meta["adj_off_ppg"] = nv_op
                meta["adj_def_ppg"] = nv_dp
            elif st_op is not None and st_dp is not None:
                meta["adj_off_ppg"] = round(st_op, 2)
                meta["adj_def_ppg"] = round(st_dp, 2)
            meta["to_reg"] = nv_hit["to_reg"]
            meta["rz_dvoa"] = nv_hit["rz_dvoa"]
            meta["epa_rank"] = nv_hit.get("epa_rank")
            if meta["epa_rank"]:
                meta["close_pct"] = round(max(0.10, min(0.95, 1.0 - ((meta["epa_rank"] - 1) / 31.0))), 3)
            meta["telemetry_source"] = "nflverse_2026_v241_sos_recency"
        else:
            meta["epa"] = round(meta["epa"] * GOLDEN_RATIO_PHI, 4)
            meta["epa_scaled_62"] = True
    else:
        sdv_hit = lookup_by_name(cfb_epa_map, full_name, code, allow_code=is_verified_code) if cfb_epa_map else None
        if sdv_hit:
            meta["epa"] = round(sdv_hit["net_epa_per_play"] * GOLDEN_RATIO_PHI, 4)
            meta["epa_scaled_62"] = True
            meta["off_epa_per_play"] = sdv_hit.get("off_epa_per_play")
            meta["def_epa_per_play"] = sdv_hit.get("def_epa_per_play")
            meta["adj_off_ppg"] = sdv_hit.get("adj_off_ppg")
            meta["adj_def_ppg"] = sdv_hit.get("adj_def_ppg")
            meta["pace_pg"] = sdv_hit.get("pace_pg")
            meta["to_reg"] = sdv_hit.get("to_reg", meta["to_reg"])
            meta["rz_dvoa"] = sdv_hit.get("rz_dvoa", meta["rz_dvoa"])
            meta["epa_rank"] = sdv_hit.get("epa_rank")
            meta["fbs_tier"] = sdv_hit.get("fbs_tier")
            meta["fbs_tier_label"] = sdv_hit.get("fbs_tier_label")
            pool_denom = max(137.0, float(sdv_hit.get("epa_pool_size", 138) - 1))
            if meta["epa_rank"]:
                meta["close_pct"] = round(max(0.10, min(0.95, 1.0 - ((meta["epa_rank"] - 1) / pool_denom))), 3)
            meta["telemetry_source"] = "sportsdataverse_2026_v241_composite"
        else:
            is_verified_fbs = bool(st_hit and st_hit.get("is_fbs"))
            # Verified FBS teams (from ESPN Group 80 standings) must NEVER be misclassified as FCS!
            if (not is_verified_fbs) and cfb_epa_map and len(cfb_epa_map) >= 80:
                meta["is_fcs"] = True
                norm_nm = normalize_team_key(full_name)
                is_elite_fcs = any(kw in norm_nm for kw in ELITE_FCS_KEYWORDS)
                fcs_pts = -12.5 if is_elite_fcs else -23.5
                meta["epa"] = round(fcs_pts / GOLDEN_PLAY_SCALER, 4)
                meta["epa_scaled_62"] = True
                meta["rz_dvoa"] = 0.06 if is_elite_fcs else 0.15
                meta["close_pct"] = 0.650 if is_elite_fcs else 0.250
                meta["telemetry_source"] = "fcs_calibrated_tier"
            elif st_hit and st_hit.get("ppg_for") is not None and st_hit.get("ppg_against") is not None and st_hit.get("games_played", 0) >= 3:
                # Zero-FPI live standings fallback (compressed 0.55x to adjust for SOS variance)
                pd_pts = max(-22.0, min(22.0, (st_hit["ppg_for"] - st_hit["ppg_against"]) * 0.55))
                meta["epa"] = round(pd_pts / GOLDEN_PLAY_SCALER, 4)
                meta["epa_scaled_62"] = True
                meta["close_pct"] = st_hit["win_pct"]
                meta["telemetry_source"] = "espn_standings_ppg_fallback"
            else:
                # Scale static registry EPA by PHI to match live 62.32-play units
                meta["epa"] = round(meta["epa"] * GOLDEN_RATIO_PHI, 4)
                meta["epa_scaled_62"] = True

        # Overlay live Top-25 poll rank
        if poll_map:
            prk = lookup_by_name(poll_map, full_name, code, allow_code=is_verified_code)
            if prk:
                meta["poll_rank"] = prk

    return meta

def is_us_dst_utc(dt_utc):
    """Returns True if dt_utc falls within US Daylight Saving Time (2nd Sun Mar 07:00 UTC -> 1st Sun Nov 06:00 UTC)."""
    yr = dt_utc.year
    # 2nd Sunday of March
    mar1 = datetime(yr, 3, 1, tzinfo=timezone.utc)
    days_to_sun_mar = (6 - mar1.weekday()) % 7
    dst_start = mar1 + timedelta(days=days_to_sun_mar + 7, hours=7)
    # 1st Sunday of November
    nov1 = datetime(yr, 11, 1, tzinfo=timezone.utc)
    days_to_sun_nov = (6 - nov1.weekday()) % 7
    dst_end = nov1 + timedelta(days=days_to_sun_nov, hours=6)
    return dst_start <= dt_utc < dst_end

def calc_haversine_miles(lat1, lon1, lat2, lon2):
    r_miles = 3958.8
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0)**2
    return round(2.0 * r_miles * math.atan2(math.sqrt(a), math.sqrt(1.0 - a)), 1)

SNOW_WMO_CODES = {71, 73, 75, 77, 85, 86}
RAIN_WMO_CODES = {51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99}

def derive_weather_badges(temp_f, wind_mph, wind_gusts_mph=0.0, rain=0.0, snowfall=0.0, precipitation=0.0, weather_code=0, is_dome=False):
    if is_dome:
        return []
    badges = []
    w_code = int(weather_code or 0)
    t_f = float(temp_f if temp_f is not None else 58.0)
    w_mph = float(wind_mph or 0.0)
    g_mph = float(wind_gusts_mph or 0.0)
    r_val = float(rain or 0.0)
    s_val = float(snowfall or 0.0)
    p_val = float(precipitation or 0.0)

    if w_code in SNOW_WMO_CODES or s_val > 0.0:
        badges.append("SNOW")
    if w_code in RAIN_WMO_CODES or r_val > 0.0 or (p_val > 0.0 and "SNOW" not in badges):
        badges.append("RAIN")
    if w_mph >= 12.0 or g_mph >= 20.0:
        badges.append("WIND")
    if t_f <= 32.0:
        badges.append("FREEZE")
    return badges

def _std_station_pressure_hpa(elev_m=0.0):
    if HAS_V250_CORE and hasattr(v250, "std_station_pressure_hpa"):
        return v250.std_station_pressure_hpa(elev_m)
    h = max(0.0, float(elev_m or 0.0))
    return round(1013.25 * ((1.0 - (2.25577e-5 * h)) ** 5.25588), 2)

def _format_open_meteo_current(cur, elev_m=0, is_dome=False):
    temp_f = float(cur.get("temperature_2m", 54.0) if cur.get("temperature_2m") is not None else 54.0)
    wind_mph = float(cur.get("wind_speed_10m", 6.5) if cur.get("wind_speed_10m") is not None else 6.5)
    gusts_mph = float(cur.get("wind_gusts_10m", wind_mph) if cur.get("wind_gusts_10m") is not None else wind_mph)
    std_p = _std_station_pressure_hpa(elev_m)
    press_hpa = float(cur.get("surface_pressure", std_p) if cur.get("surface_pressure") is not None else std_p)
    if float(elev_m or 0.0) >= 250.0 and (abs(press_hpa - 1013.25) < 0.15 or press_hpa > (std_p + 60.0)):
        press_hpa = std_p
    precip = float(cur.get("precipitation", 0.0) or 0.0)
    rain = float(cur.get("rain", 0.0) or 0.0)
    snow = float(cur.get("snowfall", 0.0) or 0.0)
    w_code = int(cur.get("weather_code", 0) or 0)
    badges = derive_weather_badges(temp_f, wind_mph, gusts_mph, rain, snow, precip, w_code, is_dome=is_dome)
    return {
        "temperature_f": round(temp_f, 1),
        "wind_mph": round(wind_mph, 1),
        "wind_gusts_mph": round(gusts_mph, 1),
        "pressure_hpa": round(press_hpa, 2),
        "precipitation": round(precip, 2),
        "rain": round(rain, 2),
        "snowfall": round(snow, 2),
        "weather_code": w_code,
        "weather_badges": badges,
        "is_dome": is_dome,
        "elevation_m": elev_m
    }

def prefetch_all_stadium_weather(metas_list):
    """Batches all unique outdoor stadium coordinates into multi-location Open-Meteo requests (~2s total)."""
    coords = []
    seen = set()
    for m in metas_list:
        if m.get("is_dome"):
            continue
        lat = round(float(m.get("lat", 40.0)), 2)
        lon = round(float(m.get("lon", -80.0)), 2)
        ck = f"{lat}_{lon}"
        if ck not in WEATHER_CACHE and ck not in seen:
            seen.add(ck)
            coords.append((lat, lon, ck))

    # Open-Meteo supports comma-separated multi-location queries (chunk by 40 coords)
    for start in range(0, len(coords), 40):
        chunk = coords[start:start + 40]
        lats_str = ",".join(str(c[0]) for c in chunk)
        lons_str = ",".join(str(c[1]) for c in chunk)
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lats_str}&longitude={lons_str}"
            f"&current=temperature_2m,wind_speed_10m,wind_gusts_10m,surface_pressure,precipitation,rain,snowfall,weather_code"
            f"&temperature_unit=fahrenheit&wind_speed_unit=mph"
        )
        try:
            resp = requests.get(url, headers=HEADERS, timeout=10)
            if resp.status_code == 200:
                payload = resp.json()
                items = payload if isinstance(payload, list) else [payload]
                for idx, item in enumerate(items):
                    if idx >= len(chunk):
                        break
                    cur = item.get("current", {}) if isinstance(item, dict) else {}
                    _, _, ck = chunk[idx]
                    WEATHER_CACHE[ck] = _format_open_meteo_current(cur, elev_m=0, is_dome=False)
        except Exception as e:
            print(f"[Open-Meteo Batch Notice] {e}")

def fetch_live_stadium_weather(home_meta):
    lat = round(float(home_meta.get("lat", 40.0)), 2)
    lon = round(float(home_meta.get("lon", -80.0)), 2)
    is_dome = bool(home_meta.get("is_dome", False))
    elev_m = home_meta.get("elev_m", 0)

    weather_payload = {
        "temperature_f": 72.0 if is_dome else 54.0,
        "wind_mph": 0.0 if is_dome else 6.5,
        "wind_gusts_mph": 0.0 if is_dome else 6.5,
        "pressure_hpa": _std_station_pressure_hpa(elev_m),
        "precipitation": 0.0,
        "rain": 0.0,
        "snowfall": 0.0,
        "weather_code": 0,
        "weather_badges": [],
        "is_dome": is_dome,
        "elevation_m": elev_m
    }

    if is_dome:
        return weather_payload

    cache_key = f"{lat}_{lon}"
    if cache_key in WEATHER_CACHE:
        cached = dict(WEATHER_CACHE[cache_key])
        cached["elevation_m"] = elev_m
        cached["is_dome"] = is_dome
        return cached

    try:
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
            f"&current=temperature_2m,wind_speed_10m,wind_gusts_10m,surface_pressure,precipitation,rain,snowfall,weather_code"
            f"&temperature_unit=fahrenheit&wind_speed_unit=mph"
        )
        resp = requests.get(url, headers=HEADERS, timeout=5)
        if resp.status_code == 200:
            data = resp.json().get("current", {})
            weather_payload = _format_open_meteo_current(data, elev_m=elev_m, is_dome=False)
            WEATHER_CACHE[cache_key] = dict(weather_payload)
    except Exception:
        pass

    return weather_payload

def _parse_nws_wind_mph(wind_str):
    """Parses NWS windSpeed/windGust strings like '12 mph', '10 to 15 mph', or QuantitativeValue dicts."""
    if wind_str is None:
        return None
    if isinstance(wind_str, dict):
        val = wind_str.get("value")
        if val is None:
            return None
        try:
            v = float(val)
            unit = str(wind_str.get("unitCode") or "").lower()
            if "km_h" in unit or "km/h" in unit:
                return v * 0.621371
            if "m_s" in unit or "m/s" in unit:
                return v * 2.23694
            if "kt" in unit or "knot" in unit:
                return v * 1.15078
            return v
        except Exception:
            return None
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str(wind_str))]
    if not nums:
        return None
    if len(nums) >= 2:
        return round((nums[0] + nums[1]) / 2.0, 1)
    return round(nums[0], 1)


def _is_us_nws_covered(lat, lon):
    """True for CONUS, Alaska, Hawaii, and Puerto Rico/USVI (NWS api.weather.gov coverage)."""
    try:
        la, lo = float(lat), float(lon)
        return (17.5 <= la <= 72.0) and (-170.0 <= lo <= -64.5)
    except Exception:
        return False


def _nws_short_to_wmo_and_precip(short_fc, pop_pct):
    """Maps NWS shortForecast + PoP% into (wmo_code, est_precip_mm, est_snow_cm)."""
    sf = str(short_fc or "").lower()
    pop = float(pop_pct or 0.0)
    if pop < 30.0 and not any(k in sf for k in ("thunderstorm", "blizzard", "heavy rain", "heavy snow")):
        return 0, 0.0, 0.0
    if "blizzard" in sf or "heavy snow" in sf:
        return 75, 2.5, 2.5
    if "snow" in sf or "flurr" in sf or "wintry" in sf:
        return (73 if pop >= 60 else 71), (1.2 if pop >= 60 else 0.4), (1.2 if pop >= 60 else 0.4)
    if "thunder" in sf or "t-storm" in sf:
        return 95, (5.5 if pop >= 60 else 3.0), 0.0
    if "freezing rain" in sf or "sleet" in sf or "ice" in sf:
        return 66, 2.0, 0.0
    if "heavy rain" in sf:
        return 65, 5.5, 0.0
    if "rain" in sf or "shower" in sf or "drizzle" in sf:
        if "light" in sf or "drizzle" in sf or "slight" in sf or pop < 50:
            return 51, 0.5, 0.0
        return (63 if pop >= 65 else 61), (2.2 if pop >= 65 else 1.1), 0.0
    return 0, 0.0, 0.0


def fetch_nws_kickoff_hourly_weather(lat, lon, commence_time_iso, now_utc=None):
    """
    Fetches official US National Weather Service (api.weather.gov) hourly forecast
    across the 3-hour kickoff window (kickoff, +1h, +2h weighted 40% / 35% / 25%).
    Returns None cleanly for non-US venues, >7-day lookaheads, or NWS transient errors.
    """
    if not commence_time_iso or not _is_us_nws_covered(lat, lon):
        return None
    dt_kick = _parse_iso_dt_utc(commence_time_iso)
    if not dt_kick:
        return None
    ref_now = now_utc or datetime.now(timezone.utc)
    hrs_ahead = (dt_kick - ref_now).total_seconds() / 3600.0
    if hrs_ahead < -2.5 or hrs_ahead > 162.0:
        return None

    lat_4 = round(float(lat), 4)
    lon_4 = round(float(lon), 4)
    pt_key = f"{lat_4:.4f},{lon_4:.4f}"

    hourly_url = NWS_POINTS_CACHE.get(pt_key)
    if hourly_url is None:
        try:
            rp = requests.get(f"https://api.weather.gov/points/{pt_key}", headers=NWS_HEADERS, timeout=7)
            if rp.status_code == 200:
                hourly_url = ((rp.json().get("properties") or {}).get("forecastHourly") or "").strip()
            else:
                hourly_url = ""
        except Exception:
            hourly_url = ""
        NWS_POINTS_CACHE[pt_key] = hourly_url

    if not hourly_url:
        return None

    periods = NWS_HOURLY_CACHE.get(hourly_url)
    if periods is None:
        try:
            rh = requests.get(hourly_url, headers=NWS_HEADERS, timeout=8)
            if rh.status_code == 200:
                periods = (rh.json().get("properties") or {}).get("periods") or []
            else:
                periods = []
        except Exception:
            periods = []
        NWS_HOURLY_CACHE[hourly_url] = periods

    if not periods:
        return None

    # Parse ISO startTime on NWS periods and match kickoff hour (closest within 75 min)
    parsed_p = []
    for p in periods:
        st_s = str(p.get("startTime") or "").strip()
        if not st_s:
            continue
        try:
            p_dt = datetime.fromisoformat(st_s.replace("Z", "+00:00")).astimezone(timezone.utc)
            parsed_p.append((p_dt, p))
        except Exception:
            continue
    if not parsed_p:
        return None

    best_idx = min(range(len(parsed_p)), key=lambda i: abs((parsed_p[i][0] - dt_kick).total_seconds()))
    if abs((parsed_p[best_idx][0] - dt_kick).total_seconds()) > 4500:
        return None

    win_pairs = [(i, wt) for i, wt in ((best_idx, 0.40), (best_idx + 1, 0.35), (best_idx + 2, 0.25)) if 0 <= i < len(parsed_p)]
    w_sum = sum(wt for _, wt in win_pairs) or 1.0

    t_acc = w_acc = g_acc = pop_acc = 0.0
    g_w = 0.0
    shorts = []
    best_wmo = 0
    best_p_mm = 0.0
    best_s_cm = 0.0

    for i, wt in win_pairs:
        p = parsed_p[i][1]
        raw_t = p.get("temperature")
        t_unit = str(p.get("temperatureUnit") or "F").upper()
        if isinstance(raw_t, dict):
            tv = float(raw_t.get("value", 54.0))
            if "degc" in str(raw_t.get("unitCode") or "").lower():
                tv = (tv * 9.0 / 5.0) + 32.0
        else:
            tv = float(raw_t if raw_t is not None else 54.0)
            if t_unit == "C":
                tv = (tv * 9.0 / 5.0) + 32.0
        t_acc += wt * tv

        wv = _parse_nws_wind_mph(p.get("windSpeed"))
        w_acc += wt * (wv if wv is not None else 6.0)

        gv = _parse_nws_wind_mph(p.get("windGust"))
        if gv is not None:
            g_acc += wt * gv
            g_w += wt

        pop_obj = p.get("probabilityOfPrecipitation") or {}
        pop_v = float(pop_obj.get("value") or 0.0) if isinstance(pop_obj, dict) else 0.0
        pop_acc += wt * pop_v

        sf = str(p.get("shortForecast") or "").strip()
        if sf:
            shorts.append(sf)
        wmo_i, p_i, s_i = _nws_short_to_wmo_and_precip(sf, pop_v)
        if wmo_i in SNOW_WMO_CODES or (wmo_i > best_wmo and best_wmo not in SNOW_WMO_CODES):
            best_wmo = wmo_i
        best_p_mm = max(best_p_mm, p_i)
        best_s_cm = max(best_s_cm, s_i)

    return {
        "temperature_f": round(t_acc / w_sum, 1),
        "wind_mph": round(w_acc / w_sum, 1),
        "wind_gusts_mph": round(g_acc / g_w, 1) if g_w > 0 else None,
        "pop_pct": int(round(pop_acc / w_sum)),
        "short_forecast": shorts[0] if shorts else "",
        "wmo_code": best_wmo,
        "est_precip_mm": round(best_p_mm, 2),
        "est_snow_cm": round(best_s_cm, 2),
        "hrs_ahead": round(hrs_ahead, 1),
        "nws_grid_url": hourly_url
    }


def _parse_metar_wx_tokens(wx_str):
    """Classifies official NOAA METAR/SPECI present-weather string (e.g. '+RA', 'TSRA', '-RA BR', 'VCTS', 'SN')."""
    s = str(wx_str or "").strip().upper()
    if not s:
        return False, False, False
    tokens = s.split()
    active_precip = False
    active_heavy = False
    active_thunder = False
    for tok in tokens:
        if "TS" in tok:
            active_thunder = True
            if not tok.startswith("VC"):
                active_precip = True
                active_heavy = True
        if any(code in tok for code in ("RA", "SN", "DZ", "PL", "GR", "GS", "SG", "UP")):
            if not tok.startswith("VC"):
                active_precip = True
                if tok.startswith("+") or "TS" in tok or "FZ" in tok or "GR" in tok:
                    active_heavy = True
    return active_precip, active_heavy, active_thunder


def fetch_local_metar_and_nws_alerts(lat, lon, commence_time_iso, now_utc=None):
    """
    $0 Commercial-Legal Ground-Truth Local Weather Verifier (NOAA AWC METAR/SPECI + NWS Active Alerts):
      - Fires automatically for any outdoor US venue within [-1.5h, +3.5h] of kickoff.
      - Queries NOAA Aviation Weather Center METAR/SPECI (~20-30 min cadence; instant SPECI updates when
        rain/storms begin or wind shifts) within a ~35-mile bounding box of the stadium.
      - Queries NWS Active Alerts (api.weather.gov/alerts/active?point=lat,lon, ~2 min cadence) for
        Severe Thunderstorm, Flood, High Wind, Winter Storm, or Blizzard warnings/watches/advisories.
      - Fails open cleanly (returns None) if outside window, non-US, or NOAA has a transient timeout.
    """
    if not commence_time_iso or not _is_us_nws_covered(lat, lon):
        return None
    dt_kick = _parse_iso_dt_utc(commence_time_iso)
    if not dt_kick:
        return None
    ref_now = now_utc or datetime.now(timezone.utc)
    hrs_ahead = (dt_kick - ref_now).total_seconds() / 3600.0
    if hrs_ahead < -1.5 or hrs_ahead > 5.5:
        return None

    lat_f = round(float(lat), 4)
    lon_f = round(float(lon), 4)
    ck = f"{lat_f:.2f},{lon_f:.2f}"

    metar_hit = LOCAL_METAR_CACHE.get(ck)
    if metar_hit is None:
        metar_hit = {}
        try:
            bbox = f"{lat_f - 0.55:.2f},{lon_f - 0.65:.2f},{lat_f + 0.55:.2f},{lon_f + 0.65:.2f}"
            url_m = f"https://aviationweather.gov/api/data/metar?bbox={bbox}&format=json&hours=1.5"
            rm = requests.get(url_m, headers=NWS_HEADERS, timeout=6)
            if rm.status_code == 200:
                obs_list = rm.json() if isinstance(rm.json(), list) else []
                best_obs = None
                best_score = None
                for obs in obs_list:
                    if not isinstance(obs, dict):
                        continue
                    o_lat = obs.get("lat")
                    o_lon = obs.get("lon")
                    if o_lat is None or o_lon is None:
                        continue
                    try:
                        dist_mi = calc_haversine_miles(lat_f, lon_f, float(o_lat), float(o_lon))
                    except Exception:
                        continue
                    if dist_mi > 40.0:
                        continue
                    obs_epoch = obs.get("obsTime")
                    age_min = 60.0
                    obs_iso = ""
                    if obs_epoch is not None:
                        try:
                            o_dt = datetime.fromtimestamp(float(obs_epoch), tz=timezone.utc)
                            age_min = max(0.0, (ref_now - o_dt).total_seconds() / 60.0)
                            obs_iso = o_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
                        except Exception:
                            pass
                    if age_min > 90.0:
                        continue
                    rtype = str(obs.get("metarType") or "METAR").upper()
                    score = dist_mi + (age_min * 0.25) - (4.0 if rtype == "SPECI" else 0.0)
                    if best_score is None or score < best_score:
                        best_score = score
                        temp_c = obs.get("temp")
                        temp_f_obs = round((float(temp_c) * 9.0 / 5.0) + 32.0, 1) if temp_c is not None else None
                        wspd_kt = obs.get("wspd")
                        wgst_kt = obs.get("wgst")
                        w_mph_obs = round(float(wspd_kt) * 1.15078, 1) if wspd_kt is not None else None
                        g_mph_obs = round(float(wgst_kt) * 1.15078, 1) if wgst_kt is not None else None
                        pr_in = obs.get("precip")
                        pr_mm_obs = round(float(pr_in) * 25.4, 2) if pr_in not in (None, "") else 0.0
                        wx_s = str(obs.get("wxString") or "").strip()
                        act_p, act_h, act_ts = _parse_metar_wx_tokens(wx_s)
                        if pr_mm_obs >= 0.5:
                            act_p = True
                        if pr_mm_obs >= HEAVY_STORM_PRECIP_MM:
                            act_h = True
                        best_obs = {
                            "station_id": str(obs.get("icaoId") or "").strip().upper(),
                            "report_type": rtype,
                            "distance_mi": round(dist_mi, 1),
                            "obs_time_utc": obs_iso,
                            "age_min": int(round(age_min)),
                            "temp_f": temp_f_obs,
                            "wind_mph": w_mph_obs,
                            "wind_gusts_mph": g_mph_obs,
                            "wx_string": wx_s,
                            "precip_mm_hr": pr_mm_obs,
                            "active_precip": act_p,
                            "active_heavy_precip": act_h,
                            "active_thunder": act_ts,
                        }
                if best_obs:
                    metar_hit = best_obs
        except Exception:
            pass
        LOCAL_METAR_CACHE[ck] = metar_hit

    alert_hit = NWS_ALERTS_CACHE.get(ck)
    if alert_hit is None:
        alert_hit = {"alerts": [], "has_storm_alert": False}
        STORM_ALERT_KWS = (
            "severe thunderstorm", "tornado", "flash flood", "flood warning", "flood watch",
            "flood advisory", "high wind", "wind advisory", "blizzard", "winter storm",
            "ice storm", "heavy rain", "gale", "special weather statement",
        )
        try:
            ra = requests.get(f"https://api.weather.gov/alerts/active?point={lat_f:.4f},{lon_f:.4f}", headers=NWS_HEADERS, timeout=6)
            if ra.status_code == 200:
                feats = (ra.json() or {}).get("features") or []
                ev_names = []
                has_sa = False
                for feat in feats:
                    props = (feat or {}).get("properties") or {}
                    ev_nm = str(props.get("event") or "").strip()
                    if not ev_nm:
                        continue
                    if ev_nm not in ev_names:
                        ev_names.append(ev_nm)
                    if any(kw in ev_nm.lower() for kw in STORM_ALERT_KWS):
                        has_sa = True
                alert_hit = {"alerts": ev_names[:4], "has_storm_alert": has_sa}
        except Exception:
            pass
        NWS_ALERTS_CACHE[ck] = alert_hit

    if not metar_hit and not alert_hit.get("alerts"):
        return None
    return {
        "hrs_ahead": round(hrs_ahead, 2),
        "metar": metar_hit or {},
        "alerts": list(alert_hit.get("alerts") or []),
        "has_storm_alert": bool(alert_hit.get("has_storm_alert", False)),
    }


def reconcile_nws_and_open_meteo_weather(om_weather, nws_weather, local_obs=None, venue_lat=None, venue_lon=None):
    """
    Cross-references official US National Weather Service (NWS) hourly forecast against Open-Meteo
    AND layers 30-minute NOAA Aviation Weather Center METAR/SPECI + NWS Active Alerts inside 3.5h of kickoff:
      - Inside 72h: 80% NWS / 20% Open-Meteo (70/30 on sharp disagreement); 72h-162h: 65/35.
      - Uses the unified 2.3 mm/hr heavy-storm precip threshold (v250.16 / ncaa v1.1.5).
      - Half-hour ground-truth verification (inside 3.5h of kickoff):
          * Blends observed airport METAR/SPECI temp & wind (55% inside 90m; 35% at 90-210m).
          * CONFIRMED_PRECIP / CONFIRMED_ALERT: locks heavy_storm=True & heavy_storm_diamond_eligible=True
            when METAR confirms rain/thunder/snow or NWS has an active storm/flood/wind alert.
          * SW / Warm-Sector Dry Hold (lat <= 36.5 or temp >= 50F) when METAR is completely DRY & no NWS alert:
              - PoP < 65%: damps unconfirmed convective precip spike 0.50x, sets heavy_storm=False
                & heavy_storm_diamond_eligible=False so ghost cells cannot auto-stamp [DIAMOND].
              - PoP >= 65% (squall line on the doorstep): keeps full 2.3+ mm/hr drag in fair total & blocks
                SMASH Overs, while holding [DIAMOND] promotion until wind >= 14 mph or METAR confirms rain.
    """
    out = dict(om_weather or {})
    if out.get("is_dome"):
        out["heavy_storm"] = False
        out["heavy_storm_verified"] = True
        out["heavy_storm_diamond_eligible"] = False
        out["weather_crosscheck"] = {"primary": "DOME", "note": "Indoor climate-controlled venue"}
        return out

    om_t = float(out.get("temperature_f", 54.0))
    om_w = float(out.get("wind_mph", 6.5))
    om_g = float(out.get("wind_gusts_mph", om_w))
    om_pr = float(out.get("precipitation", 0.0) or 0.0)
    om_rn = float(out.get("rain", 0.0) or 0.0)
    om_sn = float(out.get("snowfall", 0.0) or 0.0)
    om_wc = int(out.get("weather_code", 0) or 0)
    sh_mult = float(out.get("shelter_mult", 1.0) or 1.0)

    final_t, final_w, final_g = om_t, om_w, om_g
    final_pr, final_rn, final_sn, final_wc = om_pr, om_rn, om_sn, om_wc
    nws_pop = 0
    nws_sf = ""
    w_nws = 0.0
    temp_diff = 0.0
    wind_diff = 0.0
    nws_t = om_t
    nws_w = om_w

    if nws_weather:
        nws_t = float(nws_weather["temperature_f"])
        nws_w = float(nws_weather["wind_mph"])
        nws_g = nws_weather.get("wind_gusts_mph")
        nws_pop = int(nws_weather.get("pop_pct", 0))
        nws_sf = str(nws_weather.get("short_forecast") or "")
        hrs_ahead = float(nws_weather.get("hrs_ahead", 48.0))

        temp_diff = round(abs(nws_t - om_t), 1)
        wind_diff = round(abs(nws_w - om_w), 1)

        if hrs_ahead <= 72.0:
            w_nws = 0.70 if (wind_diff > 6.0 or temp_diff > 8.0) else 0.80
        else:
            w_nws = 0.65

        final_t = round((w_nws * nws_t) + ((1.0 - w_nws) * om_t), 1)
        final_w = round((w_nws * nws_w) + ((1.0 - w_nws) * om_w), 1)
        if nws_g is not None:
            final_g = round(max(final_w, (w_nws * float(nws_g)) + ((1.0 - w_nws) * om_g)), 1)
        else:
            # v253.9: When official NWS omits windGust, damp Open-Meteo ocean-grid gust excess
            # (0.35x, max +4 mph when NWS wind <= 15 mph) so mild trade winds never inflate to 18+ mph!
            om_excess = max(0.0, om_g - om_w)
            g_add = min(4.0, om_excess * 0.35) if nws_w <= 15.0 else (om_excess * 0.55)
            final_g = round(max(final_w, final_w + g_add), 1)

        nws_wmo = int(nws_weather.get("wmo_code", 0) or 0)
        nws_p_est = float(nws_weather.get("est_precip_mm", 0.0) or 0.0)
        nws_s_est = float(nws_weather.get("est_snow_cm", 0.0) or 0.0)

        if nws_wmo > 0 and nws_pop >= 55:
            if nws_s_est > final_sn:
                final_sn = round(nws_s_est, 2)
            if nws_p_est > final_pr:
                final_pr = round(nws_p_est, 2)
                if final_sn == 0.0:
                    final_rn = round(max(final_rn, nws_p_est), 2)
            if nws_wmo in SNOW_WMO_CODES or (nws_wmo > final_wc and final_wc not in SNOW_WMO_CODES):
                final_wc = nws_wmo
        elif nws_pop <= 40 and nws_wmo <= 51 and om_pr < 1.2 and om_sn == 0.0:
            # v253.9: Clear phantom Open-Meteo tropical/convective shower WMO codes (e.g. Honolulu 80/81/82
            # with <1.2 mm/hr rain & NWS <=40% PoP) so passing island showers cannot trigger Heavy Storm UNDER!
            if nws_pop <= 15 and om_pr < 0.6:
                final_pr = 0.0
                final_rn = 0.0
                final_wc = 0
            elif final_wc in HEAVY_STORM_WMO_SET or final_wc in (80, 81, 82):
                final_wc = 51 if final_pr >= 0.4 else 0

    _wmo_heavy_ok = bool(
        (final_wc in HEAVY_STORM_WMO_SET)
        and ((not nws_weather) or (nws_pop >= 50) or (final_pr >= 1.5))
    )
    base_heavy = bool(final_pr >= HEAVY_STORM_PRECIP_MM or final_sn >= 1.5 or _wmo_heavy_ok)

    heavy_storm_flag = base_heavy
    heavy_storm_verified = None
    heavy_storm_diamond_ok = base_heavy
    metar_status = "OUTSIDE_3H_WINDOW"
    metar_meta = {}
    nws_alerts_list = []

    if isinstance(local_obs, dict) and (local_obs.get("metar") or local_obs.get("alerts")):
        m_obs = local_obs.get("metar") or {}
        nws_alerts_list = list(local_obs.get("alerts") or [])
        has_storm_alert = bool(local_obs.get("has_storm_alert", False))
        hrs_loc = float(local_obs.get("hrs_ahead", 2.0))
        w_obs = 0.55 if hrs_loc <= 1.5 else 0.35

        if m_obs.get("temp_f") is not None:
            final_t = round((w_obs * float(m_obs["temp_f"])) + ((1.0 - w_obs) * final_t), 1)
        if m_obs.get("wind_mph") is not None:
            final_w = round((w_obs * float(m_obs["wind_mph"])) + ((1.0 - w_obs) * final_w), 1)
            if m_obs.get("wind_gusts_mph") is not None:
                final_g = round(max(final_w, (w_obs * float(m_obs["wind_gusts_mph"])) + ((1.0 - w_obs) * final_g)), 1)
            else:
                final_g = round(max(final_w, final_g), 1)

        if HAS_V250_CORE and hasattr(v250, "compute_effective_wind"):
            tmp_eff_w = v250.compute_effective_wind(final_w, final_g, shelter_mult=sh_mult)
        else:
            tmp_eff_w = round((final_w + min(5.0, 0.20 * max(0.0, final_g - final_w))) * sh_mult, 1)

        metar_act_p = bool(m_obs.get("active_precip", False))
        metar_act_h = bool(m_obs.get("active_heavy_precip", False))
        metar_pr_mm = float(m_obs.get("precip_mm_hr", 0.0) or 0.0)
        lat_chk = float(venue_lat) if venue_lat is not None else 40.0
        lon_chk = float(venue_lon) if venue_lon is not None else -85.0
        is_sw_or_warm = bool((lat_chk <= 36.5 and lon_chk <= -90.0) or (lat_chk <= 35.5) or (final_t >= 50.0))
        is_cold_or_gale = bool(final_t <= 42.0 or final_sn >= 1.5 or tmp_eff_w >= 18.0)

        if metar_pr_mm > final_pr:
            final_pr = round(metar_pr_mm, 2)
            if final_sn == 0.0:
                final_rn = round(max(final_rn, metar_pr_mm), 2)

        if metar_act_h or (metar_act_p and (final_pr >= HEAVY_STORM_PRECIP_MM or final_wc in HEAVY_STORM_WMO_SET or metar_pr_mm >= 1.5)):
            if final_pr < HEAVY_STORM_PRECIP_MM and metar_act_h:
                final_pr = HEAVY_STORM_PRECIP_MM
                if final_sn == 0.0:
                    final_rn = max(final_rn, HEAVY_STORM_PRECIP_MM)
            if final_wc == 0:
                final_wc = 95 if m_obs.get("active_thunder") else 65
            heavy_storm_flag = True
            heavy_storm_verified = True
            heavy_storm_diamond_ok = True
            metar_status = "CONFIRMED_PRECIP"
        elif has_storm_alert and (base_heavy or final_pr >= 1.5 or tmp_eff_w >= 14.0):
            heavy_storm_flag = True
            heavy_storm_verified = True
            heavy_storm_diamond_ok = True
            metar_status = "CONFIRMED_ALERT"
        elif base_heavy and is_sw_or_warm and (not is_cold_or_gale) and m_obs.get("station_id") and (not metar_act_p) and (not has_storm_alert):
            heavy_storm_verified = True
            if nws_pop < 65:
                final_pr = round(final_pr * 0.50, 2)
                final_rn = round(final_rn * 0.50, 2)
                if final_wc in HEAVY_STORM_WMO_SET:
                    final_wc = 61 if final_pr >= 0.5 else 0
                heavy_storm_flag = False
                heavy_storm_diamond_ok = False
                metar_status = "SW_DRY_UNCONFIRMED_HOLD"
            else:
                heavy_storm_flag = True
                heavy_storm_diamond_ok = bool(tmp_eff_w >= 14.0)
                metar_status = "SW_DRY_HIGH_POP_CAUTION"
        else:
            metar_status = "OBS_MATCHED_DRY" if (not metar_act_p) else "OBS_LIGHT_PRECIP"

        metar_meta = {
            "metar_station": m_obs.get("station_id", ""),
            "metar_type": m_obs.get("report_type", ""),
            "metar_dist_mi": m_obs.get("distance_mi"),
            "metar_age_min": m_obs.get("age_min"),
            "metar_obs_utc": m_obs.get("obs_time_utc", ""),
            "metar_temp_f": m_obs.get("temp_f"),
            "metar_wind_mph": m_obs.get("wind_mph"),
            "metar_wx": m_obs.get("wx_string") or "DRY/CLR",
            "metar_precip_mm": metar_pr_mm,
            "metar_status": metar_status,
            "nws_alerts": nws_alerts_list,
        }

    out["temperature_f"] = final_t
    out["wind_mph"] = final_w
    out["wind_gusts_mph"] = final_g
    out["precipitation"] = round(final_pr, 2)
    out["rain"] = round(final_rn, 2)
    out["snowfall"] = round(final_sn, 2)
    out["weather_code"] = final_wc
    out["heavy_storm"] = bool(heavy_storm_flag)
    if heavy_storm_verified is not None:
        out["heavy_storm_verified"] = True
        out["heavy_storm_diamond_eligible"] = bool(heavy_storm_diamond_ok)
    else:
        out["heavy_storm_diamond_eligible"] = bool(heavy_storm_flag)

    if HAS_V250_CORE and hasattr(v250, "compute_effective_wind"):
        out["eff_wind_mph"] = v250.compute_effective_wind(final_w, final_g, shelter_mult=sh_mult)
    else:
        gust_add = min(5.0, 0.20 * max(0.0, final_g - final_w))
        out["eff_wind_mph"] = round((final_w + gust_add) * sh_mult, 1)

    if HAS_V250_CORE and hasattr(v250, "smooth_wind_drag"):
        try:
            out["smooth_wind_drag"] = v250.smooth_wind_drag(False, final_w, final_g, final_pr, shelter_mult=sh_mult, w_code=final_wc, snow=final_sn)
        except TypeError:
            out["smooth_wind_drag"] = v250.smooth_wind_drag(False, final_w, final_g, final_pr, shelter_mult=sh_mult)

    if HAS_V250_CORE and hasattr(v250, "derive_weather_badges"):
        try:
            out["weather_badges"] = v250.derive_weather_badges(final_t, final_w, final_g, final_rn, final_sn, final_pr, final_wc, is_dome=False, shelter_mult=sh_mult)
        except TypeError:
            out["weather_badges"] = derive_weather_badges(final_t, final_w, final_g, final_rn, final_sn, final_pr, final_wc, is_dome=False)
    else:
        out["weather_badges"] = derive_weather_badges(final_t, final_w, final_g, final_rn, final_sn, final_pr, final_wc, is_dome=False)

    if nws_weather:
        src_base = f"NWS+OpenMeteo ({int(round(w_nws * 100))}/{int(round((1.0 - w_nws) * 100))})"
        out["weather_source"] = f"{src_base} + METAR({metar_meta['metar_station']})" if metar_meta.get("metar_station") else src_base
        cc_obj = {
            "primary": "NWS+OpenMeteo+METAR" if metar_meta.get("metar_station") else "NWS+OpenMeteo",
            "nws_weight_pct": int(round(w_nws * 100)),
            "nws_temp_f": nws_t,
            "om_temp_f": round(om_t, 1),
            "nws_wind_mph": nws_w,
            "om_wind_mph": round(om_w, 1),
            "nws_pop_pct": nws_pop,
            "nws_short": nws_sf,
            "temp_diff_f": temp_diff,
            "wind_diff_mph": wind_diff,
            "metar_status": metar_status,
        }
    else:
        out["weather_source"] = f"OpenMeteo + METAR({metar_meta['metar_station']})" if metar_meta.get("metar_station") else out.get("weather_source", "OpenMeteo")
        cc_obj = {
            "primary": "OpenMeteo+METAR" if metar_meta.get("metar_station") else "OpenMeteo_Only",
            "om_temp_f": round(om_t, 1),
            "om_wind_mph": round(om_w, 1),
            "metar_status": metar_status,
            "note": "Outside NWS 7-day/US window — Open-Meteo 3h kickoff forecast active",
        }
    cc_obj.update(metar_meta)
    out["weather_crosscheck"] = cc_obj
    return out


def _norm_venue_key(name):
    if not name:
        return ""
    s = str(name).lower()
    for ch, rep in (
        ("á", "a"), ("à", "a"), ("é", "e"), ("è", "e"), ("í", "i"),
        ("ó", "o"), ("ò", "o"), ("ú", "u"), ("ñ", "n"),
        ("–", " "), ("—", " "), ("-", " "), ("'", ""), ("’", ""), (".", ""),
    ):
        s = s.replace(ch, rep)
    return re.sub(r"\s+", " ", s).strip()


# Verified 2026-27 Bowl, CFP & Major Neutral-Site Stadium Directory
# Guarantees exact lat/lon/elev/tz/is_dome even when geocoding misses or an upstream table has stale coords.
SCRAPER_NEUTRAL_VENUE_COORDS = {
    "hiram bithorn stadium":                {"venue": "Hiram Bithorn Stadium", "lat": 18.4167, "lon": -66.0731, "elev_m": 10,   "tz": -4,  "is_dome": False},
    "juan ramon loubriel stadium":          {"venue": "Juan Ramón Loubriel Stadium", "lat": 18.3931, "lon": -66.1506, "elev_m": 18, "tz": -4, "is_dome": False},
    "navy marine corps memorial stadium":   {"venue": "Navy-Marine Corps Memorial Stadium", "lat": 38.9847, "lon": -76.5072, "elev_m": 12, "tz": -5, "is_dome": False},
    "state farm stadium":                   {"venue": "State Farm Stadium", "lat": 33.5276, "lon": -112.2626, "elev_m": 328,  "tz": -7,  "is_dome": True},
    "at&t stadium":                         {"venue": "AT&T Stadium", "lat": 32.7473, "lon": -97.0945, "elev_m": 184,         "tz": -6,  "is_dome": True},
    "mercedes benz stadium":                {"venue": "Mercedes-Benz Stadium", "lat": 33.7554, "lon": -84.4010, "elev_m": 305, "tz": -5, "is_dome": True},
    "rose bowl":                            {"venue": "Rose Bowl", "lat": 34.1613, "lon": -118.1676, "elev_m": 251,           "tz": -8,  "is_dome": False},
    "rose bowl stadium":                    {"venue": "Rose Bowl", "lat": 34.1613, "lon": -118.1676, "elev_m": 251,           "tz": -8,  "is_dome": False},
    "hard rock stadium":                    {"venue": "Hard Rock Stadium", "lat": 25.9580, "lon": -80.2389, "elev_m": 3,      "tz": -5,  "is_dome": False},
    "caesars superdome":                    {"venue": "Caesars Superdome", "lat": 29.9511, "lon": -90.0812, "elev_m": 2,      "tz": -6,  "is_dome": True},
    "ford center at the star":              {"venue": "Ford Center at The Star", "lat": 33.1092, "lon": -96.8289, "elev_m": 213, "tz": -6, "is_dome": True},
    "raymond james stadium":                {"venue": "Raymond James Stadium", "lat": 27.9759, "lon": -82.5033, "elev_m": 12, "tz": -5,  "is_dome": False},
    "camping world stadium":                {"venue": "Camping World Stadium", "lat": 28.5390, "lon": -81.4028, "elev_m": 30, "tz": -5,  "is_dome": False},
    "acrisure bounce house":                {"venue": "Acrisure Bounce House", "lat": 28.6080, "lon": -81.1924, "elev_m": 20, "tz": -5,  "is_dome": False},
    "everbank stadium":                     {"venue": "EverBank Stadium", "lat": 30.3240, "lon": -81.6373, "elev_m": 5,       "tz": -5,  "is_dome": False},
    "nissan stadium":                       {"venue": "Nissan Stadium", "lat": 36.1665, "lon": -86.7713, "elev_m": 130,       "tz": -6,  "is_dome": False},
    "bank of america stadium":              {"venue": "Bank of America Stadium", "lat": 35.2258, "lon": -80.8528, "elev_m": 215, "tz": -5, "is_dome": False},
    "allegiant stadium":                    {"venue": "Allegiant Stadium", "lat": 36.0909, "lon": -115.1833, "elev_m": 610,   "tz": -8,  "is_dome": True},
    "reliant stadium":                      {"venue": "NRG Stadium", "lat": 29.6847, "lon": -95.4107, "elev_m": 15,           "tz": -6,  "is_dome": True},
    "nrg stadium":                          {"venue": "NRG Stadium", "lat": 29.6847, "lon": -95.4107, "elev_m": 15,           "tz": -6,  "is_dome": True},
    "alamodome":                            {"venue": "Alamodome", "lat": 29.4169, "lon": -98.4789, "elev_m": 198,            "tz": -6,  "is_dome": True},
    "snapdragon stadium":                   {"venue": "Snapdragon Stadium", "lat": 32.7844, "lon": -117.1228, "elev_m": 14,   "tz": -8,  "is_dome": False},
    "sun bowl":                             {"venue": "Sun Bowl", "lat": 31.7733, "lon": -106.5078, "elev_m": 1189,           "tz": -7,  "is_dome": False},
    "sun bowl stadium":                     {"venue": "Sun Bowl", "lat": 31.7733, "lon": -106.5078, "elev_m": 1189,           "tz": -7,  "is_dome": False},
    "university stadium (nm)":              {"venue": "University Stadium (NM)", "lat": 35.0672, "lon": -106.6283, "elev_m": 1554, "tz": -7, "is_dome": False},
    "albertsons stadium":                   {"venue": "Albertsons Stadium", "lat": 43.6028, "lon": -116.1958, "elev_m": 823,  "tz": -7,  "is_dome": False},
    "brooks stadium (sc)":                  {"venue": "Brooks Stadium (SC)", "lat": 33.7945, "lon": -79.0136, "elev_m": 18,   "tz": -5,  "is_dome": False},
    "cramton bowl":                         {"venue": "Cramton Bowl", "lat": 32.3794, "lon": -86.2932, "elev_m": 68,          "tz": -6,  "is_dome": False},
    "independence stadium":                 {"venue": "Independence Stadium", "lat": 32.4757, "lon": -93.7919, "elev_m": 61,  "tz": -6,  "is_dome": False},
    "amon g carter stadium":                {"venue": "Amon G. Carter Stadium", "lat": 32.7097, "lon": -97.3681, "elev_m": 185, "tz": -6, "is_dome": False},
    "clarence tc ching athletics complex":  {"venue": "Clarence T.C. Ching Athletics Complex", "lat": 21.2943, "lon": -157.8160, "elev_m": 12, "tz": -10, "is_dome": False},
    "yankee stadium":                       {"venue": "Yankee Stadium", "lat": 40.8296, "lon": -73.9262, "elev_m": 15,        "tz": -5,  "is_dome": False},
    "fenway park":                          {"venue": "Fenway Park", "lat": 42.3467, "lon": -71.0972, "elev_m": 6,            "tz": -5,  "is_dome": False},
    "hancock whitney stadium":              {"venue": "Hancock Whitney Stadium", "lat": 30.6954, "lon": -88.1819, "elev_m": 45, "tz": -6, "is_dome": False},
    "mountain america stadium":             {"venue": "Mountain America Stadium", "lat": 33.4264, "lon": -111.9325, "elev_m": 355, "tz": -7, "is_dome": False},
    "protective stadium":                   {"venue": "Protective Stadium", "lat": 33.5270, "lon": -86.8099, "elev_m": 185,   "tz": -6,  "is_dome": False},
    "gerald j ford stadium":                {"venue": "Gerald J. Ford Stadium", "lat": 32.8369, "lon": -96.7828, "elev_m": 168, "tz": -6, "is_dome": False},
    "casino del sol stadium":               {"venue": "Casino Del Sol Stadium", "lat": 32.2289, "lon": -110.9489, "elev_m": 738, "tz": -7, "is_dome": False},
    "simmons bank liberty stadium":         {"venue": "Simmons Bank Liberty Stadium", "lat": 35.1209, "lon": -89.9771, "elev_m": 85, "tz": -6, "is_dome": False},
    "metlife stadium":                      {"venue": "MetLife Stadium", "lat": 40.8128, "lon": -74.0742, "elev_m": 2,        "tz": -5,  "is_dome": False},
    "lucas oil stadium":                    {"venue": "Lucas Oil Stadium", "lat": 39.7601, "lon": -86.1639, "elev_m": 218,    "tz": -5,  "is_dome": True},
    "ford field":                           {"venue": "Ford Field", "lat": 42.3400, "lon": -83.0456, "elev_m": 183,           "tz": -5,  "is_dome": True},
}

# Unordered matchup+date-window overrides for 2026-27 Bowl edge cases & CFP Quarterfinal TBD lookaheads
SCRAPER_NEUTRAL_MATCHUP_OVERRIDES_2026 = {
    frozenset(("FRES", "USA")):  {**SCRAPER_NEUTRAL_VENUE_COORDS["hiram bithorn stadium"],              "neutral": True, "window": ("2026-12-14", "2026-12-19")},
    frozenset(("ARMY", "VT")):   {**SCRAPER_NEUTRAL_VENUE_COORDS["navy marine corps memorial stadium"], "neutral": True, "window": ("2026-12-25", "2026-12-30")},
    # CFP Quarterfinal lookaheads (books post conditional lines before First Round winners populate ESPN)
    frozenset(("MIA",  "UTAH")): {**SCRAPER_NEUTRAL_VENUE_COORDS["state farm stadium"],                 "neutral": True, "window": ("2026-12-28", "2027-01-02")},
    frozenset(("TTU",  "UTAH")): {**SCRAPER_NEUTRAL_VENUE_COORDS["state farm stadium"],                 "neutral": True, "window": ("2026-12-28", "2027-01-02")},
    frozenset(("IOWA", "ND")):   {**SCRAPER_NEUTRAL_VENUE_COORDS["at&t stadium"],                       "neutral": True, "window": ("2026-12-29", "2027-01-03")},
    frozenset(("TENN", "ND")):   {**SCRAPER_NEUTRAL_VENUE_COORDS["at&t stadium"],                       "neutral": True, "window": ("2026-12-29", "2027-01-03")},
    frozenset(("BYU",  "UGA")):  {**SCRAPER_NEUTRAL_VENUE_COORDS["mercedes benz stadium"],              "neutral": True, "window": ("2026-12-29", "2027-01-03")},
    frozenset(("IND",  "UGA")):  {**SCRAPER_NEUTRAL_VENUE_COORDS["mercedes benz stadium"],              "neutral": True, "window": ("2026-12-29", "2027-01-03")},
    frozenset(("BSU",  "WAKE")): {**SCRAPER_NEUTRAL_VENUE_COORDS["rose bowl"],                          "neutral": True, "window": ("2026-12-29", "2027-01-03")},
    frozenset(("TEX",  "WAKE")): {**SCRAPER_NEUTRAL_VENUE_COORDS["rose bowl"],                          "neutral": True, "window": ("2026-12-29", "2027-01-03")},
}


def _parse_iso_dt_utc(iso_str):
    if not iso_str:
        return None
    s = str(iso_str).strip()
    for fmt, sl in (("%Y-%m-%dT%H:%M:%SZ", 20), ("%Y-%m-%dT%H:%M:%S", 19), ("%Y-%m-%d", 10)):
        try:
            return datetime.strptime(s[:sl], fmt).replace(tzinfo=timezone.utc)
        except Exception:
            pass
    return None


def _pick_best_espn_candidate(cands, target_date_str="", swapped=False):
    if not cands:
        return None
    if isinstance(cands, dict):
        cands = [cands]
    t_dt = _parse_iso_dt_utc(target_date_str)
    chosen = None
    if t_dt is not None:
        best_diff = None
        for rec in cands:
            r_dt = _parse_iso_dt_utc(rec.get("commence_date") or "")
            if r_dt is None:
                diff_days = 1.0
            else:
                diff_days = abs((r_dt.date() - t_dt.date()).days)
                if diff_days > 2:
                    continue  # Strict ±48h rematch guard: never cross-match Week 6 vs Week 17/Playoffs
            if best_diff is None or diff_days < best_diff:
                best_diff = diff_days
                chosen = rec
    else:
        chosen = cands[-1]
    if not chosen:
        return None
    if not swapped:
        return chosen
    sw = dict(chosen)
    sw["home_score"] = chosen.get("away_score", 0)
    sw["away_score"] = chosen.get("home_score", 0)
    sw["_espn_swapped"] = True
    return sw


def lookup_espn_event(espn_scores, league, away_code, home_code, away_full="", home_full="", commence_str=""):
    """Looks up an ESPN scoreboard event by exact (away, home) first, then falls back to
    reversed (home, away) for neutral-site bowls/international games where The Odds API
    and ESPN disagree on home/away designation. When commence_str is supplied, enforces a
    strict ±48h (±2 day) date window so divisional/playoff rematches never cross-contaminate.
    When matched in reverse order, returns a copy with home_score and away_score swapped.
    """
    if not espn_scores:
        return None
    lg = str(league or "NFL").upper()
    a_c = ESPN_CODE_MAP.get(str(away_code or "").upper(), str(away_code or "").upper())
    h_c = ESPN_CODE_MAP.get(str(home_code or "").upper(), str(home_code or "").upper())
    a_leg = LEGACY_CODE_MAP.get(a_c, a_c)
    h_leg = LEGACY_CODE_MAP.get(h_c, h_c)
    a_fn = normalize_team_key(away_full) if away_full else ""
    h_fn = normalize_team_key(home_full) if home_full else ""
    date_buckets = espn_scores.get("__by_key__") if isinstance(espn_scores, dict) else None

    def _fetch_key(k):
        if date_buckets and k in date_buckets:
            return date_buckets[k]
        val = espn_scores.get(k)
        return [val] if isinstance(val, dict) else []

    # 1. Exact orientation lookup
    exact_keys = []
    if a_fn and h_fn:
        exact_keys.append(f"{lg}:name:{a_fn}__{h_fn}")
    if a_c and h_c:
        exact_keys.append(f"{lg}_{a_c}_{h_c}")
    if a_leg and h_leg and (a_leg != a_c or h_leg != h_c):
        exact_keys.append(f"{lg}_{a_leg}_{h_leg}")
    for k in exact_keys:
        hit = _pick_best_espn_candidate(_fetch_key(k), commence_str, swapped=False)
        if hit:
            return hit

    # 2. Unordered / reversed orientation fallback (critical for neutral-site bowls like FRES@USA vs ESPN USA@FRES)
    rev_keys = []
    if a_fn and h_fn:
        rev_keys.append(f"{lg}:name:{h_fn}__{a_fn}")
    if a_c and h_c:
        rev_keys.append(f"{lg}_{h_c}_{a_c}")
    if a_leg and h_leg and (a_leg != a_c or h_leg != h_c):
        rev_keys.append(f"{lg}_{h_leg}_{a_leg}")
    for k in rev_keys:
        hit = _pick_best_espn_candidate(_fetch_key(k), commence_str, swapped=True)
        if hit:
            return hit
    return None


def resolve_scraper_neutral_venue(espn_venue_info, league, away_code, home_code, commence_str=""):
    """Resolves verified neutral-site coordinates, elevation, timezone & dome status cleanly:
      1. Exact 2026-27 unordered matchup+date override (fixes FRES@USA, ARMY@VT, and CFP QF TBD lookaheads).
      2. Exact ESPN neutralSite=True stadium match against SCRAPER_NEUTRAL_VENUE_COORDS (guarantees accurate
         coords for every Bowl/CFP venue while preserving home-field advantage on campus bowls like CONN@FAU).
      3. Falls back to v250.resolve_venue_from_espn / v250.resolve_neutral_venue_override for unlisted venues.
    """
    lg = str(league or "NFL").upper()
    a_c = ESPN_CODE_MAP.get(str(away_code or "").upper(), str(away_code or "").upper())
    h_c = ESPN_CODE_MAP.get(str(home_code or "").upper(), str(home_code or "").upper())
    dt_ymd = str(commence_str or "")[:10]

    if lg == "NCAA":
        ov = SCRAPER_NEUTRAL_MATCHUP_OVERRIDES_2026.get(frozenset((a_c, h_c)))
        if ov:
            win = ov.get("window")
            if not dt_ymd or not win or (win[0] <= dt_ymd <= win[1]):
                return dict(ov)

    if isinstance(espn_venue_info, dict) and espn_venue_info.get("neutral_site"):
        v_norm = _norm_venue_key(espn_venue_info.get("venue_name", ""))
        if v_norm and v_norm in SCRAPER_NEUTRAL_VENUE_COORDS:
            rec = dict(SCRAPER_NEUTRAL_VENUE_COORDS[v_norm])
            if espn_venue_info.get("indoor") is not None:
                rec["is_dome"] = bool(espn_venue_info["indoor"]) or bool(rec.get("is_dome", False))
            rec["neutral"] = True
            return rec

    if HAS_V250_CORE and hasattr(v250, "resolve_venue_from_espn"):
        return v250.resolve_venue_from_espn(espn_venue_info, league, away_code, home_code, commence_str)
    if HAS_V250_CORE and hasattr(v250, "resolve_neutral_venue_override"):
        return v250.resolve_neutral_venue_override(league, away_code, home_code, commence_str)
    return None


def fetch_espn_scores():
    score_lookup = {"__by_key__": {}}
    now_utc = datetime.now(timezone.utc)
    start_str = (now_utc - timedelta(days=10)).strftime("%Y%m%d")
    end_str = (now_utc + timedelta(days=25)).strftime("%Y%m%d")

    endpoints = [
        ("NFL", f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?limit=100&dates={start_str}-{end_str}"),
        ("NFL", "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"),
        ("NCAA", f"https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?groups=80&limit=200&dates={start_str}-{end_str}"),
        ("NCAA", "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?groups=80&limit=150"),
        ("NCAA", "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?groups=80&limit=200&seasontype=3"),
    ]
    # Also add single-day NCAA & NFL queries for the past 4 days in case ESPN rejects wide ranges during Bowl Season
    for d_off in range(-4, 2):
        ymd = (now_utc + timedelta(days=d_off)).strftime("%Y%m%d")
        endpoints.append(("NCAA", f"https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?groups=80&limit=200&dates={ymd}"))
        endpoints.append(("NFL", f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?limit=100&dates={ymd}"))

    by_key = score_lookup["__by_key__"]

    def _index_rec(k, rec):
        score_lookup[k] = rec
        lst = by_key.setdefault(k, [])
        eid = rec.get("event_id")
        for idx, existing in enumerate(lst):
            if eid and existing.get("event_id") == eid:
                lst[idx] = rec
                return
        lst.append(rec)

    for lg, url in endpoints:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=8)
            if resp.status_code == 200:
                events = resp.json().get("events", [])
                for ev in events:
                    event_id = ev.get("id")
                    comps = ev.get("competitions", [])
                    if not comps:
                        continue
                    comp = comps[0]
                    status_type = comp.get("status", {}).get("type", {})
                    state = status_type.get("state", "pre")
                    completed = bool(status_type.get("completed", False))

                    competitors = comp.get("competitors", [])
                    home_c = next((c for c in competitors if c.get("homeAway") == "home"), None)
                    away_c = next((c for c in competitors if c.get("homeAway") == "away"), None)
                    if not home_c or not away_c:
                        continue

                    h_team_obj = home_c.get("team", {})
                    a_team_obj = away_c.get("team", {})
                    h_abbr = ESPN_CODE_MAP.get(h_team_obj.get("abbreviation", ""), h_team_obj.get("abbreviation", ""))
                    a_abbr = ESPN_CODE_MAP.get(a_team_obj.get("abbreviation", ""), a_team_obj.get("abbreviation", ""))
                    h_full_espn = normalize_team_key(h_team_obj.get("displayName") or h_team_obj.get("name") or "")
                    a_full_espn = normalize_team_key(a_team_obj.get("displayName") or a_team_obj.get("name") or "")
                    h_score = int(float(home_c.get("score", 0) or 0))
                    a_score = int(float(away_c.get("score", 0) or 0))

                    venue_obj = comp.get("venue") or {}
                    venue_addr = venue_obj.get("address") or {}
                    rec_payload = {
                        "event_id": event_id,
                        "league": lg,
                        "state": state,
                        "completed": completed,
                        "home_abbr": h_abbr,
                        "away_abbr": a_abbr,
                        "commence_date": str(ev.get("date") or comp.get("date") or "")[:10],
                        "home_score": h_score,
                        "away_score": a_score,
                        "neutral_site": bool(comp.get("neutralSite", False)),
                        "venue_name": (venue_obj.get("fullName") or "").strip(),
                        "indoor": venue_obj.get("indoor"),
                        "city": (venue_addr.get("city") or "").strip(),
                        "venue_state": (venue_addr.get("state") or "").strip(),
                        "country": (venue_addr.get("country") or "").strip(),
                        "event_name": str(ev.get("name") or ev.get("shortName") or "").strip(),
                        "bowl_headline": " ".join(
                            [str(ev.get("name") or "").strip()]
                            + [str(n.get("headline") or "").strip() for n in (comp.get("notes") or []) if isinstance(n, dict) and n.get("headline")]
                        ).strip(),
                    }
                    _index_rec(f"{lg}_{a_abbr}_{h_abbr}", rec_payload)
                    _index_rec(f"{a_abbr}_{h_abbr}", rec_payload)
                    if a_full_espn and h_full_espn:
                        _index_rec(f"{lg}:name:{a_full_espn}__{h_full_espn}", rec_payload)
                        _index_rec(f"name:{a_full_espn}__{h_full_espn}", rec_payload)
        except Exception as e:
            print(f"[ESPN Scoreboard Notice] {e}")

    return score_lookup

def _f(val, default=0.0):
    if val is None or val == "":
        return float(default)
    try:
        return float(val)
    except (ValueError, TypeError):
        return float(default)

def _i(val, default=0):
    if val is None or val == "":
        return int(default)
    try:
        return int(round(float(val)))
    except (ValueError, TypeError):
        return int(default)

def _parse_final_score_str(score_str):
    """Parses 'AWAY 16 - HOME 19' into (away_pts, home_pts) so archived FINAL games always grade cleanly."""
    if not score_str or not isinstance(score_str, str):
        return None
    m = re.search(r"\s(\d+)\s*-\s*[A-Za-z0-9().&]+\s+(\d+)", score_str)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None

def _find_registry_meta_by_code(code, league="NFL"):
    c = LEGACY_CODE_MAP.get(str(code or "").upper(), str(code or "").upper())
    reg = NFL_TEAM_REGISTRY if league == "NFL" else NCAA_TEAM_REGISTRY
    for name, meta in reg.items():
        if meta.get("code") == c:
            return meta
    return None

def calc_ten_zone_elevation(env_weather, away_elev_m, home_elev_m=None, is_neutral=False):
    h_venue_m = _f(env_weather.get("elevation_m"), 0.0)
    h_away_m = _f(away_elev_m, 150.0)
    h_home_m = _f(home_elev_m, h_venue_m if not is_neutral else 150.0) if home_elev_m is not None else (150.0 if is_neutral else h_venue_m)
    venue_ft = h_venue_m * 3.28084
    zones = [
        (100,   0.1, -0.03, -0.01),
        (200,   0.2, -0.06, -0.02),
        (300,   0.3, -0.10, -0.03),
        (500,   0.5, -0.16, -0.05),
        (800,   0.8, -0.26, -0.09),
        (1300,  1.3, -0.42, -0.14),
        (2100,  2.1, -0.68, -0.23),
        (3400,  3.4, -1.10, -0.37),
        (5500,  5.5, -1.78, -0.60),
        (99999, 8.9, -2.88, -0.97),
    ]

    def _zone_for(abs_ft):
        for idx, (mft, wz, ap, dp) in enumerate(zones, start=1):
            if abs_ft <= mft:
                return idx, wz, ap, dp
        return 10, 8.9, -2.88, -0.97

    away_dft = (h_venue_m - h_away_m) * 3.28084
    home_dft = (h_venue_m - h_home_m) * 3.28084 if is_neutral else 0.0

    if not is_neutral:
        delta_ft = away_dft
        z_idx, z_wz, asc_pt, desc_pt = _zone_for(abs(delta_ft))
        is_ascent = (delta_ft >= 0)
        raw_base_pt = asc_pt if is_ascent else desc_pt
        high_alt_mult = (GOLDEN_RATIO_PHI if venue_ft >= 6000 else 1.382) if (is_ascent and z_idx >= 7) else 1.0
        psi_elev = round(raw_base_pt * high_alt_mult, 3)
        hypoxic = bool(is_ascent and (z_idx >= 7 or (venue_ft >= 6000 and delta_ft >= 1000)))
        elev_tot_drag = 0.0
        if is_ascent and z_idx >= 7:
            elev_tot_drag = round(max(-3.8, -(0.70 * z_wz) - (0.85 if venue_ft >= 6500 else 0.0)), 2)
        elif is_ascent and venue_ft >= 5000 and delta_ft >= 500:
            elev_tot_drag = round(-0.55 * z_wz, 2)
        return {
            "zone": z_idx, "spread_zone": z_idx, "wz": z_wz, "psi_elev": psi_elev,
            "hypoxic": hypoxic, "hypoxic_home": False, "both_climbing": False,
            "elev_tot_drag": elev_tot_drag
        }

    # Neutral-site symmetric M11 physics: net climb differential for spreads, max climb for 4Q total stamina drag
    away_climb = max(0.0, away_dft)
    home_climb = max(0.0, home_dft)
    max_climb = max(away_climb, home_climb)
    both_climbing = bool(away_climb >= 1300.0 and home_climb >= 1300.0)

    if max_climb > 0.0:
        sp_dft = away_climb - home_climb
        sp_z, sp_wz, sp_asc, _ = _zone_for(abs(sp_dft))
        sp_mult = (GOLDEN_RATIO_PHI if venue_ft >= 6000 else 1.382) if (sp_z >= 7) else 1.0
        psi_elev = round((sp_asc * sp_mult) if sp_dft >= 0.0 else -(sp_asc * sp_mult), 3)
        climb_z, climb_wz, _, _ = _zone_for(max_climb)
    else:
        sp_dft = away_dft - home_dft
        sp_z, sp_wz, _, sp_desc = _zone_for(abs(sp_dft))
        psi_elev = round(sp_desc if sp_dft <= 0.0 else -sp_desc, 3)
        climb_z, climb_wz = sp_z, sp_wz

    hypoxic_away = bool(sp_dft >= 1300.0 and (sp_z >= 7 or (venue_ft >= 6000 and sp_dft >= 1000)))
    hypoxic_home = bool(sp_dft <= -1300.0 and (sp_z >= 7 or (venue_ft >= 6000 and abs(sp_dft) >= 1000)))
    elev_tot_drag = 0.0
    if max_climb > 0.0 and climb_z >= 7:
        elev_tot_drag = round(max(-3.8, -(0.70 * climb_wz) - (0.85 if venue_ft >= 6500 else 0.0)), 2)
    elif max_climb >= 500.0 and venue_ft >= 5000:
        elev_tot_drag = round(-0.55 * climb_wz, 2)

    return {
        "zone": climb_z if max_climb > 0.0 else sp_z,
        "spread_zone": sp_z,
        "wz": climb_wz if max_climb > 0.0 else sp_wz,
        "psi_elev": psi_elev,
        "hypoxic": hypoxic_away,
        "hypoxic_home": hypoxic_home,
        "both_climbing": both_climbing,
        "elev_tot_drag": elev_tot_drag
    }

def calc_coupled_balls_deep_psi(home_meta, away_meta, env_weather):
    h = _f(env_weather.get("elevation_m"), 0.0)
    re = 6371000.0
    g_sea = 9.80665
    g_alt = g_sea * ((re / (re + h)) ** 2)
    delta_g = g_alt - g_sea

    temp_f = _f(env_weather.get("temperature_f"), 72.0)
    temp_k = ((temp_f - 32.0) * 5.0 / 9.0) + 273.15
    std_p = _std_station_pressure_hpa(h)
    p_hpa_use = _f(env_weather.get("pressure_hpa"), std_p)
    if h >= 250.0 and (abs(p_hpa_use - 1013.25) < 0.15 or p_hpa_use > (std_p + 60.0)):
        p_hpa_use = std_p
    p_pa = p_hpa_use * 100.0
    pv_pa = 1000.0
    pd_pa = max(0.0, p_pa - pv_pa)
    rho_air = 1.204 if env_weather.get("is_dome") else ((pd_pa / (287.058 * temp_k)) + (pv_pa / (461.495 * temp_k)))

    f_h2o = 0.62
    f_lean = 1.0 - f_h2o - 0.015
    trace_sum = (0.00006 / 7874) + (0.0005 / 1738) + (0.012 / 1550) + (0.002 / 862) + (0.0015 / 968)
    inv_base = (f_h2o / 997.0) + (f_lean / 1100.0) + trace_sum
    rho_player_h = (1.0 / inv_base) - rho_air
    rho_player_0 = (1.0 / inv_base) - 1.225

    delta_fg_bio = 95.0 * (f_h2o + 0.014) * delta_g
    po2_drop = 1.0 - math.exp(-h / 8500.0)
    phi_bio_raw = (100.0 * (delta_fg_bio / (95.0 * g_sea))) + (10.0 * ((rho_player_h / rho_player_0) - 1.0)) + (2.5 * 1.45 * po2_drop)

    h_rank = home_meta["close_pct"]
    a_rank = away_meta["close_pct"]
    close_mult = 0.786 if h_rank >= 0.53 else 0.618
    phi_bio = phi_bio_raw * close_mult

    h_4q = 0.786 if h_rank >= 0.53 else 0.618
    a_4q = 0.786 if a_rank >= 0.53 else 0.618

    h_tov = 3.85 * (1.0 - away_meta["rz_dvoa"]) * ((0.382 + h_4q) * h_rank)
    a_tov = 3.85 * (1.0 - home_meta["rz_dvoa"]) * ((0.382 + a_4q) * a_rank)
    net_tov = h_tov - a_tov

    sum_val = phi_bio + net_tov
    sign = 1.0 if sum_val > 0 else (-1.0 if sum_val < 0 else 0.0)
    return round(max(-2.85, min(2.85, -(sign * math.sqrt(abs(phi_bio * net_tov))))), 3)

def calc_report_calibrated_bd_spread(og_tip_home_spread, vegas_home_spread, home_meta, away_meta, injury_diff, psi_11_12, elev_info, kickoff_local_hour, game_league):
    home_is_dog = vegas_home_spread > 0
    dog_m = home_meta if home_is_dog else away_meta
    fav_m = away_meta if home_is_dog else home_meta
    n_scale = 25.0 if game_league == "NCAA" else 16.0
    dog_streak = int(dog_m.get("streak", 0))
    fav_streak = int(fav_m.get("streak", 0))
    fav_poll = fav_m.get("poll_rank")
    fav_epa_rk = fav_m.get("epa_rank")
    if fav_poll is not None and fav_epa_rk is not None:
        norm_div = max(-1.35, min(1.35, (float(fav_epa_rk) - float(fav_poll)) / n_scale))
    else:
        streak_diff = max(-4, min(5, dog_streak - fav_streak))
        norm_div = max(-1.10, min(1.35, (0.22 * streak_diff) + (0.35 if home_is_dog else 0.0)))

    dog_havoc = max(0.75, min(1.35, 1.0 - float(dog_m.get("rz_dvoa", 0.0)) + ((float(dog_m.get("close_pct", 0.5)) - 0.5) * 0.45)))
    passive_damp = 0.35 if (dog_havoc < 0.85 and norm_div > 0 and dog_streak < 3) else 1.0
    spot_scalar = 1.25 if int(kickoff_local_hour or 13) >= 19 else 1.0
    delta_ctx = max(-1.618, min(1.618, norm_div * dog_havoc * passive_damp * spot_scalar))
    if (((not home_is_dog) and elev_info.get("hypoxic")) or (home_is_dog and elev_info.get("hypoxic_home"))) and delta_ctx > 0:
        delta_ctx = 0.0

    fn = 34.0 if abs(vegas_home_spread) <= 7.5 else 21.0
    m_rise_delta = (GOLDEN_RATIO_PHI / math.pi) * (fn / 76.0) * delta_ctx
    rise_home_adj = round((-1.0 if home_is_dog else 1.0) * (m_rise_delta * 3.5), 2)

    # v241: Verified QB injury shock now lives directly inside core Tip fair spread (zero double-counting!)
    eff_psi = psi_11_12 * (0.25 if (elev_info["hypoxic"] and psi_11_12 > 0) else 0.65)
    raw_overlay = eff_psi + elev_info["psi_elev"] + rise_home_adj
    capped_overlay = max(-3.5, min(3.5, raw_overlay))
    candidate_bd = og_tip_home_spread + capped_overlay

    # STRICT NO-OVERRULE GUARDRAIL: Balls Deep enhances or tempers Just the Tip — NEVER flips across Vegas onto the opposite team!
    tip_edge = og_tip_home_spread - vegas_home_spread
    if tip_edge != 0:
        bd_edge = candidate_bd - vegas_home_spread
        if (bd_edge > 0) != (tip_edge > 0):
            sign_tip = 1.0 if tip_edge > 0 else -1.0
            candidate_bd = vegas_home_spread + (sign_tip * min(0.25, abs(tip_edge)))
    return round(candidate_bd, 2)

def get_verified_qb_delta(team_tel):
    if not isinstance(team_tel, dict):
        return 0.0
    raw = float(team_tel.get("qb_replacement_delta", 0.0) or 0.0)
    if raw == 0.0:
        return 0.0
    injs = team_tel.get("injuries_summary")
    if isinstance(injs, list) and len(injs) > 0:
        if not any("(QB," in str(s).upper() for s in injs):
            return 0.0
    return round(max(-4.0, min(0.0, raw)), 2)

def _implied_prob_am(odds):
    o = float(odds or -110)
    return (abs(o) / (abs(o) + 100.0)) if o < 0 else (100.0 / (o + 100.0))

def _get_infinite_key_numbers(min_k=-105, max_k=105):
    """Generates the infinite football scoring key-number ladder:
    ..., -28, -24, -21, -17, -14, -10, -7, -3, 0, 3, 7, 10, 14, 17, 21, 24, 28, ...
    (alternating +3 / +4 scoring increments: 7*n and +/-(7*n + 3) in perpetuity)."""
    keys = {0.0}
    n = 0
    while True:
        k7 = 7 * n
        k3 = 7 * n + 3
        if k7 > max_k and k3 > max_k:
            break
        if k7 <= max_k:
            keys.add(float(k7))
            keys.add(float(-k7))
        if k3 <= max_k:
            keys.add(float(k3))
            keys.add(float(-k3))
        n += 1
    return sorted(k for k in keys if min_k <= k <= max_k)

_PERPETUAL_KEY_NUMBERS = _get_infinite_key_numbers(-105, 105)

def _calc_key_mass_bonus(lo, hi):
    """Sums historical probability mass across ALL key numbers crossed in [lo, hi) in perpetuity.
    Because a push is NOT a win (blue balls), crossing a whole key number at lo (lo <= k < hi) earns full mass credit."""
    core_weights = {
        0.0: 0.015,
        3.0: 0.045,
        7.0: 0.035,
        10.0: 0.025,
        13.0: 0.016,
        14.0: 0.022,
        17.0: 0.020,
        21.0: 0.014,
    }
    bonus = 0.0
    cnt = 0
    # Check all perpetual keys plus secondary +/-13 cluster
    check_keys = sorted(set(_PERPETUAL_KEY_NUMBERS) | {-13.0, 13.0})
    for kn in check_keys:
        if (lo - 1e-9) <= kn < (hi - 1e-9):
            w = core_weights.get(abs(kn), 0.010)
            bonus += w
            # Count primary key rungs (exclude secondary 13 from rung count so 13/14 acts as one scoring cluster)
            if abs(kn) != 13.0:
                cnt += 1
    return bonus, cnt

def calc_key_number_alt_spread(base_line, model_fair_line, base_odds=-110, logistic_k=LOGISTIC_K_TIGHT):
    """MODULE 3 UPGRADE (v237): 2-KEY-RUNG LADDER IN PERPETUITY (VARIANCE OF 2) + ALWAYS-ON WONG TEASER.
    Every spread buys across STRICTLY TWO full football key-number rungs in perpetuity
    (e.g. -20.5 -> -12.5, -14.5 -> -9.5, -8.5 -> -2.5, +2.5 -> +7.5, +5.5 -> +10.5, +13.5 -> +17.5),
    and ALWAYS pairs an active 6-pt (-120) or 7-pt (-135) Wong Teaser on every spread."""
    line = _f(base_line, 0.0)
    fair = _f(model_fair_line if model_fair_line is not None else line, line)
    bo = _i(base_odds, -110)
    if bo == 0:
        bo = -110
    base_prob = max(0.01, min(0.99, 1.0 / (1.0 + math.exp(-logistic_k * (line - fair)))))

    # Dynamic key-number window in perpetuity (handles any line magnitude, even +/- 60+)
    max_bound = max(105, int(abs(line)) + 28)
    keys = _PERPETUAL_KEY_NUMBERS if max_bound <= 105 else _get_infinite_key_numbers(-max_bound, max_bound)
    above = [k for k in keys if k >= line - 1e-9]
    k1, k2 = above[0], above[1]

    # Clear k2 cleanly with a .5 hook (never push); when k2 == -14, also clear -13 -> -12.5!
    if k2 == -14.0:
        alt_line = -12.5
    else:
        alt_line = round(k2 + 0.5, 1)

    pts_bought = round(alt_line - line, 1)
    if pts_bought <= 4.0:
        alt_odds = -185
    elif pts_bought <= 5.0:
        alt_odds = -210
    elif pts_bought <= 6.0:
        alt_odds = -235
    elif pts_bought <= 7.0:
        alt_odds = -265
    else:
        alt_odds = -295

    k1_lbl = f"#{int(abs(k1))}" if k1 != 0 else "#0"
    k2_lbl = "#13/#14" if k2 == -14.0 else (f"#{int(abs(k2))}" if k2 != 0 else "#0")
    fmt_alt = f"{'+' if alt_line > 0 else ''}{alt_line:.1f}"
    key_lbl = f"2-Key Buy ({k1_lbl}/{k2_lbl} -> {fmt_alt})"

    raw_alt_p = max(0.01, min(0.99, 1.0 / (1.0 + math.exp(-logistic_k * (alt_line - fair)))))
    bonus1, _ = _calc_key_mass_bonus(min(line, alt_line), max(line, alt_line))
    alt_prob = min(0.96, max(0.05, raw_alt_p + bonus1))
    d_tax = max(0.01, _implied_prob_am(alt_odds) - _implied_prob_am(bo))
    mer = round((alt_prob - base_prob) / d_tax, 2) if alt_line != line else 1.0
    alt_ev = calc_ev_pct(alt_prob, alt_odds)

    # ALWAYS-ON WONG TEASER: 6-pt (-120) if it crosses >=2 keys without landing on a push; else 7-pt (-135)
    t6 = round(line + 6.0, 1)
    crossed_6 = [k for k in keys if (line - 1e-9) <= k < (t6 - 1e-9)]
    lands_on_key_6 = any(abs(t6 - k) < 1e-9 for k in keys)
    if len(crossed_6) >= 2 and not lands_on_key_6:
        tier2_line = t6
        tier2_mode = "WONG_6PT"
        t_pts_str = "6-pt"
    else:
        tier2_line = round(line + 7.0, 1)
        tier2_mode = "WONG_7PT"
        t_pts_str = "7-pt"

    raw_t2 = max(0.01, min(0.99, 1.0 / (1.0 + math.exp(-logistic_k * (tier2_line - fair)))))
    bonus2, cnt2 = _calc_key_mass_bonus(min(line, tier2_line), max(line, tier2_line))
    t2_prob = min(0.96, max(0.05, raw_t2 + bonus2))
    tier2_prob_pct = round(t2_prob * 100.0, 1)
    t2_dec = (100.0 / 135.0) + 1.0 if tier2_mode == "WONG_7PT" else (100.0 / 120.0) + 1.0
    tier2_ev_pct = round(((t2_prob * t2_prob) * t2_dec - 1.0) * 100.0, 2)
    on_model_side = (line - fair) >= -0.25
    # Wong Teaser ALWAYS plays on the model's favored side!
    tier2_approved = bool(on_model_side)
    fmt_t2 = f"{'+' if tier2_line > 0 else ''}{tier2_line:.1f}"
    tier2_note = f"Wong {t_pts_str} Teaser ({fmt_t2} crosses {cnt2} keys)"
    tier2_label = f"[WONG TEASER] {fmt_t2} ({t_pts_str} | {tier2_prob_pct}% Win | {'+' if tier2_ev_pct > 0 else ''}{tier2_ev_pct}% 2L EV)"

    return {
        "alt_line": round(alt_line, 1),
        "alt_odds": int(alt_odds),
        "alt_prob": round(alt_prob, 4),
        "alt_win_pct": round(alt_prob * 100.0, 1),
        "mer": mer,
        "alt_ev_pct": alt_ev,
        "key_label": key_lbl,
        "alt_str": f"Alt {fmt_alt} ({alt_odds})",
        "tier2_line": tier2_line,
        "tier2_mode": tier2_mode,
        "tier2_note": tier2_note,
        "tier2_prob_pct": tier2_prob_pct,
        "tier2_ev_pct": tier2_ev_pct,
        "tier2_approved": tier2_approved,
        "tier2_label": tier2_label
    }

def calc_m7_weather_total_drag(env_weather, game_league="NFL", active_qb_out_cnt=0, is_late_season=False):
    """
    v241 M7 BALLISTIC WEATHER, GUST, PRECIPITATION, DOME & ACTIVE-QB TOTAL ADJUSTMENT:
    Wired directly into base Tip totals (and mirrored 1:1 in math_engine.js v325).
      - Dome: +1.25 NFL / +1.50 NCAA (damped if backup QB active).
      - Cold (<42°F) & Barometric Air Density (rho > 1.245): smooth non-stacked drag.
      - Effective Wind = max(sustained, 0.72 * gusts): -0.32 pts/mph above 10 mph (cap -6.5).
      - Precipitation: Snow -2.50 pts | Rain -1.50 pts.
      - Late-Season Outdoor Friction (Weeks 12-14+ cold/windy Rivalry Week grind): -0.75 NFL / -1.25 NCAA.
      - Active Starting QB Out (non-IR): -2.50 pts per active backup QB.
    """
    env = env_weather or {}
    is_dome = bool(env.get("is_dome", False))
    qb_drag = -2.50 * int(active_qb_out_cnt or 0)

    if is_dome:
        dome_boost = (1.25 if game_league == "NFL" else 1.50) if active_qb_out_cnt == 0 else 0.35
        return round(dome_boost + qb_drag, 2)

    temp_f = _f(env.get("temperature_f"), 58.0)
    wind_mph = _f(env.get("wind_mph"), 5.0)
    gusts_mph = _f(env.get("wind_gusts_mph"), wind_mph)
    press_hpa = _f(env.get("pressure_hpa"), 1013.25)
    rain = _f(env.get("rain"), 0.0)
    snow = _f(env.get("snowfall"), 0.0)
    badges = set(env.get("weather_badges") or [])

    temp_k = ((temp_f - 32.0) * 5.0 / 9.0) + 273.15
    p_pa = press_hpa * 100.0
    pv_pa = 1000.0
    rho = (max(0.0, p_pa - pv_pa) / (287.058 * temp_k)) + (pv_pa / (461.495 * temp_k))

    # Non-stacked cold & heavy-air density drag
    cold_drag = -min(2.80, max(0.0, (42.0 - temp_f) * 0.11))
    rho_drag = -min(1.20, max(0.0, ((rho - 1.245) / 0.025) * 0.60))

    # Effective wind (captures 28 mph Columbus/Cleveland gusts even when sustained is 10.6 mph!)
    eff_wind = max(wind_mph, 0.72 * gusts_mph)
    wind_drag = -min(6.50, max(0.0, (eff_wind - 10.0) * 0.32))

    # Precipitation drag
    precip_drag = 0.0
    if "SNOW" in badges or snow > 0.0:
        precip_drag = -2.50
    elif "RAIN" in badges or rain > 0.0:
        precip_drag = -1.50

    # Late-season / Rivalry Week outdoor grind friction (cold <=45°F or gusty eff_wind >=14 mph)
    late_drag = 0.0
    if is_late_season and (temp_f <= 45.0 or eff_wind >= 14.0):
        late_drag = -1.25 if game_league == "NCAA" else -0.75

    return round(max(-10.5, min(2.0, cold_drag + rho_drag + wind_drag + precip_drag + late_drag + qb_drag)), 2)


def calc_regime_safe_total_obj(vegas_total, og_tip_total, env_weather, tz_shift, elev_info, game_league="NFL", has_backup_qb=False):
    """v241 NON-REDUNDANT REGIME SAFE TOTALS ENGINE (1:1 parity with math_engine.js v325).
    Because M7 weather/gusts/precip/active-QB drag are now wired directly into base T_tip,
    Balls Deep layers ONLY M8 Circadian/TZ travel fatigue + M11 10-Zone Elevation hypoxia
    (plus Regime Safe Alt Totals at -175) with zero double-counting."""
    v_tot = _f(vegas_total if vegas_total is not None else og_tip_total, 45.0)
    is_dome = bool(env_weather.get("is_dome", False))
    temp_f = 72.0 if is_dome else _f(env_weather.get("temperature_f"), 58.0)
    wind_mph = 0.0 if is_dome else _f(env_weather.get("wind_mph"), 5.0)
    gusts_mph = 0.0 if is_dome else _f(env_weather.get("wind_gusts_mph"), wind_mph)
    eff_wind = max(wind_mph, 0.72 * gusts_mph)
    abs_tz = abs(_i(tz_shift, 0))
    elev_zone = _i(elev_info.get("zone"), 1)
    elev_tot_drag = _f(elev_info.get("elev_tot_drag"), 0.0)

    temp_k = ((temp_f - 32.0) * 5.0 / 9.0) + 273.15
    _h_reg = _f(env_weather.get("elevation_m"), 0.0)
    _sp_reg = _std_station_pressure_hpa(_h_reg)
    _ph_reg = _f(env_weather.get("pressure_hpa"), _sp_reg)
    if _h_reg >= 250.0 and (abs(_ph_reg - 1013.25) < 0.15 or _ph_reg > (_sp_reg + 60.0)):
        _ph_reg = _sp_reg
    p_pa = _ph_reg * 100.0
    rho = 1.204 if is_dome else ((max(0.0, p_pa - 1000.0) / (287.058 * temp_k)) + (1000.0 / (461.495 * temp_k)))

    tip_tot = _f(og_tip_total if og_tip_total is not None else v_tot, v_tot)
    tz_drag = -1.35 if abs_tz >= 3 else (-0.60 if abs_tz == 2 else 0.0)
    env_adj = max(-3.0, min(1.5, tz_drag + elev_tot_drag))

    # STRICT NO-OVERRULE GUARDRAIL: Balls Deep enhances or tempers Just the Tip's Total — NEVER flips O <-> U!
    tip_dir = "U" if tip_tot < v_tot else "O"
    safe_dir = tip_dir
    fair_tot = tip_tot + env_adj
    if tip_dir == "U":
        fair_tot = min(v_tot - 0.2, fair_tot)
    else:
        fair_tot = max(v_tot + 0.2, fair_tot)

    shootout_thresh = 58.5 if game_league == "NCAA" else 49.5
    dome_shootout_thresh = 54.5 if game_league == "NCAA" else 46.5
    grind_thresh = 44.5 if game_league == "NCAA" else 41.5
    weather_grind_thresh = 52.5 if game_league == "NCAA" else 48.5
    heavy_grind_env = (not is_dome and (temp_f <= 42.0 or eff_wind >= 12.0 or rho >= 1.250 or elev_zone >= 7)) or bool(has_backup_qb)

    regime = "TIP_ALIGNED_SAFE"
    if tip_dir == "O" and (v_tot >= shootout_thresh or (is_dome and v_tot >= dome_shootout_thresh and not has_backup_qb)):
        regime = "SHOOTOUT_SAFE_OVER"
    elif tip_dir == "U" and (v_tot <= grind_thresh or (v_tot <= weather_grind_thresh and heavy_grind_env)):
        regime = "GRIND_SAFE_UNDER"

    k_tot = (LOGISTIC_K_TIGHT * 0.786) if game_league == "NCAA" else LOGISTIC_K_TIGHT
    safe_line = (math.floor(v_tot + 4.0) + 0.5) if safe_dir == "U" else (math.floor(v_tot - 4.0) + 0.5)
    safe_odds = -175
    edge = (safe_line - fair_tot) if safe_dir == "U" else (fair_tot - safe_line)
    confirm_bonus = 0.03 if regime != "TIP_ALIGNED_SAFE" else 0.0
    safe_prob = min(0.94, max(0.55, (1.0 / (1.0 + math.exp(-k_tot * edge))) + confirm_bonus))

    return {
        "regime": regime,
        "balls_deep_total": round(fair_tot, 1),
        "safe_dir": safe_dir,
        "safe_line": round(safe_line, 1),
        "safe_odds": int(safe_odds),
        "safe_prob": round(safe_prob, 4),
        "safe_win_pct": round(safe_prob * 100.0, 1),
        "safe_ev_pct": calc_ev_pct(safe_prob, safe_odds),
        "safe_label": f"Alt {safe_dir} {safe_line:.1f} ({safe_odds})"
    }

def calc_report_calibrated_bd_total(vegas_total, og_tip_total, env_weather, tz_shift, elev_info, game_league="NFL", has_backup_qb=False):
    return calc_regime_safe_total_obj(vegas_total, og_tip_total, env_weather, tz_shift, elev_info, game_league, has_backup_qb)["balls_deep_total"]

def calc_independent_total_tip(home_meta, away_meta, game_league, wind_mph, weather_total_drag=None):
    """
    v241 100% VEGAS-INDEPENDENT SCORING + PACE + SPLIT-EPA + M7 WEATHER TOTAL ENGINE:
      - Eliminates the 47–55 NCAA YPP-cancellation dead zone by blending SOS-adjusted Off/Def PPG
        and actual team pace (plays/game) with Split Off/Def EPA.
      - Wires full M7 air density, cold, sustained+gust wind, rain/snow, dome boost, late-season
        grind friction, and active backup-QB drag directly into the base fair total.
      - Hard physical guardrail [28.0, 78.0] (NFL max 65.0).
    """
    total_intercept = NCAA_TOTAL_INTERCEPT if game_league == "NCAA" else MODEL_TOTAL_INTERCEPT
    max_cap = 78.0 if game_league == "NCAA" else 65.0
    w_adj = float(weather_total_drag) if weather_total_drag is not None else (-max(0.0, (wind_mph - 10.0) * 0.25))

    # 1. Split-EPA total component (regressed cleanly: 26.0 NFL / 28.0 NCAA)
    h_off = home_meta.get("off_epa_per_play")
    h_def = home_meta.get("def_epa_per_play")
    a_off = away_meta.get("off_epa_per_play")
    a_def = away_meta.get("def_epa_per_play")
    has_split_epa = all(v is not None for v in (h_off, h_def, a_off, a_def))
    epa_total = None
    if has_split_epa:
        epa_slope = 28.0 if game_league == "NCAA" else 26.0
        epa_total = total_intercept + epa_slope * (float(h_off) + float(h_def) + float(a_off) + float(a_def))

    # 2. SOS-Adjusted Scoring + Real Pace component
    h_op = home_meta.get("adj_off_ppg")
    h_dp = home_meta.get("adj_def_ppg")
    a_op = away_meta.get("adj_off_ppg")
    a_dp = away_meta.get("adj_def_ppg")
    has_scoring = all(v is not None for v in (h_op, h_dp, a_op, a_dp))
    if has_scoring:
        base_tm = total_intercept / 2.0
        raw_sc_dev = (float(h_op) - base_tm) + (float(a_dp) - base_tm) + (float(a_op) - base_tm) + (float(h_dp) - base_tm)
        k_score = 0.64 if game_league == "NCAA" else 0.62
        score_total = total_intercept + (k_score * raw_sc_dev)

        # Real team pace adjustment (plays/game relative to league average)
        h_pace = home_meta.get("pace_pg")
        a_pace = away_meta.get("pace_pg")
        if h_pace is not None and a_pace is not None:
            base_pace = 68.5 if game_league == "NCAA" else 62.5
            pace_ratio = ((float(h_pace) + float(a_pace)) / 2.0) / base_pace
            pace_adj = max(-4.5, min(4.5, (pace_ratio - 1.0) * total_intercept * 0.35))
            score_total += pace_adj

        if epa_total is not None:
            # NCAA leans 70% Scoring+Pace / 30% Split-EPA; NFL blends 50% Scoring+Pace / 50% Split-EPA
            w_sc = 0.70 if game_league == "NCAA" else 0.50
            base_pre_weather = (w_sc * score_total) + ((1.0 - w_sc) * epa_total)
        else:
            base_pre_weather = score_total
        return round(max(28.0, min(max_cap, base_pre_weather + w_adj)), 1)

    if epa_total is not None:
        return round(max(28.0, min(max_cap, epa_total + w_adj)), 1)

    h_oe = home_meta.get("off_eff")
    h_de = home_meta.get("def_eff")
    a_oe = away_meta.get("off_eff")
    a_de = away_meta.get("def_eff")
    if all(v is not None for v in (h_oe, h_de, a_oe, a_de)):
        scaler = 0.16 if game_league == "NCAA" else 0.12
        eff_delta = scaler * ((h_oe - 50.0) + (a_oe - 50.0) - (h_de - 50.0) - (a_de - 50.0))
        return round(max(28.0, min(78.0, total_intercept + eff_delta + w_adj)), 1)

    epa_sum = max(-0.20, min(0.20, home_meta["epa"] + away_meta["epa"]))
    epa_total_pts = epa_sum * GOLDEN_PLAY_SCALER
    rz_total_pts = (home_meta["rz_dvoa"] + away_meta["rz_dvoa"]) * 10.0
    return round(max(28.0, min(78.0, total_intercept + epa_total_pts + rz_total_pts + w_adj)), 1)

def calc_ev_pct(win_prob, american_odds=-110):
    dec = (american_odds / 100.0) + 1.0 if american_odds > 0 else (100.0 / abs(american_odds)) + 1.0
    b = dec - 1.0
    return round(((win_prob * b) - (1.0 - win_prob)) * 100.0, 2)

def load_existing_payload():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                old_data = json.load(f)
                if isinstance(old_data, dict):
                    return old_data
        except Exception:
            pass
    return {}

def load_existing_ledger():
    old_data = load_existing_payload()
    if "historical_ledger" in old_data and isinstance(old_data["historical_ledger"], dict):
        return old_data["historical_ledger"]
    return {"entries": {}, "summary": {}}

def _parse_espn_american_odds(val, default=-110):
    if val is None or val == "":
        return default
    try:
        if isinstance(val, str):
            s = val.strip().upper()
            if s in ("EVEN", "EV"):
                return 100
            return int(round(float(s.replace("+", ""))))
        return int(round(float(val)))
    except Exception:
        return default

def _normalize_espn_iso_utc(date_str):
    if not date_str:
        return ""
    s = str(date_str).strip()
    # ESPN often emits "2026-11-22T18:00Z" (missing seconds) -> normalize to "%Y-%m-%dT%H:%M:%SZ"
    if re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z$", s):
        return s[:-1] + ":00Z"
    if re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z$", s):
        return s.split(".")[0] + "Z"
    return s

def _extract_espn_ml_pair(odds_list):
    """Extracts (home_ml, away_ml) American integers (|ML| >= 100) from ESPN scoreboard or Core API odds items.
    Supports BOTH classic flat homeTeamOdds.moneyLine AND nested moneyline.home.close/current/open.odds schemas."""
    if not odds_list or not isinstance(odds_list, list):
        return None, None

    def _prov_rank(od):
        prov = od.get("provider") or {}
        nm = str(prov.get("name") or prov.get("displayName") or "").lower()
        pid = str(prov.get("id") or "")
        if "draftkings" in nm or pid == "100":
            return 0
        if "espn" in nm or pid == "58":
            return 1
        if "fanduel" in nm:
            return 2
        if "betmgm" in nm or "mgm" in nm:
            return 3
        if "caesars" in nm:
            return 4
        return 20

    def _valid_ml(raw_v):
        v = _parse_espn_american_odds(raw_v, None) if raw_v not in (None, "") else None
        if v is not None and 100 <= abs(int(v)) <= 100000:
            return int(v)
        return None

    def _nested_ml(ml_blk, side_key):
        s_obj = (ml_blk or {}).get(side_key) or {}
        if not isinstance(s_obj, dict):
            return None
        for sub_k in ("close", "current", "open"):
            sub = s_obj.get(sub_k)
            if isinstance(sub, dict):
                v = _valid_ml(sub.get("odds") or sub.get("american") or sub.get("line"))
                if v is not None:
                    return v
        return _valid_ml(s_obj.get("odds") or s_obj.get("moneyLine"))

    for od in sorted([x for x in odds_list if isinstance(x, dict)], key=_prov_rank):
        h_blk = od.get("homeTeamOdds") or {}
        a_blk = od.get("awayTeamOdds") or {}
        h_ml = _valid_ml(h_blk.get("moneyLine"))
        a_ml = _valid_ml(a_blk.get("moneyLine"))
        if h_ml is None or a_ml is None:
            ml_nested = od.get("moneyline") or {}
            if h_ml is None:
                h_ml = _nested_ml(ml_nested, "home")
            if a_ml is None:
                a_ml = _nested_ml(ml_nested, "away")
        if h_ml is not None and a_ml is not None:
            return h_ml, a_ml
    return None, None


def _fetch_espn_core_football_ml(league_label, event_id):
    """Queries ESPN's $0 Core Odds API for a single NFL/NCAAF event's live moneyline pair."""
    if not event_id:
        return None, None
    lg_slug = "nfl" if str(league_label or "NFL").upper() == "NFL" else "college-football"
    url = f"https://sports.core.api.espn.com/v2/sports/football/leagues/{lg_slug}/events/{event_id}/competitions/{event_id}/odds"
    try:
        r = requests.get(url, headers=HEADERS, timeout=6)
        if r.status_code == 200:
            items = (r.json() or {}).get("items") or []
            return _extract_espn_ml_pair(items)
    except Exception:
        pass
    return None, None


def fetch_espn_free_odds(league_label):
    """
    ZERO-CREDIT / $0 FALLBACK: Pulls real live sportsbook spreads & totals directly from ESPN's
    public scoreboard JSON whenever The Odds API returns empty or hits 0 monthly credits.
    Emits the exact same schema as The Odds API so downstream math, ledger & UI work 1:1.
    """
    now_utc = datetime.now(timezone.utc)
    start_str = now_utc.strftime("%Y%m%d")
    end_str = (now_utc + timedelta(days=8)).strftime("%Y%m%d")

    if league_label == "NFL":
        urls = [
            "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard",
            f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?limit=100&dates={start_str}-{end_str}"
        ]
    else:
        urls = [
            "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?groups=80&limit=150",
            f"https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?groups=80&limit=200&dates={start_str}-{end_str}",
            "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?groups=80&limit=200&seasontype=3"
        ]

    out_games = []
    seen_ids = set()

    for url in urls:
        try:
            resp = requests.get(url, headers=HEADERS, timeout=12)
            if resp.status_code != 200:
                continue
            events = resp.json().get("events", [])
            for ev in events:
                ev_id = str(ev.get("id") or "")
                if ev_id and ev_id in seen_ids:
                    continue
                comps = ev.get("competitions", [])
                if not comps:
                    continue
                comp = comps[0]
                status_type = comp.get("status", {}).get("type", {})
                if status_type.get("completed") or status_type.get("state") == "post":
                    continue

                competitors = comp.get("competitors", [])
                home_c = next((c for c in competitors if c.get("homeAway") == "home"), None)
                away_c = next((c for c in competitors if c.get("homeAway") == "away"), None)
                if not home_c or not away_c:
                    continue

                h_team = home_c.get("team", {})
                a_team = away_c.get("team", {})
                home_full = h_team.get("displayName") or h_team.get("name") or ""
                away_full = a_team.get("displayName") or a_team.get("name") or ""
                if not home_full or not away_full:
                    continue

                h_abbr_raw = (h_team.get("abbreviation") or "").upper()
                a_abbr_raw = (a_team.get("abbreviation") or "").upper()
                h_abbr = ESPN_CODE_MAP.get(h_abbr_raw, h_abbr_raw)
                a_abbr = ESPN_CODE_MAP.get(a_abbr_raw, a_abbr_raw)

                odds_list = comp.get("odds") or []
                if not odds_list:
                    continue
                odds_obj = odds_list[0] if isinstance(odds_list[0], dict) else {}

                # Determine Home Spread with 3-layer sign verification (homeTeamOdds/awayTeamOdds -> details -> raw spread)
                home_sp = None
                raw_spread = odds_obj.get("spread")
                h_odds_blk = odds_obj.get("homeTeamOdds") or {}
                a_odds_blk = odds_obj.get("awayTeamOdds") or {}
                details_str = str(odds_obj.get("details") or "").strip()

                if raw_spread is not None:
                    try:
                        abs_sp = abs(float(raw_spread))
                        if h_odds_blk.get("favorite") is True:
                            home_sp = -abs_sp
                        elif a_odds_blk.get("favorite") is True:
                            home_sp = abs_sp
                        else:
                            home_sp = float(raw_spread)
                    except (ValueError, TypeError):
                        home_sp = None

                if details_str:
                    up_det = details_str.upper()
                    if up_det in ("EVEN", "PK", "PICK"):
                        home_sp = 0.0
                    else:
                        m = re.match(r"^([A-Z0-9&]+)\s+([+-]?\d+(?:\.\d+)?)$", up_det)
                        if m:
                            fav_tok, val_tok = m.group(1), abs(float(m.group(2)))
                            if fav_tok in (h_abbr_raw, h_abbr):
                                home_sp = -val_tok
                            elif fav_tok in (a_abbr_raw, a_abbr):
                                home_sp = val_tok

                over_under = odds_obj.get("overUnder")
                try:
                    ou_val = float(over_under) if over_under is not None else None
                except (ValueError, TypeError):
                    ou_val = None

                if home_sp is None and ou_val is None:
                    continue

                h_sp_price = _parse_espn_american_odds(h_odds_blk.get("spreadOdds"), -110)
                a_sp_price = _parse_espn_american_odds(a_odds_blk.get("spreadOdds"), -110)
                o_price = _parse_espn_american_odds(odds_obj.get("overOdds"), -110)
                u_price = _parse_espn_american_odds(odds_obj.get("underOdds"), -110)
                h_ml_price, a_ml_price = _extract_espn_ml_pair(odds_list)

                markets = []
                if home_sp is not None:
                    markets.append({
                        "key": "spreads",
                        "outcomes": [
                            {"name": home_full, "point": round(home_sp, 1), "price": h_sp_price},
                            {"name": away_full, "point": round(-home_sp, 1), "price": a_sp_price}
                        ]
                    })
                if ou_val is not None:
                    markets.append({
                        "key": "totals",
                        "outcomes": [
                            {"name": "Over", "point": round(ou_val, 1), "price": o_price},
                            {"name": "Under", "point": round(ou_val, 1), "price": u_price}
                        ]
                    })
                if h_ml_price is not None and a_ml_price is not None:
                    markets.append({
                        "key": "h2h",
                        "outcomes": [
                            {"name": home_full, "price": h_ml_price},
                            {"name": away_full, "price": a_ml_price}
                        ]
                    })

                if not markets:
                    continue

                if ev_id:
                    seen_ids.add(ev_id)
                out_games.append({
                    "id": f"espn_{ev_id}",
                    "_espn_event_id": ev_id,
                    "_home_abbr": h_abbr,
                    "_away_abbr": a_abbr,
                    "_league": league_label,
                    "_odds_source": "espn_free_fallback",
                    "commence_time": _normalize_espn_iso_utc(ev.get("date") or comp.get("date") or ""),
                    "home_team": home_full,
                    "away_team": away_full,
                    "bookmakers": [{"key": "fanduel", "title": "ESPN Live Odds", "markets": markets}]
                })
        except Exception as e:
            print(f"[ESPN Free Odds {league_label} Notice] {e}")

    print(f"[ESPN Free Odds Fallback - {league_label}] Pulled {len(out_games)} live matchups (0 API credits used).")
    return out_games

def check_odds_api_key_balances():
    """Zero-credit check of /v4/sports/ for KEY_1 and KEY_2 so both balances log & publish cleanly."""
    named = [("key_1_remaining", ODDS_API_KEY), ("key_2_remaining", ODDS_API_KEY_2)]
    for field, k in named:
        if not k or k == "PASTE_YOUR_API_KEY_HERE":
            continue
        try:
            r = requests.get(f"https://api.the-odds-api.com/v4/sports/?apiKey={k}", headers=HEADERS, timeout=8)
            rem = r.headers.get("x-requests-remaining")
            if rem is not None:
                ODDS_API_STATUS[field] = rem
        except Exception:
            pass
    print(
        f"[Odds API Balances (0 credits)] KEY_1: {ODDS_API_STATUS.get('key_1_remaining')} left | "
        f"KEY_2: {ODDS_API_STATUS.get('key_2_remaining')} left",
        flush=True
    )


def _normalize_thescore_fb_utc(raw_ts, fallback_ymd=""):
    s = str(raw_ts or "").strip()
    if s:
        m = re.match(r"^(\d{4}-\d{2}-\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?", s)
        if m:
            return f"{m.group(1)}T{m.group(2)}:{m.group(3)}:{m.group(4) or '00'}Z"
        try:
            dt = parsedate_to_datetime(s)
            if dt is not None:
                dt = dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)
                return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        except Exception:
            pass
    if fallback_ymd and re.match(r"^\d{4}-\d{2}-\d{2}$", fallback_ymd):
        return f"{fallback_ymd}T00:00:00Z"
    return ""


def _parse_thescore_fb_odds(ev, h_obj, a_obj):
    """Parses spread, total, and American moneyline (|ML| >= 100) from a theScore NFL/NCAAF event."""
    if not isinstance(ev, dict):
        return None
    odd = ev.get("odd") or {}
    ts_list = ev.get("timestamped_odds") or []
    home_sp = tot = home_ml = away_ml = None

    def _flt(d, *ks):
        if not isinstance(d, dict):
            return None
        for k in ks:
            v = d.get(k)
            if v not in (None, "", "None", "null"):
                try:
                    return float(v)
                except Exception:
                    pass
        return None

    def _tok_matches(tok, tobj):
        if not tok or not isinstance(tobj, dict):
            return False
        tu = str(tok).strip().upper()
        tn = normalize_team_key(tok)
        for k in ("abbreviation", "short_name", "medium_name", "name", "full_name", "location", "market"):
            v = tobj.get(k)
            if not v:
                continue
            vu = str(v).strip().upper()
            if tu == vu or ESPN_CODE_MAP.get(tu, tu) == ESPN_CODE_MAP.get(vu, vu):
                return True
            if tn and tn == normalize_team_key(str(v)):
                return True
        return False

    def _parse_sp_str(line_s):
        if line_s is None:
            return None
        if isinstance(line_s, (int, float)):
            return float(line_s)
        s = str(line_s).split(",", 1)[0].strip().upper()
        if not s:
            return None
        if s in ("PK", "PICK", "EVEN", "EV", "0", "0.0"):
            return 0.0
        m = re.match(r"^([A-Z0-9&.\-\s']+?)\s+([+-]?\d+(?:\.\d+)?)$", s)
        if m:
            tok, num_s = m.group(1).strip(), m.group(2)
            try:
                val = float(num_s)
            except Exception:
                return None
            if _tok_matches(tok, h_obj):
                return val
            if _tok_matches(tok, a_obj):
                return -val
            hf = str((h_obj or {}).get("full_name") or "").upper()
            af = str((a_obj or {}).get("full_name") or "").upper()
            if tok in hf and tok not in af:
                return val
            if tok in af and tok not in hf:
                return -val
        try:
            return float(s)
        except Exception:
            return None

    if isinstance(ts_list, list):
        for snap in ts_list:
            if not isinstance(snap, dict):
                continue
            sp_s = _flt(snap, "point_spread_home", "home_spread", "spread_home")
            tot_s = _flt(snap, "total", "over_under")
            hml_s = _flt(snap, "money_line_home", "home_money_line")
            aml_s = _flt(snap, "money_line_away", "away_money_line")
            if sp_s is not None:
                home_sp = sp_s
            if tot_s is not None and 20.0 <= tot_s <= 105.0:
                tot = tot_s
            if hml_s is not None and abs(hml_s) >= 100:
                home_ml = int(round(hml_s))
            if aml_s is not None and abs(aml_s) >= 100:
                away_ml = int(round(aml_s))

    if isinstance(odd, dict) and odd:
        if home_sp is None:
            home_sp = _flt(odd, "point_spread_home", "home_spread", "home_point_spread")
        if home_sp is None and odd.get("line"):
            home_sp = _parse_sp_str(odd.get("line"))
        if home_sp is None and odd.get("closing"):
            home_sp = _parse_sp_str(odd.get("closing"))
        if tot is None:
            t_raw = _flt(odd, "over_under", "total")
            if t_raw is not None and 20.0 <= t_raw <= 105.0:
                tot = t_raw
            elif odd.get("closing"):
                mo = re.search(r"o\s*/\s*u\s*([0-9]+(?:\.[0-9]+)?)", str(odd.get("closing")), re.I)
                if mo:
                    tv = float(mo.group(1))
                    if 20.0 <= tv <= 105.0:
                        tot = tv
        if home_ml is None:
            hml = _flt(odd, "money_line_home", "home_money_line")
            if hml is not None and abs(hml) >= 100:
                home_ml = int(round(hml))
        if away_ml is None:
            aml = _flt(odd, "money_line_away", "away_money_line")
            if aml is not None and abs(aml) >= 100:
                away_ml = int(round(aml))

    if home_sp is None and tot is None and home_ml is None:
        return None
    return {"home_spread": home_sp, "total": tot, "home_ml": home_ml, "away_ml": away_ml}


def _extract_thescore_fb_final(ev):
    st = str(ev.get("event_status") or ev.get("status") or "").strip().lower()
    if not (st in ("final", "completed", "post", "final_ot") or st.startswith("final")):
        return None, None, False
    bs = ev.get("box_score") or {}
    sc = bs.get("score") if isinstance(bs, dict) else {}
    h_sc = a_sc = None
    if isinstance(sc, dict):
        hb, ab = sc.get("home"), sc.get("away")
        h_raw = hb.get("score", hb.get("total")) if isinstance(hb, dict) else hb
        a_raw = ab.get("score", ab.get("total")) if isinstance(ab, dict) else ab
        try:
            if h_raw is not None: h_sc = int(round(float(h_raw)))
            if a_raw is not None: a_sc = int(round(float(a_raw)))
        except Exception:
            pass
    if h_sc is None or a_sc is None:
        return None, None, False
    return h_sc, a_sc, True


def _resolve_registry_full_name_for_thescore(league_label, raw_full, raw_abbr):
    """Maps theScore team names/abbreviations onto canonical Odds API / Registry full names."""
    reg = NFL_TEAM_REGISTRY if league_label == "NFL" else NCAA_TEAM_REGISTRY
    if raw_full in reg:
        return raw_full
    nk = normalize_team_key(raw_full)
    ab = ESPN_CODE_MAP.get(str(raw_abbr or "").strip().upper(), str(raw_abbr or "").strip().upper())
    for r_full, r_meta in reg.items():
        if normalize_team_key(r_full) == nk:
            return r_full
    if ab:
        for r_full, r_meta in reg.items():
            if r_meta.get("code") == ab:
                return r_full
    return raw_full


THESCORE_FB_CACHE = {"NFL": None, "NCAA": None}


def fetch_thescore_football_feed(league_label, days_back=4, days_forward=10):
    """
    Pulls NFL or NCAAF events from api.thescore.com ($0 credits).
    Returns dict with:
      - pregame_games: Odds-API-compatible list for #1 $0 Free Odds Fallback
      - ml_lookup: unordered moneyline lookup to backfill missing h2h prices
      - finals_lookup: unordered final-score lookup for backup auto-grading
    """
    if THESCORE_FB_CACHE.get(league_label) is not None:
        return THESCORE_FB_CACHE[league_label]

    slug = "nfl" if league_label == "NFL" else "ncaaf"
    now_utc = datetime.now(timezone.utc)
    d0 = (now_utc - timedelta(days=days_back)).strftime("%Y-%m-%d")
    d1 = (now_utc + timedelta(days=days_forward)).strftime("%Y-%m-%d")
    url = f"https://api.thescore.com/{slug}/events?game_date.in={d0}T00:00:00Z,{d1}T23:59:59Z&rpp=250"

    pregame_games = []
    ml_lookup = {}
    finals_lookup = {}
    venue_lookup = {}
    ev_total = ev_finals = 0

    try:
        r = requests.get(url, headers=THESCORE_HEADERS, timeout=14)
        ev_list = r.json() if (r.status_code == 200 and isinstance(r.json(), list)) else []
        for ev in ev_list:
            if not isinstance(ev, dict):
                continue
            ev_total += 1
            eid = ev.get("id")
            h_obj = ev.get("home_team") or {}
            a_obj = ev.get("away_team") or {}
            h_ab = _norm_fb_code(h_obj.get("abbreviation") or "")
            a_ab = _norm_fb_code(a_obj.get("abbreviation") or "")
            h_raw = str(h_obj.get("full_name") or h_obj.get("name") or h_ab).strip()
            a_raw = str(a_obj.get("full_name") or a_obj.get("name") or a_ab).strip()
            h_full = _resolve_registry_full_name_for_thescore(league_label, h_raw, h_ab)
            a_full = _resolve_registry_full_name_for_thescore(league_label, a_raw, a_ab)
            commence_iso = _normalize_thescore_fb_utc(ev.get("game_date") or "")
            ev_dt_ymd = commence_iso[:10]

            # Index venue/stadium metadata for ESPN vs. theScore Dual-Source Venue Cross-Check ($0)
            ts_stadium = str(ev.get("stadium") or "").strip()
            ts_loc = str(ev.get("location") or "").strip()
            if ts_stadium or ts_loc:
                v_rec = {"stadium": ts_stadium, "location": ts_loc, "commence_date": ev_dt_ymd}
                h_nk_v, a_nk_v = normalize_team_key(h_full), normalize_team_key(a_full)
                if a_ab and h_ab:
                    venue_lookup[f"code:{a_ab}__{h_ab}"] = v_rec
                    venue_lookup.setdefault(f"code:{h_ab}__{a_ab}", v_rec)
                if a_nk_v and h_nk_v:
                    venue_lookup[f"name:{a_nk_v}__{h_nk_v}"] = v_rec
                    venue_lookup.setdefault(f"name:{h_nk_v}__{a_nk_v}", v_rec)

            fh_sc, fa_sc, is_fin = _extract_thescore_fb_final(ev)
            if is_fin:
                ev_finals += 1
                f_rec = {
                    "event_id": f"ts_{eid}", "league": league_label, "state": "post", "completed": True,
                    "home_abbr": h_ab, "away_abbr": a_ab, "commence_date": ev_dt_ymd,
                    "home_score": fh_sc, "away_score": fa_sc
                }
                f_rev = dict(f_rec)
                f_rev.update({"home_abbr": a_ab, "away_abbr": h_ab, "home_score": fa_sc, "away_score": fh_sc, "_espn_swapped": True})
                if a_ab and h_ab:
                    finals_lookup.setdefault(f"{league_label}_{a_ab}_{h_ab}", []).append(f_rec)
                    finals_lookup.setdefault(f"{league_label}_{h_ab}_{a_ab}", []).append(f_rev)

            od = _parse_thescore_fb_odds(ev, h_obj, a_obj)
            if not od:
                continue

            if od.get("home_ml") is not None and od.get("away_ml") is not None:
                h_nk, a_nk = normalize_team_key(h_full), normalize_team_key(a_full)
                ml_lookup[f"{a_nk}__{h_nk}"] = (od["home_ml"], od["away_ml"])
                ml_lookup[f"{h_nk}__{a_nk}"] = (od["away_ml"], od["home_ml"])
                if a_ab and h_ab:
                    ml_lookup[f"code:{a_ab}__{h_ab}"] = (od["home_ml"], od["away_ml"])
                    ml_lookup[f"code:{h_ab}__{a_ab}"] = (od["away_ml"], od["home_ml"])

            ev_st = str(ev.get("event_status") or ev.get("status") or "").strip().lower()
            if ev_st not in ("pre_game", "pre", "scheduled", ""):
                continue

            markets = []
            if od.get("home_spread") is not None:
                markets.append({
                    "key": "spreads",
                    "outcomes": [
                        {"name": h_full, "point": round(float(od["home_spread"]), 1), "price": -110},
                        {"name": a_full, "point": round(-float(od["home_spread"]), 1), "price": -110},
                    ]
                })
            if od.get("total") is not None:
                markets.append({
                    "key": "totals",
                    "outcomes": [
                        {"name": "Over", "point": round(float(od["total"]), 1), "price": -110},
                        {"name": "Under", "point": round(float(od["total"]), 1), "price": -110},
                    ]
                })
            if od.get("home_ml") is not None and od.get("away_ml") is not None:
                markets.append({
                    "key": "h2h",
                    "outcomes": [
                        {"name": h_full, "price": int(od["home_ml"])},
                        {"name": a_full, "price": int(od["away_ml"])},
                    ]
                })
            if markets:
                pregame_games.append({
                    "id": f"thescore_{eid}",
                    "_league": league_label,
                    "_odds_source": "thescore_free_fallback",
                    "commence_time": commence_iso,
                    "home_team": h_full,
                    "away_team": a_full,
                    "bookmakers": [{"key": "thescore", "title": "theScore Live Odds", "markets": markets}]
                })
    except Exception as e:
        print(f"[theScore {league_label} Notice] {e}")

    print(f"[theScore - {league_label}] Synced {ev_total} events ({len(pregame_games)} pre-game w/odds, {ev_finals} FINAL w/scores, $0 credits).", flush=True)
    res = {"pregame_games": pregame_games, "ml_lookup": ml_lookup, "finals_lookup": finals_lookup, "venue_lookup": venue_lookup}
    THESCORE_FB_CACHE[league_label] = res
    return res


def cross_check_football_venue(league, away_code, home_code, away_full, home_full, espn_venue_info, neutral_ov, resolved_venue_name, ts_venue_lookup):
    """
    ESPN vs. theScore Dual-Source Venue Cross-Check:
      - Verifies that ESPN's venue/city (or verified override) matches theScore's stadium/location.
      - Flags venue_mismatch_alert=True ONLY when both sources report explicit, conflicting cities/stadiums
        and no explicit neutral-site override already resolved the game.
    """
    ts_v = None
    if isinstance(ts_venue_lookup, dict):
        ac, hc = _norm_fb_code(away_code), _norm_fb_code(home_code)
        an, hn = normalize_team_key(away_full), normalize_team_key(home_full)
        ts_v = (
            ts_venue_lookup.get(f"name:{an}__{hn}")
            or ts_venue_lookup.get(f"code:{ac}__{hc}")
            or ts_venue_lookup.get(f"name:{hn}__{an}")
            or ts_venue_lookup.get(f"code:{hc}__{ac}")
        )

    espn_name = str((espn_venue_info or {}).get("venue_name") or resolved_venue_name or "").strip()
    espn_city = str((espn_venue_info or {}).get("city") or "").strip()
    espn_state = str((espn_venue_info or {}).get("state") or "").strip()
    espn_disp = f"{espn_name}{f' ({espn_city}, {espn_state})' if espn_city else ''}".strip()

    ts_stad = str((ts_v or {}).get("stadium") or "").strip()
    ts_loc = str((ts_v or {}).get("location") or "").strip()
    ts_disp = f"{ts_stad}{f' ({ts_loc})' if ts_loc else ''}".strip()

    if neutral_ov and neutral_ov.get("neutral") and neutral_ov.get("venue"):
        return {
            "status": "OVERRIDE_VERIFIED",
            "verified": True,
            "mismatch_alert": False,
            "espn_venue": espn_disp or neutral_ov.get("venue", ""),
            "thescore_venue": ts_disp,
            "note": f"Verified neutral override: {neutral_ov.get('venue')}"
        }

    if not ts_v or (not ts_stad and not ts_loc) or (not espn_name and not espn_city):
        return {
            "status": "SINGLE_SOURCE",
            "verified": True,
            "mismatch_alert": False,
            "espn_venue": espn_disp,
            "thescore_venue": ts_disp,
            "note": "Single-source venue metadata"
        }

    _STOP = {"stadium", "field", "bowl", "park", "arena", "center", "memorial", "complex", "the", "at", "of", "and", "university", "college", "bank", "credit", "union"}

    def _toks(s):
        return {t for t in _norm_venue_key(s).split() if len(t) >= 3 and t not in _STOP}

    e_city_n = _norm_venue_key(espn_city)
    ts_loc_n = _norm_venue_key(ts_loc)
    city_match = bool(e_city_n and ts_loc_n and (e_city_n in ts_loc_n or ts_loc_n.split(",")[0].strip() in e_city_n))
    e_toks = _toks(f"{espn_name} {espn_city}")
    t_toks = _toks(f"{ts_stad} {ts_loc}")
    tok_overlap = bool(e_toks and t_toks and (e_toks & t_toks))

    if city_match or tok_overlap:
        return {
            "status": "MATCHED",
            "verified": True,
            "mismatch_alert": False,
            "espn_venue": espn_disp,
            "thescore_venue": ts_disp,
            "note": f"ESPN & theScore agree ({espn_name or espn_city})"
        }

    return {
        "status": "MISMATCH",
        "verified": False,
        "mismatch_alert": True,
        "espn_venue": espn_disp,
        "thescore_venue": ts_disp,
        "note": f"Venue mismatch: ESPN='{espn_disp}' vs theScore='{ts_disp}'"
    }


def _backfill_missing_football_mls(games_list, league_label):
    """3-Tier $0 Football Moneyline Backfill (theScore -> ESPN Scoreboard -> ESPN Core Odds API).
    Ensures NFL & NCAAF Moneylines NEVER blank out to N/A during THESCORE_FREE failover or --free-odds runs."""
    if not games_list:
        return games_list

    def _has_h2h(g):
        return any(m.get("key") == "h2h" for b in (g.get("bookmakers") or []) for m in (b.get("markets") or []))

    def _attach_h2h(g, h_ml, a_ml):
        bks = g.get("bookmakers") or []
        if not bks:
            return False
        bks[0].setdefault("markets", []).append({
            "key": "h2h",
            "outcomes": [
                {"name": g.get("home_team", ""), "price": int(h_ml)},
                {"name": g.get("away_team", ""), "price": int(a_ml)},
            ]
        })
        return True

    def _pair_codes(g):
        reg = NFL_TEAM_REGISTRY if league_label == "NFL" else NCAA_TEAM_REGISTRY
        hc = _norm_fb_code(g.get("_home_abbr") or (reg.get(g.get("home_team", "")) or {}).get("code", ""))
        ac = _norm_fb_code(g.get("_away_abbr") or (reg.get(g.get("away_team", "")) or {}).get("code", ""))
        return ac, hc

    missing = [g for g in games_list if (g.get("bookmakers") and not _has_h2h(g))]
    if not missing:
        return games_list

    filled_ts = 0
    filled_espn_sb = 0
    filled_espn_core = 0

    # Pass 1: theScore ml_lookup (already cached at $0)
    ts_feed = fetch_thescore_football_feed(league_label)
    ml_lk = (ts_feed or {}).get("ml_lookup") or {}
    if ml_lk:
        for g in missing:
            h_full, a_full = g.get("home_team", ""), g.get("away_team", "")
            ac, hc = _pair_codes(g)
            hit = (
                ml_lk.get(f"{normalize_team_key(a_full)}__{normalize_team_key(h_full)}")
                or (ml_lk.get(f"code:{ac}__{hc}") if (ac and hc) else None)
            )
            if hit and _attach_h2h(g, hit[0], hit[1]):
                filled_ts += 1

    # Pass 2: ESPN Scoreboard Free Odds ($0 — includes DraftKings / ESPN BET moneylines + event_ids)
    still_missing = [g for g in missing if not _has_h2h(g)]
    if still_missing:
        espn_games = fetch_espn_free_odds(league_label)
        espn_ml_lk = {}
        espn_eid_lk = {}
        for eg in (espn_games or []):
            eh_full = eg.get("home_team", "")
            ea_full = eg.get("away_team", "")
            eh_nk, ea_nk = normalize_team_key(eh_full), normalize_team_key(ea_full)
            ea_c, eh_c = _pair_codes(eg)
            eid = str(eg.get("_espn_event_id") or "").strip()
            if not eid and str(eg.get("id") or "").startswith("espn_"):
                eid = str(eg["id"])[5:]

            if eid:
                if ea_nk and eh_nk:
                    espn_eid_lk[f"{ea_nk}__{eh_nk}"] = (eid, False)
                    espn_eid_lk.setdefault(f"{eh_nk}__{ea_nk}", (eid, True))
                if ea_c and eh_c:
                    espn_eid_lk[f"code:{ea_c}__{eh_c}"] = (eid, False)
                    espn_eid_lk.setdefault(f"code:{eh_c}__{ea_c}", (eid, True))

            h2h_m = next((m for b in (eg.get("bookmakers") or []) for m in (b.get("markets") or []) if m.get("key") == "h2h"), None)
            if h2h_m:
                outs = h2h_m.get("outcomes") or []
                h_o = next((o for o in outs if o.get("name") == eh_full), None)
                a_o = next((o for o in outs if o.get("name") == ea_full), None)
                if h_o and a_o and h_o.get("price") is not None and a_o.get("price") is not None:
                    h_px, a_px = int(h_o["price"]), int(a_o["price"])
                    if ea_nk and eh_nk:
                        espn_ml_lk[f"{ea_nk}__{eh_nk}"] = (h_px, a_px)
                        espn_ml_lk.setdefault(f"{eh_nk}__{ea_nk}", (a_px, h_px))
                    if ea_c and eh_c:
                        espn_ml_lk[f"code:{ea_c}__{eh_c}"] = (h_px, a_px)
                        espn_ml_lk.setdefault(f"code:{eh_c}__{ea_c}", (a_px, h_px))

        for g in still_missing:
            h_full, a_full = g.get("home_team", ""), g.get("away_team", "")
            ac, hc = _pair_codes(g)
            hit = (
                espn_ml_lk.get(f"{normalize_team_key(a_full)}__{normalize_team_key(h_full)}")
                or (espn_ml_lk.get(f"code:{ac}__{hc}") if (ac and hc) else None)
            )
            if hit and _attach_h2h(g, hit[0], hit[1]):
                filled_espn_sb += 1

        # Pass 3: ESPN Core Odds API ($0 concurrent fetch for any game whose scoreboard omitted moneyLine)
        core_tasks = []
        for g in still_missing:
            if _has_h2h(g):
                continue
            eid = str(g.get("_espn_event_id") or "").strip()
            swapped = False
            if not eid:
                h_full, a_full = g.get("home_team", ""), g.get("away_team", "")
                ac, hc = _pair_codes(g)
                eid_hit = (
                    espn_eid_lk.get(f"{normalize_team_key(a_full)}__{normalize_team_key(h_full)}")
                    or (espn_eid_lk.get(f"code:{ac}__{hc}") if (ac and hc) else None)
                )
                if eid_hit:
                    eid, swapped = eid_hit
            if eid:
                core_tasks.append((g, eid, swapped))

        if core_tasks:
            core_tasks = core_tasks[:60]

            def _pull_core(task):
                g_obj, ev_id, is_sw = task
                h_ml, a_ml = _fetch_espn_core_football_ml(league_label, ev_id)
                if h_ml is not None and a_ml is not None:
                    return g_obj, (a_ml, h_ml) if is_sw else (h_ml, a_ml)
                return g_obj, None

            with ThreadPoolExecutor(max_workers=8) as ml_pool:
                for g_obj, ml_pair in ml_pool.map(_pull_core, core_tasks):
                    if ml_pair and _attach_h2h(g_obj, ml_pair[0], ml_pair[1]):
                        filled_espn_core += 1

    tot_filled = filled_ts + filled_espn_sb + filled_espn_core
    if tot_filled:
        print(
            f"[Free ML Backfill - {league_label}] Filled {tot_filled}/{len(missing)} missing Moneyline(s) "
            f"(theScore={filled_ts}, ESPN-Board={filled_espn_sb}, ESPN-Core={filled_espn_core} | $0 credits).",
            flush=True
        )
    return games_list


def fetch_live_odds_for_sport(sport_key, league_label, free_only=False):
    use_free_only = bool(free_only) or (os.environ.get("DIXPIX_FREE_ODDS_ONLY", "").strip().lower() in ("1", "true", "yes"))
    if use_free_only:
        print(f"[Free-Odds Mode ($0) - {league_label}] Skipping The Odds API (0 credits used) -> theScore + ESPN ML.", flush=True)
    elif ODDS_API_KEYS:
        for key_idx, api_key in enumerate(ODDS_API_KEYS, start=1):
            url = (
                f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds/"
                f"?apiKey={api_key}&regions=us&markets=spreads,totals,h2h&oddsFormat=american"
            )
            try:
                req = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(req, timeout=12) as resp:
                    remaining = resp.headers.get("x-requests-remaining", "Unknown")
                    used = resp.headers.get("x-requests-used", "Unknown")
                    data = json.loads(resp.read().decode("utf-8"))
                    ODDS_API_STATUS["key_slot"] = f"KEY_{key_idx}"
                    ODDS_API_STATUS["credits_remaining"] = remaining
                    ODDS_API_STATUS["credits_used"] = used
                    if data:
                        print(f"[Odds API Key #{key_idx} - {league_label}] Pulled {len(data)} matchups | Credits Remaining: {remaining} (Used: {used})")
                        for item in data:
                            item["_league"] = league_label
                        return _backfill_missing_football_mls(data, league_label)
                    print(f"[Odds API Key #{key_idx} - {league_label}] Returned 0 matchups (Credits Remaining: {remaining}) — engaging #1 $0 theScore Fallback.")
                    break
            except urllib.error.HTTPError as he:
                if key_idx < len(ODDS_API_KEYS):
                    print(f"[Odds API Key #{key_idx} Failover - {league_label}] HTTP {he.code} (quota/auth) — failing over to Key #{key_idx + 1}...")
                    continue
                print(f"[Odds API Error Key #{key_idx} - {league_label}] HTTP {he.code} — all keys exhausted; engaging #1 $0 theScore Fallback.")
            except Exception as e:
                if key_idx < len(ODDS_API_KEYS):
                    print(f"[Odds API Key #{key_idx} Failover - {league_label}] {e} — failing over to Key #{key_idx + 1}...")
                    continue
                print(f"[Odds API Error Key #{key_idx} - {league_label}] {e} — engaging #1 $0 theScore Fallback.")
    else:
        print(f"[Notice] No ODDS_API_KEY set — engaging #1 $0 theScore Fallback for {league_label}.")

    # Tier 2 (#1 $0 Backup): theScore Football Odds + ESPN Scoreboard/Core Moneyline Backfill
    ts_feed = fetch_thescore_football_feed(league_label)
    ts_games = ts_feed.get("pregame_games") or []
    if ts_games:
        if not ODDS_API_STATUS.get("key_slot"):
            ODDS_API_STATUS["key_slot"] = "THESCORE_FREE_MODE" if use_free_only else "THESCORE_FREE"
            ODDS_API_STATUS["credits_remaining"] = "0 (Free)"
        print(f"[theScore Free Odds {'Mode' if use_free_only else 'Failover'} - {league_label}] Using {len(ts_games)} live matchups ($0 credits).")
        return _backfill_missing_football_mls(ts_games, league_label)

    # Tier 3 (#2 $0 Backup): ESPN Free Odds + Core ML backfill
    if not ODDS_API_STATUS.get("key_slot"):
        ODDS_API_STATUS["key_slot"] = "ESPN_FREE_MODE" if use_free_only else "ESPN_FREE"
        ODDS_API_STATUS["credits_remaining"] = "0 (Free)"
    return _backfill_missing_football_mls(fetch_espn_free_odds(league_label), league_label)

LEGACY_CODE_MAP = {
    "TCHO": "TCU", "KAJA": "KAN", "KAST": "KSU", "IOST": "ISU", "WEVI": "WVU",
    "BABE": "BAY", "TETE": "TTU", "BYCO": "BYU", "UTUT": "UTAH", "ARWI": "ARIZ",
    "COBU": "COLO", "UCKN": "UCF", "CIBE": "CIN", "HOCO": "HOU",
    "NECO": "NEB", "IOHA": "IOWA", "ILFI": "ILL", "NOWI": "NW", "WIBA": "WIS",
    "MIGO": "MINN", "PUBO": "PUR", "INHO": "IND", "OHST": "OSU", "MIWO": "MICH",
    "PEST": "PSU", "RUSC": "RUTG", "MATE": "MD", "ORDU": "ORE",
    "WAHU": "WASH", "USTR": "USC", "UCBR": "UCLA", "ALCR": "ALA", "GEBU": "UGA",
    "TELO": "TEX", "OKSO": "OU", "TEVO": "TENN", "OLMI": "MISS", "LSTI": "LSU",
    "MITI": "MIZZ", "KEWI": "UK", "SOCA": "SCAR", "FLGA": "FLA", "AUTI": "AUB",
    "ARRA": "ARK", "VACO": "VAN", "NODA": "NDSU", "MIHU": "MIA", "CLTI": "CLEM",
    "SMMU": "SMU", "PIPA": "PITT", "LOCA": "LOU", "GETE": "GT", "WAFO": "WAKE",
    "DUBL": "DUKE", "NOCA": "UNC", "VATE": "VT", "VICA": "UVA", "BOCO": "BC",
    "SYOR": "SYR", "FLST": "FSU", "CAGO": "CAL", "STCA": "STAN", "UCHU": "CONN",
    "UMMI": "MASS", "WOTE": "WOF", "CHMO": "UTC", "NEME": "UNM", "BOST": "BSU",
    "UNRE": "UNLV", "COST": "CSU", "FRST": "FRES", "SADI": "SDSU", "SAJO": "SJSU",
    "AIFO": "AFA", "UTST": "USU", "NEWO": "NEV", "HARA": "HAW", "WAST": "WSU",
    "ARBL": "ARMY", "NAMI": "NAVY", "TUGR": "TULN", "METI": "MEM", "SOFL": "USF",
    "EACA": "ECU", "UTRO": "UTSA", "LIFL": "LIB", "SABU": "SAM", "VITE": "VT",
    "MI(O": "MIOH", "EAMI": "EMU", "WEMI": "WMU", "BAST": "BALL", "OHBO": "OHIO",
    "AKZI": "AKR", "CEMI": "CMU", "BUBU": "UB", "RIOW": "RICE", "TEOW": "TEM",
    "BOGR": "BGSU", "TORO": "TOL", "DEBL": "DEL", "FLAT": "FAU", "TUGO": "TLSA",
    "SOAL": "USA", "LOTE": "LT", "MATH": "MRSH", "OLDO": "ODU", "COCA": "CCU",
    "FLIN": "FIU", "MITE": "MTSU", "TRTR": "TROY", "JAST": "JVST", "NOIL": "NIU",
    "NOTE": "UNT", "LORA": "ULL", "GEST": "GAST", "SAHO": "SHSU", "ULMO": "ULM",
    "UABL": "UAB", "CH49": "CLT", "TEST": "TXST", "SAST": "SAC", "KEST": "KENT",
    "MIST": "MOST"
}

def _is_corrupted_live_entry(entry):
    s_rec = entry.get("spread_record") or {}
    t_rec = entry.get("total_record") or {}
    s_odds = abs(int(s_rec.get("odds", -110) or -110))
    t_odds = abs(int(t_rec.get("odds", -110) or -110))
    return (s_odds >= 220 or t_odds >= 220)

def _norm_fb_code(code):
    c = str(code or "").strip().upper()
    c = ESPN_CODE_MAP.get(c, c)
    return LEGACY_CODE_MAP.get(c, c)


def deduplicate_ledger_entries(entries):
    """v250.9 Unordered ±48h Canonical Deduplicator:
      - Collapses legacy code duplicates (IND_HOU vs NFL_IND_HOU, MIST vs MOST) AND flipped
        neutral-site twins (FRES @ USA vs USA @ FRES, NAVY @ ARMY vs ARMY @ NAVY, UNT @ UB vs UB @ UNT)
        within a ±48-hour kickoff window while keeping true divisional/playoff rematches (>=5 days apart) intact.
      - Prefers FINAL > IN_PLAY > PRE_GAME, clean pre-game odds, non-DIVERGENCE/SMASH records, and
        orientation-safely swaps final_score if inheriting a score from a reversed twin.
    """
    by_pair = {}
    for gid, e in entries.items():
        if not isinstance(e, dict):
            continue
        # STRICT ZERO-BLEED FIREWALL: Never allow Men's CBB (NCAAB) entries inside Football data.json
        _raw_lg = str(e.get("league") or "").upper()
        if _raw_lg == "NCAAB" or str(gid).startswith(("NCAAB_", "cbb_")):
            continue
        lg = _raw_lg if _raw_lg in ("NFL", "NCAA") else ("NCAA" if str(gid).startswith("NCAA_") else "NFL")
        e["league"] = lg
        a_clean = _norm_fb_code(e.get("away_team", ""))
        h_clean = _norm_fb_code(e.get("home_team", ""))
        dt = _parse_iso_dt_utc(e.get("commence_time", ""))
        pair_key = (lg, tuple(sorted((a_clean, h_clean))))
        by_pair.setdefault(pair_key, []).append((gid, e, a_clean, h_clean, dt))

    # Cluster each unordered team-pair into ±48h kickoff windows (never merging rematches >= 5 days apart)
    clusters = []
    for pair_key, rows in by_pair.items():
        rows_sorted = sorted(rows, key=lambda x: (x[4] is None, x[4] or datetime.max.replace(tzinfo=timezone.utc)))
        pair_clusters = []
        for item in rows_sorted:
            _, _, _, _, dt = item
            placed = False
            for cl in pair_clusters:
                ref_dt = next((x[4] for x in cl if x[4] is not None), None)
                if dt is None or ref_dt is None:
                    if len(pair_clusters) == 1:
                        cl.append(item)
                        placed = True
                        break
                elif abs((dt - ref_dt).total_seconds()) <= 48 * 3600:
                    cl.append(item)
                    placed = True
                    break
            if not placed:
                pair_clusters.append([item])
        clusters.extend(pair_clusters)

    cleaned = {}
    collapsed_cnt = 0
    for items in clusters:
        if len(items) == 1:
            gid, e, _, _, _ = items[0]
            cleaned[gid] = e
            continue

        collapsed_cnt += len(items) - 1

        def rank_candidate(tup):
            gid, e, _, _, _ = tup
            score = 0
            if gid.startswith("NFL_") or gid.startswith("NCAA_"):
                score += 40
            if not _is_corrupted_live_entry(e):
                score += 30
            st = str(e.get("status") or "").upper()
            if st == "FINAL":
                score += 25
            elif st == "IN_PLAY":
                score += 5
            s_rec = e.get("spread_record") or {}
            tier = str(s_rec.get("tier_badge") or "").upper()
            if tier == "SMASH":
                score += 18
            elif tier and tier != "DIVERGENCE":
                score += 12
            if e.get("home_full_name") or e.get("away_full_name"):
                score += 10
            if s_rec.get("result_tip", "PENDING") != "PENDING":
                score += 8
            if e.get("pre_kick_snapshot"):
                score += 4
            # Earlier pre-kick lock timestamp breaks ties cleanly
            lock_ts = str((e.get("pre_kick_snapshot") or {}).get("locked_at_utc") or "9999")
            return (score, -len(lock_ts) if lock_ts == "9999" else 0, "" if lock_ts == "9999" else lock_ts)

        items.sort(key=lambda t: (rank_candidate(t)[0],), reverse=True)
        best_gid, best_e, best_a, best_h, _ = items[0]
        best_e = dict(best_e)

        # Merge best metadata across duplicates (orientation-aware for flipped neutral-site twins!)
        for alt_gid, alt_e, alt_a, alt_h, _ in items[1:]:
            same_orient = (alt_a == best_a and alt_h == best_h)
            if not best_e.get("final_score") and alt_e.get("final_score"):
                if same_orient:
                    best_e["final_score"] = alt_e["final_score"]
                else:
                    parsed_sc = _parse_final_score_str(alt_e.get("final_score"))
                    if parsed_sc:
                        alt_away_pts, alt_home_pts = parsed_sc
                        best_e["final_score"] = f"{best_a} {alt_home_pts} - {best_h} {alt_away_pts}"
                if best_e.get("final_score"):
                    best_e["status"] = "FINAL"
                    best_e["is_locked"] = True
            if same_orient:
                if not best_e.get("home_full_name") and alt_e.get("home_full_name"):
                    best_e["home_full_name"] = alt_e["home_full_name"]
                if not best_e.get("away_full_name") and alt_e.get("away_full_name"):
                    best_e["away_full_name"] = alt_e["away_full_name"]
                if not best_e.get("pre_kick_snapshot") and alt_e.get("pre_kick_snapshot"):
                    best_e["pre_kick_snapshot"] = alt_e["pre_kick_snapshot"]
                if _is_corrupted_live_entry(best_e) and not _is_corrupted_live_entry(alt_e) and alt_e.get("spread_record"):
                    best_e["spread_record"] = dict(alt_e["spread_record"])
                    best_e["spread_record"]["result_tip"] = "PENDING"
                    best_e["spread_record"]["result_balls_deep"] = "PENDING"
                    best_e["spread_record"]["miss_by_pts"] = None
                    if alt_e.get("total_record"):
                        best_e["total_record"] = dict(alt_e["total_record"])
                        best_e["total_record"]["result_tip"] = "PENDING"
                        best_e["total_record"]["result_balls_deep"] = "PENDING"
                        best_e["total_record"]["miss_by_pts"] = None
            else:
                if not best_e.get("home_full_name") and alt_e.get("away_full_name"):
                    best_e["home_full_name"] = alt_e["away_full_name"]
                if not best_e.get("away_full_name") and alt_e.get("home_full_name"):
                    best_e["away_full_name"] = alt_e["home_full_name"]

        # Normalize team codes on the surviving canonical key
        a_norm = _norm_fb_code(best_e.get("away_team", ""))
        h_norm = _norm_fb_code(best_e.get("home_team", ""))
        best_e["away_team"] = a_norm
        best_e["home_team"] = h_norm
        best_e["matchup"] = f"{a_norm} @ {h_norm}"
        if best_e.get("spread_record") and best_e["spread_record"].get("pick_team"):
            best_e["spread_record"]["pick_team"] = _norm_fb_code(best_e["spread_record"]["pick_team"])
        wk_suffix = ""
        if "_W" in best_gid:
            wk_suffix = best_gid[best_gid.rfind("_W"):]
        canon_gid = f"{best_e['league']}_{a_norm}_{h_norm}_2026{wk_suffix}"
        if canon_gid in cleaned and best_gid not in cleaned:
            canon_gid = best_gid
        best_e["game_id"] = canon_gid
        cleaned[canon_gid] = best_e

    if collapsed_cnt > 0:
        print(f"[Ledger Dedup v250.9] Collapsed {collapsed_cnt} duplicate/flipped neutral-site entry(s); {len(cleaned)} unique entries remain.")
    return cleaned


def _find_matching_ledger_entry(entries, league, away_code, home_code, commence_str, gid):
    """Finds an existing ledger entry by exact gid OR unordered ±48h team pair so neutral-site
    home/away flips between Odds API scrapes never spawn duplicate rows."""
    cur_dt = _parse_iso_dt_utc(commence_str)
    exact = entries.get(gid)
    if exact:
        ex_dt = _parse_iso_dt_utc(exact.get("commence_time", ""))
        if cur_dt is None or ex_dt is None or abs((cur_dt - ex_dt).total_seconds()) <= 48 * 3600:
            return gid, exact

    lg = str(league or "NFL").upper()
    pair = tuple(sorted((_norm_fb_code(away_code), _norm_fb_code(home_code))))
    for k, ent in entries.items():
        if not isinstance(ent, dict):
            continue
        ent_lg = str(ent.get("league") or ("NCAA" if k.startswith("NCAA_") else "NFL")).upper()
        if ent_lg != lg:
            continue
        ent_pair = tuple(sorted((_norm_fb_code(ent.get("away_team", "")), _norm_fb_code(ent.get("home_team", "")))))
        if ent_pair != pair:
            continue
        ex_dt = _parse_iso_dt_utc(ent.get("commence_time", ""))
        if cur_dt is not None and ex_dt is not None:
            if abs((cur_dt - ex_dt).total_seconds()) <= 48 * 3600:
                return k, ent
        elif ex_dt is None:
            return k, ent
    return None, None

class _NflDedicatedEngine:
    league = "NFL"
    hfa_base = PI_OVER_PHI_HFA
    total_intercept = MODEL_TOTAL_INTERCEPT
    logistic_k = LOGISTIC_K_TIGHT
    ml_logistic_k = 0.140
    total_logistic_k = LOGISTIC_K_TIGHT

    def win_prob(self, gap):
        return max(0.01, min(0.99, 1.0 / (1.0 + math.exp(-self.logistic_k * gap))))

    def ml_win_prob(self, gap):
        return max(0.005, min(0.995, 1.0 / (1.0 + math.exp(-self.ml_logistic_k * gap))))

    def total_win_prob(self, gap):
        return max(0.01, min(0.99, 1.0 / (1.0 + math.exp(-self.total_logistic_k * gap))))

    def key_alt(self, base_line, fair_line, base_odds=-110):
        return calc_key_number_alt_spread(base_line, fair_line, base_odds)

    def safe_total(self, vegas_tot, tip_tot, env, tz_s, elev_i, has_qb=False):
        return calc_regime_safe_total_obj(vegas_tot, tip_tot, env, tz_s, elev_i, "NFL", has_qb)


class _NcaaDedicatedEngine:
    league = "NCAA"
    hfa_base = NCAA_HFA_BASE
    total_intercept = NCAA_TOTAL_INTERCEPT
    logistic_k = round(LOGISTIC_K_TIGHT * (1.0 / GOLDEN_RATIO_PHI), 6)
    total_logistic_k = round(LOGISTIC_K_TIGHT * 0.786, 6)

    def win_prob(self, gap):
        return max(0.01, min(0.99, 1.0 / (1.0 + math.exp(-self.logistic_k * gap))))

    def total_win_prob(self, gap):
        return max(0.01, min(0.99, 1.0 / (1.0 + math.exp(-self.total_logistic_k * gap))))

    def key_alt(self, base_line, fair_line, base_odds=-110):
        return calc_key_number_alt_spread(base_line, fair_line, base_odds, logistic_k=self.logistic_k)

    def safe_total(self, vegas_tot, tip_tot, env, tz_s, elev_i, has_qb=False):
        return calc_regime_safe_total_obj(vegas_tot, tip_tot, env, tz_s, elev_i, "NCAA", has_qb)


NFL_ENGINE = _NflDedicatedEngine()
NCAA_ENGINE = _NcaaDedicatedEngine()

def is_ncaa_bowl_window(commence_str, is_neutral_site=False):
    """True for NCAA Bowl / Postseason calendar (Dec 10 through Jan 20)."""
    dt = _parse_iso_dt_utc(commence_str)
    if dt:
        if (dt.month == 12 and dt.day >= 10) or (dt.month == 1 and dt.day <= 20):
            return True
    return bool(is_neutral_site and dt and dt.month in (12, 1))


def evaluate_ncaa_bowl_dog_guard(is_non_cfp_bowl, is_dog, dog_spread_line, dog_ml_odds,
                                 sp_gap, dog_steam_against, dog_tel_meta, dog_override_meta):
    """
    v253.1 NON-CFP NCAA BOWL UNDERDOG & RAW DOG GUARDRAIL (Zero-Touch CFP / Top-25 Playoff Games):
      Blocks catastrophic unranked/G5 Bowl Raw Dog & Spread SMASH blowouts (FAU 17-42, MTSU 10-45,
      WMU 17-65, USA 7-38) while preserving full-roster CFP Playoff Raw Dogs (Iowa 25-24, BYU 31-21):
        1. Attrition Red Flag : QB1 out/portal/watch, Head Coach departed/interim, or >= 2 opt-outs
                                (portal_optout_pts <= -1.50).
        2. Reverse Steam Veto : Vegas steamed >= 2.0 pts AGAINST the bowl underdog since open.
        3. Unpriced Shock Cap : Non-CFP bowl underdog priced >= +4.5 (or ML > +165) while model backs
                                them, OR spread divergence > 5.0 pts on an unranked bowl dog.
    Returns (veto_spread_smash, veto_raw_dog, veto_reason_code, veto_label).
    """
    if (not is_non_cfp_bowl) or (not is_dog):
        return False, False, "", ""

    tel = dog_tel_meta if isinstance(dog_tel_meta, dict) else {}
    ov = dog_override_meta if isinstance(dog_override_meta, dict) else {}

    reasons = []
    if bool(ov.get("hc_changed")) or bool(tel.get("hc_changed")):
        reasons.append("HC_DEPARTED")
    if float(ov.get("qb_delta_pts", 0.0) or 0.0) <= -1.5 or float(tel.get("qb_replacement_delta", 0.0) or 0.0) <= -1.5:
        reasons.append("QB1_OUT_PORTAL")
    if bool(ov.get("watch_notes")) or bool(tel.get("portal_watch_notes")):
        reasons.append("QB1_WATCH")
    if int(ov.get("non_qb_optout_count", 0) or 0) >= 2 or float(ov.get("roster_optout_pts", 0.0) or 0.0) <= -1.50:
        reasons.append("PORTAL_EXODUS")
    if float(dog_steam_against or 0.0) >= 2.0:
        reasons.append(f"REV_STEAM_{float(dog_steam_against):.1f}")

    sp_reasons = list(reasons)
    if float(sp_gap or 0.0) > 5.0:
        sp_reasons.append(f"BOWL_DIV_{float(sp_gap):.1f}")
    veto_sp = bool(sp_reasons)

    ml_reasons = list(reasons)
    if dog_spread_line is not None and float(dog_spread_line) >= 4.5:
        ml_reasons.append(f"DOG_LINE_+{float(dog_spread_line):.1f}")
    elif dog_ml_odds is not None and int(dog_ml_odds) > 165:
        ml_reasons.append(f"DOG_ML_+{int(dog_ml_odds)}")
    veto_ml = bool(ml_reasons)

    if not veto_sp and not veto_ml:
        return False, False, "", ""
    top_rs = ml_reasons if veto_ml else sp_reasons
    code = "BOWL_DOG_GUARD"
    lbl = f"[BOWL GUARD] Non-CFP Dog Veto ({', '.join(top_rs[:3])})"
    return veto_sp, veto_ml, code, lbl


def get_dedicated_engine(league):
    return NCAA_ENGINE if str(league or "NFL").upper() == "NCAA" else NFL_ENGINE

def scrub_live_poisoned_entries(entries, now_utc):
    """Purges entries whose lines were captured mid-game/halftime on Sunday Nov 22, 2026
    so only clean pre-game entries remain in the ledger."""
    scrubbed = {}
    removed = 0
    for gid, e in entries.items():
        if not isinstance(e, dict) or gid == "nfl_mnf_lac_bal_2026_w10":
            scrubbed[gid] = e
            continue
        s_rec = e.get("spread_record") or {}
        t_rec = e.get("total_record") or {}
        odds_abs = abs(_i(s_rec.get("odds"), -110))
        t_odds_abs = abs(_i(t_rec.get("odds"), -110))
        c_time = str(e.get("commence_time") or "")
        # Surgical scrub: remove extreme live garbage juice (>=220) or the 3 confirmed Nov 22 halftime-poisoned entries (NYJ@LAC, LV@DEN, JAX@NYG)
        is_sunday_nov22_poison = (
            c_time.startswith("2026-11-22")
            and gid in ("NFL_NYJ_LAC_2026", "NFL_LV_DEN_2026", "NFL_JAX_NYG_2026")
            and odds_abs >= 118
        )
        # STRICT ZERO-BLEED FIREWALL: Reject any NCAAB entry from Football data.json
        if str(e.get("league") or "").upper() == "NCAAB" or str(gid).startswith(("NCAAB_", "cbb_")):
            removed += 1
            continue
        # Purge legacy Week 10 duplicate LAC_BAL_2026 (already archived under nfl_mnf_lac_bal_2026_w10)
        # AND any >7-day-old ungraded non-FINAL Beta ghost row (e.g. Nov 17-21 4-letter codes EAMI/WEMI/KEST/MIST)
        is_legacy_lac_dup = (gid == "LAC_BAL_2026" and e.get("status") != "FINAL")
        is_stale_ungraded_ghost = False
        if e.get("status") != "FINAL" and not e.get("final_score"):
            _edt_sc = _parse_iso_dt_utc(c_time)
            if _edt_sc and (now_utc - _edt_sc).total_seconds() > (7 * 86400):
                is_stale_ungraded_ghost = True
        was_live_poisoned = (odds_abs >= 220) or (t_odds_abs >= 220) or is_sunday_nov22_poison or is_legacy_lac_dup or is_stale_ungraded_ghost
        if was_live_poisoned:
            removed += 1
            continue
        scrubbed[gid] = e
    if removed:
        print(f"[SCRUB] Removed {removed} live-poisoned / stale >7d ungraded ghost entries from ledger.")
    return scrubbed


def _merge_football_forensic_lineup(base_lineup, depth_units=None, injuries_summary=None, active_qb=""):
    """Merges live ESPN depth chart + engine stats and auto-promotes NEXT UP whenever a starter is OUT/IR."""
    base = base_lineup if isinstance(base_lineup, dict) else {}
    out_names = set()
    for s in (injuries_summary or []):
        ss = str(s or "")
        if re.search(r"\b(OUT|IR|INJURED RESERVE|SUSPENDED|OPT-OUT|PORTAL)\b", ss, re.I):
            nm = re.sub(r"\s*\([^)]*\)\s*$", "", ss).strip()
            nk = normalize_team_key(nm)
            if nk:
                out_names.add(nk)

    def _is_out(nm):
        nk = normalize_team_key(nm)
        if not nk:
            return False
        if nk in out_names:
            return True
        ps = nk.split()
        if len(ps) >= 2 and len(ps[-1]) >= 4:
            for onk in out_names:
                ops = onk.split()
                if len(ops) >= 2 and ops[-1] == ps[-1] and ops[0][:1] == ps[0][:1]:
                    return True
        return False

    # Build meta lookup from engine stats (ypg, snap%, sck/tkl, P3)
    meta_by_nm = {}
    for sec in ("off", "ol", "def", "st"):
        for item in (base.get(sec) or []):
            if isinstance(item, dict) and item.get("name"):
                meta_by_nm[normalize_team_key(item["name"])] = str(item.get("meta") or "")

    du = depth_units if isinstance(depth_units, dict) else {}
    has_du = any(du.get(k) for k in ("off", "ol", "def", "st"))
    out_obj = {"source": "espn_depth+engine" if has_du else str(base.get("source") or "engine"), "off": [], "ol": [], "def": [], "st": []}

    for sec, lim in (("off", 7), ("ol", 5), ("def", 8), ("st", 2)):
        seen = set()
        if du.get(sec):
            for slot in du[sec]:
                names = slot.get("names") or []
                pos = str(slot.get("pos") or "").upper()
                chosen_nm = ""
                promoted = False
                for idx_n, cand in enumerate(names):
                    if not _is_out(cand):
                        chosen_nm = cand
                        promoted = (idx_n > 0)
                        break
                if not chosen_nm and names:
                    chosen_nm = names[0]
                if not chosen_nm:
                    continue
                if sec == "off" and pos.startswith("QB") and active_qb and active_qb != "Unknown":
                    chosen_nm = active_qb
                nk = normalize_team_key(chosen_nm)
                if nk in seen:
                    continue
                seen.add(nk)
                mt = meta_by_nm.get(nk, "")
                if promoted:
                    mt = f"NEXT UP{' · ' + mt if mt else ''}"
                out_obj[sec].append({"pos": pos, "name": chosen_nm, "meta": mt})
                if len(out_obj[sec]) >= lim:
                    break
        # Fill/fallback from engine season stats (also filters OUT starters for NCAA/NFL cleanly)
        for item in (base.get(sec) or []):
            if len(out_obj[sec]) >= lim:
                break
            nm = str(item.get("name") or "").strip()
            if not nm or _is_out(nm):
                continue
            nk = normalize_team_key(nm)
            if nk in seen:
                continue
            seen.add(nk)
            out_obj[sec].append({"pos": str(item.get("pos") or ""), "name": nm, "meta": str(item.get("meta") or "")})

    return out_obj


def _merge_football_davinci_players(base_players, depth_units=None, injuries_summary=None, cleared_players=None, active_qb="", active_qb_100=50.0, qb_box_map=None):
    """Filters base numeric davinci_players against live OUT/IR/SUSPENDED/OPT-OUT/PORTAL wire
    (honoring CLEARED overrides), promotes NEXT UP starters from live ESPN depth charts, and
    redistributes vacated carry/target volume across active skill players so DaVinci never
    projects an injured/opted-out player or loses team volume."""
    base_list = [dict(p) for p in (base_players or []) if isinstance(p, dict) and p.get("name")]
    clr_set = {normalize_team_key(c) for c in (cleared_players or []) if c}
    clr_set.discard("")
    out_names = set()
    for s in (injuries_summary or []):
        ss = str(s or "")
        if re.search(r"\b(OUT|IR|INJURED RESERVE|SUSPENDED|OPT-OUT|PORTAL)\b", ss, re.I):
            nm = re.sub(r"\s*\([^)]*\)\s*$", "", ss).strip()
            nk = normalize_team_key(nm)
            if nk and nk not in clr_set:
                out_names.add(nk)

    def _is_out(nm):
        nk = normalize_team_key(nm)
        if not nk or nk in clr_set:
            return False
        if nk in out_names:
            return True
        ps = nk.split()
        if len(ps) >= 2 and len(ps[-1]) >= 4:
            for onk in out_names:
                ops = onk.split()
                if len(ops) >= 2 and ops[-1] == ps[-1] and ops[0][:1] == ps[0][:1]:
                    return True
        return False

    vacated_car = 0.0
    vacated_tgt = 0.0
    active_list = []
    seen_nk = set()

    qb_present = False
    for p in base_list:
        role = str(p.get("role") or "").upper()
        nm = str(p.get("name") or "").strip()
        if role == "QB":
            if active_qb and active_qb != "Unknown" and normalize_team_key(active_qb) != normalize_team_key(nm):
                # Prefer real 2026 season box stats for the active QB (e.g., returning starter replacing a 1-game backup!)
                _aq_nk = normalize_team_key(active_qb)
                _qrec = None
                if isinstance(qb_box_map, dict) and _aq_nk:
                    _qrec = qb_box_map.get(_aq_nk)
                    if not _qrec:
                        _aps = _aq_nk.split()
                        for _qk, _qv in qb_box_map.items():
                            _qps = normalize_team_key(_qk).split()
                            if len(_aps) >= 2 and len(_qps) >= 2 and _aps[-1] == _qps[-1] and _aps[0][:1] == _qps[0][:1]:
                                _qrec = _qv
                                break
                p = dict(p)
                p["name"] = active_qb
                if _qrec and int(_qrec.get("gp", 0) or 0) >= 1:
                    _gp = float(_qrec["gp"])
                    _py_pg = float(_qrec.get("pass_yds", 0.0) or 0.0) / _gp
                    _wk_p = sorted(_qrec.get("wk_pass") or [], key=lambda x: x[0])
                    _l3_vals = [float(x[1]) for x in _wk_p[-3:]]
                    _l5_vals = [float(x[1]) for x in _wk_p[-5:]]
                    _l3_avg = (sum(_l3_vals) / len(_l3_vals)) if _l3_vals else _py_pg
                    if _l5_vals:
                        _fw = [13.0, 8.0, 5.0, 3.0, 2.0][:len(_l5_vals)]
                        _f5 = sum(v * w for v, w in zip(reversed(_l5_vals), _fw)) / max(1.0, sum(_fw))
                        _raw_r = (_f5 / _py_pg) if _py_pg > 2.0 else 1.0
                        _shr = len(_l5_vals) / (len(_l5_vals) + 1.5)
                        _f5_rat = max(0.72, min(1.32, 1.0 + (_raw_r - 1.0) * _shr))
                    else:
                        _f5, _f5_rat = _py_pg, 1.0
                    _all_vals = [float(x[1]) for x in _wk_p]
                    if len(_all_vals) >= 3:
                        _mu = sum(_all_vals) / len(_all_vals)
                        _var = max(1800.0, sum((x - _mu) ** 2 for x in _all_vals) / max(1, len(_all_vals) - 1))
                    else:
                        _var = max(1800.0, (_py_pg * 0.34) ** 2)
                    p["gp"] = int(_qrec["gp"])
                    p["pass_yds_pg"] = round(_py_pg, 1)
                    p["pass_att_pg"] = round(float(_qrec.get("att", 0.0) or 0.0) / _gp, 1)
                    p["comp_pg"] = round(float(_qrec.get("comp", 0.0) or 0.0) / _gp, 1)
                    p["pass_td_pg"] = round(float(_qrec.get("pass_tds", 0.0) or 0.0) / _gp, 2)
                    p["int_pg"] = round(float(_qrec.get("ints", 0.0) or 0.0) / _gp, 2)
                    p["car_pg"] = round(float(_qrec.get("car", 0.0) or 0.0) / _gp, 1)
                    p["rush_yds_pg"] = round(float(_qrec.get("rush_yds", 0.0) or 0.0) / _gp, 1)
                    p["td_pg"] = round(float(_qrec.get("rush_tds", 0.0) or 0.0) / _gp, 2)
                    p["var_yds"] = round(_var, 1)
                    p["l3_yds"] = round(_l3_avg, 1)
                    p["fib5_yds"] = round(_f5, 1)
                    p["fib5_form_ratio"] = round(_f5_rat, 3)
                    p["l5_yds"] = [round(v, 1) for v in _l5_vals]
                    p["promoted_qb"] = True
                else:
                    # Never inherit a 1-game backup's tiny yardage baseline (< 160 yds) when promoting a starter
                    _old_py = float(p.get("pass_yds_pg", 220.0) or 220.0)
                    if _old_py < 160.0 or int(p.get("gp", 0) or 0) <= 2:
                        _new_py = round(185.0 + float(active_qb_100 or 50.0) * 0.85, 1)
                        p["pass_yds_pg"] = _new_py
                        p["pass_att_pg"] = 32.0
                        p["comp_pg"] = 20.5
                        p["pass_td_pg"] = round(1.15 + float(active_qb_100 or 50.0) * 0.012, 2)
                        p["var_yds"] = 3200.0
                        p["l3_yds"] = _new_py
                        p["fib5_yds"] = _new_py
                        p["fib5_form_ratio"] = 1.0
                        p["l5_yds"] = []
                    else:
                        scale_q = max(0.76, min(1.05, 0.72 + (float(active_qb_100 or 50.0) / 100.0) * 0.34))
                        p["pass_yds_pg"] = round(_old_py * scale_q, 1)
                        p["pass_td_pg"] = round(float(p.get("pass_td_pg", 1.4)) * scale_q, 2)
                        if p.get("fib5_yds") is not None:
                            p["fib5_yds"] = round(float(p["fib5_yds"]) * scale_q, 1)
                    p["promoted_qb"] = True
            elif _is_out(nm):
                continue
            qb_present = True
            seen_nk.add(normalize_team_key(p["name"]))
            active_list.append(p)
            continue

        if _is_out(nm):
            vacated_car += float(p.get("car_pg", 0.0) or 0.0)
            vacated_tgt += float(p.get("tgts_pg", 0.0) or 0.0)
            continue
        seen_nk.add(normalize_team_key(nm))
        active_list.append(p)

    du_off = (depth_units.get("off") or []) if isinstance(depth_units, dict) else []
    for slot in du_off:
        pos_u = str(slot.get("pos") or "").upper()
        role_s = "QB" if pos_u.startswith("QB") else ("RB" if pos_u.startswith("RB") else ("TE" if pos_u.startswith("TE") else ("WR" if "WR" in pos_u else "")))
        if not role_s:
            continue
        names = slot.get("names") or []
        chosen = next((cand for cand in names if cand and not _is_out(cand)), "")
        if not chosen:
            continue
        cnk = normalize_team_key(chosen)
        if cnk in seen_nk:
            continue
        if role_s == "QB" and not qb_present:
            qb_present = True
            seen_nk.add(cnk)
            active_list.insert(0, {
                "pos": "QB1", "role": "QB", "name": chosen, "gp": 0,
                "pass_yds_pg": round(185.0 + float(active_qb_100 or 50.0) * 0.85, 1),
                "pass_att_pg": 31.0, "comp_pg": 19.5, "pass_td_pg": 1.25, "int_pg": 0.85,
                "car_pg": 3.5, "rush_yds_pg": 16.0, "td_pg": 0.12,
                "var_yds": 3200.0, "l3_yds": 205.0, "share": 1.0, "promoted_next_up": True, "book_props": {},
            })
        elif role_s in ("RB", "WR", "TE") and sum(1 for x in active_list if x.get("role") == role_s) < (2 if role_s == "RB" else (3 if role_s == "WR" else 1)):
            seen_nk.add(cnk)
            idx_r = sum(1 for x in active_list if x.get("role") == role_s) + 1
            active_list.append({
                "pos": f"{role_s}{idx_r}", "role": role_s, "name": chosen, "gp": 0,
                "car_pg": 9.5 if role_s == "RB" else 0.0, "rush_yds_pg": 42.0 if role_s == "RB" else 0.0,
                "tgts_pg": 2.4 if role_s == "RB" else (4.8 if role_s == "WR" else 4.0),
                "rec_pg": 1.8 if role_s == "RB" else (3.2 if role_s == "WR" else 2.8),
                "rec_yds_pg": 14.0 if role_s == "RB" else (40.0 if role_s == "WR" else 30.0),
                "td_pg": 0.28, "carry_share": 0.30 if role_s == "RB" else 0.0,
                "target_share": 0.14 if role_s != "RB" else 0.07,
                "var_yds": 320.0, "l3_yds": 40.0, "promoted_next_up": True, "book_props": {},
            })

    if vacated_car >= 2.0:
        rbs = [p for p in active_list if p.get("role") == "RB"]
        tot_rb_car = sum(float(p.get("car_pg", 0.0) or 0.0) for p in rbs) or max(1.0, float(len(rbs)))
        for p in rbs:
            w = (float(p.get("car_pg", 0.0) or 0.0) / tot_rb_car) if tot_rb_car > 0 else (1.0 / max(1, len(rbs)))
            add_c = 0.65 * vacated_car * w
            old_c = max(1.0, float(p.get("car_pg", 0.0) or 0.0))
            ypc = float(p.get("rush_yds_pg", 0.0) or 0.0) / old_c if old_c > 0 else 4.2
            p["car_pg"] = round(old_c + add_c, 1)
            p["rush_yds_pg"] = round(float(p.get("rush_yds_pg", 0.0) or 0.0) + add_c * min(5.5, max(3.4, ypc)), 1)
            p["vacated_boost"] = True
    if vacated_tgt >= 2.0:
        pass_catchers = [p for p in active_list if p.get("role") in ("WR", "TE", "RB")]
        tot_pc_t = sum(float(p.get("tgts_pg", 0.0) or 0.0) for p in pass_catchers) or max(1.0, float(len(pass_catchers)))
        for p in pass_catchers:
            w = (float(p.get("tgts_pg", 0.0) or 0.0) / tot_pc_t) if tot_pc_t > 0 else (1.0 / max(1, len(pass_catchers)))
            add_t = 0.65 * vacated_tgt * w
            old_t = max(1.0, float(p.get("tgts_pg", 0.0) or 0.0))
            catch_r = min(0.82, max(0.52, float(p.get("rec_pg", 0.0) or 0.0) / old_t))
            ypr = min(16.0, max(7.0, float(p.get("rec_yds_pg", 0.0) or 0.0) / max(1.0, float(p.get("rec_pg", 1.0) or 1.0))))
            p["tgts_pg"] = round(old_t + add_t, 1)
            p["rec_pg"] = round(float(p.get("rec_pg", 0.0) or 0.0) + add_t * catch_r, 1)
            p["rec_yds_pg"] = round(float(p.get("rec_yds_pg", 0.0) or 0.0) + add_t * catch_r * ypr, 1)
            p["vacated_boost"] = True

    # v254.2 Committee & Target Share Conservation: keep active RB carry_share & pass-catcher target_share normalized
    _active_rbs = [p for p in active_list if p.get("role") == "RB"]
    if _active_rbs:
        _rb_car_tot = sum(max(0.5, float(p.get("car_pg", 0.0) or 0.0)) for p in _active_rbs)
        if _rb_car_tot > 0:
            for p in _active_rbs:
                _sh = max(0.5, float(p.get("car_pg", 0.0) or 0.0)) / _rb_car_tot
                if len(_active_rbs) == 1:
                    _sh = min(0.74, max(0.54, float(p.get("carry_share", 0.66) or 0.66)))
                p["carry_share"] = round(_sh, 3)

    _active_pc = [p for p in active_list if p.get("role") in ("WR", "TE", "RB")]
    if _active_pc:
        _pc_tgt_tot = sum(max(0.5, float(p.get("tgts_pg", 0.0) or (float(p.get("rec_pg", 0.0) or 0.0) * 1.45))) for p in _active_pc)
        if _pc_tgt_tot > 0:
            for p in _active_pc:
                _tg = max(0.5, float(p.get("tgts_pg", 0.0) or (float(p.get("rec_pg", 0.0) or 0.0) * 1.45)))
                p["target_share"] = round(min(0.38, (_tg / _pc_tgt_tot) * 0.88), 3)

    return active_list


def pull_live_football_book_props(odds_event_id, game_league, players_list):
    """Phase 2 Optional Live Sportsbook Player Prop Hook (DEFAULT OFF = $0 credits).
    Flip on via `--props` CLI flag or `DIXPIX_PULL_PLAYER_PROPS=1` when using a 20K+ Odds API key."""
    if not odds_event_id or not players_list or not ODDS_API_KEYS:
        return players_list
    if str(odds_event_id).startswith(("espn_", "thescore_")):
        return players_list
    sport_key = "americanfootball_nfl" if str(game_league or "NFL").upper() == "NFL" else "americanfootball_ncaaf"
    markets = "player_pass_yds,player_rush_yds,player_reception_yds,player_receptions,player_anytime_td"
    api_key = ODDS_API_KEYS[0]
    url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/events/{odds_event_id}/odds?apiKey={api_key}&regions=us&markets={markets}&oddsFormat=american"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code != 200:
            return players_list
        bks = (r.json() or {}).get("bookmakers") or []
        pref = {"draftkings": 0, "fanduel": 1, "betmgm": 2, "caesars": 3}
        bks.sort(key=lambda b: pref.get(str(b.get("key") or "").lower(), 50))
        by_nm = {normalize_team_key(p.get("name", "")): p for p in players_list if p.get("name")}
        for bk in bks:
            bk_nm = str(bk.get("title") or bk.get("key") or "Book")
            for mk in (bk.get("markets") or []):
                mkey = str(mk.get("key") or "")
                for o in (mk.get("outcomes") or []):
                    desc = str(o.get("description") or "").strip()
                    p_hit = by_nm.get(normalize_team_key(desc))
                    if not p_hit:
                        continue
                    bp = p_hit.setdefault("book_props", {})
                    slot = bp.setdefault(mkey, {"book": bk_nm})
                    nm_o = str(o.get("name") or "").lower()
                    if o.get("point") is not None:
                        slot["line"] = float(o["point"])
                    if nm_o == "over":
                        slot["over_odds"] = int(round(float(o.get("price", -110))))
                    elif nm_o == "under":
                        slot["under_odds"] = int(round(float(o.get("price", -110))))
                    elif nm_o == "yes":
                        slot["line"] = 0.5
                        slot["over_odds"] = int(round(float(o.get("price", 150))))
    except Exception:
        pass
    return players_list


def _attach_league_unit_ranks(teams_iterable, is_ncaa=False):
    """Computes exact 1..N league-wide ordinal unit ranks across all teams in the live engine state:
      - ol_rank       : Offensive Line / Trench (pass-pro + run-blocking)
      - def_dl_rank   : Defensive Line / Trench (pass-rush pressure + havoc + run-front)
      - off_rush_rank : RB / Ground Game efficiency
      - def_lb_rank   : LB / Front-7 run defense + RB checkdown coverage
      - off_pass_rank : WR/TE Aerial Passing Offense
      - def_sec_rank  : Secondary coverage vs WR/TE
    """
    teams = [u for u in (teams_iterable or []) if isinstance(u, dict)]
    if len(teams) < 4:
        return
    pool_n = len(teams)

    def _sf(u, k, d=0.0):
        try:
            v = u.get(k)
            return float(d) if v is None else float(v)
        except Exception:
            return float(d)

    def _qb100(u):
        q = u.get("qb")
        if isinstance(q, dict):
            return _sf(q, "starter_100", 50.0)
        return _sf(u, "qb_100", 50.0)

    def _rank_by(field_out, score_fn):
        scored = [(score_fn(u), idx, u) for idx, u in enumerate(teams)]
        scored.sort(key=lambda x: (-x[0], x[1]))
        for rk, (_, _, u) in enumerate(scored, start=1):
            u[field_out] = rk
            u["def_pool_size"] = pool_n

    if not is_ncaa:
        _rank_by("ol_rank", lambda u: _sf(u, "o_rush") * 1.1 + _sf(u, "o_sr") * 0.75 + (_sf(u, "adj_off_ppg", 22.5) - 22.5) * 0.015)
        _rank_by("def_dl_rank", lambda u: _sf(u, "d_pres_z") * 0.10 + (_sf(u, "havoc_ratio", 1.0) - 1.0) * 0.55 + _sf(u, "d_stf") * 0.85 - _sf(u, "d_rush") * 0.65)
        _rank_by("off_rush_rank", lambda u: _sf(u, "o_rush") * 1.35 + _sf(u, "o_rbchk") * 0.40 + _sf(u, "o_sr") * 0.35)
        _rank_by("def_lb_rank", lambda u: _sf(u, "d_stf") * 0.90 - _sf(u, "d_rush") * 1.05 - _sf(u, "d_rbchk") * 0.70 + (_sf(u, "havoc_ratio", 1.0) - 1.0) * 0.25)
        _rank_by("off_pass_rank", lambda u: _sf(u, "o_wrout") * 1.05 + _sf(u, "o_midte") * 0.75 + (_qb100(u) - 50.0) * 0.0045 + (_sf(u, "adj_off_ppg", 22.5) - 22.5) * 0.012)
        _rank_by("def_sec_rank", lambda u: -(_sf(u, "d_wrout") * 1.05 + _sf(u, "d_midte") * 0.75) + (_sf(u, "havoc_ratio", 1.0) - 1.0) * 0.20 - (_sf(u, "def_pass_rank", pool_n / 2.0) / float(pool_n)) * 0.35)
    else:
        _rank_by("ol_rank", lambda u: _sf(u, "line_yds_net") * 1.2 + _sf(u, "stuff_rate_net") * 0.8 + _sf(u, "rush_epa_net") * 0.6 + (_sf(u, "adj_off_ppg", 26.5) - 26.5) * 0.02)
        _rank_by("def_dl_rank", lambda u: _sf(u, "def_havoc_rate") * 2.2 + _sf(u, "stuff_rate_net") * 0.8 - _sf(u, "def_rush_epa") * 0.9 - (_sf(u, "adj_def_ppg", 26.5) - 26.5) * 0.02)
        _rank_by("off_rush_rank", lambda u: _sf(u, "rush_epa_net") * 1.2 + _sf(u, "line_yds_net") * 0.7 + (_sf(u, "rush_rate", 0.52) - 0.50) * 0.25)
        _rank_by("def_lb_rank", lambda u: -_sf(u, "def_rush_epa") * 1.15 + _sf(u, "stuff_rate_net") * 0.75 + _sf(u, "def_havoc_rate") * 1.2 - (_sf(u, "def_rush_rank", pool_n / 2.0) / float(pool_n)) * 0.30)
        _rank_by("off_pass_rank", lambda u: (_sf(u, "adj_off_ppg", 26.5) - 26.5) * 0.045 + (_qb100(u) - 50.0) * 0.006 + (_sf(u, "pass_rate", 0.48) - 0.48) * 0.15)
        _rank_by("def_sec_rank", lambda u: -_sf(u, "def_pass_epa") * 1.25 + _sf(u, "def_havoc_rate") * 0.9 - (_sf(u, "def_pass_rank", pool_n / 2.0) / float(pool_n)) * 0.35)



def calc_fb_spread_clv(ref_pick_line, closing_pick_line):
    """Positive CLV = locked a better spread number than close (same sign convention as Men's CBB)."""
    if ref_pick_line is None or closing_pick_line is None:
        return None
    return round(float(ref_pick_line) - float(closing_pick_line), 2)


def calc_fb_total_clv(direction, ref_tot, closing_tot):
    """Positive CLV = beat closing total (Under: locked > close; Over: close > locked)."""
    if ref_tot is None or closing_tot is None:
        return None
    if str(direction or "").upper().startswith("U"):
        return round(float(ref_tot) - float(closing_tot), 2)
    return round(float(closing_tot) - float(ref_tot), 2)


def _calc_platt_prob(gap, base_k, platt_lambda=1.0):
    lam = float(platt_lambda) if (platt_lambda is not None and float(platt_lambda) > 0.0) else 1.0
    z = float(base_k) * lam * float(gap)
    z = max(-30.0, min(30.0, z))
    return max(0.01, min(0.99, 1.0 / (1.0 + math.exp(-z))))


def _classify_fb_lock_integrity(commence_str, locked_at_str, has_snapshot, is_closing_backfill=False):
    """Classifies snapshot lock provenance strictly from UTC timestamps without altering historical timestamps."""
    if not has_snapshot:
        return "LEGACY_NO_SNAPSHOT", None
    dt_k = _parse_iso_dt_utc(commence_str)
    dt_l = _parse_iso_dt_utc(locked_at_str)
    if not dt_k or not dt_l:
        return "TIMESTAMP_UNVERIFIED", None
    delta_min = round((dt_l - dt_k).total_seconds() / 60.0, 2)
    if is_closing_backfill:
        return "MISSED_WINDOW_CLOSING_BACKFILL", delta_min
    if delta_min <= 0.0:
        return "PRE_START_VERIFIED", delta_min
    return "POST_START_LOCK_FLAG", delta_min


def _audit_football_entry_provenance(entry):
    """Non-destructive read-only forensic audit stamped onto every Football ledger entry.
    NEVER mutates graded results or rewrites historical receipts; flags drift honestly for Decision Inspector."""
    if not isinstance(entry, dict):
        return
    snap = entry.get("pre_kick_snapshot")
    has_snap = isinstance(snap, dict) and bool(snap)
    lock_status, lock_delta = _classify_fb_lock_integrity(
        entry.get("commence_time"),
        snap.get("locked_at_utc") if has_snap else None,
        has_snap,
        is_closing_backfill=bool(snap.get("is_closing_backfill")) if has_snap else False,
    )
    entry["lock_integrity"] = lock_status
    entry["lock_delta_min"] = lock_delta
    if has_snap:
        snap["lock_integrity"] = lock_status
        snap["lock_delta_min"] = lock_delta

    if not has_snap:
        entry["snapshot_parity_status"] = "NO_SNAPSHOT"
        entry["snapshot_parity_notes"] = []
        return

    vm = snap.get("v250_model") if isinstance(snap.get("v250_model"), dict) else None
    notes = []
    sr = entry.get("spread_record") if isinstance(entry.get("spread_record"), dict) else None
    tr = entry.get("total_record") if isinstance(entry.get("total_record"), dict) else None

    if sr and vm and vm.get("fair_home_sp") is not None:
        h_code = _norm_fb_code(entry.get("home_team", ""))
        a_code = _norm_fb_code(entry.get("away_team", ""))
        rec_tm = _norm_fb_code(sr.get("pick_team", ""))
        rec_is_home = (rec_tm == h_code)
        rec_proj_home = float(sr["tip_proj"]) if rec_is_home else -float(sr["tip_proj"])
        snap_fair_home = float(vm["fair_home_sp"])
        snap_v_home = _f(snap.get("vegas_home_spread"), _f(vm.get("vegas_home_sp"), 0.0))
        snap_pick_home = bool(vm["pick_home"]) if ("pick_home" in vm) else ((snap_v_home - snap_fair_home) >= 0.0)
        snap_tm = h_code if snap_pick_home else a_code
        if rec_tm and snap_tm and rec_tm != snap_tm:
            notes.append(f"SPREAD_SIDE_MISMATCH: receipt={rec_tm} ({sr.get('tier_badge')}) vs snapshot={snap_tm} ({vm.get('sp_tier')})")
        elif abs(rec_proj_home - snap_fair_home) > 0.35:
            notes.append(f"SPREAD_PROJ_DRIFT: receipt_home={rec_proj_home:+.2f} vs snapshot_home={snap_fair_home:+.2f}")
        rec_wp = _f(sr.get("tip_win_pct"), None)
        snap_wp = (_f(vm.get("sp_win_prob"), None) * 100.0) if vm.get("sp_win_prob") is not None else None
        if rec_wp is not None and snap_wp is not None and abs(rec_wp - snap_wp) > 3.5:
            notes.append(f"SPREAD_PROB_DRIFT: receipt={rec_wp:.1f}% vs snapshot={snap_wp:.1f}%")

    if tr and vm and vm.get("fair_tot") is not None:
        rec_dir = str(tr.get("tip_direction") or tr.get("direction") or "").upper()[:1]
        snap_dir = str(vm.get("tot_dir") or ("U" if float(vm["fair_tot"]) < _f(vm.get("vegas_tot"), 45.0) else "O")).upper()[:1]
        if rec_dir and snap_dir and rec_dir != snap_dir:
            notes.append(f"TOTAL_DIR_MISMATCH: receipt={rec_dir} ({tr.get('tip_proj')}) vs snapshot={snap_dir} ({vm.get('fair_tot')})")
        elif tr.get("tip_proj") is not None and abs(float(tr["tip_proj"]) - float(vm["fair_tot"])) > 0.35:
            notes.append(f"TOTAL_PROJ_DRIFT: receipt={tr.get('tip_proj')} vs snapshot={vm.get('fair_tot')}")
        rec_twp = _f(tr.get("tip_win_pct"), None)
        snap_twp = (_f(vm.get("tot_win_prob"), None) * 100.0) if vm.get("tot_win_prob") is not None else None
        if rec_twp is not None and snap_twp is not None and abs(rec_twp - snap_twp) > 3.5:
            notes.append(f"TOTAL_PROB_DRIFT: receipt={rec_twp:.1f}% vs snapshot={snap_twp:.1f}%")

    entry["snapshot_parity_status"] = "SNAPSHOT_DRIFT_FLAG" if notes else "VERIFIED"
    entry["snapshot_parity_notes"] = notes


def _reconcile_active_game_parity(g, prefer_prop_total=False):
    """Enforces single-source 1:1 consistency between the authoritative sport engine
    (NFL nfl_core_engine / NCAA ncaa_core_engine), props_board, team_telemetry, and why_bullets
    WITHOUT ever overwriting an authoritative sport-engine fair line with a stale fallback.

    Forensic Verification Rule (Phase 2):
      - For NCAA games, cross-checks vm.fair_tot vs props_board[total].projected_mean_mu using
        ncaa_breakdown.low_tot_comp_mult, vm.tot_win_prob (Platt k=0.101205, lam=0.56), and
        ncaa_breakdown.tot_conv_tier so the true ncaa_core_engine.py v1.3.1 total is preserved.
      - For NFL games, nfl_core_engine.py fair_tot is authoritative unless prefer_prop_total=True
        after a weather-only refresh.
      - Synchronizes BOWL_DOG_GUARD / NY6_CFP_GUARD / W17_18_REST_GUARD bidirectionally so
        v250_model and props_board never split-brain (e.g. ECU @ SCAR).
    """
    if not isinstance(g, dict):
        return
    vm = g.get("v250_model")
    props = g.get("props_board")
    if not isinstance(vm, dict) or not isinstance(props, list):
        return
    hc = str(g.get("home_team") or "")
    ac = str(g.get("away_team") or "")
    lg = str(g.get("league") or "NFL").upper()
    lg_eng = get_dedicated_engine(lg)
    tot_lam = _f(vm.get("tot_platt_lambda"), 0.532 if lg == "NFL" else 0.56)

    # 1. Authoritative Sport-Engine Total Resolution
    tot_p = next((p for p in props if isinstance(p, dict) and p.get("market_type") == "total"), None)
    if tot_p and tot_p.get("base_line") is not None:
        p_vt = round(float(tot_p["base_line"]), 1)
        vm_ft_raw = vm.get("fair_tot")
        p_ft_raw = tot_p.get("projected_mean_mu")

        if prefer_prop_total and p_ft_raw is not None:
            canon_ft = round(float(p_ft_raw), 1)
        elif vm_ft_raw is not None and p_ft_raw is not None and abs(float(vm_ft_raw) - float(p_ft_raw)) >= 0.05:
            # Forensic disambiguation: check which total mathematically matches the sport engine's
            # own tot_win_prob and (for NCAA) low_tot_comp_mult = clamp(fair_tot / lg_tot, 0.82, 1.00)
            v_cand = round(float(vm_ft_raw), 1)
            p_cand = round(float(p_ft_raw), 1)
            score_v = 0.0
            score_p = 0.0
            if vm.get("tot_win_prob") is not None:
                obs_wp = float(vm["tot_win_prob"])
                wp_v = max(0.50, _calc_platt_prob(abs(v_cand - p_vt), lg_eng.total_logistic_k, tot_lam))
                wp_p = max(0.50, _calc_platt_prob(abs(p_cand - p_vt), lg_eng.total_logistic_k, tot_lam))
                if abs(wp_p - obs_wp) + 1e-4 < abs(wp_v - obs_wp):
                    score_p += 2.0
                elif abs(wp_v - obs_wp) + 1e-4 < abs(wp_p - obs_wp):
                    score_v += 2.0
            if lg == "NCAA":
                nbd = vm.get("ncaa_breakdown") or {}
                ltc = nbd.get("low_tot_comp_mult")
                lg_t = _f(vm.get("lg_tot"), 52.0)
                if ltc is not None and lg_t > 38.0:
                    ltc_v = round(max(0.82, min(1.00, v_cand / lg_t)), 4) if v_cand < lg_t else 1.0
                    ltc_p = round(max(0.82, min(1.00, p_cand / lg_t)), 4) if p_cand < lg_t else 1.0
                    if abs(ltc_p - float(ltc)) + 1e-4 < abs(ltc_v - float(ltc)):
                        score_p += 3.0
                    elif abs(ltc_v - float(ltc)) + 1e-4 < abs(ltc_p - float(ltc)):
                        score_v += 3.0
                conv_t = str(nbd.get("tot_conv_tier") or vm.get("tot_conv_tier") or "").upper()
                if "UNDER" in conv_t:
                    if p_cand < p_vt:
                        score_p += 2.0
                    if v_cand < p_vt:
                        score_v += 2.0
            canon_ft = p_cand if score_p > score_v else v_cand
        elif vm_ft_raw is not None:
            canon_ft = round(float(vm_ft_raw), 1)
        elif p_ft_raw is not None:
            canon_ft = round(float(p_ft_raw), 1)
        else:
            canon_ft = p_vt

        canon_dir = "U" if canon_ft < p_vt else "O"
        tot_gap = round(abs(canon_ft - p_vt), 2)
        needs_sync = (
            vm_ft_raw is None
            or p_ft_raw is None
            or abs(float(vm_ft_raw) - canon_ft) >= 0.05
            or abs(float(p_ft_raw) - canon_ft) >= 0.05
            or str(vm.get("tot_dir") or "").upper() != canon_dir
            or str(tot_p.get("direction") or "").upper() != canon_dir
            or str(tot_p.get("tip_direction") or "").upper() != canon_dir
            or f"({canon_dir} " not in str(tot_p.get("player") or "")
        )

        vm["fair_tot"] = canon_ft
        vm["vegas_tot"] = p_vt
        vm["tot_dir"] = canon_dir
        vm["tot_pick"] = f"{canon_dir} {p_vt}"
        ht_g = (g.get("team_telemetry") or {}).get("home")
        if isinstance(ht_g, dict):
            ht_g["v250_fair_total"] = canon_ft

        tot_p["projected_mean_mu"] = canon_ft
        tot_p["direction"] = canon_dir
        tot_p["tip_direction"] = canon_dir
        tot_p["player"] = f"{ac}@{hc} Total ({canon_dir} {p_vt}) ({ac} @ {hc})"

        bd_ft = tot_p.get("balls_deep_proj")
        if bd_ft is None or (canon_dir == "U" and float(bd_ft) >= p_vt) or (canon_dir == "O" and float(bd_ft) <= p_vt):
            tot_p["balls_deep_proj"] = canon_ft
        tot_p["key_alt_dir"] = canon_dir

        if needs_sync:
            active_tot_odds = int(
                (tot_p.get("base_odds_under") if canon_dir == "U" else tot_p.get("base_odds_over"))
                or tot_p.get("base_odds_over")
                or -110
            )
            p_raw = max(0.50, lg_eng.total_win_prob(tot_gap))
            p_cal = max(0.50, _calc_platt_prob(tot_gap, lg_eng.total_logistic_k, tot_lam))
            is_elevated = bool(
                vm.get("tot_is_apex_stack") or vm.get("tot_is_gold_mine") or vm.get("tot_is_diamond")
                or tot_p.get("is_apex_stack") or tot_p.get("is_gold_mine") or tot_p.get("is_diamond")
            )
            if not is_elevated:
                tot_p["model_win_prob_raw"] = round(p_raw, 4)
                tot_p["model_win_prob"] = round(p_cal, 4)
                tot_p["ev_pct"] = calc_ev_pct(p_cal, active_tot_odds)
                vm["tot_win_prob_raw"] = round(p_raw, 4)
                vm["tot_win_prob"] = round(p_cal, 4)
                vm["tot_ev_pct"] = tot_p["ev_pct"]
                bd_gap = abs(float(tot_p["balls_deep_proj"]) - p_vt)
                p_bd_cal = p_cal if abs(bd_gap - tot_gap) < 1e-4 else max(0.50, _calc_platt_prob(bd_gap, lg_eng.total_logistic_k, tot_lam))
                tot_p["balls_deep_win_prob"] = round(p_bd_cal, 4)
                tot_p["balls_deep_ev_pct"] = calc_ev_pct(p_bd_cal, active_tot_odds)
            else:
                p_keep = round(max(p_cal, float(vm.get("tot_win_prob", tot_p.get("model_win_prob", p_cal)))), 4)
                ev_keep = calc_ev_pct(p_keep, active_tot_odds)
                tot_p["model_win_prob"] = p_keep
                tot_p["ev_pct"] = ev_keep
                vm["tot_win_prob"] = p_keep
                vm["tot_ev_pct"] = ev_keep

            if vm.get("tot_divergence_quarantined") or tot_p.get("divergence_quarantined"):
                vm["tot_tier"] = "DIVERGENCE"
                tot_p["tier_badge"] = "DIVERGENCE"
            elif vm.get("tot_tier"):
                tot_p["tier_badge"] = str(vm["tot_tier"])

            wb = g.get("why_bullets")
            if isinstance(wb, dict) and isinstance(wb.get("total"), dict):
                w_tot = wb["total"]
                dir_word = "Under" if canon_dir == "U" else "Over"
                opp_word = "Over" if canon_dir == "U" else "Under"
                hl = str(w_tot.get("headline") or "")
                if opp_word in hl:
                    w_tot["headline"] = hl.replace(opp_word, dir_word)
                for _b in (w_tot.get("bullets") or []):
                    if isinstance(_b, dict) and "fair total sits at" in str(_b.get("text") or ""):
                        _b["text"] = re.sub(r"fair total sits at\s+[\d.]+", f"fair total sits at {canon_ft:.1f}", str(_b["text"]))

    # 2. Spread guardrail parity: synchronize BOWL_DOG_GUARD / NY6_CFP_GUARD / W17_18_REST_GUARD bidirectionally
    sp_props = [p for p in props if isinstance(p, dict) and p.get("market_type") == "spread"]
    if sp_props:
        best_sp = max(
            sp_props,
            key=lambda x: (1 if float(x.get("model_win_prob", 0.0)) >= 0.50 else 0, float(x.get("model_win_prob", 0.0)), float(x.get("ev_pct", -100.0)))
        )
        ct_sp = str(best_sp.get("conv_tier") or "").upper()
        vm_ct = str(vm.get("sp_conv_tier") or "").upper()
        guard_triggered = (
            ct_sp in ("BOWL_DOG_GUARD", "NY6_CFP_GUARD", "W17_18_REST_GUARD")
            or vm_ct in ("BOWL_DOG_GUARD", "NY6_CFP_GUARD", "W17_18_REST_GUARD")
            or bool(vm.get("bowl_dog_guard") or vm.get("ny6_cfp_guard") or vm.get("w17_18_rest_guard"))
        )
        if guard_triggered:
            eff_guard = ct_sp if ct_sp in ("BOWL_DOG_GUARD", "NY6_CFP_GUARD", "W17_18_REST_GUARD") else (
                vm_ct if vm_ct in ("BOWL_DOG_GUARD", "NY6_CFP_GUARD", "W17_18_REST_GUARD") else (
                    "BOWL_DOG_GUARD" if vm.get("bowl_dog_guard") else ("NY6_CFP_GUARD" if vm.get("ny6_cfp_guard") else "W17_18_REST_GUARD")
                )
            )
            eff_lbl = best_sp.get("conv_label") or vm.get("sp_conv_label") or f"[GUARD] {eff_guard}"
            vm.setdefault("sp_pre_guard_tier", vm.get("sp_tier", ""))
            vm.setdefault("sp_pre_guard_conv_tier", vm.get("sp_conv_tier", ""))
            if eff_guard == "BOWL_DOG_GUARD":
                vm["bowl_dog_guard"] = True
            elif eff_guard == "NY6_CFP_GUARD":
                vm["ny6_cfp_guard"] = True
            elif eff_guard == "W17_18_REST_GUARD":
                vm["w17_18_rest_guard"] = True
            vm["sp_tier"] = "TOO_CLOSE"
            vm["sp_is_diamond"] = False
            vm["sp_is_gold_mine"] = False
            vm["sp_is_apex_stack"] = False
            vm["sp_conv_tier"] = eff_guard
            vm["sp_conv_label"] = eff_lbl
            best_sp["tier_badge"] = "TOO_CLOSE"
            best_sp["is_diamond"] = False
            best_sp["is_gold_mine"] = False
            best_sp["is_apex_stack"] = False
            best_sp["conv_tier"] = eff_guard
            best_sp["conv_label"] = eff_lbl


def _build_pre_kick_snapshot(g, locked_at_iso):
    """Freezes a compact (~0.7 KB) pre-kickoff snapshot of raw weather, travel, EPA, injury,
    and market inputs so clicking any completed Ledger receipt replays all 13 modules live."""
    props = g.get("props_board") or []
    home_code = g.get("home_team", "")
    away_code = g.get("away_team", "")
    vegas_home_sp = None
    vegas_tot = None
    home_ml = None
    away_ml = None
    for p in props:
        mt = p.get("market_type")
        if mt == "spread":
            if str(p.get("player", "")).startswith(f"{home_code} "):
                vegas_home_sp = p.get("base_line")
            elif str(p.get("player", "")).startswith(f"{away_code} ") and vegas_home_sp is None:
                vegas_home_sp = -float(p.get("base_line", 0.0))
        elif mt == "total" and vegas_tot is None:
            vegas_tot = p.get("base_line")
        elif mt == "moneyline":
            if p.get("is_away_player"):
                away_ml = p.get("base_odds_over")
            else:
                home_ml = p.get("base_odds_over")

    def _compact_tel(t):
        if not isinstance(t, dict):
            return {}
        keep = (
            "net_epa_per_play", "off_epa_per_play", "def_epa_per_play",
            "adj_off_ppg", "adj_def_ppg", "pace_pg", "weather_total_drag",
            "v250_fair_home_spread", "v250_fair_total", "rating_100", "power_pts",
            "o_sr", "d_sr", "qb_100", "qb_rank", "qb_pool_size", "qb_starter",
            "qb_int_rate", "qb_sack_rate", "h1_to_epa", "h2_to_epa", "m12_full_to_epa",
            "closer_100", "def_havoc_rate", "havoc_ratio",
            "qb_replacement_delta", "turnover_reg_delta", "closing_rank_pct",
            "active_win_streak", "opp_rz_dvoa", "lt_or_rb_pass_pro_out",
            "is_third_string_qb", "injuries_summary", "hc_changed", "coach_roster_verified",
            "portal_optout_note", "portal_optout_pts", "portal_optout_players", "kicker_starter", "kicker_p3", "kicker_delta_pts", "kicker_note", "backup_kicker_alert", "st_epa_pg", "txn_alert", "txn_notes", "epa_rank", "poll_rank",
            "forensic_lineup", "rotowire_wire", "fbs_tier", "fbs_tier_label", "is_fcs", "epa_scaled_62", "telemetry_source",
            "pass_rate", "rush_rate", "off_rank", "def_rank", "def_pass_rank", "def_rush_rank", "def_pool_size",
            "ol_rank", "def_dl_rank", "off_rush_rank", "def_lb_rank", "off_pass_rank", "def_sec_rank",
            "o_wrout", "o_midte", "o_rbchk", "o_rush", "d_pres", "line_yds_net", "stuff_rate_net", "rush_epa_net",
            "d_wrout", "d_midte", "d_rbchk", "d_rush", "d_stf", "d_pres_z", "def_pass_epa", "def_rush_epa"
        )
        out_t = {k: t[k] for k in keep if k in t and t[k] is not None}
        if t.get("davinci_players"):
            out_t["davinci_players"] = dv_cal.compact_davinci_players_for_snapshot(t["davinci_players"], "football") if HAS_DV_CAL else list(t["davinci_players"])[:6]
        return out_t

    _lk_stat, _lk_dmin = _classify_fb_lock_integrity(g.get("commence_time"), locked_at_iso, True)
    return {
        "locked_at_utc": locked_at_iso,
        "lock_integrity": _lk_stat,
        "lock_delta_min": _lk_dmin,
        "kickoff_local_hour": g.get("kickoff_local_hour", 13),
        "hfa_base": g.get("hfa_base", PI_OVER_PHI_HFA),
        "expected_plays": g.get("expected_plays", 126),
        "vegas_home_spread": vegas_home_sp,
        "vegas_total_line": vegas_tot,
        "opening_home_spread": g.get("opening_home_spread"),
        "opening_total": g.get("opening_total"),
        "home_ml_odds": home_ml,
        "away_ml_odds": away_ml,
        "spread_divergence_pts": g.get("spread_divergence_pts"),
        "divergence_alert": bool(g.get("divergence_alert", False)),
        "v250_model": json.loads(json.dumps(g.get("v250_model"))) if isinstance(g.get("v250_model"), dict) else g.get("v250_model"),
        "environmental_payload": dict(g.get("environmental_payload") or {}),
        "circadian_payload": dict(g.get("circadian_payload") or {}),
        "team_telemetry": {
            "home": _compact_tel((g.get("team_telemetry") or {}).get("home")),
            "away": _compact_tel((g.get("team_telemetry") or {}).get("away"))
        }
    }

def update_and_grade_ledger(ledger, games_slate, espn_scores, now_utc, porkys_by_gid=None, old_games=None, weekly_6pack_lock=None):
    entries = scrub_live_poisoned_entries(deduplicate_ledger_entries(ledger.get("entries", {})), now_utc)
    porkys_by_gid = porkys_by_gid or {}
    locked_6pack_by_key = {}
    locked_6pack_by_pair = {}
    if isinstance(weekly_6pack_lock, dict) and weekly_6pack_lock.get("is_locked"):
        for _lkp in (weekly_6pack_lock.get("picks") or []):
            if not isinstance(_lkp, dict):
                continue
            if str(_lkp.get("locked_tier_badge") or "").upper() != "SMASH":
                continue
            _lk_gid = str(_lkp.get("game_id") or "").strip()
            _lk_mkt = str(_lkp.get("market_type") or "").strip().lower()
            if _lk_gid and _lk_mkt in ("spread", "total"):
                locked_6pack_by_key[(_lk_gid, _lk_mkt)] = _lkp
                _lk_lg = str(_lkp.get("league") or ("NCAA" if _lk_gid.startswith("NCAA_") else "NFL")).upper()
                _m_parts = [p.strip() for p in str(_lkp.get("matchup") or "").split("@")]
                if len(_m_parts) == 2 and _m_parts[0] and _m_parts[1]:
                    _lk_pair = (_lk_lg, tuple(sorted((_norm_fb_code(_m_parts[0]), _norm_fb_code(_m_parts[1])))), _lk_mkt)
                    locked_6pack_by_pair[_lk_pair] = _lkp

    def _lookup_locked_6pack(gid_q, lg_q, away_q, home_q, mkt_q, comm_q=""):
        hit = locked_6pack_by_key.get((gid_q, mkt_q))
        if hit:
            return hit
        pk = (str(lg_q or "NFL").upper(), tuple(sorted((_norm_fb_code(away_q), _norm_fb_code(home_q)))), mkt_q)
        cand = locked_6pack_by_pair.get(pk)
        if not cand:
            return None
        c_dt = _parse_iso_dt_utc(comm_q)
        l_dt = _parse_iso_dt_utc(cand.get("commence_time", ""))
        if c_dt and l_dt and abs((c_dt - l_dt).total_seconds()) > 48 * 3600:
            return None
        return cand
    game_lookup_by_gid = {}
    for og in (old_games or []):
        if isinstance(og, dict) and og.get("game_id"):
            game_lookup_by_gid[og["game_id"]] = og
    for ng in (games_slate or []):
        if isinstance(ng, dict) and ng.get("game_id"):
            game_lookup_by_gid[ng["game_id"]] = ng

    for g in games_slate:
        gid = g["game_id"]
        commence_str = g.get("commence_time", "")
        is_past_kickoff = bool(g.get("is_card_locked", False))
        if commence_str:
            try:
                dt_kick = datetime.strptime(commence_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                if _is_inside_kick_lock_window(dt_kick, now_utc):
                    is_past_kickoff = True
            except Exception:
                pass

        spread_props = [p for p in g.get("props_board", []) if p.get("market_type") == "spread"]
        total_props = [p for p in g.get("props_board", []) if p.get("market_type") == "total"]
        ml_props = [p for p in g.get("props_board", []) if p.get("market_type") == "moneyline"]
        if not spread_props:
            continue

        # v250.2 MODEL-SIDE-FIRST SPREAD LOCK: Always pick the model's >50% side (never flip onto a 49.5% side due to -104 vs -116 vig!)
        best_spread = max(
            spread_props,
            key=lambda x: (1 if float(x.get("model_win_prob", 0.0)) >= 0.50 else 0, float(x.get("model_win_prob", 0.0)), float(x.get("ev_pct", -100.0)))
        )
        best_total = total_props[0] if total_props else None

        # v254.1 IMMUTABLE THURSDAY 6-PACK LOCK GUARD:
        # If this game's spread/total was frozen as a Thursday SMASH 6-Pack pick, NEVER let a late injury
        # wire or line move silently flip the team or degrade the locked SMASH receipt into a TEASE in the Vault!
        _lk_sp = _lookup_locked_6pack(gid, g.get("league", "NFL"), g.get("away_team", ""), g.get("home_team", ""), "spread", commence_str)
        if _lk_sp:
            _lk_sp_tm = _norm_fb_code(_lk_sp.get("pick_team", ""))
            _live_sp_side_tm = _norm_fb_code(g["home_team"] if best_spread["player"].startswith(f"{g['home_team']} ") else g["away_team"])
            _lk_prop = next((p for p in spread_props if _norm_fb_code(g["home_team"] if p["player"].startswith(f"{g['home_team']} ") else g["away_team"]) == _lk_sp_tm), None)
            _base_sp = dict(_lk_prop) if _lk_prop else dict(best_spread)
            _lk_line = float(_lk_sp.get("locked_line", _base_sp.get("base_line", 0.0)))
            _lk_odds = int(_lk_sp.get("locked_odds", _base_sp.get("base_odds_over", -110)) or -110)
            _lk_proj = float(_lk_sp.get("locked_proj", _base_sp.get("projected_mean_mu", _lk_line)))
            _lk_wp = max(0.50, min(0.99, float(_lk_sp.get("locked_win_pct", _base_sp.get("model_win_prob", 0.5) * 100.0)) / 100.0))
            _lk_ev = float(_lk_sp.get("locked_ev_pct", _base_sp.get("ev_pct", 0.0)))
            _sp_flipped = (_live_sp_side_tm != _lk_sp_tm) or bool(_base_sp.get("late_side_flip", False))
            _live_close_ln = float(_base_sp.get("base_line", _lk_line))
            _live_close_proj = float(_base_sp.get("projected_mean_mu", _lk_proj))
            _live_close_tier = str(_base_sp.get("tier_badge", ""))
            _lk_opp = g["away_team"] if _lk_sp_tm == _norm_fb_code(g["home_team"]) else g["home_team"]
            _lk_pfx = "vs" if _lk_sp_tm == _norm_fb_code(g["home_team"]) else "@"
            _lk_ka = get_dedicated_engine(g.get("league", "NFL")).key_alt(_lk_line, _lk_proj, _lk_odds)
            _base_sp.update({
                "player": _lk_sp.get("pick_label") or f"{_lk_sp_tm} Spread ({'+' if _lk_line > 0 else ''}{_lk_line}) ({_lk_sp_tm} {_lk_pfx} {_lk_opp})",
                "base_line": _lk_line,
                "base_odds_over": _lk_odds,
                "projected_mean_mu": _lk_proj,
                "model_win_prob": round(_lk_wp, 4),
                "ev_pct": _lk_ev,
                "tier_badge": "SMASH",
                "flagship_slot": _lk_sp.get("slot", ""),
                "key_alt_line": _lk_ka["alt_line"],
                "key_alt_odds": _lk_ka["alt_odds"],
                "key_alt_label": _lk_ka["alt_str"],
                "key_alt_mer": _lk_ka["mer"],
                "key_alt_win_pct": _lk_ka["alt_win_pct"],
                "key_alt_ev_pct": _lk_ka["alt_ev_pct"],
                "late_side_flip": _sp_flipped,
                "live_closing_line": _live_close_ln,
                "live_closing_proj": _live_close_proj,
                "live_closing_tier": _live_close_tier,
            })
            if _sp_flipped or float(_base_sp.get("balls_deep_proj", _lk_proj)) > _lk_line:
                _base_sp["balls_deep_proj"] = _lk_proj
                _base_sp["balls_deep_win_prob"] = round(_lk_wp, 4)
                _base_sp["balls_deep_ev_pct"] = _lk_ev
            best_spread = _base_sp

        _lk_tot = _lookup_locked_6pack(gid, g.get("league", "NFL"), g.get("away_team", ""), g.get("home_team", ""), "total", commence_str)
        if _lk_tot and best_total:
            _bt = dict(best_total)
            _lkt_line = float(_lk_tot.get("locked_line", _bt.get("base_line", 45.0)))
            _lkt_odds = int(_lk_tot.get("locked_odds", _bt.get("base_odds_over", -110)) or -110)
            _lkt_proj = float(_lk_tot.get("locked_proj", _bt.get("projected_mean_mu", _lkt_line)))
            _lkt_wp = max(0.50, min(0.99, float(_lk_tot.get("locked_win_pct", _bt.get("model_win_prob", 0.5) * 100.0)) / 100.0))
            _lkt_ev = float(_lk_tot.get("locked_ev_pct", _bt.get("ev_pct", 0.0)))
            _lkt_dir = "U" if _lkt_proj < _lkt_line else "O"
            _live_t_dir = "U" if float(_bt.get("projected_mean_mu", _lkt_proj)) < float(_bt.get("base_line", _lkt_line)) else "O"
            _tot_flipped = (_live_t_dir != _lkt_dir) or bool(_bt.get("late_side_flip", False))
            _bt.update({
                "player": _lk_tot.get("pick_label") or f"{g['away_team']}@{g['home_team']} Total ({_lkt_dir} {_lkt_line}) ({g['away_team']} @ {g['home_team']})",
                "base_line": _lkt_line,
                "base_odds_over": _lkt_odds,
                "projected_mean_mu": _lkt_proj,
                "model_win_prob": round(_lkt_wp, 4),
                "ev_pct": _lkt_ev,
                "tier_badge": "SMASH",
                "flagship_slot": _lk_tot.get("slot", ""),
                "late_side_flip": _tot_flipped,
                "live_closing_line": float(_bt.get("base_line", _lkt_line)),
                "live_closing_proj": float(_bt.get("projected_mean_mu", _lkt_proj)),
                "live_closing_tier": str(_bt.get("tier_badge", "")),
            })
            if _tot_flipped:
                _bt["balls_deep_proj"] = _lkt_proj
                _bt["balls_deep_win_prob"] = round(_lkt_wp, 4)
                _bt["balls_deep_ev_pct"] = _lkt_ev
                _bt["key_alt_dir"] = _lkt_dir
            best_total = _bt
        # v250.2 NO-FLIP ML LOCK: Always lock the model's actual >50% outright winner!
        # Every >50% outright Vegas underdog (NFL & NCAA) is a Raw Dog (is_upset_pick=True); 58.7% gates underdog ML SMASH for both leagues.
        best_ml = max(ml_props, key=lambda x: float(x.get("model_win_prob", 0.0))) if ml_props else None

        # Reject live in-game garbage juice (e.g. +430 / -1000 during a 45-7 blowout) from poisoning pre-game ledger snapshots!
        has_live_garbage_odds = (
            abs(int(best_spread.get("base_odds_over", -110) or -110)) >= 220 or
            (best_total is not None and abs(int(best_total.get("base_odds_over", -110) or -110)) >= 220)
        )

        matched_gid, existing = _find_matching_ledger_entry(
            entries, g.get("league", "NFL"), g["away_team"], g["home_team"], commence_str, gid
        )
        store_gid = matched_gid or gid
        if not existing:
            # NEVER create a brand-new closing-line ledger entry after kickoff with in-game live odds!
            if is_past_kickoff or has_live_garbage_odds:
                continue
            existing = {
                "game_id": gid,
                "league": g.get("league", "NFL"),
                "matchup": f"{g['away_team']} @ {g['home_team']}",
                "home_team": g["home_team"],
                "away_team": g["away_team"],
                "home_full_name": g.get("home_full_name", ""),
                "away_full_name": g.get("away_full_name", ""),
                "commence_time": commence_str,
                "is_locked": False,
                "status": "PRE_GAME",
                "final_score": None,
                "spread_record": None,
                "total_record": None
            }
        else:
            same_orient_ex = (_norm_fb_code(existing.get("away_team", "")) == _norm_fb_code(g["away_team"]) and _norm_fb_code(existing.get("home_team", "")) == _norm_fb_code(g["home_team"]))
            if same_orient_ex:
                if not existing.get("home_full_name") and g.get("home_full_name"):
                    existing["home_full_name"] = g.get("home_full_name", "")
                if not existing.get("away_full_name") and g.get("away_full_name"):
                    existing["away_full_name"] = g.get("away_full_name", "")
            # Never touch an already-locked or FINAL entry (even if Odds API flipped home/away on a neutral bowl!)
            if existing.get("is_locked") or existing.get("status") == "FINAL":
                continue
            # If the game already kicked off, lock the existing pre-game snapshot WITHOUT overwriting its closing odds!
            if is_past_kickoff or has_live_garbage_odds:
                existing["is_locked"] = True
                if existing.get("status") == "PRE_GAME":
                    existing["status"] = "IN_PLAY"
                if same_orient_ex and not existing.get("pre_kick_snapshot"):
                    existing["pre_kick_snapshot"] = _build_pre_kick_snapshot(g, g.get("locked_at_utc") or now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"))
                entries[store_gid] = existing
                continue
            # If still unlocked PRE_GAME and neutral-site orientation flipped, migrate cleanly under the new gid
            if matched_gid and matched_gid != gid:
                del entries[matched_gid]
                store_gid = gid
                existing["game_id"] = gid
                existing["matchup"] = f"{g['away_team']} @ {g['home_team']}"
                existing["home_team"] = g["home_team"]
                existing["away_team"] = g["away_team"]
                existing["home_full_name"] = g.get("home_full_name", "")
                existing["away_full_name"] = g.get("away_full_name", "")

        if not existing.get("is_locked", False):
            _prev_sr_fb = existing.get("spread_record") if isinstance(existing.get("spread_record"), dict) else {}
            _prev_tr_fb = existing.get("total_record") if isinstance(existing.get("total_record"), dict) else {}
            _sp_pick_tm = g["home_team"] if best_spread["player"].startswith(f"{g['home_team']} ") else g["away_team"]
            _sp_is_home = (_norm_fb_code(_sp_pick_tm) == _norm_fb_code(g["home_team"]))
            _open_h_sp = g.get("opening_home_spread")
            _sp_open_pick = round(float(_open_h_sp) if _sp_is_home else -float(_open_h_sp), 2) if _open_h_sp is not None else None
            _same_sp_side_fb = bool(_prev_sr_fb and _norm_fb_code(_prev_sr_fb.get("pick_team", "")) == _norm_fb_code(_sp_pick_tm))
            _sp_posted_ln = (
                _prev_sr_fb.get("posted_line") if (_same_sp_side_fb and _prev_sr_fb.get("posted_line") is not None)
                else (_prev_sr_fb.get("vegas_closing_line") if (_same_sp_side_fb and _prev_sr_fb.get("vegas_closing_line") is not None)
                      else (_sp_open_pick if _sp_open_pick is not None else float(best_spread["base_line"])))
            )
            _sp_cur_close = best_spread.get("live_closing_line") if best_spread.get("live_closing_line") is not None else float(best_spread["base_line"])
            _sp_steam_pick = calc_fb_spread_clv(_sp_open_pick, float(best_spread["base_line"])) if _sp_open_pick is not None else None

            existing["commence_time"] = commence_str
            existing["is_locked"] = is_past_kickoff
            existing["status"] = "IN_PLAY" if is_past_kickoff else "PRE_GAME"
            existing["spread_record"] = {
                "pick_label": best_spread["player"],
                "pick_team": _sp_pick_tm,
                "vegas_closing_line": best_spread["base_line"],
                "open_line": _sp_open_pick,
                "posted_line": round(float(_sp_posted_ln), 2) if _sp_posted_ln is not None else None,
                "steam_pts": _sp_steam_pick,
                "closing_line": round(float(_sp_cur_close), 2) if is_past_kickoff else None,
                "clv_pts": calc_fb_spread_clv(_sp_posted_ln, _sp_cur_close) if is_past_kickoff else None,
                "odds": best_spread["base_odds_over"],
                "tip_proj": best_spread["projected_mean_mu"],
                "tip_win_pct": round(best_spread["model_win_prob"] * 100, 2),
                "tip_ev_pct": best_spread.get("ev_pct", 0.0),
                "balls_deep_proj": best_spread.get("balls_deep_proj", best_spread["projected_mean_mu"]),
                "balls_deep_win_pct": round(best_spread.get("balls_deep_win_prob", best_spread["model_win_prob"]) * 100, 2),
                "balls_deep_ev_pct": best_spread.get("balls_deep_ev_pct", best_spread.get("ev_pct", 0.0)),
                "key_alt_line": best_spread.get("key_alt_line"),
                "key_alt_odds": best_spread.get("key_alt_odds", -150),
                "key_alt_label": best_spread.get("key_alt_label", ""),
                "key_alt_mer": best_spread.get("key_alt_mer", 1.0),
                "key_alt_win_pct": best_spread.get("key_alt_win_pct", 70.0),
                "key_alt_ev_pct": best_spread.get("key_alt_ev_pct", 0.0),
                "bd_alt_label": best_spread.get("bd_alt_label", ""),
                "bd_alt_ev_pct": best_spread.get("bd_alt_ev_pct", 0.0),
                "tier_badge": best_spread.get("tier_badge", "PASS"),
                "is_diamond": bool(best_spread.get("is_diamond", False)),
                "conv_tier": best_spread.get("conv_tier", ""),
                "conv_label": best_spread.get("conv_label", ""),
                "flagship_slot": "" if (best_spread.get("tier_badge") != "SMASH" or best_spread.get("divergence_quarantined") or best_spread.get("conv_tier") in ("BOWL_DOG_GUARD", "NY6_CFP_GUARD")) else best_spread.get("flagship_slot", ""),
                "late_side_flip": bool(best_spread.get("late_side_flip", False)),
                "live_closing_line": best_spread.get("live_closing_line"),
                "result_tip": "PENDING",
                "result_balls_deep": "PENDING",
                "result_key_alt": "PENDING"
            }
            _live_v_ev = ((g.get("v250_model") or {}).get("engine_version") or "").strip()
            existing["engine_version"] = _live_v_ev or ("v253.6_nfl_bread_butter_breaking_wire_cleared" if g.get("league") == "NFL" else "v1.3.1_ncaa_l4form_pace_comp_fibpi_optout_z7guard")
            if best_total:
                _t_dir_cur = "U" if best_total["projected_mean_mu"] < best_total["base_line"] else "O"
                _t_open = round(float(g["opening_total"]), 2) if g.get("opening_total") is not None else None
                _same_tot_dir_fb = bool(_prev_tr_fb and str(_prev_tr_fb.get("tip_direction") or _prev_tr_fb.get("direction") or "").upper()[:1] == _t_dir_cur)
                _t_posted = (
                    _prev_tr_fb.get("posted_line") if (_same_tot_dir_fb and _prev_tr_fb.get("posted_line") is not None)
                    else (_prev_tr_fb.get("vegas_closing_line") if (_same_tot_dir_fb and _prev_tr_fb.get("vegas_closing_line") is not None)
                          else (_t_open if _t_open is not None else float(best_total["base_line"])))
                )
                _t_cur_close = best_total.get("live_closing_line") if best_total.get("live_closing_line") is not None else float(best_total["base_line"])
                _t_steam_pick = calc_fb_total_clv(_t_dir_cur, _t_open, float(best_total["base_line"])) if _t_open is not None else None
                existing["total_record"] = {
                    "pick_label": best_total["player"],
                    "vegas_closing_line": best_total["base_line"],
                    "open_line": _t_open,
                    "posted_line": round(float(_t_posted), 2) if _t_posted is not None else None,
                    "steam_pts": _t_steam_pick,
                    "closing_line": round(float(_t_cur_close), 2) if is_past_kickoff else None,
                    "clv_pts": calc_fb_total_clv(_t_dir_cur, _t_posted, _t_cur_close) if is_past_kickoff else None,
                    "odds": best_total["base_odds_over"],
                    "tip_proj": best_total["projected_mean_mu"],
                    "tip_direction": _t_dir_cur,
                    "direction": _t_dir_cur,
                    "tip_win_pct": round(best_total["model_win_prob"] * 100, 2),
                    "tip_ev_pct": best_total.get("ev_pct", 0.0),
                    "balls_deep_proj": best_total.get("balls_deep_proj", best_total["projected_mean_mu"]),
                    "balls_deep_direction": best_total.get("key_alt_dir") or ("U" if best_total.get("balls_deep_proj", best_total["projected_mean_mu"]) < best_total["base_line"] else "O"),
                    "balls_deep_win_pct": round(best_total.get("balls_deep_win_prob", best_total["model_win_prob"]) * 100, 2),
                    "balls_deep_ev_pct": best_total.get("balls_deep_ev_pct", best_total.get("ev_pct", 0.0)),
                    "total_regime": best_total.get("total_regime", "NEUTRAL_PASS"),
                    "safe_total_line": best_total.get("key_alt_line"),
                    "safe_total_dir": best_total.get("key_alt_dir", "O"),
                    "safe_total_odds": best_total.get("key_alt_odds", -175),
                    "safe_total_label": best_total.get("key_alt_label", ""),
                    "safe_total_win_pct": best_total.get("key_alt_win_pct", 72.0),
                    "safe_total_ev_pct": best_total.get("key_alt_ev_pct", 0.0),
                    "bd_alt_label": best_total.get("bd_alt_label", ""),
                    "bd_alt_ev_pct": best_total.get("bd_alt_ev_pct", 0.0),
                    "tier_badge": best_total.get("tier_badge", "PASS"),
                    "is_diamond": bool(best_total.get("is_diamond", False)),
                    "conv_tier": best_total.get("conv_tier", ""),
                    "conv_label": best_total.get("conv_label", ""),
                    "flagship_slot": "" if (best_total.get("tier_badge") != "SMASH" or best_total.get("divergence_quarantined")) else best_total.get("flagship_slot", ""),
                    "late_side_flip": bool(best_total.get("late_side_flip", False)),
                    "live_closing_line": best_total.get("live_closing_line"),
                    "result_tip": "PENDING",
                    "result_balls_deep": "PENDING",
                    "result_safe_total": "PENDING"
                }
            if best_ml:
                ml_team = best_ml.get("team") or (g["home_team"] if not best_ml.get("is_away_player") else g["away_team"])
                existing["ml_record"] = {
                    "pick_label": best_ml["player"],
                    "pick_team": ml_team,
                    "ml_odds": int(best_ml.get("base_odds_over", -110)),
                    "is_underdog": bool(best_ml.get("is_underdog", False)),
                    "is_upset_pick": bool(best_ml.get("is_upset_pick", False)),
                    "tip_win_pct": round(float(best_ml.get("model_win_prob", 0.5)) * 100.0, 2),
                    "tip_ev_pct": float(best_ml.get("ev_pct", 0.0)),
                    "balls_deep_win_pct": round(float(best_ml.get("balls_deep_win_prob", best_ml.get("model_win_prob", 0.5))) * 100.0, 2),
                    "balls_deep_ev_pct": float(best_ml.get("balls_deep_ev_pct", best_ml.get("ev_pct", 0.0))),
                    "tier_badge": best_ml.get("tier_badge", "TOO_CLOSE"),
                    "is_diamond": bool(best_ml.get("is_diamond", False)),
                    "is_fav_anchor": bool(best_ml.get("is_fav_anchor", False)),
                    "is_rr_anchor": bool(best_ml.get("is_rr_anchor", best_ml.get("is_fav_anchor", False))),
                    "anchor_vehicles": list(best_ml.get("anchor_vehicles") or []),
                    "conv_tier": best_ml.get("conv_tier", ""),
                    "conv_label": best_ml.get("conv_label", ""),
                    "result_tip": "PENDING",
                    "result_balls_deep": "PENDING"
                }
            # ATOMIC SNAPSHOT LOCK (v254.3): Always build pre_kick_snapshot in the exact same lock pass as the receipts
            # so spread_record, total_record, ml_record, and pre_kick_snapshot.v250_model can NEVER drift apart!
            _snap_atomic = _build_pre_kick_snapshot(g, g.get("locked_at_utc") or now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"))
            if isinstance(_snap_atomic.get("v250_model"), dict):
                _svm = _snap_atomic["v250_model"]
                _sr_a = existing.get("spread_record")
                if isinstance(_sr_a, dict):
                    _sp_h_a = (_norm_fb_code(_sr_a.get("pick_team", "")) == _norm_fb_code(g["home_team"]))
                    _svm["pick_home"] = _sp_h_a
                    _svm["sp_tier"] = _sr_a.get("tier_badge", _svm.get("sp_tier"))
                    _svm["sp_win_prob"] = round(float(_sr_a.get("tip_win_pct", 50.0)) / 100.0, 4)
                    _svm["sp_ev_pct"] = float(_sr_a.get("tip_ev_pct", 0.0))
                    if _sr_a.get("late_side_flip"):
                        _svm.setdefault("live_closing_fair_home_sp", _svm.get("fair_home_sp"))
                        _svm["fair_home_sp"] = round(float(_sr_a["tip_proj"]) if _sp_h_a else -float(_sr_a["tip_proj"]), 2)
                _tr_a = existing.get("total_record")
                if isinstance(_tr_a, dict):
                    _svm["fair_tot"] = float(_tr_a["tip_proj"])
                    _svm["vegas_tot"] = float(_tr_a["vegas_closing_line"])
                    _svm["tot_dir"] = _tr_a.get("tip_direction", _svm.get("tot_dir"))
                    _svm["tot_pick"] = f"{_tr_a.get('tip_direction', 'O')} {_tr_a['vegas_closing_line']}"
                    _svm["tot_tier"] = _tr_a.get("tier_badge", _svm.get("tot_tier"))
                    _svm["tot_win_prob"] = round(float(_tr_a.get("tip_win_pct", 50.0)) / 100.0, 4)
                    _svm["tot_ev_pct"] = float(_tr_a.get("tip_ev_pct", 0.0))
            existing["pre_kick_snapshot"] = _snap_atomic
            if gid in porkys_by_gid:
                existing["porkys_record"] = porkys_by_gid[gid]
            elif "porkys_record" in existing:
                existing.pop("porkys_record", None)

        entries[store_gid] = existing

    # ONE-TIME v231_bd_enhance_only MIGRATION (NULL-PROOF):
    # Upgrades ALL pre-v222 entries (both games still in data.json AND older archived FINAL entries)
    # to clean ΔQB-only spreads, Key-Number Alt Buys, and Regime Safe Totals, then re-grades against actual scores!
    # ONE-TIME ZERO-LEAKAGE W14+ NFL v252.0 LEDGER RE-SYNC (re-evaluates W14+ NFL entries strictly walk-forward via max_week=wk-1; NCAAF untouched!)
    if HAS_NFL_CORE and hasattr(nfl_core, "evaluate_nfl_game") and hasattr(nfl_core, "evaluate_nfl_ml_side"):
        _v252_wk_states = {}
        _v252_migrated = 0
        _season_yr_led = now_utc.year if now_utc.month >= 8 else (now_utc.year - 1)
        _wk1_ref_led = datetime(_season_yr_led, 9, 2, tzinfo=timezone.utc)
        for _gid, _ent in entries.items():
            if not isinstance(_ent, dict) or _gid == "nfl_mnf_lac_bal_2026_w10":
                continue
            if str(_ent.get("league") or ("NCAA" if _gid.startswith("NCAA_") else "NFL")).upper() != "NFL":
                continue
            if str(_ent.get("engine_version") or "").startswith("v253."):
                continue
            _c_dt = _parse_iso_dt_utc(_ent.get("commence_time", ""))
            if not _c_dt:
                continue
            _e_wk = max(1, min(22, ((_c_dt - _wk1_ref_led).days // 7) + 1))
            if _e_wk < 14:
                continue
            try:
                _prev_wk = max(1, _e_wk - 1)
                if _prev_wk not in _v252_wk_states:
                    _v252_wk_states[_prev_wk] = nfl_core.build_live_nfl_state(_season_yr_led, max_week=_prev_wk)
                _wk_st = _v252_wk_states[_prev_wk]
                _ac = _norm_fb_code(_ent.get("away_team", ""))
                _hc = _norm_fb_code(_ent.get("home_team", ""))
                _snap = _ent.get("pre_kick_snapshot") or {}
                _sr = _ent.get("spread_record") or {}
                _tr = _ent.get("total_record") or {}
                _mr = _ent.get("ml_record") or {}

                _v_home_sp = _snap.get("vegas_home_spread")
                if _v_home_sp is None and _sr.get("vegas_closing_line") is not None:
                    _s_ln = _f(_sr.get("vegas_closing_line"), 0.0)
                    _v_home_sp = _s_ln if _norm_fb_code(_sr.get("pick_team", "")) == _hc else -_s_ln
                _v_tot = _snap.get("vegas_total_line")
                if _v_tot is None and _tr.get("vegas_closing_line") is not None:
                    _v_tot = _f(_tr.get("vegas_closing_line"), 44.5)
                if _v_home_sp is None or _v_tot is None:
                    continue

                _env_w = dict(_snap.get("environmental_payload") or {})
                if not _env_w:
                    _h_reg = _find_registry_meta_by_code(_hc, "NFL") or {}
                    _env_w = {"is_dome": bool(_h_reg.get("is_dome", False)), "temperature_f": 72.0 if _h_reg.get("is_dome") else 52.0, "wind_mph": 0.0 if _h_reg.get("is_dome") else 7.0}
                _h_tel_s = (_snap.get("team_telemetry") or {}).get("home") or {}
                _a_tel_s = (_snap.get("team_telemetry") or {}).get("away") or {}
                _h_qb_d = get_verified_qb_delta(_h_tel_s)
                _a_qb_d = get_verified_qb_delta(_a_tel_s)
                _circ_s = _snap.get("circadian_payload") or {}
                _is_neu = bool(_circ_s.get("neutral_site") or _env_w.get("neutral_site"))

                # Ensure upcoming_rest week matches _e_wk for exact regime routing (R3_STRETCH vs R4_PLAYOFFS)
                _wk_st.setdefault("upcoming_rest", {})[(_ac, _hc)] = {
                    "rest_diff": _i(_circ_s.get("rest_differential_days"), 0),
                    "week": _e_wk,
                    "game_type": "POST" if _e_wk >= 19 else "REG",
                    "short_week_flag": _i(_circ_s.get("short_week_flag"), 0),
                }
                _res = nfl_core.evaluate_nfl_game(
                    _wk_st, _ac, _hc, float(_v_home_sp), float(_v_tot), _env_w,
                    neutral=_is_neu, espn_home_qb_delta=_h_qb_d, espn_away_qb_delta=_a_qb_d
                )
                if not _res:
                    continue

                if isinstance(_snap, dict) and _snap:
                    _snap["v250_model"] = _res
                    _ent["pre_kick_snapshot"] = _snap

                _fh_sp = float(_res["fair_home_sp"])
                _f_tot = float(_res["fair_tot"])
                _pick_home = (float(_v_home_sp) - _fh_sp) >= 0.0
                _p_tm = _hc if _pick_home else _ac
                _o_tm = _ac if _pick_home else _hc
                _p_ln = round(float(_v_home_sp) if _pick_home else -float(_v_home_sp), 1)
                _p_fair = round(_fh_sp if _pick_home else -_fh_sp, 2)
                _sp_odds = _i(_sr.get("odds"), -110)
                if abs(_sp_odds) >= 220 or _sp_odds == 0:
                    _sp_odds = -110
                _sp_prob = float(_res["sp_win_prob"]) if _res.get("sp_win_prob") is not None else NFL_ENGINE.win_prob(_p_ln - _p_fair)
                _sp_ev = calc_ev_pct(_sp_prob, _sp_odds)
                _ka = NFL_ENGINE.key_alt(_p_ln, _p_fair, _sp_odds)
                _c_sp = math.floor(_p_ln - 3.0) + 0.5
                _sp_pfx = "vs" if _pick_home else "@"
                if isinstance(_ent.get("spread_record"), dict):
                    _ent["spread_record"].update({
                        "pick_label": f"{_p_tm} Spread ({'+' if _p_ln > 0 else ''}{_p_ln}) ({_p_tm} {_sp_pfx} {_o_tm})",
                        "pick_team": _p_tm,
                        "vegas_closing_line": _p_ln,
                        "odds": _sp_odds,
                        "tip_proj": _p_fair,
                        "tip_win_pct": round(_sp_prob * 100.0, 2),
                        "tip_ev_pct": _sp_ev,
                        "balls_deep_proj": _p_fair,
                        "balls_deep_win_pct": round(_sp_prob * 100.0, 2),
                        "balls_deep_ev_pct": _sp_ev,
                        "key_alt_line": _ka["alt_line"],
                        "key_alt_odds": _ka["alt_odds"],
                        "key_alt_label": _ka["alt_str"],
                        "key_alt_mer": _ka["mer"],
                        "key_alt_win_pct": _ka["alt_win_pct"],
                        "key_alt_ev_pct": _ka["alt_ev_pct"],
                        "bd_alt_label": f"Alt {'+' if _c_sp > 0 else ''}{_c_sp:.1f} (+145)",
                        "bd_alt_ev_pct": calc_ev_pct(NFL_ENGINE.win_prob(_c_sp - _p_fair), 145),
                        "tier_badge": _res["sp_tier"],
                        "is_diamond": bool(_res.get("sp_is_diamond")),
                        "conv_tier": _res.get("sp_conv_tier", ""),
                        "conv_label": _res.get("sp_conv_label", ""),
                        "divergence_quarantined": bool(_res.get("divergence_quarantined")),
                        "result_tip": "PENDING",
                        "result_balls_deep": "PENDING",
                        "result_key_alt": "PENDING",
                        "miss_by_pts": None,
                    })

                if isinstance(_ent.get("total_record"), dict):
                    _t_dir = "U" if _f_tot < float(_v_tot) else "O"
                    _t_odds = _i(_tr.get("odds"), -110)
                    if abs(_t_odds) >= 220 or _t_odds == 0:
                        _t_odds = -110
                    _t_prob = float(_res["tot_win_prob"])
                    _t_ev = calc_ev_pct(_t_prob, _t_odds)
                    _tz_s = _i(_circ_s.get("away_tz_shift"), 0)
                    _el_i = calc_ten_zone_elevation(_env_w, _f(_circ_s.get("away_elev_m"), 150.0), home_elev_m=_f(_circ_s.get("home_elev_m"), 150.0), is_neutral=_is_neu)
                    _rt = NFL_ENGINE.safe_total(float(_v_tot), _f_tot, _env_w, _tz_s, _el_i, bool(_h_qb_d <= -2.0 or _a_qb_d <= -2.0))
                    _c_tot = (math.floor(float(_v_tot) - 3.0) + 0.5) if _t_dir == "U" else (math.floor(float(_v_tot) + 3.0) + 0.5)
                    _c_t_edge = (_c_tot - _rt["balls_deep_total"]) if _t_dir == "U" else (_rt["balls_deep_total"] - _c_tot)
                    _ent["total_record"].update({
                        "pick_label": f"{_ac}@{_hc} Total ({_t_dir} {float(_v_tot)}) ({_ac} @ {_hc})",
                        "vegas_closing_line": float(_v_tot),
                        "odds": _t_odds,
                        "tip_proj": _f_tot,
                        "tip_direction": _t_dir,
                        "tip_win_pct": round(_t_prob * 100.0, 2),
                        "tip_ev_pct": _t_ev,
                        "balls_deep_proj": _rt["balls_deep_total"],
                        "balls_deep_direction": _t_dir,
                        "balls_deep_win_pct": round(max(0.50, NFL_ENGINE.total_win_prob(abs(_rt["balls_deep_total"] - float(_v_tot)))) * 100.0, 2),
                        "balls_deep_ev_pct": calc_ev_pct(max(0.50, NFL_ENGINE.total_win_prob(abs(_rt["balls_deep_total"] - float(_v_tot)))), _t_odds),
                        "total_regime": _rt["regime"],
                        "safe_total_line": _rt["safe_line"],
                        "safe_total_dir": _t_dir,
                        "safe_total_odds": _rt["safe_odds"],
                        "safe_total_label": _rt["safe_label"],
                        "safe_total_win_pct": _rt["safe_win_pct"],
                        "safe_total_ev_pct": _rt["safe_ev_pct"],
                        "bd_alt_label": f"Alt {_t_dir} {_c_tot:.1f} (+155)",
                        "bd_alt_ev_pct": calc_ev_pct(NFL_ENGINE.total_win_prob(_c_t_edge), 155),
                        "tier_badge": _res["tot_tier"],
                        "is_diamond": bool(_res.get("tot_is_diamond")),
                        "conv_tier": _res.get("tot_conv_tier", ""),
                        "conv_label": _res.get("tot_conv_label", ""),
                        "divergence_quarantined": bool(_res.get("tot_divergence_quarantined")),
                        "result_tip": "PENDING",
                        "result_balls_deep": "PENDING",
                        "result_safe_total": "PENDING",
                        "miss_by_pts": None,
                    })

                _h_ml = _snap.get("home_ml_odds")
                _a_ml = _snap.get("away_ml_odds")
                _ml_pick_home = (float(_res["fair_home_c4"]) <= 0.0)
                _ml_tm = _hc if _ml_pick_home else _ac
                _ml_opp = _ac if _ml_pick_home else _hc
                _ml_px = _h_ml if _ml_pick_home else _a_ml
                if _ml_px is None and _mr.get("ml_odds") is not None and _norm_fb_code(_mr.get("pick_team", "")) == _ml_tm:
                    _ml_px = _mr.get("ml_odds")
                if _ml_px is not None:
                    _ml_sp_e = (float(_v_home_sp) - float(_res["fair_home_c4"])) if _ml_pick_home else (float(_res["fair_home_c4"]) - float(_v_home_sp))
                    _ml_ub = _res.get("unit_breakdown") or {}
                    _ml_has_clf = bool(_ml_ub.get("has_roster_cliff")) and (_ml_sp_e >= 0.0)
                    _ml_eval = nfl_core.evaluate_nfl_ml_side(
                        _res["fair_home_c4"], _res["fair_home_b0"], not _ml_pick_home, int(_ml_px),
                        regime=_res.get("nfl_regime", "R3_STRETCH"),
                        is_rest_risk=bool(_res.get("w17_18_rest_guard", False)),
                        is_div_quar=bool(_res.get("divergence_quarantined", False)),
                        sp_edge_side=_ml_sp_e,
                        has_roster_cliff=_ml_has_clf,
                    )
                    _ml_pfx = "vs" if _ml_pick_home else "@"
                    _ent["ml_record"] = {
                        "pick_label": f"{_ml_tm} ML ({'+' if int(_ml_px) > 0 else ''}{int(_ml_px)}) ({_ml_tm} {_ml_pfx} {_ml_opp})",
                        "pick_team": _ml_tm,
                        "ml_odds": int(_ml_px),
                        "is_underdog": bool(int(_ml_px) > 0),
                        "is_upset_pick": bool(_ml_eval["is_raw_dog"]),
                        "is_diamond": bool(_ml_eval["is_diamond"]),
                        "is_fav_anchor": bool(_ml_eval["is_fav_anchor"]),
                        "is_rr_anchor": bool(_ml_eval.get("is_rr_anchor", _ml_eval["is_fav_anchor"])),
                        "anchor_vehicles": list(_ml_eval.get("anchor_vehicles") or []),
                        "conv_tier": _ml_eval["conv_tier"],
                        "conv_label": _ml_eval["conv_label"],
                        "tip_win_pct": round(_ml_eval["prob"] * 100.0, 2),
                        "tip_ev_pct": _ml_eval["ev_pct"],
                        "balls_deep_win_pct": round(_ml_eval["prob"] * 100.0, 2),
                        "balls_deep_ev_pct": _ml_eval["ev_pct"],
                        "tier_badge": _ml_eval["tier"],
                        "result_tip": "PENDING",
                        "result_balls_deep": "PENDING",
                    }
                else:
                    _p_ml = float(_res["ml_home_prob"]) if _ml_pick_home else float(_res["ml_away_prob"])
                    _is_dog_no_px = bool((float(_v_home_sp) > 0.0) if _ml_pick_home else (float(_v_home_sp) < 0.0))
                    _ent["ml_record"] = {
                        "pick_label": f"{_ml_tm} ML (Proj)",
                        "pick_team": _ml_tm,
                        "ml_odds": None,
                        "is_underdog": _is_dog_no_px,
                        "is_upset_pick": bool(_is_dog_no_px and _p_ml > 0.50),
                        "is_diamond": bool(_is_dog_no_px and _p_ml >= 0.55),
                        "is_fav_anchor": False,
                        "conv_tier": "DIAMOND_RAW_DOG" if (_is_dog_no_px and _p_ml >= 0.55) else "",
                        "conv_label": "BLUE-MOON RAW DOG" if (_is_dog_no_px and _p_ml >= 0.55) else "",
                        "tip_win_pct": round(_p_ml * 100.0, 2),
                        "tip_ev_pct": 0.0,
                        "balls_deep_win_pct": round(_p_ml * 100.0, 2),
                        "balls_deep_ev_pct": 0.0,
                        "tier_badge": "TOO_CLOSE",
                        "result_tip": "PENDING",
                        "result_balls_deep": "PENDING",
                    }

                _ent["engine_version"] = str(_res.get("engine_version") or "v253.2_nfl_allpos3p_fib5_sniper_diamond")
                _v252_migrated += 1
            except Exception as _v252_me:
                print(f"[v252.0 Ledger Re-Sync Skip {_gid}] {_v252_me}")
        if _v252_migrated > 0:
            print(f"[v252.0 NFL Ledger Re-Sync] Re-evaluated & re-graded {_v252_migrated} W14+ NFL entry(s) strictly walk-forward (NCAAF untouched!).")

    for gid, entry in entries.items():
        _ent_ev_s = str(entry.get("engine_version") or "")
        # v254.3 CRITICAL BUG FIX: Protect ALL modern v1.x NCAA & v250+ NFL engines (previously "v1.0_ncaa" missed v1.1/v1.2/v1.3.1, causing ancient v237 fallback math to overwrite live NCAA bowl receipts like ARMY@VT!)
        _has_modern_snap_vm = isinstance((entry.get("pre_kick_snapshot") or {}).get("v250_model"), dict)
        if _ent_ev_s in ("v237_2key_rung_perpetuity", "v241_quant_core_revamp", "v250_pure_football_core", "v252.0_nfl_lcd_sniper_diamond") or _ent_ev_s.startswith(("v250", "v251.", "v252.", "v253.", "v254.", "v1.", "v2.")) or _has_modern_snap_vm or entry.get("status") == "FINAL" or gid == "nfl_mnf_lac_bal_2026_w10":
            continue
        try:
            src_g = game_lookup_by_gid.get(gid)
            lg = (src_g.get("league") if src_g else None) or entry.get("league") or "NFL"
            if src_g:
                env = src_g.get("environmental_payload") or {}
                circ = src_g.get("circadian_payload") or {}
                h_tel = (src_g.get("team_telemetry") or {}).get("home") or {}
                a_tel = (src_g.get("team_telemetry") or {}).get("away") or {}
                hfa = _f(src_g.get("hfa_base"), NCAA_HFA_BASE if lg == "NCAA" else PI_OVER_PHI_HFA)
                tz_s = _i(circ.get("away_tz_shift"), 0)
                abs_tz = abs(tz_s)
                omega_d = 1.35 if tz_s > 0 else (0.85 if tz_s < 0 else 1.0)
                body_c = _i(src_g.get("kickoff_local_hour"), 13) - tz_s
                phi_c = round(0.45 * (abs_tz * omega_d * math.exp(-0.35)) + (0.30 * (max(0.0, 13.0 - body_c) if abs_tz > 0 else 0.0)), 3)

                h_epa_val = _f(h_tel.get("net_epa_per_play"), 0.0)
                a_epa_val = _f(a_tel.get("net_epa_per_play"), 0.0)
                if lg == "NFL" and h_tel.get("telemetry_source") == "nflverse_2026_live" and not h_tel.get("epa_scaled_62"):
                    h_epa_val = round(h_epa_val * GOLDEN_RATIO_PHI, 4)
                if lg == "NFL" and a_tel.get("telemetry_source") == "nflverse_2026_live" and not a_tel.get("epa_scaled_62"):
                    a_epa_val = round(a_epa_val * GOLDEN_RATIO_PHI, 4)
                h_m = {
                    "epa": h_epa_val, "to_reg": _f(h_tel.get("turnover_reg_delta"), 0.0),
                    "close_pct": _f(h_tel.get("closing_rank_pct"), 0.5), "streak": _i(h_tel.get("active_win_streak"), 0),
                    "rz_dvoa": _f(h_tel.get("opp_rz_dvoa"), 0.0), "poll_rank": h_tel.get("poll_rank"), "epa_rank": h_tel.get("epa_rank"),
                    "off_eff": h_tel.get("off_eff"), "def_eff": h_tel.get("def_eff"),
                    "off_epa_per_play": h_tel.get("off_epa_per_play"), "def_epa_per_play": h_tel.get("def_epa_per_play")
                }
                a_m = {
                    "epa": a_epa_val, "to_reg": _f(a_tel.get("turnover_reg_delta"), 0.0),
                    "close_pct": _f(a_tel.get("closing_rank_pct"), 0.5), "streak": _i(a_tel.get("active_win_streak"), 0),
                    "rz_dvoa": _f(a_tel.get("opp_rz_dvoa"), 0.0), "poll_rank": a_tel.get("poll_rank"), "epa_rank": a_tel.get("epa_rank"),
                    "off_eff": a_tel.get("off_eff"), "def_eff": a_tel.get("def_eff"),
                    "off_epa_per_play": a_tel.get("off_epa_per_play"), "def_epa_per_play": a_tel.get("def_epa_per_play")
                }
                h_qb = get_verified_qb_delta(h_tel)
                a_qb = get_verified_qb_delta(a_tel)
                inj_diff = a_qb - h_qb
                psi_val = calc_coupled_balls_deep_psi(h_m, a_m, env)
                elev_i = calc_ten_zone_elevation(env, circ.get("away_elev_m", 150), home_elev_m=circ.get("home_elev_m"), is_neutral=bool(src_g.get("neutral_site") or circ.get("neutral_site")))
                fair_h_tip = round((GOLDEN_PLAY_SCALER * (a_m["epa"] - h_m["epa"])) + (a_m["to_reg"] - h_m["to_reg"]) - hfa - phi_c, 2)

                s_rec = entry.get("spread_record")
                if s_rec and s_rec.get("vegas_closing_line") is not None:
                    orig_line = _f(s_rec.get("vegas_closing_line"), 0.0)
                    orig_is_home = (s_rec.get("pick_team") == entry.get("home_team"))
                    vegas_h = orig_line if orig_is_home else -orig_line
                    fair_h_bd = calc_report_calibrated_bd_spread(fair_h_tip, vegas_h, h_m, a_m, inj_diff, psi_val, elev_i, _i(src_g.get("kickoff_local_hour"), 13), lg)
                    pick_home = (vegas_h - fair_h_tip) >= 0
                    pick_team = entry["home_team"] if pick_home else entry["away_team"]
                    opp_team = entry["away_team"] if pick_home else entry["home_team"]
                    pick_line = round(vegas_h if pick_home else -vegas_h, 1)
                    pick_tip_proj = round(fair_h_tip if pick_home else -fair_h_tip, 2)
                    pick_bd_proj = round(fair_h_bd if pick_home else -fair_h_bd, 2)
                    odds_use = _i(s_rec.get("odds"), -110)
                    if abs(odds_use) >= 220 or odds_use == 0:
                        odds_use = -110
                    lg_eng = get_dedicated_engine(lg)
                    p_tip = lg_eng.win_prob(pick_line - pick_tip_proj)
                    p_bd = lg_eng.win_prob(pick_line - pick_bd_proj)
                    ev_t = calc_ev_pct(p_tip, odds_use)
                    ev_b = calc_ev_pct(p_bd, odds_use)
                    k_alt = lg_eng.key_alt(pick_line, pick_bd_proj, odds_use)
                    pfx = "vs" if pick_home else "@"
                    s_rec.update({
                        "pick_label": f"{pick_team} Spread ({'+' if pick_line > 0 else ''}{pick_line}) ({pick_team} {pfx} {opp_team})",
                        "pick_team": pick_team,
                        "vegas_closing_line": pick_line,
                        "odds": odds_use,
                        "tip_proj": pick_tip_proj,
                        "tip_win_pct": round(p_tip * 100.0, 2),
                        "tip_ev_pct": ev_t,
                        "balls_deep_proj": pick_bd_proj,
                        "balls_deep_win_pct": round(p_bd * 100.0, 2),
                        "balls_deep_ev_pct": ev_b,
                        "key_alt_line": k_alt["alt_line"],
                        "key_alt_odds": k_alt["alt_odds"],
                        "key_alt_label": k_alt["alt_str"],
                        "key_alt_mer": k_alt["mer"],
                        "key_alt_win_pct": k_alt["alt_win_pct"],
                        "key_alt_ev_pct": k_alt["alt_ev_pct"],
                        "tier_badge": "SMASH" if ev_t >= SMASH_EV_THRESHOLD else ("PASS" if ev_t <= -19.0 else "TOO_CLOSE"),
                        "key_tier_badge": "SMASH" if k_alt["alt_ev_pct"] >= SMASH_EV_THRESHOLD else "TOO_CLOSE",
                        "result_tip": "PENDING",
                        "result_balls_deep": "PENDING",
                        "result_key_alt": "PENDING",
                        "miss_by_pts": None
                    })

                t_rec = entry.get("total_record")
                if t_rec and t_rec.get("vegas_closing_line") is not None:
                    v_tot = _f(t_rec.get("vegas_closing_line"), 45.0)
                    w_mph = 0.0 if env.get("is_dome") else _f(env.get("wind_mph"), 0.0)
                    tip_t = calc_independent_total_tip(h_m, a_m, lg, w_mph)
                    reg_t = calc_regime_safe_total_obj(v_tot, tip_t, env, tz_s, elev_i, lg, bool(h_qb < 0 or a_qb < 0))
                    bd_t = reg_t["balls_deep_total"]
                    t_dir = "U" if tip_t < v_tot else "O"
                    lg_tot_eng = get_dedicated_engine(lg)
                    p_tip_t = max(0.50, lg_tot_eng.total_win_prob(abs(tip_t - v_tot)))
                    p_bd_t = max(0.50, lg_tot_eng.total_win_prob(abs(bd_t - v_tot)))
                    ev_t_tot = calc_ev_pct(p_tip_t, -110)
                    ev_b_tot = calc_ev_pct(p_bd_t, -110)
                    t_rec.update({
                        "pick_label": f"{entry['away_team']}@{entry['home_team']} Total ({t_dir} {v_tot}) ({entry['away_team']} @ {entry['home_team']})",
                        "odds": -110,
                        "tip_proj": tip_t,
                        "tip_direction": t_dir,
                        "tip_win_pct": round(p_tip_t * 100.0, 2),
                        "tip_ev_pct": ev_t_tot,
                        "balls_deep_proj": bd_t,
                        "balls_deep_direction": reg_t["safe_dir"],
                        "balls_deep_win_pct": round(p_bd_t * 100.0, 2),
                        "balls_deep_ev_pct": ev_b_tot,
                        "total_regime": reg_t["regime"],
                        "safe_total_line": reg_t["safe_line"],
                        "safe_total_dir": reg_t["safe_dir"],
                        "safe_total_odds": reg_t["safe_odds"],
                        "safe_total_label": reg_t["safe_label"],
                        "safe_total_win_pct": reg_t["safe_win_pct"],
                        "safe_total_ev_pct": reg_t["safe_ev_pct"],
                        "tier_badge": "SMASH" if ev_t_tot >= SMASH_EV_THRESHOLD else ("PASS" if ev_t_tot <= -19.0 else "TOO_CLOSE"),
                        "safe_tier_badge": "SMASH" if (reg_t["regime"] != "NEUTRAL_PASS" and reg_t["safe_ev_pct"] >= SMASH_EV_THRESHOLD) else "TOO_CLOSE",
                        "result_tip": "PENDING",
                        "result_balls_deep": "PENDING",
                        "result_safe_total": "PENDING",
                        "miss_by_pts": None
                    })
            else:
                # Archived entry whose game card rotated out of games[]: still attach Key-Number Alt & Regime Safe Total!
                s_rec = entry.get("spread_record")
                if s_rec and s_rec.get("vegas_closing_line") is not None:
                    pick_line = _f(s_rec.get("vegas_closing_line"), 0.0)
                    tip_p = _f(s_rec.get("tip_proj"), pick_line)
                    bd_p = _f(s_rec.get("balls_deep_proj", tip_p), tip_p)
                    # Enforce No-Overrule Guardrail on archived spreads too!
                    if (pick_line - tip_p) >= 0 and (pick_line - bd_p) < 0:
                        bd_p = round(pick_line - min(0.25, abs(pick_line - tip_p)), 2)
                    odds_use = _i(s_rec.get("odds"), -110)
                    if abs(odds_use) >= 220 or odds_use == 0:
                        odds_use = -110
                    lg_sp_eng = get_dedicated_engine(lg)
                    p_bd_arch = lg_sp_eng.win_prob(pick_line - bd_p)
                    k_alt = lg_sp_eng.key_alt(pick_line, bd_p, odds_use)
                    s_rec.update({
                        "balls_deep_proj": bd_p,
                        "balls_deep_win_pct": round(p_bd_arch * 100.0, 2),
                        "balls_deep_ev_pct": calc_ev_pct(p_bd_arch, odds_use),
                        "key_alt_line": k_alt["alt_line"],
                        "key_alt_odds": k_alt["alt_odds"],
                        "key_alt_label": k_alt["alt_str"],
                        "key_alt_mer": k_alt["mer"],
                        "key_alt_win_pct": k_alt["alt_win_pct"],
                        "key_alt_ev_pct": k_alt["alt_ev_pct"],
                        "result_balls_deep": "PENDING",
                        "result_key_alt": "PENDING"
                    })
                t_rec = entry.get("total_record")
                if t_rec and t_rec.get("vegas_closing_line") is not None:
                    v_tot = _f(t_rec.get("vegas_closing_line"), 45.0)
                    tip_t = _f(t_rec.get("tip_proj"), v_tot)
                    h_reg = _find_registry_meta_by_code(entry.get("home_team"), lg) or {}
                    a_reg = _find_registry_meta_by_code(entry.get("away_team"), lg) or {}
                    env_arch = {"is_dome": bool(h_reg.get("is_dome", False)), "elevation_m": _f(h_reg.get("elev_m"), 150.0), "temperature_f": 72.0 if h_reg.get("is_dome") else 52.0, "wind_mph": 0.0 if h_reg.get("is_dome") else 7.0, "pressure_hpa": 1013.25}
                    tz_arch = _i(h_reg.get("tz"), -6) - _i(a_reg.get("tz"), -6)
                    elev_arch = calc_ten_zone_elevation(env_arch, _f(a_reg.get("elev_m"), 150.0))
                    reg_t = calc_regime_safe_total_obj(v_tot, tip_t, env_arch, tz_arch, elev_arch, lg, False)
                    bd_t_arch = reg_t["balls_deep_total"]
                    lg_tot_eng = get_dedicated_engine(lg)
                    p_bd_t_arch = max(0.50, lg_tot_eng.total_win_prob(abs(bd_t_arch - v_tot)))
                    ev_bd_t_arch = calc_ev_pct(p_bd_t_arch, -110)
                    c_dir_arch = reg_t["safe_dir"]
                    c_line_arch = (math.floor(v_tot - 3.0) + 0.5) if c_dir_arch == "U" else (math.floor(v_tot + 3.0) + 0.5)
                    c_edge_arch = (c_line_arch - bd_t_arch) if c_dir_arch == "U" else (bd_t_arch - c_line_arch)
                    c_ev_arch = calc_ev_pct(lg_tot_eng.total_win_prob(c_edge_arch), 155)
                    t_rec.update({
                        "balls_deep_proj": bd_t_arch,
                        "balls_deep_direction": reg_t["safe_dir"],
                        "balls_deep_win_pct": round(p_bd_t_arch * 100.0, 2),
                        "balls_deep_ev_pct": ev_bd_t_arch,
                        "bd_alt_label": f"Alt {c_dir_arch} {c_line_arch:.1f} (+155)",
                        "bd_alt_ev_pct": c_ev_arch,
                        "total_regime": reg_t["regime"],
                        "safe_total_line": reg_t["safe_line"],
                        "safe_total_dir": reg_t["safe_dir"],
                        "safe_total_odds": reg_t["safe_odds"],
                        "safe_total_label": reg_t["safe_label"],
                        "safe_total_win_pct": reg_t["safe_win_pct"],
                        "safe_total_ev_pct": reg_t["safe_ev_pct"],
                        "result_balls_deep": "PENDING",
                        "result_safe_total": "PENDING"
                    })
            entry["engine_version"] = "v237_2key_rung_perpetuity"
        except Exception as mig_err:
            print(f"[v231 Migration Skip {gid}] {mig_err}")

    # FINAL PRE-FREEZE RECEIPT DIRECTION PARITY GUARD (v254.2):
    # Enforces strict 1:1 parity across total_record (tip_proj, tip_direction, direction, pick_label,
    # balls_deep_direction, safe_total_dir) AND pre_kick_snapshot (vegas_total_line, v250_model.fair_tot)
    # so zero dir_mismatches survive into grading or CLV audits.
    for gid, entry in entries.items():
        if gid == "nfl_mnf_lac_bal_2026_w10":
            continue
        t_rec = entry.get("total_record")
        if not isinstance(t_rec, dict) or t_rec.get("vegas_closing_line") is None or t_rec.get("tip_proj") is None:
            continue
        v_tot = _f(t_rec.get("vegas_closing_line"), 45.0)
        tip_t = _f(t_rec.get("tip_proj"), v_tot)
        true_dir = "U" if tip_t < v_tot else "O"
        cur_dir = str(t_rec.get("tip_direction") or "").upper()
        cur_lbl = str(t_rec.get("pick_label") or "")
        lg = entry.get("league") or ("NCAA" if gid.startswith("NCAA_") else "NFL")
        lg_eng = get_dedicated_engine(lg)
        eng_v_str = str(entry.get("engine_version") or "")
        is_modern_conv = eng_v_str.startswith(("v250", "v251", "v252", "v253", "v1."))

        if cur_dir != true_dir or str(t_rec.get("direction") or "").upper() != true_dir or f"({true_dir} " not in cur_lbl:
            p_tip_t = max(0.50, lg_eng.total_win_prob(abs(tip_t - v_tot)))
            odds_t = _i(t_rec.get("odds"), -110)
            if abs(odds_t) >= 220 or odds_t == 0:
                odds_t = -110
            ev_t_tot = calc_ev_pct(p_tip_t, odds_t)
            a_tm = entry.get("away_team", "")
            h_tm = entry.get("home_team", "")
            t_rec["tip_direction"] = true_dir
            t_rec["direction"] = true_dir
            t_rec["pick_label"] = f"{a_tm}@{h_tm} Total ({true_dir} {v_tot}) ({a_tm} @ {h_tm})"
            if not is_modern_conv:
                t_rec["tip_win_pct"] = round(p_tip_t * 100.0, 2)
                t_rec["tip_ev_pct"] = ev_t_tot
                t_rec["tier_badge"] = "SMASH" if ev_t_tot >= SMASH_EV_THRESHOLD else ("PASS" if ev_t_tot <= -19.0 else "TOO_CLOSE")
            if cur_dir != true_dir:
                t_rec["result_tip"] = "PENDING"
                t_rec["miss_by_pts"] = None
                print(f"[TOTAL RECEIPT PARITY] Fixed {gid}: Proj {tip_t} vs {v_tot} -> {true_dir} {v_tot} (was {cur_dir})")

        # Reconcile pre_kick_snapshot fair_tot / vegas_total_line with the frozen receipt
        snap_t = entry.get("pre_kick_snapshot")
        if isinstance(snap_t, dict):
            vm_t = snap_t.get("v250_model")
            snap_v = _f(snap_t.get("vegas_total_line"), v_tot)
            snap_f = _f(vm_t.get("fair_tot"), tip_t) if isinstance(vm_t, dict) else tip_t
            snap_dir = "U" if snap_f < snap_v else "O"
            if snap_dir != true_dir or abs(snap_v - v_tot) >= 0.05 or abs(snap_f - tip_t) >= 0.05:
                if t_rec.get("late_side_flip"):
                    snap_t.setdefault("live_closing_vegas_tot", snap_v)
                    if isinstance(vm_t, dict):
                        vm_t.setdefault("live_closing_fair_tot", snap_f)
                snap_t["vegas_total_line"] = v_tot
                if isinstance(vm_t, dict):
                    vm_t["vegas_tot"] = v_tot
                    vm_t["fair_tot"] = tip_t
                    vm_t["tot_dir"] = true_dir
                    vm_t["tot_pick"] = f"{true_dir} {v_tot}"

        # Enforce Balls Deep Enhance-Only Alignment on Totals: safe_total_dir & balls_deep_direction ALWAYS match true_dir!
        bd_t_cur = _f(t_rec.get("balls_deep_proj"), tip_t)
        if true_dir == "U" and bd_t_cur >= v_tot:
            bd_t_cur = round(v_tot - 0.2, 1)
            t_rec["result_balls_deep"] = "PENDING"
            t_rec["result_safe_total"] = "PENDING"
        elif true_dir == "O" and bd_t_cur <= v_tot:
            bd_t_cur = round(v_tot + 0.2, 1)
            t_rec["result_balls_deep"] = "PENDING"
            t_rec["result_safe_total"] = "PENDING"
        if str(t_rec.get("safe_total_dir") or "").upper() != true_dir or str(t_rec.get("balls_deep_direction") or "").upper() != true_dir:
            t_rec["result_balls_deep"] = "PENDING"
            t_rec["result_safe_total"] = "PENDING"
        t_rec["balls_deep_proj"] = bd_t_cur
        t_rec["balls_deep_direction"] = true_dir
        t_rec["safe_total_dir"] = true_dir
        s_line_c = (math.floor(v_tot + 4.0) + 0.5) if true_dir == "U" else (math.floor(v_tot - 4.0) + 0.5)
        s_edge_c = (s_line_c - bd_t_cur) if true_dir == "U" else (bd_t_cur - s_line_c)
        s_prob_c = min(0.94, max(0.55, lg_eng.total_win_prob(s_edge_c)))
        t_rec["safe_total_line"] = s_line_c
        t_rec["safe_total_odds"] = -175
        t_rec["safe_total_label"] = f"Alt {true_dir} {s_line_c:.1f} (-175)"
        t_rec["safe_total_win_pct"] = round(s_prob_c * 100.0, 1)
        t_rec["safe_total_ev_pct"] = calc_ev_pct(s_prob_c, -175)
        p_bd_c = max(0.50, lg_eng.total_win_prob(abs(bd_t_cur - v_tot)))
        t_rec["balls_deep_win_pct"] = round(p_bd_c * 100.0, 2)
        t_rec["balls_deep_ev_pct"] = calc_ev_pct(p_bd_c, -110)
        c_line_c = (math.floor(v_tot - 3.0) + 0.5) if true_dir == "U" else (math.floor(v_tot + 3.0) + 0.5)
        c_edge_c = (c_line_c - bd_t_cur) if true_dir == "U" else (bd_t_cur - c_line_c)
        t_rec["bd_alt_label"] = f"Alt {true_dir} {c_line_c:.1f} (+155)"
        t_rec["bd_alt_ev_pct"] = calc_ev_pct(lg_eng.total_win_prob(c_edge_c), 155)

    # Also enforce Spread Ceiling EV% consistency on EVERY archived spread
    for gid, entry in entries.items():
        if gid == "nfl_mnf_lac_bal_2026_w10":
            continue
        s_rec = entry.get("spread_record")
        if not isinstance(s_rec, dict) or s_rec.get("vegas_closing_line") is None:
            continue
        s_line = _f(s_rec.get("vegas_closing_line"), 0.0)
        bd_sp = _f(s_rec.get("balls_deep_proj", s_rec.get("tip_proj")), s_line)
        lg_s = entry.get("league") or ("NCAA" if gid.startswith("NCAA_") else "NFL")
        lg_eng_s = get_dedicated_engine(lg_s)
        c_sp = math.floor(s_line - 3.0) + 0.5
        s_rec["bd_alt_label"] = f"Alt {'+' if c_sp > 0 else ''}{c_sp:.1f} (+145)"
        s_rec["bd_alt_ev_pct"] = calc_ev_pct(lg_eng_s.win_prob(c_sp - bd_sp), 145)

    # v254.1 SELF-HEALING 6-PACK VAULT INTEGRITY AUDIT:
    # 1) Never allow a non-SMASH (TEASE / PASS / DIVERGENCE) record to sit inside the Flagship 6-Pack Vault.
    # 2) If weekly_6pack_lock holds an immutable Thursday SMASH pick for that game (e.g. WYO@TULN flipped or degraded
    #    before kickoff), restore the exact Thursday SMASH receipt & trigger clean re-grading against final_score;
    #    otherwise strip the bogus flagship_slot so negative-EV TEASE rows never pollute the 6-Pack record!
    _healed_6pack_cnt = 0
    for _hgid, _hent in entries.items():
        if not isinstance(_hent, dict) or _hgid == "nfl_mnf_lac_bal_2026_w10":
            continue
        _h_lg = str(_hent.get("league") or ("NCAA" if str(_hgid).startswith("NCAA_") else "NFL")).upper()
        _h_away = _norm_fb_code(_hent.get("away_team", ""))
        _h_home = _norm_fb_code(_hent.get("home_team", ""))
        _h_comm = str(_hent.get("commence_time") or "")
        _h_eng = get_dedicated_engine(_h_lg)

        # Spread 6-Pack Audit
        _hsr = _hent.get("spread_record")
        if isinstance(_hsr, dict):
            _lk_sp_h = _lookup_locked_6pack(_hgid, _h_lg, _h_away, _h_home, "spread", _h_comm)
            _cur_slot_s = str(_hsr.get("flagship_slot") or "").strip()
            _cur_tier_s = str(_hsr.get("tier_badge") or "").upper()
            _cur_tm_s = _norm_fb_code(_hsr.get("pick_team") or "")
            _lk_tm_s = _norm_fb_code(_lk_sp_h.get("pick_team") or "") if _lk_sp_h else ""
            _needs_sp_restore = bool(
                _lk_sp_h and _lk_tm_s and (
                    (_cur_tm_s != _lk_tm_s)
                    or (_cur_tier_s != "SMASH")
                    or (not _cur_slot_s)
                )
            )
            if _needs_sp_restore:
                _r_ln = float(_lk_sp_h.get("locked_line", _hsr.get("vegas_closing_line", 0.0)))
                _r_od = int(_lk_sp_h.get("locked_odds", _hsr.get("odds", -110)) or -110)
                _r_pr = float(_lk_sp_h.get("locked_proj", _r_ln))
                _r_wp = max(50.0, min(99.0, float(_lk_sp_h.get("locked_win_pct", 57.62))))
                _r_ev = float(_lk_sp_h.get("locked_ev_pct", 10.0))
                _r_opp = _h_away if _lk_tm_s == _h_home else _h_home
                _r_pfx = "vs" if _lk_tm_s == _h_home else "@"
                _r_ka = _h_eng.key_alt(_r_ln, _r_pr, _r_od)
                _r_csp = math.floor(_r_ln - 3.0) + 0.5
                _hsr.update({
                    "pick_label": _lk_sp_h.get("pick_label") or f"{_lk_tm_s} Spread ({'+' if _r_ln > 0 else ''}{_r_ln}) ({_lk_tm_s} {_r_pfx} {_r_opp})",
                    "pick_team": _lk_tm_s,
                    "vegas_closing_line": _r_ln,
                    "odds": _r_od,
                    "tip_proj": _r_pr,
                    "tip_win_pct": round(_r_wp, 2),
                    "tip_ev_pct": _r_ev,
                    "balls_deep_proj": _r_pr,
                    "balls_deep_win_pct": round(_r_wp, 2),
                    "balls_deep_ev_pct": _r_ev,
                    "key_alt_line": _r_ka["alt_line"],
                    "key_alt_odds": _r_ka["alt_odds"],
                    "key_alt_label": _r_ka["alt_str"],
                    "key_alt_mer": _r_ka["mer"],
                    "key_alt_win_pct": _r_ka["alt_win_pct"],
                    "key_alt_ev_pct": _r_ka["alt_ev_pct"],
                    "bd_alt_label": f"Alt {'+' if _r_csp > 0 else ''}{_r_csp:.1f} (+145)",
                    "bd_alt_ev_pct": calc_ev_pct(_h_eng.win_prob(_r_csp - _r_pr), 145),
                    "tier_badge": "SMASH",
                    "flagship_slot": _lk_sp_h.get("slot", _cur_slot_s),
                    "late_side_flip": (_cur_tm_s != _lk_tm_s),
                    "result_tip": "PENDING",
                    "result_balls_deep": "PENDING",
                    "result_key_alt": "PENDING",
                    "miss_by_pts": None,
                })
                _healed_6pack_cnt += 1
                print(f"[6-PACK VAULT SELF-HEAL] Restored locked Thu SMASH on {_hgid}: {_cur_tm_s} ({_cur_tier_s}) -> {_lk_tm_s} ({_r_ln:+.1f} SMASH, {_hsr['flagship_slot']})")
            elif _cur_slot_s and _cur_tier_s != "SMASH":
                print(f"[6-PACK VAULT SELF-HEAL] Stripped illegal non-SMASH slot '{_cur_slot_s}' from {_hgid} ({_cur_tm_s} {_cur_tier_s}, EV={_hsr.get('tip_ev_pct')}%)")
                _hsr["flagship_slot"] = ""
                _healed_6pack_cnt += 1

        # Total 6-Pack Audit
        _htr = _hent.get("total_record")
        if isinstance(_htr, dict):
            _lk_tot_h = _lookup_locked_6pack(_hgid, _h_lg, _h_away, _h_home, "total", _h_comm)
            _cur_slot_t = str(_htr.get("flagship_slot") or "").strip()
            _cur_tier_t = str(_htr.get("tier_badge") or "").upper()
            _cur_dir_t = str(_htr.get("tip_direction") or "").upper()
            _lk_dir_t = ("U" if float(_lk_tot_h.get("locked_proj", 0.0)) < float(_lk_tot_h.get("locked_line", 0.0)) else "O") if _lk_tot_h else ""
            _needs_tot_restore = bool(
                _lk_tot_h and (
                    (_cur_dir_t != _lk_dir_t)
                    or (_cur_tier_t != "SMASH")
                    or (not _cur_slot_t)
                )
            )
            if _needs_tot_restore:
                _rt_ln = float(_lk_tot_h.get("locked_line", _htr.get("vegas_closing_line", 45.0)))
                _rt_od = int(_lk_tot_h.get("locked_odds", _htr.get("odds", -110)) or -110)
                _rt_pr = float(_lk_tot_h.get("locked_proj", _rt_ln))
                _rt_wp = max(50.0, min(99.0, float(_lk_tot_h.get("locked_win_pct", 57.62))))
                _rt_ev = float(_lk_tot_h.get("locked_ev_pct", 10.0))
                _s_ln_r = (math.floor(_rt_ln + 4.0) + 0.5) if _lk_dir_t == "U" else (math.floor(_rt_ln - 4.0) + 0.5)
                _s_ed_r = (_s_ln_r - _rt_pr) if _lk_dir_t == "U" else (_rt_pr - _s_ln_r)
                _s_pr_r = min(0.94, max(0.55, _h_eng.total_win_prob(_s_ed_r)))
                _htr.update({
                    "pick_label": _lk_tot_h.get("pick_label") or f"{_h_away}@{_h_home} Total ({_lk_dir_t} {_rt_ln}) ({_h_away} @ {_h_home})",
                    "vegas_closing_line": _rt_ln,
                    "odds": _rt_od,
                    "tip_proj": _rt_pr,
                    "tip_direction": _lk_dir_t,
                    "direction": _lk_dir_t,
                    "tip_win_pct": round(_rt_wp, 2),
                    "tip_ev_pct": _rt_ev,
                    "balls_deep_proj": _rt_pr,
                    "balls_deep_direction": _lk_dir_t,
                    "balls_deep_win_pct": round(_rt_wp, 2),
                    "balls_deep_ev_pct": _rt_ev,
                    "safe_total_line": _s_ln_r,
                    "safe_total_dir": _lk_dir_t,
                    "safe_total_odds": -175,
                    "safe_total_label": f"Alt {_lk_dir_t} {_s_ln_r:.1f} (-175)",
                    "safe_total_win_pct": round(_s_pr_r * 100.0, 1),
                    "safe_total_ev_pct": calc_ev_pct(_s_pr_r, -175),
                    "tier_badge": "SMASH",
                    "flagship_slot": _lk_tot_h.get("slot", _cur_slot_t),
                    "late_side_flip": (_cur_dir_t != _lk_dir_t),
                    "result_tip": "PENDING",
                    "result_balls_deep": "PENDING",
                    "result_safe_total": "PENDING",
                    "miss_by_pts": None,
                })
                _hsnap_t = _hent.get("pre_kick_snapshot")
                if isinstance(_hsnap_t, dict):
                    _hsnap_t["vegas_total_line"] = _rt_ln
                    _hvm_t = _hsnap_t.get("v250_model")
                    if isinstance(_hvm_t, dict):
                        _hvm_t["vegas_tot"] = _rt_ln
                        _hvm_t["fair_tot"] = _rt_pr
                        _hvm_t["tot_dir"] = _lk_dir_t
                        _hvm_t["tot_pick"] = f"{_lk_dir_t} {_rt_ln}"
                _healed_6pack_cnt += 1
                print(f"[6-PACK VAULT SELF-HEAL] Restored locked Thu Total SMASH on {_hgid}: {_cur_dir_t} ({_cur_tier_t}) -> {_lk_dir_t} {_rt_ln} SMASH")
            elif _cur_slot_t and _cur_tier_t != "SMASH":
                print(f"[6-PACK VAULT SELF-HEAL] Stripped illegal non-SMASH Total slot '{_cur_slot_t}' from {_hgid} ({_cur_tier_t})")
                _htr["flagship_slot"] = ""
                _healed_6pack_cnt += 1

    if _healed_6pack_cnt:
        print(f"[6-PACK VAULT SELF-HEAL] Repaired {_healed_6pack_cnt} Flagship 6-Pack ledger integrity issue(s).")

    for gid, entry in entries.items():
        e_lg = entry.get("league") or ("NCAA" if gid.startswith("NCAA_") else "NFL")
        already_final = (entry.get("status") == "FINAL" and bool(entry.get("final_score")))
        espn_info = None
        if not already_final:
            espn_info = lookup_espn_event(
                espn_scores, e_lg,
                entry.get("away_team", ""), entry.get("home_team", ""),
                entry.get("away_full_name", ""), entry.get("home_full_name", ""),
                commence_str=entry.get("commence_time", "")
            )

        is_final_game = False
        h_pts = a_pts = None

        if not already_final and not entry.get("is_locked"):
            _e_dt_lk = _parse_iso_dt_utc(entry.get("commence_time", ""))
            if _e_dt_lk and _is_inside_kick_lock_window(_e_dt_lk, now_utc):
                entry["is_locked"] = True
                if entry.get("status") == "PRE_GAME":
                    entry["status"] = "IN_PLAY"

        if already_final:
            parsed_pair = _parse_final_score_str(entry.get("final_score"))
            if parsed_pair:
                a_pts, h_pts = parsed_pair
                is_final_game = True
        elif espn_info:
            if espn_info["state"] == "in" and entry["status"] == "PRE_GAME":
                entry["is_locked"] = True
                entry["status"] = "IN_PLAY"
            if espn_info.get("event_id") and not entry.get("espn_event_id"):
                entry["espn_event_id"] = str(espn_info["event_id"])
                if espn_info.get("_espn_swapped"):
                    entry["_espn_swapped"] = True
            if espn_info["completed"] or espn_info["state"] == "post":
                h_pts = espn_info["home_score"]
                a_pts = espn_info["away_score"]
                is_final_game = True

        if is_final_game and h_pts is not None and a_pts is not None:
            entry["is_locked"] = True
            entry["status"] = "FINAL"
            if not entry.get("final_score"):
                entry["final_score"] = f"{entry['away_team']} {a_pts} - {entry['home_team']} {h_pts}"

            s_rec = entry.get("spread_record")
            if s_rec and (s_rec.get("result_tip") == "PENDING" or s_rec.get("result_balls_deep") == "PENDING" or s_rec.get("result_key_alt") in (None, "", "PENDING") or s_rec.get("miss_by_pts") is None):
                pick_team = s_rec["pick_team"]
                line = float(s_rec["vegas_closing_line"])
                team_margin = (h_pts - a_pts) if pick_team == entry["home_team"] else (a_pts - h_pts)
                cover_diff = team_margin + line
                miss_pts = round(abs(cover_diff), 1) if cover_diff < 0 else 0.0
                if cover_diff > 0:
                    grade = "HIT"
                elif cover_diff == 0:
                    grade = "PUSH"
                elif miss_pts <= 3.0:
                    grade = "BLUE_BALLS"
                else:
                    grade = "MISS"
                s_rec["result_tip"] = grade
                s_rec["miss_by_pts"] = miss_pts

                bd_proj = float(s_rec.get("balls_deep_proj", s_rec["tip_proj"]))
                bd_same_side = (line - bd_proj) >= 0
                if bd_same_side:
                    s_rec["result_balls_deep"] = grade
                else:
                    s_rec["result_balls_deep"] = "MISS" if grade == "HIT" else ("HIT" if grade in ("MISS", "BLUE_BALLS") else "PUSH")

                if s_rec.get("key_alt_line") is None:
                    ka = get_dedicated_engine(entry.get("league", "NFL")).key_alt(line, bd_proj, int(s_rec.get("odds", -110) or -110))
                    s_rec["key_alt_line"] = ka["alt_line"]
                    s_rec["key_alt_odds"] = ka["alt_odds"]
                    s_rec["key_alt_label"] = ka["alt_str"]
                    s_rec["key_alt_mer"] = ka["mer"]
                    s_rec["key_alt_win_pct"] = ka["alt_win_pct"]
                    s_rec["key_alt_ev_pct"] = ka["alt_ev_pct"]
                ka_diff = team_margin + float(s_rec["key_alt_line"])
                ka_miss = round(abs(ka_diff), 1) if ka_diff < 0 else 0.0
                s_rec["result_key_alt"] = "HIT" if ka_diff > 0 else ("PUSH" if ka_diff == 0 else ("BLUE_BALLS" if ka_miss <= 3.0 else "MISS"))

            t_rec = entry.get("total_record")
            if t_rec and (t_rec.get("result_tip") == "PENDING" or t_rec.get("result_balls_deep") == "PENDING" or t_rec.get("result_safe_total") in (None, "", "PENDING") or t_rec.get("miss_by_pts") is None):
                total_pts = h_pts + a_pts
                t_line = float(t_rec["vegas_closing_line"])
                for mode_key, dir_key in [("result_tip", "tip_direction"), ("result_balls_deep", "balls_deep_direction")]:
                    direction = t_rec.get(dir_key, "O")
                    if total_pts == t_line:
                        t_rec[mode_key] = "PUSH"
                        if mode_key == "result_tip":
                            t_rec["miss_by_pts"] = 0.0
                    else:
                        c_diff = (total_pts - t_line) if direction == "O" else (t_line - total_pts)
                        t_miss = round(abs(c_diff), 1) if c_diff < 0 else 0.0
                        if c_diff > 0:
                            t_rec[mode_key] = "HIT"
                        elif t_miss <= 3.0:
                            t_rec[mode_key] = "BLUE_BALLS"
                        else:
                            t_rec[mode_key] = "MISS"
                        if mode_key == "result_tip":
                            t_rec["miss_by_pts"] = t_miss
                if t_rec.get("safe_total_line") is not None:
                    st_line = float(t_rec["safe_total_line"])
                    st_dir = t_rec.get("safe_total_dir", t_rec.get("balls_deep_direction", "O"))
                    st_diff = (total_pts - st_line) if st_dir == "O" else (st_line - total_pts)
                    st_miss = round(abs(st_diff), 1) if st_diff < 0 else 0.0
                    t_rec["result_safe_total"] = "HIT" if st_diff > 0 else ("PUSH" if st_diff == 0 else ("BLUE_BALLS" if st_miss <= 3.0 else "MISS"))

            p_rec = entry.get("porkys_record")
            if p_rec and (p_rec.get("result_floor") == "PENDING" or p_rec.get("result_straight") == "PENDING"):
                fade_team = p_rec.get("fade_team", entry["home_team"])
                team_margin = (h_pts - a_pts) if fade_team == entry["home_team"] else (a_pts - h_pts)
                floor_hook = float(p_rec.get("safe_floor_hook", float(p_rec.get("fade_line", 0.0)) + 3.5))
                straight_line = float(p_rec.get("fade_line", 0.0))

                fl_diff = team_margin + floor_hook
                fl_miss = round(abs(fl_diff), 1) if fl_diff < 0 else 0.0
                p_rec["result_floor"] = "HIT" if fl_diff > 0 else ("PUSH" if fl_diff == 0 else ("BLUE_BALLS" if fl_miss <= 3.0 else "MISS"))
                p_rec["floor_miss_by"] = fl_miss

                st_diff = team_margin + straight_line
                st_miss = round(abs(st_diff), 1) if st_diff < 0 else 0.0
                p_rec["result_straight"] = "HIT" if st_diff > 0 else ("PUSH" if st_diff == 0 else ("BLUE_BALLS" if st_miss <= 3.0 else "MISS"))
                p_rec["straight_miss_by"] = st_miss
                p_rec["trap_dodged"] = (p_rec["result_straight"] == "HIT")

            # Straight-Up Moneyline (ML) Winners & Outright Dog Upsets Auto-Grader
            m_rec = entry.get("ml_record")
            if not m_rec and s_rec and s_rec.get("tip_proj") is not None:
                sr_team = s_rec.get("pick_team") or entry["home_team"]
                sr_is_home = (sr_team == entry["home_team"])
                sr_tip_proj = _f(s_rec.get("tip_proj"), 0.0)
                sr_line = _f(s_rec.get("vegas_closing_line"), 0.0)
                fair_home = sr_tip_proj if sr_is_home else -sr_tip_proj
                vegas_home = sr_line if sr_is_home else -sr_line
                pick_home_ml = (fair_home <= 0.0)
                e_lg_ml = entry.get("league", "NFL")
                lg_ml = get_dedicated_engine(e_lg_ml)
                raw_dog_ml = bool((vegas_home > 0.0) if pick_home_ml else (vegas_home < 0.0))
                raw_wp_dec = lg_ml.win_prob(abs(fair_home))
                is_upset_ml = bool(raw_dog_ml and raw_wp_dec > 0.50)
                ml_team = entry["home_team"] if pick_home_ml else entry["away_team"]
                ml_wp = round(raw_wp_dec * 100.0, 2)
                m_rec = {
                    "pick_label": f"{ml_team} ML (Proj)",
                    "pick_team": ml_team,
                    "ml_odds": None,
                    "is_underdog": raw_dog_ml,
                    "is_upset_pick": is_upset_ml,
                    "tip_win_pct": ml_wp,
                    "tip_ev_pct": 0.0,
                    "balls_deep_win_pct": ml_wp,
                    "balls_deep_ev_pct": 0.0,
                    "tier_badge": "TOO_CLOSE",
                    "result_tip": "PENDING",
                    "result_balls_deep": "PENDING"
                }
                entry["ml_record"] = m_rec

            # v250.2 SELF-HEALING ML GUARD: Repair any legacy sub-50% favorite-flipped ML entry back to the model's >50% winner
            if m_rec and _f(m_rec.get("tip_win_pct"), 50.0) < 50.0:
                old_t = m_rec.get("pick_team")
                true_home_ml = (old_t != entry["home_team"])
                true_t = entry["home_team"] if true_home_ml else entry["away_team"]
                opp_t = entry["away_team"] if true_home_ml else entry["home_team"]
                true_wp_pct = round(100.0 - _f(m_rec.get("tip_win_pct"), 50.0), 2)
                true_bd_wp_pct = round(100.0 - _f(m_rec.get("balls_deep_win_pct", m_rec.get("tip_win_pct")), 50.0), 2)
                snap_ml = entry.get("pre_kick_snapshot") or {}
                true_odds = snap_ml.get("home_ml_odds") if true_home_ml else snap_ml.get("away_ml_odds")
                is_dog_fix = bool(true_odds is not None and int(true_odds) > 0) or (not bool(m_rec.get("is_underdog")))
                is_up_fix = bool(is_dog_fix and true_wp_pct > 50.0)
                pfx_fix = "vs" if true_home_ml else "@"
                lbl_px = f"({'+' if int(true_odds) > 0 else ''}{int(true_odds)})" if true_odds is not None else "(Proj)"
                m_rec.update({
                    "pick_label": f"{true_t} ML {lbl_px} ({true_t} {pfx_fix} {opp_t})",
                    "pick_team": true_t,
                    "ml_odds": int(true_odds) if true_odds is not None else None,
                    "is_underdog": is_dog_fix,
                    "is_upset_pick": is_up_fix,
                    "tip_win_pct": true_wp_pct,
                    "tip_ev_pct": calc_ev_pct(true_wp_pct / 100.0, int(true_odds)) if true_odds is not None else 0.0,
                    "balls_deep_win_pct": true_bd_wp_pct,
                    "balls_deep_ev_pct": calc_ev_pct(true_bd_wp_pct / 100.0, int(true_odds)) if true_odds is not None else 0.0,
                    "tier_badge": "TOO_CLOSE",
                    "result_tip": "PENDING",
                    "result_balls_deep": "PENDING",
                })
                print(f"[ML SELF-HEAL] Restored {gid}: {old_t} (<50%) -> {true_t} ML ({true_wp_pct}%, upset={is_up_fix})")

            if m_rec and _f(m_rec.get("tip_win_pct"), 50.0) > 50.0:
                if bool(m_rec.get("is_underdog")) or (m_rec.get("ml_odds") is not None and _i(m_rec.get("ml_odds"), 0) > 0):
                    m_rec["is_underdog"] = True
                    m_rec["is_upset_pick"] = True

            if m_rec and (m_rec.get("result_tip") == "PENDING" or m_rec.get("result_balls_deep") == "PENDING"):
                ml_team = m_rec.get("pick_team", entry["home_team"])
                if h_pts == a_pts:
                    ml_grade = "PUSH"
                else:
                    actual_winner = entry["home_team"] if h_pts > a_pts else entry["away_team"]
                    ml_grade = "HIT" if ml_team == actual_winner else "MISS"
                m_rec["result_tip"] = ml_grade
                m_rec["result_balls_deep"] = ml_grade

            # v254.3 Football Closing Line & CLV Finalization (honest: only calculates CLV when a real posted/open reference exists)
            if isinstance(s_rec, dict) and s_rec.get("vegas_closing_line") is not None:
                _s_cls = s_rec.get("closing_line")
                if _s_cls is None:
                    _s_cls = s_rec.get("live_closing_line") if s_rec.get("live_closing_line") is not None else s_rec.get("vegas_closing_line")
                    s_rec["closing_line"] = round(float(_s_cls), 2)
                _snap_c = entry.get("pre_kick_snapshot") or {}
                if s_rec.get("open_line") is None and _snap_c.get("opening_home_spread") is not None:
                    _s_is_h = (_norm_fb_code(s_rec.get("pick_team", "")) == _norm_fb_code(entry.get("home_team", "")))
                    _oh = float(_snap_c["opening_home_spread"])
                    s_rec["open_line"] = round(_oh if _s_is_h else -_oh, 2)
                if s_rec.get("clv_pts") is None:
                    _s_ref = s_rec.get("posted_line") if s_rec.get("posted_line") is not None else s_rec.get("open_line")
                    if _s_ref is None and s_rec.get("live_closing_line") is not None:
                        _s_ref = s_rec.get("vegas_closing_line")
                    if _s_ref is not None and s_rec.get("closing_line") is not None:
                        s_rec["clv_pts"] = calc_fb_spread_clv(_s_ref, s_rec["closing_line"])

            if isinstance(t_rec, dict) and t_rec.get("vegas_closing_line") is not None:
                _t_cls = t_rec.get("closing_line")
                if _t_cls is None:
                    _t_cls = t_rec.get("live_closing_line") if t_rec.get("live_closing_line") is not None else t_rec.get("vegas_closing_line")
                    t_rec["closing_line"] = round(float(_t_cls), 2)
                _snap_ct = entry.get("pre_kick_snapshot") or {}
                if t_rec.get("open_line") is None and _snap_ct.get("opening_total") is not None:
                    t_rec["open_line"] = round(float(_snap_ct["opening_total"]), 2)
                if t_rec.get("clv_pts") is None:
                    _t_ref = t_rec.get("posted_line") if t_rec.get("posted_line") is not None else t_rec.get("open_line")
                    if _t_ref is None and t_rec.get("live_closing_line") is not None:
                        _t_ref = t_rec.get("vegas_closing_line")
                    if _t_ref is not None and t_rec.get("closing_line") is not None:
                        t_rec["clv_pts"] = calc_fb_total_clv(t_rec.get("tip_direction") or t_rec.get("direction") or "O", _t_ref, t_rec["closing_line"])

    # v254.3 Non-Destructive Forensic Provenance Audit across ALL Football ledger entries
    _drift_cnt = 0
    _post_start_cnt = 0
    for _pgid, _pent in entries.items():
        _audit_football_entry_provenance(_pent)
        if _pent.get("snapshot_parity_status") == "SNAPSHOT_DRIFT_FLAG":
            _drift_cnt += 1
        if _pent.get("lock_integrity") == "POST_START_LOCK_FLAG":
            _post_start_cnt += 1
    if _drift_cnt or _post_start_cnt:
        print(f"[Forensic Provenance Audit - Football] Snapshot drift flags: {_drift_cnt} | Post-start lock flags: {_post_start_cnt} (read-only audit; historical records preserved).")

    counters = {
        "overall_smash": {"hits": 0, "total": 0},
        "spread_smash": {"hits": 0, "total": 0},
        "total_smash": {"hits": 0, "total": 0},
        "flagship_5pack": {"hits": 0, "total": 0},
        "menage_a_trois": {"hits": 0, "total": 0},
        "pass_audit": {"hits": 0, "total": 0},
        "tip_all": {"hits": 0, "total": 0},
        "balls_deep_all": {"hits": 0, "total": 0},
        "ml_winners": {"hits": 0, "total": 0},
        "ml_upsets": {"hits": 0, "total": 0}
    }

    def tally(bucket, result_str):
        if result_str in ("HIT", "MISS", "BLUE_BALLS"):
            counters[bucket]["total"] += 1
            if result_str == "HIT":
                counters[bucket]["hits"] += 1

    for entry in entries.values():
        for m_type, rec in [("spread", entry.get("spread_record")), ("total", entry.get("total_record"))]:
            if not rec:
                continue
            res_tip = rec.get("result_tip", "PENDING")
            res_bd = rec.get("result_balls_deep", "PENDING")
            if res_tip not in ("HIT", "MISS", "BLUE_BALLS"):
                continue

            tally("tip_all", res_tip)
            tally("balls_deep_all", res_bd)

            if rec.get("tier_badge") == "SMASH":
                tally("overall_smash", res_tip)
                tally("spread_smash" if m_type == "spread" else "total_smash", res_tip)
            else:
                tally("pass_audit", res_tip)

            slot = rec.get("flagship_slot", "")
            if slot:
                tally("flagship_5pack", res_tip)
                if "MÉNAGE" in slot.upper():
                    tally("menage_a_trois", res_tip)

        m_rec = entry.get("ml_record")
        if m_rec and m_rec.get("result_tip") in ("HIT", "MISS"):
            tally("ml_winners", m_rec["result_tip"])
            if m_rec.get("is_upset_pick"):
                tally("ml_upsets", m_rec["result_tip"])

    summary_out = {}
    for k, v in counters.items():
        h, t = v["hits"], v["total"]
        pct = round((h / t) * 100.0, 1) if t > 0 else 0.0
        summary_out[k] = {"hits": h, "total": t, "fraction": f"{h} / {t}", "win_pct": pct}

    return {"entries": entries, "summary": summary_out}

def build_master_payload(free_only=False, pull_props=False):
    now_utc = datetime.now(timezone.utc)
    now_iso = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    season_year = now_utc.year if now_utc.month >= 8 else (now_utc.year - 1)

    roster_overrides_data = {}
    if os.path.exists("roster_overrides.json"):
        try:
            with open("roster_overrides.json", "r", encoding="utf-8") as _ovf:
                _raw_ov_fb = json.load(_ovf)
                if isinstance(_raw_ov_fb, dict):
                    # STRICT ZERO-BLEED FIREWALL: Retain ONLY NFL & NCAA football blocks (never NCAAB)
                    roster_overrides_data = {k: v for k, v in _raw_ov_fb.items() if str(k).upper() in ("NFL", "NCAA")}
        except Exception as _ove:
            print(f"[Roster Overrides Notice] {_ove}")

    def _safe_build_nfl_v250():
        if HAS_NFL_CORE:
            try:
                st = nfl_core.build_live_nfl_state(season_year, roster_overrides=roster_overrides_data)
                print(f"[{st.get('engine_version', 'v253.2')} NFL Isolated Core] Ready: {len(st['teams'])} teams (through W{st['max_week']}) | Live Avg Total: {st['lg_tot']:.2f}")
                return st
            except Exception as e:
                print(f"[v253.2 NFL Core Fallback Notice] {e} -- falling back to v250 NFL.")
        if not HAS_V250_CORE:
            return None
        try:
            st = v250.build_live_nfl_v250_state(season_year, roster_overrides=roster_overrides_data)
            print(f"[v250.1 NFL Core] Ready: {len(st['teams'])} teams (through W{st['max_week']}) | Live Avg Total: {st['lg_tot']:.2f}")
            return st
        except Exception as e:
            print(f"[v250.1 NFL Core Fallback Notice] {e}")
            return None

    def _safe_build_ncaa_v250():
        if HAS_NCAA_CORE and hasattr(ncaa_core, "build_live_ncaa_state"):
            try:
                st = ncaa_core.build_live_ncaa_state(season_year, roster_overrides=roster_overrides_data)
                print(f"[{st.get('engine_version', 'v1.0')} NCAA Isolated Core] Ready: {len(st['ranked'])} FBS teams | Live Avg Total: {st['lg_tot']:.2f}")
                return st
            except Exception as e:
                print(f"[v1.0 NCAA Core Fallback Notice] {e} -- falling back to v250 NCAA.")
        if not HAS_V250_CORE:
            return None
        try:
            st = v250.build_live_ncaa_v250_state(season_year, roster_overrides=roster_overrides_data)
            print(f"[v250.1 NCAA Core] Ready: {len(st['ranked'])} FBS teams (Zero Tiers!) | Live Avg Total: {st['lg_tot']:.2f}")
            return st
        except Exception as e:
            print(f"[v250.1 NCAA Core Fallback Notice] {e}")
            return None

    # Pull live standings, nflverse, v250 NFL/NCAA cores, rankings, scores & odds concurrently!
    with ThreadPoolExecutor(max_workers=10) as pool:
        f_nv = pool.submit(fetch_nflverse_live_team_epa, season_year)
        f_v250_nfl = pool.submit(_safe_build_nfl_v250)
        f_v250_ncaa = pool.submit(_safe_build_ncaa_v250)
        f_nst = pool.submit(fetch_espn_standings, "NFL")
        f_cst = pool.submit(fetch_espn_standings, "NCAA")
        f_rk = pool.submit(fetch_espn_ncaa_rankings)
        f_sc = pool.submit(fetch_espn_scores)
        f_nodd = pool.submit(fetch_live_odds_for_sport, "americanfootball_nfl", "NFL", free_only)
        f_codd = pool.submit(fetch_live_odds_for_sport, "americanfootball_ncaaf", "NCAA", free_only)

        nflverse_epa = f_nv.result()
        nfl_v250_state = f_v250_nfl.result()
        ncaa_v250_state = f_v250_ncaa.result()
        if isinstance(nfl_v250_state, dict) and isinstance(nfl_v250_state.get("teams"), dict):
            _attach_league_unit_ranks(nfl_v250_state["teams"].values(), is_ncaa=False)
        if isinstance(ncaa_v250_state, dict) and isinstance(ncaa_v250_state.get("by_code"), dict):
            _attach_league_unit_ranks(ncaa_v250_state["by_code"].values(), is_ncaa=True)
        nfl_standings = f_nst.result()
        ncaa_standings = f_cst.result()
        ncaa_poll_map, live_ranked_ncaa = f_rk.result()
        espn_scores = f_sc.result()
        nfl_odds = f_nodd.result()
        ncaa_odds = f_codd.result()

    # Check both Odds API keys' remaining balances (0 credits) & merge theScore backup finals into espn_scores
    check_odds_api_key_balances()
    for _ts_lg in ("NFL", "NCAA"):
        _ts_f = THESCORE_FB_CACHE.get(_ts_lg) or fetch_thescore_football_feed(_ts_lg)
        _fin_map = (_ts_f or {}).get("finals_lookup") or {}
        _by_k = espn_scores.setdefault("__by_key__", {})
        for _fk, _flist in _fin_map.items():
            if _fk not in _by_k:
                _by_k[_fk] = list(_flist)
                espn_scores.setdefault(_fk, _flist[-1])

    # v250.7 100% AUTOMATED BOWL OPT-OUT / TRANSFER PORTAL / COACHING-CHANGE WIRE (zero manual editing!)
    if ncaa_odds and HAS_V250_CORE and ncaa_v250_state:
        try:
            auto_bowl_ov = fetch_auto_ncaa_bowl_intel(ncaa_odds, ncaa_v250_state=ncaa_v250_state, season_year=season_year, now_utc=now_utc, espn_scores=espn_scores)
            merged_ncaa_ov = dict(auto_bowl_ov.get("NCAA") or {})
            if isinstance(roster_overrides_data.get("NCAA"), dict):
                for _mk, _mv in roster_overrides_data["NCAA"].items():
                    if _mk and not str(_mk).startswith("_") and isinstance(_mv, dict):
                        merged_ncaa_ov[_mk] = _mv
            if merged_ncaa_ov and hasattr(v250, "apply_ncaa_overrides_to_state"):
                if HAS_NCAA_CORE and hasattr(ncaa_core, "apply_ncaa_overrides_to_state"):
                    ncaa_core.apply_ncaa_overrides_to_state(ncaa_v250_state, {"NCAA": merged_ncaa_ov})
                else:
                    v250.apply_ncaa_overrides_to_state(ncaa_v250_state, {"NCAA": merged_ncaa_ov})
        except Exception as _abw_err:
            print(f"[Auto Bowl Wire Notice] {_abw_err}")

    # Pass authoritative ESPN Group 80 FBS standings into SportsDataverse so FCS teams NEVER pollute FBS SOS!
    ncaa_sdv_epa = fetch_sportsdataverse_cfb_live_epa(season_year, fbs_standings_map=ncaa_standings)

    # Apply Upgrade #7: 6-Stage FBS Tiering (T1 1-35 exact; T2-T6 75/25 soft anchor)
    if ncaa_sdv_epa:
        apply_ncaa_six_stage_tiering(ncaa_sdv_epa, ncaa_poll_map)

    combined_odds = nfl_odds + ncaa_odds
    combined_odds.sort(key=lambda g: g.get("commence_time", ""))

    # Prefetch all outdoor stadium weather in 2 batched calls + upcoming NFL & Top-25 NCAA injuries concurrently
    home_metas_for_weather = []
    injury_event_tasks = []
    ranked_ncaa_set = set(live_ranked_ncaa or [])
    for game in combined_odds:
        lg = game.get("_league", "NFL")
        h_full = game.get("home_team", "")
        a_full = game.get("away_team", "")
        hm = get_team_meta(h_full, lg, nflverse_epa if lg == "NFL" else None, None if lg == "NFL" else ncaa_sdv_epa, nfl_standings if lg == "NFL" else ncaa_standings, None if lg == "NFL" else ncaa_poll_map)
        home_metas_for_weather.append(hm)
        am = get_team_meta(a_full, lg, nflverse_epa if lg == "NFL" else None, None if lg == "NFL" else ncaa_sdv_epa, nfl_standings if lg == "NFL" else ncaa_standings, None if lg == "NFL" else ncaa_poll_map)
        is_ranked_ncaa_match = (
            lg == "NCAA" and (
                (hm.get("poll_rank") and hm["poll_rank"] <= 25) or
                (am.get("poll_rank") and am["poll_rank"] <= 25) or
                (h_full in ranked_ncaa_set) or (a_full in ranked_ncaa_set)
            )
        )
        if lg == "NFL" or lg == "NCAA":
            c_str = game.get("commence_time", "")
            try:
                dt_u = datetime.strptime(c_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                if -timedelta(hours=4) <= (dt_u - now_utc) <= timedelta(days=8):
                    ev = lookup_espn_event(espn_scores, lg, am["code"], hm["code"], a_full, h_full, commence_str=c_str)
                    if ev and ev.get("event_id"):
                        injury_event_tasks.append((f"{lg}_{am['code']}_{hm['code']}", ev["event_id"], lg))
            except Exception:
                pass

    prefetch_all_stadium_weather(home_metas_for_weather)
    ts_venues_by_lg = {
        "NFL": (THESCORE_FB_CACHE.get("NFL") or {}).get("venue_lookup") or {},
        "NCAA": (THESCORE_FB_CACHE.get("NCAA") or {}).get("venue_lookup") or {},
    }
    venue_check_stats = {"MATCHED": 0, "OVERRIDE_VERIFIED": 0, "SINGLE_SOURCE": 0, "MISMATCH": 0}
    nws_wx_stats = {"nws_reconciled": 0, "om_only": 0, "metar_verified": 0, "sw_dry_holds": 0}
    active_nfl_codes = set()
    for _g_tx in nfl_odds:
        _hm_tx = get_team_meta(_g_tx.get("home_team", ""), "NFL")
        _am_tx = get_team_meta(_g_tx.get("away_team", ""), "NFL")
        if _hm_tx.get("code"):
            active_nfl_codes.add(_hm_tx["code"])
        if _am_tx.get("code"):
            active_nfl_codes.add(_am_tx["code"])

    prefetched_injuries = {}
    nfl_txn_map = {}
    with ThreadPoolExecutor(max_workers=11) as inj_pool:
        f_nfl_tx = inj_pool.submit(fetch_nfl_roster_transactions_and_depth, active_nfl_codes, now_utc) if active_nfl_codes else None
        fut_map = {k: inj_pool.submit(fetch_espn_game_injuries, eid, lg) for k, eid, lg in injury_event_tasks}
        for k, fut in fut_map.items():
            try:
                prefetched_injuries[k] = fut.result()
            except Exception:
                prefetched_injuries[k] = {}
        if f_nfl_tx is not None:
            try:
                nfl_txn_map = f_nfl_tx.result() or {}
            except Exception as _txe:
                print(f"[NFL Depth/Txn Notice] {_txe}")
                nfl_txn_map = {}

    old_payload = load_existing_payload()
    old_games = old_payload.get("games", []) if isinstance(old_payload.get("games"), list) else []
    old_games_by_id = {}
    for og in old_games:
        if isinstance(og, dict) and og.get("game_id"):
            old_games_by_id[og["game_id"]] = og

    games_slate = []
    seen_matchups = set()

    for game in combined_odds:
        game_league = game.get("_league", "NFL")
        home_full = game.get("home_team", "Unknown Home")
        away_full = game.get("away_team", "Unknown Away")

        if game_league == "NFL":
            home_meta = get_team_meta(home_full, "NFL", nflverse_epa, None, nfl_standings, None)
            away_meta = get_team_meta(away_full, "NFL", nflverse_epa, None, nfl_standings, None)
        else:
            home_meta = get_team_meta(home_full, "NCAA", None, ncaa_sdv_epa, ncaa_standings, ncaa_poll_map)
            away_meta = get_team_meta(away_full, "NCAA", None, ncaa_sdv_epa, ncaa_standings, ncaa_poll_map)

        home_code, away_code = home_meta["code"], away_meta["code"]

        matchup_pair = (game_league, tuple(sorted([home_code, away_code])))
        if matchup_pair in seen_matchups:
            continue
        seen_matchups.add(matchup_pair)
        base_gid = f"{game_league}_{away_code}_{home_code}_{season_year}"
        game_id = base_gid
        old_led_entries = (old_payload.get("historical_ledger") or {}).get("entries") or {}
        prev_e = old_led_entries.get(base_gid) or old_led_entries.get(f"{game_league}_{home_code}_{away_code}_{season_year}")
        if prev_e and prev_e.get("status") == "FINAL" and prev_e.get("commence_time") and game.get("commence_time"):
            try:
                prev_dt = datetime.strptime(prev_e["commence_time"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                cur_dt = datetime.strptime(game["commence_time"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                if abs((cur_dt - prev_dt).days) >= 5:
                    wk_num = max(1, ((cur_dt - datetime(season_year, 9, 2, tzinfo=timezone.utc)).days // 7) + 1)
                    game_id = f"{base_gid}_W{wk_num}"
            except Exception:
                pass

        commence_str = game.get("commence_time", "")
        espn_meta_v = lookup_espn_event(espn_scores, game_league, away_code, home_code, away_full, home_full, commence_str=commence_str) or {}
        espn_venue_info = {
            "neutral_site": bool(espn_meta_v.get("neutral_site", False)),
            "venue_name": espn_meta_v.get("venue_name", ""),
            "indoor": espn_meta_v.get("indoor"),
            "city": espn_meta_v.get("city", ""),
            "state": espn_meta_v.get("venue_state", ""),
            "country": espn_meta_v.get("country", ""),
        }
        neutral_ov = resolve_scraper_neutral_venue(espn_venue_info, game_league, away_code, home_code, commence_str)
        is_neutral_site = bool(neutral_ov and neutral_ov.get("neutral")) or bool(espn_venue_info["neutral_site"])
        venue_name = (neutral_ov.get("venue") if neutral_ov else "") or espn_venue_info.get("venue_name", "")

        venue_lat = neutral_ov["lat"] if neutral_ov else home_meta["lat"]
        venue_lon = neutral_ov["lon"] if neutral_ov else home_meta["lon"]
        venue_elev_m = neutral_ov["elev_m"] if neutral_ov else home_meta.get("elev_m", 0)
        venue_is_dome = neutral_ov["is_dome"] if neutral_ov else bool(home_meta.get("is_dome", False))
        venue_tz = neutral_ov.get("tz", home_meta["tz"]) if neutral_ov else home_meta["tz"]

        venue_check = cross_check_football_venue(
            game_league, away_code, home_code, away_full, home_full,
            espn_venue_info, neutral_ov, venue_name, ts_venues_by_lg.get(game_league)
        )
        venue_check_stats[venue_check["status"]] = venue_check_stats.get(venue_check["status"], 0) + 1

        travel_miles = calc_haversine_miles(away_meta["lat"], away_meta["lon"], venue_lat, venue_lon)
        tz_shift = 0 if is_neutral_site else (venue_tz - away_meta["tz"])

        kickoff_local_hour = 13
        is_upcoming_soon = False
        is_game_started = False
        if commence_str:
            try:
                dt_utc = datetime.strptime(commence_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                is_az_venue = (31.3 <= float(venue_lat) <= 37.0 and -114.8 <= float(venue_lon) <= -109.0)
                dst_offset = 1 if (is_us_dst_utc(dt_utc) and venue_tz not in (-10, -4) and not is_az_venue and home_code not in ("ARI", "ARIZ", "ASU")) else 0
                dt_local = dt_utc + timedelta(hours=venue_tz + dst_offset)
                kickoff_local_hour = dt_local.hour
                is_game_started = _is_inside_kick_lock_window(dt_utc, now_utc)
                is_upcoming_soon = (-timedelta(hours=4) <= (dt_utc - now_utc) <= timedelta(days=8))
            except Exception:
                pass

        espn_live_chk = espn_meta_v if espn_meta_v else lookup_espn_event(espn_scores, game_league, away_code, home_code, away_full, home_full, commence_str=commence_str)
        if espn_live_chk and (espn_live_chk.get("state") in ("in", "post") or espn_live_chk.get("completed")):
            is_game_started = True

        # T-3M PRE-GAME LOCK FIREWALL: Freeze cards 3 min before kickoff so mid-scrape straddles & halftime odds
        # NEVER overwrite pre-kickoff lines (with unordered old_games fallback)!
        if is_game_started:
            preserved_g = old_games_by_id.get(game_id) or old_games_by_id.get(f"{game_league}_{home_code}_{away_code}_{season_year}")
            if not preserved_g:
                _t_pair = (game_league, tuple(sorted((_norm_fb_code(away_code), _norm_fb_code(home_code)))))
                for _cand_og in old_games:
                    if not isinstance(_cand_og, dict):
                        continue
                    _c_pair = (_cand_og.get("league", "NFL"), tuple(sorted((_norm_fb_code(_cand_og.get("away_team", "")), _norm_fb_code(_cand_og.get("home_team", ""))))))
                    if _c_pair == _t_pair:
                        preserved_g = _cand_og
                        break
            if preserved_g:
                preserved_g = dict(preserved_g)
                preserved_g["is_card_locked"] = True
                if not preserved_g.get("locked_at_utc"):
                    _lk_gid, _lk_ent = _find_matching_ledger_entry(old_led_entries, game_league, away_code, home_code, commence_str, game_id)
                    preserved_g["locked_at_utc"] = ((_lk_ent or {}).get("pre_kick_snapshot") or {}).get("locked_at_utc") or now_iso
                games_slate.append(preserved_g)
                print(f"[PRE-GAME LOCK T-3m] Preserved locked pre-kickoff lines for live/imminent game {game_id}")
            else:
                print(f"[LIVE ODDS BLOCKED T-3m] Skipped un-locked in-progress/imminent game {game_id} to prevent live spread poisoning")
            continue

        # Pull live NFL & NCAA injury reports for upcoming week's games via ESPN event summary
        home_inj = {"qb_replacement_delta": 0.0, "lt_or_rb_pass_pro_out": False, "is_third_string_qb": False, "injuries_summary": []}
        away_inj = {"qb_replacement_delta": 0.0, "lt_or_rb_pass_pro_out": False, "is_third_string_qb": False, "injuries_summary": []}
        home_txn = nfl_txn_map.get(home_code, {}) if game_league == "NFL" else {}
        away_txn = nfl_txn_map.get(away_code, {}) if game_league == "NFL" else {}
        if is_upcoming_soon:
            inj_map = prefetched_injuries.get(f"{game_league}_{away_code}_{home_code}", {})
            if home_code in inj_map:
                home_inj = dict(inj_map[home_code])
            if away_code in inj_map:
                away_inj = dict(inj_map[away_code])
        if game_league == "NFL":
            for _tc_side, _inj_b, _tx_b in ((home_code, home_inj, home_txn), (away_code, away_inj, away_txn)):
                if _tx_b:
                    if _tx_b.get("ol_txn_out"):
                        _inj_b["lt_or_rb_pass_pro_out"] = True
                    if _tx_b.get("kicker_elevated") or _tx_b.get("kicker_active"):
                        _inj_b["kicker_repl_name"] = _tx_b.get("kicker_elevated") or _tx_b.get("kicker_active")
                    if _tx_b.get("qb_active"):
                        _inj_b["qb_repl_name"] = _tx_b.get("qb_active")
                    if _tx_b.get("qb_cleared"):
                        _inj_b["qb_replacement_delta"] = 0.0
                        _inj_b["qb_outs"] = []
                    _clr_pl = {normalize_team_key(x) for x in (_tx_b.get("cleared_players") or []) if x}
                    if _clr_pl:
                        _inj_b["all_player_outs"] = [
                            _po for _po in (_inj_b.get("all_player_outs") or [])
                            if normalize_team_key(_po.get("name") or "") not in _clr_pl
                        ]
                        _inj_b["injuries_summary"] = [
                            _is_s for _is_s in (_inj_b.get("injuries_summary") or [])
                            if not any(_cn in normalize_team_key(_is_s) for _cn in _clr_pl)
                        ]
                # QB1-ONLY SCRATCH GUARD: Never penalize a team -3.75 when an emergency QB2/QB3 (e.g., Carson Wentz) is OUT while QB1 (Kirk Cousins) is healthy!
                _q_outs = _inj_b.get("qb_outs") or []
                if _q_outs and float(_inj_b.get("qb_replacement_delta", 0.0) or 0.0) < 0.0:
                    _starter_cands = set()
                    if _tx_b and _tx_b.get("qb_depth1"):
                        _starter_cands.add(normalize_team_key(_tx_b["qb_depth1"]))
                    if nfl_v250_state and HAS_V250_CORE:
                        _tu_chk = (nfl_v250_state.get("teams") or {}).get(v250.map_code(_tc_side)) or {}
                        _st_nm = ((_tu_chk.get("qb") or {}).get("starter") or "").strip()
                        if _st_nm and _st_nm.lower() != "unknown":
                            _starter_cands.add(normalize_team_key(_st_nm))
                    if _starter_cands:
                        _matched_w = [w for (pnm, _st, w) in _q_outs if normalize_team_key(pnm) in _starter_cands]
                        if not _matched_w:
                            _inj_b["qb_replacement_delta"] = 0.0
                        else:
                            _inj_b["qb_replacement_delta"] = round(-min(4.0, max(_matched_w)), 2)

        # v250.11 DUAL-SOURCE KICKOFF WEATHER: Official NWS (api.weather.gov) + Open-Meteo Cross-Reference
        if HAS_V250_CORE:
            env_weather = v250.fetch_kickoff_hourly_weather(venue_lat, venue_lon, commence_str, elev_m=venue_elev_m, is_dome=venue_is_dome, home_code=("" if is_neutral_site else home_code))
        else:
            env_weather = fetch_live_stadium_weather(home_meta)
        if not env_weather.get("is_dome"):
            nws_kick_wx = fetch_nws_kickoff_hourly_weather(venue_lat, venue_lon, commence_str, now_utc=now_utc)
            local_metar_obs = fetch_local_metar_and_nws_alerts(venue_lat, venue_lon, commence_str, now_utc=now_utc)
            env_weather = reconcile_nws_and_open_meteo_weather(
                env_weather, nws_kick_wx, local_obs=local_metar_obs, venue_lat=venue_lat, venue_lon=venue_lon
            )
            if nws_kick_wx:
                nws_wx_stats["nws_reconciled"] += 1
            else:
                nws_wx_stats["om_only"] += 1
            if local_metar_obs:
                nws_wx_stats["metar_verified"] += 1
                if str((env_weather.get("weather_crosscheck") or {}).get("metar_status") or "").startswith("SW_DRY_"):
                    nws_wx_stats["sw_dry_holds"] += 1
        env_weather["neutral_site"] = is_neutral_site
        wind_mph = 0.0 if env_weather.get("is_dome") else float(env_weather.get("eff_wind_mph", env_weather.get("wind_mph", 0.0)))

        abs_tz = abs(tz_shift)
        omega_dir = 1.35 if tz_shift > 0 else (0.85 if tz_shift < 0 else 1.0)
        body_clock = kickoff_local_hour - tz_shift
        trough_pen = max(0.0, 13.0 - body_clock) if abs_tz > 0 else 0.0
        phi_circ = 0.0 if is_neutral_site else round(0.45 * (abs_tz * omega_dir * math.exp(-0.35 * 1.0)) + (0.30 * trough_pen), 3)

        hfa_base = 0.0 if is_neutral_site else (NCAA_HFA_BASE if game_league == "NCAA" else PI_OVER_PHI_HFA)

        # Baseline fallback fair spread & M11/M12 physics
        epa_diff = away_meta["epa"] - home_meta["epa"]
        delta_to = 0.50 * (away_meta["to_reg"] - home_meta["to_reg"])
        injury_diff = away_inj["qb_replacement_delta"] - home_inj["qb_replacement_delta"]
        ol_diff = (-0.50 if away_inj.get("lt_or_rb_pass_pro_out") else 0.0) - (-0.50 if home_inj.get("lt_or_rb_pass_pro_out") else 0.0)
        psi_11_12 = calc_coupled_balls_deep_psi(home_meta, away_meta, env_weather)
        elev_info = calc_ten_zone_elevation(env_weather, away_meta.get("elev_m", 150), home_elev_m=home_meta.get("elev_m", 150), is_neutral=is_neutral_site)

        fair_home_tip = round((GOLDEN_PLAY_SCALER * epa_diff) + delta_to + injury_diff + ol_diff - hfa_base - phi_circ, 2)

        week1_ref = datetime(season_year, 9, 2, tzinfo=timezone.utc)
        cur_wk_est = max(1, ((now_utc - week1_ref).days // 7) + 1)
        is_late_season_flag = bool(cur_wk_est >= 12)
        active_qb_out_cnt = (1 if home_inj["qb_replacement_delta"] <= -2.0 else 0) + (1 if away_inj["qb_replacement_delta"] <= -2.0 else 0)
        weather_tot_drag = float(env_weather.get("smooth_wind_drag")) if (HAS_V250_CORE and env_weather.get("smooth_wind_drag") is not None) else calc_m7_weather_total_drag(env_weather, game_league, active_qb_out_cnt=active_qb_out_cnt, is_late_season=is_late_season_flag)

        props_board = []
        v250_res = None
        proj_total_tip_final = None
        rest_diff_val = 0
        short_week_val = 0
        book = next((b for b in game.get("bookmakers", []) if b["key"] == "fanduel"), None) or \
               next((b for b in game.get("bookmakers", []) if b["key"] == "draftkings"), None) or \
               (game.get("bookmakers")[0] if game.get("bookmakers") else None)

        if book:
            vegas_home_sp = None
            vegas_tot_ref = None
            spread_market = next((m for m in book.get("markets", []) if m["key"] == "spreads"), None)
            total_market = next((m for m in book.get("markets", []) if m["key"] == "totals"), None)

            if spread_market:
                for o_chk in spread_market.get("outcomes", []):
                    if o_chk.get("name") == home_full:
                        vegas_home_sp = float(o_chk.get("point", 0.0))
                    elif o_chk.get("name") == away_full and vegas_home_sp is None:
                        vegas_home_sp = -float(o_chk.get("point", 0.0))
            if total_market:
                ov_chk = next((o for o in total_market.get("outcomes", []) if o.get("name") == "Over"), None)
                if ov_chk and ov_chk.get("point") is not None:
                    vegas_tot_ref = float(ov_chk.get("point"))

            # v250.1 LOCKED PURE-FOOTBALL ENGINE EVALUATION (NFL Position-Units + T3 Totals | NCAA Zero-Tier Ridge)
            is_top25_game = bool(
                game_league == "NCAA" and (
                    (home_meta.get("poll_rank") and home_meta["poll_rank"] <= 25) or
                    (away_meta.get("poll_rank") and away_meta["poll_rank"] <= 25) or
                    (home_full in ranked_ncaa_set) or (away_full in ranked_ncaa_set)
                )
            )
            _prev_g_pre = old_games_by_id.get(game_id) or old_games_by_id.get(f"{game_league}_{home_code}_{away_code}_{season_year}") or {}
            _pre_open_hsp = _prev_g_pre.get("opening_home_spread")
            if _pre_open_hsp is None and _prev_g_pre.get("v250_model"):
                _pre_open_hsp = (_prev_g_pre["v250_model"] or {}).get("vegas_home_sp")
            if game_league == "NCAA" and ncaa_v250_state and vegas_home_sp is not None and _pre_open_hsp is not None:
                _ov_map_pre = ncaa_v250_state.get("bowl_overrides") or {}
                _mc_pre = ncaa_core.map_code if HAS_NCAA_CORE else (v250.map_code if HAS_V250_CORE else (lambda s: str(s or "").upper()))
                _nn_pre = ncaa_core.norm_name if HAS_NCAA_CORE else (v250.norm_name if HAS_V250_CORE else (lambda s: re.sub(r"[^a-z0-9]", "", str(s or "").lower())))
                _st_to_home = round(float(_pre_open_hsp) - float(vegas_home_sp), 2)
                _st_to_away = round(-_st_to_home, 2)
                for _sc_s, _sf_s, _st_tw, _inj_s in (
                    (home_code, home_full, _st_to_home, home_inj),
                    (away_code, away_full, _st_to_away, away_inj),
                ):
                    _s_ov = _ov_map_pre.get(f"code:{_mc_pre(_sc_s)}") or _ov_map_pre.get(f"name:{_nn_pre(_sf_s)}")
                    if isinstance(_s_ov, dict) and float(_s_ov.get("qb_delta_pts", 0.0) or 0.0) <= -3.0 and (not _s_ov.get("qb_verified_recent")) and _st_tw >= 1.5:
                        _s_ov["qb_delta_pts"] = 0.0
                        _s_ov["qb_cleared"] = True
                        _inj_s["qb_replacement_delta"] = 0.0
                        _s_ov["note"] = f"{_s_ov.get('note', '')} | MKT-SANITY: stale QB1 shock cleared (Vegas steamed {_st_tw:+.1f} toward {_sc_s})".strip(" |")
                        print(f"[Market-Sanity QB1 Guard] Cleared stale QB1 dock on {_sc_s} (Vegas moved {_st_tw:+.1f} pts toward {_sc_s})")
            elif game_league == "NFL" and vegas_home_sp is not None and _pre_open_hsp is not None:
                _st_to_home_n = round(float(_pre_open_hsp) - float(vegas_home_sp), 2)
                _st_to_away_n = round(-_st_to_home_n, 2)
                for _sc_n, _st_tw_n, _inj_n, _tx_n in (
                    (home_code, _st_to_home_n, home_inj, home_txn),
                    (away_code, _st_to_away_n, away_inj, away_txn),
                ):
                    if float(_inj_n.get("qb_replacement_delta", 0.0) or 0.0) <= -3.0 and (not (_tx_n or {}).get("qb_verified_recent")) and _st_tw_n >= 1.5:
                        _inj_n["qb_replacement_delta"] = 0.0
                        _inj_n["qb_outs"] = []
                        if isinstance(_tx_n, dict):
                            _tx_n["qb_cleared"] = True
                            _tx_n["qb_cleared_note"] = f"MKT-SANITY: stale QB1 shock cleared (Vegas steamed {_st_tw_n:+.1f} toward {_sc_n})"
                        print(f"[NFL Market-Sanity QB1 Guard] Cleared stale QB1 dock on {_sc_n} (Vegas moved {_st_tw_n:+.1f} pts toward {_sc_n})")
            if HAS_V250_CORE and vegas_home_sp is not None and vegas_tot_ref is not None:
                try:
                    if game_league == "NFL" and nfl_v250_state:
                        _nfl_eval_fn = nfl_core.evaluate_nfl_game if (HAS_NFL_CORE and nfl_v250_state.get("engine_version", "").startswith(("v251", "v252", "v253"))) else v250.evaluate_nfl_game_v250
                        v250_res = _nfl_eval_fn(
                            nfl_v250_state, away_code, home_code, vegas_home_sp, vegas_tot_ref, env_weather,
                            neutral=is_neutral_site,
                            espn_home_qb_delta=home_inj["qb_replacement_delta"],
                            espn_away_qb_delta=away_inj["qb_replacement_delta"],
                            espn_home_k_info=home_inj,
                            espn_away_k_info=away_inj,
                            espn_home_txn_info=home_txn,
                            espn_away_txn_info=away_txn,
                        )
                    elif game_league == "NCAA" and ncaa_v250_state:
                        if HAS_NCAA_CORE and hasattr(ncaa_core, "evaluate_ncaa_game") and str(ncaa_v250_state.get("engine_version", "")).startswith("v1."):
                            _nc_is_bowl = is_ncaa_bowl_window(commence_str, is_neutral_site=is_neutral_site)
                            _nc_h_rk = int(home_meta.get("poll_rank") or (15 if home_full in ranked_ncaa_set else 99))
                            _nc_a_rk = int(away_meta.get("poll_rank") or (15 if away_full in ranked_ncaa_set else 99))
                            _nc_bowl_hl = str(espn_meta_v.get("bowl_headline") or espn_meta_v.get("event_name") or "").strip()
                            _nc_both_t15 = bool(_nc_h_rk <= 15 and _nc_a_rk <= 15)
                            v250_res = ncaa_core.evaluate_ncaa_game(
                                ncaa_v250_state, away_code, home_code, vegas_home_sp, vegas_tot_ref, env_weather,
                                is_top25=is_top25_game, neutral=is_neutral_site, away_tz_shift=tz_shift,
                                away_name=away_full, home_name=home_full,
                                espn_home_qb_delta=home_inj["qb_replacement_delta"],
                                espn_away_qb_delta=away_inj["qb_replacement_delta"],
                                espn_home_k_info=home_inj,
                                espn_away_k_info=away_inj,
                                home_elev_m=home_meta.get("elev_m", 150),
                                away_elev_m=away_meta.get("elev_m", 150),
                                is_bowl=_nc_is_bowl,
                                is_ny6_cfp=bool(_nc_is_bowl and _nc_both_t15),
                                bowl_headline=_nc_bowl_hl,
                                home_rank=_nc_h_rk,
                                away_rank=_nc_a_rk,
                            )
                        else:
                            v250_res = v250.evaluate_ncaa_game_v250(
                                ncaa_v250_state, away_code, home_code, vegas_home_sp, vegas_tot_ref, env_weather,
                                is_top25=is_top25_game, neutral=is_neutral_site, away_tz_shift=tz_shift,
                                away_name=away_full, home_name=home_full,
                                espn_home_qb_delta=home_inj["qb_replacement_delta"],
                                espn_away_qb_delta=away_inj["qb_replacement_delta"],
                                espn_home_k_info=home_inj,
                                espn_away_k_info=away_inj,
                                home_elev_m=home_meta.get("elev_m", 150),
                                away_elev_m=away_meta.get("elev_m", 150),
                            )
                except Exception as _v250_eval_err:
                    print(f"[v250 Eval Notice {game_id}] {_v250_eval_err}")
                    v250_res = None

            _is_ncaa_bowl_g = bool(game_league == "NCAA" and is_ncaa_bowl_window(commence_str, is_neutral_site=is_neutral_site))
            _is_non_cfp_bowl_g = bool(_is_ncaa_bowl_g and (not is_top25_game))
            _ncaa_ov_map_live = (ncaa_v250_state.get("bowl_overrides") or {}) if (game_league == "NCAA" and ncaa_v250_state) else {}
            _ov_mc = (ncaa_core.map_code if HAS_NCAA_CORE else (v250.map_code if HAS_V250_CORE else (lambda s: str(s or "").upper())))
            _ov_nn = (ncaa_core.norm_name if HAS_NCAA_CORE else (v250.norm_name if HAS_V250_CORE else (lambda s: re.sub(r"[^a-z0-9]", "", str(s or "").lower()))))
            _home_bowl_ov = (_ncaa_ov_map_live.get(f"code:{_ov_mc(home_code)}") or _ncaa_ov_map_live.get(f"name:{_ov_nn(home_full)}") or {}) if _ncaa_ov_map_live else {}
            _away_bowl_ov = (_ncaa_ov_map_live.get(f"code:{_ov_mc(away_code)}") or _ncaa_ov_map_live.get(f"name:{_ov_nn(away_full)}") or {}) if _ncaa_ov_map_live else {}
            _bowl_guard_alert_note = ""
            _optout_baked_flag = False

            if v250_res:
                fair_home_tip = float(v250_res["fair_home_sp"])
                proj_total_tip_final = float(v250_res["fair_tot"])
                weather_tot_drag = float(v250_res.get("smooth_wind_drag", weather_tot_drag))
                rest_diff_val = int(v250_res.get("rest_diff", 0))
                short_week_val = int(v250_res.get("short_week_flag", 0))
                _optout_baked_flag = bool(v250_res.get("optout_baked_in", True))
            elif game_league == "NCAA" and (_home_bowl_ov or _away_bowl_ov):
                # Fallback safety: NEVER emit a pre-opt-out ghost line even if a team fell out of ncaa_v250_state!
                _fb_h_ro = float(_home_bowl_ov.get("roster_optout_pts", 0.0) or 0.0)
                _fb_a_ro = float(_away_bowl_ov.get("roster_optout_pts", 0.0) or 0.0)
                _fb_h_qb = float(_home_bowl_ov.get("qb_delta_pts", 0.0) or 0.0)
                _fb_a_qb = float(_away_bowl_ov.get("qb_delta_pts", 0.0) or 0.0)
                _fb_net_home_edge = (_fb_h_ro + _fb_h_qb) - (_fb_a_ro + _fb_a_qb)
                # Negative net_home_edge hurts HOME -> adds positive spread points to fair_home_tip (moves HOME toward underdog)
                fair_home_tip = round(fair_home_tip - _fb_net_home_edge, 2)
                _optout_baked_flag = True

            fair_home_bd = calc_report_calibrated_bd_spread(
                fair_home_tip, vegas_home_sp if vegas_home_sp is not None else fair_home_tip, home_meta, away_meta,
                injury_diff, psi_11_12, elev_info, kickoff_local_hour, game_league
            )
            # Zero-cost Opening Line & Reverse-Steam Tracker (preserves first-seen line across scrapes)
            _prev_g_open = old_games_by_id.get(game_id) or old_games_by_id.get(f"{game_league}_{home_code}_{away_code}_{season_year}") or {}
            _open_home_sp = _prev_g_open.get("opening_home_spread")
            if _open_home_sp is None and _prev_g_open.get("v250_model"):
                _open_home_sp = (_prev_g_open["v250_model"] or {}).get("vegas_home_sp")
            if _open_home_sp is None and vegas_home_sp is not None:
                _open_home_sp = float(vegas_home_sp)
            _open_tot = _prev_g_open.get("opening_total")
            if _open_tot is None and _prev_g_open.get("v250_model"):
                _open_tot = (_prev_g_open["v250_model"] or {}).get("vegas_tot")
            if _open_tot is None and vegas_tot_ref is not None:
                _open_tot = float(vegas_tot_ref)
            _steam_against_home = round(float(vegas_home_sp) - float(_open_home_sp), 2) if (vegas_home_sp is not None and _open_home_sp is not None) else 0.0
            _steam_against_away = round(-_steam_against_home, 2)

            if spread_market:
                if vegas_home_sp is None:
                    vegas_home_sp = fair_home_tip
                for out in spread_market.get("outcomes", []):
                    point = float(out.get("point", 0.0))
                    price = int(out.get("price", -110))
                    team_name = out.get("name")
                    is_away = (team_name == away_full)
                    t_code = away_code if is_away else home_code
                    opp_code = home_code if is_away else away_code
                    prefix = "@" if is_away else "vs"

                    model_tip_spread = round(-fair_home_tip if is_away else fair_home_tip, 2)
                    model_bd_spread = round(-fair_home_bd if is_away else fair_home_bd, 2)

                    tip_edge_pts = point - model_tip_spread
                    bd_edge_pts = point - model_bd_spread

                    lg_eng = get_dedicated_engine(game_league)
                    _sp_platt_l = _f(v250_res.get("sp_platt_lambda"), 1.0) if (v250_res and str(v250_res.get("engine_version", "")).startswith(("v253", "v1."))) else 1.0
                    if game_league in ("NFL", "NCAA") and v250_res and v250_res.get("sp_win_prob") is not None and str(v250_res.get("engine_version", "")).startswith(("v253", "v1.")):
                        _v253_sp_p = float(v250_res["sp_win_prob"])
                        win_prob_tip = _v253_sp_p if tip_edge_pts >= 0.0 else round(1.0 - _v253_sp_p, 4)
                        if abs(bd_edge_pts - tip_edge_pts) < 1e-4:
                            win_prob_bd = win_prob_tip
                        else:
                            _p_tip_curve = _calc_platt_prob(tip_edge_pts, lg_eng.logistic_k, _sp_platt_l)
                            _p_bd_curve = _calc_platt_prob(bd_edge_pts, lg_eng.logistic_k, _sp_platt_l)
                            win_prob_bd = max(0.01, min(0.99, win_prob_tip + (_p_bd_curve - _p_tip_curve)))
                    else:
                        win_prob_tip = lg_eng.win_prob(tip_edge_pts)
                        win_prob_bd = lg_eng.win_prob(bd_edge_pts)

                    ev_tip = calc_ev_pct(win_prob_tip, price)
                    ev_bd = calc_ev_pct(win_prob_bd, price)
                    key_alt = lg_eng.key_alt(point, model_bd_spread, price)
                    sp_div_quarantined = bool(v250_res and v250_res.get("divergence_quarantined"))
                    # v253.8 TOL@GASO BADGE-SIDE LOCK: Lock ALL Spread badges strictly to v250_res["pick_home"]
                    # so a 0.0 tie or rounding boundary can NEVER bleed a badge onto the opposing side!
                    if v250_res and ("pick_home" in v250_res):
                        is_model_side = (bool(v250_res["pick_home"]) == (not is_away))
                    else:
                        is_model_side = (tip_edge_pts > 0.0) or (tip_edge_pts == 0.0 and not is_away)
                    _sp_conv_tier_out = (v250_res.get("sp_conv_tier", "") if (v250_res and is_model_side) else "")
                    _sp_conv_lbl_out = (v250_res.get("sp_conv_label", "") if (v250_res and is_model_side) else "")
                    if sp_div_quarantined:
                        badge = "DIVERGENCE"
                    elif v250_res:
                        if is_model_side and v250_res["sp_tier"] == "SMASH":
                            badge = "SMASH"
                        elif (not is_model_side) and ev_tip <= -19.0:
                            badge = "PASS"
                        else:
                            badge = "TOO_CLOSE"
                    else:
                        badge = "SMASH" if ev_tip >= SMASH_EV_THRESHOLD else ("PASS" if ev_tip <= -19.0 else "TOO_CLOSE")

                    _sp_is_dia_out = bool(v250_res and is_model_side and v250_res.get("sp_is_diamond"))
                    _sp_is_gm_out = bool(v250_res and is_model_side and v250_res.get("sp_is_gold_mine"))
                    _sp_is_ax_out = bool(v250_res and is_model_side and v250_res.get("sp_is_apex_stack"))
                    # v253.1 NON-CFP BOWL UNDERDOG SPREAD SMASH GUARDRAIL
                    if game_league == "NCAA" and _is_non_cfp_bowl_g and badge == "SMASH" and point > 0.0:
                        _side_stm = _steam_against_away if is_away else _steam_against_home
                        _side_inj = away_inj if is_away else home_inj
                        _side_bov = _away_bowl_ov if is_away else _home_bowl_ov
                        _v_sp_g, _, _g_code, _g_lbl = evaluate_ncaa_bowl_dog_guard(
                            True, True, point, None, abs(tip_edge_pts), _side_stm, _side_inj, _side_bov
                        )
                        if _v_sp_g:
                            badge = "TOO_CLOSE"
                            _sp_is_dia_out = False
                            _sp_is_gm_out = False
                            _sp_is_ax_out = False
                            _sp_conv_tier_out = _g_code
                            _sp_conv_lbl_out = _g_lbl
                            _bowl_guard_alert_note = _g_lbl
                            # v254.3 Single-Source Sync: mirror BOWL_DOG_GUARD onto v250_res (preserve pre-guard audit fields)
                            if isinstance(v250_res, dict):
                                v250_res.setdefault("sp_pre_guard_tier", v250_res.get("sp_tier", ""))
                                v250_res.setdefault("sp_pre_guard_conv_tier", v250_res.get("sp_conv_tier", ""))
                                v250_res.setdefault("sp_pre_guard_conv_label", v250_res.get("sp_conv_label", ""))
                                v250_res["bowl_dog_guard"] = True
                                v250_res["sp_tier"] = "TOO_CLOSE"
                                v250_res["sp_is_diamond"] = False
                                v250_res["sp_is_gold_mine"] = False
                                v250_res["sp_is_apex_stack"] = False
                                v250_res["sp_conv_tier"] = _g_code
                                v250_res["sp_conv_label"] = _g_lbl

                    props_board.append({
                        "player": f"{t_code} Spread ({'+' if point > 0 else ''}{point}) ({t_code} {prefix} {opp_code})",
                        "market_type": "spread",
                        "model_win_prob": round(win_prob_tip, 4),
                        "projected_mean_mu": model_tip_spread,
                        "balls_deep_proj": model_bd_spread,
                        "balls_deep_win_prob": round(win_prob_bd, 4),
                        "ev_pct": ev_tip,
                        "balls_deep_ev_pct": ev_bd,
                        "key_alt_line": key_alt["alt_line"],
                        "key_alt_odds": key_alt["alt_odds"],
                        "key_alt_label": key_alt["alt_str"],
                        "key_alt_note": key_alt["key_label"],
                        "key_alt_mer": key_alt["mer"],
                        "key_alt_win_pct": key_alt["alt_win_pct"],
                        "key_alt_ev_pct": key_alt["alt_ev_pct"],
                        "bd_alt_label": f"Alt {'+' if (math.floor(point - 3.0) + 0.5) > 0 else ''}{(math.floor(point - 3.0) + 0.5):.1f} (+145)",
                        "bd_alt_ev_pct": calc_ev_pct(lg_eng.win_prob((math.floor(point - 3.0) + 0.5) - model_bd_spread), 145),
                        "tier2_line": key_alt["tier2_line"],
                        "tier2_mode": key_alt["tier2_mode"],
                        "tier2_label": key_alt["tier2_label"],
                        "tier2_approved": key_alt["tier2_approved"],
                        "tier_badge": badge,
                        "is_diamond": _sp_is_dia_out,
                        "is_gold_mine": _sp_is_gm_out,
                        "gold_mine_tier": (v250_res.get("sp_gold_mine_tier", "") if _sp_is_gm_out else ""),
                        "gold_mine_label": (v250_res.get("sp_gold_mine_label", "") if _sp_is_gm_out else ""),
                        "gold_mine_meta": (v250_res.get("sp_gold_mine_meta") if _sp_is_gm_out else None),
                        "is_apex_stack": _sp_is_ax_out,
                        "apex_tier": (v250_res.get("sp_apex_tier", "") if _sp_is_ax_out else ""),
                        "apex_label": (v250_res.get("sp_apex_label", "") if _sp_is_ax_out else ""),
                        "apex_meta": (v250_res.get("sp_apex_meta") if _sp_is_ax_out else None),
                        "apex_layers": (int(v250_res.get("sp_apex_layers", 0) or 0) if _sp_is_ax_out else 0),
                        "conv_tier": _sp_conv_tier_out,
                        "conv_label": _sp_conv_lbl_out,
                        "eb_stake_cap": (v250_res.get("sp_eb_cap_mult", 1.0) if (v250_res and is_model_side) else 1.0),
                        "divergence_quarantined": sp_div_quarantined,
                        "flagship_slot": "",
                        "projected_variance_sigma2": 0,
                        "base_line": point,
                        "base_odds_over": price,
                        "base_odds_under": -110,
                        "alt_line": point - 2.5,
                        "alt_odds_over": 145
                    })

            if total_market:
                over_out = next((o for o in total_market.get("outcomes", []) if o.get("name") == "Over"), None)
                under_out = next((o for o in total_market.get("outcomes", []) if o.get("name") == "Under"), None)
                if over_out and under_out:
                    t_point = float(over_out.get("point", 0.0))
                    o_price = int(over_out.get("price", -110))
                    u_price = int(under_out.get("price", -110))

                    has_backup_qb = bool(home_inj["qb_replacement_delta"] <= -2.0 or away_inj["qb_replacement_delta"] <= -2.0)
                    proj_total_tip = proj_total_tip_final if proj_total_tip_final is not None else calc_independent_total_tip(home_meta, away_meta, game_league, wind_mph, weather_total_drag=weather_tot_drag)
                    proj_total_tip_final = proj_total_tip
                    reg_tot = get_dedicated_engine(game_league).safe_total(t_point, proj_total_tip, env_weather, tz_shift, elev_info, has_backup_qb)
                    proj_total_bd = reg_tot["balls_deep_total"]

                    is_under = proj_total_tip < t_point
                    is_under_bd = (reg_tot["safe_dir"] == "U")
                    active_price = u_price if is_under else o_price
                    bd_price = u_price if is_under_bd else o_price

                    total_diff_tip = abs(proj_total_tip - t_point)
                    total_diff_bd = abs(proj_total_bd - t_point)

                    lg_tot_eng = get_dedicated_engine(game_league)
                    _tot_platt_l = _f(v250_res.get("tot_platt_lambda"), 1.0) if (v250_res and str(v250_res.get("engine_version", "")).startswith(("v253", "v1."))) else 1.0
                    if game_league in ("NFL", "NCAA") and v250_res and v250_res.get("tot_win_prob") is not None and str(v250_res.get("engine_version", "")).startswith(("v253", "v1.")):
                        calc_prob_tip = max(0.50, float(v250_res["tot_win_prob"]))
                        if abs(total_diff_bd - total_diff_tip) < 1e-4:
                            calc_prob_bd = calc_prob_tip
                        else:
                            _pt_tip_c = _calc_platt_prob(total_diff_tip, lg_tot_eng.total_logistic_k, _tot_platt_l)
                            _pt_bd_c = _calc_platt_prob(total_diff_bd, lg_tot_eng.total_logistic_k, _tot_platt_l)
                            calc_prob_bd = max(0.50, min(0.99, calc_prob_tip + (_pt_bd_c - _pt_tip_c)))
                    else:
                        calc_prob_tip = max(0.50, lg_tot_eng.total_win_prob(total_diff_tip))
                        calc_prob_bd = max(0.50, lg_tot_eng.total_win_prob(total_diff_bd))

                    ev_tip = calc_ev_pct(calc_prob_tip, active_price)
                    ev_bd = calc_ev_pct(calc_prob_bd, bd_price)
                    tot_div_quarantined = bool(v250_res and v250_res.get("tot_divergence_quarantined"))
                    if tot_div_quarantined:
                        badge = "DIVERGENCE"
                    elif v250_res:
                        badge = "SMASH" if v250_res["tot_tier"] == "SMASH" else ("PASS" if ev_tip <= -19.0 else "TOO_CLOSE")
                    else:
                        badge = "SMASH" if ev_tip >= SMASH_EV_THRESHOLD else ("PASS" if ev_tip <= -19.0 else "TOO_CLOSE")

                    props_board.append({
                        "player": f"{away_code}@{home_code} Total ({'U' if is_under else 'O'} {t_point}) ({away_code} @ {home_code})",
                        "market_type": "total",
                        "direction": "U" if is_under else "O",
                        "tip_direction": "U" if is_under else "O",
                        "model_win_prob": round(calc_prob_tip, 4),
                        "projected_mean_mu": proj_total_tip,
                        "balls_deep_proj": proj_total_bd,
                        "balls_deep_win_prob": round(calc_prob_bd, 4),
                        "ev_pct": ev_tip,
                        "balls_deep_ev_pct": ev_bd,
                        "total_regime": reg_tot["regime"],
                        "key_alt_line": reg_tot["safe_line"],
                        "key_alt_dir": reg_tot["safe_dir"],
                        "key_alt_odds": reg_tot["safe_odds"],
                        "key_alt_label": reg_tot["safe_label"],
                        "key_alt_win_pct": reg_tot["safe_win_pct"],
                        "key_alt_ev_pct": reg_tot["safe_ev_pct"],
                        "bd_alt_label": f"Alt {reg_tot['safe_dir']} {((math.floor(t_point - 3.0) + 0.5) if reg_tot['safe_dir'] == 'U' else (math.floor(t_point + 3.0) + 0.5)):.1f} (+155)",
                        "bd_alt_ev_pct": calc_ev_pct(lg_tot_eng.total_win_prob((((math.floor(t_point - 3.0) + 0.5) - proj_total_bd) if reg_tot['safe_dir'] == 'U' else (proj_total_bd - (math.floor(t_point + 3.0) + 0.5)))), 155),
                        "tier_badge": badge,
                        "is_diamond": bool(v250_res and v250_res.get("tot_is_diamond")),
                        "is_gold_mine": bool(v250_res and v250_res.get("tot_is_gold_mine")),
                        "gold_mine_tier": (v250_res.get("tot_gold_mine_tier", "") if (v250_res and v250_res.get("tot_is_gold_mine")) else ""),
                        "gold_mine_label": (v250_res.get("tot_gold_mine_label", "") if (v250_res and v250_res.get("tot_is_gold_mine")) else ""),
                        "gold_mine_meta": (v250_res.get("tot_gold_mine_meta") if (v250_res and v250_res.get("tot_is_gold_mine")) else None),
                        "is_apex_stack": bool(v250_res and v250_res.get("tot_is_apex_stack")),
                        "apex_tier": (v250_res.get("tot_apex_tier", "") if (v250_res and v250_res.get("tot_is_apex_stack")) else ""),
                        "apex_label": (v250_res.get("tot_apex_label", "") if (v250_res and v250_res.get("tot_is_apex_stack")) else ""),
                        "apex_meta": (v250_res.get("tot_apex_meta") if (v250_res and v250_res.get("tot_is_apex_stack")) else None),
                        "apex_layers": (int(v250_res.get("tot_apex_layers", 0) or 0) if (v250_res and v250_res.get("tot_is_apex_stack")) else 0),
                        "conv_tier": (v250_res.get("tot_conv_tier", "") if v250_res else ""),
                        "conv_label": (v250_res.get("tot_conv_label", "") if v250_res else ""),
                        "eb_stake_cap": (v250_res.get("tot_eb_cap_mult", 1.0) if v250_res else 1.0),
                        "divergence_quarantined": tot_div_quarantined,
                        "flagship_slot": "",
                        "projected_variance_sigma2": 0,
                        "base_line": t_point,
                        "base_odds_over": active_price,
                        "base_odds_under": o_price if is_under else u_price,
                        "alt_line": t_point - 3.5 if is_under else t_point + 3.5,
                        "alt_odds_over": 155
                    })

            h2h_market = next((m for m in book.get("markets", []) if m["key"] == "h2h"), None)
            if h2h_market:
                h2h_outs = h2h_market.get("outcomes", [])
                home_ml_out = next((o for o in h2h_outs if o.get("name") == home_full), None)
                away_ml_out = next((o for o in h2h_outs if o.get("name") == away_full), None)
                if home_ml_out and away_ml_out:
                    h_ml_px = int(home_ml_out.get("price", -110))
                    a_ml_px = int(away_ml_out.get("price", -110))
                    lg_ml_eng = get_dedicated_engine(game_league)
                    for is_away_ml, ml_code, ml_opp, ml_px, opp_px in [
                        (False, home_code, away_code, h_ml_px, a_ml_px),
                        (True, away_code, home_code, a_ml_px, h_ml_px)
                    ]:
                        model_tip_sp = round(-fair_home_tip if is_away_ml else fair_home_tip, 2)
                        model_bd_sp = round(-fair_home_bd if is_away_ml else fair_home_bd, 2)
                        is_dog = bool(ml_px > 0)
                        ml_is_diamond = False
                        ml_is_fav_anchor = False
                        ml_anchor_vehicles = []
                        ml_conv_tier = ""
                        ml_conv_label = ""
                        if game_league == "NFL" and HAS_NFL_CORE and v250_res and hasattr(nfl_core, "evaluate_nfl_ml_side") and v250_res.get("fair_home_c4") is not None:
                            _v_h_sp_ml = float(vegas_home_sp if vegas_home_sp is not None else fair_home_tip)
                            _ml_sp_e = (float(v250_res["fair_home_c4"]) - _v_h_sp_ml) if is_away_ml else (_v_h_sp_ml - float(v250_res["fair_home_c4"]))
                            _ml_ub = v250_res.get("unit_breakdown") or {}
                            _ml_has_clf = bool(_ml_ub.get("has_roster_cliff")) and (_ml_sp_e >= 0.0)
                            _ml_v252 = nfl_core.evaluate_nfl_ml_side(
                                v250_res["fair_home_c4"], v250_res.get("fair_home_b0", fair_home_tip),
                                is_away_ml, ml_px,
                                regime=v250_res.get("nfl_regime", "R2_CORE"),
                                is_rest_risk=bool(v250_res.get("w17_18_rest_guard", False)),
                                is_div_quar=bool(v250_res.get("divergence_quarantined", False)),
                                sp_edge_side=_ml_sp_e,
                                has_roster_cliff=_ml_has_clf,
                            )
                            ml_prob_tip = _ml_v252["prob"]
                            ml_prob_bd = lg_ml_eng.ml_win_prob(0.0 - model_bd_sp) if hasattr(lg_ml_eng, "ml_win_prob") else lg_ml_eng.win_prob(0.0 - model_bd_sp)
                            ml_ev_tip = _ml_v252["ev_pct"]
                            ml_ev_bd = calc_ev_pct(ml_prob_bd, ml_px)
                            ml_badge = _ml_v252["tier"]
                            ml_is_diamond = _ml_v252["is_diamond"]
                            ml_is_fav_anchor = _ml_v252["is_fav_anchor"]
                            ml_anchor_vehicles = list(_ml_v252.get("anchor_vehicles") or [])
                            ml_conv_tier = _ml_v252["conv_tier"]
                            ml_conv_label = _ml_v252["conv_label"]
                            is_upset = _ml_v252["is_raw_dog"]
                            ml_credible = bool(ml_badge == "SMASH")
                        elif game_league == "NCAA" and HAS_NCAA_CORE and v250_res and hasattr(ncaa_core, "evaluate_ncaa_ml_side") and v250_res.get("fair_home_c8") is not None:
                            _v_h_sp_nc = float(vegas_home_sp if vegas_home_sp is not None else fair_home_tip)
                            _nc_rk_dog = bool(v250_res.get("away_ranked_dog_only") if is_away_ml else v250_res.get("home_ranked_dog_only"))
                            _nc_tr_side = (-float(v250_res.get("trench_st_home", 0.0))) if is_away_ml else float(v250_res.get("trench_st_home", 0.0))
                            _ml_nc = ncaa_core.evaluate_ncaa_ml_side(
                                v250_res["fair_home_c8"], v250_res.get("fair_home_c4", fair_home_tip),
                                _v_h_sp_nc, is_away_ml, ml_px,
                                regime=v250_res.get("ncaa_regime", "W5_11_CORE"),
                                is_div_quar=bool(v250_res.get("divergence_quarantined", False)),
                                is_ny6_cfp=bool(v250_res.get("ny6_cfp_guard", False)),
                                is_ranked_dog_only=_nc_rk_dog,
                                trench_st_side=_nc_tr_side,
                                bowl_dog_veto=bool(v250_res.get("bowl_dog_guard", False)),
                            )
                            ml_prob_tip = _ml_nc["prob"]
                            ml_prob_bd = lg_ml_eng.win_prob(0.0 - model_bd_sp)
                            ml_ev_tip = _ml_nc["ev_pct"]
                            ml_ev_bd = calc_ev_pct(ml_prob_bd, ml_px)
                            ml_badge = _ml_nc["tier"]
                            ml_is_diamond = _ml_nc["is_diamond"]
                            ml_is_fav_anchor = _ml_nc["is_fav_anchor"]
                            ml_anchor_vehicles = list(_ml_nc.get("anchor_vehicles") or [])
                            ml_conv_tier = _ml_nc["conv_tier"]
                            ml_conv_label = _ml_nc["conv_label"]
                            is_upset = _ml_nc["is_raw_dog"]
                            ml_credible = bool(ml_badge == "SMASH")
                        else:
                            ml_prob_tip = lg_ml_eng.win_prob(0.0 - model_tip_sp)
                            ml_prob_bd = lg_ml_eng.win_prob(0.0 - model_bd_sp)
                            ml_ev_tip = calc_ev_pct(ml_prob_tip, ml_px)
                            ml_ev_bd = calc_ev_pct(ml_prob_bd, ml_px)
                            ml_div_q = bool(v250_res and v250_res.get("divergence_quarantined"))
                            ml_cred_floor = ML_DOG_SMASH_FLOOR if is_dog else 0.48
                            ml_credible = bool((not ml_div_q) and ml_prob_tip >= ml_cred_floor and ml_px <= 300)
                            is_upset = bool((not ml_div_q) and is_dog and ml_prob_tip > 0.50)
                            ml_badge = "DIVERGENCE" if ml_div_q else ("SMASH" if (ml_ev_tip >= SMASH_EV_THRESHOLD and ml_credible) else ("PASS" if ml_ev_tip <= -19.0 else "TOO_CLOSE"))
                            # v253.1 NON-CFP BOWL RAW DOG VETO (Blocks FAU/MTSU/WMU/USA-type portal/HC blowouts; CFP untouched!)
                            if game_league == "NCAA" and _is_non_cfp_bowl_g and is_dog and (is_upset or ml_badge == "SMASH"):
                                _side_line_ml = (-float(vegas_home_sp) if is_away_ml else float(vegas_home_sp)) if vegas_home_sp is not None else None
                                _side_stm_ml = _steam_against_away if is_away_ml else _steam_against_home
                                _side_inj_ml = away_inj if is_away_ml else home_inj
                                _side_bov_ml = _away_bowl_ov if is_away_ml else _home_bowl_ov
                                _sp_g_ml = abs((float(_side_line_ml) - model_tip_sp) if _side_line_ml is not None else 0.0)
                                _, _v_ml_g, _g_ml_code, _g_ml_lbl = evaluate_ncaa_bowl_dog_guard(
                                    True, True, _side_line_ml, ml_px, _sp_g_ml, _side_stm_ml, _side_inj_ml, _side_bov_ml
                                )
                                if _v_ml_g:
                                    is_upset = False
                                    ml_is_diamond = False
                                    ml_credible = False
                                    ml_badge = "TOO_CLOSE"
                                    ml_conv_tier = _g_ml_code
                                    ml_conv_label = _g_ml_lbl
                                    if not _bowl_guard_alert_note:
                                        _bowl_guard_alert_note = _g_ml_lbl
                                    if isinstance(v250_res, dict):
                                        v250_res["bowl_dog_guard"] = True
                                        v250_res["ml_bowl_dog_guard"] = True
                        ml_pfx = "@" if is_away_ml else "vs"
                        props_board.append({
                            "player": f"{ml_code} ML ({'+' if ml_px > 0 else ''}{ml_px}) ({ml_code} {ml_pfx} {ml_opp})",
                            "market_type": "moneyline",
                            "team": ml_code,
                            "is_away_player": is_away_ml,
                            "is_underdog": is_dog,
                            "ml_credible": ml_credible,
                            "is_upset_pick": is_upset,
                            "is_diamond": ml_is_diamond,
                            "is_fav_anchor": ml_is_fav_anchor,
                            "is_rr_anchor": ml_is_fav_anchor,
                            "anchor_vehicles": ml_anchor_vehicles,
                            "conv_tier": ml_conv_tier,
                            "conv_label": ml_conv_label,
                            "model_win_prob": round(ml_prob_tip, 4),
                            "projected_mean_mu": model_tip_sp,
                            "balls_deep_proj": model_bd_sp,
                            "balls_deep_win_prob": round(ml_prob_bd, 4),
                            "ev_pct": ml_ev_tip,
                            "balls_deep_ev_pct": ml_ev_bd,
                            "tier_badge": ml_badge,
                            "flagship_slot": "",
                            "projected_variance_sigma2": 0,
                            "base_line": 0.0,
                            "base_odds_over": ml_px,
                            "base_odds_under": opp_px
                        })

        if not props_board:
            continue

        home_tel_obj = {
            "net_epa_per_play": home_meta["epa"],
            "qb_replacement_delta": home_inj["qb_replacement_delta"],
            "turnover_reg_delta": home_meta["to_reg"],
            "closing_rank_pct": home_meta["close_pct"],
            "active_win_streak": home_meta["streak"],
            "opp_rz_dvoa": home_meta["rz_dvoa"],
            "lt_or_rb_pass_pro_out": home_inj["lt_or_rb_pass_pro_out"],
            "is_third_string_qb": home_inj["is_third_string_qb"],
            "injuries_summary": home_inj["injuries_summary"],
            "telemetry_source": home_meta["telemetry_source"]
        }
        away_tel_obj = {
            "net_epa_per_play": away_meta["epa"],
            "qb_replacement_delta": away_inj["qb_replacement_delta"],
            "turnover_reg_delta": away_meta["to_reg"],
            "closing_rank_pct": away_meta["close_pct"],
            "active_win_streak": away_meta["streak"],
            "opp_rz_dvoa": away_meta["rz_dvoa"],
            "lt_or_rb_pass_pro_out": away_inj["lt_or_rb_pass_pro_out"],
            "is_third_string_qb": away_inj["is_third_string_qb"],
            "injuries_summary": away_inj["injuries_summary"],
            "telemetry_source": away_meta["telemetry_source"]
        }

        for tel_obj, meta_obj in ((home_tel_obj, home_meta), (away_tel_obj, away_meta)):
            if meta_obj.get("epa_rank") is not None:
                tel_obj["epa_rank"] = meta_obj["epa_rank"]
            if meta_obj.get("poll_rank") is not None:
                tel_obj["poll_rank"] = meta_obj["poll_rank"]
            if meta_obj.get("off_eff") is not None:
                tel_obj["off_eff"] = meta_obj["off_eff"]
            if meta_obj.get("def_eff") is not None:
                tel_obj["def_eff"] = meta_obj["def_eff"]
            if meta_obj.get("off_epa_per_play") is not None:
                tel_obj["off_epa_per_play"] = meta_obj["off_epa_per_play"]
            if meta_obj.get("def_epa_per_play") is not None:
                tel_obj["def_epa_per_play"] = meta_obj["def_epa_per_play"]
            if meta_obj.get("adj_off_ppg") is not None:
                tel_obj["adj_off_ppg"] = meta_obj["adj_off_ppg"]
            if meta_obj.get("adj_def_ppg") is not None:
                tel_obj["adj_def_ppg"] = meta_obj["adj_def_ppg"]
            if meta_obj.get("pace_pg") is not None:
                tel_obj["pace_pg"] = meta_obj["pace_pg"]
            if meta_obj.get("fbs_tier") is not None:
                tel_obj["fbs_tier"] = meta_obj["fbs_tier"]
                tel_obj["fbs_tier_label"] = meta_obj["fbs_tier_label"]
            if meta_obj.get("is_fcs"):
                tel_obj["is_fcs"] = True
            if meta_obj.get("epa_scaled_62"):
                tel_obj["epa_scaled_62"] = True

        home_tel_obj["weather_total_drag"] = weather_tot_drag
        if v250_res:
            home_tel_obj["v250_fair_home_spread"] = fair_home_tip
            if proj_total_tip_final is not None:
                home_tel_obj["v250_fair_total"] = proj_total_tip_final
            if game_league == "NFL" and nfl_v250_state:
                for _tobj, _tc in ((home_tel_obj, home_code), (away_tel_obj, away_code)):
                    _u = nfl_v250_state["teams"].get(v250.map_code(_tc))
                    if _u:
                        _tobj["rating_100"] = _u["rating_100"]
                        _tobj["power_pts"] = _u["power_pts"]
                        _tobj["o_sr"] = _u["o_sr"]
                        _tobj["d_sr"] = _u["d_sr"]
                        _tobj["adj_off_ppg"] = _u["adj_off_ppg"]
                        _tobj["adj_def_ppg"] = _u["adj_def_ppg"]
                        _tobj["pace_pg"] = _u["pace_pg"]
                        _tobj["off_rank"] = _u.get("off_rank")
                        _tobj["def_rank"] = _u.get("def_rank")
                        _tobj["def_pass_rank"] = _u.get("def_pass_rank")
                        _tobj["def_rush_rank"] = _u.get("def_rush_rank")
                        _tobj["ol_rank"] = _u.get("ol_rank")
                        _tobj["def_dl_rank"] = _u.get("def_dl_rank")
                        _tobj["off_rush_rank"] = _u.get("off_rush_rank")
                        _tobj["def_lb_rank"] = _u.get("def_lb_rank")
                        _tobj["off_pass_rank"] = _u.get("off_pass_rank")
                        _tobj["def_sec_rank"] = _u.get("def_sec_rank")
                        _tobj["def_pool_size"] = _u.get("def_pool_size", 32)
                        _tobj["pass_rate"] = _u.get("pass_rate", _u.get("p_pass", 0.56))
                        _tobj["rush_rate"] = _u.get("rush_rate", _u.get("p_rush", 0.44))
                        _tobj["d_wrout"] = _u.get("d_wrout", 0.0)
                        _tobj["d_midte"] = _u.get("d_midte", 0.0)
                        _tobj["d_rbchk"] = _u.get("d_rbchk", 0.0)
                        _tobj["d_rush"] = _u.get("d_rush", 0.0)
                        _tobj["d_stf"] = _u.get("d_stf", 0.0)
                        _tobj["d_pres"] = _u.get("d_pres", 0.0)
                        _tobj["d_pres_z"] = _u.get("d_pres_z", 0.0)
                        _tobj["o_wrout"] = _u.get("o_wrout", 0.0)
                        _tobj["o_midte"] = _u.get("o_midte", 0.0)
                        _tobj["o_rbchk"] = _u.get("o_rbchk", 0.0)
                        _tobj["o_rush"] = _u.get("o_rush", 0.0)
                        _tobj["h1_to_epa"] = _u.get("h1_to_epa", 0.0)
                        _tobj["h2_to_epa"] = _u.get("h2_epa_shrunk", 0.0)
                        _tobj["m12_full_to_epa"] = _u.get("m12_full_to_epa", 0.0)
                        _tobj["closer_100"] = _u["closer_100"]
                        _tobj["def_havoc_rate"] = _u.get("def_havoc_rate", 0.0)
                        _tobj["havoc_ratio"] = _u.get("havoc_ratio", 1.0)
                        _tobj["qb_100"] = _u["qb"].get("starter_100", 50.0)
                        _tobj["qb_rank"] = _u["qb"].get("starter_rank")
                        _tobj["qb_pool_size"] = _u["qb"].get("pool_size")
                        _tobj["qb_starter"] = _u["qb"].get("starter", "Unknown")
                        _tobj["qb_int_rate"] = _u["qb"].get("int_rate")
                        _tobj["qb_sack_rate"] = _u["qb"].get("sack_rate")
                        _tobj["st_epa_pg"] = _u.get("st_epa_pg", 0.0)
                        _km = _u.get("kicker") or {}
                        _tobj["kicker_starter"] = _km.get("starter", "Starter K")
                        _tobj["kicker_p3"] = _km.get("p3", 7.8)
                        _side_tx = home_txn if _tobj is home_tel_obj else away_txn
                        _tobj["forensic_lineup"] = _merge_football_forensic_lineup(
                            _u.get("forensic_lineup"),
                            depth_units=(_side_tx.get("depth_units") if isinstance(_side_tx, dict) else None),
                            injuries_summary=_tobj.get("injuries_summary"),
                            active_qb=str(_tobj.get("qb_starter") or ""),
                        )
                        _qb_bmap = (nfl_v250_state.get("qb_cur_box_agg") or {}).get(v250.map_code(_tc))
                        _tobj["davinci_players"] = _merge_football_davinci_players(
                            _u.get("davinci_players"),
                            depth_units=(_side_tx.get("depth_units") if isinstance(_side_tx, dict) else None),
                            injuries_summary=_tobj.get("injuries_summary"),
                            cleared_players=(_side_tx.get("cleared_players") if isinstance(_side_tx, dict) else None),
                            active_qb=str(_tobj.get("qb_starter") or ""),
                            active_qb_100=float(_tobj.get("qb_100", 50.0) or 50.0),
                            qb_box_map=_qb_bmap,
                        )
                        if isinstance(_side_tx, dict) and _side_tx.get("rotowire_wire"):
                            _tobj["rotowire_wire"] = list(_side_tx["rotowire_wire"])
                        _tobj["telemetry_source"] = str(nfl_v250_state.get("engine_version") or "v253.2_nfl_allpos3p_fib5_sniper_diamond")
            elif game_league == "NCAA" and ncaa_v250_state:
                for _tobj, _tc, _tn in ((home_tel_obj, home_code, home_full), (away_tel_obj, away_code, away_full)):
                    _u = ncaa_v250_state["by_name"].get(v250.norm_name(_tn)) or (ncaa_v250_state["by_name"].get(ncaa_core.norm_name(_tn)) if HAS_NCAA_CORE else None) or ncaa_v250_state["by_code"].get(v250.map_code(_tc))
                    if _u:
                        _tobj["rating_100"] = _u["rating_100"]
                        _tobj["power_pts"] = _u["power_pts"]
                        _tobj["epa_rank"] = _u["power_rank"]
                        _tobj["adj_off_ppg"] = _u["adj_off_ppg"]
                        _tobj["adj_def_ppg"] = _u["adj_def_ppg"]
                        _tobj["pace_pg"] = _u["pace_pg"]
                        _tobj["off_rank"] = _u.get("off_rank")
                        _tobj["def_rank"] = _u.get("def_rank")
                        _tobj["def_pass_rank"] = _u.get("def_pass_rank")
                        _tobj["def_rush_rank"] = _u.get("def_rush_rank")
                        _tobj["ol_rank"] = _u.get("ol_rank")
                        _tobj["def_dl_rank"] = _u.get("def_dl_rank")
                        _tobj["off_rush_rank"] = _u.get("off_rush_rank")
                        _tobj["def_lb_rank"] = _u.get("def_lb_rank")
                        _tobj["off_pass_rank"] = _u.get("off_pass_rank")
                        _tobj["def_sec_rank"] = _u.get("def_sec_rank")
                        _tobj["def_pool_size"] = _u.get("def_pool_size", 136)
                        _tobj["pass_rate"] = _u.get("pass_rate", 0.48)
                        _tobj["rush_rate"] = _u.get("rush_rate", 0.52)
                        _tobj["def_pass_epa"] = _u.get("def_pass_epa", 0.0)
                        _tobj["def_rush_epa"] = _u.get("def_rush_epa", 0.0)
                        _tobj["stuff_rate_net"] = _u.get("stuff_rate_net", 0.0)
                        _tobj["line_yds_net"] = _u.get("line_yds_net", 0.0)
                        _tobj["rush_epa_net"] = _u.get("rush_epa_net", 0.0)
                        _tobj["h1_to_epa"] = _u.get("h1_to_epa", 0.0)
                        _tobj["h2_to_epa"] = _u.get("h2_epa_shrunk", 0.0)
                        _tobj["m12_full_to_epa"] = _u.get("m12_full_to_epa", 0.0)
                        _tobj["closer_100"] = _u.get("closer_100", 50.0)
                        _tobj["def_havoc_rate"] = _u.get("def_havoc_rate", 0.0)
                        _tobj["havoc_ratio"] = _u.get("havoc_ratio", 1.0)
                        _qb = _u.get("qb") or {}
                        _tobj["qb_starter"] = _qb.get("starter", "Unknown")
                        _tobj["qb_100"] = _qb.get("starter_100", 50.0)
                        _tobj["qb_rank"] = _qb.get("starter_rank")
                        _tobj["qb_pool_size"] = _qb.get("pool_size")
                        _tobj["qb_int_rate"] = _qb.get("int_rate")
                        _tobj["qb_sack_rate"] = _qb.get("sack_rate")
                        _tobj.pop("fbs_tier", None)
                        _tobj.pop("fbs_tier_label", None)
                        _tobj["forensic_lineup"] = _merge_football_forensic_lineup(
                            _u.get("forensic_lineup"),
                            depth_units=None,
                            injuries_summary=_tobj.get("injuries_summary"),
                            active_qb=str(_tobj.get("qb_starter") or ""),
                        )
                        _tobj["davinci_players"] = _merge_football_davinci_players(
                            _u.get("davinci_players"),
                            depth_units=None,
                            injuries_summary=_tobj.get("injuries_summary"),
                            cleared_players=None,
                            active_qb=str(_tobj.get("qb_starter") or ""),
                            active_qb_100=float(_tobj.get("qb_100", 50.0) or 50.0),
                        )
                        _tobj["telemetry_source"] = str(ncaa_v250_state.get("engine_version") or "v253.1_ncaa_qb_havoc_txn_kicker")

        if v250_res:
            _kbd = v250_res.get("unit_breakdown") or v250_res.get("ncaa_breakdown") or {}
            home_tel_obj["kicker_delta_pts"] = float(_kbd.get("home_kicker_delta", 0.0) or 0.0)
            home_tel_obj["kicker_tot_delta_pts"] = float(_kbd.get("home_kicker_tot_delta", 0.0) or 0.0)
            home_tel_obj["kicker_note"] = str(_kbd.get("home_kicker_note") or "")
            home_tel_obj["backup_kicker_alert"] = bool(_kbd.get("home_backup_kicker", False))
            away_tel_obj["kicker_delta_pts"] = float(_kbd.get("away_kicker_delta", 0.0) or 0.0)
            away_tel_obj["kicker_tot_delta_pts"] = float(_kbd.get("away_kicker_tot_delta", 0.0) or 0.0)
            away_tel_obj["kicker_note"] = str(_kbd.get("away_kicker_note") or "")
            away_tel_obj["backup_kicker_alert"] = bool(_kbd.get("away_backup_kicker", False))
            _prev_h_qb = str(home_tel_obj.get("qb_starter") or "")
            _prev_a_qb = str(away_tel_obj.get("qb_starter") or "")
            if _kbd.get("home_active_qb"):
                home_tel_obj["qb_starter"] = _kbd["home_active_qb"]
            if _kbd.get("away_active_qb"):
                away_tel_obj["qb_starter"] = _kbd["away_active_qb"]
            # Re-sync qb_100, qb_rank, forensic_lineup & davinci_players whenever v250_res resolves a different active QB (e.g., returning starter off concussion/IR!)
            if game_league == "NFL" and nfl_v250_state:
                _q100_map = nfl_v250_state.get("qb_100") or {}
                _qrk_map = nfl_v250_state.get("qb_rank_map") or {}
                _qbox_all = nfl_v250_state.get("qb_cur_box_agg") or {}
                for _tobj, _tc, _prev_q, _side_tx in (
                    (home_tel_obj, home_code, _prev_h_qb, home_txn),
                    (away_tel_obj, away_code, _prev_a_qb, away_txn),
                ):
                    _cur_q = str(_tobj.get("qb_starter") or "").strip()
                    if _cur_q and _cur_q != "Unknown" and normalize_team_key(_cur_q) != normalize_team_key(_prev_q):
                        _qnk = v250.norm_name(_cur_q)
                        if _qnk in _q100_map:
                            _tobj["qb_100"] = round(float(_q100_map[_qnk]), 1)
                        if _qnk in _qrk_map:
                            _tobj["qb_rank"] = int(_qrk_map[_qnk])
                        _tc_m = v250.map_code(_tc)
                        _u_ref = (nfl_v250_state.get("teams") or {}).get(_tc_m)
                        if _u_ref:
                            _base_fl = dict(_u_ref.get("forensic_lineup") or {})
                            if isinstance(_base_fl.get("off"), list):
                                _rk_s = f"#{_tobj['qb_rank']}/{_tobj.get('qb_pool_size', 32)}" if _tobj.get("qb_rank") else ""
                                _sc_s = f"({float(_tobj.get('qb_100', 50.0)):.0f})"
                                _base_fl["off"] = [
                                    ({"pos": "QB1", "name": _cur_q, "meta": f"{_rk_s} {_sc_s}".strip()} if str(x.get("pos") or "").upper().startswith("QB") else x)
                                    for x in _base_fl["off"]
                                ]
                            _tobj["forensic_lineup"] = _merge_football_forensic_lineup(
                                _base_fl,
                                depth_units=(_side_tx.get("depth_units") if isinstance(_side_tx, dict) else None),
                                injuries_summary=_tobj.get("injuries_summary"),
                                active_qb=_cur_q,
                            )
                            _tobj["davinci_players"] = _merge_football_davinci_players(
                                _u_ref.get("davinci_players"),
                                depth_units=(_side_tx.get("depth_units") if isinstance(_side_tx, dict) else None),
                                injuries_summary=_tobj.get("injuries_summary"),
                                cleared_players=(_side_tx.get("cleared_players") if isinstance(_side_tx, dict) else None),
                                active_qb=_cur_q,
                                active_qb_100=float(_tobj.get("qb_100", 50.0) or 50.0),
                                qb_box_map=_qbox_all.get(_tc_m),
                            )
            home_tel_obj["txn_notes"] = list(_kbd.get("home_txn_notes") or [])
            away_tel_obj["txn_notes"] = list(_kbd.get("away_txn_notes") or [])
            home_tel_obj["txn_alert"] = bool(_kbd.get("home_txn_alert", False))
            away_tel_obj["txn_alert"] = bool(_kbd.get("away_txn_alert", False))

        portal_optout_summary = []
        if game_league == "NCAA" and ncaa_v250_state:
            _ov_map = ncaa_v250_state.get("bowl_overrides") or {}
            for _tobj, _tc, _tn in ((home_tel_obj, home_code, home_full), (away_tel_obj, away_code, away_full)):
                _ov = _ov_map.get(f"code:{v250.map_code(_tc)}") or _ov_map.get(f"name:{v250.norm_name(_tn)}")
                if _ov:
                    _qb_d = float(_ov.get("qb_delta_pts", 0.0) or 0.0)
                    _ro_d = float(_ov.get("roster_optout_pts", 0.0) or 0.0)
                    _hc_c = bool(_ov.get("hc_changed", False))
                    _note = str(_ov.get("note") or "").strip()
                    _opt_players = list(_ov.get("optout_players") or [])
                    if _opt_players:
                        _tobj["portal_optout_players"] = _opt_players
                    _injs = list(_tobj.get("injuries_summary") or [])
                    _injs_nk = {normalize_team_key(re.sub(r"\s*\([^)]*\)\s*$", "", str(s))) for s in _injs}
                    if _qb_d < 0:
                        _tobj["qb_replacement_delta"] = round(min(float(_tobj.get("qb_replacement_delta", 0.0) or 0.0), _qb_d), 2)
                        _qb_nm_ov = str(_ov.get("qb_out_name") or "").strip() or str(_tobj.get("qb_starter") or "").strip()
                        if not _qb_nm_ov or _qb_nm_ov == "Unknown":
                            _qb_nm_ov = "QB1"
                        if not any("(QB," in str(s).upper() for s in _injs):
                            _injs.insert(0, f"{_qb_nm_ov} (QB, PORTAL/OPT-OUT)")
                            _injs_nk.add(normalize_team_key(_qb_nm_ov))
                    for _op in _opt_players:
                        _op_nm = str(_op.get("name") or "").strip()
                        _op_pos = str(_op.get("pos") or "").strip().upper()
                        _op_st = str(_op.get("status") or "OPT-OUT/PORTAL").strip().upper()
                        _op_nk = normalize_team_key(_op_nm)
                        if _op_nm and _op_pos and _op_nk and _op_nk not in _injs_nk:
                            _injs.append(f"{_op_nm} ({_op_pos}, {_op_st})")
                            _injs_nk.add(_op_nk)
                    if _injs:
                        _tobj["injuries_summary"] = _injs
                    # Re-filter NCAA forensic_lineup & davinci_players once Bowl opt-outs are attached so opted-out players never show as active!
                    if _opt_players or _qb_d < 0:
                        _u_ref = ncaa_v250_state["by_name"].get(v250.norm_name(_tn)) or (ncaa_v250_state["by_name"].get(ncaa_core.norm_name(_tn)) if HAS_NCAA_CORE else None) or ncaa_v250_state["by_code"].get(v250.map_code(_tc))
                        if _u_ref:
                            _tobj["forensic_lineup"] = _merge_football_forensic_lineup(
                                _u_ref.get("forensic_lineup"),
                                depth_units=None,
                                injuries_summary=_tobj.get("injuries_summary"),
                                active_qb=str(_tobj.get("qb_starter") or ""),
                            )
                            _tobj["davinci_players"] = _merge_football_davinci_players(
                                _u_ref.get("davinci_players"),
                                depth_units=None,
                                injuries_summary=_tobj.get("injuries_summary"),
                                cleared_players=None,
                                active_qb=str(_tobj.get("qb_starter") or ""),
                                active_qb_100=float(_tobj.get("qb_100", 50.0) or 50.0),
                            )
                    if _ro_d != 0.0:
                        _tobj["portal_optout_pts"] = _ro_d
                    if _hc_c:
                        _tobj["hc_changed"] = True
                        _tobj["coach_roster_verified"] = False
                    if _ov.get("lt_or_rb_pass_pro_out"):
                        _tobj["lt_or_rb_pass_pro_out"] = True
                    if _ov.get("is_third_string_qb"):
                        _tobj["is_third_string_qb"] = True
                    _w_notes = list(_ov.get("watch_notes") or [])
                    if _w_notes:
                        _tobj["portal_watch_notes"] = _w_notes
                    _rw_list = list(_ov.get("rotowire_wire") or [])
                    if _rw_list:
                        _tobj["rotowire_wire"] = _rw_list
                    if _note:
                        _tobj["portal_optout_note"] = _note
                    _tot_imp = round(_qb_d + _ro_d, 1)
                    _baked_tag = " · BAKED IN" if (_tot_imp != 0.0 and _optout_baked_flag) else ""
                    _pts_str = f" ({_tot_imp:+.1f} pts{_baked_tag})" if _tot_imp != 0.0 else ""
                    _hc_str = " [HC CHANGED]" if _hc_c else ""
                    if _note or _tot_imp != 0.0 or _hc_c:
                        _lbl = _note if _note else ("Portal / Opt-Outs" if _tot_imp != 0.0 else "Coaching Change")
                        portal_optout_summary.append(f"{_tc}: {_lbl}{_pts_str}{_hc_str}")

        sp_div_pts = round(abs(fair_home_tip - vegas_home_sp), 2) if (book and vegas_home_sp is not None) else 0.0
        div_alert = bool(v250_res.get("divergence_quarantined")) if v250_res else bool(game_league == "NCAA" and sp_div_pts >= 12.0)
        top25_q = bool(v250_res.get("top25_spread_quarantined")) if v250_res else False
        if pull_props and not free_only and raw_game.get("id"):
            _comb_dv_p = (home_tel_obj.get("davinci_players") or []) + (away_tel_obj.get("davinci_players") or [])
            if _comb_dv_p:
                pull_live_football_book_props(raw_game.get("id"), game_league, _comb_dv_p)

        games_slate.append({
            "opening_home_spread": round(float(_open_home_sp), 2) if (book and _open_home_sp is not None) else None,
            "opening_total": round(float(_open_tot), 2) if (book and _open_tot is not None) else None,
            "steam_against_home_pts": _steam_against_home if book else 0.0,
            "is_non_cfp_bowl": _is_non_cfp_bowl_g if book else False,
            "bowl_dog_guard_note": _bowl_guard_alert_note if book else "",
            "spread_divergence_pts": sp_div_pts,
            "divergence_alert": div_alert,
            "top25_spread_quarantined": top25_q,
            "neutral_site": is_neutral_site,
            "venue_name": venue_name,
            "venue_lat": round(float(venue_lat), 4),
            "venue_lon": round(float(venue_lon), 4),
            "venue_check": venue_check,
            "venue_mismatch_alert": bool(venue_check.get("mismatch_alert", False)),
            "optout_baked_in": bool(_optout_baked_flag),
            "portal_optout_summary": portal_optout_summary,
            "v250_model": v250_res,
            "game_id": game_id,
            "league": game_league,
            "is_card_locked": False,
            "locked_at_utc": now_iso,
            "home_team": home_code,
            "away_team": away_code,
            "home_full_name": home_full,
            "away_full_name": away_full,
            "commence_time": commence_str,
            "kickoff_local_hour": kickoff_local_hour,
            "expected_plays": int(round((home_tel_obj.get("pace_pg") or (68.5 if game_league == "NCAA" else 62.5)) + (away_tel_obj.get("pace_pg") or (68.5 if game_league == "NCAA" else 62.5)))),
            "hfa_base": hfa_base,
            "environmental_payload": env_weather,
            "circadian_payload": {
                "away_travel_miles": travel_miles,
                "away_tz_shift": tz_shift,
                "away_elev_m": away_meta.get("elev_m", 150),
                "home_elev_m": home_meta.get("elev_m", 150),
                "neutral_site": is_neutral_site,
                "rest_differential_days": rest_diff_val,
                "short_week_flag": short_week_val
            },
            "team_telemetry": {
                "home": home_tel_obj,
                "away": away_tel_obj
            },
            "props_board": props_board
        })

    # Compute Tuesday 5:00 AM EST (10:00 UTC) post-MNF cutoff matching app_controller.js 1:1
    # Only Pre-Kickoff, Current-Week, NFL or Ranked Top-25 NCAA games enter Flagship 5-Pack & Porky's 5-Pack!
    def is_eligible_flagship_game(g):
        if g["league"] == "NCAA":
            ht = g.get("team_telemetry", {}).get("home", {})
            at = g.get("team_telemetry", {}).get("away", {})
            h_rk = ht.get("poll_rank")
            a_rk = at.get("poll_rank")
            is_ranked = bool((h_rk and h_rk <= 25) or (a_rk and a_rk <= 25))
            is_army_navy = ({g.get("away_team"), g.get("home_team")} == {"ARMY", "NAVY"})
            is_bowl_or_neutral = bool(g.get("neutral_site"))
            c_chk = g.get("commence_time", "")
            if c_chk:
                try:
                    dt_chk = datetime.strptime(c_chk, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                    if dt_chk.month == 1 or (dt_chk.month == 12 and dt_chk.day >= 10):
                        is_bowl_or_neutral = True
                except Exception:
                    pass
            if not (is_ranked or is_army_navy or is_bowl_or_neutral):
                return False
        c_str = g.get("commence_time", "")
        if c_str:
            try:
                dt_g = datetime.strptime(c_str, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
                if _is_inside_kick_lock_window(dt_g, now_utc) or g.get("is_card_locked"):
                    return False  # Exclude inside T-3m / already-started / live in-game lines!
            except Exception:
                pass
        return True

    pre_kick_eligible = [g for g in games_slate if is_eligible_flagship_game(g)]
    anchor_times = []
    for g in pre_kick_eligible:
        try:
            anchor_times.append(datetime.strptime(g["commence_time"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc))
        except Exception:
            pass
    anchor_dt = min(anchor_times) if anchor_times else now_utc
    anchor_est = anchor_dt - timedelta(hours=5)
    # Python weekday(): Mon=0, Tue=1, ..., Sun=6
    days_to_tue = 7 if anchor_est.weekday() == 1 else ((1 - anchor_est.weekday()) % 7)
    mnf_cutoff_utc = (anchor_est + timedelta(days=days_to_tue)).replace(hour=5, minute=0, second=0, microsecond=0) + timedelta(hours=5)

    current_week_eligible = []
    for g in pre_kick_eligible:
        try:
            dt_g = datetime.strptime(g["commence_time"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            if dt_g <= mnf_cutoff_utc:
                current_week_eligible.append(g)
        except Exception:
            current_week_eligible.append(g)

    # Print NWS Weather Cross-Reference & ESPN x theScore Venue Cross-Check telemetry
    print(
        f"[NWS + Open-Meteo + METAR Weather v253.4] NWS: {nws_wx_stats['nws_reconciled']} | "
        f"OM-only: {nws_wx_stats['om_only']} | METAR-30m Verified: {nws_wx_stats['metar_verified']} (SW Dry Holds: {nws_wx_stats['sw_dry_holds']}) | "
        f"[Venue Cross-Check] Matched: {venue_check_stats['MATCHED']} | Override: {venue_check_stats['OVERRIDE_VERIFIED']} | "
        f"Single-Src: {venue_check_stats['SINGLE_SOURCE']} | Mismatches: {venue_check_stats['MISMATCH']}",
        flush=True
    )

    # Anchor dynamic_week directly to the live NFL schedule week (nfl_v250_state.max_week + 1 when active),
    # with fallback anchored to Tue after Labor Day (2026-09-08 -> Dec 23-28 = NFL Week 16, zero off-by-one!)
    week1_start_utc_early = datetime(season_year, 9, 8, tzinfo=timezone.utc)
    _cal_wk = max(1, min(22, ((now_utc - week1_start_utc_early).days // 7) + 1))
    _nfl_state_wk = None
    if isinstance(nfl_v250_state, dict) and nfl_v250_state.get("max_week"):
        try:
            _mw_i = int(nfl_v250_state["max_week"])
            if 1 <= _mw_i <= 21:
                _nfl_state_wk = min(22, _mw_i + 1)
        except Exception:
            _nfl_state_wk = None
    dynamic_week_cur = _nfl_state_wk if (_nfl_state_wk is not None and abs(_nfl_state_wk - _cal_wk) <= 1) else _cal_wk
    cur_week_key = f"{season_year}_W{dynamic_week_cur}"
    now_est_dt = now_utc - timedelta(hours=5)
    # Lock opens Thursday 9:00 AM EST each week (Mon=0, Tue=1, Wed=2, Thu=3, Fri=4, Sat=5, Sun=6)
    is_past_thu_lock_window = (
        (now_est_dt.weekday() == 3 and now_est_dt.hour >= 9)
        or (now_est_dt.weekday() in (4, 5, 6, 0))
        or (now_est_dt.weekday() == 1 and now_est_dt.hour < 5)
    )

    def _compact_wx_snap(env_w):
        ew = env_w or {}
        return {
            "is_dome": bool(ew.get("is_dome", False)),
            "temperature_f": round(float(ew.get("temperature_f", 54.0)), 1),
            "wind_mph": round(float(ew.get("wind_mph", 0.0)), 1),
            "wind_gusts_mph": round(float(ew.get("wind_gusts_mph", ew.get("wind_mph", 0.0))), 1),
            "eff_wind_mph": round(float(ew.get("eff_wind_mph", ew.get("wind_mph", 0.0))), 1),
            "smooth_wind_drag": round(float(ew.get("smooth_wind_drag", 0.0) or 0.0), 2),
            "precipitation": round(float(ew.get("precipitation", 0.0) or 0.0), 2),
            "snowfall": round(float(ew.get("snowfall", 0.0) or 0.0), 2),
            "weather_badges": list(ew.get("weather_badges") or []),
            "weather_source": str(ew.get("weather_source") or "")
        }

    def _detect_late_weather_shift(locked_wx, live_wx):
        if not isinstance(locked_wx, dict) or not isinstance(live_wx, dict):
            return False, ""
        if locked_wx.get("is_dome") or live_wx.get("is_dome"):
            return False, ""
        lk_drag = float(locked_wx.get("smooth_wind_drag", 0.0) or 0.0)
        lv_drag = float(live_wx.get("smooth_wind_drag", 0.0) or 0.0)
        lk_w = float(locked_wx.get("eff_wind_mph", locked_wx.get("wind_mph", 0.0)) or 0.0)
        lv_w = float(live_wx.get("eff_wind_mph", live_wx.get("wind_mph", 0.0)) or 0.0)
        lk_t = float(locked_wx.get("temperature_f", 54.0) or 54.0)
        lv_t = float(live_wx.get("temperature_f", 54.0) or 54.0)
        lk_b = set(locked_wx.get("weather_badges") or [])
        lv_b = set(live_wx.get("weather_badges") or [])
        new_storms = sorted((lv_b - lk_b) & {"SNOW", "RAIN"})

        parts = []
        if abs(lv_w - lk_w) >= 5.0:
            parts.append(f"Wind {lk_w:.0f}→{lv_w:.0f}mph")
        if abs(lv_drag - lk_drag) >= 1.25:
            parts.append(f"Drag {lk_drag:+.1f}→{lv_drag:+.1f}pts")
        if abs(lv_t - lk_t) >= 12.0:
            parts.append(f"Temp {lk_t:.0f}→{lv_t:.0f}°F")
        if new_storms:
            parts.append("+" + "/".join(new_storms))
        if not parts:
            return False, ""
        return True, f"Late Weather Shift since Thu Lock: {', '.join(parts)}"

    # Blended Top-6 Flagship 6-Pack Selection (v253.5: Tier-First + Sweet-Spot Edge + Capped EV + Non-CFP Bowl Guard + Zero Dup Slots)
    def _flagship_tier_rank(g_obj, p_obj):
        if p_obj.get("is_apex_stack"):
            t_rank = 4
        elif p_obj.get("is_gold_mine"):
            t_rank = 3
        elif p_obj.get("is_diamond"):
            t_rank = 2
        elif p_obj.get("tier_badge") == "SMASH":
            t_rank = 1
        else:
            t_rank = 0
        lg_p = str(g_obj.get("league") or "NFL").upper()
        mk_p = p_obj.get("market_type", "spread")
        gap_pts = abs(float(p_obj.get("base_line", 0.0)) - float(p_obj.get("projected_mean_mu", 0.0)))
        if mk_p == "total":
            in_sweet = 1 if (2.0 <= gap_pts <= 5.5) else 0
            tot_pref = 1
        elif lg_p == "NFL":
            in_sweet = 1 if (1.5 <= gap_pts <= 4.5) else 0
            tot_pref = 0
        else:
            in_sweet = 1 if (2.5 <= gap_pts <= 5.5) else 0
            tot_pref = 0
        capped_ev = min(22.0, float(p_obj.get("ev_pct", -100.0)))
        # Slight penalty for extreme non-diamond gaps >5.5 pts so Vegas blind spots never steal Menage #1-#3
        outlier_pen = 0 if (t_rank >= 2 or gap_pts <= 5.5) else -1
        return (t_rank, outlier_pen, in_sweet, tot_pref, round(capped_ev, 2), -round(abs(gap_pts - 3.5), 2))

    best_per_game = []
    games_by_gid_live = {g["game_id"]: g for g in games_slate}
    for g in current_week_eligible:
        if g.get("venue_mismatch_alert"):
            continue
        cands = []
        is_quarantined_sp = bool(g.get("divergence_alert") or g.get("top25_spread_quarantined"))
        _g_is_non_cfp_bowl = bool(
            g.get("league") == "NCAA"
            and is_ncaa_bowl_window(g.get("commence_time", ""), is_neutral_site=bool(g.get("neutral_site")))
            and not bool(
                ((g.get("team_telemetry") or {}).get("home") or {}).get("poll_rank")
                or ((g.get("team_telemetry") or {}).get("away") or {}).get("poll_rank")
            )
        )
        g_spreads = [] if is_quarantined_sp else [
            p for p in g["props_board"]
            if p["market_type"] == "spread"
            and not p.get("divergence_quarantined")
            and p.get("tier_badge") != "DIVERGENCE"
            and p.get("conv_tier") not in ("BOWL_DOG_GUARD", "NY6_CFP_GUARD")
            and abs(p["base_line"]) <= 21.5
            and abs(int(p.get("base_odds_over", -110))) < 220
            and not (_g_is_non_cfp_bowl and float(p.get("base_line", 0.0)) > 0.0 and abs(float(p.get("base_line", 0.0)) - float(p.get("projected_mean_mu", 0.0))) > 5.0)
        ]
        g_totals = [p for p in g["props_board"] if p["market_type"] == "total" and not p.get("divergence_quarantined") and p.get("tier_badge") != "DIVERGENCE" and abs(int(p.get("base_odds_over", -110))) < 220]
        if g_spreads:
            cands.append(max(g_spreads, key=lambda x: (1 if float(x.get("model_win_prob", 0.0)) >= 0.50 else 0, float(x.get("model_win_prob", 0.0)), float(x.get("ev_pct", -100.0)))))
        if g_totals:
            cands.append(max(g_totals, key=lambda x: x["ev_pct"]))
        smash_cands = [c for c in cands if c.get("tier_badge") == "SMASH"]
        if smash_cands:
            best_c = max(smash_cands, key=lambda x: _flagship_tier_rank(g, x))
            best_per_game.append((g["game_id"], g, best_c))

    best_per_game.sort(key=lambda x: _flagship_tier_rank(x[1], x[2]), reverse=True)
    selected_six = []
    sp_cnt = tot_cnt = 0
    for gid, g_obj, p in best_per_game:
        if len(selected_six) >= 6:
            break
        if p["market_type"] == "spread" and sp_cnt >= 4:
            continue
        if p["market_type"] == "total" and tot_cnt >= 4:
            continue
        selected_six.append((gid, g_obj, p))
        if p["market_type"] == "spread":
            sp_cnt += 1
        else:
            tot_cnt += 1

    # Build Porky's 6-Pack (3 Core Day-Shift Traps + 3 Keep-It-In-Your-Pants Flex — Venue-Verified ONLY)
    porkys_candidates = []
    for g in current_week_eligible:
        if g.get("divergence_alert") or g.get("top25_spread_quarantined") or g.get("venue_mismatch_alert"):
            continue
        g_spreads = [p for p in g["props_board"] if p["market_type"] == "spread" and not p.get("divergence_quarantined") and p.get("tier_badge") != "DIVERGENCE" and abs(p["base_line"]) <= 21.5 and abs(int(p.get("base_odds_over", -110))) < 220]
        if len(g_spreads) >= 2:
            g_spreads_sorted = sorted(g_spreads, key=lambda x: (1 if float(x.get("model_win_prob", 0.0)) >= 0.50 else 0, float(x.get("model_win_prob", 0.0)), float(x.get("ev_pct", -100.0))), reverse=True)
            best_side = g_spreads_sorted[0]
            worst_side = g_spreads_sorted[-1]
            if worst_side["ev_pct"] <= -19.0:
                porkys_candidates.append((worst_side["ev_pct"], g, worst_side, best_side))

    porkys_candidates.sort(key=lambda x: x[0])

    # THURSDAY WEEKLY 6-PACK LOCK: Freeze SMASH 6-Pack + PASS Traps on Thursday (>=9:00 AM EST),
    # keep all locked picks live & active all week, and attach Late Weather Shift tags when forecasts move!
    prev_lock = old_payload.get("weekly_6pack_lock") if isinstance(old_payload.get("weekly_6pack_lock"), dict) else None
    keep_existing_lock = bool(
        prev_lock
        and prev_lock.get("week_key") == cur_week_key
        and prev_lock.get("is_locked")
        and isinstance(prev_lock.get("picks"), list)
        and len(prev_lock.get("picks")) > 0
    )

    if keep_existing_lock:
        weekly_6pack_lock = json.loads(json.dumps(prev_lock))
        weekly_6pack_lock["last_checked_utc"] = now_iso
        shift_cnt = 0
        flip_cnt = 0
        # Re-stamp locked SMASH slots onto live games & evaluate Late Weather Shift + Late Side Flip without ever flipping teams!
        for lk_item in weekly_6pack_lock.get("picks", []):
            if str(lk_item.get("locked_tier_badge") or "").upper() != "SMASH":
                continue
            lgid = lk_item.get("game_id")
            live_g = games_by_gid_live.get(lgid)
            if not live_g:
                continue
            shifted, shift_note = _detect_late_weather_shift(lk_item.get("locked_weather"), _compact_wx_snap(live_g.get("environmental_payload")))
            lk_item["late_weather_shift"] = shifted
            lk_item["late_weather_shift_note"] = shift_note
            if shifted:
                shift_cnt += 1
                live_g["late_weather_shift"] = True
                live_g["late_weather_shift_note"] = shift_note
            # Match locked market prop on live game & re-attach frozen Thursday slot strictly to locked side
            mk_t = lk_item.get("market_type")
            lk_tm = _norm_fb_code(lk_item.get("pick_team") or "")
            matched_p = None
            for lp in (live_g.get("props_board") or []):
                if lp.get("market_type") != mk_t:
                    continue
                lp["flagship_slot"] = ""
                if mk_t == "total":
                    matched_p = lp
                elif mk_t == "spread" and lk_tm:
                    _lp_tm = _norm_fb_code(live_g["home_team"] if str(lp.get("player", "")).startswith(f"{live_g['home_team']} ") else live_g["away_team"])
                    if _lp_tm == lk_tm:
                        matched_p = lp
            if matched_p and matched_p.get("tier_badge") != "DIVERGENCE" and not matched_p.get("divergence_quarantined") and matched_p.get("conv_tier") not in ("BOWL_DOG_GUARD", "NY6_CFP_GUARD"):
                late_flip = bool(
                    (mk_t == "spread" and float(matched_p.get("model_win_prob", 0.5)) < 0.50)
                    or (mk_t == "total" and (
                        (float(lk_item.get("locked_proj", 0.0)) < float(lk_item.get("locked_line", 0.0)))
                        != (float(matched_p.get("projected_mean_mu", 0.0)) < float(matched_p.get("base_line", 0.0)))
                    ))
                )
                flip_note = f"Late Side Flip since Thu Lock (Locked {lk_item.get('pick_team')} {lk_item.get('locked_line')})" if late_flip else ""
                if late_flip:
                    flip_cnt += 1
                    live_g["late_side_flip"] = True
                    live_g["late_side_flip_note"] = flip_note
                matched_p["flagship_slot"] = lk_item.get("slot", "")
                matched_p["locked_thursday_line"] = lk_item.get("locked_line")
                matched_p["locked_thursday_proj"] = lk_item.get("locked_proj")
                matched_p["locked_thursday_ev_pct"] = lk_item.get("locked_ev_pct")
                matched_p["locked_thursday_tier"] = "SMASH"
                matched_p["late_side_flip"] = late_flip
                matched_p["late_side_flip_note"] = flip_note
                matched_p["late_weather_shift"] = shifted
                matched_p["late_weather_shift_note"] = shift_note
                lk_item["live_line"] = matched_p.get("base_line")
                lk_item["live_proj"] = matched_p.get("projected_mean_mu")
                lk_item["live_ev_pct"] = matched_p.get("ev_pct")
                lk_item["live_tier_badge"] = matched_p.get("tier_badge")
                lk_item["late_side_flip"] = late_flip
                lk_item["late_side_flip_note"] = flip_note
        print(f"[Thursday 6-Pack Lock] Preserved {len(weekly_6pack_lock.get('picks', []))} frozen picks for {cur_week_key} (Late Weather Shifts: {shift_cnt} | Late Side Flips: {flip_cnt}).", flush=True)
    else:
        # Only reserve already-used slot numbers from entries inside the ACTIVE Thu-Mon lock window
        # (so Mon/Tue/Wed early bowls like STAN@ORST never steal Slot #4 from Thursday's fresh 6-Pack preview!)
        _used_slot_nums = set()
        _days_since_thu = (now_est_dt.weekday() - 3) % 7
        _active_thu_utc = (now_est_dt - timedelta(days=_days_since_thu)).replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(hours=5)
        if not is_past_thu_lock_window:
            _active_thu_utc = _active_thu_utc + timedelta(days=7)
        _existing_led_e = (old_payload.get("historical_ledger") or {}).get("entries") or {}
        if is_past_thu_lock_window:
            for _le in _existing_led_e.values():
                if not isinstance(_le, dict) or not (_le.get("is_locked") or _le.get("status") == "FINAL"):
                    continue
                _ldt = _parse_iso_dt_utc(_le.get("commence_time", ""))
                if not _ldt or _ldt < _active_thu_utc:
                    continue
                for _rk in ("spread_record", "total_record"):
                    _sl = str(((_le.get(_rk) or {}).get("flagship_slot") or ""))
                    _m_sl = re.search(r"#(\d+)", _sl)
                    if _m_sl:
                        _used_slot_nums.add(int(_m_sl.group(1)))
        _open_slots = [n for n in range(1, 7) if n not in _used_slot_nums]
        selected_six_smash = [
            (gid, g_obj, p) for (gid, g_obj, p) in selected_six
            if p.get("tier_badge") == "SMASH" and not p.get("divergence_quarantined")
        ]
        locked_picks_list = []
        for idx, (gid, g_obj, p) in zip(_open_slots, selected_six_smash):
            slot_lbl = f"MÉNAGE À TROIS #{idx}" if idx <= 3 else f"6-PACK FLEX #{idx}"
            p["flagship_slot"] = slot_lbl
            p_team = g_obj["home_team"] if (p["market_type"] == "spread" and str(p.get("player", "")).startswith(f"{g_obj['home_team']} ")) else (g_obj["away_team"] if p["market_type"] == "spread" else f"{g_obj['away_team']}/{g_obj['home_team']}")
            locked_picks_list.append({
                "slot": slot_lbl,
                "game_id": gid,
                "league": g_obj["league"],
                "matchup": f"{g_obj['away_team']} @ {g_obj['home_team']}",
                "commence_time": g_obj.get("commence_time", ""),
                "market_type": p["market_type"],
                "pick_team": p_team,
                "pick_label": p["player"],
                "locked_line": float(p.get("base_line", 0.0)),
                "locked_odds": int(p.get("base_odds_over", -110)),
                "locked_proj": float(p.get("projected_mean_mu", 0.0)),
                "locked_win_pct": round(float(p.get("model_win_prob", 0.5)) * 100.0, 2),
                "locked_ev_pct": float(p.get("ev_pct", 0.0)),
                "locked_tier_badge": p.get("tier_badge", "SMASH"),
                "locked_weather": _compact_wx_snap(g_obj.get("environmental_payload")),
                "late_weather_shift": False,
                "late_weather_shift_note": "",
                "live_line": float(p.get("base_line", 0.0)),
                "live_proj": float(p.get("projected_mean_mu", 0.0)),
                "live_ev_pct": float(p.get("ev_pct", 0.0)),
                "live_tier_badge": p.get("tier_badge", "SMASH"),
            })

        locked_traps_list = []
        for idx, (_, g_obj, trap_p, fade_p) in enumerate(porkys_candidates[:6], start=1):
            slot_lbl = f"DAY-SHIFT TRAP #{idx}" if idx <= 3 else f"KEEP IT IN YOUR PANTS #{idx}"
            locked_traps_list.append({
                "slot": slot_lbl,
                "is_core_three": (idx <= 3),
                "game_id": g_obj["game_id"],
                "league": g_obj["league"],
                "matchup": f"{g_obj['away_team']} @ {g_obj['home_team']}",
                "commence_time": g_obj.get("commence_time", ""),
                "trap_label": trap_p["player"],
                "trap_line": float(trap_p["base_line"]),
                "trap_proj": float(trap_p["projected_mean_mu"]),
                "trap_ev_pct": float(trap_p["ev_pct"]),
                "fade_label": fade_p["player"],
                "fade_line": float(fade_p["base_line"]),
                "fade_ev_pct": float(fade_p["ev_pct"]),
                "locked_weather": _compact_wx_snap(g_obj.get("environmental_payload")),
            })

        do_lock_now = bool(is_past_thu_lock_window and len(locked_picks_list) > 0)
        weekly_6pack_lock = {
            "week_key": cur_week_key,
            "week": dynamic_week_cur,
            "is_locked": do_lock_now,
            "status": "LOCKED_THURSDAY_DROP" if do_lock_now else "PREVIEW_LOCKS_THU_9AM_EST",
            "locked_at_utc": now_iso if do_lock_now else None,
            "last_checked_utc": now_iso,
            "picks": locked_picks_list,
            "pass_traps": locked_traps_list
        }
        print(f"[Thursday 6-Pack Lock] {weekly_6pack_lock['status']} for {cur_week_key}: {len(locked_picks_list)} Flagship picks + {len(locked_traps_list)} PASS traps.", flush=True)

    porkys_by_gid = {}
    for idx, (_, g, trap_p, fade_p) in enumerate(porkys_candidates[:6], start=1):
        slot_lbl = f"DAY-SHIFT TRAP #{idx}" if idx <= 3 else f"KEEP IT IN YOUR PANTS #{idx}"
        trap_p["porkys_slot"] = slot_lbl
        fade_line = float(fade_p["base_line"])
        p_ka = get_dedicated_engine(g.get("league", "NFL")).key_alt(fade_line, float(fade_p["projected_mean_mu"]), int(fade_p.get("base_odds_over", -110)))
        floor_hook = float(p_ka["alt_line"])
        fade_team = g["home_team"] if fade_p["player"].startswith(f"{g['home_team']} ") else g["away_team"]
        porkys_by_gid[g["game_id"]] = {
            "porkys_slot": slot_lbl,
            "is_core_three": (idx <= 3),
            "trap_label": trap_p["player"],
            "trap_line": float(trap_p["base_line"]),
            "trap_proj": float(trap_p["projected_mean_mu"]),
            "trap_ev_pct": float(trap_p["ev_pct"]),
            "fade_label": fade_p["player"],
            "fade_team": fade_team,
            "fade_line": fade_line,
            "fade_proj": float(fade_p["projected_mean_mu"]),
            "fade_ev_pct": float(fade_p["ev_pct"]),
            "safe_floor_hook": floor_hook,
            "safe_floor_label": p_ka["alt_str"],
            "safe_floor_win_pct": p_ka["alt_win_pct"],
            "result_floor": "PENDING",
            "result_straight": "PENDING",
            "floor_miss_by": 0.0,
            "straight_miss_by": 0.0,
            "trap_dodged": None
        }

    # LIVE IN-PROGRESS CARRY-FORWARD: Keep started games on games_slate (with frozen pre-kick lines)
    # even after The Odds API drops them at kickoff, until ESPN/theScore marks them FINAL!
    if old_games:
        active_pairs_now = {
            (g.get("league", "NFL"), tuple(sorted((_norm_fb_code(g.get("away_team", "")), _norm_fb_code(g.get("home_team", ""))))))
            for g in games_slate
        }
        carried = 0
        for og in old_games:
            if not isinstance(og, dict):
                continue
            o_lg = og.get("league", "NFL")
            o_a, o_h = _norm_fb_code(og.get("away_team", "")), _norm_fb_code(og.get("home_team", ""))
            o_pair = (o_lg, tuple(sorted((o_a, o_h))))
            if o_pair in active_pairs_now:
                continue
            o_dt = _parse_iso_dt_utc(og.get("commence_time", ""))
            if not o_dt:
                continue
            hrs_since = (now_utc - o_dt).total_seconds() / 3600.0
            if not (-(PRE_KICK_LOCK_LEAD_MINUTES / 60.0) <= hrs_since <= 5.5):
                continue
            ev_chk = lookup_espn_event(espn_scores, o_lg, o_a, o_h, og.get("away_full_name", ""), og.get("home_full_name", ""), commence_str=og.get("commence_time", ""))
            if ev_chk and (ev_chk.get("completed") or ev_chk.get("state") == "post"):
                continue
            og = dict(og)
            og["is_card_locked"] = True
            games_slate.append(og)
            active_pairs_now.add(o_pair)
            carried += 1
        # Self-heal fallback: if a live NFL/NCAAF game was already dropped from old_games on an earlier run
        # (surviving in historical_ledger.entries with pre_kick_snapshot), restore it onto games_slate until FINAL!
        old_led_for_carry = (old_payload.get("historical_ledger") or {}).get("entries") or {}
        for l_gid, l_ent in old_led_for_carry.items():
            if not isinstance(l_ent, dict) or l_ent.get("status") == "FINAL":
                continue
            l_snap = l_ent.get("pre_kick_snapshot")
            if not isinstance(l_snap, dict) or l_snap.get("vegas_home_spread") is None:
                continue
            l_lg = str(l_ent.get("league") or ("NCAA" if str(l_gid).startswith("NCAA_") else "NFL")).upper()
            if l_lg not in ("NFL", "NCAA"):
                continue
            l_a, l_h = _norm_fb_code(l_ent.get("away_team", "")), _norm_fb_code(l_ent.get("home_team", ""))
            l_pair = (l_lg, tuple(sorted((l_a, l_h))))
            if not l_a or not l_h or l_pair in active_pairs_now:
                continue
            l_dt = _parse_iso_dt_utc(l_ent.get("commence_time", ""))
            if not l_dt:
                continue
            l_hrs = (now_utc - l_dt).total_seconds() / 3600.0
            ev_l = lookup_espn_event(espn_scores, l_lg, l_a, l_h, l_ent.get("away_full_name", ""), l_ent.get("home_full_name", ""), commence_str=l_ent.get("commence_time", ""))
            if ev_l and (ev_l.get("completed") or ev_l.get("state") == "post"):
                continue
            is_live_l = bool(ev_l and ev_l.get("state") == "in")
            if not (is_live_l or (-(PRE_KICK_LOCK_LEAD_MINUTES / 60.0) <= l_hrs <= 5.5)):
                continue
            v_hsp = float(l_snap["vegas_home_spread"])
            v_tot = float(l_snap.get("vegas_total_line") or 44.5)
            sr_l = l_ent.get("spread_record") or {}
            tr_l = l_ent.get("total_record") or {}
            mr_l = l_ent.get("ml_record") or {}
            sp_tm = _norm_fb_code(sr_l.get("pick_team") or l_h)
            sp_is_h = (sp_tm == l_h)
            sp_tier = sr_l.get("tier_badge") or "TOO_CLOSE"
            tot_tier = tr_l.get("tier_badge") or "TOO_CLOSE"
            re_props = [
                {
                    "player": f"{l_h} Spread ({v_hsp:+.1f}) ({l_h} vs {l_a})",
                    "market_type": "spread", "base_line": v_hsp,
                    "base_odds_over": int(sr_l.get("odds") or -110), "base_odds_under": -110,
                    "tier_badge": sp_tier if sp_is_h else ("DIVERGENCE" if sp_tier == "DIVERGENCE" else "TOO_CLOSE"),
                    "divergence_quarantined": (sp_tier == "DIVERGENCE"),
                    "is_diamond": bool(sp_is_h and sr_l.get("is_diamond")),
                    "conv_tier": sr_l.get("conv_tier", "") if sp_is_h else "",
                    "conv_label": sr_l.get("conv_label", "") if sp_is_h else "",
                    "flagship_slot": sr_l.get("flagship_slot", "") if sp_is_h else "",
                },
                {
                    "player": f"{l_a} Spread ({-v_hsp:+.1f}) ({l_a} @ {l_h})",
                    "market_type": "spread", "base_line": -v_hsp,
                    "base_odds_over": int(sr_l.get("odds") or -110), "base_odds_under": -110,
                    "tier_badge": sp_tier if (not sp_is_h) else ("DIVERGENCE" if sp_tier == "DIVERGENCE" else "TOO_CLOSE"),
                    "divergence_quarantined": (sp_tier == "DIVERGENCE"),
                    "is_diamond": bool((not sp_is_h) and sr_l.get("is_diamond")),
                    "conv_tier": sr_l.get("conv_tier", "") if (not sp_is_h) else "",
                    "conv_label": sr_l.get("conv_label", "") if (not sp_is_h) else "",
                    "flagship_slot": sr_l.get("flagship_slot", "") if (not sp_is_h) else "",
                },
                {
                    "player": f"{l_a}@{l_h} Total ({tr_l.get('tip_direction', 'O')} {v_tot}) ({l_a} @ {l_h})",
                    "market_type": "total", "base_line": v_tot,
                    "base_odds_over": int(tr_l.get("odds") or -110), "base_odds_under": -110,
                    "tier_badge": tot_tier, "divergence_quarantined": (tot_tier == "DIVERGENCE"),
                    "is_diamond": bool(tr_l.get("is_diamond")),
                    "conv_tier": tr_l.get("conv_tier", ""), "conv_label": tr_l.get("conv_label", ""),
                    "flagship_slot": tr_l.get("flagship_slot", ""),
                },
            ]
            if l_snap.get("home_ml_odds") is not None and l_snap.get("away_ml_odds") is not None:
                h_ml_l, a_ml_l = int(round(float(l_snap["home_ml_odds"]))), int(round(float(l_snap["away_ml_odds"])))
                re_props.append({
                    "player": f"{l_h} ML ({h_ml_l:+d}) ({l_h} vs {l_a})",
                    "team": l_h, "market_type": "moneyline", "is_away_player": False, "base_line": 0.0,
                    "base_odds_over": h_ml_l, "base_odds_under": a_ml_l, "is_underdog": (h_ml_l > 0),
                    "tier_badge": (mr_l.get("tier_badge") or "TOO_CLOSE") if (_norm_fb_code(mr_l.get("pick_team") or "") == l_h) else "TOO_CLOSE",
                })
                re_props.append({
                    "player": f"{l_a} ML ({a_ml_l:+d}) ({l_a} @ {l_h})",
                    "team": l_a, "market_type": "moneyline", "is_away_player": True, "base_line": 0.0,
                    "base_odds_over": a_ml_l, "base_odds_under": h_ml_l, "is_underdog": (a_ml_l > 0),
                    "tier_badge": (mr_l.get("tier_badge") or "TOO_CLOSE") if (_norm_fb_code(mr_l.get("pick_team") or "") == l_a) else "TOO_CLOSE",
                })
            env_l = dict(l_snap.get("environmental_payload") or {})
            circ_l = dict(l_snap.get("circadian_payload") or {})
            games_slate.append({
                "game_id": l_ent.get("game_id") or l_gid, "league": l_lg,
                "is_card_locked": True,
                "locked_at_utc": l_snap.get("locked_at_utc") or now_iso,
                "home_team": l_h, "away_team": l_a,
                "home_full_name": l_ent.get("home_full_name") or l_h,
                "away_full_name": l_ent.get("away_full_name") or l_a,
                "commence_time": l_ent.get("commence_time") or "",
                "kickoff_local_hour": l_snap.get("kickoff_local_hour", 13),
                "hfa_base": l_snap.get("hfa_base", 0.0 if env_l.get("neutral_site") else (NCAA_HFA_BASE if l_lg == "NCAA" else PI_OVER_PHI_HFA)),
                "expected_plays": l_snap.get("expected_plays", 126),
                "neutral_site": bool(env_l.get("neutral_site") or circ_l.get("neutral_site")),
                "venue_name": str((ev_l or {}).get("venue_name") or ""),
                "spread_divergence_pts": l_snap.get("spread_divergence_pts"),
                "divergence_alert": bool(l_snap.get("divergence_alert", False)),
                "v250_model": l_snap.get("v250_model"),
                "environmental_payload": env_l,
                "circadian_payload": circ_l,
                "team_telemetry": dict(l_snap.get("team_telemetry") or {"home": {}, "away": {}}),
                "props_board": re_props,
            })
            active_pairs_now.add(l_pair)
            carried += 1
        if carried:
            print(f"[LIVE CARRY-FORWARD] Kept {carried} in-progress Football game(s) on Picks Board with frozen pre-kick lines.")

    # ZERO-WIPEOUT SAFEGUARD: If Odds API failed / hit 0 credits for NFL or NCAA, preserve previous games
    # instead of overwriting data.json with an empty [] slate!
    live_nfl_cnt = sum(1 for g in games_slate if g.get("league") == "NFL")
    live_ncaa_cnt = sum(1 for g in games_slate if g.get("league") == "NCAA")
    if live_nfl_cnt == 0 and old_games:
        preserved_nfl = [g for g in old_games if g.get("league") == "NFL"]
        if preserved_nfl:
            print(f"[SAFEGUARD] Odds API returned 0 NFL games — preserving {len(preserved_nfl)} existing NFL games from previous data.json.")
            games_slate.extend(preserved_nfl)
    if live_ncaa_cnt == 0 and old_games:
        preserved_ncaa = [g for g in old_games if g.get("league") == "NCAA"]
        if preserved_ncaa:
            print(f"[SAFEGUARD] Odds API returned 0 NCAA games — preserving {len(preserved_ncaa)} existing NCAA games from previous data.json.")
            games_slate.extend(preserved_ncaa)

    if not live_ranked_ncaa:
        old_ranked = (old_payload.get("slate_info") or {}).get("ranked_ncaa_teams")
        if isinstance(old_ranked, list) and old_ranked:
            live_ranked_ncaa = old_ranked

    # Strip legacy non-QB IR pollution from any preserved games so live UI reflects clean ΔQB-only math
    for pg in games_slate:
        for side_k in ("home", "away"):
            t_blk = (pg.get("team_telemetry") or {}).get(side_k)
            if isinstance(t_blk, dict):
                t_blk["qb_replacement_delta"] = get_verified_qb_delta(t_blk)

    # Single-Source Active Game Consistency Check (ensures v250_model <-> props_board <-> why_bullets agree 1:1)
    for _pg_par in games_slate:
        _reconcile_active_game_parity(_pg_par)

    # Zero-weight WHY THE PICK receipts (strictly read-only attribution; zero effect on fair lines)
    if HAS_WHY_ENGINE:
        _why_cnt = why_eng.attach_football_why_bullets(games_slate)
        print(f"[WHY Engine] Attached deterministic WHY receipts to {_why_cnt} NFL/NCAA game(s) ($0).")

    existing_ledger = old_payload.get("historical_ledger") if isinstance(old_payload.get("historical_ledger"), dict) else {"entries": {}, "summary": {}}
    updated_ledger = update_and_grade_ledger(existing_ledger, games_slate, espn_scores, now_utc, porkys_by_gid, old_games=old_games, weekly_6pack_lock=weekly_6pack_lock)

    updated_dv_cal = old_payload.get("davinci_calibration") if isinstance(old_payload.get("davinci_calibration"), dict) else None
    if HAS_DV_CAL:
        def _resolve_fb_espn_eid(ent):
            hit = lookup_espn_event(
                espn_scores, ent.get("league", "NFL"),
                ent.get("away_team", ""), ent.get("home_team", ""),
                ent.get("away_full_name", ""), ent.get("home_full_name", ""),
                commence_str=str(ent.get("commence_time") or "")
            )
            if hit and hit.get("event_id"):
                return str(hit["event_id"]), bool(hit.get("_espn_swapped"))
            return "", False
        updated_dv_cal = dv_cal.update_davinci_calibration(
            updated_dv_cal,
            updated_ledger.get("entries") or {},
            sport="football",
            espn_event_id_resolver=_resolve_fb_espn_eid,
            now_utc=now_utc,
        )

    dynamic_week = dynamic_week_cur

    master_payload = {
        "slate_info": {
            "league": "NFL_NCAA",
            "week": dynamic_week,
            "last_updated": now_iso,
            "telemetry_version": "v254.3_truth_parity_fb_clv_lock_integrity_living_gate_nfl2536_ncaa131",
            "odds_api_key_slot": ODDS_API_STATUS.get("key_slot"),
            "odds_api_credits_remaining": ODDS_API_STATUS.get("credits_remaining"),
            "key_1_credits_remaining": ODDS_API_STATUS.get("key_1_remaining"),
            "key_2_credits_remaining": ODDS_API_STATUS.get("key_2_remaining"),
            "weather_crosscheck_stats": nws_wx_stats,
            "venue_crosscheck_stats": venue_check_stats,
            "weekly_6pack_status": weekly_6pack_lock.get("status"),
            "weekly_6pack_locked_at": weekly_6pack_lock.get("locked_at_utc"),
            "ranked_ncaa_teams": live_ranked_ncaa
        },
        "weekly_6pack_lock": weekly_6pack_lock,
        "games": games_slate,
        "historical_ledger": updated_ledger,
        "davinci_calibration": updated_dv_cal
    }
    if HAS_LIVING_GATE:
        try:
            _lg_fb = living_gate.attach_football_living_gate(master_payload) or {}
            _nfl_lg = _lg_fb.get("NFL") or {}
            _ncaa_lg = _lg_fb.get("NCAA") or {}
            _nfl_sp = len((_nfl_lg.get("top3_spread") or []))
            _nfl_to = len((_nfl_lg.get("top3_total") or []))
            _ncaa_sp = len((_ncaa_lg.get("top3_spread") or []))
            _ncaa_to = len((_ncaa_lg.get("top3_total") or []))
            print(f"[Living Meta-Gate v2.0 Shadow] NFL Top-3 (SP:{_nfl_sp}, TO:{_nfl_to}) | NCAA Top-3 (SP:{_ncaa_sp}, TO:{_ncaa_to}) [read-only].", flush=True)
        except Exception as _lg_run_err:
            print(f"[Living Meta-Gate Shadow Notice] {_lg_run_err}", flush=True)
    return master_payload

def write_atomic_json(payload, filepath=DATA_FILE):
    assert os.path.basename(str(filepath)) == "data.json", f"ISOLATION VIOLATION: Football scraper cannot write {filepath}"
    temp_path = f"{filepath}.tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    os.replace(temp_path, filepath)

def run_daemon():
    print("=========================================================")
    print(" DIXPIX QUANTITATIVE ENGINE -- DUAL-LEAGUE LIVE DAEMON (NFL v253.2 ALL-POS 3-PATH FIB5 | NCAA v1.0 ISOLATED C4/C8 TIGHT BADGES)")
    print(f" Target Feed: ./{DATA_FILE} | Refresh Cadence: {POLL_INTERVAL_SECONDS}s")
    print("=========================================================")

    while True:
        try:
            payload = build_master_payload()
            write_atomic_json(payload, DATA_FILE)
            timestamp = payload["slate_info"]["last_updated"]
            print(f"[{timestamp}] Synced {len(payload['games'])} NFL/NCAA matchups + graded ledger to {DATA_FILE}")
        except Exception as err:
            print(f"[Scraper Error] {err}")
        time.sleep(POLL_INTERVAL_SECONDS)

def refresh_imminent_local_weather_only():
    """
    $0 Odds-API-Credit 30-Minute Pre-Kickoff Weather & Storm Verifier (--weather-refresh):
      - Loads existing data.json and checks if any unlocked outdoor game kicks off inside 3.5 hours.
      - If none qualify, exits immediately in <1s with zero file writes (zero noisy git commits!).
      - For qualifying imminent outdoor games, refreshes Open-Meteo + NWS Hourly + NOAA AWC METAR/SPECI
        + NWS Active Alerts, updates environmental_payload, adjusts total projection & heavy-storm badge
        delta cleanly without burning a single Odds API credit, and writes data.json atomically.
    """
    payload = load_existing_payload()
    games = payload.get("games") if isinstance(payload, dict) else None
    if not isinstance(games, list) or not games:
        print("[30m Weather Refresh] No existing games in data.json — skipping.")
        return False

    now_utc = datetime.now(timezone.utc)
    now_iso = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    updated_count = 0

    for g in games:
        if not isinstance(g, dict):
            continue
        env = g.get("environmental_payload") or {}
        if env.get("is_dome"):
            continue
        c_str = g.get("commence_time", "")
        dt_kick = _parse_iso_dt_utc(c_str)
        if not dt_kick:
            continue
        hrs_ahead = (dt_kick - now_utc).total_seconds() / 3600.0
        if g.get("is_card_locked") or hrs_ahead <= (PRE_KICK_LOCK_LEAD_MINUTES / 60.0) or hrs_ahead > 3.5:
            continue

        v_lat = g.get("venue_lat")
        v_lon = g.get("venue_lon")
        if v_lat is None or v_lon is None:
            continue
        v_elev = env.get("elevation_m", 0)
        hc = g.get("home_team", "")
        is_neu = bool(g.get("neutral_site", False))
        old_drag = float(env.get("smooth_wind_drag", 0.0) or 0.0)
        old_hs_dia = bool(env.get("heavy_storm_diamond_eligible", env.get("heavy_storm", False)))

        if HAS_V250_CORE:
            new_wx = v250.fetch_kickoff_hourly_weather(v_lat, v_lon, c_str, elev_m=v_elev, is_dome=False, home_code=("" if is_neu else hc))
        else:
            new_wx = dict(env)
        nws_wx = fetch_nws_kickoff_hourly_weather(v_lat, v_lon, c_str, now_utc=now_utc)
        loc_obs = fetch_local_metar_and_nws_alerts(v_lat, v_lon, c_str, now_utc=now_utc)
        new_wx = reconcile_nws_and_open_meteo_weather(new_wx, nws_wx, local_obs=loc_obs, venue_lat=v_lat, venue_lon=v_lon)
        new_wx["neutral_site"] = is_neu

        new_drag = float(new_wx.get("smooth_wind_drag", old_drag) or 0.0)
        drag_delta = round(new_drag - old_drag, 2)
        new_hs = bool(new_wx.get("heavy_storm", False))
        new_hs_dia = bool(new_wx.get("heavy_storm_diamond_eligible", new_hs))
        new_eff_w = float(new_wx.get("eff_wind_mph", new_wx.get("wind_mph", 0.0)) or 0.0)
        g["environmental_payload"] = new_wx

        ht = (g.get("team_telemetry") or {}).get("home")
        if isinstance(ht, dict):
            ht["weather_total_drag"] = new_drag
            if ht.get("v250_fair_total") is not None and abs(drag_delta) >= 0.05:
                ht["v250_fair_total"] = round(max(28.0, min(78.0, float(ht["v250_fair_total"]) + drag_delta)), 1)

        vm = g.get("v250_model")
        if isinstance(vm, dict):
            vm["smooth_wind_drag"] = new_drag
            vm["heavy_storm"] = new_hs
            vm["wx_tag"] = f"{int(round(new_wx.get('temperature_f', 54)))}F/{new_eff_w:.0f}mph"
            if vm.get("fair_tot") is not None and abs(drag_delta) >= 0.05:
                vm["fair_tot"] = round(max(28.0, min(78.0, float(vm["fair_tot"]) + drag_delta)), 1)

        refreshed_tot_prop = None
        for p in (g.get("props_board") or []):
            if p.get("market_type") != "total":
                continue
            refreshed_tot_prop = p
            v_tot = float(p.get("base_line", 45.0))
            if abs(drag_delta) >= 0.05 and p.get("projected_mean_mu") is not None:
                new_ft = round(max(28.0, min(78.0, float(p["projected_mean_mu"]) + drag_delta)), 1)
                p["projected_mean_mu"] = new_ft
                t_dir = "U" if new_ft < v_tot else "O"
                if p.get("balls_deep_proj") is not None:
                    new_bd = round(max(28.0, min(78.0, float(p["balls_deep_proj"]) + drag_delta)), 1)
                    new_bd = min(v_tot - 0.2, new_bd) if t_dir == "U" else max(v_tot + 0.2, new_bd)
                    p["balls_deep_proj"] = round(new_bd, 1)
                p["player"] = f"{g['away_team']}@{g['home_team']} Total ({t_dir} {v_tot}) ({g['away_team']} @ {g['home_team']})"
                lg_e = get_dedicated_engine(g.get("league", "NFL"))
                _wx_platt = _f((vm or {}).get("tot_platt_lambda"), 1.0)
                p_prob = max(0.50, _calc_platt_prob(abs(new_ft - v_tot), lg_e.total_logistic_k, _wx_platt))
                p["model_win_prob"] = round(p_prob, 4)
                p["ev_pct"] = calc_ev_pct(p_prob, int(p.get("base_odds_over", -110) or -110))
                bd_use = float(p.get("balls_deep_proj", new_ft))
                p_bd_prob = p_prob if abs(bd_use - new_ft) < 1e-4 else max(0.50, _calc_platt_prob(abs(bd_use - v_tot), lg_e.total_logistic_k, _wx_platt))
                p["balls_deep_win_prob"] = round(p_bd_prob, 4)
                p["balls_deep_ev_pct"] = calc_ev_pct(p_bd_prob, int(p.get("base_odds_over", -110) or -110))
                s_ln = (math.floor(v_tot + 4.0) + 0.5) if t_dir == "U" else (math.floor(v_tot - 4.0) + 0.5)
                s_prob = min(0.94, max(0.55, lg_e.total_win_prob((s_ln - bd_use) if t_dir == "U" else (bd_use - s_ln))))
                p["key_alt_dir"] = t_dir
                p["key_alt_line"] = s_ln
                p["key_alt_label"] = f"Alt {t_dir} {s_ln:.1f} (-175)"
                p["key_alt_win_pct"] = round(s_prob * 100.0, 1)
                p["key_alt_ev_pct"] = calc_ev_pct(s_prob, -175)
                if isinstance(vm, dict):
                    vm["fair_tot"] = new_ft
                    vm["tot_dir"] = t_dir
                    vm["tot_pick"] = f"{t_dir} {v_tot}"
                    vm["tot_win_prob"] = round(p_prob, 4)
                    vm["tot_ev_pct"] = p["ev_pct"]
                _reconcile_active_game_parity(g, prefer_prop_total=True)
            if new_hs_dia and not old_hs_dia:
                p["tier_badge"] = "SMASH"
                p["is_diamond"] = True
                p["conv_tier"] = "X1_WIND_UNDER"
                p["conv_label"] = f"[DIAMOND] Heavy Storm UNDER (Rain/{new_eff_w:.0f}mph METAR)"
                if isinstance(vm, dict):
                    vm["tot_tier"] = "SMASH"
                    vm["tot_is_diamond"] = True
                    vm["tot_conv_tier"] = "X1_WIND_UNDER"
                    vm["tot_conv_label"] = p["conv_label"]
            elif (not new_hs_dia) and p.get("conv_tier") == "X1_WIND_UNDER" and new_eff_w < 15.0:
                p["tier_badge"] = "TOO_CLOSE"
                p["is_diamond"] = False
                p["conv_tier"] = "SW_DRY_HOLD"
                p["conv_label"] = ""
                if isinstance(vm, dict):
                    vm["tot_tier"] = "TOO_CLOSE"
                    vm["tot_is_diamond"] = False
                    vm["tot_conv_tier"] = "SW_DRY_HOLD"
                    vm["tot_conv_label"] = ""

        led_entries = (payload.get("historical_ledger") or {}).get("entries") or {}
        le = led_entries.get(g.get("game_id"))
        if isinstance(le, dict) and not le.get("is_locked") and le.get("status") == "PRE_GAME":
            snap = le.get("pre_kick_snapshot")
            if isinstance(snap, dict):
                snap["environmental_payload"] = dict(new_wx)
                if isinstance(vm, dict):
                    snap["v250_model"] = dict(vm)
            le_tr = le.get("total_record")
            if isinstance(le_tr, dict) and refreshed_tot_prop and not le_tr.get("flagship_slot"):
                _rv_tot = float(refreshed_tot_prop.get("base_line", le_tr.get("vegas_closing_line", 45.0)))
                _r_ft = float(refreshed_tot_prop.get("projected_mean_mu", le_tr.get("tip_proj", _rv_tot)))
                _r_dir = "U" if _r_ft < _rv_tot else "O"
                le_tr.update({
                    "pick_label": refreshed_tot_prop["player"],
                    "tip_proj": _r_ft,
                    "tip_direction": _r_dir,
                    "direction": _r_dir,
                    "tip_win_pct": round(float(refreshed_tot_prop.get("model_win_prob", 0.5)) * 100.0, 2),
                    "tip_ev_pct": float(refreshed_tot_prop.get("ev_pct", 0.0)),
                    "balls_deep_proj": float(refreshed_tot_prop.get("balls_deep_proj", _r_ft)),
                    "balls_deep_direction": _r_dir,
                    "safe_total_dir": _r_dir,
                    "safe_total_line": refreshed_tot_prop.get("key_alt_line", le_tr.get("safe_total_line")),
                    "safe_total_label": refreshed_tot_prop.get("key_alt_label", le_tr.get("safe_total_label")),
                    "tier_badge": refreshed_tot_prop.get("tier_badge", le_tr.get("tier_badge")),
                    "is_diamond": bool(refreshed_tot_prop.get("is_diamond", False)),
                    "conv_tier": refreshed_tot_prop.get("conv_tier", ""),
                    "conv_label": refreshed_tot_prop.get("conv_label", ""),
                })
        if HAS_WHY_ENGINE:
            why_eng.attach_football_why_bullets([g])
        updated_count += 1
        _cc = new_wx.get("weather_crosscheck") or {}
        print(
            f"  [30m METAR Check] {g.get('away_team')}@{g.get('home_team')} (T-{hrs_ahead:.1f}h): "
            f"stn={_cc.get('metar_station') or '--'} wx='{_cc.get('metar_wx') or '--'}' "
            f"status={_cc.get('metar_status')} precip={new_wx.get('precipitation')}mm drag={old_drag}->{new_drag}"
        )

    if updated_count > 0:
        payload.setdefault("slate_info", {})["last_weather_verified"] = now_iso
        payload["slate_info"]["last_updated"] = now_iso
        if HAS_LIVING_GATE:
            try:
                living_gate.attach_football_living_gate(payload)
            except Exception as _lg_wx_err:
                print(f"[Living Meta-Gate Weather Refresh Notice] {_lg_wx_err}")
        write_atomic_json(payload, DATA_FILE)
        print(f"[30m Weather Refresh] Updated {updated_count} imminent outdoor game(s) ($0 Odds API credits).")
        return True
    print("[30m Weather Refresh] 0 outdoor games inside 3.5h kickoff window — no changes.")
    return False


if __name__ == "__main__":
    import sys as _sys
    _args = set(_sys.argv[1:])
    _free_mode = ("--free-odds" in _args) or (os.environ.get("DIXPIX_FREE_ODDS_ONLY", "").strip().lower() in ("1", "true", "yes"))
    _pull_props = ("--props" in _args) or (os.environ.get("DIXPIX_PULL_PLAYER_PROPS", "").strip().lower() in ("1", "true", "yes"))
    if "--weather-refresh" in _args:
        refresh_imminent_local_weather_only()
    elif "--free-odds" in _args or "--once" in _args or os.environ.get("GITHUB_ACTIONS") == "true":
        payload = build_master_payload(free_only=_free_mode, pull_props=_pull_props)
        write_atomic_json(payload, DATA_FILE)
        _mode_lbl = "Free-Odds $0" if _free_mode else "Full"
        print(f"[Cloud Scraper ({_mode_lbl})] Successfully synced {len(payload['games'])} NFL + NCAA games to {DATA_FILE}")
    else:
        run_daemon()
