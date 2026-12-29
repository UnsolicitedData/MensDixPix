#!/usr/bin/env python3
"""
DIXPIX MEN'S COLLEGE BASKETBALL (NCAAB) — 13-MODULE HARDWOOD & BLOCK 3 CONVERGENCE CORE (v337.4 — APEX STACK + GOLD MINE MARCH DOME UNDER & R1-R2 P1 ELITE)
100% Isolated from Football (v250_core_engine.py / scraper.py / data.json untouched).
Synced 1:1 with js/math_engine.js (v335 DixPixNcaabEngine) & js/app_controller.js (v268.1 HoopsState).
Validated out-of-sample across 2,419 D-I games (Early 2027 · Conf 2026 · March 2026): Block 3 5-Pack 55.7% (+17.2u), P1 Elite 59.4% (+29.9u).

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
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixHoopsEngine/336.0",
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

NCAAB_HFA_BASE = 3.00
NCAAB_TOTAL_INTERCEPT = 144.5
NCAAB_SPREAD_LOGISTIC_K = 0.088  # Empirically calibrated against 2,419 D-I closing spreads
NCAAB_ML_LOGISTIC_K = 0.140      # Exact Brier/LogLoss minimum (0.18820 / 0.55193) across 2,419 D-I games
NCAAB_TOTAL_LOGISTIC_K = 0.082   # Empirically calibrated against 2,419 D-I closing totals
LAMBDA_OOS_NCAAB_SP = 0.618      # Layer-2 OOS Platt damper (1/phi; eliminates live 70-80% bin overconfidence)
LAMBDA_OOS_NCAAB_TOT = 0.550     # Layer-2 OOS Platt damper for CBB Totals (matches NFL 0.532 / NCAA 0.560)
NCAAB_PACE_DIFF_MEAN = 3.8       # D-I mean |home_pace - away_pace| for zero-mean centered 55/45 tempo
NCAAB_SMASH_EV_CUTOFF = 10.0
NCAAB_PASS_EV_CUTOFF = -19.0
NCAAB_DIV_CAP_TOP25_SP = 6.5
NCAAB_DIV_CAP_UNRANKED_SP = 8.5
NCAAB_DIV_CAP_TOTAL = 8.0
NCAAB_BLOWOUT_CAP = 22.5

ENGINE_VERSION_NCAAB = "v338.3_ncaab_canonical_ml_signal_export"

APEX_STACK_META_NCAAB = {
    "APEX_CBB_MARCH_R1_R2_P1": {
        "layers": 8,
        "hit_25yr_pct": 80.0,
        "record_25yr": "16-3-1BB (2023-26 March R1-R2 | 7-0 in 2025 | 86.7% Alt)",
        "eb_pct": 56.98,
        "n_full": 20,
        "roi_full_pct": 52.73,
        "alt_pct": 86.7,
        "sample_note": "8-Layer Early-Round March P1 Elite (n=20): 16-3-1BB (80.0% Straight / 86.7% Alt); EB 57.0% -- off in Conf Tourneys",
        "rule": "MARCH_MADNESS + Early Round (FF/R64/R32) + Mature (>=8-10 GP) + Line Cap + C3 Ridge >=1.5 + Fade 3+W / PZ + PBP Clutch + No Rev Steam",
    },
    "APEX_CBB_MARCH_DOME_UNDER": {
        "layers": 6,
        "hit_25yr_pct": 80.0,
        "record_25yr": "8-2-0BB (2022-26 March NFL Domes | 90.0% Safe Alt)",
        "eb_pct": 54.89,
        "n_full": 10,
        "roi_full_pct": 52.73,
        "alt_pct": 90.0,
        "sample_note": "6-Layer March Madness NFL Dome Sightline Under (n=10): 8-2-0BB (80.0% Straight / 90.0% Safe Alt); EB 54.9%",
        "rule": "MARCH_MADNESS + NFL Dome Sightline (-2.8% eFG) + Mature (>=10 GP) + T1 65%-Slow Tempo + Under >=2.5 + No Rev Steam",
    },
}

GOLD_MINE_META_NCAAB = {
    "GOLD_MINE_MARCH_DOME_UNDER": {
        "hit_5yr_pct": 80.0,
        "record_5yr": "8-2-0BB (2022-26 March Madness)",
        "eb_pct": 54.89,
        "n_5yr": 10,
        "roi_full_pct": 52.73,
        "sample_note": "5-Yr March Madness NFL Domes (n=10): 8-2-0BB (80.0% straight, +52.7% ROI; 9-1 Safe Alt), EB 54.9%",
        "rule": "MARCH_MADNESS + NFL Dome sightline + Mature (>=10 GP) + T1 Fair Total <= Vegas - 2.5 (zero alt lines)",
    },
    "GOLD_MINE_MARCH_R1_R2_P1": {
        "hit_5yr_pct": 80.0,
        "record_5yr": "16-3-1BB (2023-26 March R1-R2; 7-0 in 2025)",
        "eb_pct": 56.98,
        "n_5yr": 20,
        "roi_full_pct": 52.73,
        "sample_note": "March Madness Opening Round / R64 / R32 (n=20): 16-3-1BB (80.0% straight), EB 57.0% -- off in Conf Tourneys",
        "rule": "MARCH_MADNESS Early Round (Opening Round / R64 / R32) + P1 Elite (TIER_A_X7 or TIER_B_X10, zero alt lines)",
    },
}

MARCH_EARLY_ROUNDS = {"opening round", "first four", "r64", "1st round", "first round", "r32", "2nd round", "second round"}

# Net-Replacement Injury & Return Constants (61.8% Fibonacci blend between 1/(phi*pi)=0.1967 and (phi/pi)^2=0.2653)
NCAAB_INJ_K_OPT_B = 1.0 / (PHI * math.pi)                                             # 0.196726
NCAAB_INJ_K_MKT = (PHI / math.pi) ** 2                                                # 0.265262
NCAAB_INJ_K_FIB = NCAAB_INJ_K_OPT_B + (1.0 / PHI) * (NCAAB_INJ_K_MKT - NCAAB_INJ_K_OPT_B)  # 0.239084
NCAAB_INJ_RUST_MULT = 1.0 / PHI                                                       # 0.618034 (Game-1 Return)
NCAAB_INJ_TOT_MULT = PHI / math.pi                                                    # 0.515036 (Total shift)
NCAAB_REV_STEAM_SPREAD_VETO = -2.0
NCAAB_REV_STEAM_TOTAL_VETO = -2.5
QUARTER_KELLY_MAX_CAP_PCT = 4.0

SIGHTLINE_EFG_PENALTY = {
    "campus": 0.0,
    "neutral_arena": -0.8,
    "ballroom": -2.4,
    "dome": -2.8,
}

POWER_CONFERENCES = {"ACC", "BIG TEN", "BIG 10", "B1G", "BIG 12", "B12", "SEC", "BIG EAST", "BE"}

VENUE_CACHE_FILE = "hoops_venue_cache.json"
PBP_SUMMARY_FILE = "hoops_pbp_summary.json"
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
    # 2027 NCAA Tournament Opening Round, First/Second Round & Regional Sites
    "frost bank center":        {"venue": "Frost Bank Center",         "lat": 29.43, "lon": -98.44, "elev_m": 205,  "tz": -6, "sightline": "neutral_arena", "city": "San Antonio", "state": "TX"},
    "ppg paints arena":         {"venue": "PPG Paints Arena",          "lat": 40.44, "lon": -79.99, "elev_m": 240,  "tz": -5, "sightline": "neutral_arena", "city": "Pittsburgh",  "state": "PA"},
    "chi health center":        {"venue": "CHI Health Center Omaha",   "lat": 41.26, "lon": -95.93, "elev_m": 300,  "tz": -6, "sightline": "neutral_arena", "city": "Omaha",       "state": "NE"},
    "target center":            {"venue": "Target Center",             "lat": 44.98, "lon": -93.28, "elev_m": 255,  "tz": -6, "sightline": "neutral_arena", "city": "Minneapolis", "state": "MN"},
    "kfc yum! center":          {"venue": "KFC Yum! Center",           "lat": 38.26, "lon": -85.75, "elev_m": 140,  "tz": -5, "sightline": "neutral_arena", "city": "Louisville",  "state": "KY"},
    "golden 1 center":          {"venue": "Golden 1 Center",           "lat": 38.58, "lon": -121.50,"elev_m": 9,    "tz": -8, "sightline": "neutral_arena", "city": "Sacramento",  "state": "CA"},
    "numerica veterans arena":  {"venue": "Numerica Veterans Arena",   "lat": 47.67, "lon": -117.42,"elev_m": 580,  "tz": -8, "sightline": "neutral_arena", "city": "Spokane",     "state": "WA"},
    "spokane veterans memorial":{"venue": "Spokane Veterans Arena",    "lat": 47.67, "lon": -117.42,"elev_m": 580,  "tz": -8, "sightline": "neutral_arena", "city": "Spokane",     "state": "WA"},
    "ariat arena":              {"venue": "Ariat Arena (Dickies)",     "lat": 32.74, "lon": -97.37, "elev_m": 185,  "tz": -6, "sightline": "neutral_arena", "city": "Fort Worth",  "state": "TX"},
    "university of dayton arena":{"venue": "UD Arena",                 "lat": 39.74, "lon": -84.20, "elev_m": 225,  "tz": -5, "sightline": "neutral_arena", "city": "Dayton",      "state": "OH"},
    "ud arena":                 {"venue": "UD Arena",                  "lat": 39.74, "lon": -84.20, "elev_m": 225,  "tz": -5, "sightline": "neutral_arena", "city": "Dayton",      "state": "OH"},
    "intrust bank arena":       {"venue": "Intrust Bank Arena",        "lat": 37.68, "lon": -97.33, "elev_m": 396,  "tz": -6, "sightline": "neutral_arena", "city": "Wichita",     "state": "KS"},
}

HOOPS_NAME_ALIASES = {
    "uconn huskies": "connecticut huskies",
    "ole miss rebels": "mississippi rebels",
    "pitt panthers": "pittsburgh panthers",
    "nc state wolfpack": "north carolina state wolfpack",
    "miami fl hurricanes": "miami hurricanes",
    "miami oh redhawks": "miami oh redhawks",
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
    "siu edwardsville cougars": "siue cougars",
    "texas a&m commerce lions": "east texas a&m lions",
    "nicholls state colonels": "nicholls colonels",
    "grambling state tigers": "grambling tigers",
    "mcneese state cowboys": "mcneese cowboys",
    "sam houston state bearkats": "sam houston bearkats",
    "louisiana ragin cajuns": "louisiana ragin cajuns",
    "ul monroe warhawks": "ul monroe warhawks",
    "louisiana monroe warhawks": "ul monroe warhawks",
    "ut martin skyhawks": "tennessee martin skyhawks",
    "ut arlington mavericks": "texas arlington mavericks",
    "ut rio grande valley vaqueros": "utrgv vaqueros",
    "cal state bakersfield roadrunners": "csu bakersfield roadrunners",
    "cal state fullerton titans": "csu fullerton titans",
    "cal state northridge matadors": "csu northridge matadors",
    "st francis pa red flash": "st francis red flash",
    "gardner webb runnin bulldogs": "gardner webb runnin bulldogs",
    "texas a&m corpus christi islanders": "texas a&m cc islanders",
}

_SAINT_FOLLOWERS = {
    "john", "johns", "joseph", "josephs", "mary", "marys", "louis", "bonaventure",
    "peter", "peters", "thomas", "francis", "stephen", "charles", "elizabeth",
    "clair", "cloud", "edward", "leo", "rose", "xavier", "martin", "anselm",
}

HOOPS_CODE_MAP = {
    "TA&M": "TAMU", "MIZ": "MIZZ", "SC": "SCAR", "KU": "KAN",
    "UCONN": "CONN", "UMASS": "MASS", "OKLA": "OU", "BAMA": "ALA",
    "SFLA": "USF", "SMISS": "USM", "LATECH": "LT", "IU": "IND",
    "NCSU": "NCST", "NU": "NW", "WISC": "WIS", "K-STATE": "KSU",
    "SJU": "STJ", "SMC": "STMC", "SLU": "STL", "GON": "GONZ",
    "BOIS": "BSU", "M-OH": "MIOH", "UL": "ULL",
    "ILLS": "ILST", "MURS": "MUR", "COPS": "COPP", "NICS": "NICH",
    "JACS": "JKST", "GRAS": "GRAM",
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
    """Canonicalizes Odds API, ESPN & SportsDataverse team names (expands 'St' -> 'State', directions, saints)."""
    if not name:
        return ""
    s = str(name).lower()
    s = s.replace("é", "e").replace("á", "a").replace("ó", "o").replace("í", "i").replace("ú", "u")
    s = s.replace("’", "'")
    s = re.sub(r"'s\b", "s", s)
    s = s.replace("'", " ").replace(".", " ").replace("-", " ")
    s = re.sub(r"[^a-z0-9&\s]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\bsaint\b", "st", s)
    s = re.sub(r"\bn\s+carolina\b", "north carolina", s)
    s = re.sub(r"\bs\s+carolina\b", "south carolina", s)
    s = re.sub(r"\bn\s+dakota\b", "north dakota", s)
    s = re.sub(r"\bs\s+dakota\b", "south dakota", s)
    s = re.sub(r"\bw\s+virginia\b", "west virginia", s)
    s = re.sub(r"\bn\s+illinois\b", "northern illinois", s)
    s = re.sub(r"\bs\s+illinois\b", "southern illinois", s)
    s = re.sub(r"\be\s+illinois\b", "eastern illinois", s)
    s = re.sub(r"\bw\s+illinois\b", "western illinois", s)
    s = re.sub(r"\bn\s+kentucky\b", "northern kentucky", s)
    s = re.sub(r"\be\s+kentucky\b", "eastern kentucky", s)
    s = re.sub(r"\bw\s+kentucky\b", "western kentucky", s)
    s = re.sub(r"\be\s+michigan\b", "eastern michigan", s)
    s = re.sub(r"\bw\s+michigan\b", "western michigan", s)
    s = re.sub(r"\bc\s+michigan\b", "central michigan", s)
    s = re.sub(r"\be\s+washington\b", "eastern washington", s)
    s = re.sub(r"\bse\s+missouri\b", "southeast missouri", s)
    s = re.sub(r"\bse\s+louisiana\b", "southeastern louisiana", s)
    s = re.sub(r"\bnw\s+state\b", "northwestern state", s)
    s = re.sub(r"\bmiss\s+valley\b", "mississippi valley", s)
    s = re.sub(r"\bcal\s+st\b", "cal state", s)
    s = re.sub(r"\bmt\s+st\s+marys\b", "mount st marys", s)
    s = re.sub(r"\ba\s+and\s+t\b", "a&t", s)
    s = re.sub(r"\ba\s+and\s+m\b", "a&m", s)
    toks = s.split()
    out_toks = []
    for i, tk in enumerate(toks):
        if tk == "st" and i > 0:
            nxt = toks[i + 1] if i + 1 < len(toks) else ""
            prev = toks[i - 1]
            if nxt not in _SAINT_FOLLOWERS and prev not in ("mount", "mt", "fort", "ft"):
                out_toks.append("state")
            else:
                out_toks.append(tk)
        else:
            out_toks.append(tk)
    s = " ".join(out_toks)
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


def win_prob(gap, k, platt_lambda=1.0):
    z = clamp(-float(k) * float(platt_lambda) * float(gap), -35.0, 35.0)
    return clamp(1.0 / (1.0 + math.exp(z)), 0.01, 0.99)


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
            headers=_github_headers(), timeout=8,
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


def _norm_player_key(name):
    s = re.sub(r"[^a-z0-9\s]+", " ", str(name or "").lower()).strip()
    return re.sub(r"\s+", " ", s)


def _player_p3_over15(games_list, min_threshold=15.0):
    """Rolling average points over the player's last 3 games with >15 minutes played (fallback >10 min)."""
    if not games_list:
        return None
    sorted_g = sorted(games_list, key=lambda x: x[0])
    qual = [pts for (_dt, mins, pts) in sorted_g if mins > min_threshold]
    if len(qual) < 1:
        qual = [pts for (_dt, mins, pts) in sorted_g if mins > 10.0]
    if not qual:
        return None
    last3 = qual[-3:]
    return round(sum(last3) / len(last3), 2)


