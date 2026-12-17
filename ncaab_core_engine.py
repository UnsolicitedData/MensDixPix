#!/usr/bin/env python3
"""
DIXPIX MEN'S COLLEGE BASKETBALL (NCAAB) — 13-MODULE HARDWOOD QUANTITATIVE CORE (v333.0)
100% Isolated from Football (v250_core_engine.py / scraper.py / data.json untouched).
Synced 1:1 with js/math_engine.js (v333 DixPixNcaabEngine) & js/app_controller.js (v268.0 HoopsState).

Architecture:
  - $0 Live Data: SportsDataverse hoopR-mbb-data (espn_mens_college_basketball_team_boxscores +
    player_boxscores for real bench_min_pct) + ESPN MBB Scoreboard / Rankings / Teams API.
  - Zero-Tier 15-Pass Ridge SOS Solver across all ~364 D-I teams (AdjO, AdjD, AdjPace per 40 min,
    margin-capped at +/-25 pts, neutralized HFA +/-1.625, exponential recency decay).
  - Location-Synced Venue & Neutral-Site Resolution: Unordered ESPN (away, home) / (home, away)
    matching + High-Altitude & MTE Ballroom/Dome Directory + $0 Open-Meteo Geocoding with persistent
    cache (hoops_venue_cache.json) so every campus and neutral gym locks exact lat/lon/elev/tz/sightline.
  - M7: Indoor Arena Air Density (rho), Ball-PSI Elevation Shift (>=4,000 ft) & Sightline 3PT Mod.
  - M8: MTE 3-in-4 / B2B Schedule Compression, Road Travel & Body-Clock Early Tip Strain.
  - M9: Pace-Adjusted Net Rating + 3PT-Luck Regression + Star Injury Delta + Strict No-Overrule Guardrail.
  - M11: 10-Zone Elevation (Neutral-Site Net Delta) + Bench/Rotation Depth Stamina (zero reb overlap).
  - M12: Live-Ball Steals + Rim-Protection Blocks + Dead-Ball Turnovers + 2H Free-Throw Closer Matrix.
  - M13: Sacred Geometry Glass Control (Offensive + Defensive Rebounds OReb%/DReb%) + Havoc (M_rise).
"""

import csv
import gzip
import io
import json
import math
import os
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixHoopsEngine/333.0",
    "Accept": "application/json",
}

# ==============================================================================
# CONSTANTS (LOCKED 1:1 WITH math_engine.js v333 DixPixNcaabEngine)
# ==============================================================================
PHI = 1.6180339887
SACRED_PHI_OVER_PI = PHI / math.pi          # ~0.5150362
LOGISTIC_K_TIGHT = PHI / (4.0 * math.pi)    # ~0.12875903

FIB_T1 = 34
FIB_T2 = 21
FIB_T3 = 13
FIB_T4 = 8
FIB_SUM = 76

NCAAB_HFA_BASE = 3.25
NCAAB_TOTAL_INTERCEPT = 144.5
NCAAB_SPREAD_LOGISTIC_K = 0.155
NCAAB_TOTAL_LOGISTIC_K = LOGISTIC_K_TIGHT
NCAAB_SMASH_EV_CUTOFF = 10.0
NCAAB_PASS_EV_CUTOFF = -19.0
NCAAB_DIV_CAP_TOP25_SP = 6.5
NCAAB_DIV_CAP_UNRANKED_SP = 8.5
NCAAB_DIV_CAP_TOTAL = 8.0
NCAAB_BLOWOUT_CAP = 22.5
QUARTER_KELLY_MAX_CAP_PCT = 4.0

SIGHTLINE_EFG_PENALTY = {
    "campus": 0.0,
    "neutral_arena": -0.8,
    "ballroom": -2.4,
    "dome": -2.8,
}

POWER_CONFERENCES = {"ACC", "BIG TEN", "BIG 10", "B1G", "BIG 12", "B12", "SEC", "BIG EAST", "BE"}

VENUE_CACHE_FILE = "hoops_venue_cache.json"
_VENUE_GEO_CACHE = {}
_GEO_MISSES = set()

_IANA_STD_TZ_MAP = {
    "America/New_York": -5, "America/Detroit": -5, "America/Indiana/Indianapolis": -5,
    "America/Kentucky/Louisville": -5, "America/Toronto": -5, "America/Nassau": -5,
    "America/Chicago": -6, "America/Mexico_City": -6, "America/Winnipeg": -6,
    "America/Denver": -7, "America/Phoenix": -7, "America/Boise": -7, "America/Edmonton": -7,
    "America/Los_Angeles": -8, "America/Vancouver": -8,
    "America/Anchorage": -9, "Pacific/Honolulu": -10, "America/Puerto_Rico": -4,
}

# Known High-Altitude D-I Campuses (exact arena lat, lon, elev_m, tz)
HIGH_ALT_CAMPUS_ARENAS = {
    "WYO":  {"venue": "Arena-Auditorium",           "lat": 41.31, "lon": -105.57, "elev_m": 2200, "tz": -7, "city": "Laramie",       "state": "WY"},
    "NAU":  {"venue": "Walkup Skydome",             "lat": 35.18, "lon": -111.65, "elev_m": 2134, "tz": -7, "city": "Flagstaff",     "state": "AZ"},
    "AFA":  {"venue": "Clune Arena",                "lat": 39.01, "lon": -104.84, "elev_m": 2018, "tz": -7, "city": "USAFA",         "state": "CO"},
    "SUU":  {"venue": "America First Event Center", "lat": 37.67, "lon": -113.07, "elev_m": 1782, "tz": -7, "city": "Cedar City",    "state": "UT"},
    "DEN":  {"venue": "Hamilton Gymnasium",         "lat": 39.68, "lon": -104.96, "elev_m": 1640, "tz": -7, "city": "Denver",        "state": "CO"},
    "COLO": {"venue": "CU Events Center",           "lat": 40.00, "lon": -105.26, "elev_m": 1624, "tz": -7, "city": "Boulder",       "state": "CO"},
    "UNM":  {"venue": "The Pit",                    "lat": 35.07, "lon": -106.63, "elev_m": 1554, "tz": -7, "city": "Albuquerque",   "state": "NM"},
    "CSU":  {"venue": "Moby Arena",                 "lat": 40.58, "lon": -105.09, "elev_m": 1525, "tz": -7, "city": "Fort Collins",  "state": "CO"},
    "UNCO": {"venue": "Bank of Colorado Arena",     "lat": 40.40, "lon": -104.70, "elev_m": 1445, "tz": -7, "city": "Greeley",       "state": "CO"},
    "MTST": {"venue": "Brick Breeden Fieldhouse",   "lat": 45.67, "lon": -111.05, "elev_m": 1469, "tz": -7, "city": "Bozeman",       "state": "MT"},
    "USU":  {"venue": "Dee Glen Smith Spectrum",    "lat": 41.75, "lon": -111.81, "elev_m": 1455, "tz": -7, "city": "Logan",         "state": "UT"},
    "WEB":  {"venue": "Dee Events Center",          "lat": 41.19, "lon": -111.95, "elev_m": 1433, "tz": -7, "city": "Ogden",         "state": "UT"},
    "UTAH": {"venue": "Jon M. Huntsman Center",     "lat": 40.76, "lon": -111.84, "elev_m": 1417, "tz": -7, "city": "Salt Lake City","state": "UT"},
    "BYU":  {"venue": "Marriott Center",            "lat": 40.25, "lon": -111.65, "elev_m": 1417, "tz": -7, "city": "Provo",         "state": "UT"},
    "UVU":  {"venue": "UCCU Center",                "lat": 40.28, "lon": -111.72, "elev_m": 1415, "tz": -7, "city": "Orem",          "state": "UT"},
    "NEV":  {"venue": "Lawlor Events Center",       "lat": 39.55, "lon": -119.82, "elev_m": 1373, "tz": -8, "city": "Reno",          "state": "NV"},
    "IDST": {"venue": "Reed Gym",                   "lat": 42.86, "lon": -112.43, "elev_m": 1360, "tz": -7, "city": "Pocatello",     "state": "ID"},
    "NMSU": {"venue": "Pan American Center",        "lat": 32.28, "lon": -106.74, "elev_m": 1189, "tz": -7, "city": "Las Cruces",    "state": "NM"},
    "UTEP": {"venue": "Don Haskins Center",         "lat": 31.77, "lon": -106.51, "elev_m": 1189, "tz": -7, "city": "El Paso",       "state": "TX"},
    "APP":  {"venue": "Holmes Convocation Center",  "lat": 36.21, "lon": -81.68,  "elev_m": 1016, "tz": -5, "city": "Boone",         "state": "NC"},
    "TTU":  {"venue": "United Supermarkets Arena",  "lat": 33.58, "lon": -101.89, "elev_m": 976,  "tz": -6, "city": "Lubbock",       "state": "TX"},
    "MONT": {"venue": "Dahlberg Arena",             "lat": 46.86, "lon": -113.98, "elev_m": 978,  "tz": -7, "city": "Missoula",      "state": "MT"},
    "BSU":  {"venue": "ExtraMile Arena",            "lat": 43.60, "lon": -116.20, "elev_m": 823,  "tz": -7, "city": "Boise",         "state": "ID"},
    "UTU":  {"venue": "Burns Arena",                "lat": 37.10, "lon": -113.56, "elev_m": 872,  "tz": -7, "city": "St. George",    "state": "UT"},
    "WSU":  {"venue": "Beasley Coliseum",           "lat": 46.73, "lon": -117.16, "elev_m": 775,  "tz": -8, "city": "Pullman",       "state": "WA"},
    "ARIZ": {"venue": "McKale Center",              "lat": 32.23, "lon": -110.95, "elev_m": 738,  "tz": -7, "city": "Tucson",        "state": "AZ"},
    "VT":   {"venue": "Cassell Coliseum",           "lat": 37.22, "lon": -80.42,  "elev_m": 627,  "tz": -5, "city": "Blacksburg",    "state": "VA"},
    "UNLV": {"venue": "Thomas & Mack Center",       "lat": 36.10, "lon": -115.14, "elev_m": 610,  "tz": -8, "city": "Las Vegas",     "state": "NV"},
    "GONZ": {"venue": "McCarthey Athletic Center",  "lat": 47.67, "lon": -117.40, "elev_m": 580,  "tz": -8, "city": "Spokane",       "state": "WA"},
}