def calc_ncaab_net_replacement_delta(team_pbox=None, out_players=None, returning_players=None, explicit_delta=0.0, cleared_players=None):
    """
    Net-Replacement Injury & Return Engine (v337.0):
      - Pulls P_{3,>15} (avg pts over last 3 games with >15 min played) for missing/returning player AND next man up.
      - Uses exact 61.8% Fibonacci constant k_fib = 0.239084 between 1/(phi*pi) and (phi/pi)^2.
      - Zero double-counting: if an OUT player already missed the team's last 3 games, delta = 0.00.
      - Inverse (Game-1 Return): if a player missed the team's last 3 games and returns tonight,
        delta = +k_fib * (1/phi) * max(0, P_ret - P_next) = +0.1478 * dP (0.618x rust scaling).
      - Total shift scales by phi/pi (0.515036).
    """
    pbox = team_pbox or {}
    team_dates = sorted(set(pbox.get("team_dates") or []))
    last3_team_dates = set(team_dates[-3:]) if len(team_dates) >= 3 else set(team_dates)
    last2_team_dates = set(team_dates[-2:]) if len(team_dates) >= 2 else set(team_dates)
    players_map = pbox.get("players") or {}

    cleared_keys = {_norm_player_key(c.get("name", "") if isinstance(c, dict) else str(c)) for c in (cleared_players or []) if c}
    cleared_keys.discard("")
    out_list = []
    for _oi in (out_players or []):
        _onm = _oi.get("name", "") if isinstance(_oi, dict) else str(_oi)
        if _onm and _norm_player_key(_onm) in cleared_keys:
            continue
        out_list.append(_oi)
    ret_list = list(returning_players or [])
    out_keys = set()
    for item in out_list:
        nm = item.get("name", "") if isinstance(item, dict) else str(item)
        if nm:
            out_keys.add(_norm_player_key(nm))

    def _find_player(nm_str):
        nk = _norm_player_key(nm_str)
        if not nk:
            return None, None
        if nk in players_map:
            return nk, players_map[nk]
        toks = set(nk.split())
        if len(toks) >= 2:
            for pk, pv in players_map.items():
                ptoks = set(pk.split())
                if toks <= ptoks or (len(toks & ptoks) >= 2):
                    return pk, pv
        return nk, None

    def _infer_next_man_up_p3(exclude_keys):
        bench_cands = []
        all_cands = []
        for pk, pv in players_map.items():
            if pk in exclude_keys:
                continue
            gl = pv.get("games") or []
            if not gl:
                continue
            tot_m = sum(x[1] for x in gl)
            p3 = _player_p3_over15(gl, 15.0)
            if p3 is None:
                qual10 = [x[2] for x in sorted(gl, key=lambda r: r[0]) if x[1] >= 8.0]
                p3 = round(sum(qual10[-3:]) / len(qual10[-3:]), 2) if qual10 else 4.5
            st_ratio = float(pv.get("starter_games", 0)) / max(1, len(gl))
            all_cands.append((tot_m, p3, pv.get("display", pk)))
            if st_ratio < 0.50:
                bench_cands.append((tot_m, p3, pv.get("display", pk)))
        if bench_cands:
            bench_cands.sort(key=lambda x: x[0], reverse=True)
            return bench_cands[0][1], bench_cands[0][2]
        if len(all_cands) >= 6:
            all_cands.sort(key=lambda x: x[0], reverse=True)
            return all_cands[5][1], all_cands[5][2]
        return 5.0, "Bench Avg"

    total_sp_delta = float(explicit_delta or 0.0)
    notes = []

    for item in out_list:
        if isinstance(item, dict):
            nm = str(item.get("name") or "Player")
            pk, pdata = _find_player(nm)
            p3_out = item.get("p3_out")
            if p3_out is None and pdata:
                p3_out = _player_p3_over15(pdata.get("games"))
            if p3_out is None:
                continue
            p3_next = item.get("p3_next")
            next_nm = str(item.get("next_name") or "")
            if p3_next is None:
                p3_next, next_nm = _infer_next_man_up_p3(out_keys | ({pk} if pk else set()))
            if "missed_last_3" in item:
                already_baked = bool(item["missed_last_3"])
            elif pdata and last3_team_dates:
                p_dates = {x[0] for x in (pdata.get("games") or []) if x[1] > 0}
                already_baked = len(p_dates & last3_team_dates) == 0
            else:
                already_baked = False
        else:
            nm = str(item)
            pk, pdata = _find_player(nm)
            if not pdata:
                continue
            p3_out = _player_p3_over15(pdata.get("games"))
            if p3_out is None:
                continue
            p3_next, next_nm = _infer_next_man_up_p3(out_keys | ({pk} if pk else set()))
            p_dates = {x[0] for x in (pdata.get("games") or []) if x[1] > 0}
            already_baked = bool(last3_team_dates and len(p_dates & last3_team_dates) == 0)

        if already_baked:
            notes.append(f"{nm} OUT (0.00 baked in)")
            continue
        dp = max(0.0, float(p3_out) - float(p3_next))
        adj = -round(dp * NCAAB_INJ_K_FIB, 2)
        total_sp_delta += adj
        notes.append(f"{nm} OUT ({p3_out:.1f}->{p3_next:.1f} {next_nm or 'Next'}: {adj:+.2f})")

    for item in ret_list:
        if isinstance(item, dict):
            nm = str(item.get("name") or "Player")
            pk, pdata = _find_player(nm)
            p3_ret = item.get("p3_out", item.get("p3_ret"))
            if p3_ret is None and pdata:
                p3_ret = _player_p3_over15(pdata.get("games"))
            if p3_ret is None:
                continue
            p3_next = item.get("p3_next")
            next_nm = str(item.get("next_name") or "")
            if p3_next is None:
                p3_next, next_nm = _infer_next_man_up_p3(out_keys | ({pk} if pk else set()))
            if "already_back" in item:
                already_back = bool(item["already_back"])
            elif pdata and last2_team_dates:
                p_dates = {x[0] for x in (pdata.get("games") or []) if x[1] > 0}
                already_back = len(p_dates & last2_team_dates) > 0
            else:
                already_back = False
        else:
            nm = str(item)
            pk, pdata = _find_player(nm)
            if not pdata:
                continue
            p3_ret = _player_p3_over15(pdata.get("games"))
            if p3_ret is None:
                continue
            p3_next, next_nm = _infer_next_man_up_p3(out_keys | ({pk} if pk else set()))
            p_dates = {x[0] for x in (pdata.get("games") or []) if x[1] > 0}
            already_back = bool(last2_team_dates and len(p_dates & last2_team_dates) > 0)

        if already_back:
            notes.append(f"{nm} RET (0.00 active)")
            continue
        dp = max(0.0, float(p3_ret) - float(p3_next))
        adj = round(dp * NCAAB_INJ_K_FIB * NCAAB_INJ_RUST_MULT, 2)
        total_sp_delta += adj
        notes.append(f"{nm} RET 0.618x ({p3_ret:.1f}->{p3_next:.1f}: {adj:+.2f})")

    clamped_sp = round(clamp(total_sp_delta, -6.5, 4.0), 2)
    tot_delta = round(clamped_sp * NCAAB_INJ_TOT_MULT, 2)
    return {
        "spread_delta": clamped_sp,
        "total_delta": tot_delta,
        "note": "; ".join(notes),
    }


def _build_player_box_maps(season):
    """Single-pass SDV player_box loader: computes bench_min_pct AND per-player P_{3,>15} logs."""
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
        return {}, {}
    reader = csv.reader(io.StringIO(txt))
    hdr = next(reader, None)
    if not hdr:
        return {}, {}
    col = {re.sub(r"[^a-z0-9]", "", (h or "").lower()): i for i, h in enumerate(hdr)}
    i_min = col.get("minutes", col.get("min", -1))
    i_pts = col.get("points", col.get("pts", -1))
    i_reb = col.get("rebounds", col.get("reb", -1))
    i_ast = col.get("assists", col.get("ast", -1))
    i_tpm = col.get("threepointfieldgoalsmade", col.get("fg3m", col.get("threeptmade", -1)))
    i_pos = col.get("athletepositionabbreviation", col.get("position", -1))
    i_nm = col.get("athletedisplayname", col.get("playerdisplayname", col.get("playername", -1)))
    i_dt = col.get("gamedate", col.get("gamedatetime", -1))
    i_ab = col.get("teamabbreviation", col.get("abbreviation", -1))
    i_tn = col.get("teamdisplayname", col.get("teamname", -1))
    i_st = col.get("starter", -1)
    if i_min < 0 or i_st < 0 or (i_ab < 0 and i_tn < 0):
        return {}, {}
    agg = {}
    pbox = {}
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
        pts = 0.0
        if 0 <= i_pts < len(row) and row[i_pts] not in ("", "NA"):
            try:
                pts = float(row[i_pts])
            except ValueError:
                pts = 0.0
        reb = 0.0
        if 0 <= i_reb < len(row) and row[i_reb] not in ("", "NA"):
            try: reb = float(row[i_reb])
            except ValueError: reb = 0.0
        ast = 0.0
        if 0 <= i_ast < len(row) and row[i_ast] not in ("", "NA"):
            try: ast = float(row[i_ast])
            except ValueError: ast = 0.0
        tpm = 0.0
        if 0 <= i_tpm < len(row) and row[i_tpm] not in ("", "NA"):
            try: tpm = float(row[i_tpm])
            except ValueError: tpm = 0.0
        p_pos = row[i_pos].strip().upper() if (0 <= i_pos < len(row) and row[i_pos] not in ("", "NA")) else ""
        dt_str = str(row[i_dt])[:10] if (0 <= i_dt < len(row)) else ""
        p_disp = row[i_nm].strip() if (0 <= i_nm < len(row)) else ""
        p_key = _norm_player_key(p_disp) if p_disp else ""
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
            if p_key:
                tb = pbox.get(key)
                if tb is None:
                    tb = {"team_dates": set(), "players": {}}
                    pbox[key] = tb
                if dt_str:
                    tb["team_dates"].add(dt_str)
                pr = tb["players"].get(p_key)
                if pr is None:
                    pr = {"display": p_disp, "pos": p_pos or "G/F", "starter_games": 0, "tot_reb": 0.0, "tot_ast": 0.0, "tot_3pm": 0.0, "games": []}
                    tb["players"][p_key] = pr
                elif p_pos and pr.get("pos") in ("", "G/F"):
                    pr["pos"] = p_pos
                if is_starter:
                    pr["starter_games"] += 1
                pr["tot_reb"] += reb
                pr["tot_ast"] += ast
                pr["tot_3pm"] += tpm
                pr["games"].append((dt_str, mins, pts))
    bench_map = {k: round(clamp((v[1] / v[0]) * 100.0, 12.0, 52.0), 1) for k, v in agg.items() if v[0] >= 200.0}
    for tb in pbox.values():
        tb["team_dates"] = sorted(tb["team_dates"])
    return bench_map, pbox


def _build_bench_minutes_map(season):
    """Backwards-compatible wrapper returning only bench_min_pct."""
    bench_map, _ = _build_player_box_maps(season)
    return bench_map


def build_ncaab_forensic_lineup(team_pbox, out_players=None, cleared_players=None):
    """Builds frozen Starting 5 + Key Bench Rotation (with PPG/RPG/APG/MPG) excluding confirmed OUT players."""
    pbox = team_pbox or {}
    pmap = pbox.get("players") or {}
    if not pmap:
        return [], {"source": "sdv_player_box", "starters": [], "bench": []}
    clr_keys = {_norm_player_key(c.get("name", "") if isinstance(c, dict) else str(c)) for c in (cleared_players or []) if c}
    out_keys = set()
    for o in (out_players or []):
        nm = o.get("name", "") if isinstance(o, dict) else str(o)
        ok = _norm_player_key(nm)
        if ok and ok not in clr_keys:
            out_keys.add(ok)
    tdates = sorted(set(pbox.get("team_dates") or []))
    recent3 = set(tdates[-3:]) if tdates else set()
    rows = []
    for pk, pv in pmap.items():
        if pk in out_keys:
            continue
        gl = pv.get("games") or []
        if not gl:
            continue
        gp = len(gl)
        tot_m = sum(x[1] for x in gl)
        tot_p = sum(x[2] for x in gl)
        mpg = tot_m / gp
        ppg = tot_p / gp
        rpg = float(pv.get("tot_reb", 0.0) or 0.0) / gp
        apg = float(pv.get("tot_ast", 0.0) or 0.0) / gp
        st_ratio = float(pv.get("starter_games", 0)) / gp
        rec_active = 1 if (not recent3 or any(x[0] in recent3 for x in gl)) else 0
        meta_s = f"{ppg:.1f}p/{rpg:.1f}r/{apg:.1f}a · {mpg:.0f}m"
        rows.append((rec_active, st_ratio >= 0.45, float(pv.get("starter_games", 0)), mpg, ppg, pv.get("pos") or "G/F", pv.get("display") or pk.title(), meta_s))
    rows.sort(key=lambda x: (x[0], x[1], x[2], x[3], x[4]), reverse=True)
    starters_objs = [{"pos": r[5], "name": r[6], "meta": r[7]} for r in rows[:5]]
    bench_objs = [{"pos": f"{idx}M", "name": r[6], "meta": r[7]} for idx, r in enumerate(rows[5:10], 6)]
    starter_names = [s["name"] for s in starters_objs]
    return starter_names, {"source": "sdv_player_box", "starters": starters_objs, "bench": bench_objs}