# Known Neutral-Site, MTE Ballroom, Conference Tournament & March Madness Dome Venues
KNOWN_HOOPS_NEUTRAL_VENUES = {
    # Domes (Deep backdrop 3PT penalty: -2.8% eFG)
    "lucas oil stadium":        {"venue": "Lucas Oil Stadium",        "lat": 39.76, "lon": -86.16,  "elev_m": 218,  "tz": -5, "sightline": "dome", "city": "Indianapolis", "state": "IN"},
    "alamodome":                {"venue": "Alamodome",                "lat": 29.42, "lon": -98.48,  "elev_m": 198,  "tz": -6, "sightline": "dome", "city": "San Antonio",  "state": "TX"},
    "state farm stadium":       {"venue": "State Farm Stadium",       "lat": 33.53, "lon": -112.26, "elev_m": 328,  "tz": -7, "sightline": "dome", "city": "Glendale",     "state": "AZ"},
    "caesars superdome":        {"venue": "Caesars Superdome",        "lat": 29.95, "lon": -90.08,  "elev_m": 2,    "tz": -6, "sightline": "dome", "city": "New Orleans",  "state": "LA"},
    "nrg stadium":              {"venue": "NRG Stadium",              "lat": 29.68, "lon": -95.41,  "elev_m": 15,   "tz": -6, "sightline": "dome", "city": "Houston",      "state": "TX"},
    "at&t stadium":             {"venue": "AT&T Stadium",             "lat": 32.75, "lon": -97.09,  "elev_m": 184,  "tz": -6, "sightline": "dome", "city": "Arlington",    "state": "TX"},
    "ford field":               {"venue": "Ford Field",               "lat": 42.34, "lon": -83.05,  "elev_m": 183,  "tz": -5, "sightline": "dome", "city": "Detroit",      "state": "MI"},
    "allegiant stadium":        {"venue": "Allegiant Stadium",        "lat": 36.09, "lon": -115.18, "elev_m": 610,  "tz": -8, "sightline": "dome", "city": "Las Vegas",    "state": "NV"},
    "u.s. bank stadium":        {"venue": "U.S. Bank Stadium",        "lat": 44.97, "lon": -93.26,  "elev_m": 255,  "tz": -6, "sightline": "dome", "city": "Minneapolis",  "state": "MN"},
    "jma wireless dome":        {"venue": "JMA Wireless Dome",        "lat": 43.04, "lon": -76.14,  "elev_m": 162,  "tz": -5, "sightline": "dome", "city": "Syracuse",     "state": "NY"},
    # MTE Resort Ballrooms / Tight Conversions (Sightline penalty: -2.4% eFG)
    "imperial arena":           {"venue": "Imperial Arena (Atlantis)", "lat": 25.08, "lon": -77.32, "elev_m": 5,    "tz": -5, "sightline": "ballroom", "city": "Paradise Island", "state": "BS"},
    "baha mar convention":      {"venue": "Baha Mar Convention Ctr",   "lat": 25.07, "lon": -77.40, "elev_m": 4,    "tz": -5, "sightline": "ballroom", "city": "Nassau",          "state": "BS"},
    "colonial hall":            {"venue": "Colonial Hall (Greenbrier)","lat": 37.79, "lon": -80.31, "elev_m": 585,  "tz": -5, "sightline": "ballroom", "city": "White Sulphur Springs", "state": "WV"},
    "mgm grand garden":         {"venue": "MGM Grand Garden Arena",    "lat": 36.10, "lon": -115.17,"elev_m": 610,  "tz": -8, "sightline": "neutral_arena", "city": "Las Vegas",  "state": "NV"},
    "michelob ultra arena":     {"venue": "Michelob ULTRA Arena",      "lat": 36.09, "lon": -115.18,"elev_m": 610,  "tz": -8, "sightline": "neutral_arena", "city": "Las Vegas",  "state": "NV"},
    "sanford pentagon":         {"venue": "Sanford Pentagon",          "lat": 43.60, "lon": -96.76, "elev_m": 442,  "tz": -6, "sightline": "ballroom", "city": "Sioux Falls",     "state": "SD"},
    "lahaina civic center":     {"venue": "Lahaina Civic Center",      "lat": 20.90, "lon": -156.68,"elev_m": 18,   "tz": -10,"sightline": "ballroom", "city": "Lahaina",         "state": "HI"},
    "state farm field house":   {"venue": "State Farm Field House",    "lat": 28.34, "lon": -81.55, "elev_m": 32,   "tz": -5, "sightline": "ballroom", "city": "Kissimmee",       "state": "FL"},
    "john gray gymnasium":      {"venue": "John Gray Gymnasium",       "lat": 19.29, "lon": -81.38, "elev_m": 3,    "tz": -5, "sightline": "ballroom", "city": "George Town",     "state": "KY"},
    "ocean center":             {"venue": "Ocean Center",              "lat": 29.23, "lon": -81.01, "elev_m": 4,    "tz": -5, "sightline": "ballroom", "city": "Daytona Beach",   "state": "FL"},
    "mohegan sun arena":        {"venue": "Mohegan Sun Arena",         "lat": 41.49, "lon": -72.09, "elev_m": 25,   "tz": -5, "sightline": "neutral_arena", "city": "Uncasville", "state": "CT"},
    # Major Neutral Pro Arenas (-0.8% eFG)
    "madison square garden":    {"venue": "Madison Square Garden",     "lat": 40.75, "lon": -73.99, "elev_m": 11,   "tz": -5, "sightline": "neutral_arena", "city": "New York",   "state": "NY"},
    "barclays center":          {"venue": "Barclays Center",           "lat": 40.68, "lon": -73.98, "elev_m": 18,   "tz": -5, "sightline": "neutral_arena", "city": "Brooklyn",   "state": "NY"},
    "t-mobile arena":           {"venue": "T-Mobile Arena",            "lat": 36.10, "lon": -115.18,"elev_m": 610,  "tz": -8, "sightline": "neutral_arena", "city": "Las Vegas",  "state": "NV"},
    "t-mobile center":          {"venue": "T-Mobile Center",           "lat": 39.10, "lon": -94.58, "elev_m": 265,  "tz": -6, "sightline": "neutral_arena", "city": "Kansas City","state": "MO"},
    "united center":            {"venue": "United Center",             "lat": 41.88, "lon": -87.67, "elev_m": 182,  "tz": -6, "sightline": "neutral_arena", "city": "Chicago",    "state": "IL"},
    "gainbridge fieldhouse":    {"venue": "Gainbridge Fieldhouse",     "lat": 39.76, "lon": -86.16, "elev_m": 218,  "tz": -5, "sightline": "neutral_arena", "city": "Indianapolis","state": "IN"},
    "state farm arena":         {"venue": "State Farm Arena",          "lat": 33.76, "lon": -84.40, "elev_m": 305,  "tz": -5, "sightline": "neutral_arena", "city": "Atlanta",    "state": "GA"},
    "bridgestone arena":        {"venue": "Bridgestone Arena",         "lat": 36.16, "lon": -86.78, "elev_m": 140,  "tz": -6, "sightline": "neutral_arena", "city": "Nashville",  "state": "TN"},
    "ball arena":               {"venue": "Ball Arena",                "lat": 39.75, "lon": -105.01,"elev_m": 1609, "tz": -7, "sightline": "neutral_arena", "city": "Denver",     "state": "CO"},
    "delta center":             {"venue": "Delta Center",              "lat": 40.77, "lon": -111.90,"elev_m": 1300, "tz": -7, "sightline": "neutral_arena", "city": "Salt Lake City","state": "UT"},
    "climate pledge arena":     {"venue": "Climate Pledge Arena",      "lat": 47.62, "lon": -122.35,"elev_m": 28,   "tz": -8, "sightline": "neutral_arena", "city": "Seattle",    "state": "WA"},
    "chase center":             {"venue": "Chase Center",              "lat": 37.77, "lon": -122.39,"elev_m": 4,    "tz": -8, "sightline": "neutral_arena", "city": "San Francisco","state": "CA"},
    "crypto.com arena":         {"venue": "Crypto.com Arena",          "lat": 34.04, "lon": -118.27,"elev_m": 82,   "tz": -8, "sightline": "neutral_arena", "city": "Los Angeles","state": "CA"},
    "intuit dome":              {"venue": "Intuit Dome",               "lat": 33.94, "lon": -118.34,"elev_m": 40,   "tz": -8, "sightline": "neutral_arena", "city": "Inglewood",  "state": "CA"},
    "td garden":                {"venue": "TD Garden",                 "lat": 42.37, "lon": -71.06, "elev_m": 6,    "tz": -5, "sightline": "neutral_arena", "city": "Boston",     "state": "MA"},
    "spectrum center":          {"venue": "Spectrum Center",           "lat": 35.23, "lon": -80.84, "elev_m": 225,  "tz": -5, "sightline": "neutral_arena", "city": "Charlotte",  "state": "NC"},
    "american airlines center": {"venue": "American Airlines Center",  "lat": 32.79, "lon": -96.81, "elev_m": 135,  "tz": -6, "sightline": "neutral_arena", "city": "Dallas",     "state": "TX"},
    "prudential center":        {"venue": "Prudential Center",         "lat": 40.73, "lon": -74.17, "elev_m": 12,   "tz": -5, "sightline": "neutral_arena", "city": "Newark",     "state": "NJ"},
    "footprint center":         {"venue": "Footprint Center",          "lat": 33.45, "lon": -112.07,"elev_m": 331,  "tz": -7, "sightline": "neutral_arena", "city": "Phoenix",    "state": "AZ"},
    "dickies arena":            {"venue": "Dickies Arena",             "lat": 32.74, "lon": -97.37, "elev_m": 185,  "tz": -6, "sightline": "neutral_arena", "city": "Fort Worth", "state": "TX"},
    "simmons bank arena":       {"venue": "Simmons Bank Arena",        "lat": 34.76, "lon": -92.26, "elev_m": 80,   "tz": -6, "sightline": "neutral_arena", "city": "North Little Rock","state": "AR"},
    "bon secours wellness":     {"venue": "Bon Secours Wellness Arena","lat": 34.85, "lon": -82.39, "elev_m": 295,  "tz": -5, "sightline": "neutral_arena", "city": "Greenville", "state": "SC"},
}