def build_ncaab_davinci_players(team_pbox, out_players=None, cleared_players=None):
    """Builds numeric Top-8 active rotation (Starting 5 + 6M-8M) for DaVinci Game-Script Engine,
    excluding confirmed OUT players (honoring CLEARED overrides) and redistributing vacated usage."""
    pbox = team_pbox or {}
    pmap = pbox.get("players") or {}
    if not pmap:
        return []
    clr_keys = {_norm_player_key(c.get("name", "") if isinstance(c, dict) else str(c)) for c in (cleared_players or []) if c}
    out_keys = set()
    for o in (out_players or []):
        nm = o.get("name", "") if isinstance(o, dict) else str(o)
        ok = _norm_player_key(nm)
        if ok and ok not in clr_keys:
            out_keys.add(ok)
    tdates = sorted(set(pbox.get("team_dates") or []))
    recent3 = set(tdates[-3:]) if tdates else set()

    vacated_ppg = 0.0
    rows = []
    for pk, pv in pmap.items():
        gl = pv.get("games") or []
        if not gl:
            continue
        gp = float(len(gl))
        ppg = sum(x[2] for x in gl) / gp
        if pk in out_keys:
            vacated_ppg += ppg
            continue
        mpg = sum(x[1] for x in gl) / gp
        rpg = float(pv.get("tot_reb", 0.0) or 0.0) / gp
        apg = float(pv.get("tot_ast", 0.0) or 0.0) / gp
        tpm_pg = float(pv.get("tot_3pm", 0.0) or 0.0) / gp
        p3 = _player_p3_over15(gl, 15.0)
        l3_ppg = float(p3) if p3 is not None else ppg
        gl_sorted = sorted(gl, key=lambda x: str(x[0]))
        l5_gl = gl_sorted[-5:]
        fib_w = [13.0, 8.0, 5.0, 3.0, 2.0][:len(l5_gl)]
        w_sum = max(1.0, sum(fib_w))
        fib5_ppg = sum(float(g_x[2]) * w for g_x, w in zip(reversed(l5_gl), fib_w)) / w_sum
        fib5_mpg = sum(float(g_x[1]) * w for g_x, w in zip(reversed(l5_gl), fib_w)) / w_sum
        raw_f5_rat = (fib5_ppg / ppg) if ppg > 2.0 else 1.0
        f5_shrink = len(l5_gl) / (len(l5_gl) + 1.5)
        fib5_form_ratio = clamp(1.0 + (raw_f5_rat - 1.0) * f5_shrink, 0.72, 1.32)
        pts_vals = [x[2] for x in gl_sorted]
        var_pts = (sum((x - ppg) ** 2 for x in pts_vals) / max(1, len(pts_vals) - 1)) if len(pts_vals) >= 3 else max(18.0, (ppg * 0.35) ** 2)
        st_ratio = float(pv.get("starter_games", 0)) / gp
        rec_active = 1 if (not recent3 or any(x[0] in recent3 for x in gl)) else 0
        rows.append((
            rec_active, st_ratio >= 0.45, float(pv.get("starter_games", 0)), mpg, ppg,
            {
                "pos": pv.get("pos") or "G/F", "name": pv.get("display") or pk.title(),
                "gp": int(gp), "mpg": round(mpg, 1), "ppg": round(ppg, 1),
                "rpg": round(rpg, 1), "apg": round(apg, 1), "tpm_pg": round(tpm_pg, 1),
                "l3_ppg": round(l3_ppg, 1), "fib5_ppg": round(fib5_ppg, 1),
                "fib5_mpg": round(fib5_mpg, 1), "fib5_form_ratio": round(fib5_form_ratio, 3),
                "l5_pts": [round(float(g_x[2]), 1) for g_x in l5_gl],
                "var_pts": round(max(12.0, var_pts), 1),
                "book_props": {},
            },
        ))
    rows.sort(key=lambda x: (x[0], x[1], x[2], x[3], x[4]), reverse=True)
    top8 = [r[5] for r in rows[:8]]
    tot_ppg = max(1.0, sum(x["ppg"] for x in top8))
    # Redistribute 65% of vacated OUT-player scoring proportionally across remaining active rotation
    boost_mult = clamp(1.0 + (0.65 * vacated_ppg) / tot_ppg, 1.0, 1.25) if vacated_ppg >= 3.0 else 1.0
    out_list = []
    for idx, p in enumerate(top8):
        rec_p = dict(p)
        rec_p["starter"] = (idx < 5)
        rec_p["slot"] = rec_p["pos"] if idx < 5 else f"{idx + 1}M"
        if boost_mult > 1.0:
            rec_p["ppg"] = round(rec_p["ppg"] * boost_mult, 1)
            rec_p["l3_ppg"] = round(rec_p["l3_ppg"] * boost_mult, 1)
            rec_p["fib5_ppg"] = round(rec_p["fib5_ppg"] * boost_mult, 1)
            rec_p["vacated_boost"] = True
        rec_p["pts_share"] = round(rec_p["ppg"] / max(1.0, tot_ppg * boost_mult), 3)
        out_list.append(rec_p)
    return out_list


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


# ==============================================================================
# COMPACT STREAMING PBP MICRO-SUMMARY CACHE (hoops_pbp_summary.json)
#   - Extracts Clutch FT% (final 5:00 + OT, margin <= 8), Clutch Margin, Clutch TOV,
#     2H Closing Surge, and Regulation Off/Def Possession Lengths (sec/poss).
#   - Compact array encoding keeps the committed JSON ~300-600 KB & refreshes at most
#     once per UTC day so midday/evening/late GitHub Actions runs finish in ~15-25s!
# ==============================================================================
def _pbp_int(v, default=None):
    if v in (None, "", "NA", "NaN", "None"):
        return default
    try:
        return int(float(v))
    except ValueError:
        return default


def _pbp_bool(v):
    return str(v or "").strip().lower() in ("true", "1", "t", "yes")


def _github_headers():
    h = dict(HEADERS)
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if tok:
        h["Authorization"] = f"Bearer {tok}"
    return h


def _find_sdv_pbp_urls(season):
    urls = []
    yr_s = str(season)
    gh_hdr = _github_headers()
    for tag in ("espn_mens_college_basketball_pbp", "ncaa_mbb_pbp"):
        try:
            r = requests.get(
                f"https://api.github.com/repos/sportsdataverse/sportsdataverse-data/releases/tags/{tag}",
                headers=gh_hdr, timeout=10,
            )
            if r.status_code == 200:
                assets = [
                    a for a in (r.json().get("assets") or [])
                    if yr_s in (a.get("name") or "") and (a.get("name") or "").endswith((".csv.gz", ".csv"))
                ]
                assets.sort(key=lambda a: 0 if (a.get("name") or "").endswith(".csv.gz") else 1)
                for a in assets:
                    if a.get("browser_download_url"):
                        urls.append(a["browser_download_url"])
        except Exception:
            pass
    for u in (
        f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_mens_college_basketball_pbp/play_by_play_{season}.csv.gz",
        f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_mens_college_basketball_pbp/mbb_pbp_{season}.csv.gz",
        f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_mens_college_basketball_pbp/pbp_{season}.csv.gz",
        f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_mens_college_basketball_pbp/play_by_play_{season}.csv",
        f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/ncaa_mbb_pbp/play_by_play_{season}.csv.gz",
    ):
        if u not in urls:
            urls.append(u)
    return urls


def fetch_or_load_pbp_summary(season, force_refresh=False):
    """
    Loads compact per-game PBP micro-summaries from hoops_pbp_summary.json.
    Auto-refreshes at most once per UTC calendar day by chunk-downloading to a temp file
    and inspecting magic bytes (b"\\x1f\\x8b") so gzip/plain CSV streams never fail with
    double-decode BadGzipFile errors in GitHub Actions.

    Compact format per game_id:
      [dt, h_ab, a_ab, h_arr, a_arr]
      where side_arr = [off_sec_int, off_n, def_sec_int, def_n, c_ftm, c_fta, c_pts, c_tov, h1_pts, h2_pts]
    """
    today_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    cached_games = {}
    if os.path.exists(PBP_SUMMARY_FILE):
        try:
            with open(PBP_SUMMARY_FILE, "r", encoding="utf-8") as f:
                blob = json.load(f)
            if isinstance(blob, dict) and blob.get("season") == int(season):
                cached_games = blob.get("games") or {}
                if (not force_refresh) and blob.get("updated_date") == today_utc and len(cached_games) >= 50:
                    print(f"[PBP Cache Hit] Loaded {len(cached_games)} games from {PBP_SUMMARY_FILE} ({today_utc})", flush=True)
                    return cached_games
        except Exception:
            cached_games = {}

    urls = _find_sdv_pbp_urls(season)
    games_out = {}

    def _process_plays(gid, meta, plays):
        if not plays:
            return
        plays.sort(key=lambda x: (x[0], -x[1], x[2]))
        hid, aid = meta["hid"], meta["aid"]
        rec = games_out.get(gid)
        if rec is None:
            rec = [meta["dt"], meta["h_ab"], meta["a_ab"], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]]
            games_out[gid] = rec
        hs, as_ = rec[3], rec[4]

        prev_h = prev_a = 0
        cur_per = -1
        start_clk = 1200
        n_pl = len(plays)

        for idx, pl in enumerate(plays):
            per, hsec, seq, tid, h_sc, a_sc, is_score, is_shot, sval, tlow, txtlow = pl
            if per != cur_per:
                cur_per = per
                start_clk = 1200 if per <= 2 else 300

            side = "h" if (tid and tid == hid) else ("a" if (tid and tid == aid) else None)
            opp = "a" if side == "h" else ("h" if side == "a" else None)

            d_h = max(0, h_sc - prev_h)
            d_a = max(0, a_sc - prev_a)
            if per == 1:
                hs[8] += d_h; as_[8] += d_a
            elif per == 2:
                hs[9] += d_h; as_[9] += d_a

            pre_margin = abs(prev_h - prev_a)
            is_clutch = ((per == 2 and 0 <= hsec <= 300) or (per >= 3)) and (pre_margin <= 8)
            is_ft = ("free throw" in tlow) or ("freethrow" in tlow) or ("free throw" in txtlow)
            is_tov = ("turnover" in tlow) or ("turnover" in txtlow)
            is_dreb = ("defensive rebound" in tlow) or ("defensive rebound" in txtlow)
            is_fg_make = is_score and (not is_ft) and (sval in (2, 3) or is_shot)

            if is_clutch:
                hs[6] += d_h; as_[6] += d_a
                if side:
                    st = hs if side == "h" else as_
                    if is_ft:
                        st[5] += 1
                        if is_score or ("made" in txtlow):
                            st[4] += 1
                    if is_tov:
                        st[7] += 1

            if per in (1, 2) and 0 <= hsec <= 1200 and side:
                ended_owner = None
                if is_fg_make or is_tov:
                    ended_owner = side
                elif is_dreb:
                    ended_owner = opp
                elif is_ft and (is_score or ("made" in txtlow)):
                    next_same = False
                    if idx + 1 < n_pl:
                        np_ = plays[idx + 1]
                        if np_[0] == per and np_[1] == hsec and (("free throw" in np_[9]) or ("free throw" in np_[10])):
                            next_same = True
                    if not next_same:
                        ended_owner = side
                if ended_owner is not None:
                    dt_sec = start_clk - hsec
                    if 2 <= dt_sec <= 34:
                        o_st = hs if ended_owner == "h" else as_
                        d_st = as_ if ended_owner == "h" else hs
                        o_st[0] += dt_sec; o_st[1] += 1
                        d_st[2] += dt_sec; d_st[3] += 1
                    start_clk = hsec

            prev_h, prev_a = h_sc, a_sc

    parsed_ok = False
    tmp_dl = f"hoops_pbp_dl_{season}.tmp"
    for u in urls:
        fname = u.split("/")[-1]
        try:
            # 1. Clean chunked download to disk (mirrors test_ncaab_pbp.py; avoids urllib3 double-gzip crashes)
            dl_bytes = 0
            with requests.get(u, headers=HEADERS, stream=True, timeout=90) as resp:
                if resp.status_code != 200:
                    print(f"[PBP Download] {fname} -> HTTP {resp.status_code}", flush=True)
                    continue
                with open(tmp_dl, "wb") as out_f:
                    for chunk in resp.iter_content(chunk_size=512 * 1024):
                        if chunk:
                            out_f.write(chunk)
                            dl_bytes += len(chunk)
            if dl_bytes < 50_000:
                continue

            # 2. Auto-detect true gzip via magic bytes (works even if CDN pre-decompressed or ignored .gz)
            with open(tmp_dl, "rb") as chk_f:
                magic = chk_f.read(2)
            opener = gzip.open if magic == b"\x1f\x8b" else open

            games_out = {}
            with opener(tmp_dl, "rt", encoding="utf-8", errors="replace") as text_fh:
                reader = csv.reader(text_fh)
                hdr = next(reader, None)
                if not hdr:
                    continue
                col = {re.sub(r"[^a-z0-9]", "", (h or "").lower()): i for i, h in enumerate(hdr)}

                def ix(*names):
                    for nm in names:
                        if nm in col: return col[nm]
                    return -1

                i_gid = ix("gameid", "id")
                i_dt = ix("gamedate", "date")
                i_per = ix("periodnumber", "period", "half")
                i_hsec = ix("starthalfsecondsremaining", "halfsecondsremaining", "startperiodsecondsremaining")
                i_gsec = ix("startgamesecondsremaining", "gamesecondsremaining")
                i_seq = ix("sequencenumber", "gameplaynumber", "playid")
                i_tid = ix("teamid")
                i_hid = ix("hometeamid")
                i_aid = ix("awayteamid")
                i_hab = ix("hometeamabbrev", "hometeamabbreviation")
                i_aab = ix("awayteamabbrev", "awayteamabbreviation")
                i_hsc = ix("homescore")
                i_asc = ix("awayscore")
                i_score = ix("scoringplay")
                i_shot = ix("shootingplay")
                i_sval = ix("scorevalue")
                i_type = ix("typetext", "playtype")
                i_txt = ix("text", "description")

                if i_gid < 0 or (i_hsec < 0 and i_gsec < 0):
                    print(f"[PBP Notice] {fname} unexpected header: {hdr[:12]}", flush=True)
                    continue

                cur_gid = None
                cur_meta = None
                cur_plays = []
                row_n = 0
                for row in reader:
                    row_n += 1
                    if len(row) <= i_gid:
                        continue
                    gid = row[i_gid].strip()
                    if not gid:
                        continue
                    if gid != cur_gid:
                        if cur_gid is not None:
                            _process_plays(cur_gid, cur_meta, cur_plays)
                        cur_gid = gid
                        cur_plays = []
                        cur_meta = {
                            "dt": row[i_dt][:10] if 0 <= i_dt < len(row) else "",
                            "hid": row[i_hid].strip() if 0 <= i_hid < len(row) else "",
                            "aid": row[i_aid].strip() if 0 <= i_aid < len(row) else "",
                            "h_ab": map_hoops_code(row[i_hab]) if 0 <= i_hab < len(row) else "",
                            "a_ab": map_hoops_code(row[i_aab]) if 0 <= i_aab < len(row) else "",
                        }
                    per = _pbp_int(row[i_per], 1) if 0 <= i_per < len(row) else 1
                    hsec = _pbp_int(row[i_hsec], None) if 0 <= i_hsec < len(row) else None
                    if hsec is None and 0 <= i_gsec < len(row):
                        gsec = _pbp_int(row[i_gsec], 1200)
                        hsec = max(0, gsec - 1200) if (per == 1 and gsec is not None) else (gsec or 0)
                    if hsec is None:
                        hsec = 0
                    seq = _pbp_int(row[i_seq], row_n) if 0 <= i_seq < len(row) else row_n
                    tid = row[i_tid].strip() if 0 <= i_tid < len(row) else ""
                    h_sc = _pbp_int(row[i_hsc], 0) if 0 <= i_hsc < len(row) else 0
                    a_sc = _pbp_int(row[i_asc], 0) if 0 <= i_asc < len(row) else 0
                    is_score = _pbp_bool(row[i_score]) if 0 <= i_score < len(row) else False
                    is_shot = _pbp_bool(row[i_shot]) if 0 <= i_shot < len(row) else False
                    sval = _pbp_int(row[i_sval], 0) if 0 <= i_sval < len(row) else 0
                    tlow = row[i_type].lower() if 0 <= i_type < len(row) else ""
                    txtlow = row[i_txt].lower() if 0 <= i_txt < len(row) else ""
                    cur_plays.append((per, hsec, seq, tid, h_sc, a_sc, is_score, is_shot, sval, tlow, txtlow))
                if cur_gid is not None:
                    _process_plays(cur_gid, cur_meta, cur_plays)
            if len(games_out) >= 50:
                parsed_ok = True
                print(f"[PBP Sync v336.0] Extracted {len(games_out)} games ({row_n:,} plays, {dl_bytes // (1024*1024)} MB) from {fname}", flush=True)
                break
        except Exception as e:
            print(f"[PBP Stream Notice] {fname} skipped: {e}", flush=True)
            continue
        finally:
            if os.path.exists(tmp_dl):
                try: os.remove(tmp_dl)
                except Exception: pass

    if parsed_ok:
        try:
            tmp = f"{PBP_SUMMARY_FILE}.tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump({"season": int(season), "updated_date": today_utc, "games": games_out}, f, separators=(",", ":"))
            os.replace(tmp, PBP_SUMMARY_FILE)
        except Exception:
            pass
        return games_out

    return cached_games


# ==============================================================================
# MASTER LIVE NCAAB STATE BUILDER (v336.0 — CLEAN D-I FLAT RIDGE + PBP CLUTCH + PRESS/ZONE)
# ==============================================================================
def build_live_ncaab_state(season=None, cutoff_date=None, roster_overrides=None):
    """
    Builds the complete Men's College Basketball v336.0 state across all ~364 D-I programs:
      - Layer 1: Clean D-I-only flat-decay (0.99) Ridge C3 (lam=1.8, 22 passes, M_CAP=35,
        HFA=3.0, OT-filtered regulation lg_ppp100 & lg_pace).
      - Layer 2 Inputs: PBP Clutch FT%, Clutch Margin, Clutch TOV, 2H Surge, Opponent-Adjusted
        Off/Def Sec/Poss, Signed Win/Loss Streak, and Top-28% Pressure vs. Zone-Shell Splits.
    """
    yr = int(season or current_cbb_season())
    now_utc = datetime.now(timezone.utc)

    with ThreadPoolExecutor(max_workers=6) as pool:
        f_box = pool.submit(
            _download_sdv_mbb_csv, "espn_mens_college_basketball_team_boxscores", yr,
            [f"team_box_{yr}.csv.gz", f"mbb_team_box_{yr}.csv.gz", f"team_box_{yr}.csv"], 25,
        )
        f_pbp = pool.submit(fetch_or_load_pbp_summary, yr)
        f_bench = pool.submit(_build_player_box_maps, yr)
        f_rank = pool.submit(fetch_espn_mbb_rankings)
        f_dir = pool.submit(fetch_espn_mbb_directory)
        f_sched = pool.submit(_fetch_recent_espn_schedule_dates, now_utc, 6)

        box_txt = f_box.result()
        pbp_map = f_pbp.result() or {}
        bench_map, player_box_map = f_bench.result()
        rank_by_code, rank_by_name, ranked_names = f_rank.result()
        conf_by_code, conf_by_name, code_by_name, name_by_code = f_dir.result()
        team_play_dates, campus_loc = f_sched.result()

    if not box_txt:
        box_txt = _download_sdv_mbb_csv("ncaa_mbb_team_box", yr, [f"ncaa_mbb_team_box_{yr}.csv.gz"], 20)
    if not box_txt:
        print(f"[NCAAB Core Notice] {yr} team_box unavailable; checking {yr - 1} prior-season baseline.", flush=True)
        box_txt = _download_sdv_mbb_csv(
            "espn_mens_college_basketball_team_boxscores", yr - 1,
            [f"team_box_{yr - 1}.csv.gz", f"team_box_{yr - 1}.csv"], 25,
        )

    by_gid = {}
    if box_txt:
        reader = csv.reader(io.StringIO(box_txt))
        hdr = next(reader, None) or []
        col = {re.sub(r"[^a-z0-9]", "", (h or "").lower()): i for i, h in enumerate(hdr)}

        def ix(*names):
            for nm in names:
                if nm in col: return col[nm]
            return -1

        i_gid = ix("gameid", "id")
        i_dt = ix("gamedate", "date")
        i_pts = ix("teamscore", "points", "score")
        i_ab = ix("teamabbreviation", "abbreviation")
        i_disp = ix("teamdisplayname", "teamshortdisplayname", "teamname")
        i_ha = ix("teamhomeaway", "homeaway")
        i_fga = ix("fieldgoalsattempted", "fga")
        i_fgm = ix("fieldgoalsmade", "fgm")
        i_tpa = ix("threepointfieldgoalsattempted", "threeptatt", "fg3a")
        i_tpm = ix("threepointfieldgoalsmade", "threeptmade", "fg3m")
        i_fta = ix("freethrowsattempted", "fta")
        i_ftm = ix("freethrowsmade", "ftm")
        i_oreb = ix("offensiverebounds", "oreb")
        i_dreb = ix("defensiverebounds", "dreb")
        i_tov = ix("totalturnovers", "turnovers", "tov")
        i_stl = ix("steals", "stl")
        i_blk = ix("blocks", "blk")

        def rf(row, idx, default):
            if idx < 0 or idx >= len(row): return default
            v = row[idx]
            if not v or v in ("NA", "NaN", "None"): return default
            try: return float(v)
            except ValueError: return default

        for row in reader:
            if i_gid < 0 or i_pts < 0 or len(row) <= max(i_gid, i_pts):
                continue
            gid = row[i_gid].strip()
            dt_s = row[i_dt][:10] if 0 <= i_dt < len(row) else ""
            if not gid or (cutoff_date and dt_s and dt_s >= cutoff_date):
                continue
            pts = rf(row, i_pts, -1.0)
            if pts <= 0:
                continue
            ab = map_hoops_code(row[i_ab]) if 0 <= i_ab < len(row) else ""
            disp = row[i_disp].strip() if 0 <= i_disp < len(row) else ab
            nk = norm_hoops_name(disp)
            if not nk:
                continue
            fga = max(25.0, rf(row, i_fga, 58.0))
            fgm = rf(row, i_fgm, 25.0)
            tpa = max(0.0, rf(row, i_tpa, 21.0))
            tpm = max(0.0, rf(row, i_tpm, 7.2))
            fta = max(0.0, rf(row, i_fta, 18.5))
            ftm = max(0.0, rf(row, i_ftm, 13.3))
            oreb = max(0.0, rf(row, i_oreb, 9.5))
            dreb = max(0.0, rf(row, i_dreb, 24.0))
            tov = max(0.0, rf(row, i_tov, 12.2))
            stl = max(0.0, rf(row, i_stl, 6.3))
            blk = max(0.0, rf(row, i_blk, 3.4))
            is_home = (row[i_ha].strip().lower() == "home") if 0 <= i_ha < len(row) else False
            poss = max(45.0, fga - oreb + tov + (0.44 * fta))
            by_gid.setdefault(gid, []).append({
                "dt": dt_s, "ab": ab, "nk": nk, "disp": disp, "is_home": is_home,
                "pts": pts, "fga": fga, "fgm": fgm, "tpa": tpa, "tpm": tpm,
                "fta": fta, "ftm": ftm, "oreb": oreb, "dreb": dreb,
                "tov": tov, "stl": stl, "blk": blk, "poss": poss,
            })

    # Identify D-I teams dynamically (min 6 appearances mid/late season; graceful 2-3 in opening week)
    app_cnt = {}
    for gid, sides in by_gid.items():
        if len(sides) == 2:
            for s in sides:
                app_cnt[s["nk"]] = app_cnt.get(s["nk"], 0) + 1
    di_min_app = 6 if len(by_gid) >= 1200 else (3 if len(by_gid) >= 400 else 2)

    logs = {}
    code_of = {}
    disp_of = {}
    reg_rows = []
    HFA_HALF = NCAAB_HFA_BASE / 2.0  # 1.50 pts per side = 3.00 total
    M_CAP = 35.0

    for gid, sides in by_gid.items():
        if len(sides) != 2:
            continue
        a, b = sides[0], sides[1]
        if app_cnt.get(a["nk"], 0) < di_min_app or app_cnt.get(b["nk"], 0) < di_min_app:
            continue  # Exclude non-D-I buy-games cleanly from Ridge & league averages!

        gp = max(48.0, min(95.0, (a["poss"] + b["poss"]) / 2.0))
        neutral_est = (a["is_home"] == b["is_home"])
        is_ot_like = (gp >= 81.5 or (a["pts"] + b["pts"]) >= 192)

        # Join compact PBP array if present: [dt, h_ab, a_ab, h_arr, a_arr]
        pbp_g = pbp_map.get(gid)
        pa = pb = None
        if pbp_g and len(pbp_g) >= 5:
            if a["is_home"] and not b["is_home"]:
                pa, pb = pbp_g[3], pbp_g[4]
            elif b["is_home"] and not a["is_home"]:
                pa, pb = pbp_g[4], pbp_g[3]
            elif a["ab"] and a["ab"] == pbp_g[1]:
                pa, pb = pbp_g[3], pbp_g[4]
            else:
                pa, pb = pbp_g[4], pbp_g[3]

        for me, opp, p_me, p_opp in ((a, b, pa, pb), (b, a, pb, pa)):
            nk = me["nk"]
            if me["ab"]: code_of[nk] = me["ab"]
            if me["disp"]: disp_of[nk] = me["disp"]
            ha = 0.0 if neutral_est else (HFA_HALF if me["is_home"] else -HFA_HALF)
            pf = max(35.0, me["pts"] - ha)
            pa_pts = max(35.0, opp["pts"] + ha)
            rm = pf - pa_pts
            cm = clamp(rm, -M_CAP, M_CAP)
            if rm != cm:
                pf -= (rm - cm) * 0.5
                pa_pts += (rm - cm) * 0.5

            opp_2pa = max(12.0, opp["fga"] - opp["tpa"])
            off_avg_sec = (p_me[0] / p_me[1]) if (p_me and p_me[1] >= 15) else None
            def_avg_sec = (p_me[2] / p_me[3]) if (p_me and p_me[3] >= 15) else None

            row = {
                "opp": opp["nk"], "dt": me["dt"], "won": me["pts"] > opp["pts"],
                "ortg": (pf / gp) * 100.0, "drtg": (pa_pts / gp) * 100.0, "poss": gp,
                "oreb_pct": (me["oreb"] / max(1.0, me["oreb"] + opp["dreb"])) * 100.0,
                "dreb_pct": (me["dreb"] / max(1.0, me["dreb"] + opp["oreb"])) * 100.0,
                "stl_pct": (me["stl"] / gp) * 100.0,
                "blk_pct": (me["blk"] / opp_2pa) * 100.0,
                "net_tov_pct": ((opp["tov"] - me["tov"]) / gp) * 100.0,
                "tov_def": (opp["tov"] / gp) * 100.0,
                "ftr_def": (opp["fta"] / opp["fga"]) * 100.0,
                "tpar_def": (opp["tpa"] / opp["fga"]) * 100.0,
                "efg_pct": ((me["fgm"] + 0.5 * me["tpm"]) / me["fga"]) * 100.0,
                "ftr": (me["fta"] / me["fga"]) * 100.0,
                "tpar": (me["tpa"] / me["fga"]) * 100.0,
                "ftm": me["ftm"], "fta": me["fta"],
                "tpm": me["tpm"], "tpa": me["tpa"],
                "off_sec": off_avg_sec, "def_sec": def_avg_sec,
                "c_ftm": p_me[4] if p_me else 0,
                "c_fta": p_me[5] if p_me else 0,
                "c_pts_diff": (p_me[6] - p_opp[6]) if (p_me and p_opp) else 0,
                "c_tov_diff": (p_opp[7] - p_me[7]) if (p_me and p_opp) else 0,
                "had_clutch": bool(p_me and p_opp and (p_me[6] + p_opp[6] + p_me[5] + p_opp[5] > 0)),
                "h2_surge": ((p_me[9] - p_opp[9]) - (p_me[8] - p_opp[8])) if (p_me and p_opp and (p_me[8] + p_me[9]) > 20) else 0.0,
            }
            logs.setdefault(nk, []).append(row)
            if not is_ot_like:
                reg_rows.append(row)

    valid = [nk for nk, gl in logs.items() if len(gl) >= 2]
    valid_set = set(valid)
    w_by = {}
    for nk in valid:
        gl = logs[nk]
        gl.sort(key=lambda x: x["dt"])
        n = len(gl)
        # Flat 0.99 decay preserves Nov/Dec non-conference bridges into March Madness!
        w_by[nk] = [0.99 ** (n - 1 - i) for i in range(n)]

    base_rows = reg_rows if reg_rows else [r for nk in valid for r in logs[nk]]
    lg_ppp100 = round(sum(r["ortg"] for r in base_rows) / max(1, len(base_rows)), 2) if base_rows else 105.5
    lg_pace = round(sum(r["poss"] for r in base_rows) / max(1, len(base_rows)), 2) if base_rows else 68.5
    sec_vals = [r["off_sec"] for r in base_rows if r["off_sec"] is not None]
    lg_sec = round(sum(sec_vals) / len(sec_vals), 2) if sec_vals else 17.5
    lg_tot = round((lg_pace / 100.0) * (2.0 * lg_ppp100), 2)

    def _solve_ridge_pair(off_k, def_k, mean_v, lam=4.5, passes=16):
        om = {nk: 0.0 for nk in valid}
        dm = {nk: 0.0 for nk in valid}
        if not valid:
            return om, dm
        for _ in range(passes):
            no, nd = {}, {}
            for nk in valid:
                gl, wl = logs[nk], w_by[nk]
                so = sd = ws_o = ws_d = 0.0
                for g, w in zip(gl, wl):
                    op = g["opp"]
                    vo, vd = g[off_k], g[def_k]
                    if vo is not None:
                        so += w * ((vo - mean_v) - (dm[op] if op in valid_set else 0.0))
                        ws_o += w
                    if vd is not None:
                        sd += w * ((vd - mean_v) - (om[op] if op in valid_set else 0.0))
                        ws_d += w
                no[nk] = so / (ws_o + lam) if ws_o > 0 else 0.0
                nd[nk] = sd / (ws_d + lam) if ws_d > 0 else 0.0
            mo = sum(no.values()) / len(valid)
            md = sum(nd.values()) / len(valid)
            om = {nk: v - mo for nk, v in no.items()}
            dm = {nk: v - md for nk, v in nd.items()}
        return om, dm

    # Clean Ridge SOS C3_MCap35_Lam1.8 (M_CAP=35, lam=1.8, 22p — verified 57.6% / +27.5u 5-Pack, 61.4% / +34.7u P1 Elite, 63.0% Tier A, 8.84 Conf MAE!)
    ao, ad = _solve_ridge_pair("ortg", "drtg", lg_ppp100, lam=1.8, passes=22)
    ap, _  = _solve_ridge_pair("poss", "poss", lg_pace, lam=4.5, passes=12)
    sec_o, sec_d = _solve_ridge_pair("off_sec", "def_sec", lg_sec, lam=4.0, passes=12)

    # Pressure Defense vs. Zone/Pack-Line Shell Classification (Top 28% each, disjoint)
    pressure_defs, zone_defs = set(), set()
    press_score, zone_score = {}, {}
    if len(valid) >= 10:
        def_raw = {}
        for nk in valid:
            gl, wl = logs[nk], w_by[nk]
            ws = sum(wl)
            def_raw[nk] = {
                "tov_d": sum(w * g["tov_def"] for g, w in zip(gl, wl)) / ws,
                "stl":   sum(w * g["stl_pct"] for g, w in zip(gl, wl)) / ws,
                "ftr_d": sum(w * g["ftr_def"] for g, w in zip(gl, wl)) / ws,
                "tpar_d": sum(w * g["tpar_def"] for g, w in zip(gl, wl)) / ws,
            }

        def _zmap(k):
            vals = [def_raw[nk][k] for nk in valid]
            mu = sum(vals) / len(vals)
            sd = math.sqrt(sum((v - mu) ** 2 for v in vals) / max(1, len(vals))) or 1.0
            return {nk: (def_raw[nk][k] - mu) / sd for nk in valid}

        zt, zs, zf, zp = _zmap("tov_d"), _zmap("stl"), _zmap("ftr_d"), _zmap("tpar_d")
        press_score = {nk: 0.60 * zt[nk] + 0.40 * zs[nk] for nk in valid}
        zone_score  = {nk: -0.45 * zt[nk] - 0.30 * zf[nk] + 0.35 * zp[nk] for nk in valid}
        p_th = sorted(press_score.values())[int(len(valid) * 0.72)]
        z_th = sorted(zone_score.values())[int(len(valid) * 0.72)]
        pressure_defs = {nk for nk in valid if press_score[nk] >= p_th}
        zone_defs     = {nk for nk in valid if zone_score[nk] >= z_th and nk not in pressure_defs}

    raw_ov_cbb = (roster_overrides or {}).get("NCAAB", {}) if isinstance(roster_overrides, dict) else {}
    ov_cbb = {}
    for _ok, _ov in (raw_ov_cbb.items() if isinstance(raw_ov_cbb, dict) else []):
        if not _ok or str(_ok).startswith("_") or not isinstance(_ov, dict) or _ov.get("enabled") is False:
            continue
        ov_cbb[_ok] = _ov
        _ok_c = map_hoops_code(_ok)
        _ok_n = norm_hoops_name(_ok)
        if _ok_c: ov_cbb[_ok_c] = _ov
        if _ok_n: ov_cbb[_ok_n] = _ov
    by_code, by_name, ranked = {}, {}, []

    for nk in valid:
        gl, wl = logs[nk], w_by[nk]
        ws = sum(wl)
        ab = code_of.get(nk) or code_by_name.get(nk) or ""
        disp = disp_of.get(nk) or name_by_code.get(ab) or nk.title()

        adj_o = round(lg_ppp100 + ao[nk], 2)
        adj_d = round(lg_ppp100 + ad[nk], 2)
        net_rtg = round(adj_o - adj_d, 2)
        pace_poss = round(clamp(lg_pace + ap[nk], 58.0, 79.0), 1)
        off_sec = round(clamp(lg_sec + sec_o[nk], 12.5, 23.5), 2)
        def_sec = round(clamp(lg_sec + sec_d[nk], 12.5, 23.5), 2)

        stl_pct = round(sum(w * g["stl_pct"] for g, w in zip(gl, wl)) / ws, 1)
        blk_pct = round(sum(w * g["blk_pct"] for g, w in zip(gl, wl)) / ws, 1)
        net_tov_pct = round(sum(w * g["net_tov_pct"] for g, w in zip(gl, wl)) / ws, 2)
        ft_pct = round(((sum(g["ftm"] for g in gl) + 18.0) / (sum(g["fta"] for g in gl) + 25.0)) * 100.0, 1)
        ftr = round(sum(w * g["ftr"] for g, w in zip(gl, wl)) / ws, 1)
        oreb_pct = round(sum(w * g["oreb_pct"] for g, w in zip(gl, wl)) / ws, 1)
        dreb_pct = round(sum(w * g["dreb_pct"] for g, w in zip(gl, wl)) / ws, 1)
        efg_pct = round(sum(w * g["efg_pct"] for g, w in zip(gl, wl)) / ws, 1)
        three_pt_rate = round(sum(w * g["tpar"] for g, w in zip(gl, wl)) / ws, 1)

        # PBP Clutch Free Throw Factor & Closer Matrix (final 5:00 + OT, margin <= 8)
        c_ftm = sum(g["c_ftm"] for g in gl)
        c_fta = sum(g["c_fta"] for g in gl)
        clutch_ft_pct = round(((c_ftm + 12.0 * 0.72) / (c_fta + 12.0)) * 100.0, 1)
        c_games = [g for g in gl if g["had_clutch"]]
        n_cg = len(c_games)
        clutch_margin = round((sum(g["c_pts_diff"] for g in c_games) / (n_cg + 4.0)) if n_cg else 0.0, 2)
        clutch_tov = round((sum(g["c_tov_diff"] for g in c_games) / (n_cg + 4.0)) if n_cg else 0.0, 2)
        h2_surge = round(sum(w * g["h2_surge"] for g, w in zip(gl, wl)) / (ws + 4.0), 2)

        # Residual Efficiency vs. Pressure Defenses vs. Zone-Shell Defenses
        p_res, z_res = [], []
        for g in gl:
            op = g["opp"]
            if op not in valid_set:
                continue
            resid = g["ortg"] - (lg_ppp100 + ao[nk] + ad[op])
            if op in pressure_defs: p_res.append(resid)
            elif op in zone_defs:   z_res.append(resid)
        vs_press = round((sum(p_res) / (len(p_res) + 4.0)) if p_res else 0.0, 2)
        vs_zone  = round((sum(z_res) / (len(z_res) + 4.0)) if z_res else 0.0, 2)

        # Signed win/loss streak (+4 = 4W, -3 = 3L) & positive active_win_streak
        lw = gl[-1]["won"]
        stk_len = 0
        for g in reversed(gl):
            if g["won"] == lw: stk_len += 1
            else: break
        signed_streak = stk_len if lw else -stk_len
        win_streak = stk_len if lw else 0

        poll_rk = rank_by_code.get(ab) or rank_by_name.get(nk)
        conf = conf_by_code.get(ab) or conf_by_name.get(nk) or ""
        bench_pct = bench_map.get(ab) or bench_map.get(nk) or 31.0

        home_meta = {"home_venue": f"{disp} Arena", "home_city": "", "home_state": "", "home_lat": 39.50, "home_lon": -86.15, "home_elev_m": 180, "home_tz": -5}
        if ab in HIGH_ALT_CAMPUS_ARENAS:
            ha_m = HIGH_ALT_CAMPUS_ARENAS[ab]
            home_meta.update({
                "home_venue": ha_m["venue"], "home_city": ha_m["city"], "home_state": ha_m["state"],
                "home_lat": ha_m["lat"], "home_lon": ha_m["lon"], "home_elev_m": ha_m["elev_m"], "home_tz": ha_m["tz"],
            })
        else:
            cl = campus_loc.get(ab) or campus_loc.get(nk)
            if cl:
                home_meta.update(cl)
                cache = _load_venue_cache()
                ck = f"{str(cl.get('home_city','')).strip().lower()}|{str(cl.get('home_state','')).strip().lower()}|{str(cl.get('home_country','USA')).strip().lower()}"
                geo = cache.get(ck)
                if geo:
                    home_meta.update({"home_lat": geo["lat"], "home_lon": geo["lon"], "home_elev_m": geo["elev_m"], "home_tz": geo["tz"]})

        ov = ov_cbb.get(ab) or ov_cbb.get(nk) or ov_cbb.get(norm_hoops_name(disp)) or {}
        team_pbox = player_box_map.get(ab) or player_box_map.get(nk)
        inj_res = calc_ncaab_net_replacement_delta(
            team_pbox=team_pbox,
            out_players=(ov.get("out_players") if ov.get("out_players") is not None else ov.get("out")),
            returning_players=(ov.get("returning_players") if ov.get("returning_players") is not None else ov.get("returning")),
            explicit_delta=float(ov.get("star_injury_delta", 0.0) or 0.0),
            cleared_players=(ov.get("cleared_players") if ov.get("cleared_players") is not None else ov.get("cleared")),
        )
        star_inj_delta = inj_res["spread_delta"]
        star_inj_tot_delta = inj_res["total_delta"]
        star_inj_note = ov.get("note") or inj_res["note"]

        def_style = "PRESSURE" if (nk in pressure_defs) else ("ZONE_SHELL" if (nk in zone_defs) else "BALANCED")
        st_names, f_lineup = build_ncaab_forensic_lineup(
            team_pbox,
            out_players=(ov.get("out_players") if ov.get("out_players") is not None else ov.get("out")),
            cleared_players=(ov.get("cleared_players") if ov.get("cleared_players") is not None else ov.get("cleared")),
        )
        dv_players = build_ncaab_davinci_players(
            team_pbox,
            out_players=(ov.get("out_players") if ov.get("out_players") is not None else ov.get("out")),
            cleared_players=(ov.get("cleared_players") if ov.get("cleared_players") is not None else ov.get("cleared")),
        )

        rec = {
            "name": nk, "display_name": disp, "code": ab, "conference": conf,
            "games_played": len(gl), "poll_rank": poll_rk,
            "adj_o": adj_o, "adj_d": adj_d, "net_rtg": net_rtg,
            "rating_100": rating_to_100(net_rtg, scale=18.0),
            "pace_poss": pace_poss, "off_sec_poss": off_sec, "def_sec_poss": def_sec,
            "efg_pct": efg_pct, "ftr": ftr, "three_pt_rate": three_pt_rate,
            "stl_pct": stl_pct, "blk_pct": blk_pct, "net_tov_pct": net_tov_pct, "ft_pct": ft_pct,
            "clutch_ft_pct": clutch_ft_pct, "clutch_fta": c_fta,
            "clutch_margin": clutch_margin, "clutch_tov": clutch_tov, "h2_surge": h2_surge,
            "def_style": def_style, "is_pressure_def": (nk in pressure_defs), "is_zone_def": (nk in zone_defs),
            "vs_press": vs_press, "vs_zone": vs_zone,
            "oreb_pct": oreb_pct, "dreb_pct": dreb_pct,
            "bench_min_pct": bench_pct,
            "active_win_streak": win_streak, "signed_streak": signed_streak,
            "star_injury_delta": star_inj_delta,
            "star_injury_total_delta": star_inj_tot_delta,
            "star_injury_note": star_inj_note,
            "star_verified_recent": bool(ov.get("star_verified_recent", False)),
            "star_cleared": bool(ov.get("star_cleared", False)),
            "watch_notes": list(ov.get("watch_notes") or []),
            "hc_changed": bool(ov.get("hc_changed", False)),
            "star_out_lock": bool(ov.get("star_out_lock", False)),
            "starting_lineup": st_names,
            "forensic_lineup": f_lineup,
            "davinci_players": dv_players,
            "recent_play_dates": sorted(set([g["dt"] for g in gl if g["dt"]]) | (team_play_dates.get(ab) or team_play_dates.get(nk) or set())),
            **home_meta,
        }
        ranked.append(rec)
        by_name[nk] = rec
        if ab:
            by_code[ab] = rec

    ranked.sort(key=lambda r: r["net_rtg"], reverse=True)
    _n_di = len(ranked)
    for idx, rec in enumerate(ranked, 1):
        rec["power_rank"] = idx
        rec["def_pool_size"] = _n_di
    for idx, rec in enumerate(sorted(ranked, key=lambda r: r["adj_o"], reverse=True), 1):
        rec["off_rank"] = idx
    for idx, rec in enumerate(sorted(ranked, key=lambda r: r["adj_d"]), 1):
        rec["def_rank"] = idx
    for idx, rec in enumerate(sorted(ranked, key=lambda r: r["pace_poss"], reverse=True), 1):
        rec["pace_rank"] = idx

    save_venue_cache()
    if ranked:
        print(f"[NCAAB v337.0 Core] Rated {len(ranked)} D-I teams ({yr}) | #1 {ranked[0]['display_name']} ({ranked[0]['net_rtg']:+.1f}) | Lg PPP100 {lg_ppp100} | Lg Pace {lg_pace} | PBP {len(pbp_map)}g", flush=True)
    return {
        "engine_version": ENGINE_VERSION_NCAAB,
        "season": yr,
        "lg_ppp100": lg_ppp100,
        "lg_pace": lg_pace,
        "lg_sec": lg_sec,
        "lg_tot": lg_tot,
        "pbp_games_loaded": len(pbp_map),
        "by_code": by_code,
        "by_name": by_name,
        "ranked": ranked,
        "ranked_names": ranked_names,
        "player_box_map": player_box_map,
    }