HOOPS_NAME_ALIASES = {
    "uconn huskies": "connecticut huskies",
    "ole miss rebels": "mississippi rebels",
    "pitt panthers": "pittsburgh panthers",
    "nc state wolfpack": "north carolina state wolfpack",
    "miami (fl) hurricanes": "miami hurricanes",
    "miami (oh) redhawks": "miami oh redhawks",
    "st johns red storm": "st john s red storm",
    "saint marys gaels": "saint mary s gaels",
    "saint josephs hawks": "saint joseph s hawks",
    "saint louis billikens": "st louis billikens",
    "umass minutemen": "massachusetts minutemen",
    "unc tar heels": "north carolina tar heels",
    "usc trojans": "southern california trojans",
    "ucf knights": "central florida knights",
    "usf bulls": "south florida bulls",
    "fau owls": "florida atlantic owls",
    "fiu panthers": "florida international panthers",
    "smu mustangs": "southern methodist mustangs",
    "tcu horned frogs": "texas christian horned frogs",
    "byu cougars": "brigham young cougars",
    "vcu rams": "virginia commonwealth rams",
    "unlv rebels": "nevada las vegas rebels",
    "utep miners": "texas el paso miners",
    "utsa roadrunners": "texas san antonio roadrunners",
    "lsu tigers": "louisiana state tigers",
    "uab blazers": "alabama birmingham blazers",
    "uic flames": "illinois chicago flames",
    "umbc retrievers": "maryland baltimore county retrievers",
    "umkc kangaroos": "kansas city roos",
    "app state mountaineers": "appalachian state mountaineers",
    "loyola chicago ramblers": "loyola il ramblers",
    "miami fl hurricanes": "miami hurricanes",
    "se louisiana lions": "southeastern louisiana lions",
    "siu edwardsville cougars": "siue cougars",
    "texas a&m commerce lions": "east texas a&m lions",
}

HOOPS_CODE_MAP = {
    "TA&M": "TAMU", "MIZ": "MIZZ", "SC": "SCAR", "KU": "KAN",
    "UCONN": "CONN", "UMASS": "MASS", "OKLA": "OU", "BAMA": "ALA",
    "SFLA": "USF", "SMISS": "USM", "LATECH": "LT", "IU": "IND",
    "NCSU": "NCST", "NU": "NW", "WISC": "WIS", "K-STATE": "KSU",
    "SJU": "STJ", "SMC": "STMC", "SLU": "STL", "GON": "GONZ",
    "BOIS": "BSU", "M-OH": "MIOH", "UL": "ULL",
}


# ==============================================================================
# UTILITY HELPERS
# ==============================================================================
def current_cbb_season(now_utc=None):
    """Returns CBB season end-year (Nov/Dec 2026 -> 2027; Jan-Apr 2027 -> 2027)."""
    dt = now_utc or datetime.now(timezone.utc)
    return dt.year + 1 if dt.month >= 8 else dt.year


def map_hoops_code(raw):
    c = str(raw or "").strip().upper()
    return HOOPS_CODE_MAP.get(c, c)


def norm_hoops_name(name):
    if not name:
        return ""
    s = str(name).lower()
    s = s.replace("é", "e").replace("á", "a").replace("ó", "o").replace("í", "i").replace("ú", "u")
    s = s.replace("'", " ").replace("’", " ").replace(".", " ").replace("-", " ")
    s = re.sub(r"[^a-z0-9&\s]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return HOOPS_NAME_ALIASES.get(s, s)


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


def american_to_decimal(odds):
    o = float(odds if odds not in (None, 0) else -110)
    return (o / 100.0) + 1.0 if o > 0 else (100.0 / abs(o)) + 1.0


def calc_implied_prob(odds):
    o = float(odds if odds not in (None, 0) else -110)
    return abs(o) / (abs(o) + 100.0) if o < 0 else 100.0 / (o + 100.0)


def calc_ev_and_kelly(model_prob, odds=-110):
    dec = american_to_decimal(odds)
    b = dec - 1.0
    ev = (model_prob * b) - (1.0 - model_prob)
    full_k = ((model_prob * b) - (1.0 - model_prob)) / b if b > 0 else 0.0
    raw_qk = (full_k * 0.25 * 100.0) if full_k > 0 else 0.0
    capped = raw_qk > QUARTER_KELLY_MAX_CAP_PCT
    return {
        "ev_pct": round(ev * 100.0, 2),
        "quarter_kelly_pct": round(min(QUARTER_KELLY_MAX_CAP_PCT, raw_qk), 2),
        "is_kelly_capped": capped,
    }


def win_prob(gap, k):
    return clamp(1.0 / (1.0 + math.exp(-k * gap)), 0.01, 0.99)


def rating_to_100(pts, scale=18.0):
    return round(clamp(50.0 + 48.0 * math.tanh(pts / scale), 1.0, 99.9), 1)


def calc_haversine_miles(lat1, lon1, lat2, lon2):
    if None in (lat1, lon1, lat2, lon2):
        return 0.0
    r_mi = 3958.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return round(2.0 * r_mi * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a))), 1)


def _tz_offset_from_iana(tz_name, lon=-85.0):
    if tz_name and tz_name in _IANA_STD_TZ_MAP:
        return _IANA_STD_TZ_MAP[tz_name]
    try:
        return int(round(float(lon) / 15.0))
    except (TypeError, ValueError):
        return -5