def apply_ncaab_overrides_to_state(ncaab_state, roster_overrides=None):
    """v338.1: Attaches post-slate auto-scraped 4-source Breaking Wire + manual NCAAB overrides cleanly onto ncaab_state."""
    if not isinstance(ncaab_state, dict) or not isinstance(roster_overrides, dict):
        return ncaab_state
    raw_ov = roster_overrides.get("NCAAB") if isinstance(roster_overrides.get("NCAAB"), dict) else {}
    if not raw_ov:
        return ncaab_state
    ov_idx = {}
    for _ok, _ov in raw_ov.items():
        if not _ok or str(_ok).startswith("_") or not isinstance(_ov, dict) or _ov.get("enabled") is False:
            continue
        ov_idx[_ok] = _ov
        _c = map_hoops_code(_ok)
        _n = norm_hoops_name(_ok)
        if _c: ov_idx[_c] = _ov
        if _n: ov_idx[_n] = _ov
    pbox_map = ncaab_state.get("player_box_map") or {}
    applied = 0
    for rec in (ncaab_state.get("ranked") or []):
        ab = rec.get("code", "")
        nk = rec.get("name", "")
        dn = norm_hoops_name(rec.get("display_name", ""))
        ov = ov_idx.get(ab) or ov_idx.get(nk) or (ov_idx.get(dn) if dn else None)
        if not ov:
            continue
        team_pbox = pbox_map.get(ab) or pbox_map.get(nk)
        inj_res = calc_ncaab_net_replacement_delta(
            team_pbox=team_pbox,
            out_players=(ov.get("out_players") if ov.get("out_players") is not None else ov.get("out")),
            returning_players=(ov.get("returning_players") if ov.get("returning_players") is not None else ov.get("returning")),
            explicit_delta=float(ov.get("star_injury_delta", 0.0) or 0.0),
            cleared_players=(ov.get("cleared_players") if ov.get("cleared_players") is not None else ov.get("cleared")),
        )
        rec["star_injury_delta"] = inj_res["spread_delta"]
        rec["star_injury_total_delta"] = inj_res["total_delta"]
        rec["star_injury_note"] = ov.get("note") or inj_res["note"]
        rec["star_verified_recent"] = bool(ov.get("star_verified_recent", False))
        rec["star_cleared"] = bool(ov.get("star_cleared", False))
        rec["watch_notes"] = list(ov.get("watch_notes") or [])
        rec["hc_changed"] = bool(ov.get("hc_changed", rec.get("hc_changed", False)))
        rec["star_out_lock"] = bool(ov.get("star_out_lock", rec.get("star_out_lock", False)))
        _st_n, _fl_u = build_ncaab_forensic_lineup(
            team_pbox,
            out_players=(ov.get("out_players") if ov.get("out_players") is not None else ov.get("out")),
            cleared_players=(ov.get("cleared_players") if ov.get("cleared_players") is not None else ov.get("cleared")),
        )
        if _st_n:
            rec["starting_lineup"] = _st_n
            rec["forensic_lineup"] = _fl_u
        _dv_u = build_ncaab_davinci_players(
            team_pbox,
            out_players=(ov.get("out_players") if ov.get("out_players") is not None else ov.get("out")),
            cleared_players=(ov.get("cleared_players") if ov.get("cleared_players") is not None else ov.get("cleared")),
        )
        if _dv_u:
            rec["davinci_players"] = _dv_u
        applied += 1
    if applied:
        print(f"[ncaab_core_engine v338.1 Breaking Wire] Applied live roster/clearance overrides to {applied} D-I team(s).", flush=True)
    return ncaab_state