# ==============================================================================
# LOCATION-SYNCED VENUE & GEOCODING RESOLVER (PERSISTENT CACHE + $0 OPEN-METEO)
# ==============================================================================
def _load_venue_cache():
    global _VENUE_GEO_CACHE
    if _VENUE_GEO_CACHE:
        return _VENUE_GEO_CACHE
    if os.path.exists(VENUE_CACHE_FILE):
        try:
            with open(VENUE_CACHE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    _VENUE_GEO_CACHE = data
        except Exception:
            _VENUE_GEO_CACHE = {}
    return _VENUE_GEO_CACHE


def save_venue_cache():
    if not _VENUE_GEO_CACHE:
        return
    try:
        tmp = f"{VENUE_CACHE_FILE}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(_VENUE_GEO_CACHE, f, indent=2, sort_keys=True)
        os.replace(tmp, VENUE_CACHE_FILE)
    except Exception:
        pass


def geocode_city_open_meteo(city, state="", country=""):
    """$0 Open-Meteo Geocoding API with persistent cache for exact lat/lon/elev_m/tz."""
    cache = _load_venue_cache()
    city_s = str(city or "").strip()
    state_s = str(state or "").strip()
    country_s = str(country or "").strip()
    if not city_s:
        return None
    ck = f"{city_s.lower()}|{state_s.lower()}|{country_s.lower()}"
    if ck in cache:
        return cache[ck]
    if ck in _GEO_MISSES:
        return None

    us_states = {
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
    try:
        q = requests.utils.quote(city_s)
        url = f"https://geocoding-api.open-meteo.com/v1/search?name={q}&count=10&language=en&format=json"
        resp = requests.get(url, headers=HEADERS, timeout=3.5)
        if resp.status_code == 200:
            results = resp.json().get("results") or []
            st_full = us_states.get(state_s.lower(), state_s.lower())
            co_low = country_s.lower()
            best = None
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
                elev_v = int(round(float(best.get("elevation") or 150.0)))
                tz_v = _tz_offset_from_iana(best.get("timezone"), lon_v)
                out = {"lat": lat_v, "lon": lon_v, "elev_m": elev_v, "tz": tz_v}
                cache[ck] = out
                return out
    except Exception:
        pass
    _GEO_MISSES.add(ck)
    return None


def classify_sightline_type(venue_name, is_neutral=False):
    vn = str(venue_name or "").lower()
    if any(k in vn for k in ("dome", "superdome", "lucas oil stadium", "at&t stadium", "ford field", "allegiant stadium", "state farm stadium", "nrg stadium", "u.s. bank stadium")):
        return "dome"
    if any(k in vn for k in ("ballroom", "convention", "imperial arena", "colonial hall", "pentagon", "civic center", "field house", "ocean center", "john gray")):
        return "ballroom"
    return "neutral_arena" if is_neutral else "campus"


def resolve_hoops_venue(espn_event, home_code, home_team_meta=None):
    """
    Guarantees every game pulls its EXACT physical venue (campus OR neutral-site MTE/tournament):
      1. Reads live ESPN event venue (fullName, city, state, country, neutralSite).
      2. Checks curated KNOWN_HOOPS_NEUTRAL_VENUES (exact sightline_type, dome/ballroom, coords, elev).
      3. Checks curated HIGH_ALT_CAMPUS_ARENAS for campus mountain gyms.
      4. Falls back to cached $0 Open-Meteo Geocoding on ESPN city/state for any other arena.
      5. Falls back to home_team_meta campus coordinates if ESPN event is missing.
    """
    ev = espn_event if isinstance(espn_event, dict) else {}
    is_neutral = bool(ev.get("neutral_site", False))
    v_name = str(ev.get("venue_name") or "").strip()
    v_city = str(ev.get("venue_city") or "").strip()
    v_state = str(ev.get("venue_state") or "").strip()
    v_country = str(ev.get("venue_country") or "USA").strip()
    v_norm = re.sub(r"\s+", " ", v_name.lower().replace("é", "e")).strip()

    # 1. Exact/substring match in curated neutral/dome/ballroom directory
    if v_norm:
        hit = KNOWN_HOOPS_NEUTRAL_VENUES.get(v_norm)
        if not hit:
            for kn, rec in KNOWN_HOOPS_NEUTRAL_VENUES.items():
                if kn in v_norm or v_norm in kn:
                    hit = rec
                    break
        if hit:
            return {
                "venue_name": v_name or hit["venue"],
                "venue_city": v_city or hit.get("city", ""),
                "venue_state": v_state or hit.get("state", ""),
                "lat": hit["lat"],
                "lon": hit["lon"],
                "elev_m": hit["elev_m"],
                "tz": hit["tz"],
                "sightline_type": hit["sightline"],
                "neutral_site": is_neutral or (hit["sightline"] in ("ballroom", "dome") and home_code not in ("SYR", "NAU")),
            }

    # 2. High-altitude campus gym match (when not neutral)
    hc = map_hoops_code(home_code)
    if (not is_neutral) and hc in HIGH_ALT_CAMPUS_ARENAS:
        ha = HIGH_ALT_CAMPUS_ARENAS[hc]
        return {
            "venue_name": v_name or ha["venue"],
            "venue_city": v_city or ha["city"],
            "venue_state": v_state or ha["state"],
            "lat": ha["lat"],
            "lon": ha["lon"],
            "elev_m": ha["elev_m"],
            "tz": ha["tz"],
            "sightline_type": classify_sightline_type(v_name or ha["venue"], False),
            "neutral_site": False,
        }

    # 3. Geocode ESPN's live city/state via $0 Open-Meteo (cached in hoops_venue_cache.json)
    if v_city:
        geo = geocode_city_open_meteo(v_city, v_state, v_country)
        if geo:
            return {
                "venue_name": v_name or f"{v_city} Arena",
                "venue_city": v_city,
                "venue_state": v_state,
                "lat": geo["lat"],
                "lon": geo["lon"],
                "elev_m": geo["elev_m"],
                "tz": geo["tz"],
                "sightline_type": classify_sightline_type(v_name, is_neutral),
                "neutral_site": is_neutral,
            }

    # 4. Fallback to home_team_meta home campus
    hm = home_team_meta or {}
    return {
        "venue_name": v_name or hm.get("home_venue") or f"{hc} Arena",
        "venue_city": v_city or hm.get("home_city", ""),
        "venue_state": v_state or hm.get("home_state", ""),
        "lat": hm.get("home_lat", 39.50),
        "lon": hm.get("home_lon", -86.15),
        "elev_m": hm.get("home_elev_m", 180),
        "tz": hm.get("home_tz", -5),
        "sightline_type": classify_sightline_type(v_name, is_neutral),
        "neutral_site": is_neutral,
    }


# ==============================================================================
# SPORTSDATAVERSE + ESPN MBB $0 LIVE DATA INGESTION
# ==============================================================================
def _download_sdv_mbb_csv(release_tag, season, fallback_names, timeout=20):
    urls = []
    try:
        r_meta = requests.get(
            f"https://api.github.com/repos/sportsdataverse/sportsdataverse-data/releases/tags/{release_tag}",
            headers=HEADERS, timeout=8,
        )
        if r_meta.status_code == 200:
            yr_s = str(season)
            assets = [
                a for a in (r_meta.json().get("assets") or [])
                if yr_s in (a.get("name") or "") and (a.get("name") or "").endswith((".csv.gz", ".csv"))
            ]
            # Prefer compressed .csv.gz first (10-20x faster download in GitHub Actions!)
            assets.sort(key=lambda a: 0 if (a.get("name") or "").endswith(".csv.gz") else 1)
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
                    print(f"[SDV Fast-Pull] Loaded {u.split('/')[-1]} ({len(r.content)//1024} KB)", flush=True)
                    return txt
        except Exception:
            continue
    return None


def fetch_espn_mbb_rankings():
    """Pulls live AP Top-25 Men's College Basketball Poll from ESPN ($0)."""
    rank_by_code, rank_by_name = {}, {}
    ranked_names = []
    try:
        r = requests.get(
            "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/rankings",
            headers=HEADERS, timeout=12,
        )
        if r.status_code == 200:
            rankings = r.json().get("rankings") or []
            ap_poll = next((p for p in rankings if "ap" in str(p.get("name") or p.get("type") or "").lower()), rankings[0] if rankings else None)
            if ap_poll:
                for ent in ap_poll.get("ranks") or []:
                    rk = int(ent.get("current") or 0)
                    tm = ent.get("team") or {}
                    ab = map_hoops_code(tm.get("abbreviation"))
                    disp = " ".join(filter(None, [tm.get("location"), tm.get("name")])) or tm.get("nickname") or ""
                    nk = norm_hoops_name(disp)
                    if 1 <= rk <= 25:
                        if ab: rank_by_code[ab] = rk
                        if nk: rank_by_name[nk] = rk
                        if disp: ranked_names.append(disp)
    except Exception:
        pass
    return rank_by_code, rank_by_name, ranked_names


def fetch_espn_mbb_directory():
    """Pulls D-I Men's CBB team abbreviations, full names & conferences from ESPN ($0)."""
    conf_by_code, conf_by_name, code_by_name, name_by_code = {}, {}, {}, {}
    try:
        r = requests.get(
            "https://site.api.espn.com/apis/v2/sports/basketball/mens-college-basketball/standings",
            headers=HEADERS, timeout=15,
        )
        if r.status_code == 200:
            for ch in r.json().get("children") or []:
                c_name = str(ch.get("shortName") or ch.get("abbreviation") or ch.get("name") or "").strip().upper()
                for ent in (ch.get("standings") or {}).get("entries") or []:
                    tm = ent.get("team") or {}
                    ab = map_hoops_code(tm.get("abbreviation"))
                    disp = str(tm.get("displayName") or tm.get("name") or "").strip()
                    nk = norm_hoops_name(disp)
                    if ab and c_name: conf_by_code[ab] = c_name
                    if nk and c_name: conf_by_name[nk] = c_name
                    if nk and ab: code_by_name[nk] = ab
                    if ab and disp: name_by_code[ab] = disp
    except Exception:
        pass
    return conf_by_code, conf_by_name, code_by_name, name_by_code


def _build_bench_minutes_map(season):
    """Computes real bench_min_pct (non-starter min / total min * 100) via fast column-indexed csv.reader."""
    txt = _download_sdv_mbb_csv(
        "espn_mens_college_basketball_player_boxscores", season,
        [f"player_box_{season}.csv.gz", f"mbb_player_box_{season}.csv.gz", f"player_box_{season}.csv"],
        timeout=18,
    )
    if not txt:
        txt = _download_sdv_mbb_csv(
            "ncaa_mbb_player_box", season,
            [f"ncaa_mbb_player_box_{season}.csv.gz"],
            timeout=15,
        )
    if not txt:
        return {}
    reader = csv.reader(io.StringIO(txt))
    hdr = next(reader, None)
    if not hdr:
        return {}
    col = {re.sub(r"[^a-z0-9]", "", (h or "").lower()): i for i, h in enumerate(hdr)}
    i_min = col.get("minutes", col.get("min", -1))
    i_ab = col.get("teamabbreviation", col.get("abbreviation", -1))
    i_tn = col.get("teamdisplayname", col.get("teamname", -1))
    i_st = col.get("starter", -1)
    if i_min < 0 or i_st < 0 or (i_ab < 0 and i_tn < 0):
        return {}
    agg = {}
    for row in reader:
        if len(row) <= max(i_min, i_st):
            continue
        raw_m = row[i_min]
        if not raw_m or raw_m in ("NA", "0", "0.0"):
            continue
        try:
            mins = float(raw_m)
        except ValueError:
            continue
        if mins <= 0:
            continue
        is_starter = row[i_st].strip().lower() in ("true", "1", "t", "yes")
        ab = map_hoops_code(row[i_ab]) if (0 <= i_ab < len(row)) else ""
        tn = norm_hoops_name(row[i_tn]) if (0 <= i_tn < len(row)) else ""
        for key in (ab, tn):
            if not key:
                continue
            b = agg.get(key)
            if b is None:
                agg[key] = [mins, 0.0 if is_starter else mins]
            else:
                b[0] += mins
                if not is_starter:
                    b[1] += mins
    return {k: round(clamp((v[1] / v[0]) * 100.0, 12.0, 52.0), 1) for k, v in agg.items() if v[0] >= 200.0}


def _fetch_recent_espn_schedule_dates(now_utc=None, days_back=6):
    """Pulls last 6 days of ESPN MBB schedule to compute exact B2B & 3-in-4 MTE fatigue + home campus cities."""
    ref = now_utc or datetime.now(timezone.utc)
    dates_to_pull = [(ref - timedelta(days=d)).strftime("%Y%m%d") for d in range(1, days_back + 1)]
    team_play_dates = {}   # code/norm -> set of YYYY-MM-DD
    campus_loc = {}        # code/norm -> {venue, city, state, country}

    def _pull_day(ymd):
        out_games = []
        try:
            url = f"https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=400&dates={ymd}"
            resp = requests.get(url, headers=HEADERS, timeout=10)
            if resp.status_code == 200:
                for ev in resp.json().get("events") or []:
                    comps = ev.get("competitions") or []
                    if not comps:
                        continue
                    c0 = comps[0]
                    neu = bool(c0.get("neutralSite", False))
                    ven = c0.get("venue") or {}
                    addr = ven.get("address") or {}
                    dt_s = str(ev.get("date") or "")[:10]
                    cs = c0.get("competitors") or []
                    hc = next((c for c in cs if c.get("homeAway") == "home"), None)
                    ac = next((c for c in cs if c.get("homeAway") == "away"), None)
                    if not hc or not ac:
                        continue
                    ht, at = hc.get("team") or {}, ac.get("team") or {}
                    out_games.append({
                        "dt": dt_s, "neu": neu,
                        "ha": map_hoops_code(ht.get("abbreviation")), "hn": norm_hoops_name(ht.get("displayName") or ht.get("name")),
                        "aa": map_hoops_code(at.get("abbreviation")), "an": norm_hoops_name(at.get("displayName") or at.get("name")),
                        "venue": ven.get("fullName") or "", "city": addr.get("city") or "", "state": addr.get("state") or "", "country": addr.get("country") or "USA",
                    })
        except Exception:
            pass
        return out_games

    with ThreadPoolExecutor(max_workers=6) as pool:
        for day_games in pool.map(_pull_day, dates_to_pull):
            for g in day_games:
                for k in (g["ha"], g["hn"], g["aa"], g["an"]):
                    if k and g["dt"]:
                        team_play_dates.setdefault(k, set()).add(g["dt"])
                if (not g["neu"]) and g["city"]:
                    loc = {"home_venue": g["venue"], "home_city": g["city"], "home_state": g["state"], "home_country": g["country"]}
                    if g["ha"] and g["ha"] not in campus_loc: campus_loc[g["ha"]] = loc
                    if g["hn"] and g["hn"] not in campus_loc: campus_loc[g["hn"]] = loc

    return team_play_dates, campus_loc


def build_live_ncaab_state(season=None, cutoff_date=None, roster_overrides=None):
    """
    Builds the complete Men's College Basketball 15-pass Ridge SOS + Four Factors + M11/M12/M13 state
    across all ~364 D-I programs using $0 SportsDataverse hoopR-mbb-data + ESPN MBB APIs.
    """
    yr = int(season or current_cbb_season())
    now_utc = datetime.now(timezone.utc)

    with ThreadPoolExecutor(max_workers=5) as pool:
        f_box = pool.submit(
            _download_sdv_mbb_csv, "espn_mens_college_basketball_team_boxscores", yr,
            [f"team_box_{yr}.csv.gz", f"mbb_team_box_{yr}.csv.gz", f"team_box_{yr}.csv"], 25,
        )
        f_bench = pool.submit(_build_bench_minutes_map, yr)
        f_rank = pool.submit(fetch_espn_mbb_rankings)
        f_dir = pool.submit(fetch_espn_mbb_directory)
        f_sched = pool.submit(_fetch_recent_espn_schedule_dates, now_utc, 6)

        box_txt = f_box.result()
        bench_map = f_bench.result()
        rank_by_code, rank_by_name, ranked_names = f_rank.result()
        conf_by_code, conf_by_name, code_by_name, name_by_code = f_dir.result()
        team_play_dates, campus_loc = f_sched.result()

    # Fallback to ncaa_mbb_team_box tag, then previous season if early November
    if not box_txt:
        box_txt = _download_sdv_mbb_csv(
            "ncaa_mbb_team_box", yr,
            [f"ncaa_mbb_team_box_{yr}.csv.gz"], 20,
        )
    if not box_txt:
        print(f"[NCAAB Core Notice] {yr} team_box unavailable; checking {yr - 1} prior-season baseline.", flush=True)
        box_txt = _download_sdv_mbb_csv(
            "espn_mens_college_basketball_team_boxscores", yr - 1,
            [f"team_box_{yr - 1}.csv.gz", f"team_box_{yr - 1}.csv"], 25,
        )

    # Parse game rows paired by game_id
    by_gid = {}
    if box_txt:
        for rr in csv.DictReader(io.StringIO(box_txt)):
            nr = {re.sub(r"[^a-z0-9]", "", (k or "").lower()): v for k, v in rr.items() if k}
            gid = str(nr.get("gameid") or nr.get("id") or "").strip()
            dt_s = str(nr.get("gamedate") or nr.get("date") or "")[:10]
            if not gid or (cutoff_date and dt_s and dt_s >= cutoff_date):
                continue
            pts = fval(nr, "teamscore", "points", "score")
            if pts is None or pts <= 0:
                continue
            ab = map_hoops_code(nr.get("teamabbreviation") or nr.get("abbreviation") or "")
            disp = str(nr.get("teamdisplayname") or nr.get("teamshortdisplayname") or nr.get("teamname") or "").strip()
            nk = norm_hoops_name(disp)
            if not nk:
                continue

            fga = fval(nr, "fieldgoalsattempted", "fga", default=58.0) or 58.0
            fgm = fval(nr, "fieldgoalsmade", "fgm", default=25.0) or 25.0
            tpa = fval(nr, "threepointfieldgoalsattempted", "threeptatt", "fg3a", default=21.0) or 21.0
            tpm = fval(nr, "threepointfieldgoalsmade", "threeptmade", "fg3m", default=7.2) or 7.2
            fta = fval(nr, "freethrowsattempted", "fta", default=18.5) or 18.5
            ftm = fval(nr, "freethrowsmade", "ftm", default=13.3) or 13.3
            oreb = fval(nr, "offensiverebounds", "oreb", default=9.5) or 9.5
            dreb = fval(nr, "defensiverebounds", "dreb", default=24.0) or 24.0
            tov = fval(nr, "totalturnovers", "turnovers", "tov", default=12.2) or 12.2
            stl = fval(nr, "steals", "stl", default=6.3) or 6.3
            blk = fval(nr, "blocks", "blk", default=3.4) or 3.4
            ha_raw = str(nr.get("teamhomeaway") or nr.get("homeaway") or "").strip().lower()
            is_home = (ha_raw == "home")
            poss = max(45.0, fga - oreb + tov + (0.44 * fta))

            by_gid.setdefault(gid, []).append({
                "dt": dt_s, "ab": ab, "nk": nk, "disp": disp, "is_home": is_home,
                "pts": pts, "fga": fga, "fgm": fgm, "tpa": tpa, "tpm": tpm,
                "fta": fta, "ftm": ftm, "oreb": oreb, "dreb": dreb,
                "tov": tov, "stl": stl, "blk": blk, "poss": poss,
            })

    # Build paired team game logs
    logs = {}
    code_of = {}
    disp_of = {}
    for gid, sides in by_gid.items():
        if len(sides) != 2:
            continue
        a, b = sides[0], sides[1]
        game_poss = max(48.0, min(95.0, (a["poss"] + b["poss"]) / 2.0))
        neutral_est = (a["is_home"] == b["is_home"])
        for me, opp in ((a, b), (b, a)):
            nk = me["nk"]
            if me["ab"]: code_of[nk] = me["ab"]
            if me["disp"]: disp_of[nk] = me["disp"]
            # Home-court neutralization (+/- 1.625 pts per side = 3.25 total)
            ha = 0.0 if neutral_est else (1.625 if me["is_home"] else -1.625)
            pf = max(35.0, me["pts"] - ha)
            pa = max(35.0, opp["pts"] + ha)
            # Blowout cap at +/- 25 pts so 50-pt D-II buy-games don't distort Ridge SOS
            rm = pf - pa
            cm = clamp(rm, -25.0, 25.0)
            if rm != cm:
                pf -= (rm - cm) * 0.5
                pa += (rm - cm) * 0.5

            ortg = (pf / game_poss) * 100.0
            drtg = (pa / game_poss) * 100.0
            opp_2pa = max(12.0, opp["fga"] - opp["tpa"])
            oreb_pct = (me["oreb"] / max(1.0, me["oreb"] + opp["dreb"])) * 100.0
            dreb_pct = (me["dreb"] / max(1.0, me["dreb"] + opp["oreb"])) * 100.0
            stl_pct = (me["stl"] / game_poss) * 100.0
            blk_pct = (me["blk"] / opp_2pa) * 100.0
            own_tov_pct = (me["tov"] / game_poss) * 100.0
            opp_tov_pct = (opp["tov"] / game_poss) * 100.0
            efg_pct = ((me["fgm"] + 0.5 * me["tpm"]) / max(1.0, me["fga"])) * 100.0
            ftr = (me["fta"] / max(1.0, me["fga"])) * 100.0

            logs.setdefault(nk, []).append({
                "opp": opp["nk"], "dt": me["dt"], "won": me["pts"] > opp["pts"],
                "ortg": ortg, "drtg": drtg, "poss": game_poss,
                "oreb_pct": oreb_pct, "dreb_pct": dreb_pct,
                "stl_pct": stl_pct, "blk_pct": blk_pct,
                "net_tov_pct": opp_tov_pct - own_tov_pct,
                "efg_pct": efg_pct, "ftr": ftr,
                "ftm": me["ftm"], "fta": me["fta"],
                "tpm": me["tpm"], "tpa": me["tpa"],
                "opp_tpm": opp["tpm"], "opp_tpa": opp["tpa"],
            })

    # Keep D-I teams (min 2 games)
    valid = [nk for nk, gl in logs.items() if len(gl) >= 2]
    for nk in valid:
        gl = logs[nk]
        gl.sort(key=lambda x: x["dt"])
        for i, g in enumerate(gl):
            g["w"] = 0.94 ** (len(gl) - 1 - i)

    all_ortg = [g["ortg"] for nk in valid for g in logs[nk]]
    all_poss = [g["poss"] for nk in valid for g in logs[nk]]
    lg_ppp100 = round(sum(all_ortg) / max(1, len(all_ortg)), 2) if all_ortg else 105.5
    lg_pace = round(sum(all_poss) / max(1, len(all_poss)), 2) if all_poss else 68.5
    lg_tot = round((lg_pace / 100.0) * (2.0 * lg_ppp100), 2)

    # 15-Pass Ridge SOS Solver (AdjO, AdjD, AdjPace)
    RIDGE = 2.2
    valid_set = set(valid)
    ao = {nk: 0.0 for nk in valid}
    ad = {nk: 0.0 for nk in valid}
    ap = {nk: 0.0 for nk in valid}

    for _ in range(15):
        no, nd, np_ = {}, {}, {}
        for nk in valid:
            gl = logs[nk]
            ws = sum(g["w"] for g in gl)
            no[nk] = sum(g["w"] * ((g["ortg"] - lg_ppp100) - (ad.get(g["opp"], 0.0) if g["opp"] in valid_set else 12.0)) for g in gl) / (ws + RIDGE)
            nd[nk] = sum(g["w"] * ((g["drtg"] - lg_ppp100) - (ao.get(g["opp"], 0.0) if g["opp"] in valid_set else -12.0)) for g in gl) / (ws + RIDGE)
            np_[nk] = sum(g["w"] * ((g["poss"] - lg_pace) - (ap.get(g["opp"], 0.0) if g["opp"] in valid_set else 0.0)) for g in gl) / (ws + RIDGE)
        mo = sum(no.values()) / max(1, len(valid))
        md = sum(nd.values()) / max(1, len(valid))
        mp = sum(np_.values()) / max(1, len(valid))
        ao = {nk: v - mo for nk, v in no.items()}
        ad = {nk: v - md for nk, v in nd.items()}
        ap = {nk: v - mp for nk, v in np_.items()}

    avg_ws = sum(sum(g["w"] for g in logs[nk]) for nk in valid) / max(1, len(valid))
    deshrink = (avg_ws + RIDGE) / max(1.0, avg_ws)

    ov_cbb = (roster_overrides or {}).get("NCAAB", {}) if isinstance(roster_overrides, dict) else {}

    by_code, by_name, ranked = {}, {}, []
    for nk in valid:
        gl = logs[nk]
        ws = sum(g["w"] for g in gl)
        ab = code_of.get(nk) or code_by_name.get(nk) or ""
        disp = disp_of.get(nk) or name_by_code.get(ab) or nk.title()

        adj_o = round(lg_ppp100 + (ao[nk] * deshrink), 2)
        adj_d = round(lg_ppp100 + (ad[nk] * deshrink), 2)
        net_rtg = round(adj_o - adj_d, 2)
        pace_poss = round(clamp(lg_pace + (ap[nk] * deshrink), 58.0, 79.0), 1)

        # M12 metrics: Steals, Blocks, Net Turnovers, Free-Throw %
        stl_pct = round(sum(g["w"] * g["stl_pct"] for g in gl) / ws, 1)
        blk_pct = round(sum(g["w"] * g["blk_pct"] for g in gl) / ws, 1)
        net_tov_pct = round(sum(g["w"] * g["net_tov_pct"] for g in gl) / ws, 2)
        tot_ftm = sum(g["ftm"] for g in gl)
        tot_fta = sum(g["fta"] for g in gl)
        ft_pct = round(((tot_ftm + 18.0) / (tot_fta + 25.0)) * 100.0, 1)  # Bayesian-shrunk toward 72.0%
        ftr = round(sum(g["w"] * g["ftr"] for g in gl) / ws, 1)

        # M13 metrics: Offensive & Defensive Rebounds (OReb% & DReb%) + Streak + Poll Rank
        oreb_pct = round(sum(g["w"] * g["oreb_pct"] for g in gl) / ws, 1)
        dreb_pct = round(sum(g["w"] * g["dreb_pct"] for g in gl) / ws, 1)
        efg_pct = round(sum(g["w"] * g["efg_pct"] for g in gl) / ws, 1)

        # 3PT Shooting Luck Regression (pulls unsustainable early-season 3PT hot/cold streaks gently back)
        tot_tpm, tot_tpa = sum(g["tpm"] for g in gl), sum(g["tpa"] for g in gl)
        opp_tpm, opp_tpa = sum(g["opp_tpm"] for g in gl), sum(g["opp_tpa"] for g in gl)
        tp_pct = (tot_tpm / max(1.0, tot_tpa)) * 100.0
        opp_tp_pct = (opp_tpm / max(1.0, opp_tpa)) * 100.0
        # Positive three_pt_luck_reg means team has been lucky -> due to regress down slightly
        luck_off = clamp((tp_pct - 34.2) * 0.14, -1.2, 1.2)
        luck_def = clamp((34.2 - opp_tp_pct) * 0.16, -1.3, 1.3)
        three_pt_luck_reg = round(clamp(luck_off + luck_def, -1.8, 1.8), 2)

        streak = 0
        for g in reversed(gl):
            if g["won"]:
                streak += 1
            else:
                break

        poll_rk = rank_by_code.get(ab) or rank_by_name.get(nk)
        conf = conf_by_code.get(ab) or conf_by_name.get(nk) or ""
        bench_pct = bench_map.get(ab) or bench_map.get(nk) or 31.0

        # Resolve team's true home campus coordinates & elevation (for neutral-site net delta!)
        home_meta = {"home_venue": f"{disp} Arena", "home_city": "", "home_state": "", "home_lat": 39.50, "home_lon": -86.15, "home_elev_m": 180, "home_tz": -5}
        if ab in HIGH_ALT_CAMPUS_ARENAS:
            ha = HIGH_ALT_CAMPUS_ARENAS[ab]
            home_meta.update({
                "home_venue": ha["venue"], "home_city": ha["city"], "home_state": ha["state"],
                "home_lat": ha["lat"], "home_lon": ha["lon"], "home_elev_m": ha["elev_m"], "home_tz": ha["tz"],
            })
        else:
            cl = campus_loc.get(ab) or campus_loc.get(nk)
            if cl:
                home_meta.update(cl)
                # Fast 0ms cache-only check here; uncached active-slate cities geocode concurrently in hoops_scraper.py!
                cache = _load_venue_cache()
                ck = f"{str(cl.get('home_city','')).strip().lower()}|{str(cl.get('home_state','')).strip().lower()}|{str(cl.get('home_country','USA')).strip().lower()}"
                geo = cache.get(ck)
                if geo:
                    home_meta.update({"home_lat": geo["lat"], "home_lon": geo["lon"], "home_elev_m": geo["elev_m"], "home_tz": geo["tz"]})

        # Optional manual star-injury / coach-change override
        ov = ov_cbb.get(ab) or ov_cbb.get(nk) or {}
        star_inj_delta = round(clamp(float(ov.get("star_injury_delta", 0.0) or 0.0), -6.5, 2.0), 2)

        rec = {
            "name": nk, "display_name": disp, "code": ab, "conference": conf,
            "games_played": len(gl), "poll_rank": poll_rk,
            "adj_o": adj_o, "adj_d": adj_d, "net_rtg": net_rtg,
            "rating_100": rating_to_100(net_rtg, scale=18.0),
            "pace_poss": pace_poss, "efg_pct": efg_pct, "ftr": ftr,
            "stl_pct": stl_pct, "blk_pct": blk_pct, "net_tov_pct": net_tov_pct, "ft_pct": ft_pct,
            "oreb_pct": oreb_pct, "dreb_pct": dreb_pct,
            "bench_min_pct": bench_pct,
            "three_pt_pct": round(tp_pct, 1), "three_pt_luck_reg": three_pt_luck_reg,
            "active_win_streak": streak,
            "star_injury_delta": star_inj_delta,
            "hc_changed": bool(ov.get("hc_changed", False)),
            "star_out_lock": bool(ov.get("star_out_lock", False)),
            "recent_play_dates": sorted(team_play_dates.get(ab) or team_play_dates.get(nk) or set()),
            **home_meta,
        }
        ranked.append(rec)
        by_name[nk] = rec
        if ab:
            by_code[ab] = rec

    ranked.sort(key=lambda r: r["net_rtg"], reverse=True)
    for idx, rec in enumerate(ranked, 1):
        rec["power_rank"] = idx

    save_venue_cache()
    if ranked:
        print(f"[NCAAB v333.1 Core] Rated {len(ranked)} D-I teams ({yr}) | #1 {ranked[0]['display_name']} ({ranked[0]['net_rtg']:+.1f}) | Lg PPP100 {lg_ppp100} | Lg Pace {lg_pace}", flush=True)
    return {
        "season": yr,
        "lg_ppp100": lg_ppp100,
        "lg_pace": lg_pace,
        "lg_tot": lg_tot,
        "by_code": by_code,
        "by_name": by_name,
        "ranked": ranked,
        "ranked_names": ranked_names,
    }


# ==============================================================================
# 1:1 PYTHON MIRROR OF math_engine.js (v333 DixPixNcaabEngine)
# ==============================================================================
def calc_ncaab_arena_physics(env_payload, venue_meta):
    elev_m = float(env_payload.get("elevation_m", venue_meta.get("elevation_m", 150)) or 150)
    elev_ft = int(round(elev_m * 3.28084))
    p_hpa = float(env_payload.get("pressure_hpa") or (1013.25 * ((1.0 - (2.25577e-5 * max(0.0, elev_m))) ** 5.25588)))
    rho = (p_hpa * 100.0) / (287.058 * 294.26)
    raw_sight = str(env_payload.get("sightline_type") or venue_meta.get("sightline_type") or ("neutral_arena" if venue_meta.get("neutral_site") else "campus")).lower()
    sight = raw_sight if raw_sight in SIGHTLINE_EFG_PENALTY else "campus"
    sight_efg = float(env_payload.get("sightline_efg_delta_pct") if env_payload.get("sightline_efg_delta_pct") is not None else SIGHTLINE_EFG_PENALTY[sight])
    psi_shift = round(max(0.0, (1.204 - rho) / 1.204) * 100.0, 2)
    sight_tot_pts = round(sight_efg * 1.45, 2)
    return {
        "air_density_rho": round(rho, 4),
        "pressure_hpa": round(p_hpa, 1),
        "venue_elev_m": int(round(elev_m)),
        "venue_elev_ft": elev_ft,
        "sightline_type": sight,
        "sightline_efg_delta_pct": round(sight_efg, 2),
        "sightline_total_pts": sight_tot_pts,
        "ball_psi_shift_pct": psi_shift,
        "is_neutral_site": bool(venue_meta.get("neutral_site", False)),
    }


def calc_ncaab_schedule_strain(circ_payload, tipoff_local_hour=19, is_neutral=False):
    c = circ_payload or {}
    away_tz = float(c.get("away_tz_shift", 0) or 0)
    home_tz = float(c.get("home_tz_shift", 0) or 0) if is_neutral else 0.0
    away_mi = float(c.get("away_travel_miles", 0) or 0)
    home_mi = float(c.get("home_travel_miles", 0) or 0) if is_neutral else 0.0
    a_b2b = bool(c.get("away_is_b2b", False))
    h_b2b = bool(c.get("home_is_b2b", False))
    a_g4 = int(c.get("away_games_in_4_days", 2 if a_b2b else 1) or 1)
    h_g4 = int(c.get("home_games_in_4_days", 2 if h_b2b else 1) or 1)
    rest_delta = float(c.get("rest_differential_days", 0) or 0)

    def _side(tz, mi, b2b, g4):
        abs_tz = abs(tz)
        dm = 1.30 if tz > 0 else (0.85 if tz < 0 else 1.0)
        body_hr = (tipoff_local_hour or 19) - tz
        trough = (12.5 - body_hr) * 0.25 if (abs_tz > 0 and body_hr < 12.5) else 0.0
        mte = 1.35 if g4 >= 3 else (0.85 if b2b else 0.0)
        return (0.32 * abs_tz * dm) + (0.28 * (mi / 1000.0)) + trough + mte

    a_str = _side(away_tz, away_mi, a_b2b, a_g4)
    h_str = _side(home_tz, home_mi, h_b2b, h_g4) if is_neutral else (1.35 if h_g4 >= 3 else (0.85 if h_b2b else 0.0))
    net_str = a_str - h_str - (0.28 * clamp(-rest_delta, -3.0, 3.0))
    phi_circ = round(clamp(net_str * 0.42, -1.75, 1.75), 3)
    fat_drag = round(max(-4.5, -0.85 * (int(a_b2b) + int(h_b2b)) - 0.90 * (int(a_g4 >= 3) + int(h_g4 >= 3))), 2)
    return {
        "phi_circ": phi_circ,
        "csi": round(a_str, 3),
        "net_strain": round(net_str, 3),
        "fatigue_total_drag_pts": fat_drag,
    }


def calc_ncaab_elevation_and_fatigue(env_payload, circ_payload, home_tel, away_tel, mode="balls_deep", is_neutral=False):
    venue_m = float(env_payload.get("elevation_m", 150) or 150)
    away_m = float(circ_payload.get("away_elev_m", 150) if circ_payload.get("away_elev_m") is not None else 150)
    home_m = float(circ_payload.get("home_elev_m", 150) if circ_payload.get("home_elev_m") is not None else 150) if is_neutral else venue_m

    away_dft = (venue_m - away_m) * 3.28084
    home_dft = (venue_m - home_m) * 3.28084
    net_dft = away_dft - home_dft
    abs_ft = abs(net_dft)
    venue_ft = venue_m * 3.28084

    zones = [
        (100, 0.1, -0.02, -0.01), (200, 0.2, -0.05, -0.02), (300, 0.3, -0.09, -0.03),
        (500, 0.5, -0.15, -0.05), (800, 0.8, -0.25, -0.08), (1300, 1.3, -0.42, -0.14),
        (2100, 2.1, -0.72, -0.24), (3400, 3.4, -1.18, -0.39), (5500, 5.5, -1.85, -0.62),
        (99999, 8.9, -2.80, -0.95),
    ]
    zi, wz, asc_p, desc_p = 1, 0.1, -0.02, -0.01
    for idx, (mf, w_z, ap, dp) in enumerate(zones, 1):
        if abs_ft <= mf:
            zi, wz, asc_p, desc_p = idx, w_z, ap, dp
            break

    is_asc = net_dft >= 0
    hi_mult = (PHI if venue_ft >= 6000 else 1.382) if (is_asc and zi >= 7 and venue_ft >= 4200) else 1.0
    raw_elev = (asc_p if is_asc else desc_p) * hi_mult

    h_bench = float(home_tel.get("bench_min_pct", 31.0) or 31.0)
    a_bench = float(away_tel.get("bench_min_pct", 31.0) or 31.0)
    bench_pts = clamp(-((h_bench - a_bench) * 0.055) * (1.35 if zi >= 7 else 1.0), -1.10, 1.10)

    scale = 0.0 if mode == "tip" else 1.0
    rest_delta = float(circ_payload.get("rest_differential_days", 0) or 0)
    hyp_override = bool(is_asc and rest_delta <= 0 and (zi >= 7 or (venue_ft >= 5000 and net_dft >= 1500)))
    elev_tot_drag = 0.0
    if venue_ft >= 4200 and max(away_dft, home_dft) >= 1500:
        elev_tot_drag = round(max(-4.5, -0.55 * wz - (0.90 if venue_ft >= 6000 else 0.0)), 2)

    return {
        "zone": zi, "wz": wz, "delta_ft": int(round(net_dft)),
        "direction": "ASCENT" if is_asc else "DESCENT",
        "psi_elev_pts": round(raw_elev * scale, 3),
        "bench_fatigue_home_pts": round(bench_pts * scale, 3),
        "hypoxic_override_m13": hyp_override,
        "elevation_total_drag_pts": elev_tot_drag,
    }


def calc_ncaab_turnover_block_closer(home_tel, away_tel, mode="balls_deep"):
    h_stl = float(home_tel.get("stl_pct", 9.2) or 9.2)
    a_stl = float(away_tel.get("stl_pct", 9.2) or 9.2)
    h_blk = float(home_tel.get("blk_pct", 9.0) or 9.0)
    a_blk = float(away_tel.get("blk_pct", 9.0) or 9.0)
    h_tov = float(home_tel.get("net_tov_pct", 0.0) or 0.0)
    a_tov = float(away_tel.get("net_tov_pct", 0.0) or 0.0)
    h_ft = float(home_tel.get("ft_pct", 72.0) or 72.0)
    a_ft = float(away_tel.get("ft_pct", 72.0) or 72.0)
    h_ftr = float(home_tel.get("ftr", 32.0) or 32.0)
    a_ftr = float(away_tel.get("ftr", 32.0) or 32.0)

    net_stl = ((h_stl - a_stl) * 0.24) + ((h_tov - a_tov) * 0.16)
    net_blk = (h_blk - a_blk) * 0.14
    ft_w = 0.11 * (1.0 + max(0.0, ((h_ftr + a_ftr) / 2.0) - 30.0) * 0.015)
    net_ft = (h_ft - a_ft) * ft_w

    scale = 0.0 if mode == "tip" else 1.0
    net_m12 = round(clamp((net_stl + net_blk + net_ft) * 0.65 * scale, -2.25, 2.25), 3)
    return {
        "net_steals_pts": round(net_stl, 2),
        "net_blocks_pts": round(net_blk, 2),
        "net_ft_closer_pts": round(net_ft, 2),
        "net_m12_points": net_m12,
        "home_ft_warning": h_ft < 66.0,
        "away_ft_warning": a_ft < 66.0,
    }


def calc_ncaab_sacred_geometry_glass(home_tel, away_tel, vegas_home_sp, m11, is_neutral=False, is_tournament=False):
    home_is_dog = vegas_home_sp > 0
    dog = home_tel if home_is_dog else away_tel
    fav = away_tel if home_is_dog else home_tel

    fav_poll = fav.get("poll_rank")
    fav_pwr = fav.get("power_rank")
    if fav_poll is not None and fav_pwr is not None:
        norm_div = clamp((float(fav_pwr) - float(fav_poll)) / 25.0, -1.35, 1.35)
    else:
        st_diff = clamp(int(dog.get("active_win_streak", 0)) - int(fav.get("active_win_streak", 0)), -5, 5)
        norm_div = clamp((0.18 * st_diff) + (0.35 if (home_is_dog and not is_neutral) else 0.0), -1.0, 1.35)

    h_oreb = float(home_tel.get("oreb_pct", 29.0) or 29.0)
    a_oreb = float(away_tel.get("oreb_pct", 29.0) or 29.0)
    h_dreb = float(home_tel.get("dreb_pct", 71.0) or 71.0)
    a_dreb = float(away_tel.get("dreb_pct", 71.0) or 71.0)

    dog_oreb = h_oreb if home_is_dog else a_oreb
    dog_dreb = h_dreb if home_is_dog else a_dreb
    net_glass_home = round(clamp(((h_oreb - a_oreb) + (h_dreb - a_dreb)) * 0.11, -1.85, 1.85), 2)
    glass_ratio = round(clamp((0.55 * (dog_oreb / 29.0)) + (0.45 * (dog_dreb / 71.0)), 0.65, 1.45), 3)

    dog_stl = float(dog.get("stl_pct", 9.2) or 9.2)
    dog_blk = float(dog.get("blk_pct", 9.0) or 9.0)
    dog_havoc = round(clamp((0.55 * (dog_stl / 9.2)) + (0.45 * (dog_blk / 9.0)), 0.65, 1.45), 3)
    combined_ambush = (0.62 * glass_ratio) + (0.38 * dog_havoc)

    spot = 1.25 if is_tournament else (1.32 if (home_is_dog and (not is_neutral) and fav_poll is not None and fav_poll <= 25) else 1.0)
    delta_ctx = clamp(norm_div * combined_ambush * spot, -1.618, 1.618)

    coach_locked = False
    if (dog.get("hc_changed") or dog.get("star_out_lock")) and delta_ctx > 0:
        delta_ctx = 0.0
        coach_locked = True

    m11_override = False
    if (not home_is_dog) and m11.get("hypoxic_override_m13") and delta_ctx > 0:
        delta_ctx = 0.0
        m11_override = True

    fn = FIB_T1 if abs(vegas_home_sp) <= 8.5 else FIB_T2
    m_rise_delta = SACRED_PHI_OVER_PI * (fn / FIB_SUM) * delta_ctx
    m_rise_dog = round(1.0 + m_rise_delta, 4)
    rise_home_adj = round(clamp(((-1.0 if home_is_dog else 1.0) * (m_rise_delta * 3.2)) - (net_glass_home * 0.55), -2.10, 2.10), 2)

    return {
        "m_rise_multiplier": m_rise_dog,
        "net_glass_home_pts": net_glass_home,
        "glass_ratio": glass_ratio,
        "dog_havoc_ratio": dog_havoc,
        "rise_home_spread_adj": rise_home_adj,
        "m11_override_applied": m11_override,
        "coach_sync_blocked": coach_locked,
    }


def calc_ncaab_safe_cushion(base_line, fair_line, base_odds=-110):
    line = float(base_line)
    fair = float(fair_line)
    cushion = math.floor(line + 4.0) + 0.5
    pts_b = round(cushion - line, 1)
    alt_odds = -185 if pts_b <= 4.0 else -200
    clusters = (3, 4, 5, 6, 7, 8, 10)
    bonus = 0.0
    for fc in clusters:
        if (line <= fc < cushion) or (line <= -fc < cushion):
            bonus += 0.018
    alt_prob = clamp(win_prob(cushion - fair, NCAAB_SPREAD_LOGISTIC_K) + min(0.055, bonus), 0.05, 0.96)
    ev_o = calc_ev_and_kelly(alt_prob, alt_odds)
    return {
        "alt_line": round(cushion, 1),
        "alt_odds": alt_odds,
        "alt_prob_pct": round(alt_prob * 100.0, 1),
        "alt_ev_pct": ev_o["ev_pct"],
        "alt_label": f"Alt {cushion:+.1f} ({alt_odds})",
    }


def ensure_team_campus_geo(team_rec):
    """Lazily geocodes a single team's campus city ONLY when that team is on today's active slate."""
    if not isinstance(team_rec, dict):
        return
    if team_rec.get("home_elev_m") != 180 or team_rec.get("home_lat") != 39.50:
        return
    city = team_rec.get("home_city") or ""
    if not city:
        return
    geo = geocode_city_open_meteo(city, team_rec.get("home_state", ""), team_rec.get("home_country", "USA"))
    if geo:
        team_rec["home_lat"] = geo["lat"]
        team_rec["home_lon"] = geo["lon"]
        team_rec["home_elev_m"] = geo["elev_m"]
        team_rec["home_tz"] = geo["tz"]


def evaluate_ncaab_game(ncaab_state, away_code, home_code, vegas_home_sp, vegas_tot,
                        env_payload, circ_payload, venue_meta,
                        away_name="", home_name="", tipoff_local_hour=19):
    """Evaluates a Men's CBB matchup 1:1 with math_engine.js v333 DixPixNcaabEngine."""
    ac, hc = map_hoops_code(away_code), map_hoops_code(home_code)
    am = ncaab_state["by_name"].get(norm_hoops_name(away_name)) or ncaab_state["by_code"].get(ac)
    hm = ncaab_state["by_name"].get(norm_hoops_name(home_name)) or ncaab_state["by_code"].get(hc)

    # Graceful neutral fallback if an unrated D-II/low-major opponent appears on an early slate
    lg_ppp = ncaab_state.get("lg_ppp100", 105.5)
    lg_pace = ncaab_state.get("lg_pace", 68.5)
    default_tel = {
        "adj_o": lg_ppp - 7.0, "adj_d": lg_ppp + 7.0, "net_rtg": -14.0, "pace_poss": lg_pace,
        "stl_pct": 8.5, "blk_pct": 8.0, "net_tov_pct": -1.5, "ft_pct": 70.0, "ftr": 30.0,
        "oreb_pct": 27.5, "dreb_pct": 69.5, "bench_min_pct": 30.0, "three_pt_luck_reg": 0.0,
        "active_win_streak": 0, "poll_rank": None, "power_rank": 350, "star_injury_delta": 0.0,
        "hc_changed": False, "star_out_lock": False, "conference": "",
    }
    home_tel = hm or dict(default_tel)
    away_tel = am or dict(default_tel)

    is_neutral = bool(venue_meta.get("neutral_site", False))
    m7 = calc_ncaab_arena_physics(env_payload, venue_meta)
    m8 = calc_ncaab_schedule_strain(circ_payload, tipoff_local_hour, is_neutral)
    m11_bd = calc_ncaab_elevation_and_fatigue(env_payload, circ_payload, home_tel, away_tel, "balls_deep", is_neutral)
    m12_bd = calc_ncaab_turnover_block_closer(home_tel, away_tel, "balls_deep")

    hfa = 0.0 if is_neutral else NCAAB_HFA_BASE
    proj_poss = round(clamp(home_tel["pace_poss"] + away_tel["pace_poss"] - lg_pace, 56.0, 82.0), 1)
    net_diff = (home_tel["adj_o"] - home_tel["adj_d"]) - (away_tel["adj_o"] - away_tel["adj_d"])
    star_inj_diff = float(away_tel.get("star_injury_delta", 0.0)) - float(home_tel.get("star_injury_delta", 0.0))
    tp_reg_diff = float(home_tel.get("three_pt_luck_reg", 0.0)) - float(away_tel.get("three_pt_luck_reg", 0.0))

    fair_home_tip = round(-(proj_poss / 100.0) * net_diff - hfa - m8["phi_circ"] + star_inj_diff + tp_reg_diff, 2)
    m13_bd = calc_ncaab_sacred_geometry_glass(home_tel, away_tel, vegas_home_sp, m11_bd, is_neutral)

    # Balls Deep overlay + Strict No-Overrule Guardrail
    raw_overlay = m11_bd["psi_elev_pts"] + m11_bd["bench_fatigue_home_pts"] - m12_bd["net_m12_points"] + m13_bd["rise_home_spread_adj"]
    capped_overlay = clamp(raw_overlay, -3.5, 3.5)
    cand_bd = fair_home_tip + capped_overlay
    tip_edge = fair_home_tip - vegas_home_sp
    if tip_edge != 0:
        bd_edge = cand_bd - vegas_home_sp
        if (bd_edge > 0) != (tip_edge > 0):
            cand_bd = vegas_home_sp + ((1.0 if tip_edge > 0 else -1.0) * min(0.25, abs(tip_edge)))
    fair_home_bd = round(cand_bd, 2)

    # Independent Fair Total (Tip) & Balls Deep Total (No-Overrule Guardrail)
    raw_tot = (proj_poss / 100.0) * (home_tel["adj_o"] + away_tel["adj_d"] + away_tel["adj_o"] + home_tel["adj_d"] - (2.0 * lg_ppp))
    fair_tot_tip = round(clamp(raw_tot + m7["sightline_total_pts"] + m8["fatigue_total_drag_pts"], 108.0, 188.0), 1)
    tot_dir = "U" if fair_tot_tip < vegas_tot else "O"
    bd_tot_cand = fair_tot_tip + m11_bd["elevation_total_drag_pts"]
    fair_tot_bd = round(min(vegas_tot - 0.2, bd_tot_cand) if tot_dir == "U" else max(vegas_tot + 0.2, bd_tot_cand), 1)

    # Spread pick side & divergence quarantine
    pick_home = (vegas_home_sp - fair_home_tip) >= 0.0
    pick_team = hc if pick_home else ac
    pick_line = vegas_home_sp if pick_home else -vegas_home_sp
    pick_fair = fair_home_tip if pick_home else -fair_home_tip
    sp_gap = round(abs(vegas_home_sp - fair_home_tip), 2)
    sp_prob = win_prob(sp_gap, NCAAB_SPREAD_LOGISTIC_K)
    sp_ev = calc_ev_and_kelly(sp_prob, -110)["ev_pct"]

    is_top25 = bool((home_tel.get("poll_rank") and home_tel["poll_rank"] <= 25) or (away_tel.get("poll_rank") and away_tel["poll_rank"] <= 25))
    div_cap = NCAAB_DIV_CAP_TOP25_SP if is_top25 else NCAAB_DIV_CAP_UNRANKED_SP
    sp_div = sp_gap > div_cap
    sp_tier = "DIVERGENCE" if sp_div else ("SMASH" if (sp_ev >= NCAAB_SMASH_EV_CUTOFF and abs(pick_line) <= NCAAB_BLOWOUT_CAP) else "TOO_CLOSE")

    tot_gap = round(abs(fair_tot_tip - vegas_tot), 2)
    tot_prob = win_prob(tot_gap, NCAAB_TOTAL_LOGISTIC_K)
    tot_ev = calc_ev_and_kelly(tot_prob, -110)["ev_pct"]
    tot_div = tot_gap > NCAAB_DIV_CAP_TOTAL
    tot_tier = "DIVERGENCE" if tot_div else ("SMASH" if tot_ev >= NCAAB_SMASH_EV_CUTOFF else "TOO_CLOSE")

    cushion = calc_ncaab_safe_cushion(pick_line, fair_home_bd if pick_home else -fair_home_bd, -110)

    return {
        "league": "NCAAB",
        "away": ac, "home": hc, "neutral": is_neutral, "is_top25": is_top25,
        "lg_ppp100": lg_ppp, "lg_pace": lg_pace, "proj_poss": proj_poss,
        "fair_home_sp": fair_home_tip, "fair_home_bd": fair_home_bd,
        "vegas_home_sp": vegas_home_sp,
        "pick_home": pick_home, "pick_team": pick_team, "pick_line": pick_line, "pick_fair": pick_fair,
        "sp_gap": sp_gap, "sp_win_prob": round(sp_prob, 4), "sp_ev_pct": sp_ev,
        "sp_tier": sp_tier, "divergence_quarantined": sp_div,
        "fair_tot": fair_tot_tip, "fair_tot_bd": fair_tot_bd, "vegas_tot": vegas_tot,
        "tot_dir": tot_dir, "tot_gap": tot_gap, "tot_win_prob": round(tot_prob, 4), "tot_ev_pct": tot_ev,
        "tot_tier": tot_tier, "tot_divergence_quarantined": tot_div,
        "safe_cushion": cushion,
        "m7": m7, "m8": m8, "m11": m11_bd, "m12": m12_bd, "m13": m13_bd,
        "home_tel": home_tel, "away_tel": away_tel,
    }


if __name__ == "__main__":
    print(f"[NCAAB v333.0 Smoke Test] Building live {current_cbb_season()} D-I Men's CBB ratings...")
    st = build_live_ncaab_state()
    print(f"  Teams Rated: {len(st['ranked'])} | AP Top-25 Loaded: {len(st['ranked_names'])}")
    for r in st["ranked"][:5]:
        print(f"    #{r['power_rank']:>2} {r['display_name']:<26} Net:{r['net_rtg']:+6.1f} | Pace:{r['pace_poss']:4.1f} | Stl:{r['stl_pct']:4.1f}% Blk:{r['blk_pct']:4.1f}% FT:{r['ft_pct']:4.1f}% | OReb:{r['oreb_pct']:4.1f}% DReb:{r['dreb_pct']:4.1f}%")