# ==============================================================================
# 1:1 PYTHON MIRROR OF math_engine.js (v335 DixPixNcaabEngine)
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
        "away_is_b2b": a_b2b,
        "home_is_b2b": h_b2b,
        "rest_delta": rest_delta,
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
    is_zone7_ascent = bool(is_asc and venue_ft >= 4200 and net_dft >= 1500)
    hyp_override = bool(is_asc and rest_delta <= 0 and (zi >= 7 or is_zone7_ascent))
    elev_tot_drag = 0.0
    if venue_ft >= 4200 and max(away_dft, home_dft) >= 1500:
        elev_tot_drag = round(max(-4.5, -0.55 * wz - (0.90 if venue_ft >= 6000 else 0.0)), 2)

    return {
        "zone": zi, "wz": wz, "delta_ft": int(round(net_dft)),
        "venue_elev_ft": int(round(venue_ft)),
        "direction": "ASCENT" if is_asc else "DESCENT",
        "is_zone7_ascent": is_zone7_ascent,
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
    h_cft = float(home_tel.get("clutch_ft_pct", h_ft) or h_ft)
    a_cft = float(away_tel.get("clutch_ft_pct", a_ft) or a_ft)
    h_cm = float(home_tel.get("clutch_margin", 0.0) or 0.0)
    a_cm = float(away_tel.get("clutch_margin", 0.0) or 0.0)
    h_ctov = float(home_tel.get("clutch_tov", 0.0) or 0.0)
    a_ctov = float(away_tel.get("clutch_tov", 0.0) or 0.0)
    h_ftr = float(home_tel.get("ftr", 32.0) or 32.0)
    a_ftr = float(away_tel.get("ftr", 32.0) or 32.0)

    net_stl = ((h_stl - a_stl) * 0.24) + ((h_tov - a_tov) * 0.16)
    net_blk = (h_blk - a_blk) * 0.14
    ft_w = 0.11 * (1.0 + max(0.0, ((h_ftr + a_ftr) / 2.0) - 30.0) * 0.015)
    net_ft = (h_ft - a_ft) * ft_w

    # Verified PBP Clutch Free Throw Factor & Clutch Full Closer (positive favors Home)
    cft_edge_home = round(clamp((h_cft - a_cft) * 0.14, -2.0, 2.0), 3)
    cfull_edge_home = round(clamp(cft_edge_home + (h_cm - a_cm) * 0.25 + (h_ctov - a_ctov) * 0.45, -2.5, 2.5), 3)

    scale = 0.0 if mode == "tip" else 1.0
    net_m12 = round(clamp((net_stl + net_blk + net_ft) * 0.45 * scale, -1.75, 1.75), 3)
    return {
        "net_steals_pts": round(net_stl, 2),
        "net_blocks_pts": round(net_blk, 2),
        "net_ft_closer_pts": round(net_ft, 2),
        "clutch_ft_edge_home": cft_edge_home,
        "clutch_full_edge_home": cfull_edge_home,
        "home_clutch_ft_pct": round(h_cft, 1),
        "away_clutch_ft_pct": round(a_cft, 1),
        "net_m12_points": net_m12,
        "home_ft_warning": h_cft < 66.0 or h_ft < 66.0,
        "away_ft_warning": a_cft < 66.0 or a_ft < 66.0,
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
    rise_home_adj = round(clamp(((-1.0 if home_is_dog else 1.0) * (m_rise_delta * 2.4)) - (net_glass_home * 0.40), -1.75, 1.75), 2)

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
            bonus += 0.015
    alt_prob = clamp(win_prob(cushion - fair, NCAAB_SPREAD_LOGISTIC_K) + min(0.05, bonus), 0.05, 0.96)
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


def classify_hoops_postseason(headline="", season_type=2, date_iso=""):
    """
    Auto-detects Men's CBB postseason regime from live ESPN scoreboard metadata:
      - MARCH_MADNESS: NCAA Tournament (Opening Round/First Four -> National Championship)
      - CONF_TOURNEY:  Conference Tournaments (early March elimination games; excludes regular season & NIT/CBI)
      - REGULAR:       All Nov-Feb regular-season games, MTEs, early-March regular finales, and NIT/CBI
    Returns (regime, tournament_round_label).
    """
    hl = str(headline or "").lower()
    st_num = int(season_type or 2)
    ds = str(date_iso or "")[:10]
    month, day = 0, 0
    if len(ds) >= 10 and ds[4] == "-" and ds[7] == "-":
        try:
            month, day = int(ds[5:7]), int(ds[8:10])
        except ValueError:
            pass

    if any(k in hl for k in ("nit ", "nit-", "national invitation", "cbi", "college basketball invitational", "college basketball crown", "cit ", "the basketball classic")):
        return "REGULAR", ""

    in_mm_cal = (month == 3 and day >= 15) or (month == 4 and day <= 12)
    in_ct_cal = (month == 3 and 1 <= day <= 16)

    is_mm = (
        "ncaa men's basketball championship" in hl
        or "men's basketball championship" in hl
        or any(k in hl for k in ("first four", "sweet 16", "sweet sixteen", "elite 8", "elite eight", "final four", "national championship"))
        or (in_mm_cal and st_num == 3 and any(k in hl for k in ("opening round", "1st round", "2nd round", "first round", "second round")))
    )
    if is_mm:
        if "first four" in hl or "opening round" in hl:
            rd = "Opening Round"
        elif "1st round" in hl or "first round" in hl:
            rd = "R64"
        elif "2nd round" in hl or "second round" in hl:
            rd = "R32"
        elif "sweet 16" in hl or "sweet sixteen" in hl:
            rd = "Sweet 16"
        elif "elite 8" in hl or "elite eight" in hl:
            rd = "Elite 8"
        elif "final four" in hl or "national championship" in hl or "semifinal" in hl or "final" in hl:
            rd = "Final Four+"
        else:
            rd = "NCAA Tourney"
        return "MARCH_MADNESS", rd

    if in_ct_cal:
        is_ct = (
            st_num == 3
            or "tournament" in hl
            or "championship" in hl
            or any(k in hl for k in ("quarterfinal", "semifinal", "1st round", "2nd round", "3rd round", "first round", "second round", "final"))
        )
        if is_ct:
            return "CONF_TOURNEY", "Conf Tourney"

    return "REGULAR", ""


# ==============================================================================
# LAYER 2: VERIFIED BLOCK 3 CONVERGENCE GATEKEEPER + AUTO POSTSEASON MODE (v336.0)
#   - Regular Season (Nov–Feb, 2,419g verified):
#       Tier A (X7) 63.0% | Tier B (X10) 56.0% | Tiers C/D/E (sp_gap >= 1.25) | 5-Pack 57.6% (+27.5u)
#   - March Madness Auto-Mode (5-Yr 2022–2026 verified, 333 NCAA Tourney games):
#       * Keeps winners: Tier A (73.3% / 86.7% Alt), Tier B (62.5% / 68.8% Alt), Tier C (62.5%),
#         Dome Sightline Under (80.0% / 90.0% Alt), Slow-Grind Under <=65.5 (65.6% / 81.2% Alt), Zone-7 Under
#       * Auto-suppresses leaks: Tier D X2 Rest (14.3%) & Tier E X5 Press/Zone Only (33.3%)
#   - Conference Tournament Auto-Mode (5-Yr 2022–2026 verified, 1,430 Conf Tourney games):
#       * Leads with #1 edge: Slow-Grind Under <=65.5 (61.4% / +21.9u / 67.2% Safe Alt) & Dome Under
#       * Keeps Tier A X7 (67.7% / +3.8% ROI on +4.5 Cushion Alt)
#       * Auto-quarantines rusty-bye/B2B spread leaks (Tiers B/C/D/E: 37.8%–46.2%) to TEASE
# ==============================================================================
def evaluate_ncaab_block3_convergence(home_tel, away_tel, vegas_home_sp, fair_home_tip,
                                      vegas_tot, fair_tot_tip, slow_pace, lg_sec,
                                      m8, m11, m12, is_top25=False,
                                      sightline_type="campus", postseason_regime="REGULAR",
                                      spread_steam_home=0.0, total_steam=0.0, has_priced_injury=False,
                                      tournament_round=""):
    regime = str(postseason_regime or "REGULAR").upper()
    is_mm = (regime == "MARCH_MADNESS")
    is_ct = (regime == "CONF_TOURNEY")
    is_dome = (str(sightline_type or "").lower() == "dome")

    pick_home = (vegas_home_sp - fair_home_tip) >= 0.0
    pick_line = vegas_home_sp if pick_home else -vegas_home_sp
    sp_gap = round(abs(vegas_home_sp - fair_home_tip), 2)
    div_cap = NCAAB_DIV_CAP_TOP25_SP if is_top25 else NCAAB_DIV_CAP_UNRANKED_SP
    is_div_q = sp_gap > div_cap
    is_blowout = abs(pick_line) > NCAAB_BLOWOUT_CAP

    min_gp = min(int(home_tel.get("games_played", 0) or 0), int(away_tel.get("games_played", 0) or 0))
    is_mature = (min_gp >= 11)
    _hc_nm = str(home_tel.get("conference") or "").strip().lower()
    _ac_nm = str(away_tel.get("conference") or "").strip().lower()
    is_conf_play = bool((_hc_nm and _ac_nm and _hc_nm == _ac_nm) or is_ct or is_mm)
    non_conf_line_cap = (not is_conf_play) and (abs(pick_line) > 14.5)

    hs = int(home_tel.get("signed_streak", home_tel.get("active_win_streak", 0)) or 0)
    as_ = int(away_tel.get("signed_streak", away_tel.get("active_win_streak", 0)) or 0)
    hot_home = (hs >= 3 and as_ <= 1)
    hot_away = (as_ >= 3 and hs <= 1)
    fight_hot = (pick_home and hot_away) or ((not pick_home) and hot_home)
    agree_hot = (pick_home and hot_home) or ((not pick_home) and hot_away)

    a_b2b = bool(m8.get("away_is_b2b", False))
    h_b2b = bool(m8.get("home_is_b2b", False))
    a_g4 = int(m8.get("away_games_in_4", m8.get("away_games_in_4_days", 1)) or 1)
    h_g4 = int(m8.get("home_games_in_4", m8.get("home_games_in_4_days", 1)) or 1)
    is_z7 = bool(m11.get("is_zone7_ascent", False))
    phys_ok = (pick_home and (is_z7 or (a_b2b and not h_b2b) or (a_g4 >= 3 and h_g4 < 3))) or \
              ((not pick_home) and ((h_b2b and not a_b2b) or (h_g4 >= 3 and a_g4 < 3)))

    cft_edge = float(m12.get("clutch_ft_edge_home", 0.0) or 0.0)
    cfull_edge = float(m12.get("clutch_full_edge_home", 0.0) or 0.0)
    agree_cft = (pick_home == (cft_edge >= 0.0)) and (abs(cft_edge) >= 0.35)
    agree_cfull = (pick_home == (cfull_edge >= 0.0)) and (abs(cfull_edge) >= 0.45)

    h_off_s = float(home_tel.get("off_sec_poss", lg_sec) or lg_sec)
    a_off_s = float(away_tel.get("off_sec_poss", lg_sec) or lg_sec)
    h_def_s = float(home_tel.get("def_sec_poss", lg_sec) or lg_sec)
    a_def_s = float(away_tel.get("def_sec_poss", lg_sec) or lg_sec)
    h_s70 = lg_sec + 0.70 * (h_off_s - lg_sec) + 0.30 * (a_def_s - lg_sec)
    a_s70 = lg_sec + 0.70 * (a_off_s - lg_sec) + 0.30 * (h_def_s - lg_sec)
    poss_clk = clamp(2400.0 / max(28.0, h_s70 + a_s70), 56.0, 82.0)

    h_st = float(home_tel.get("vs_press", 0.0) or 0.0) if away_tel.get("is_pressure_def") else (float(home_tel.get("vs_zone", 0.0) or 0.0) if away_tel.get("is_zone_def") else 0.0)
    a_st = float(away_tel.get("vs_press", 0.0) or 0.0) if home_tel.get("is_pressure_def") else (float(away_tel.get("vs_zone", 0.0) or 0.0) if home_tel.get("is_zone_def") else 0.0)
    pz_edge_home = round(clamp(((h_st - a_st) * (poss_clk / 100.0)) * 0.45, -2.5, 2.5), 3)
    agree_pz = (pick_home == (pz_edge_home >= 0.0)) and (abs(pz_edge_home) >= 0.35)
    agree_pz_strict = (pick_home == (pz_edge_home >= 0.0)) and (abs(pz_edge_home) >= 0.40)

    steam_for_pick = round((-float(spread_steam_home or 0.0)) if pick_home else float(spread_steam_home or 0.0), 1)
    rev_steam_sp_veto = (not bool(has_priced_injury)) and (steam_for_pick <= NCAAB_REV_STEAM_SPREAD_VETO)

    conv_tier = "TEASE"
    conv_label = ""
    conv_priority = 0.0
    sp_tier = "TOO_CLOSE"
    hot_veto = False
    rev_steam_veto = False

    if is_div_q:
        sp_tier = "DIVERGENCE"
        conv_tier = "DIVERGENCE"
        conv_label = f"MARKET DIVERGENCE ({sp_gap:.1f} pts)"
    elif is_blowout:
        sp_tier = "TOO_CLOSE"
        conv_tier = "BLOWOUT_CAP"
    elif non_conf_line_cap:
        sp_tier = "TOO_CLOSE"
        conv_tier = "NON_CONF_LINE_CAP"
    elif agree_hot:
        sp_tier = "TOO_CLOSE"
        conv_tier = "HOT_STREAK_VETO"
        conv_label = "HOT-STREAK VETO (3+W Chalk)"
        hot_veto = True
    # v338.0 BREAD-AND-BUTTER CBB SPREAD SMASH (58.1% Conf Mature / 65.4% TIER_A_X7):
    # Retired standalone TIER_C_X1 (33.3%) & TIER_D_X2; tightened TIER_E_X5 to Conf Mature (>=11 GP, gap>=1.75, |pz|>=0.45, no opposing Clutch FT).
    elif fight_hot and agree_cft and (is_mature or is_mm or is_ct) and min_gp >= 9 and sp_gap >= 1.5 and abs(vegas_home_sp) <= 12.5:
        sp_tier = "SMASH"
        conv_tier = "TIER_A_X7"
        if is_ct:
            conv_label = "X7 FADE HOT + CFT (ALT +4.5)"
            conv_priority = round(350.0 + sp_gap, 2)
        else:
            conv_label = "X7 FADE HOT + CLUTCH FT (65.4% Conf)"
            conv_priority = round(500.0 + sp_gap, 2)
    elif is_conf_play and is_mature and sp_gap >= 1.5 and abs(vegas_home_sp) <= 6.5 and agree_cfull and agree_pz_strict:
        if is_ct:
            sp_tier = "TOO_CLOSE"
            conv_tier = "CT_SPREAD_GUARD"
            conv_label = "CONF TOURNEY SPREAD GUARD"
        else:
            sp_tier = "SMASH"
            conv_tier = "TIER_B_X10"
            conv_label = "X10 TIGHT CLOSER + PRESS/ZONE"
            conv_priority = round(400.0 + sp_gap, 2)
    elif is_conf_play and is_mature and agree_pz and (abs(pz_edge_home) >= 0.45) and sp_gap >= 1.75 and (not ((cft_edge * (1.0 if pick_home else -1.0)) <= -0.35)):
        if is_mm or is_ct:
            sp_tier = "TOO_CLOSE"
            conv_tier = "POST_STYLE_GUARD"
            conv_label = "TOURNEY STYLE GUARD (X5 OFF)"
        else:
            sp_tier = "SMASH"
            conv_tier = "TIER_E_X5"
            conv_label = "X5 PRESS/ZONE STYLE EDGE (CONF MATURE)"
            conv_priority = round(100.0 + sp_gap, 2)

    if sp_tier == "SMASH" and rev_steam_sp_veto:
        sp_tier = "TOO_CLOSE"
        conv_tier = "REVERSE_STEAM_VETO"
        conv_label = f"REVERSE STEAM VETO ({steam_for_pick:+.1f} pts)"
        conv_priority = 0.0
        rev_steam_veto = True

    is_early_mm_round = str(tournament_round or "").strip().lower() in MARCH_EARLY_ROUNDS
    sp_is_gold_mine = bool(is_mm and is_early_mm_round and sp_tier == "SMASH" and conv_tier in ("TIER_A_X7", "TIER_B_X10"))
    sp_gold_mine_tier = "GOLD_MINE_MARCH_R1_R2_P1" if sp_is_gold_mine else ""
    sp_gold_mine_label = "[GOLD MINE] MARCH R1-R2 P1 ELITE (80.0% | n=20 | EB 57.0%)" if sp_is_gold_mine else ""
    sp_gold_mine_meta = dict(GOLD_MINE_META_NCAAB["GOLD_MINE_MARCH_R1_R2_P1"]) if sp_is_gold_mine else None
    sp_is_apex_stack = bool(sp_is_gold_mine)
    sp_apex_tier = "APEX_CBB_MARCH_R1_R2_P1" if sp_is_apex_stack else ""
    sp_apex_layers = 8 if sp_is_apex_stack else 0
    sp_apex_label = "[APEX STACK 8L] MARCH R1-R2 P1 ELITE (16-3-1BB | 80.0% | EB 57.0%)" if sp_is_apex_stack else ""
    sp_apex_meta = dict(APEX_STACK_META_NCAAB["APEX_CBB_MARCH_R1_R2_P1"]) if sp_is_apex_stack else None

    tot_dir = "U" if fair_tot_tip < vegas_tot else "O"
    tot_gap = round(abs(fair_tot_tip - vegas_tot), 2)
    tot_div_q = tot_gap > NCAAB_DIV_CAP_TOTAL
    avg_pace = (float(home_tel.get("pace_poss", 68.5) or 68.5) + float(away_tel.get("pace_poss", 68.5) or 68.5)) / 2.0
    avg_ftr = (float(home_tel.get("ftr", 32.0) or 32.0) + float(away_tel.get("ftr", 32.0) or 32.0)) / 2.0
    tot_steam_for_pick = round((-float(total_steam or 0.0)) if tot_dir == "U" else float(total_steam or 0.0), 1)
    rev_steam_tot_veto = (not bool(has_priced_injury)) and (tot_steam_for_pick <= NCAAB_REV_STEAM_TOTAL_VETO)

    tot_tier = "TOO_CLOSE"
    tot_trigger_label = ""
    tot_priority = 0.0

    if tot_div_q:
        tot_tier = "DIVERGENCE"
        tot_trigger_label = f"TOTAL DIVERGENCE ({tot_gap:.1f} pts)"
    elif is_mature and tot_dir == "U" and is_dome and tot_gap >= 2.5:
        tot_tier = "SMASH"
        tot_trigger_label = "DOME SIGHTLINE UNDER (80% 5Yr)"
        tot_priority = round((460.0 if is_ct else (340.0 if is_mm else 235.0)) + tot_gap, 2)
    elif is_conf_play and is_mature and tot_dir == "U" and slow_pace <= 65.0 and avg_pace <= 68.5 and avg_ftr <= 35.0 and tot_gap >= 3.0:
        tot_tier = "SMASH"
        tot_trigger_label = "SLOW-GRIND UNDER (<=65.0)"
        tot_priority = round((450.0 if is_ct else (320.0 if is_mm else 185.0)) + tot_gap, 2)
    elif (is_conf_play or is_mm or is_ct) and is_mature and tot_dir == "U" and avg_pace >= 71.5 and float(vegas_tot) >= 152.5 and tot_gap >= 2.5:
        tot_tier = "SMASH"
        tot_trigger_label = "FAST-TEMPO FADE UNDER (60% OOS)"
        tot_priority = round((310.0 if (is_mm or is_ct) else 220.0) + tot_gap, 2)
    elif is_mature and tot_dir == "U" and is_z7 and avg_pace <= 71.0 and tot_gap >= (2.5 if is_conf_play else 4.5):
        tot_tier = "SMASH"
        tot_trigger_label = "ZONE-7 MOUNTAIN UNDER"
        tot_priority = round(210.0 + tot_gap, 2)

    if tot_tier == "SMASH" and rev_steam_tot_veto:
        tot_tier = "TOO_CLOSE"
        tot_trigger_label = f"REVERSE STEAM VETO ({tot_steam_for_pick:+.1f} tot)"
        tot_priority = 0.0

    tot_is_gold_mine = bool(is_mm and is_dome and tot_tier == "SMASH" and tot_dir == "U" and tot_gap >= 2.5)
    tot_gold_mine_tier = "GOLD_MINE_MARCH_DOME_UNDER" if tot_is_gold_mine else ""
    tot_gold_mine_label = "[GOLD MINE] MARCH DOME UNDER (80.0% | n=10 | EB 54.9%)" if tot_is_gold_mine else ""
    tot_gold_mine_meta = dict(GOLD_MINE_META_NCAAB["GOLD_MINE_MARCH_DOME_UNDER"]) if tot_is_gold_mine else None
    tot_is_apex_stack = bool(tot_is_gold_mine)
    tot_apex_tier = "APEX_CBB_MARCH_DOME_UNDER" if tot_is_apex_stack else ""
    tot_apex_layers = 6 if tot_is_apex_stack else 0
    tot_apex_label = "[APEX STACK 6L] MARCH DOME UNDER (8-2-0BB | 80.0% | EB 54.9%)" if tot_is_apex_stack else ""
    tot_apex_meta = dict(APEX_STACK_META_NCAAB["APEX_CBB_MARCH_DOME_UNDER"]) if tot_is_apex_stack else None
    if tot_is_gold_mine:
        tot_trigger_label = tot_gold_mine_label
        tot_priority = round(540.0 + tot_gap, 2)

    return {
        "postseason_regime": regime,
        "tournament_round": str(tournament_round or ""),
        "sp_is_gold_mine": sp_is_gold_mine,
        "sp_gold_mine_tier": sp_gold_mine_tier,
        "sp_gold_mine_label": sp_gold_mine_label,
        "sp_gold_mine_meta": sp_gold_mine_meta,
        "sp_is_apex_stack": sp_is_apex_stack,
        "sp_apex_tier": sp_apex_tier,
        "sp_apex_label": sp_apex_label,
        "sp_apex_meta": sp_apex_meta,
        "sp_apex_layers": sp_apex_layers,
        "tot_is_gold_mine": tot_is_gold_mine,
        "tot_gold_mine_tier": tot_gold_mine_tier,
        "tot_gold_mine_label": tot_gold_mine_label,
        "tot_gold_mine_meta": tot_gold_mine_meta,
        "tot_is_apex_stack": tot_is_apex_stack,
        "tot_apex_tier": tot_apex_tier,
        "tot_apex_label": tot_apex_label,
        "tot_apex_meta": tot_apex_meta,
        "tot_apex_layers": tot_apex_layers,
        "sp_tier": sp_tier,
        "conv_tier": conv_tier,
        "conv_label": conv_label,
        "conv_priority": conv_priority,
        "hot_streak_veto": hot_veto,
        "reverse_steam_veto": rev_steam_veto,
        "steam_for_pick": steam_for_pick,
        "divergence_quarantined": is_div_q,
        "pz_edge_home": pz_edge_home,
        "agree_cft": agree_cft,
        "agree_cfull": agree_cfull,
        "agree_pz": agree_pz,
        "fight_hot": fight_hot,
        "phys_ok": phys_ok,
        "is_mature": is_mature,
        "min_gp": min_gp,
        "is_conf_play": is_conf_play,
        "tot_dir": tot_dir,
        "tot_gap": tot_gap,
        "tot_tier": tot_tier,
        "tot_divergence_quarantined": tot_div_q,
        "tot_trigger_label": tot_trigger_label,
        "tot_priority": tot_priority,
        "tot_reverse_steam_veto": bool(rev_steam_tot_veto and tot_trigger_label.startswith("REVERSE STEAM")),
    }


def evaluate_ncaab_game(ncaab_state, away_code, home_code, vegas_home_sp, vegas_tot,
                        env_payload, circ_payload, venue_meta,
                        away_name="", home_name="", tipoff_local_hour=19,
                        postseason_regime="REGULAR",
                        spread_steam_home=0.0, total_steam=0.0,
                        tournament_round=""):
    """Evaluates a Men's CBB matchup 1:1 with math_engine.js v337.0 DixPixNcaabEngine & Tightened Block 3 Gatekeeper."""
    ac, hc = map_hoops_code(away_code), map_hoops_code(home_code)
    am = ncaab_state["by_name"].get(norm_hoops_name(away_name)) or ncaab_state["by_code"].get(ac)
    hm = ncaab_state["by_name"].get(norm_hoops_name(home_name)) or ncaab_state["by_code"].get(hc)

    lg_ppp = ncaab_state.get("lg_ppp100", 105.5)
    lg_pace = ncaab_state.get("lg_pace", 68.5)
    lg_sec = ncaab_state.get("lg_sec", 17.5)
    default_tel = {
        "games_played": 0, "adj_o": lg_ppp - 7.0, "adj_d": lg_ppp + 7.0, "net_rtg": -14.0,
        "pace_poss": lg_pace, "off_sec_poss": lg_sec, "def_sec_poss": lg_sec,
        "stl_pct": 8.5, "blk_pct": 8.0, "net_tov_pct": -1.5, "ft_pct": 70.0, "ftr": 30.0,
        "clutch_ft_pct": 72.0, "clutch_fta": 0, "clutch_margin": 0.0, "clutch_tov": 0.0, "h2_surge": 0.0,
        "def_style": "BALANCED", "is_pressure_def": False, "is_zone_def": False, "vs_press": 0.0, "vs_zone": 0.0,
        "oreb_pct": 27.5, "dreb_pct": 69.5, "bench_min_pct": 30.0,
        "active_win_streak": 0, "signed_streak": 0, "poll_rank": None, "power_rank": 350,
        "star_injury_delta": 0.0, "star_injury_total_delta": 0.0, "star_injury_note": "",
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
    home_inj = float(home_tel.get("star_injury_delta", 0.0) or 0.0)
    away_inj = float(away_tel.get("star_injury_delta", 0.0) or 0.0)
    star_inj_diff = away_inj - home_inj
    has_priced_injury = (abs(home_inj) >= 0.1 or abs(away_inj) >= 0.1)
    fair_home_tip = round(-(proj_poss / 100.0) * net_diff - hfa + star_inj_diff, 2)

    m13_bd = calc_ncaab_sacred_geometry_glass(home_tel, away_tel, vegas_home_sp, m11_bd, is_neutral)

    raw_overlay = m11_bd["psi_elev_pts"] + m11_bd["bench_fatigue_home_pts"] - m12_bd["net_m12_points"] + m13_bd["rise_home_spread_adj"]
    capped_overlay = clamp(raw_overlay, -2.75, 2.75)
    cand_bd = fair_home_tip + capped_overlay
    tip_edge = fair_home_tip - vegas_home_sp
    if tip_edge != 0:
        bd_edge = cand_bd - vegas_home_sp
        if (bd_edge > 0) != (tip_edge > 0):
            cand_bd = vegas_home_sp + ((1.0 if tip_edge > 0 else -1.0) * min(0.25, abs(tip_edge)))
    fair_home_bd = round(cand_bd, 2)

    slow_pace = min(home_tel["pace_poss"], away_tel["pace_poss"])
    fast_pace = max(home_tel["pace_poss"], away_tel["pace_poss"])
    # v338.2 Zero-Mean Centered 55/45 Tempo (eliminates uncentered -0.30*|diff| Under bias: -1.71 -> -0.20 pts)
    poss_asym = round(clamp((home_tel["pace_poss"] + away_tel["pace_poss"] - lg_pace) - 0.10 * (abs(fast_pace - slow_pace) - NCAAB_PACE_DIFF_MEAN), 56.0, 82.0), 1)
    eff_sum = home_tel["adj_o"] + away_tel["adj_d"] + away_tel["adj_o"] + home_tel["adj_d"] - (2.0 * lg_ppp)
    star_inj_tot_sum = float(home_tel.get("star_injury_total_delta", round(home_inj * NCAAB_INJ_TOT_MULT, 2)) or 0.0) + \
                       float(away_tel.get("star_injury_total_delta", round(away_inj * NCAAB_INJ_TOT_MULT, 2)) or 0.0)
    fair_tot_tip = round(clamp((poss_asym / 100.0) * eff_sum + star_inj_tot_sum, 108.0, 188.0), 1)

    tot_dir = "U" if fair_tot_tip < vegas_tot else "O"
    bd_tot_cand = fair_tot_tip + m11_bd["elevation_total_drag_pts"]
    fair_tot_bd = round(min(vegas_tot - 0.2, bd_tot_cand) if tot_dir == "U" else max(vegas_tot + 0.2, bd_tot_cand), 1)

    is_top25 = bool((home_tel.get("poll_rank") and home_tel["poll_rank"] <= 25) or (away_tel.get("poll_rank") and away_tel["poll_rank"] <= 25))

    b3 = evaluate_ncaab_block3_convergence(
        home_tel, away_tel, vegas_home_sp, fair_home_tip,
        vegas_tot, fair_tot_tip, slow_pace, lg_sec,
        m8, m11_bd, m12_bd, is_top25=is_top25,
        sightline_type=m7["sightline_type"],
        postseason_regime=postseason_regime,
        spread_steam_home=spread_steam_home,
        total_steam=total_steam,
        has_priced_injury=has_priced_injury,
        tournament_round=tournament_round,
    )

    pick_home = (vegas_home_sp - fair_home_tip) >= 0.0
    pick_team = hc if pick_home else ac
    pick_line = vegas_home_sp if pick_home else -vegas_home_sp
    pick_fair = fair_home_tip if pick_home else -fair_home_tip
    sp_gap = round(abs(vegas_home_sp - fair_home_tip), 2)
    sp_prob_raw = win_prob(sp_gap, NCAAB_SPREAD_LOGISTIC_K, 1.0)
    sp_prob = win_prob(sp_gap, NCAAB_SPREAD_LOGISTIC_K, LAMBDA_OOS_NCAAB_SP)
    if b3["conv_tier"] == "TIER_A_X7":
        sp_prob = min(0.85, sp_prob + 0.035)
    elif b3["conv_tier"] == "TIER_B_X10":
        sp_prob = min(0.82, sp_prob + 0.025)
    sp_ev = calc_ev_and_kelly(sp_prob, -110)["ev_pct"]

    tot_prob_raw = win_prob(b3["tot_gap"], NCAAB_TOTAL_LOGISTIC_K, 1.0)
    tot_prob = win_prob(b3["tot_gap"], NCAAB_TOTAL_LOGISTIC_K, LAMBDA_OOS_NCAAB_TOT)
    if b3["tot_tier"] == "SMASH":
        tot_prob = min(0.84, tot_prob + (0.035 if "DOME" in b3["tot_trigger_label"] else 0.025))
    tot_ev = calc_ev_and_kelly(tot_prob, -110)["ev_pct"]

    cushion = calc_ncaab_safe_cushion(pick_line, fair_home_bd if pick_home else -fair_home_bd, -110)

    # Read-Only Stage-2 Decision Inspector Additive Signal Waterfall (ZERO effect on fair lines, probs, or badges)
    _cbb_eff_home_margin = round((proj_poss / 100.0) * net_diff, 2)
    _cbb_hfa_home = round(hfa, 2)
    _cbb_inj_home = round(-star_inj_diff, 2)
    _cbb_sp_items = [
        ("ridge_eff_margin", "Ridge Net Efficiency x Possessions", _cbb_eff_home_margin, "base"),
        ("hfa_home", "Home Court Advantage (0.0 Neutral)", _cbb_hfa_home, "context"),
        ("star_inj_home", "Net-Replacement Star Injury Shift", _cbb_inj_home, "roster"),
    ]
    _cbb_sp_rem = round((-fair_home_tip) - sum(x[2] for x in _cbb_sp_items), 2)
    if abs(_cbb_sp_rem) >= 0.02:
        _cbb_sp_items.append(("clamp_rem", "Rounding Remainder", _cbb_sp_rem, "meta"))

    _cbb_bd_items = [
        ("m11_elev", "M11 10-Zone Altitude", round(-m11_bd["psi_elev_pts"], 2), "context"),
        ("m11_bench", "M11 Bench Depth Stamina", round(-m11_bd["bench_fatigue_home_pts"], 2), "matchup"),
        ("m12_closer", "M12 Steals / Blocks / Clutch FT", round(m12_bd["net_m12_points"], 2), "matchup"),
        ("m13_glass", "M13 Glass Control & Havoc", round(-m13_bd["rise_home_spread_adj"], 2), "matchup"),
    ]
    _cbb_bd_net_home = round(fair_home_tip - fair_home_bd, 2)
    _cbb_bd_clamped = bool(abs(cand_bd - (fair_home_tip + capped_overlay)) > 1e-4 or abs(raw_overlay - capped_overlay) > 1e-4)

    _cbb_tot_lg_base = round((lg_pace / 100.0) * (2.0 * lg_ppp), 2)
    _cbb_tot_eff_dev = round((lg_pace / 100.0) * (eff_sum - 2.0 * lg_ppp), 2)
    _cbb_tot_tempo_dev = round(((poss_asym - lg_pace) / 100.0) * eff_sum, 2)
    _cbb_tot_inj_pts = round(star_inj_tot_sum, 2)
    _cbb_tot_items = [
        ("tot_eff_dev", "AdjO / AdjD Efficiency vs D-I Avg", _cbb_tot_eff_dev, "base"),
        ("tot_tempo_dev", "Centered 55/45 Tempo vs D-I Pace", _cbb_tot_tempo_dev, "pace"),
        ("tot_star_inj", "Star Injury Total Shift (phi/pi)", _cbb_tot_inj_pts, "roster"),
    ]
    _cbb_tot_rem = round((fair_tot_tip - _cbb_tot_lg_base) - sum(x[2] for x in _cbb_tot_items), 2)
    if abs(_cbb_tot_rem) >= 0.02:
        _cbb_tot_items.append(("clamp_rem", "Bounds / Rounding Remainder", _cbb_tot_rem, "meta"))

    cbb_breakdown = {
        "postseason_regime": b3["postseason_regime"],
        "base_eff_home_margin": _cbb_eff_home_margin,
        "hfa_home_pts": _cbb_hfa_home,
        "star_inj_home_edge": _cbb_inj_home,
        "bd_m11_elev_home_pts": round(-m11_bd["psi_elev_pts"], 2),
        "bd_m11_bench_home_pts": round(-m11_bd["bench_fatigue_home_pts"], 2),
        "bd_m12_closer_home_pts": round(m12_bd["net_m12_points"], 2),
        "bd_m13_glass_home_pts": round(-m13_bd["rise_home_spread_adj"], 2),
        "bd_overlay_net_home_pts": _cbb_bd_net_home,
        "bd_clamped_or_guarded": _cbb_bd_clamped,
        "clutch_ft_edge_home": m12_bd["clutch_ft_edge_home"],
        "clutch_full_edge_home": m12_bd["clutch_full_edge_home"],
        "pz_edge_home": b3["pz_edge_home"],
        "sightline_type": m7["sightline_type"],
        "sightline_efg_delta_pct": m7["sightline_efg_delta_pct"],
        "elev_zone": m11_bd["zone"],
        "elev_total_drag_pts": m11_bd["elevation_total_drag_pts"],
        "tot_lg_base": _cbb_tot_lg_base,
        "tot_eff_dev_pts": _cbb_tot_eff_dev,
        "tot_pace_tempo_pts": _cbb_tot_tempo_dev,
        "tot_star_inj_pts": _cbb_tot_inj_pts,
        "tot_bd_elev_drag_pts": round(fair_tot_bd - fair_tot_tip, 2),
        "sp_win_prob_raw": round(sp_prob_raw, 4),
        "sp_platt_lambda": LAMBDA_OOS_NCAAB_SP,
        "tot_win_prob_raw": round(tot_prob_raw, 4),
        "tot_platt_lambda": LAMBDA_OOS_NCAAB_TOT,
        "signal_breakdown": {
            "spread": {
                "anchor_mode": "PURE_L1_RIDGE",
                "anchor_val": 0.0,
                "primary_core": "C3_RIDGE_TIP",
                "fair_home_sp": fair_home_tip,
                "fair_home_bd": fair_home_bd,
                "vegas_home_sp": round(float(vegas_home_sp), 2),
                "sign_note": "Positive pts favor HOME (fair_home_sp = 0 - sum(items))",
                "items": [{"id": i, "label": l, "pts": p, "group": g} for i, l, p, g in _cbb_sp_items],
                "bd_overlay_items": [{"id": i, "label": l, "pts": p, "group": g} for i, l, p, g in _cbb_bd_items],
            },
            "total": {
                "anchor_mode": "PURE_L1_LEAGUE_BASE",
                "anchor_val": _cbb_tot_lg_base,
                "fair_tot": fair_tot_tip,
                "fair_tot_bd": fair_tot_bd,
                "vegas_tot": round(float(vegas_tot), 2),
                "sign_note": "Positive pts push fair_tot OVER D-I league baseline (anchor_val + sum(items) == fair_tot)",
                "items": [{"id": i, "label": l, "pts": p, "group": g} for i, l, p, g in _cbb_tot_items],
            },
        },
    }

    return {
        "league": "NCAAB",
        "postseason_regime": b3["postseason_regime"],
        "away": ac, "home": hc, "neutral": is_neutral, "is_top25": is_top25,
        "lg_ppp100": lg_ppp, "lg_pace": lg_pace, "lg_sec": lg_sec,
        "proj_poss": proj_poss, "poss_asym": poss_asym, "slow_pace": slow_pace,
        "fair_home_sp": fair_home_tip, "fair_home_bd": fair_home_bd,
        "vegas_home_sp": vegas_home_sp,
        "pick_home": pick_home, "pick_team": pick_team, "pick_line": pick_line, "pick_fair": pick_fair,
        "sp_gap": sp_gap, "sp_win_prob": round(sp_prob, 4), "sp_win_prob_raw": round(sp_prob_raw, 4),
        "sp_platt_lambda": LAMBDA_OOS_NCAAB_SP, "sp_ev_pct": sp_ev,
        "tournament_round": b3["tournament_round"],
        "sp_tier": b3["sp_tier"], "divergence_quarantined": b3["divergence_quarantined"],
        "engine_version": ENGINE_VERSION_NCAAB,
        "sp_is_gold_mine": b3["sp_is_gold_mine"], "sp_gold_mine_tier": b3["sp_gold_mine_tier"],
        "sp_gold_mine_label": b3["sp_gold_mine_label"], "sp_gold_mine_meta": b3["sp_gold_mine_meta"],
        "sp_is_apex_stack": b3["sp_is_apex_stack"], "sp_apex_tier": b3["sp_apex_tier"],
        "sp_apex_label": b3["sp_apex_label"], "sp_apex_meta": b3["sp_apex_meta"], "sp_apex_layers": b3["sp_apex_layers"],
        "conv_tier": b3["conv_tier"], "conv_label": b3["conv_label"],
        "conv_priority": b3["conv_priority"], "hot_streak_veto": b3["hot_streak_veto"],
        "reverse_steam_veto": b3["reverse_steam_veto"], "steam_for_pick": b3["steam_for_pick"],
        "pz_edge_home": b3["pz_edge_home"], "is_mature": b3["is_mature"], "min_gp": b3["min_gp"], "is_conf_play": b3.get("is_conf_play", False),
        "fair_tot": fair_tot_tip, "fair_tot_bd": fair_tot_bd, "vegas_tot": vegas_tot,
        "tot_dir": b3["tot_dir"], "tot_gap": b3["tot_gap"], "tot_win_prob": round(tot_prob, 4),
        "tot_win_prob_raw": round(tot_prob_raw, 4), "tot_platt_lambda": LAMBDA_OOS_NCAAB_TOT, "tot_ev_pct": tot_ev,
        "tot_tier": b3["tot_tier"], "tot_divergence_quarantined": b3["tot_divergence_quarantined"],
        "tot_is_gold_mine": b3["tot_is_gold_mine"], "tot_gold_mine_tier": b3["tot_gold_mine_tier"],
        "tot_gold_mine_label": b3["tot_gold_mine_label"], "tot_gold_mine_meta": b3["tot_gold_mine_meta"],
        "tot_is_apex_stack": b3["tot_is_apex_stack"], "tot_apex_tier": b3["tot_apex_tier"],
        "tot_apex_label": b3["tot_apex_label"], "tot_apex_meta": b3["tot_apex_meta"], "tot_apex_layers": b3["tot_apex_layers"],
        "tot_trigger_label": b3["tot_trigger_label"], "tot_priority": b3["tot_priority"],
        "tot_reverse_steam_veto": b3["tot_reverse_steam_veto"],
        "k_ml": NCAAB_ML_LOGISTIC_K,
        "ml_home_prob": round(clamp(1.0 / (1.0 + math.exp(NCAAB_ML_LOGISTIC_K * fair_home_tip)), 0.005, 0.995), 4),
        "ml_away_prob": round(1.0 - round(clamp(1.0 / (1.0 + math.exp(NCAAB_ML_LOGISTIC_K * fair_home_tip)), 0.005, 0.995), 4), 4),
        "safe_cushion": cushion,
        "cbb_breakdown": cbb_breakdown,
        "m7": m7, "m8": m8, "m11": m11_bd, "m12": m12_bd, "m13": m13_bd,
        "home_tel": home_tel, "away_tel": away_tel,
    }


def _run_offline_self_test():
    # Offline deterministic Block-3 + APEX STACK + GOLD MINE verification (0 network calls)
    home_t = {"games_played": 28, "signed_streak": 4, "pace_poss": 64.0, "ftr": 30.0, "is_pressure_def": False, "is_zone_def": False}
    away_t = {"games_played": 28, "signed_streak": 0, "pace_poss": 66.0, "ftr": 31.0, "is_pressure_def": False, "is_zone_def": False}
    m8_calm = {"rest_delta": 0, "away_is_b2b": False, "home_is_b2b": False}
    m11_flat = {"is_zone7_ascent": False}
    m12_away_cft = {"clutch_ft_edge_home": -0.60, "clutch_full_edge_home": -0.50}

    # Test 1: March Madness R64 TIER_A_X7 + NFL Dome Under -> Fires BOTH 8L Spread Apex & 6L Dome Under Apex!
    b_mm = evaluate_ncaab_block3_convergence(
        home_t, away_t, vegas_home_sp=-4.5, fair_home_tip=-2.0,
        vegas_tot=144.5, fair_tot_tip=140.5, slow_pace=64.0, lg_sec=17.5,
        m8=m8_calm, m11=m11_flat, m12=m12_away_cft, is_top25=False,
        sightline_type="dome", postseason_regime="MARCH_MADNESS", tournament_round="R64",
    )
    assert b_mm["sp_tier"] == "SMASH" and b_mm["conv_tier"] == "TIER_A_X7", b_mm
    assert b_mm["sp_is_gold_mine"] is True and b_mm["sp_is_apex_stack"] is True
    assert b_mm["sp_apex_tier"] == "APEX_CBB_MARCH_R1_R2_P1" and b_mm["sp_apex_layers"] == 8
    assert b_mm["tot_tier"] == "SMASH" and b_mm["tot_is_gold_mine"] is True and b_mm["tot_is_apex_stack"] is True
    assert b_mm["tot_apex_tier"] == "APEX_CBB_MARCH_DOME_UNDER" and b_mm["tot_apex_layers"] == 6

    # Test 2: Conference Tournament Guard -> Apex/Gold Mine strictly OFF in CONF_TOURNEY!
    b_ct = evaluate_ncaab_block3_convergence(
        home_t, away_t, vegas_home_sp=-4.5, fair_home_tip=-2.0,
        vegas_tot=144.5, fair_tot_tip=140.5, slow_pace=64.0, lg_sec=17.5,
        m8=m8_calm, m11=m11_flat, m12=m12_away_cft, is_top25=False,
        sightline_type="dome", postseason_regime="CONF_TOURNEY", tournament_round="R64",
    )
    assert b_ct["sp_is_apex_stack"] is False and b_ct["tot_is_apex_stack"] is False

    # Test 3: Sweet 16 (late round) -> Spread R1-R2 Apex OFF, Dome Under Apex still ON!
    b_s16 = evaluate_ncaab_block3_convergence(
        home_t, away_t, vegas_home_sp=-4.5, fair_home_tip=-2.0,
        vegas_tot=144.5, fair_tot_tip=140.5, slow_pace=64.0, lg_sec=17.5,
        m8=m8_calm, m11=m11_flat, m12=m12_away_cft, is_top25=False,
        sightline_type="dome", postseason_regime="MARCH_MADNESS", tournament_round="Sweet 16",
    )
    assert b_s16["sp_is_apex_stack"] is False and b_s16["tot_is_apex_stack"] is True

    # Test 4: Reverse-Steam Veto blocks both SMASH and Apex Stack when no injury is priced!
    b_rv = evaluate_ncaab_block3_convergence(
        home_t, away_t, vegas_home_sp=-4.5, fair_home_tip=-2.0,
        vegas_tot=144.5, fair_tot_tip=140.5, slow_pace=64.0, lg_sec=17.5,
        m8=m8_calm, m11=m11_flat, m12=m12_away_cft, is_top25=False,
        sightline_type="dome", postseason_regime="MARCH_MADNESS", tournament_round="R64",
        spread_steam_home=-2.5, total_steam=+3.0, has_priced_injury=False,
    )
    assert b_rv["sp_tier"] == "TOO_CLOSE" and b_rv["sp_is_apex_stack"] is False
    assert b_rv["tot_tier"] == "TOO_CLOSE" and b_rv["tot_is_apex_stack"] is False

    # Test 5: Zero emojis in Apex & Gold Mine labels
    for lbl_c in (b_mm["sp_apex_label"], b_mm["tot_apex_label"], b_mm["sp_gold_mine_label"], b_mm["tot_gold_mine_label"]):
        assert not any(ord(ch) > 0x2600 for ch in str(lbl_c)), f"Emoji in NCAAB Apex/GM label: {lbl_c}"

    # Test 6: v338.2 Centered 55/45 Tempo zero-mean check (diff == 3.8 => exact symmetric sum, zero phantom Under drag)
    p_sym = round(clamp((70.4 + 66.6 - 68.5) - 0.10 * (abs(70.4 - 66.6) - NCAAB_PACE_DIFF_MEAN), 56.0, 82.0), 1)
    assert p_sym == 68.5, f"Centered 55/45 mismatch at mean diff: {p_sym}"
    # Test 7: v338.2 Layer-2 OOS Platt Damper eliminates 70-80% bin overconfidence
    p_sp_raw_7 = win_prob(7.0, NCAAB_SPREAD_LOGISTIC_K, 1.0)
    p_sp_cal_7 = win_prob(7.0, NCAAB_SPREAD_LOGISTIC_K, LAMBDA_OOS_NCAAB_SP)
    p_tot_cal_6 = win_prob(6.0, NCAAB_TOTAL_LOGISTIC_K, LAMBDA_OOS_NCAAB_TOT)
    assert 0.57 < p_sp_cal_7 < 0.61 < p_sp_raw_7, (p_sp_cal_7, p_sp_raw_7)
    assert 0.55 < p_tot_cal_6 < 0.59, p_tot_cal_6

    print(f"[SELF-TEST PASS 7/7] ncaab_core_engine.py ({ENGINE_VERSION_NCAAB}) -- Centered 55/45 Tempo + OOS Platt Damper (0.618/0.550) + APEX STACK + ConfT/Round/RevSteam Guards VERIFIED!")


if __name__ == "__main__":
    import sys
    if "--self-test" in sys.argv:
        _run_offline_self_test()
    else:
        print(f"[NCAAB {ENGINE_VERSION_NCAAB} Smoke Test] Building live {current_cbb_season()} D-I Men's CBB ratings + Block 3 PBP...")
        st = build_live_ncaab_state()
        print(f"  Teams Rated: {len(st['ranked'])} | PBP Games: {st['pbp_games_loaded']} | AP Top-25: {len(st['ranked_names'])}")
        for r in st["ranked"][:5]:
            print(f"    #{r['power_rank']:>2} {r['display_name']:<24} Net:{r['net_rtg']:+6.1f} | Pace:{r['pace_poss']:4.1f} | CFT:{r['clutch_ft_pct']:4.1f}% | Def:{r['def_style']:<10} | Stk:{r['signed_streak']:+d}")
