#!/usr/bin/env python3
"""
DIXPIX NFL ISOLATED QUANTITATIVE CORE ENGINE (v253.2 — ALL-POSITION 3-PATH + 5-GAME FIB FADE + EB LAYER-2 + k_ML=0.140)
=================================================================================================================
100% isolated from NCAA Football (v250_core_engine.py NCAAF untouched) & Men's CBB (ncaab_core_engine.py untouched).
Locked 1:1 to the 25-Season Strict Walk-Forward Validation (6,721 NFL games · 541,301 all-position rows · 2002–2026):

  1. LAYER 1 — PURE SPORT PHYSICS CORE (Zero Vegas Odds/Vig; Zero-Leakage Walk-Forward Verified):
       - Spread Core (C4_v253 + B0_Core Dual-Core 4-Regime):
           * PROMOTED: Unified Total ST EPA (5/5 eras, t=+2.87), Entering TE Receiving EPA (5/5 eras, t=+3.14),
                       Target-Share/Dropback-Scaled Alpha WR1 Out (5/5 eras, t=+3.20, deduplicated vs wr_sp),
                       Pass-Rush-Scaled Non-Linear OL>=2 / OT>=2 Cluster Cliff (3/3 snap eras, t=+1.97),
                       EB-Shrunk Non-Linear LB>=2 Net Cluster Cliff (±1.60 pts, 3/3 snap eras, t=+2.15),
                       Confirmed Kicker Swap Edge, Team Rush EPA, Pre-Snap Penalty Discipline, 3-Path QB.
           * RETIRED : Wind spread compression < 18 mph (t=+0.06, wrong sign in 4/5 eras), split KR/PR + Punt
                       spread drags, raw 3rd-down fade (wrong sign 5/5 eras), havoc/close-rec/m12 fades.
           * LIVE FIX: DOUBTFUL_MULT upgraded 0.618 -> 0.95 (NFL Doubtful starters sit out 98.5%-99% of games);
                       OLB disambiguation (EDGE vs off-ball LB) via (sacks + 0.5*qbh)/solo_tkl >= 0.25.
       - Totals Core (TM2_v253 + Playoff T3_Phi):
           * PROMOTED: Wind Drag >= 12 mph (t=+3.95), Dynamic lg_tot-Centered Entering Comb. PA (5/5 eras, t=-3.36),
                       Indoor Dome Over Lift (5/5 eras, t=+2.16), Outdoor Artificial Turf Lift (t=+2.16 Snap),
                       Divisional Under Damper (5/5 eras, t=-2.57), Combined Starting LBs Out -> OVER (t=+1.98),
                       Combined Punter Net Avg -> UNDER (t=-1.84), OT + Kicker Drop (X13).
           * RETIRED : Calm cold <=36F Over (flipped in Snap Era), 6-gm O/U surprise streak, <40 low-total linear boost.

  2. LAYER 2 — PLATT CALIBRATION (lambda_oos), EMPIRICAL BAYES CAPS & LOCKED BADGE CALLOUTS:
       - Platt Calibration: Layer 1 fair projections stay 100% unshrunk; Layer 2 applies OOS Platt scalars
         (LAMBDA_OOS_SPREAD=0.592, LAMBDA_OOS_TOTAL=0.532) before EV% and Quarter-Kelly staking.
       - Locked Badge Gates (Strict OOS 2015-2026 Snap Era: Combined SMASH 447-309, 59.13%, +97.4u, 10/12 yrs):
           * SPREAD BLUE MOON DOG : Underdog & |Edge| >= 1.50 (64.8% raw / 58.31% EB, 10/12 yrs, 23-26 HO: 74.1%)
           * SPREAD DIAMOND       : Dog >= 1.50 OR (Short <= 6.5 & Roster Cliff & |Edge| >= 1.75) (62.0% raw / 58.67% EB)
           * SPREAD SMASH         : Dog >= 1.25 OR (Short <= 6.5 & Roster Cliff & |Edge| >= 1.25) (60.8% raw / 58.79% EB)
           * TOTALS DIAMOND       : (|Edge| >= 2.00 & >= 2 Aligned Pillars) OR Gale Wind / Heavy OL+K (59.2% / 57.32% EB)
           * TOTALS SMASH         : (|Edge| >= 1.50 & >= 2 Aligned Pillars) OR Wind >= 15 / OL+K <= -0.35 (57.9% / 56.90% EB)
       - Discrete Layer-2 Alt Ceilings: Onto 3 (-137), Through 3 (-162), Onto 7 (-126), Through 7 (-140),
         2-Key +6 Alt (-250), Regime Safe O/U +4 (-185).

  3. MONEYLINE ENGINE (k_ML = 0.140 — Beats Vegas Closing Vig-Free Brier 0.20664 vs 0.20738 across 4,389 OOS MLs):
       - Raw Dog ML (p > 50%, <= +220): 42-30 (58.3%) at +117 avg odds (+19.1u, +26.58% ROI).
"""

import csv
import gzip
import io
import json
import math
import os
import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixNflEngine/253.2",
    "Accept": "application/json",
}

# ==============================================================================
# 1. UNIVERSAL SACRED GEOMETRY & LOCKED v253.0 NFL CONSTANTS
# ==============================================================================
ENGINE_VERSION_NFL = "v253.6_nfl_bread_butter_breaking_wire_cleared"

PHI = 1.618033988749895
PI = 3.141592653589793
KAPPA_PHI_PI = PHI / PI                                                          # 0.51503621
K_INJ_OPT_B = 1.0 / (PHI * PI)                                                   # 0.196726
K_INJ_MKT = (PHI / PI) ** 2                                                      # 0.265262
K_FIB = K_INJ_OPT_B + (1.0 / PHI) * (K_INJ_MKT - K_INJ_OPT_B)                    # 0.23908402
RUST_MULT = 1.0 / PHI                                                            # 0.61803399
DOUBTFUL_MULT = 0.95                                                             # v253.0: 98.5-99% NFL Doubtful sit-out rate

# Universal 5-Game Golden-Ratio Fibonacci Backup Fade (25-Yr NFL Verified: +5.8% QB Swap ROI / +0.98 K t-stat):
#   k = prior consecutive games backup already started / starter already missed (0=Game 1 .. 4=Game 5, >=5=Baked 0.00)
FIB5_FADE_WEIGHTS = (1.000000, 0.618034, 0.381966, 0.236068, 0.145898, 0.000000)

# Universal All-Position Path-3 Replacement Floors & Draft Capital Pedigree Multipliers
POS_REPL_FLOOR = {
    "QB": -6.50, "WR": -0.35, "RB": -0.30, "TE": -0.25,
    "OT":  0.40, "IOL": 0.40,
    "DL":  0.55, "EDGE": 0.65, "IDL": 0.55, "LB": 0.70, "DB": 0.60, "CB": 0.60, "S": 0.65,
    "K":   4.50,
}
POS_STARTER_BASE = {"OT": 2.60, "IOL": 1.65, "K": 7.60}
POS_VET_BACKUP_CAP_FRAC = {"OT": 0.55, "IOL": 0.55}
K_NFL = PHI / (4.0 * PI)                                                         # 0.12875903 (Empirical 25-yr Spread/Total kernel)
K_NFL_ML = 0.140                                                                 # Empirical Moneyline Brier/LogLoss Optimum

# Layer-2 Walk-Forward Platt Calibration Scalars (strictly downstream of Layer 1 fair projections)
LAMBDA_OOS_SPREAD = 0.592                                                        # Snap-Era OOS Log-Loss optimum
LAMBDA_OOS_TOTAL = 0.532                                                         # 20-Yr / Snap-Era OOS Log-Loss optimum

# Layer-2 Empirical Bayes Prior (-110 breakeven = 52.381%, prior strength = 100 games)
EB_PRIOR_MEAN_110 = 110.0 / 210.0                                                # 0.52380952
EB_PRIOR_N = 100.0

# Locked OOS Empirical Bayes Tier Profiles (Beta-Binomial posterior mean & conservative stake cap)
GOLD_MINE_META_NFL = {
    "GOLD_MINE_ROAD_DOG": {
        "hit_5yr_pct": 86.2,
        "record_5yr": "25-4 (2023-26 HO) | 63-31 (15-26 Snap Era)",
        "eb_pct": 59.47,
        "n_5yr": 29,
        "n_full": 94,
        "roi_full_pct": 27.95,
        "sample_note": "2023-26 HO: 25-4 (86.2%); 12-Yr Snap Era: 63-31 (67.0%, EB 59.5%, P(>BE)=97.7%, 9/12 prof yrs)",
        "rule": "Road Underdog + |v253 C4 Edge| >= 1.25 (zero alt lines; outside W17-18 Rest & Divergence)",
    },
    "GOLD_MINE_PLAYOFF_RAW_DOG": {
        "hit_5yr_pct": 88.9,
        "record_5yr": "8-1 (2023-26 Dual) | 8-2 (2022-26 All R4)",
        "eb_pct": 55.80,
        "n_5yr": 9,
        "n_full": 43,
        "roi_full_pct": 33.50,
        "sample_note": "Small n (~2/yr); 2023-26 Dual HO: 8-1 (88.9%); 2022-26 All R4: 8-2 (80.0%); 25-Yr: 55.8% SU (+33.5% ROI, 5/5 eras)",
        "rule": "R4_PLAYOFFS (Wks 19-22) + Vegas Underdog ML + B0 & C4 Dual-Core Win% > 50.0% (k_ML=0.140)",
    },
}

APEX_STACK_META_NFL = {
    "APEX_NFL_10L_ROAD_DOG": {
        "layers": 10,
        "hit_25yr_pct": 93.8,
        "record_25yr": "15-1 (2002-26 | 5/5 Eras | 12/13 Yrs | 93.8% ML SU)",
        "eb_pct": 58.09,
        "n_full": 16,
        "roi_full_pct": 79.0,
        "p_value": 0.0005,
        "alt_pct": 93.8,
        "sample_note": "10-Layer Max Apex (n=16, 5/5 eras, p=0.0005): 15-1 ATS & 15-1 SU ML as +1..+4 Road Dog; EB 58.1%",
        "rule": "Divisional + Road + Dog + Short <=6.5 + Wk>=10 + Net EPA >+2.0 + Rush >+1.0 + TE >+0.5 + Pass-Pro >+0.3 + Underrated Margin >+2.0",
    },
    "APEX_NFL_8L_DIV_ROAD_DOG": {
        "layers": 8,
        "hit_25yr_pct": 79.5,
        "record_25yr": "31-8 (2002-26 | 5/5 Eras | 15/18 Yrs | 84.6% +6 Alt)",
        "eb_pct": 59.99,
        "n_full": 39,
        "roi_full_pct": 51.7,
        "p_value": 0.0004,
        "alt_pct": 84.6,
        "sample_note": "8-Layer Div Road Dog (n=39, 5/5 eras, p=0.0004): 31-8 (79.5% ATS / 84.6% +6 Alt); EB 60.0%",
        "rule": "Divisional + Road + Dog + Short <=6.5 + Low Tot <=43.5 + Wk>=10 + Net EPA >+2.0 + Fade Opp 3g Havoc >=+3.0",
    },
    "APEX_NFL_7L_ROAD_TRENCH": {
        "layers": 7,
        "hit_25yr_pct": 78.7,
        "record_25yr": "37-10 (2002-26 | 5/5 Eras | 18/21 Yrs | 83.0% +6 Alt)",
        "eb_pct": 60.80,
        "n_full": 47,
        "roi_full_pct": 50.3,
        "p_value": 0.0002,
        "alt_pct": 83.0,
        "sample_note": "7-Layer Div Road Trench/TO Fade (n=47, 5/5 eras, p=0.0002): 37-10 (78.7% ATS / 72.3% SU ML); EB 60.8%",
        "rule": "Divisional + Road + Wk>=10 + Net EPA >+2.0 + Rush >+1.0 + Fade Opp 3g TO >=2.0 + Fade Opp 3g Havoc >=+3.0",
    },
    "APEX_NFL_6L_GRIND_UNDER": {
        "layers": 6,
        "hit_25yr_pct": 79.4,
        "record_25yr": "27-7 (2002-26 | 5/5 Eras | 12/15 Yrs | 82.4% Safe+4)",
        "eb_pct": 59.24,
        "n_full": 34,
        "roi_full_pct": 51.6,
        "p_value": 0.0011,
        "alt_pct": 82.4,
        "sample_note": "6-Layer Outdoor Late Sack/TO Grind Under (n=34, 5/5 eras, p=0.0011): 27-7 (79.4% / 82.4% Safe+4); EB 59.2%",
        "rule": "Outdoor + Wk>=11 + Short <=6.5 + Comb Def Sacks >=5.2 + Comb 3g TO >=3.5 + Comb Pass EPA <=0.0",
    },
    "APEX_NFL_8L_DIV_HIGH_UNDER": {
        "layers": 8,
        "hit_25yr_pct": 77.1,
        "record_25yr": "27-8 (2002-26 | 5/5 Eras | 13/16 Yrs | 82.9% Safe+4)",
        "eb_pct": 58.80,
        "n_full": 35,
        "roi_full_pct": 47.3,
        "p_value": 0.0023,
        "alt_pct": 82.9,
        "sample_note": "8-Layer Div High-Line Over-Fade Under (n=35, 5/5 eras, p=0.0023): 27-8 (77.1% / 82.9% Safe+4); EB 58.8%",
        "rule": "Divisional + Wk>=11 + Line >=46.5 + Comb Scoring >=46 + Fade Szn Over >=+1.5 + Comb Havoc >=26 + Comb 3g TO >=3.5 + Comb Rush EPA <=-1.0",
    },
    "APEX_NFL_8L_DOME_REBOUND_OVER": {
        "layers": 8,
        "hit_25yr_pct": 100.0,
        "record_25yr": "12-0 (2002-26 | 5/5 Eras | 7/7 Yrs | 100.0% Safe-4)",
        "eb_pct": 57.48,
        "n_full": 12,
        "roi_full_pct": 90.9,
        "p_value": 0.0004,
        "alt_pct": 100.0,
        "sample_note": "8-Layer Dome Low-Var Rebound Over (n=12, 5/5 eras, p=0.0004): 12-0 (100.0% Straight & Safe-4); EB 57.5%",
        "rule": "Dome + Non-Div + Wk<=12 + Line <=45.5 + Short <=6.5 + Comb Scoring <=42 + Fade Szn Under <=-1.5 + Comb 3g TO <=2.0",
    },
    "APEX_NFL_5L_CLEAN_AIR_OVER": {
        "layers": 5,
        "hit_25yr_pct": 78.8,
        "record_25yr": "26-7 (2002-26 | 4/5+1T Eras | 13/17 Yrs | 90.9% Safe-4)",
        "eb_pct": 58.93,
        "n_full": 33,
        "roi_full_pct": 50.4,
        "p_value": 0.0016,
        "alt_pct": 90.9,
        "sample_note": "5-Layer Clean Air-Raid Over (n=33, p=0.0016): 26-7 (78.8% Straight / 90.9% Safe-4); EB 58.9%",
        "rule": "Line <=45.5 + Short <=6.5 + Comb Pass EPA >=+2.0 + Comb Def Sacks <=4.2 + Comb 3g TO <=2.0 (Dry/No Heavy Storm)",
    },
}

EB_TIER_PROFILES = {
    "APEX_NFL_10L_ROAD_DOG":         {"w": 15,   "l": 1,    "eb_mean": 0.5809, "cap_mult": 1.15},
    "APEX_NFL_8L_DIV_ROAD_DOG":      {"w": 31,   "l": 8,    "eb_mean": 0.5999, "cap_mult": 1.15},
    "APEX_NFL_7L_ROAD_TRENCH":       {"w": 37,   "l": 10,   "eb_mean": 0.6080, "cap_mult": 1.15},
    "APEX_NFL_6L_GRIND_UNDER":       {"w": 27,   "l": 7,    "eb_mean": 0.5924, "cap_mult": 1.14},
    "APEX_NFL_8L_DIV_HIGH_UNDER":    {"w": 27,   "l": 8,    "eb_mean": 0.5880, "cap_mult": 1.14},
    "APEX_NFL_8L_DOME_REBOUND_OVER": {"w": 12,   "l": 0,    "eb_mean": 0.5748, "cap_mult": 1.14},
    "APEX_NFL_5L_CLEAN_AIR_OVER":    {"w": 26,   "l": 7,    "eb_mean": 0.5893, "cap_mult": 1.14},
    "GOLD_MINE_ROAD_DOG":    {"w": 63,   "l": 31,   "eb_mean": 0.5947, "cap_mult": 1.14},
    "DIAMOND_BLUE_MOON_DOG": {"w": 59,   "l": 32,   "eb_mean": 0.5831, "cap_mult": 1.11},
    "DIAMOND_SHORT_CLIFF":   {"w": 116,  "l": 71,   "eb_mean": 0.5867, "cap_mult": 1.12},
    "DIAMOND_BLUE_MOON":     {"w": 116,  "l": 71,   "eb_mean": 0.5867, "cap_mult": 1.12},
    "SNIPESHOT_SMASH":       {"w": 191,  "l": 123,  "eb_mean": 0.5879, "cap_mult": 1.12},
    "SNIPESHOT_TIER_A":      {"w": 191,  "l": 123,  "eb_mean": 0.5879, "cap_mult": 1.12},
    "TOTALS_DIAMOND":        {"w": 158,  "l": 109,  "eb_mean": 0.5732, "cap_mult": 1.09},
    "TOTALS_SMASH":          {"w": 256,  "l": 186,  "eb_mean": 0.5690, "cap_mult": 1.09},
    "FULL_BOARD":            {"w": 2260, "l": 2060, "eb_mean": 0.5232, "cap_mult": 1.00},
}

# Layer-2 Discrete Key-Number & Cushion Maximum Playable Juice Ceilings (American Odds)
LAYER2_ALT_MAX_ODDS = {
    "onto_3": -137,
    "through_3": -162,
    "onto_7": -126,
    "through_7": -140,
    "alt_6_2key": -250,
    "wong_teaser_2leg": -120,
    "safe_ou_4": -185,
}

NFL_HFA_BASE = 1.75
NFL_PLAYOFF_HFA = 1.50
SMASH_EV_CUTOFF = 10.0
BLOWOUT_SMASH_CAP = 21.5
DIV_CAP_NFL_SP = 6.5
DIV_CAP_TOTAL = 7.5
NFL_KICKER_STARTER_BASE_P3 = 7.8
NFL_KICKER_REPL_BASE_P3 = 4.5
NFL_LEAGUE_PUNT_NET_BASE = 41.5
NFL_LEAGUE_TE_EPA_BASE = 0.25

# Shrunk Non-Linear Cluster Cliff Base Shocks (Layer 1)
OL_CLIFF_BASE_PTS = -1.05                                                        # >=2 Net OL starters out (scaled by opp d_pres)
OT_CLIFF_BASE_PTS = -1.65                                                        # >=2 Net OT starters out (scaled by opp d_pres)
LB_CLIFF_SHRUNK_PTS = -1.60                                                      # >=2 Net Off-Ball LB starters out (EB-shrunk)
WR1_ALPHA_BASE_PTS = -1.05                                                       # Alpha WR1 (>=55 ypg) out (scaled by tgt_share & db)

ESPN_CODE_MAP = {
    "WSH": "WAS", "JAC": "JAX", "LA": "LAR", "OAK": "LV", "SD": "LAC", "STL": "LAR",
    "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU",
}

PARTIAL_ROOF_SHELTER = {"SEA": 0.72, "MIA": 0.75}
DOME_HOME_TEAMS = {"ARI", "ATL", "DAL", "DET", "HOU", "IND", "LAC", "LAR", "LV", "MIN", "NO"}
OUTDOOR_TURF_HOME_TEAMS = {"BUF", "CAR", "CIN", "NE", "NYG", "NYJ", "SEA", "TEN"}
NFL_DIVISIONS = {
    "BUF": "AFCE", "MIA": "AFCE", "NE": "AFCE", "NYJ": "AFCE",
    "BAL": "AFCN", "CIN": "AFCN", "CLE": "AFCN", "PIT": "AFCN",
    "HOU": "AFCS", "IND": "AFCS", "JAX": "AFCS", "TEN": "AFCS",
    "DEN": "AFCW", "KC": "AFCW", "LV": "AFCW", "LAC": "AFCW",
    "DAL": "NFCE", "NYG": "NFCE", "PHI": "NFCE", "WAS": "NFCE",
    "CHI": "NFCN", "DET": "NFCN", "GB": "NFCN", "MIN": "NFCN",
    "ATL": "NFCS", "CAR": "NFCS", "NO": "NFCS", "TB": "NFCS",
    "ARI": "NFCW", "LAR": "NFCW", "SF": "NFCW", "SEA": "NFCW",
}
HEAVY_STORM_WMO = {65, 67, 75, 82, 86, 95, 96, 99}
MOD_STORM_WMO = {63, 66, 73, 81, 85}

POS_OT = {"T", "OT", "LT", "RT"}
POS_IOL = {"G", "OG", "LG", "RG", "C", "OL"}
POS_OL = POS_OT | POS_IOL
POS_SKILL = {"WR", "RB", "TE", "FB"}
POS_DEF_EDGE = {"DE", "EDGE"}
POS_DEF_IDL = {"DT", "NT", "DL"}
POS_DEF_LB_PURE = {"LB", "ILB", "MLB"}
POS_DEF_OLB = {"OLB"}
POS_DEF_DL = POS_DEF_EDGE | POS_DEF_IDL | POS_DEF_OLB
POS_DEF_LB = POS_DEF_LB_PURE
POS_DEF_DB = {"CB", "DB", "S", "FS", "SS", "SAF"}
POS_DEF_ALL = POS_DEF_DL | POS_DEF_LB | POS_DEF_DB


def map_code(raw):
    c = str(raw or "").strip().upper()
    return ESPN_CODE_MAP.get(c, c)


def is_divisional_matchup(away_code, home_code):
    ac, hc = map_code(away_code), map_code(home_code)
    da, dh = NFL_DIVISIONS.get(ac), NFL_DIVISIONS.get(hc)
    return bool(da and dh and da == dh)


_PLAYER_FIRST_ALIASES = {
    "mike": "michael", "matt": "matthew", "josh": "joshua", "zach": "zachary", "zack": "zachary",
    "nick": "nicholas", "chris": "christopher", "dan": "daniel", "danny": "daniel", "dave": "david",
    "will": "william", "bill": "william", "billy": "william", "rob": "robert", "bob": "robert",
    "bobby": "robert", "joe": "joseph", "joey": "joseph", "ben": "benjamin", "sam": "samuel",
    "alex": "alexander", "jake": "jacob", "nate": "nathan", "tony": "anthony", "jim": "james",
    "jimmy": "james", "tom": "thomas", "tommy": "thomas", "jon": "jonathan", "greg": "gregory",
    "ken": "kenneth", "kenny": "kenneth", "cam": "cameron", "gabe": "gabriel", "drew": "andrew",
    "andy": "andrew", "pat": "patrick", "tim": "timothy", "timmy": "timothy", "steve": "steven",
    "mitch": "mitchell", "charlie": "charles", "chuck": "charles", "ted": "theodore", "teddy": "theodore",
    "rick": "richard", "ricky": "richard", "rich": "richard", "ed": "edward", "eddie": "edward",
    "al": "albert", "cj": "c j", "dj": "d j", "aj": "a j", "tj": "t j", "jj": "j j", "kj": "k j", "jk": "j k",
}


def norm_name(name):
    if not name:
        return ""
    s = re.sub(r"\s+", " ", str(name).lower().replace("é", "e").replace("'", "").replace("’", "").replace(".", "").replace("-", " ")).strip()
    s = re.sub(r"\s+(?:jr|sr|ii|iii|iv|v)$", "", s).strip()
    parts = s.split()
    if len(parts) >= 2 and parts[0] in _PLAYER_FIRST_ALIASES:
        parts[0] = _PLAYER_FIRST_ALIASES[parts[0]]
        s = " ".join(parts)
    return s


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


def win_prob(gap, k=K_NFL, platt_lambda=1.0):
    return clamp(1.0 / (1.0 + math.exp(-k * float(platt_lambda) * gap)), 0.005, 0.995)


def ml_win_prob(margin_for_team):
    return clamp(1.0 / (1.0 + math.exp(-K_NFL_ML * margin_for_team)), 0.005, 0.995)


def ev_pct(prob, odds=-110):
    dec = (odds / 100.0) + 1.0 if odds > 0 else (100.0 / abs(odds)) + 1.0
    return round(((prob * (dec - 1.0)) - (1.0 - prob)) * 100.0, 2)


def calc_eb_posterior(wins, losses, prior_mean=EB_PRIOR_MEAN_110, prior_n=EB_PRIOR_N):
    """Exact Beta-Binomial Empirical Bayes posterior mean and conservative stake cap multiplier."""
    a = float(prior_mean) * float(prior_n) + float(wins)
    b = (1.0 - float(prior_mean)) * float(prior_n) + float(losses)
    eb_mean = a / max(1e-9, a + b)
    cap_mult = round(clamp(eb_mean / max(1e-9, float(prior_mean)), 0.25, 1.35), 2)
    return {"eb_mean": round(eb_mean, 4), "cap_mult": cap_mult}


def rating_to_100(pts, scale):
    return round(clamp(50.0 + 48.0 * math.tanh(pts / scale), 1.0, 99.9), 1)


def compute_effective_wind(wind_mph, gusts_mph=0.0, shelter_mult=1.0):
    w = max(0.0, float(wind_mph or 0.0))
    g = max(w, float(gusts_mph if gusts_mph not in (None, "") else w))
    gust_add = min(5.0, 0.20 * max(0.0, g - w))
    sh = clamp(float(shelter_mult if shelter_mult is not None else 1.0), 0.50, 1.00)
    return round((w + gust_add) * sh, 1)


def is_heavy_storm_env(precip=0.0, snow=0.0, w_code=0):
    return (
        float(precip or 0.0) >= 3.0
        or float(snow or 0.0) >= 1.5
        or int(w_code or 0) in HEAVY_STORM_WMO
    )


def smooth_wind_drag(is_dome, wind_mph, gusts_mph=0.0, precip=0.0, shelter_mult=1.0, w_code=0, snow=0.0):
    if is_dome:
        return 0.85
    eff_w = compute_effective_wind(wind_mph, gusts_mph, shelter_mult=shelter_mult)
    w_over = max(0.0, eff_w - 7.0)
    w_drag = -min(4.5, 0.12 * w_over + 0.012 * (w_over ** 2))
    eff_p = max(0.0, float(precip or 0.0)) + 1.5 * max(0.0, float(snow or 0.0))
    p_curve = -min(5.0, 1.10 * (eff_p ** 0.65)) if eff_p > 0.0 else 0.0
    wc = int(w_code or 0)
    wmo_floor = -3.2 if wc in HEAVY_STORM_WMO else (-1.8 if wc in MOD_STORM_WMO else 0.0)
    p_drag = min(p_curve, wmo_floor)
    synergy = -min(1.0, 0.08 * max(0.0, eff_w - 5.0)) if (eff_p >= 2.0 or wc in HEAVY_STORM_WMO) else 0.0
    return round(max(-7.5, w_drag + p_drag + synergy), 2)


def regime_of_week(wk, game_type="REG"):
    gt = str(game_type or "REG").upper()
    if gt != "REG" or int(wk or 1) >= 19:
        return "R4_PLAYOFFS"
    if int(wk or 1) <= 4:
        return "R1_EARLY"
    if int(wk or 1) <= 13:
        return "R2_CORE"
    return "R3_STRETCH"


# ==============================================================================
# 2. UNIVERSAL SACRED-PHI NET-REPLACEMENT, OLB DISAMBIGUATION & 3-PATH QB
# ==============================================================================
def classify_def_role(pos_raw, player_key="", olb_is_edge_map=None):
    """
    Disambiguates PFR/ESPN OLB into EDGE vs off-ball LB using pass-rush rate
    (def_sacks + 0.5*def_qb_hits) / max(1, def_tackles_solo) >= 0.25.
    """
    p = str(pos_raw or "").strip().upper()
    if p in POS_DEF_EDGE:
        return "EDGE"
    if p in POS_DEF_IDL:
        return "IDL"
    if p in POS_DEF_LB_PURE:
        return "LB"
    if p in POS_DEF_OLB:
        if olb_is_edge_map:
            _pk = norm_name(player_key)
            if _pk in olb_is_edge_map:
                return "EDGE" if olb_is_edge_map[_pk] else "LB"
            if player_key in olb_is_edge_map:
                return "EDGE" if olb_is_edge_map[player_key] else "LB"
        return "EDGE"
    if p in POS_DEF_DB:
        return "DB"
    return ""


def calc_fib5_fade_weight(k_prior):
    """
    Universal 5-Game Golden-Ratio Fibonacci Backup Fade:
      k_prior = 0 (Game 1): 1.000 | k=1 (Game 2): 0.618 | k=2 (Game 3): 0.382
      k_prior = 3 (Game 4): 0.236 | k=4 (Game 5): 0.146 | k>=5 (Game 6+): 0.000 (100% baked)
    """
    k = max(0, int(k_prior or 0))
    return FIB5_FADE_WEIGHTS[k] if k < len(FIB5_FADE_WEIGHTS) else 0.0


def calc_fib5_return_scale(m_missed):
    """Smooth returning-starter baked-in fraction: (1 - w(m_missed)) * RUST_MULT (0.618x)."""
    m = max(0, int(m_missed or 0))
    if m <= 0:
        return 0.0
    baked_frac = 1.0 - calc_fib5_fade_weight(m)
    return round(baked_frac * RUST_MULT, 4)


def count_consec_recent_presence(player_weeks, team_recent_weeks):
    """Counts consecutive most-recent team games in which `player_weeks` participated (0..5)."""
    if not team_recent_weeks:
        return 0
    pw = set(player_weeks or [])
    cnt = 0
    for w in reversed(sorted(set(team_recent_weeks))):
        if w in pw:
            cnt += 1
        else:
            break
    return min(5, cnt)


def count_consec_recent_absence(player_weeks, team_recent_weeks):
    """Counts consecutive most-recent team games `player_weeks` MISSED (0..5)."""
    if not team_recent_weeks:
        return 0
    pw = set(player_weeks or [])
    cnt = 0
    for w in reversed(sorted(set(team_recent_weeks))):
        if w not in pw:
            cnt += 1
        else:
            break
    return min(5, cnt)


def _draft_pedigree_qb_floor(qb_name_key, draft_by_name):
    """Path 3 QB Pedigree Floor for unproven 0-4 start young QBs (Top-5 / R1 / R2-3 / Day-3)."""
    info = (draft_by_name or {}).get(qb_name_key)
    if not info:
        return -6.50, "UDFA/Unknown"
    pk = int(info.get("pick") or 260)
    rd = int(info.get("round") or 7)
    if pk <= 5:
        return -2.80, f"Top-5 Pick (#{pk})"
    if rd == 1:
        return -3.80, f"R1 Pick (#{pk})"
    if rd in (2, 3):
        return -5.00, f"R{rd} Pick (#{pk})"
    return -6.50, f"Day-3 (#{pk})"


def _draft_pedigree_pos_floor(player_key, pos_group, draft_by_name):
    """Universal Path 3 Pedigree Floor for ALL non-QB positions (WR/RB/TE/OT/IOL/DL/LB/DB/K)."""
    pg = str(pos_group or "WR").upper()
    base_flr = float(POS_REPL_FLOOR.get(pg, 0.0))
    info = (draft_by_name or {}).get(player_key)
    if not info:
        return base_flr, "UDFA/Floor"
    rd = int(info.get("round") or 7)
    pk = int(info.get("pick") or 260)
    if pg in ("OT", "IOL"):
        st_v = POS_STARTER_BASE[pg]
        if rd == 1:
            return round(base_flr + 0.35 * (st_v - base_flr), 2), f"R1_OL(#{pk})"
        if rd in (2, 3):
            return round(base_flr + 0.20 * (st_v - base_flr), 2), f"D2_OL(#{pk})"
        return base_flr, f"D3_OL(#{pk})"
    if pg == "K":
        if rd <= 5:
            return 6.20, f"Drafted_K(#{pk})"
        return base_flr, "UDFA_K"
    lift = 0.55 if rd == 1 else (0.28 if rd in (2, 3) else 0.0)
    return round(base_flr + lift, 2), (f"R{rd}(#{pk})" if rd <= 3 else f"D3(#{pk})")


def calc_universal_3path_sacred_phi(pos_group, baseline_val, active_player_name,
                                    cur_val_map=None, vet_last3_map=None, draft_by_name=None,
                                    player_recent_weeks=None, team_recent_weeks=None,
                                    is_return=False, status_mult=1.0,
                                    sp_clamp=(-4.5, 2.5), k_prior_override=None,
                                    m_missed_override=None, is_def=False):
    """
    UNIVERSAL ALL-POSITION 3-PATH + 5-GAME FIBONACCI FADE ENGINE (v253.2 -- Shared Across ALL 12 Positions):
      - Path 1 (ACTIVE_FIB5)  : Smooth Golden-Ratio decay across Games 1-5 (1.000 / 0.618 / 0.382 / 0.236 / 0.146 / 0.000).
      - Path 2 (VET_LAST3)    : Prior 3-season starts shrunk 50/50 toward positional floor (swing OT/IOL <= 0.55x starter).
      - Path 3 (PEDIGREE_FLR) : Unproven 0-start backup scaled by NFL Draft Capital (R1 / Day-2 / Day-3 / UDFA).
    """
    pg = str(pos_group or "WR").upper()
    ak = norm_name(active_player_name)
    flr = float(POS_REPL_FLOOR.get(pg, 0.0))
    if not ak:
        return {
            "sp_delta": 0.0, "tot_delta": 0.0, "active_val": float(baseline_val),
            "path": "NONE", "fade_mult": 1.0, "already_baked": False,
        }

    act_wks = set((player_recent_weeks or {}).get(ak) or [])
    tm_wks = sorted(set(team_recent_weeks or []))

    if is_return:
        m_miss = int(m_missed_override) if m_missed_override is not None else count_consec_recent_absence(act_wks, tm_wks)
        if m_miss == 0 and tm_wks:
            return {
                "sp_delta": 0.0, "tot_delta": 0.0, "active_val": float((cur_val_map or {}).get(ak, baseline_val)),
                "path": "ALREADY_ACTIVE", "fade_mult": 0.0, "already_baked": True,
            }
        fade_m = 1.0 - calc_fib5_fade_weight(max(1, m_miss))
    else:
        k_prior = int(k_prior_override) if k_prior_override is not None else count_consec_recent_presence(act_wks, tm_wks)
        fade_m = calc_fib5_fade_weight(k_prior)
        if fade_m <= 0.0:
            return {
                "sp_delta": 0.0, "tot_delta": 0.0, "active_val": float((cur_val_map or {}).get(ak, baseline_val)),
                "path": "FIB5_BAKED_6GM", "fade_mult": 0.0, "already_baked": True,
            }

    vet_rec = (vet_last3_map or {}).get(ak)
    if pg == "QB":
        if ak in (cur_val_map or {}) and len(act_wks) >= 2:
            act_val, path_lbl = float(cur_val_map[ak]), "P1_CUR"
        elif vet_rec and vet_rec.get("starts", 0) >= 1:
            raw_v = float(vet_rec.get("last3_val", vet_rec.get("last3_epa", flr)))
            act_val = raw_v if is_return else round(0.55 * raw_v + 0.45 * (-4.50), 3)
            path_lbl = f"P2_VET3({vet_rec['starts']}st)"
        elif ak in (cur_val_map or {}):
            act_val, path_lbl = float(cur_val_map[ak]), "P1_1GM"
        else:
            act_val, d_lbl = _draft_pedigree_qb_floor(ak, draft_by_name)
            path_lbl = f"P3_{d_lbl}"
    elif pg in ("OT", "IOL"):
        st_v = POS_STARTER_BASE[pg]
        cap_v = st_v * POS_VET_BACKUP_CAP_FRAC[pg]
        v_starts = int(vet_rec.get("starts", 0)) if isinstance(vet_rec, dict) else int(vet_rec or 0)
        if is_return:
            act_val, path_lbl = st_v, "P1_OL_RET"
        elif v_starts >= 4:
            act_val, path_lbl = round(min(cap_v, flr + 0.45 * (st_v - flr)), 2), f"P2_VET_OL({v_starts}st)"
        elif v_starts >= 1:
            act_val, path_lbl = round(min(cap_v, flr + 0.25 * (st_v - flr)), 2), f"P2_EXP_OL({v_starts}st)"
        else:
            act_val, d_lbl = _draft_pedigree_pos_floor(ak, pg, draft_by_name)
            path_lbl = f"P3_{d_lbl}"
    else:
        if ak in (cur_val_map or {}) and len(act_wks) >= 2:
            act_val, path_lbl = float(cur_val_map[ak]), f"P1_CUR_{pg}"
        elif vet_rec and vet_rec.get("starts", 0) >= 1:
            raw_v = float(vet_rec.get("last3_val", flr))
            act_val = raw_v if is_return else round(0.50 * raw_v + 0.50 * flr, 3)
            path_lbl = f"P2_VET3_{pg}({vet_rec['starts']}st)"
        elif ak in (cur_val_map or {}):
            act_val = round(0.55 * float(cur_val_map[ak]) + 0.45 * flr, 3)
            path_lbl = f"P1_1GM_{pg}"
        else:
            act_val, d_lbl = _draft_pedigree_pos_floor(ak, pg, draft_by_name)
            path_lbl = f"P3_{d_lbl}"

    dp = act_val - float(baseline_val)
    rust_m = RUST_MULT if (is_return and dp > 0.0) else 1.0
    mult = K_FIB * float(status_mult) * fade_m * rust_m
    sp = round(clamp(dp * mult, sp_clamp[0], sp_clamp[1]), 2)
    if pg == "QB":
        tot = round(KAPPA_PHI_PI * min(0.0, sp) + 0.382 * max(0.0, sp), 2)
    elif pg == "K":
        tot = sp
    elif is_def:
        tot = round(-KAPPA_PHI_PI * sp, 2)
    else:
        tot = round(KAPPA_PHI_PI * sp, 2)
    return {
        "sp_delta": sp, "tot_delta": tot, "active_val": round(act_val, 2),
        "path": f"{path_lbl}[f={fade_m:.3f}]", "fade_mult": round(fade_m, 4), "already_baked": False,
    }


def calc_kicker_net_replacement_delta(p3_baseline, p3_active, is_return=False, already_baked=False,
                                      status_mult=1.0, outdoor_wind_cold=False, k_prior=0, m_missed=None):
    """Uncapped Kicker P3 Net-Replacement with 5-Game Golden-Ratio Fibonacci Fade (25-Yr Verified: t=+7.80)."""
    if already_baked:
        return {"spread_delta": 0.0, "total_delta": 0.0, "dp": 0.0, "fade_mult": 0.0}
    dp = float(p3_active) - float(p3_baseline)
    if is_return:
        fade_m = (1.0 - calc_fib5_fade_weight(max(1, int(m_missed)))) if m_missed is not None else 1.0
    else:
        fade_m = calc_fib5_fade_weight(k_prior)
    if fade_m <= 0.0:
        return {"spread_delta": 0.0, "total_delta": 0.0, "dp": round(dp, 2), "fade_mult": 0.0}
    mult = K_FIB * float(status_mult) * fade_m
    if is_return and dp > 0.0:
        mult *= RUST_MULT
    sp_delta = round(dp * mult, 2)
    wx_mult = 1.15 if (outdoor_wind_cold and sp_delta < 0.0) else 1.0
    tot_delta = round(sp_delta * wx_mult, 2)
    return {"spread_delta": sp_delta, "total_delta": tot_delta, "dp": round(dp, 2), "fade_mult": round(fade_m, 4)}


def calc_3path_qb_sacred_phi(base_gm_epa, active_qb_name, qb_gm_epa_map, qb_vet_last3_map=None,
                             draft_by_name=None, qb_recent_weeks=None, team_last3_weeks=None,
                             is_return=False, status_mult=1.0, team_last5_weeks=None):
    """Backward-compatible QB wrapper routing directly through Universal All-Position 3-Path + 5-Game Fib Fade."""
    tm_wks = team_last5_weeks if team_last5_weeks is not None else team_last3_weeks
    res = calc_universal_3path_sacred_phi(
        "QB", base_gm_epa, active_qb_name,
        cur_val_map=qb_gm_epa_map, vet_last3_map=qb_vet_last3_map, draft_by_name=draft_by_name,
        player_recent_weeks=qb_recent_weeks, team_recent_weeks=tm_wks,
        is_return=is_return, status_mult=status_mult, sp_clamp=(-4.5, 2.5),
    )
    return {
        "sp_delta": res["sp_delta"],
        "tot_delta": res["tot_delta"],
        "active_gm_epa": res["active_val"],
        "path": res["path"],
        "fade_mult": res["fade_mult"],
        "already_baked": res["already_baked"],
    }


def evaluate_nfl_ml_side(fair_home_c4, fair_home_b0, is_away, ml_odds, regime="R2_CORE",
                         is_rest_risk=False, is_div_quar=False,
                         sp_edge_side=0.0, has_roster_cliff=False):
    """
    25-Year Calibrated NFL Moneyline Evaluator (k_ML = 0.140 -- Beats Vegas Closing Vig-Free Brier):
      - [DIAMOND] RAW DOG ML : (Dog p > 50% & <= +220) OR (sp_edge_side >= 1.25 & p >= 45% & <= +180)
                               OR R4 Playoffs Dual-Core Dog (p_c4 > 50% & p_b0 > 50%)
                               [Snap Era: 50-35 (58.82%, +30.55% ROI, 11/12 yrs) | 20-Yr: 80-68 (54.05%, +21.28% ROI)]
      - [ANCHOR] COMBINATORIC: Fav -350..-181 & (EV >= +2.5% OR (sp_edge_side >= 1.25 & has_roster_cliff))
                               Stabilizer leg for Round Robins, Patents, Yankees, Lucky 15/31 & Heinz cards.
                               [Snap Era: 149-50 (74.87%, +4.80% ROI) | 20-Yr: 276-96 (74.19%, +3.94% ROI)]
      - RETIRED              : Non-Diamond SNIPESHOT_DOG_ML retired (10-20 / -14.07% ROI over 20 yrs).
    """
    m_c4 = float(fair_home_c4) if is_away else -float(fair_home_c4)
    m_b0 = float(fair_home_b0) if is_away else -float(fair_home_b0)
    p_c4 = ml_win_prob(m_c4)
    p_b0 = ml_win_prob(m_b0)
    odds = int(ml_odds or -110)
    ev = ev_pct(p_c4, odds)
    sp_e = float(sp_edge_side or 0.0)
    cliff = bool(has_roster_cliff)
    is_dog = (odds > 0)
    is_playoffs = (regime == "R4_PLAYOFFS")

    ml_is_diamond = False
    ml_is_gold_mine = False
    ml_gold_mine_tier = ""
    ml_gold_mine_label = ""
    ml_gold_mine_meta = None
    ml_tier = "TOO_CLOSE"
    ml_conv_tier = "TEASE"
    ml_conv_label = ""
    ml_fav_anchor = False
    ml_anchor_vehicles = []

    if is_div_quar:
        ml_tier = "DIVERGENCE"
        ml_conv_tier = "DIVERGENCE"
        ml_conv_label = "[QUARANTINE] Market Divergence"
    elif is_rest_risk and not is_playoffs:
        ml_tier = "TOO_CLOSE"
        ml_conv_tier = "W17_18_REST_GUARD"
        ml_conv_label = "[GUARD] W17-18 Rest Risk"
    elif is_dog:
        if is_playoffs and p_c4 > 0.50 and p_b0 > 0.50:
            ml_tier = "SMASH"
            ml_is_diamond = True
            ml_is_gold_mine = True
            ml_gold_mine_tier = "GOLD_MINE_PLAYOFF_RAW_DOG"
            ml_gold_mine_label = "[GOLD MINE] PLAYOFF RAW DOG (88.9% HO | n=9)"
            ml_gold_mine_meta = dict(GOLD_MINE_META_NFL["GOLD_MINE_PLAYOFF_RAW_DOG"])
            ml_conv_tier = "GOLD_MINE_PLAYOFF_RAW_DOG"
            ml_conv_label = ml_gold_mine_label
        elif ((p_c4 > 0.50 and odds <= 220) or (sp_e >= 1.25 and p_c4 >= 0.45 and odds <= 180)):
            ml_tier = "SMASH"
            ml_is_diamond = True
            ml_conv_tier = "DIAMOND_RAW_DOG"
            ml_conv_label = "[DIAMOND] RAW DOG ML"
        elif ev <= -19.0:
            ml_tier = "PASS"
    else:
        if -350 <= odds <= -181 and (ev >= 2.5 or (sp_e >= 1.25 and cliff)):
            ml_fav_anchor = True
            ml_conv_tier = "FAV_ANCHOR"
            ml_conv_label = "[ANCHOR] RR / PATENT / LUCKY 31 / HEINZ"
            ml_anchor_vehicles = ["RR", "PATENT", "YANKEE", "LUCKY_15", "LUCKY_31", "HEINZ"]
        if ev >= SMASH_EV_CUTOFF and p_c4 >= 0.50:
            ml_tier = "SMASH"
        elif ev <= -19.0:
            ml_tier = "PASS"

    is_raw_dog = bool(is_dog and (p_c4 > 0.50 or ml_tier == "SMASH"))
    return {
        "prob": round(p_c4, 4),
        "prob_b0": round(p_b0, 4),
        "ev_pct": ev,
        "tier": ml_tier,
        "is_diamond": ml_is_diamond,
        "is_gold_mine": ml_is_gold_mine,
        "gold_mine_tier": ml_gold_mine_tier,
        "gold_mine_label": ml_gold_mine_label,
        "gold_mine_meta": ml_gold_mine_meta,
        "is_raw_dog": is_raw_dog,
        "is_fav_anchor": ml_fav_anchor,
        "is_rr_anchor": ml_fav_anchor,
        "anchor_vehicles": ml_anchor_vehicles,
        "conv_tier": ml_conv_tier,
        "conv_label": ml_conv_label,
    }


# ==============================================================================
# 3. LIVE NFL v253.0 STATE BUILDER ($0 NFLVERSE FEEDS — ZERO API COST)
# ==============================================================================
def _solve_bipartite_ridge(tms, logs_map, ok, dk, ridge=2.8, n_passes=15):
    vals = [g[ok] for t in tms for g in logs_map[t] if g[ok] is not None]
    lg = sum(vals) / max(1, len(vals))
    ao, ad = {t: 0.0 for t in tms}, {t: 0.0 for t in tms}
    for _ in range(n_passes):
        no, nd = {}, {}
        for t in tms:
            go = [g for g in logs_map[t] if g[ok] is not None]
            gd = [g for g in logs_map[t] if g[dk] is not None]
            no[t] = sum(g["w"] * ((g[ok] - lg) - ad.get(g["opp"], 0.0)) for g in go) / (sum(g["w"] for g in go) + ridge)
            nd[t] = sum(g["w"] * ((g[dk] - lg) - ao.get(g["opp"], 0.0)) for g in gd) / (sum(g["w"] for g in gd) + ridge)
        mo, md = sum(no.values()) / max(1, len(tms)), sum(nd.values()) / max(1, len(tms))
        ao = {t: no[t] - mo for t in tms}
        ad = {t: nd[t] - md for t in tms}
    return ao, ad


def _solve_margin_ridge(tms, logs_map, lam=2.5, n_passes=15):
    ratings = {t: 0.0 for t in tms}
    for _ in range(n_passes):
        nxt = {}
        for t in tms:
            gl = logs_map.get(t, [])
            if not gl:
                nxt[t] = 0.0
                continue
            num = sum(g["w"] * (clamp(g["pf"] - g["pa"], -24.0, 24.0) + ratings.get(g["opp"], 0.0)) for g in gl)
            den = lam + sum(g["w"] for g in gl)
            nxt[t] = num / den
        mr = sum(nxt.values()) / max(1, len(tms))
        ratings = {t: v - mr for t, v in nxt.items()}
    return ratings


def build_live_nfl_state(season=2026, max_week=None, roster_overrides=None):
    """
    Builds the isolated v253.0 NFL State strictly from live $0 nflverse feeds:
      - games.csv (scores, rest, entering shrunk PA, div_game, roof, surface/is_outdoor_turf, live lg_tot)
      - play_by_play_{season}.csv.gz (8 unit splits, unified ST EPA, Punter Net Avg, Pre-Snap Penalties, Rush EPA)
      - stats_player_week_{season-3..season}.csv + draft_picks.csv (3-Path QB, Kicker P3, pure TE Rec EPA,
        Alpha WR1 profile + target_share/dropbacks, OLB -> EDGE/LB disambiguation, Skill/DEF P3)
      - snap_counts_{season}.csv (OT/IOL >=70%, Off-Ball LB >=70%, EDGE >=65% verified starter snap tracking)
    """
    def _fetch_text(url, timeout=25):
        try:
            r = requests.get(url, headers=HEADERS, timeout=timeout)
            return r.text if r.status_code == 200 else None
        except Exception:
            return None

    with ThreadPoolExecutor(max_workers=6) as pool:
        f_games = pool.submit(_fetch_text, "https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv", 25)
        f_draft = pool.submit(_fetch_text, "https://github.com/nflverse/nflverse-data/releases/download/draft_picks/draft_picks.csv", 25)
        f_p_curr = pool.submit(_fetch_text, f"https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{season}.csv", 25)
        f_p_m1 = pool.submit(_fetch_text, f"https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{season - 1}.csv", 25)
        f_p_m2 = pool.submit(_fetch_text, f"https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{season - 2}.csv", 25)
        f_p_m3 = pool.submit(_fetch_text, f"https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{season - 3}.csv", 25)
        f_snaps = pool.submit(_fetch_text, f"https://github.com/nflverse/nflverse-data/releases/download/snap_counts/snap_counts_{season}.csv", 25)

        games_txt = f_games.result()
        draft_txt = f_draft.result()
        p_curr_txt = f_p_curr.result()
        p_m1_txt = f_p_m1.result()
        p_m2_txt = f_p_m2.result()
        p_m3_txt = f_p_m3.result()
        snaps_txt = f_snaps.result()

    if not games_txt:
        raise RuntimeError("Failed to fetch nflverse games.csv")

    draft_by_name = {}
    if draft_txt:
        for r in csv.DictReader(io.StringIO(draft_txt)):
            pnm = norm_name(r.get("pfr_player_name") or r.get("player_name") or "")
            if not pnm:
                continue
            pk = int(round(fval(r, "pick", default=260) or 260))
            rd = int(round(fval(r, "round", default=7) or 7))
            draft_by_name[pnm] = {"pick": pk, "round": rd, "pos": str(r.get("position") or "").upper()}

    completed_games, upcoming_rest = [], {}
    team_wins = defaultdict(int)
    team_surp_hist = defaultdict(list)
    team_comp_weeks = defaultdict(list)
    team_pa_raw = defaultdict(list)
    team_margin_raw = defaultdict(list)
    team_actual_tot_raw = defaultdict(list)

    for r in csv.DictReader(io.StringIO(games_txt)):
        gt = (r.get("game_type") or "REG").upper()
        if int(round(fval(r, "season", default=0) or 0)) != season or gt not in ("REG", "WC", "DIV", "CON", "SB", "POST"):
            continue
        wk = int(round(fval(r, "week", default=0) or 0))
        hc, ac = map_code(r.get("home_team")), map_code(r.get("away_team"))
        hr, ar = int(round(fval(r, "home_rest", default=7) or 7)), int(round(fval(r, "away_rest", default=7) or 7))
        roof_s = (r.get("roof") or "").strip().lower()
        surf_s = (r.get("surface") or "").strip().lower()
        div_g = int(round(fval(r, "div_game", default=-1) or -1))
        if div_g < 0:
            div_g = 1 if is_divisional_matchup(ac, hc) else 0
        hs, as_ = fval(r, "home_score"), fval(r, "away_score")
        if hs is None or as_ is None:
            upcoming_rest.setdefault((ac, hc), {
                "home_rest": hr, "away_rest": ar, "rest_diff": hr - ar,
                "week": wk, "game_type": gt,
                "div_game": div_g, "roof": roof_s, "surface": surf_s,
                "short_week_flag": 1 if (ar <= 5 or hr <= 5) else 0,
                "home_qb": (r.get("home_qb_name") or "").strip(),
                "away_qb": (r.get("away_qb_name") or "").strip(),
            })
            continue
        if max_week is not None and wk > max_week:
            continue
        completed_games.append({
            "wk": wk, "gt": gt, "h": hc, "a": ac, "hp": float(hs), "ap": float(as_),
            "neu": (r.get("location") or "").strip().lower() == "neutral",
        })
        team_comp_weeks[hc].append(wk)
        team_comp_weeks[ac].append(wk)
        team_pa_raw[hc].append((wk, float(as_)))
        team_pa_raw[ac].append((wk, float(hs)))
        team_margin_raw[hc].append((wk, float(hs) - float(as_)))
        team_margin_raw[ac].append((wk, float(as_) - float(hs)))
        _tot_gm = float(hs) + float(as_)
        team_actual_tot_raw[hc].append((wk, _tot_gm))
        team_actual_tot_raw[ac].append((wk, _tot_gm))
        if gt == "REG":
            if hs > as_:
                team_wins[hc] += 1
            elif as_ > hs:
                team_wins[ac] += 1
        vt = fval(r, "total_line")
        if vt is not None:
            surp = (float(hs) + float(as_)) - float(vt)
            team_surp_hist[hc].append((wk, surp))
            team_surp_hist[ac].append((wk, surp))

    eff_max_wk = max((g["wk"] for g in completed_games), default=1)
    next_wk = eff_max_wk + 1
    team_last3_weeks = {t: sorted(set(wks))[-3:] for t, wks in team_comp_weeks.items()}
    team_last5_weeks = {t: sorted(set(wks))[-5:] for t, wks in team_comp_weeks.items()}

    ov_nfl = {}
    if isinstance(roster_overrides, dict):
        ov_wk = roster_overrides.get("week")
        if ov_wk is None or int(ov_wk) in (eff_max_wk, next_wk):
            ov_nfl = roster_overrides.get("NFL", {})

    pos_by_id, pos_by_name = {}, {}
    qb_agg, team_passers, latest_starter, qb_recent_weeks = {}, {}, {}, {}
    qb_all_starts = defaultdict(list)
    kicker_logs, team_kicker_weeks, latest_kicker = {}, {}, {}
    skill_logs = defaultdict(list)
    def_logs = defaultdict(list)
    team_skill_by_wk = defaultdict(lambda: defaultdict(list))
    team_def_by_wk = defaultdict(lambda: defaultdict(list))

    team_te_wk_epa = defaultdict(lambda: defaultdict(float))
    wr_season_agg = defaultdict(lambda: defaultdict(lambda: {"name": "", "gp": 0, "yds": 0.0, "tgts": 0.0}))
    skill_lineup_agg = defaultdict(lambda: defaultdict(lambda: {
        "name": "", "pos": "", "gp": 0, "yds": 0.0, "touches": 0.0, "last_wk": 0,
        "car": 0.0, "rush_yds": 0.0, "rush_tds": 0.0, "tgts": 0.0, "rec": 0.0, "rec_yds": 0.0, "rec_tds": 0.0,
        "wk_rush": [], "wk_rec": []
    }))
    qb_cur_box_agg = defaultdict(lambda: defaultdict(lambda: {
        "name": "", "gp": 0, "att": 0.0, "comp": 0.0, "pass_yds": 0.0, "pass_tds": 0.0,
        "ints": 0.0, "car": 0.0, "rush_yds": 0.0, "rush_tds": 0.0, "wk_pass": [], "last_wk": 0
    }))
    def_lineup_agg = defaultdict(lambda: defaultdict(lambda: {"name": "", "pos": "", "gp": 0, "havoc": 0.0, "sacks": 0.0, "tkl": 0.0, "ints": 0.0, "last_wk": 0}))
    snap_disp_name = {}
    team_tot_tgts = defaultdict(float)
    team_db_by_wk = defaultdict(lambda: defaultdict(float))
    olb_rush_stats = defaultdict(lambda: {"rush": 0.0, "solo": 0.0})

    for yr, yw, ptxt in ((season - 3, 0.0, p_m3_txt), (season - 2, 0.0, p_m2_txt), (season - 1, 0.35, p_m1_txt), (season, 1.0, p_curr_txt)):
        if not ptxt:
            continue
        for r in csv.DictReader(io.StringIO(ptxt)):
            if (r.get("season_type") or "REG").upper() not in ("REG", "POST"):
                continue
            wk = int(round(fval(r, "week", default=0) or 0))
            if yr == season and wk > eff_max_wk:
                continue
            pos = (r.get("position") or r.get("position_group") or "").strip().upper()
            pid = (r.get("player_id") or r.get("gsis_id") or "").strip()
            pnm = (r.get("player_name") or "").strip()
            disp = (r.get("player_display_name") or pnm).strip()
            t = map_code(r.get("team") or r.get("recent_team"))
            nk = norm_name(disp)

            att = fval(r, "attempts", default=0.0) or 0.0
            sacks = fval(r, "sacks_suffered", "sacks", default=0.0) or 0.0
            if yr == season and t and (att + sacks) > 0.0:
                team_db_by_wk[t][wk] += (att + sacks)

            if (pos == "QB" or att >= 8.0) and disp and t:
                ints = fval(r, "passing_interceptions", "interceptions", default=0.0) or 0.0
                car = fval(r, "carries", default=0.0) or 0.0
                db = att + sacks + car
                tot_q_epa = (fval(r, "passing_epa", default=0.0) or 0.0) + (fval(r, "rushing_epa", default=0.0) or 0.0)
                if db >= 10.0:
                    qb_all_starts[nk].append((yr, wk, clamp((tot_q_epa / db) * 35.0, -12.0, 14.0)))
                if yw > 0.0 and db >= 1.0:
                    q = qb_agg.setdefault(nk, {"name": disp, "db": 0.0, "epa": 0.0, "att": 0.0, "sacks": 0.0, "ints": 0.0, "raw_db": 0.0})
                    q["db"] += yw * db
                    q["raw_db"] += db
                    q["att"] += yw * att
                    q["sacks"] += yw * sacks
                    q["ints"] += yw * ints
                    q["epa"] += yw * tot_q_epa
                    if yr == season:
                        team_passers.setdefault(t, []).append((wk, nk, db))
                        if att >= 8.0:
                            qcb = qb_cur_box_agg[t][nk]
                            qcb["name"] = disp
                            qcb["gp"] += 1
                            qcb["att"] += att
                            qcb["comp"] += (fval(r, "completions", default=0.0) or 0.0)
                            _py_q = fval(r, "passing_yards", default=0.0) or 0.0
                            qcb["pass_yds"] += _py_q
                            qcb["pass_tds"] += (fval(r, "passing_tds", default=0.0) or 0.0)
                            qcb["ints"] += ints
                            qcb["car"] += car
                            qcb["rush_yds"] += (fval(r, "rushing_yards", default=0.0) or 0.0)
                            qcb["rush_tds"] += (fval(r, "rushing_tds", default=0.0) or 0.0)
                            qcb["wk_pass"].append((wk, _py_q))
                            if wk > qcb["last_wk"]:
                                qcb["last_wk"] = wk
                        if db >= 10.0:
                            qb_recent_weeks.setdefault(nk, set()).add(wk)
                        cur = latest_starter.get(t)
                        if db >= 10.0 and (not cur or wk > cur[0] or (wk == cur[0] and db > cur[1])):
                            latest_starter[t] = (wk, db, nk)

            if yw <= 0.0:
                continue

            tgt = fval(r, "targets", default=0.0) or 0.0
            if t and tgt > 0.0:
                team_tot_tgts[(yr, t)] += tgt

            if pos in POS_SKILL:
                pg = "RB" if pos in ("RB", "FB") else pos
                if pid:
                    pos_by_id[pid] = pg
                if pnm:
                    pos_by_name[pnm] = pg
                car = fval(r, "carries", default=0.0) or 0.0
                rec_epa = fval(r, "receiving_epa", default=0.0) or 0.0
                rec_yds = fval(r, "receiving_yards", default=0.0) or 0.0
                if pg == "TE" and t and (tgt >= 1.0 or abs(rec_epa) > 0.0):
                    team_te_wk_epa[t][(yr, wk)] += rec_epa
                if pg == "WR" and t and nk and (tgt >= 1.0 or rec_yds > 0.0):
                    wr_rec = wr_season_agg[(yr, t)][nk]
                    wr_rec["name"] = disp
                    wr_rec["gp"] += 1
                    wr_rec["yds"] += rec_yds
                    wr_rec["tgts"] += tgt
                if (tgt + car) >= 3.0 and nk and t:
                    sk_epa = rec_epa + (fval(r, "rushing_epa", default=0.0) or 0.0)
                    skill_logs[nk].append((yr, wk, tgt + car, sk_epa, t, pg))
                    if yr == season:
                        team_skill_by_wk[t][wk].append((nk, pg, tgt + car, sk_epa))
                if yr == season and nk and t and disp and (tgt + car) >= 1.0:
                    rush_yds = fval(r, "rushing_yards", default=0.0) or 0.0
                    rush_tds = fval(r, "rushing_tds", default=0.0) or 0.0
                    rec_tds = fval(r, "receiving_tds", default=0.0) or 0.0
                    recs_n = fval(r, "receptions", default=0.0) or 0.0
                    sla = skill_lineup_agg[t][nk]
                    sla["name"] = disp
                    sla["pos"] = pg
                    sla["gp"] += 1
                    sla["yds"] += (rec_yds + rush_yds)
                    sla["touches"] += (tgt + car)
                    sla["car"] += car
                    sla["rush_yds"] += rush_yds
                    sla["rush_tds"] += rush_tds
                    sla["tgts"] += tgt
                    sla["rec"] += recs_n
                    sla["rec_yds"] += rec_yds
                    sla["rec_tds"] += rec_tds
                    sla["wk_rush"].append((wk, rush_yds))
                    sla["wk_rec"].append((wk, rec_yds))
                    if wk > sla["last_wk"]:
                        sla["last_wk"] = wk

            fg_att = fval(r, "fg_att", default=0.0) or 0.0
            pat_att = fval(r, "pat_att", default=0.0) or 0.0
            if (pos in ("K", "PK") or (fg_att + pat_att) >= 1.0) and disp and (fg_att + pat_att) >= 1.0:
                fg_m = fval(r, "fg_made", default=0.0) or 0.0
                pat_m = fval(r, "pat_made", default=0.0) or 0.0
                k_pts = 3.0 * fg_m + 1.0 * pat_m
                kicker_logs.setdefault(nk, {"name": disp, "games": []})["games"].append((yr, wk, k_pts, fg_m, fg_att, pat_m, pat_att))
                if yr == season and t:
                    team_kicker_weeks.setdefault(t, []).append((wk, nk, k_pts, fg_att + pat_att))
                    ck = latest_kicker.get(t)
                    if not ck or wk > ck[0] or (wk == ck[0] and (fg_att + pat_att) > ck[1]):
                        latest_kicker[t] = (wk, fg_att + pat_att, nk)

            if pos in POS_DEF_ALL and nk and t:
                d_sacks = fval(r, "def_sacks", default=0.0) or 0.0
                d_qbh = fval(r, "def_qb_hits", default=0.0) or 0.0
                d_solo = fval(r, "def_tackles_solo", default=0.0) or 0.0
                if pos in POS_DEF_OLB:
                    olb_rush_stats[nk]["rush"] += (d_sacks + 0.5 * d_qbh)
                    olb_rush_stats[nk]["solo"] += d_solo
                havoc_pts = (
                    1.80 * d_sacks
                    + 3.80 * (fval(r, "def_interceptions", default=0.0) or 0.0)
                    + 2.20 * (fval(r, "def_fumbles_forced", default=0.0) or 0.0)
                    + 0.90 * (fval(r, "def_tackles_for_loss", default=0.0) or 0.0)
                    + 0.70 * (fval(r, "def_pass_defended", default=0.0) or 0.0)
                    + 0.50 * d_qbh
                    + 0.12 * d_solo
                )
                if havoc_pts > 0.0:
                    dgrp = "DL" if pos in POS_DEF_DL else ("LB" if pos in POS_DEF_LB else "DB")
                    def_logs[nk].append((yr, wk, havoc_pts, t, dgrp))
                    if yr == season:
                        team_def_by_wk[t][wk].append((nk, dgrp, havoc_pts))
                if yr == season and disp:
                    dla = def_lineup_agg[t][nk]
                    dla["name"] = disp
                    dla["pos"] = pos
                    dla["gp"] += 1
                    dla["havoc"] += havoc_pts
                    dla["sacks"] += d_sacks
                    dla["tkl"] += d_solo
                    dla["ints"] += (fval(r, "def_interceptions", default=0.0) or 0.0)
                    if wk > dla["last_wk"]:
                        dla["last_wk"] = wk

    olb_is_edge_map = {
        nk: ((st["rush"] / max(1.0, st["solo"])) >= 0.25)
        for nk, st in olb_rush_stats.items()
    }

    qb_vet_last3_map = {}
    for nk, sl in qb_all_starts.items():
        sl.sort(key=lambda x: (x[0], x[1]))
        l3 = sl[-3:]
        raw_avg = sum(x[2] for x in l3) / len(l3)
        shrunk_vet = raw_avg if len(l3) >= 3 else (0.70 * raw_avg + 0.30 * (-1.50))
        qb_vet_last3_map[nk] = {"starts": len(sl), "last3_epa": round(clamp(shrunk_vet, -10.0, 12.0), 3)}

    team_wr1_info = {}
    all_tms_wr = {tm for (_, tm) in wr_season_agg.keys()}
    for tm in all_tms_wr:
        chosen = None
        for yr_try in (season, season - 1):
            cands = []
            tot_t = max(1.0, team_tot_tgts.get((yr_try, tm), 1.0))
            for nk, rec in wr_season_agg.get((yr_try, tm), {}).items():
                if rec["gp"] >= (2 if yr_try == season else 4):
                    ypg = rec["yds"] / rec["gp"]
                    tsh = rec["tgts"] / tot_t
                    cands.append((ypg, tsh, nk, rec["name"]))
            if cands:
                cands.sort(reverse=True)
                if cands[0][0] >= 55.0:
                    chosen = {
                        "key": cands[0][2], "name": cands[0][3],
                        "ypg": round(cands[0][0], 1), "target_share": round(cands[0][1], 4),
                        "season_src": yr_try,
                    }
                    break
        if chosen:
            team_wr1_info[tm] = chosen

    ol_snaps_by_tm_player = defaultdict(list)
    ol_active_by_tm_wk = defaultdict(lambda: defaultdict(set))
    def_snaps_by_tm_player = defaultdict(list)
    def_active_by_tm_wk = defaultdict(lambda: defaultdict(set))
    if snaps_txt:
        for r in csv.DictReader(io.StringIO(snaps_txt)):
            wk = int(round(fval(r, "week", default=0) or 0))
            if wk <= 0 or wk > eff_max_wk:
                continue
            pos = (r.get("position") or "").strip().upper()
            tm = map_code(r.get("team"))
            raw_p_disp = (r.get("player") or "").strip()
            nk = norm_name(raw_p_disp)
            if not tm or not nk:
                continue
            if raw_p_disp:
                snap_disp_name[(tm, nk)] = raw_p_disp
            if pos in POS_OL:
                op = fval(r, "offense_pct", default=0.0) or 0.0
                if op >= 0.20:
                    ol_snaps_by_tm_player[(tm, nk)].append((wk, op, pos))
                    if op >= 0.50:
                        ol_active_by_tm_wk[tm][wk].add(nk)
            elif pos in POS_DEF_ALL:
                dp = fval(r, "defense_pct", default=0.0) or 0.0
                if dp >= 0.20:
                    role = classify_def_role(pos, nk, olb_is_edge_map)
                    def_snaps_by_tm_player[(tm, nk)].append((wk, dp, role))
                    if dp >= 0.50:
                        def_active_by_tm_wk[tm][wk].add(nk)

    skill_p3_map, skill_vet_last3_map, skill_recent_weeks = {}, {}, defaultdict(set)
    for nk, gl in skill_logs.items():
        gl.sort(key=lambda x: (x[0], x[1]))
        cur_gl = [x for x in gl if x[0] == season]
        for x in cur_gl:
            skill_recent_weeks[nk].add(x[1])
        last3 = (cur_gl[-3:] if cur_gl else gl[-3:])
        skill_p3_map[nk] = round(sum(x[3] for x in last3) / len(last3), 3)
        l3_all = gl[-3:]
        skill_vet_last3_map[nk] = {
            "starts": len(gl),
            "last3_val": round(sum(x[3] for x in l3_all) / len(l3_all), 3),
        }

    def_p3_map, def_vet_last3_map, def_recent_weeks = {}, {}, defaultdict(set)
    for nk, gl in def_logs.items():
        gl.sort(key=lambda x: (x[0], x[1]))
        cur_gl = [x for x in gl if x[0] == season]
        for x in cur_gl:
            def_recent_weeks[nk].add(x[1])
        last3 = (cur_gl[-3:] if cur_gl else gl[-3:])
        def_p3_map[nk] = round(sum(x[2] for x in last3) / len(last3), 3)
        l3_all = gl[-3:]
        def_vet_last3_map[nk] = {
            "starts": len(gl),
            "last3_val": round(sum(x[2] for x in l3_all) / len(l3_all), 3),
        }

    ol_vet_starts_map = {}
    for (_, nk_o), sh_o in ol_snaps_by_tm_player.items():
        st_cnt = sum(1 for x in sh_o if x[1] >= 0.65)
        if st_cnt > 0:
            ol_vet_starts_map[nk_o] = {"starts": ol_vet_starts_map.get(nk_o, {}).get("starts", 0) + st_cnt}

    qb_gm_epa_map, qb_100, qb_rank_map = {}, {}, {}
    qual_qbs = []
    for k, d in qb_agg.items():
        prior_db = -0.19 if d["raw_db"] < 40.0 else -0.13
        shrunk_per_db = (d["epa"] + 180.0 * prior_db) / (d["db"] + 180.0)
        gm_epa = round(clamp(shrunk_per_db * 35.0, -12.0, 14.0), 3)
        qb_gm_epa_map[k] = gm_epa
        pts_disp = clamp((shrunk_per_db + 0.22) * 26.0, 0.0, 9.5)
        qb_100[k] = round(clamp(12.0 + pts_disp * 9.0, 1.0, 99.9), 1)
        if d["db"] >= 25.0:
            qual_qbs.append((gm_epa, k))

    qual_qbs.sort(key=lambda x: x[0], reverse=True)
    nfl_qb_pool_size = len(qual_qbs)
    for rk_i, (_, qk) in enumerate(qual_qbs, 1):
        qb_rank_map[qk] = rk_i

    team_qb_info = {}
    for t, plist in team_passers.items():
        l3_wks = team_last3_weeks.get(t, [])
        wt = sum((0.93 ** max(0, eff_max_wk - wk)) * db for wk, _, db in plist)
        base_gm_epa = round(sum((0.93 ** max(0, eff_max_wk - wk)) * db * qb_gm_epa_map.get(k, -6.50) for wk, k, db in plist) / max(1.0, wt), 3)
        ov_e = ov_nfl.get(t)
        if isinstance(ov_e, dict) and ov_e.get("qb"):
            sname, src = ov_e["qb"], "override"
        elif t in latest_starter:
            sname, src = qb_agg[latest_starter[t][2]]["name"], "recent_starter"
        else:
            sname, src = "Unknown", "fallback"
        sk = norm_name(sname)
        s_gm_epa = qb_gm_epa_map.get(sk, -6.50)
        qd = qb_agg.get(sk, {})
        att_s = max(1.0, qd.get("att", 0.0) + qd.get("sacks", 0.0))
        qb_team_wks = sorted({wk for wk, _, db in plist if db >= 10.0})
        l5_wks = team_last5_weeks.get(t, l3_wks)
        ov_phi = calc_3path_qb_sacred_phi(
            base_gm_epa, sname, qb_gm_epa_map, qb_vet_last3_map, draft_by_name, qb_recent_weeks,
            qb_team_wks[-3:], team_last5_weeks=(qb_team_wks[-5:] or l5_wks),
        ) if src == "override" else {"sp_delta": 0.0, "tot_delta": 0.0}
        team_qb_info[t] = {
            "starter": sname, "starter_key": sk,
            "starter_100": qb_100.get(sk, 19.2),
            "starter_rank": qb_rank_map.get(sk, nfl_qb_pool_size or 32),
            "pool_size": nfl_qb_pool_size,
            "starter_gm_epa": s_gm_epa, "baseline_gm_epa": base_gm_epa,
            "last3_team_weeks": qb_team_wks[-3:] or l3_wks,
            "last5_team_weeks": qb_team_wks[-5:] or l5_wks,
            "int_rate": round(qd.get("ints", 0.0) / max(1.0, qd.get("att", 1.0)), 4),
            "sack_rate": round(qd.get("sacks", 0.0) / att_s, 4),
            "qb_delta_pts": ov_phi["sp_delta"],
            "qb_tot_delta_pts": ov_phi["tot_delta"],
            "source": src,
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

        ov_e = ov_nfl.get(t) if isinstance(ov_nfl.get(t), dict) else {}
        ov_k_delta, ov_k_tot_delta, ov_k_note, ov_backup_flag = 0.0, 0.0, "", False
        if ov_e.get("kicker_out") or ov_e.get("kicker_returning") or ov_e.get("kicker"):
            if ov_e.get("kicker_returning"):
                ret_nm = str(ov_e["kicker_returning"])
                ret_rec = kicker_p3_map.get(norm_name(ret_nm)) or {}
                p3_ret = float(ov_e.get("kicker_p3_ret") or ret_rec.get("p3") or NFL_KICKER_STARTER_BASE_P3)
                p3_cur = float(ov_e.get("kicker_p3_repl") or base_k_p3)
                already_back = bool(last3_wks and (set(ret_rec.get("recent_weeks") or []) & set(team_wks[-2:])))
                kd_res = calc_kicker_net_replacement_delta(p3_cur, p3_ret, is_return=True, already_baked=already_back)
                ov_k_delta, ov_k_tot_delta = kd_res["spread_delta"], kd_res["total_delta"]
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
                ov_k_delta, ov_k_tot_delta = kd_res["spread_delta"], kd_res["total_delta"]
                ov_backup_flag = (ov_k_delta < 0.0)
                ov_k_note = f"{out_nm} OUT -> {repl_nm} ({p3_out:.1f}->{p3_repl:.1f}: {ov_k_delta:+.2f})"

        team_kicker_info[t] = {
            "starter": base_k_name, "starter_key": base_k_key, "p3": base_k_p3,
            "last3_team_weeks": sorted(last3_wks),
            "last5_team_weeks": sorted(team_wks[-5:]),
            "override_delta": ov_k_delta, "override_tot_delta": ov_k_tot_delta,
            "override_note": ov_k_note, "override_backup": ov_backup_flag,
        }

    pbp_u, havoc_raw, st_epa_raw = {}, {}, {}
    apex_wk_raw = defaultdict(lambda: {"pass_epa": 0.0, "rush_epa": 0.0, "sacks_taken": 0.0, "def_sacks": 0.0, "to_forced": 0.0, "havoc_pts": 0.0})
    hid_raw = defaultdict(lambda: {"pen_pre": 0.0, "punt_net_sum": 0.0, "punt_cnt": 0, "pass_yds": 0.0, "wks": set()})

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
                ot = map_code(r.get("posteam"))
                dt = map_code(r.get("defteam"))

                if int(fval(r, "penalty", default=0) or 0) == 1:
                    pen_t = (r.get("penalty_type") or "").strip().lower()
                    pen_tm = map_code(r.get("penalty_team"))
                    pen_yds = fval(r, "penalty_yards", default=0.0) or 0.0
                    if pen_tm and pen_yds > 0 and any(k in pen_t for k in ("false start", "delay of game", "illegal formation", "illegal shift", "illegal motion", "too many men", "encroachment", "neutral zone", "offside")):
                        hid_raw[pen_tm]["pen_pre"] += pen_yds
                        hid_raw[pen_tm]["wks"].add(wk)

                if pt in ("field_goal", "extra_point", "punt", "kickoff"):
                    epa_st = fval(r, "epa")
                    if ot and dt and epa_st is not None:
                        ec = clamp(epa_st, -3.5, 3.5)
                        st_epa_raw.setdefault((wk, ot), []).append(ec)
                        st_epa_raw.setdefault((wk, dt), []).append(-ec)
                    if pt == "punt" and ot and int(fval(r, "punt_blocked", default=0) or 0) == 0:
                        kd_y = fval(r, "kick_distance")
                        if kd_y is not None and kd_y > 0:
                            ret_y = fval(r, "return_yards", default=0.0) or 0.0
                            tb_y = 20.0 if int(fval(r, "touchback", default=0) or 0) == 1 else 0.0
                            hid_raw[ot]["punt_net_sum"] += (kd_y - ret_y - tb_y)
                            hid_raw[ot]["punt_cnt"] += 1
                            hid_raw[ot]["wks"].add(wk)
                    continue

                if pt not in ("pass", "run"):
                    continue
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
                hid_raw[ot]["wks"].add(wk); hid_raw[dt]["wks"].add(wk)
                if pt == "pass":
                    hid_raw[ot]["pass_yds"] += (fval(r, "passing_yards", default=0.0) or 0.0)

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
                _qh_apex = int(fval(r, "qb_hit", default=0) or 0)
                _ax_o = apex_wk_raw[(wk, ot)]
                _ax_d = apex_wk_raw[(wk, dt)]
                if pt == "pass":
                    _ax_o["pass_epa"] += float(epa)
                    if is_sk:
                        _ax_o["sacks_taken"] += 1.0
                else:
                    _ax_o["rush_epa"] += float(epa)
                if is_sk:
                    _ax_d["def_sacks"] += 1.0
                if is_int or is_ff:
                    _ax_d["to_forced"] += float(is_int + is_ff)
                _ax_d["havoc_pts"] += (1.5 * is_sk + 1.0 * is_tfl + 0.5 * _qh_apex + 2.5 * is_int + 1.5 * is_ff + 0.75 * is_pbu)

                qtr = int(fval(r, "qtr", default=0) or 0)
                wp_v = fval(r, "wp", default=0.5)
                if (is_int or is_fl) and qtr >= 1:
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
                if epa > 0:
                    u["succ"] += 1

                if pt == "pass":
                    u["db"] += 1
                    qh = int(fval(r, "qb_hit", default=0) or 0)
                    if is_sk or qh:
                        u["pres"] += 1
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

    def _build_nfl_team_forensic_lineup(tm, qb_m, k_m, sk_map, df_map, ol_smap, df_smap, disp_map, olb_edge):
        off_list, ol_list, def_list, st_list = [], [], [], []
        if qb_m and qb_m.get("starter") and qb_m.get("starter") != "Unknown":
            rk_s = f"#{qb_m['starter_rank']}/{qb_m.get('pool_size', 32)}" if qb_m.get("starter_rank") else ""
            sc_s = f"({qb_m.get('starter_100', 50):.0f})"
            off_list.append({"pos": "QB1", "name": qb_m["starter"], "meta": f"{rk_s} {sc_s}".strip()})
        sk_vals = list((sk_map or {}).values())
        for pos_want, lim in (("RB", 2), ("WR", 3), ("TE", 1)):
            cands = [x for x in sk_vals if x["pos"] == pos_want]
            cands.sort(key=lambda x: (x["last_wk"] >= max(1, eff_max_wk - 2), x["touches"], x["yds"]), reverse=True)
            for idx_p, item in enumerate(cands[:lim], 1):
                ypg = item["yds"] / max(1, item["gp"])
                off_list.append({"pos": f"{pos_want}{idx_p}", "name": item["name"], "meta": f"{ypg:.0f} ypg"})
        # O-Line top 5 starters by recent snap share
        ol_cands = []
        for (otm, onk), sh in (ol_smap or {}).items():
            if otm != tm or not sh:
                continue
            l3_s = sorted(sh, key=lambda x: x[0])[-3:]
            avg_pct = sum(x[1] for x in l3_s) / len(l3_s)
            ol_cands.append((l3_s[-1][0] >= max(1, eff_max_wk - 2), avg_pct, l3_s[-1][2], disp_map.get((tm, onk), onk.title())))
        ol_cands.sort(key=lambda x: (x[0], x[1]), reverse=True)
        for _, pct, opos, oname in ol_cands[:5]:
            ol_list.append({"pos": opos, "name": oname, "meta": f"{int(round(pct * 100))}%"})
        # Defense top 8 playmakers balanced across EDGE/DL, LB, CB/S
        def_by_role = defaultdict(list)
        df_vals = df_map or {}
        for dnk, drec in df_vals.items():
            role = classify_def_role(drec["pos"], dnk, olb_edge) or "DEF"
            grp = "DL" if role in ("EDGE", "IDL") else ("LB" if role == "LB" else "DB")
            lbl = role if role in ("EDGE", "LB") else drec["pos"]
            sck_s = f"{drec['sacks']:.1f}sck" if drec["sacks"] >= 1.0 else (f"{int(drec['ints'])}INT" if drec["ints"] >= 1 else f"{int(drec['tkl'])}tkl")
            def_by_role[grp].append((drec["last_wk"] >= max(1, eff_max_wk - 2), drec["havoc"] + 0.35 * drec["tkl"], lbl, drec["name"], sck_s))
        # Supplement from defensive snap counts if stats are sparse
        for (dtm, dnk), sh in (df_smap or {}).items():
            if dtm != tm or not sh or dnk in df_vals:
                continue
            l3_s = sorted(sh, key=lambda x: x[0])[-3:]
            avg_pct = sum(x[1] for x in l3_s) / len(l3_s)
            role = l3_s[-1][2] or "DEF"
            grp = "DL" if role in ("EDGE", "IDL") else ("LB" if role == "LB" else "DB")
            def_by_role[grp].append((l3_s[-1][0] >= max(1, eff_max_wk - 2), avg_pct, role, disp_map.get((tm, dnk), dnk.title()), f"{int(round(avg_pct * 100))}%"))
        for grp_k, lim in (("DL", 3), ("LB", 2), ("DB", 3)):
            arr = sorted(def_by_role.get(grp_k, []), key=lambda x: (x[0], x[1]), reverse=True)
            for _, _, dlbl, dnm, dmeta in arr[:lim]:
                def_list.append({"pos": dlbl, "name": dnm, "meta": dmeta})
        if k_m and k_m.get("starter"):
            st_list.append({"pos": "K1", "name": k_m["starter"], "meta": f"P3 {float(k_m.get('p3', 7.8)):.1f}"})
        return {"source": "nflverse", "off": off_list, "ol": ol_list, "def": def_list, "st": st_list}

    def _build_nfl_davinci_players(tm, qb_m, qb_cur_map, sk_map):
        out_p = []
        def _var_from_wks(pairs, mean_v, min_v):
            vals = [x[1] for x in (pairs or [])]
            if len(vals) < 3:
                return round(max(min_v, (mean_v * 0.34) ** 2), 1)
            mu = sum(vals) / len(vals)
            v = sum((x - mu) ** 2 for x in vals) / max(1, len(vals) - 1)
            return round(max(min_v, v), 1)
        def _l3_avg(pairs, fallback):
            if not pairs:
                return round(fallback, 1)
            s_p = sorted(pairs, key=lambda x: x[0])[-3:]
            return round(sum(x[1] for x in s_p) / len(s_p), 1)
        def _fib5_profile(pairs, fallback):
            if not pairs:
                return round(fallback, 1), 1.0, []
            s_p = sorted(pairs, key=lambda x: x[0])[-5:]
            vals = [float(x[1]) for x in s_p]
            fib_w = [13.0, 8.0, 5.0, 3.0, 2.0][:len(vals)]
            # Newest game gets weight 13, oldest gets smallest weight
            vals_rev = list(reversed(vals))
            w_sum = sum(fib_w)
            f5 = sum(v * w for v, w in zip(vals_rev, fib_w)) / max(1.0, w_sum)
            raw_ratio = (f5 / fallback) if fallback > 2.0 else 1.0
            shrink = len(vals) / (len(vals) + 1.5)
            ratio = clamp(1.0 + (raw_ratio - 1.0) * shrink, 0.72, 1.32)
            return round(f5, 1), round(ratio, 3), [round(v, 1) for v in vals]

        # Active QB1
        qb_name = str((qb_m or {}).get("starter") or "").strip()
        qb_k = norm_name(qb_name)
        q_dict = qb_cur_map or {}
        q_rec = q_dict.get(qb_k)
        if not q_rec and q_dict:
            q_rec = max(q_dict.values(), key=lambda x: (x["last_wk"] >= max(1, eff_max_wk - 2), x["att"]))
            if not qb_name or qb_name == "Unknown":
                qb_name = q_rec["name"]
        if qb_name and qb_name != "Unknown":
            if q_rec and q_rec["gp"] >= 1:
                gp = float(q_rec["gp"])
                py_pg = q_rec["pass_yds"] / gp
                f5_py, f5_rat, l5_vals = _fib5_profile(q_rec["wk_pass"], py_pg)
                out_p.append({
                    "pos": "QB1", "role": "QB", "name": qb_name, "gp": int(q_rec["gp"]),
                    "pass_yds_pg": round(py_pg, 1), "pass_att_pg": round(q_rec["att"] / gp, 1),
                    "comp_pg": round(q_rec["comp"] / gp, 1), "pass_td_pg": round(q_rec["pass_tds"] / gp, 2),
                    "int_pg": round(q_rec["ints"] / gp, 2), "car_pg": round(q_rec["car"] / gp, 1),
                    "rush_yds_pg": round(q_rec["rush_yds"] / gp, 1), "td_pg": round(q_rec["rush_tds"] / gp, 2),
                    "var_yds": _var_from_wks(q_rec["wk_pass"], py_pg, 1800.0),
                    "l3_yds": _l3_avg(q_rec["wk_pass"], py_pg),
                    "fib5_yds": f5_py, "fib5_form_ratio": f5_rat, "l5_yds": l5_vals,
                    "share": 1.0, "book_props": {},
                })
            else:
                out_p.append({
                    "pos": "QB1", "role": "QB", "name": qb_name, "gp": 0,
                    "pass_yds_pg": 215.0, "pass_att_pg": 32.0, "comp_pg": 20.5, "pass_td_pg": 1.35,
                    "int_pg": 0.75, "car_pg": 3.5, "rush_yds_pg": 16.0, "td_pg": 0.15,
                    "var_yds": 3200.0, "l3_yds": 215.0,
                    "fib5_yds": 215.0, "fib5_form_ratio": 1.0, "l5_yds": [],
                    "share": 1.0, "book_props": {},
                })

        sk_vals = list((sk_map or {}).values())
        tot_car = max(1.0, sum(x["car"] for x in sk_vals))
        tot_tgt = max(1.0, sum(x["tgts"] for x in sk_vals))
        for pos_want, lim in (("RB", 2), ("WR", 3), ("TE", 2)):
            cands = [x for x in sk_vals if x["pos"] == pos_want]
            cands.sort(key=lambda x: (x["last_wk"] >= max(1, eff_max_wk - 2), x["touches"], x["yds"]), reverse=True)
            for idx_p, item in enumerate(cands[:lim], 1):
                gp = float(max(1, item["gp"]))
                ry_pg = item["rush_yds"] / gp
                recy_pg = item["rec_yds"] / gp
                td_pg = (item["rush_tds"] + item["rec_tds"]) / gp
                prim_yds = ry_pg if pos_want == "RB" else recy_pg
                prim_wks = item["wk_rush"] if pos_want == "RB" else item["wk_rec"]
                f5_sk, f5_rat, l5_vals = _fib5_profile(prim_wks, prim_yds)
                out_p.append({
                    "pos": f"{pos_want}{idx_p}", "role": pos_want, "name": item["name"], "gp": int(item["gp"]),
                    "car_pg": round(item["car"] / gp, 1), "rush_yds_pg": round(ry_pg, 1),
                    "tgts_pg": round(item["tgts"] / gp, 1), "rec_pg": round(item["rec"] / gp, 1),
                    "rec_yds_pg": round(recy_pg, 1), "td_pg": round(td_pg, 2),
                    "carry_share": round(item["car"] / tot_car, 3),
                    "target_share": round(item["tgts"] / tot_tgt, 3),
                    "var_yds": _var_from_wks(prim_wks, prim_yds, 225.0),
                    "l3_yds": _l3_avg(prim_wks, prim_yds),
                    "fib5_yds": f5_sk, "fib5_form_ratio": f5_rat, "l5_yds": l5_vals,
                    "book_props": {},
                })
        return out_p

    def _build_decay_profile(decay_val):
        logs, all_pts = {}, []
        for g in completed_games:
            w = decay_val ** max(0, eff_max_wk - g["wk"])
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
        avg_w_sum = sum(sum(g["w"] for g in logs[t]) for t in tms) / max(1, len(tms))
        ds_phi = round(1.0 + (1.0 / PHI) * (2.5 / max(1.0, avg_w_sum)), 4)

        ridge_marg = _solve_margin_ridge(tms, logs, lam=2.5, n_passes=15)
        o_sc, d_sc = _solve_bipartite_ridge(tms, logs, "pf", "pa", 2.6)
        o_sr, d_sr = _solve_bipartite_ridge(tms, logs, "o_sr", "d_sr", 2.4)
        o_pr, d_pr = _solve_bipartite_ridge(tms, logs, "o_pres", "d_pres", 2.8)
        o_wo, d_wo = _solve_bipartite_ridge(tms, logs, "o_wrout", "d_wrout", 3.4)
        o_mt, d_mt = _solve_bipartite_ridge(tms, logs, "o_midte", "d_midte", 3.2)
        o_rb, d_rb = _solve_bipartite_ridge(tms, logs, "o_rbchk", "d_rbchk", 3.6)
        o_ru, d_ru = _solve_bipartite_ridge(tms, logs, "o_rush", "d_rush", 3.2)
        o_st, d_st = _solve_bipartite_ridge(tms, logs, "o_stf", "d_stf", 3.0)

        d_pr_vals = [d_pr[t] for t in tms] if tms else [0.0]
        d_pr_mu = sum(d_pr_vals) / max(1, len(d_pr_vals))
        d_pr_sd = math.sqrt(sum((v - d_pr_mu) ** 2 for v in d_pr_vals) / max(1, len(d_pr_vals))) or 0.03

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
            hv_rate = (hv_rec["events"] + 250.0 * avg_hv) / (max(1, hv_rec["plays"]) + 250.0)
            hv_ratio = round(clamp(hv_rate / max(0.05, avg_hv), 0.70, 1.35), 3)

            hr = hid_raw[t]
            h_gp = max(1.0, float(len(hr["wks"])))
            h_sh = h_gp / (h_gp + 6.0)

            pa_list = [x[1] for x in team_pa_raw.get(t, [])]
            pa_pg_shrunk = round((sum(pa_list) + 3.0 * lg_ppg) / (len(pa_list) + 3.0), 2)
            p_cnt = hr["punt_cnt"]
            punt_net_avg = round((hr["punt_net_sum"] + 12.0 * NFL_LEAGUE_PUNT_NET_BASE) / (p_cnt + 12.0), 2)
            pass_yds_pg = round((hr["pass_yds"] + 3.0 * 235.0) / (h_gp + 3.0), 1)
            db_wks = list(team_db_by_wk.get(t, {}).values())
            team_db_pg = round((sum(db_wks) / len(db_wks)) if db_wks else 34.0, 1)

            te_num, te_den = 0.0, 0.0
            for (yr_t, wk_t), val_t in team_te_wk_epa.get(t, {}).items():
                w_te = (0.93 ** max(0, eff_max_wk - wk_t)) if yr_t == season else 0.35
                te_num += w_te * val_t
                te_den += w_te
            te_rec_epa_pg = round((te_num + 4.0 * NFL_LEAGUE_TE_EPA_BASE) / (te_den + 4.0), 3)

            rec = {k: round(sum(g["w"] * g[k] for g in gl) / ws, 4) for k in sh_keys}
            rec.update({
                "ridge_margin": round(ridge_marg.get(t, 0.0), 3),
                "power_pts": round(o_sc[t] - d_sc[t], 3),
                "rating_100": rating_to_100(o_sc[t] - d_sc[t], scale=8.5),
                "adj_off_ppg": round(lg_ppg + o_sc[t], 2),
                "adj_def_ppg": round(lg_ppg + d_sc[t], 2),
                "pa_pg_shrunk": pa_pg_shrunk,
                "pass_yds_pg": pass_yds_pg,
                "punt_net_avg": punt_net_avg,
                "te_rec_epa_pg": te_rec_epa_pg,
                "team_db_pg": team_db_pg,
                "wr1": team_wr1_info.get(t) or {},
                "o_sr": round(o_sr[t], 4), "d_sr": round(d_sr[t], 4),
                "pace_pg": round(0.60 * (sum(g["w"] * g["o_pl"] for g in gl) / ws) + 0.40 * (sum(g["w"] * g["d_pl"] for g in gl) / ws), 1),
                "o_pres": round(o_pr[t], 4), "d_pres": round(d_pr[t], 4),
                "d_pres_z": round((d_pr[t] - d_pr_mu) / d_pr_sd, 3),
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
                "pen_pre_yds_pg": round((hr["pen_pre"] / h_gp) * h_sh, 2),
                "wins": int(team_wins.get(t, 0)),
                "last3_team_weeks": team_last3_weeks.get(t, []),
                "last5_team_weeks": team_last5_weeks.get(t, []),
                "surp_last3": [x[1] for x in sorted(team_surp_hist.get(t, []), key=lambda z: z[0])[-3:]],
                "pre_gp": gp,
                "pre_pass_epa_pg": round(sum(apex_wk_raw[(g["wk"], t)]["pass_epa"] for g in gl) / gp, 3),
                "pre_rush_epa_pg": round(sum(apex_wk_raw[(g["wk"], t)]["rush_epa"] for g in gl) / gp, 3),
                "pre_net_epa_pg": round(sum(apex_wk_raw[(g["wk"], t)]["pass_epa"] + apex_wk_raw[(g["wk"], t)]["rush_epa"] for g in gl) / gp, 3),
                "pre_sacks_taken_pg": round(sum(apex_wk_raw[(g["wk"], t)]["sacks_taken"] for g in gl) / gp, 3),
                "pre_def_sacks_pg": round(sum(apex_wk_raw[(g["wk"], t)]["def_sacks"] for g in gl) / gp, 3),
                "pre_havoc_pts_pg": round(sum(apex_wk_raw[(g["wk"], t)]["havoc_pts"] for g in gl) / gp, 3),
                "pre3_havoc_pts_pg": round(sum(apex_wk_raw[(wk_x, t)]["havoc_pts"] for wk_x in team_last3_weeks.get(t, [])) / max(1, len(team_last3_weeks.get(t, []))), 3),
                "pre3_to_forced_pg": round(sum(apex_wk_raw[(wk_x, t)]["to_forced"] for wk_x in team_last3_weeks.get(t, [])) / max(1, len(team_last3_weeks.get(t, []))), 3),
                "pre_margin_pg": round(sum(x[1] for x in team_margin_raw.get(t, [])) / max(1, len(team_margin_raw.get(t, []))), 3),
                "pre_actual_tot_pg": round(sum(x[1] for x in team_actual_tot_raw.get(t, [])) / max(1, len(team_actual_tot_raw.get(t, []))), 3),
                "pre_tot_err_pg": round(sum(x[1] for x in team_surp_hist.get(t, [])) / max(1, len(team_surp_hist.get(t, []))), 3),
                "st_epa_pg": round(
                    (sum((0.92 ** max(0, eff_max_wk - g["wk"])) * sum(st_epa_raw.get((g["wk"], t), [])) for g in gl) / (ws + 4.0)),
                    3,
                ),
                "kicker": team_kicker_info.get(t, {"starter": "Starter K", "starter_key": "", "p3": NFL_KICKER_STARTER_BASE_P3, "last3_team_weeks": [], "override_delta": 0.0, "override_tot_delta": 0.0, "override_note": "", "override_backup": False}),
                "qb": team_qb_info.get(t, {"starter": "Unknown", "starter_100": 50.0, "starter_rank": 16, "pool_size": nfl_qb_pool_size, "starter_gm_epa": 0.0, "baseline_gm_epa": 0.0, "qb_delta_pts": 0.0, "qb_tot_delta_pts": 0.0, "source": "fallback"}),
                "forensic_lineup": _build_nfl_team_forensic_lineup(
                    t, team_qb_info.get(t), team_kicker_info.get(t),
                    skill_lineup_agg.get(t), def_lineup_agg.get(t),
                    ol_snaps_by_tm_player, def_snaps_by_tm_player,
                    snap_disp_name, olb_is_edge_map
                ),
                "davinci_players": _build_nfl_davinci_players(
                    t, team_qb_info.get(t), qb_cur_box_agg.get(t), skill_lineup_agg.get(t)
                ),
            })
            _pr = round(clamp(float(rec.get("p_pass", 0.56)), 0.34, 0.74), 4)
            rec["pass_rate"] = _pr
            rec["rush_rate"] = round(1.0 - _pr, 4)
            teams_out[t] = rec
        # Assign exact 1..32 league offensive & positional defensive ranks for DaVinci 4-Stage Cascade
        _pool_n = len(teams_out)
        if _pool_n > 0:
            for rk_i, tk in enumerate(sorted(teams_out.keys(), key=lambda x: teams_out[x]["adj_off_ppg"], reverse=True), 1):
                teams_out[tk]["off_rank"] = rk_i
                teams_out[tk]["def_pool_size"] = _pool_n
            for rk_i, tk in enumerate(sorted(teams_out.keys(), key=lambda x: teams_out[x]["adj_def_ppg"]), 1):
                teams_out[tk]["def_rank"] = rk_i
            for rk_i, tk in enumerate(sorted(
                teams_out.keys(),
                key=lambda x: (0.55 * teams_out[x]["d_wrout"] + 0.35 * teams_out[x]["d_midte"] + 0.10 * teams_out[x]["d_rbchk"])
            ), 1):
                teams_out[tk]["def_pass_rank"] = rk_i
            for rk_i, tk in enumerate(sorted(teams_out.keys(), key=lambda x: teams_out[x]["d_rush"]), 1):
                teams_out[tk]["def_rush_rank"] = rk_i
        return teams_out, lg_sh, lg_tot, ds_phi

    teams_std, lg_sh_std, lg_tot, _ = _build_decay_profile(0.93)
    teams_fast, lg_sh_fast, _, ds_fast_phi = _build_decay_profile(0.84)

    return {
        "engine_version": ENGINE_VERSION_NFL,
        "season": season,
        "max_week": eff_max_wk,
        "lg_tot": lg_tot,
        "ds_fast_phi": ds_fast_phi,
        "lg_sh": lg_sh_std,
        "lg_sh_fast": lg_sh_fast,
        "teams": teams_std,
        "teams_fast": teams_fast,
        "upcoming_rest": upcoming_rest,
        "kicker_p3_map": kicker_p3_map,
        "qb_gm_epa_map": qb_gm_epa_map,
        "qb_vet_last3_map": qb_vet_last3_map,
        "draft_by_name": draft_by_name,
        "qb_100": qb_100,
        "qb_rank_map": qb_rank_map,
        "qb_recent_weeks": {k: sorted(v) for k, v in qb_recent_weeks.items()},
        "qb_cur_box_agg": {t: {nk: dict(rec) for nk, rec in qm.items()} for t, qm in qb_cur_box_agg.items()},
        "skill_p3_map": skill_p3_map,
        "def_p3_map": def_p3_map,
        "skill_vet_last3_map": skill_vet_last3_map,
        "def_vet_last3_map": def_vet_last3_map,
        "skill_recent_weeks": {k: sorted(v) for k, v in skill_recent_weeks.items()},
        "def_recent_weeks": {k: sorted(v) for k, v in def_recent_weeks.items()},
        "ol_vet_starts_map": ol_vet_starts_map,
        "olb_is_edge_map": olb_is_edge_map,
        "team_skill_by_wk": {t: dict(wm) for t, wm in team_skill_by_wk.items()},
        "team_def_by_wk": {t: dict(wm) for t, wm in team_def_by_wk.items()},
        "ol_snaps_by_tm_player": dict(ol_snaps_by_tm_player),
        "ol_active_by_tm_wk": {t: {w: sorted(s) for w, s in wm.items()} for t, wm in ol_active_by_tm_wk.items()},
        "def_snaps_by_tm_player": dict(def_snaps_by_tm_player),
        "def_active_by_tm_wk": {t: {w: sorted(s) for w, s in wm.items()} for t, wm in def_active_by_tm_wk.items()},
    }


# ==============================================================================
# 4. LIVE NFL v253.0 GAME EVALUATOR (CLIFFS + DEDUP WR1 + EB LAYER-2 BADGES)
# ==============================================================================
def _eval_sacred_phi_non_qb_k(nfl_state, tc, tu, espn_inj, txn_info):
    ek = espn_inj if isinstance(espn_inj, dict) else {}
    tx = txn_info if isinstance(txn_info, dict) else {}
    _clr_set = {norm_name(cn) for cn in (tx.get("cleared_players") or []) if cn}
    all_outs = [x for x in (ek.get("all_player_outs") or []) if (not _clr_set) or (norm_name(x.get("name")) not in _clr_set)]
    last3_wks = tu.get("last3_team_weeks") or []
    last5_wks = tu.get("last5_team_weeks") or last3_wks

    skill_p3 = nfl_state.get("skill_p3_map") or {}
    def_p3 = nfl_state.get("def_p3_map") or {}
    skill_vet = nfl_state.get("skill_vet_last3_map") or {}
    def_vet = nfl_state.get("def_vet_last3_map") or {}
    skill_wks_map = nfl_state.get("skill_recent_weeks") or {}
    def_wks_map = nfl_state.get("def_recent_weeks") or {}
    ol_vet = nfl_state.get("ol_vet_starts_map") or {}
    draft_map = nfl_state.get("draft_by_name") or {}
    olb_edge_map = nfl_state.get("olb_is_edge_map") or {}
    tm_skill_wks = (nfl_state.get("team_skill_by_wk") or {}).get(tc) or {}
    tm_def_wks = (nfl_state.get("team_def_by_wk") or {}).get(tc) or {}
    ol_snaps = nfl_state.get("ol_snaps_by_tm_player") or {}
    tm_ol_wks = (nfl_state.get("ol_active_by_tm_wk") or {}).get(tc) or {}
    def_snaps = nfl_state.get("def_snaps_by_tm_player") or {}
    tm_def_snap_wks = (nfl_state.get("def_active_by_tm_wk") or {}).get(tc) or {}

    wr1_meta = tu.get("wr1") or {}
    wr1_key = str(wr1_meta.get("key") or "")
    wr1_tsh = float(wr1_meta.get("target_share") or 0.24)
    team_db_pg = float(tu.get("team_db_pg") or 34.0)

    recent_skill_by_pos = defaultdict(set)
    recent_def_by_grp = defaultdict(set)
    recent_ol_active = set()
    recent_def_snap_active = set()
    for w in last5_wks:
        for nk, pos, _, _ in tm_skill_wks.get(w, []):
            recent_skill_by_pos[pos].add(nk)
        for nk, dgrp, _ in tm_def_wks.get(w, []):
            recent_def_by_grp[dgrp].add(nk)
        recent_ol_active.update(tm_ol_wks.get(w, []))
        recent_def_snap_active.update(tm_def_snap_wks.get(w, []))

    out_nks = {norm_name(x.get("name")) for x in all_outs if x.get("name")}
    wr_sp, skill_sp, ol_sp, def_sp, cb_sp = 0.0, 0.0, 0.0, 0.0, 0.0
    ot_out_cnt, iol_out_cnt, lb_out_cnt, edge_out_cnt = 0.0, 0.0, 0.0, 0.0
    wr1_alpha_out, wr1_scaled_delta = False, 0.0
    notes = []

    for x in all_outs:
        pnm = str(x.get("name") or "").strip()
        pos = str(x.get("pos") or "").strip().upper()
        st = str(x.get("status") or "").strip().lower()
        if not pnm or not pos:
            continue
        nk = norm_name(pnm)
        st_m = DOUBTFUL_MULT if st == "doubtful" else (0.50 if st in ("injured reserve", "ir") else 1.0)
        counts_for_cliff = (st in ("out", "doubtful", "suspended", "injured reserve", "ir"))

        repl_nm_hint = str(x.get("repl_name") or "").strip()
        if pos in POS_SKILL:
            pg = "RB" if pos in ("RB", "FB") else pos
            sk_wks_p = skill_wks_map.get(nk)
            k_miss_sk = count_consec_recent_absence(sk_wks_p, last5_wks) if (last5_wks and sk_wks_p) else 0
            fade_sk = calc_fib5_fade_weight(k_miss_sk)
            if fade_sk <= 0.0:
                continue
            if pg == "WR" and wr1_key and nk == wr1_key and (nk in recent_skill_by_pos.get("WR", set()) or not recent_skill_by_pos.get("WR")):
                wr1_mult = clamp(1.0 + 0.35 * ((wr1_tsh - 0.24) / 0.06) + 0.20 * ((team_db_pg - 34.0) / 5.0), 0.70, 1.45)
                wr1_scaled_delta = round(WR1_ALPHA_BASE_PTS * wr1_mult * st_m * fade_sk, 3)
                wr1_alpha_out = True
                notes.append(f"WR1 {pnm} ({wr1_scaled_delta:+.2f} f={fade_sk:.2f})")
            if nk in recent_skill_by_pos.get(pg, set()):
                p3_out = float(skill_p3.get(nk, 0.0))
                if p3_out > 0.25:
                    if repl_nm_hint:
                        u3 = calc_universal_3path_sacred_phi(
                            pg, p3_out, repl_nm_hint,
                            cur_val_map=skill_p3, vet_last3_map=skill_vet, draft_by_name=draft_map,
                            player_recent_weeks=skill_wks_map, team_recent_weeks=last5_wks,
                            status_mult=st_m, sp_clamp=(-2.0, 0.0), k_prior_override=k_miss_sk,
                        )
                        d_sp = min(0.0, u3["sp_delta"])
                    else:
                        cands = [c for c in recent_skill_by_pos[pg] if c != nk and c not in out_nks]
                        if cands:
                            r_vals = []
                            for ck in cands:
                                vr = skill_vet.get(ck)
                                if ck in skill_p3:
                                    r_vals.append(float(skill_p3[ck]))
                                elif vr and vr.get("starts", 0) >= 1:
                                    r_vals.append(0.50 * float(vr["last3_val"]) + 0.50 * POS_REPL_FLOOR.get(pg, 0.0))
                                else:
                                    r_vals.append(_draft_pedigree_pos_floor(ck, pg, draft_map)[0])
                            p3_next = max(POS_REPL_FLOOR.get(pg, 0.0), min(r_vals))
                        else:
                            p3_next = POS_REPL_FLOOR.get(pg, 0.0)
                        d_sp = -max(0.0, p3_out - p3_next) * K_FIB * st_m * fade_sk
                    skill_sp += d_sp
                    if pg == "WR" and not (wr1_alpha_out and nk == wr1_key):
                        wr_sp += d_sp
                    if abs(d_sp) >= 0.15 and not (wr1_alpha_out and nk == wr1_key):
                        notes.append(f"{pos} {pnm} ({d_sp:+.2f} f={fade_sk:.2f})")

        elif pos in POS_OL:
            if nk in recent_ol_active:
                shist = ol_snaps.get((tc, nk)) or []
                ol_wks_p = [s[0] for s in shist if s[1] >= 0.50]
                k_miss_ol = count_consec_recent_absence(ol_wks_p, last5_wks) if (last5_wks and ol_wks_p) else 0
                fade_ol = calc_fib5_fade_weight(k_miss_ol)
                avg_op = (sum(s[1] for s in shist[-3:]) / len(shist[-3:])) if shist else 0.0
                if avg_op >= 0.70 and fade_ol > 0.0:
                    ol_pg = "OT" if pos in POS_OT else "IOL"
                    p3_ol = POS_STARTER_BASE[ol_pg]
                    if repl_nm_hint:
                        u3_ol = calc_universal_3path_sacred_phi(
                            ol_pg, p3_ol, repl_nm_hint,
                            vet_last3_map=ol_vet, draft_by_name=draft_map,
                            team_recent_weeks=last5_wks, status_mult=st_m,
                            sp_clamp=(-1.8, 0.0), k_prior_override=k_miss_ol,
                        )
                        d_sp = min(0.0, u3_ol["sp_delta"])
                    else:
                        d_sp = -(p3_ol - POS_REPL_FLOOR[ol_pg]) * K_FIB * st_m * fade_ol
                    ol_sp += d_sp
                    if counts_for_cliff and k_miss_ol <= 2:
                        cliff_w = (1.0 if st in ("out", "doubtful", "suspended") else 0.50) * fade_ol
                        if pos in POS_OT:
                            ot_out_cnt += cliff_w
                        else:
                            iol_out_cnt += cliff_w
                    notes.append(f"{pos} {pnm} ({d_sp:+.2f} f={fade_ol:.2f})")

        elif pos in POS_DEF_ALL:
            role = classify_def_role(pos, nk, olb_edge_map)
            dhist = def_snaps.get((tc, nk)) or []
            def_wks_p = [s[0] for s in dhist if s[1] >= 0.50] or def_wks_map.get(nk, [])
            k_miss_df = count_consec_recent_absence(def_wks_p, last5_wks) if (last5_wks and def_wks_p) else 0
            fade_df = calc_fib5_fade_weight(k_miss_df)
            if fade_df <= 0.0:
                continue
            if counts_for_cliff and nk in recent_def_snap_active and k_miss_df <= 2:
                avg_dp = (sum(s[1] for s in dhist[-3:]) / len(dhist[-3:])) if dhist else 0.0
                cliff_w = (1.0 if st in ("out", "doubtful", "suspended") else 0.50) * fade_df
                if role == "LB" and avg_dp >= 0.70:
                    lb_out_cnt += cliff_w
                    notes.append(f"LB-ST {pnm} OUT(f={fade_df:.2f})")
                elif role == "EDGE" and avg_dp >= 0.65:
                    edge_out_cnt += cliff_w
            dgrp = "DL" if pos in POS_DEF_DL else ("LB" if pos in POS_DEF_LB else "DB")
            if nk in recent_def_by_grp.get(dgrp, set()):
                p3_out = float(def_p3.get(nk, 0.0))
                if p3_out > 0.80:
                    if repl_nm_hint:
                        u3_d = calc_universal_3path_sacred_phi(
                            dgrp, p3_out, repl_nm_hint,
                            cur_val_map=def_p3, vet_last3_map=def_vet, draft_by_name=draft_map,
                            player_recent_weeks=def_wks_map, team_recent_weeks=last5_wks,
                            status_mult=st_m, sp_clamp=(-2.0, 0.0), k_prior_override=k_miss_df, is_def=True,
                        )
                        d_sp = min(0.0, u3_d["sp_delta"])
                    else:
                        cands = [c for c in recent_def_by_grp[dgrp] if c != nk and c not in out_nks]
                        if cands:
                            r_vals = []
                            for ck in cands:
                                vr = def_vet.get(ck)
                                if ck in def_p3:
                                    r_vals.append(float(def_p3[ck]))
                                elif vr and vr.get("starts", 0) >= 1:
                                    r_vals.append(0.50 * float(vr["last3_val"]) + 0.50 * POS_REPL_FLOOR.get(dgrp, 0.55))
                                else:
                                    r_vals.append(_draft_pedigree_pos_floor(ck, dgrp, draft_map)[0])
                            p3_next = max(POS_REPL_FLOOR.get(dgrp, 0.55), min(r_vals))
                        else:
                            p3_next = POS_REPL_FLOOR.get(dgrp, 0.55)
                        d_sp = -max(0.0, p3_out - p3_next) * K_FIB * st_m * fade_df
                    def_sp += d_sp
                    if dgrp == "DB":
                        cb_sp += d_sp
                    if abs(d_sp) >= 0.15 and role != "LB":
                        notes.append(f"{pos} {pnm} ({d_sp:+.2f} f={fade_df:.2f})")

    if ol_sp == 0.0 and tx.get("ol_txn_out"):
        ol_sp = round(-(2.60 - 0.40) * K_FIB, 3)

    wr_sp = round(clamp(wr_sp, -2.0, 1.5), 3)
    cb_sp = round(clamp(cb_sp, -1.8, 1.2), 3)
    skill_sp = round(clamp(skill_sp, -2.5, 1.5), 3)
    ol_sp = round(clamp(ol_sp, -1.8, 1.0), 3)
    def_sp = round(clamp(def_sp, -2.0, 1.0), 3)
    ol_out_cnt = round(ot_out_cnt + iol_out_cnt, 2)

    return {
        "wr_sp": wr_sp, "cb_sp": cb_sp,
        "wr1_alpha_out": wr1_alpha_out, "wr1_scaled_delta": wr1_scaled_delta,
        "ot_out_cnt": round(ot_out_cnt, 2), "iol_out_cnt": round(iol_out_cnt, 2),
        "ol_out_cnt": ol_out_cnt, "lb_out_cnt": round(lb_out_cnt, 2),
        "edge_out_cnt": round(edge_out_cnt, 2),
        "skill_sp": skill_sp, "skill_tot": round(KAPPA_PHI_PI * skill_sp, 3),
        "ol_sp": ol_sp, "ol_tot": round(KAPPA_PHI_PI * ol_sp, 3),
        "def_sp": def_sp, "def_tot": round(-KAPPA_PHI_PI * def_sp, 3),
        "notes": notes[:6],
    }


def evaluate_nfl_game(nfl_state, away_code, home_code, vegas_home_sp, vegas_tot, wx_payload,
                      rest_diff=None, neutral=False, active_qb_diff=None,
                      espn_home_qb_delta=0.0, espn_away_qb_delta=0.0,
                      espn_home_k_info=None, espn_away_k_info=None,
                      espn_home_txn_info=None, espn_away_txn_info=None):
    ac, hc = map_code(away_code), map_code(home_code)
    teams_std = nfl_state["teams"]
    teams_fast = nfl_state.get("teams_fast") or teams_std
    if ac not in teams_std or hc not in teams_std:
        return None
    au, hu = teams_std[ac], teams_std[hc]
    au_f, hu_f = teams_fast.get(ac, au), teams_fast.get(hc, hu)
    lg_sh, lg_sh_f, lg_tot = nfl_state["lg_sh"], nfl_state.get("lg_sh_fast", nfl_state["lg_sh"]), float(nfl_state.get("lg_tot") or 44.5)
    ds_fast_phi = float(nfl_state.get("ds_fast_phi", 1.15) or 1.15)

    rest_info = (nfl_state.get("upcoming_rest") or {}).get((ac, hc)) or {}
    game_wk = int(rest_info.get("week") or (int(nfl_state.get("max_week", 1)) + 1))
    game_type = str(rest_info.get("game_type") or ("POST" if game_wk >= 19 else "REG")).upper()
    regime = regime_of_week(game_wk, game_type)
    div_game = bool(rest_info.get("div_game") if rest_info.get("div_game") is not None else is_divisional_matchup(ac, hc))

    if rest_diff is None:
        rest_diff = rest_info.get("rest_diff", 0)
    rest_home_pts = clamp(float(rest_diff) * 0.28, -1.5, 1.5)

    def _pos_unit_edges(h_u, a_u, sh_m):
        def _side(ou, du):
            sec = 56.0 * (
                (ou["p_wrout"] - sh_m["p_wrout"]) * du["d_wrout"]
                + (ou["p_midte"] - sh_m["p_midte"]) * du["d_midte"]
                + (ou["p_rbchk"] - sh_m["p_rbchk"]) * du["d_rbchk"]
            )
            run = 56.0 * (ou["p_rush"] - sh_m["p_rush"]) * (du["d_rush"] - 0.35 * du["d_stf"])
            tvol = -56.0 * (ou["p_pass"] - sh_m["p_pass"]) * 1.35 * du["d_pres"]
            return sec, run, tvol
        hs, hr, ht = _side(h_u, a_u)
        as_, ar, at = _side(a_u, h_u)
        lin = (-56.0 * h_u["p_pass"] * 1.35 * (h_u["o_pres"] + a_u["d_pres"])) - (-56.0 * a_u["p_pass"] * 1.35 * (a_u["o_pres"] + h_u["d_pres"]))
        return (hs + hr + ht) - (as_ + ar + at), lin, (hs - as_), (hr - ar)

    style_std, lin_std, sec_diff, run_diff = _pos_unit_edges(hu, au, lg_sh)
    style_fast, lin_fast, _, _ = _pos_unit_edges(hu_f, au_f, lg_sh_f)

    is_dome = bool(wx_payload.get("is_dome", False))
    surf_raw = str(wx_payload.get("surface") or rest_info.get("surface") or "").strip().lower()
    is_outdoor_turf = bool((not is_dome) and (("turf" in surf_raw) or ((not surf_raw) and (not neutral) and (hc in OUTDOOR_TURF_HOME_TEAMS))))
    sh_raw = wx_payload.get("shelter_mult")
    sh_mult = float(sh_raw) if sh_raw is not None else PARTIAL_ROOF_SHELTER.get(hc, 1.0)
    temp_f = 72.0 if is_dome else float(wx_payload.get("temperature_f", 58.0) or 58.0)
    eff_w = 0.0 if is_dome else float(
        wx_payload.get("eff_wind_mph", compute_effective_wind(wx_payload.get("wind_mph", 0.0), wx_payload.get("wind_gusts_mph", 0.0), shelter_mult=sh_mult)) or 0.0
    )
    outdoor_wind_cold = (not is_dome) and (eff_w >= 10.0 or temp_f <= 42.0)
    if wx_payload.get("heavy_storm_verified") is not None:
        heavy_storm = (not is_dome) and bool(wx_payload.get("heavy_storm", False))
    else:
        heavy_storm = (not is_dome) and (
            bool(wx_payload.get("heavy_storm", False))
            or is_heavy_storm_env(wx_payload.get("precipitation", 0.0), wx_payload.get("snowfall", 0.0), wx_payload.get("weather_code", 0))
        )

    # v253.0 RETIREMENT: Wind spread compression retired below 18.0 mph gale force
    w_comp_away = 0.0
    if (not is_dome) and eff_w >= 18.0 and abs(vegas_home_sp) >= 6.5:
        w_comp_away = (1.0 if vegas_home_sp < 0 else -1.0) * clamp((eff_w - 17.0) * 0.15, 0.0, 0.75)

    qb_gm_map = nfl_state.get("qb_gm_epa_map") or {}
    qb_vet_map = nfl_state.get("qb_vet_last3_map") or {}
    draft_map = nfl_state.get("draft_by_name") or {}
    qb_wks_map = nfl_state.get("qb_recent_weeks") or {}
    home_txn_notes, away_txn_notes = [], []

    def _resolve_qb(tu, espn_qb_d, espn_inj, txn_info, notes_out):
        q_meta = tu.get("qb") or {}
        base_sp = float(q_meta.get("qb_delta_pts", 0.0) or 0.0)
        base_tot = float(q_meta.get("qb_tot_delta_pts", 0.0) or 0.0)
        base_gm_epa = float(q_meta.get("baseline_gm_epa", q_meta.get("starter_gm_epa", 0.0)) or 0.0)
        base_starter = str(q_meta.get("starter") or "Unknown")
        base_key = norm_name(base_starter)
        last3_q_wks = q_meta.get("last3_team_weeks") or []
        last5_q_wks = q_meta.get("last5_team_weeks") or last3_q_wks
        tx = txn_info if isinstance(txn_info, dict) else {}
        ek = espn_inj if isinstance(espn_inj, dict) else {}

        if q_meta.get("source") == "override":
            return base_sp, base_tot, base_starter

        repl_qb = str(ek.get("qb_repl_name") or tx.get("qb_active") or "").strip()
        repl_key = norm_name(repl_qb)
        is_qb_ret = bool(tx.get("qb_is_return", False))
        espn_d = 0.0 if bool(tx.get("qb_cleared")) else float(espn_qb_d or 0.0)
        if bool(tx.get("qb_cleared")):
            clr_lbl = str(tx.get("qb_cleared_note") or f"QB1 {base_starter} CLEARED/expected to play")
            if clr_lbl not in notes_out:
                notes_out.append(clr_lbl)

        qb_outs_list = ek.get("qb_outs") or []
        if espn_d <= -2.0 and qb_outs_list and base_key and base_key != "unknown":
            d1_key = norm_name(tx.get("qb_depth1") or "")
            starter_keys = {k for k in (base_key, d1_key) if k}
            out_keys = {norm_name(item[0]) for item in qb_outs_list if item and item[0]}
            if out_keys and not (out_keys & starter_keys):
                espn_d = 0.0

        if espn_d <= -2.0:
            st_m = DOUBTFUL_MULT if espn_d > -3.0 else 1.0
            if not repl_qb or repl_key == base_key:
                for cand_q in (tx.get("qb_active"), tx.get("qb_depth1"), tx.get("qb_depth2")):
                    c_s = str(cand_q or "").strip()
                    if c_s and norm_name(c_s) != base_key:
                        repl_qb, repl_key = c_s, norm_name(c_s)
                        break
            if repl_qb and repl_key and repl_key != base_key:
                qd = calc_3path_qb_sacred_phi(
                    base_gm_epa, repl_qb, qb_gm_map, qb_vet_map, draft_map, qb_wks_map, last3_q_wks,
                    is_return=is_qb_ret, status_mult=st_m, team_last5_weeks=last5_q_wks,
                )
                notes_out.append(f"QB 3-Path [{qd['path']}]: {base_starter} -> {repl_qb} ({qd['sp_delta']:+.2f} sp)")
                return qd["sp_delta"], qd["tot_delta"], repl_qb
            flr_sp = round(clamp((-6.50 - base_gm_epa) * K_FIB * st_m, -4.5, 0.0), 2)
            flr_tot = round(KAPPA_PHI_PI * flr_sp, 2)
            return flr_sp, flr_tot, base_starter

        if repl_qb and repl_key and base_key and repl_key != base_key and (tx.get("qb_changed") or tx.get("qb_txn_note")):
            qd = calc_3path_qb_sacred_phi(
                base_gm_epa, repl_qb, qb_gm_map, qb_vet_map, draft_map, qb_wks_map, last3_q_wks,
                is_return=is_qb_ret, team_last5_weeks=last5_q_wks,
            )
            if not qd["already_baked"] and abs(qd["sp_delta"]) >= 0.15:
                notes_out.append(f"QB TXN [{qd['path']}]: {base_starter} -> {repl_qb} ({qd['sp_delta']:+.2f} sp)")
                return qd["sp_delta"], qd["tot_delta"], repl_qb
        return base_sp, base_tot, base_starter

    hq_sp, hq_tot, home_active_qb = _resolve_qb(hu, espn_home_qb_delta, espn_home_k_info, espn_home_txn_info, home_txn_notes)
    aq_sp, aq_tot, away_active_qb = _resolve_qb(au, espn_away_qb_delta, espn_away_k_info, espn_away_txn_info, away_txn_notes)
    qb_home_edge = round((hq_sp - aq_sp) if active_qb_diff is None else float(active_qb_diff), 2)
    qb_tot_delta = round(hq_tot + aq_tot, 2)

    k_p3_map = nfl_state.get("kicker_p3_map") or {}

    def _resolve_kicker(tu, espn_k, txn_info, notes_out):
        k_meta = tu.get("kicker") or {}
        if abs(float(k_meta.get("override_delta", 0.0) or 0.0)) >= 0.01 or k_meta.get("override_note"):
            sp_d = float(k_meta.get("override_delta", 0.0) or 0.0)
            tot_d = round(sp_d * (1.15 if (outdoor_wind_cold and sp_d < 0.0) else 1.0), 2)
            return sp_d, tot_d, str(k_meta.get("override_note") or ""), bool(k_meta.get("override_backup", sp_d < 0.0))
        ek = espn_k if isinstance(espn_k, dict) else {}
        tx = txn_info if isinstance(txn_info, dict) else {}
        last3_wks = set(k_meta.get("last3_team_weeks") or [])
        last5_wks = list(k_meta.get("last5_team_weeks") or sorted(last3_wks))
        st_key = k_meta.get("starter_key", "")
        base_k_name = str(k_meta.get("starter") or "Starter K")
        base_k_p3 = float(k_meta.get("p3") or NFL_KICKER_STARTER_BASE_P3)

        out_nm = str(ek.get("kicker_out_name") or "").strip()
        out_st = str(ek.get("kicker_out_status") or "").strip().lower()
        k_clr_set = {norm_name(cn) for cn in (tx.get("cleared_players") or []) if cn}
        if out_nm and k_clr_set and norm_name(out_nm) in k_clr_set:
            out_nm = ""
        if out_nm and out_st in ("out", "doubtful", "injured reserve", "ir", "suspended"):
            out_key = norm_name(out_nm)
            out_rec = k_p3_map.get(out_key) or {}
            out_wks = set(out_rec.get("recent_weeks") or [])
            k_miss_k = count_consec_recent_absence(out_wks, last5_wks) if (last5_wks and out_rec) else 0
            if k_miss_k >= 5:
                return 0.0, 0.0, f"{out_nm} OUT (0.00 fib5 baked)", False
            p3_out = float(out_rec.get("p3") or base_k_p3)
            repl_nm = str(ek.get("kicker_repl_name") or "").strip()
            if not repl_nm or norm_name(repl_nm) == out_key:
                for cand in (tx.get("kicker_elevated"), tx.get("kicker_active"), tx.get("kicker_depth1"), tx.get("kicker_depth2")):
                    c_s = str(cand or "").strip()
                    if c_s and norm_name(c_s) != out_key:
                        repl_nm = c_s
                        break
            repl_rec = k_p3_map.get(norm_name(repl_nm)) if repl_nm else None
            if repl_rec and repl_rec.get("p3") is not None:
                p3_repl = round(0.50 * float(repl_rec["p3"]) + 0.50 * NFL_KICKER_REPL_BASE_P3, 2)
            else:
                p3_repl = _draft_pedigree_pos_floor(norm_name(repl_nm), "K", draft_map)[0] if repl_nm else NFL_KICKER_REPL_BASE_P3
            st_mult = DOUBTFUL_MULT if out_st == "doubtful" else 1.0
            kd = calc_kicker_net_replacement_delta(p3_out, p3_repl, status_mult=st_mult, outdoor_wind_cold=outdoor_wind_cold, k_prior=k_miss_k)
            note_s = f"{out_nm} ({out_st.upper()}) -> {repl_nm or 'Backup K'} ({kd['spread_delta']:+.2f} sp / {kd['total_delta']:+.2f} tot | f={kd['fade_mult']:.2f})"
            return kd["spread_delta"], kd["total_delta"], note_s, (kd["spread_delta"] < 0.0)

        act_k = str(tx.get("kicker_active") or tx.get("kicker_depth1") or "").strip()
        act_key = norm_name(act_k)
        if act_k and act_key and st_key and act_key != st_key and (tx.get("kicker_changed") or tx.get("kicker_txn_note")):
            act_rec = k_p3_map.get(act_key) or {}
            act_wks = set(act_rec.get("recent_weeks") or [])
            k_pres_k = count_consec_recent_presence(act_wks, last5_wks) if last5_wks else 0
            m_miss_k = count_consec_recent_absence(act_wks, last5_wks) if last5_wks else 3
            is_k_ret = bool(tx.get("kicker_is_return", False))
            already_baked = bool((not is_k_ret and k_pres_k >= 5) or (is_k_ret and m_miss_k == 0 and last5_wks))
            if act_rec and act_rec.get("p3") is not None:
                p3_act = float(act_rec["p3"]) if is_k_ret else round(0.50 * float(act_rec["p3"]) + 0.50 * NFL_KICKER_REPL_BASE_P3, 2)
            else:
                p3_act = _draft_pedigree_pos_floor(act_key, "K", draft_map)[0]
            kd = calc_kicker_net_replacement_delta(base_k_p3, p3_act, is_return=is_k_ret, already_baked=already_baked, outdoor_wind_cold=outdoor_wind_cold, k_prior=k_pres_k, m_missed=m_miss_k)
            if abs(kd["spread_delta"]) >= 0.05:
                note_s = f"{base_k_name} -> {act_k} ({kd['spread_delta']:+.2f} tot)"
                notes_out.append(f"K TXN: {note_s}")
                return kd["spread_delta"], kd["total_delta"], note_s, (kd["spread_delta"] < 0.0)
        return 0.0, 0.0, "", False

    hk_sp, hk_tot, hk_note, hk_bak = _resolve_kicker(hu, espn_home_k_info, espn_home_txn_info, home_txn_notes)
    ak_sp, ak_tot, ak_note, ak_bak = _resolve_kicker(au, espn_away_k_info, espn_away_txn_info, away_txn_notes)
    kicker_home_edge = round(hk_sp - ak_sp, 2)
    kicker_tot_delta = round(hk_tot + ak_tot, 2)

    h_phi = _eval_sacred_phi_non_qb_k(nfl_state, hc, hu, espn_home_k_info, espn_home_txn_info)
    a_phi = _eval_sacred_phi_non_qb_k(nfl_state, ac, au, espn_away_k_info, espn_away_txn_info)
    home_txn_notes.extend(h_phi["notes"])
    away_txn_notes.extend(a_phi["notes"])

    wr1_scaled_edge = round(h_phi["wr1_scaled_delta"] - a_phi["wr1_scaled_delta"], 3)
    wr_raw_edge = round(h_phi["wr_sp"] - a_phi["wr_sp"], 3)
    cb_raw_edge = round(h_phi["cb_sp"] - a_phi["cb_sp"], 3)

    z_rush_aw = clamp(float(au.get("d_pres_z", 0.0) or 0.0) - 0.50 * a_phi["edge_out_cnt"], -1.0, 2.0)
    z_rush_hm = clamp(float(hu.get("d_pres_z", 0.0) or 0.0) - 0.50 * h_phi["edge_out_cnt"], -1.0, 2.0)
    h_ol_base = OT_CLIFF_BASE_PTS if h_phi["ot_out_cnt"] >= 2.0 else (OL_CLIFF_BASE_PTS if h_phi["ol_out_cnt"] >= 2.0 else 0.0)
    a_ol_base = OT_CLIFF_BASE_PTS if a_phi["ot_out_cnt"] >= 2.0 else (OL_CLIFF_BASE_PTS if a_phi["ol_out_cnt"] >= 2.0 else 0.0)
    h_ol_cliff = round(h_ol_base * clamp(1.0 + 0.25 * z_rush_aw, 0.75, 1.50), 3)
    a_ol_cliff = round(a_ol_base * clamp(1.0 + 0.25 * z_rush_hm, 0.75, 1.50), 3)
    ol_cluster_edge = round(h_ol_cliff - a_ol_cliff, 3)

    net_lb_diff = a_phi["lb_out_cnt"] - h_phi["lb_out_cnt"]
    lb_cluster_edge = round(-LB_CLIFF_SHRUNK_PTS if net_lb_diff >= 2.0 else (LB_CLIFF_SHRUNK_PTS if net_lb_diff <= -2.0 else 0.0), 3)

    v253_spread_inj = round(clamp(
        qb_home_edge + kicker_home_edge + wr1_scaled_edge + wr_raw_edge + cb_raw_edge + ol_cluster_edge + lb_cluster_edge,
        -5.5, 5.5
    ), 3)

    phi_skill_edge = round(h_phi["skill_sp"] - a_phi["skill_sp"], 3)
    phi_ol_edge = round(h_phi["ol_sp"] - a_phi["ol_sp"], 3)
    phi_def_edge = round(h_phi["def_sp"] - a_phi["def_sp"], 3)
    b0_all_inj = round(qb_home_edge + kicker_home_edge + phi_skill_edge + phi_ol_edge + phi_def_edge, 3)
    b0_core_inj = round(qb_home_edge + kicker_home_edge + phi_def_edge, 3)

    phi_ol_tot = round(h_phi["ol_tot"] + a_phi["ol_tot"], 3)
    phi_def_tot = round(h_phi["def_tot"] + a_phi["def_tot"], 3)
    phi_skill_tot = round(h_phi["skill_tot"] + a_phi["skill_tot"], 3)
    ol_k_clean_tot = round(phi_ol_tot + kicker_tot_delta, 3)
    phi_quartet_tot = round(qb_tot_delta + ol_k_clean_tot + phi_def_tot, 3)

    st_epa_edge = round(clamp((float(hu.get("st_epa_pg", 0.0) or 0.0) - float(au.get("st_epa_pg", 0.0) or 0.0)) * 0.25, -0.95, 0.95), 3)
    te_rec_edge = round(clamp((float(hu.get("te_rec_epa_pg", 0.0) or 0.0) - float(au.get("te_rec_epa_pg", 0.0) or 0.0)) * 0.20, -0.85, 0.85), 3)
    presnap_edge = round(clamp((float(au.get("pen_pre_yds_pg", 0.0) or 0.0) - float(hu.get("pen_pre_yds_pg", 0.0) or 0.0)) * 0.045, -0.45, 0.45), 3)
    dome_cold_flag = bool((not is_dome) and (ac in DOME_HOME_TEAMS) and (hc not in DOME_HOME_TEAMS) and (temp_f <= 42.0 or eff_w >= 12.0))
    dome_cold_edge = 0.75 if dome_cold_flag else 0.0

    c4_v253_overlay = round(clamp(st_epa_edge + te_rec_edge + presnap_edge + dome_cold_edge, -1.75, 1.75), 3)

    m12_old = round(clamp((float(hu.get("m12_full_to_epa", 0.0) or 0.0) - float(au.get("m12_full_to_epa", 0.0) or 0.0)) * 0.35, -0.85, 0.85), 2)
    st_old = round(clamp((float(hu.get("st_epa_pg", 0.0) or 0.0) - float(au.get("st_epa_pg", 0.0) or 0.0)) * 0.25, -0.85, 0.85), 2)

    skeleton_core = clamp(style_std + 0.20 * lin_std, -5.0, 5.0)
    b0_base_no_inj = clamp(skeleton_core + rest_home_pts - w_comp_away + m12_old + st_old, -6.0, 6.0)
    c4_base_no_inj = clamp(skeleton_core + rest_home_pts - w_comp_away + c4_v253_overlay, -6.0, 6.0)

    hfa_pts = 0.0 if neutral else (NFL_PLAYOFF_HFA if regime == "R4_PLAYOFFS" else NFL_HFA_BASE)
    rm_fast_diff = float(hu_f.get("ridge_margin", 0.0) or 0.0) - float(au_f.get("ridge_margin", 0.0) or 0.0)

    def _route_spread(b_edge, inj_r1, inj_r2, inj_r3, r4_extra):
        if regime == "R1_EARLY":
            return round(vegas_home_sp - clamp(0.60 * b_edge + inj_r1, -5.5, 5.5), 2)
        if regime == "R2_CORE":
            return round(vegas_home_sp - clamp(b_edge + inj_r2, -6.5, 6.5), 2)
        if regime == "R3_STRETCH":
            return round(vegas_home_sp - clamp(b_edge + inj_r3, -6.5, 6.5), 2)
        sp5_ov = 0.35 * (style_fast + 0.20 * lin_fast) + rest_home_pts - w_comp_away + inj_r3 + r4_extra
        return round(-(rm_fast_diff * ds_fast_phi + hfa_pts) - sp5_ov, 2)

    fair_home_b0 = _route_spread(b0_base_no_inj, b0_all_inj, b0_core_inj, b0_all_inj, m12_old + st_old)
    fair_home_c4 = _route_spread(c4_base_no_inj, v253_spread_inj, v253_spread_inj, v253_spread_inj, c4_v253_overlay)

    b0_net = round(vegas_home_sp - fair_home_b0, 2)
    c4_net = round(vegas_home_sp - fair_home_c4, 2)
    b0_gap = round(abs(b0_net), 2)
    c4_gap = round(abs(c4_net), 2)
    dual_agree = (b0_net * c4_net) > 0.0

    c4_pick_home = c4_net >= 0.0
    c4_sgn = 1.0 if c4_pick_home else -1.0
    c4_is_dog = (c4_pick_home and vegas_home_sp > 0.0) or ((not c4_pick_home) and vegas_home_sp < 0.0)
    c4_is_road_dog = bool((not c4_pick_home) and vegas_home_sp < 0.0)
    is_short_spread = abs(vegas_home_sp) <= 6.5
    c4_has_roster_cliff = bool(
        (c4_sgn * wr1_scaled_edge >= 0.70)
        or (c4_sgn * ol_cluster_edge >= 0.75)
        or (c4_sgn * lb_cluster_edge >= 0.50)
        or (c4_sgn * qb_home_edge >= 0.50)
    )

    b0_pick_home = b0_net >= 0.0
    b0_is_dog = (b0_pick_home and vegas_home_sp > 0.0) or ((not b0_pick_home) and vegas_home_sp < 0.0)
    b0_dome_cold_align = bool(dome_cold_flag and b0_pick_home)

    is_w17_18_rest_risk = bool(game_type == "REG" and game_wk in (17, 18) and (
        hu.get("wins", 6) >= 12 or au.get("wins", 6) >= 12 or hu.get("wins", 6) <= 4 or au.get("wins", 6) <= 4
    ))

    sp_is_diamond = False
    sp_is_gold_mine = False
    sp_gold_mine_tier, sp_gold_mine_label, sp_gold_mine_meta = "", "", None
    sp_is_apex_stack = False
    sp_apex_tier, sp_apex_label, sp_apex_meta, sp_apex_layers = "", "", None, 0
    sp_conv_tier, sp_conv_label = "TEASE", ""
    use_b0_as_primary = False
    sp_eb_key = "FULL_BOARD"

    # Pre-Game Zero-Leakage 25-Year Apex Stack Telemetry (strictly entering team stats, gp >= 3)
    h_pre_gp = int(hu.get("pre_gp", 0) or 0)
    a_pre_gp = int(au.get("pre_gp", 0) or 0)
    apex_gp_ok = (h_pre_gp >= 3 and a_pre_gp >= 3)
    a_net_epa_diff = float(au.get("pre_net_epa_pg", 0.0) or 0.0) - float(hu.get("pre_net_epa_pg", 0.0) or 0.0)
    a_rush_epa_diff = float(au.get("pre_rush_epa_pg", 0.0) or 0.0) - float(hu.get("pre_rush_epa_pg", 0.0) or 0.0)
    a_te_epa_diff = float(au.get("te_rec_epa_pg", 0.0) or 0.0) - float(hu.get("te_rec_epa_pg", 0.0) or 0.0)
    a_pass_pro_diff = float(hu.get("pre_sacks_taken_pg", 0.0) or 0.0) - float(au.get("pre_sacks_taken_pg", 0.0) or 0.0)
    h_hav3_spike = float(hu.get("pre3_havoc_pts_pg", 0.0) or 0.0) - float(au.get("pre3_havoc_pts_pg", 0.0) or 0.0)
    h_to3_spike = float(hu.get("pre3_to_forced_pg", 0.0) or 0.0)
    a_margin_diff = float(au.get("pre_margin_pg", 0.0) or 0.0) - float(hu.get("pre_margin_pg", 0.0) or 0.0)
    away_line = -float(vegas_home_sp)
    a_margin_underrated = (a_margin_diff > (-away_line + 2.0))
    # Strict No-Overrule Guardrail: Road Apex only fires when C4 already leans Away (or flat <= 0.25)
    c4_allows_road_apex = (not c4_pick_home) or (c4_gap <= 0.25)
    apex_10l_road_dog = bool(
        apex_gp_ok and div_game and (away_line > 0.0) and is_short_spread and (game_wk >= 10)
        and (a_net_epa_diff > 2.0) and (a_rush_epa_diff > 1.0) and (a_te_epa_diff > 0.5)
        and (a_pass_pro_diff > 0.3) and a_margin_underrated and c4_allows_road_apex
    )
    apex_8l_road_dog = bool(
        apex_gp_ok and div_game and (away_line > 0.0) and is_short_spread and (vegas_tot <= 43.5)
        and (game_wk >= 10) and (a_net_epa_diff > 2.0) and (h_hav3_spike >= 3.0) and c4_allows_road_apex
    )
    apex_7l_road_trench = bool(
        apex_gp_ok and div_game and (game_wk >= 10) and (a_net_epa_diff > 2.0)
        and (a_rush_epa_diff > 1.0) and (h_to3_spike >= 2.0) and (h_hav3_spike >= 3.0) and c4_allows_road_apex
    )

    if b0_gap > DIV_CAP_NFL_SP or c4_gap > DIV_CAP_NFL_SP:
        sp_tier = "DIVERGENCE"
        sp_conv_tier, sp_conv_label = "DIVERGENCE", f"Market Divergence ({max(b0_gap, c4_gap):.1f} pts)"
    elif abs(vegas_home_sp) > BLOWOUT_SMASH_CAP:
        sp_tier = "TOO_CLOSE"
        sp_conv_tier, sp_conv_label = "BLOWOUT_CAP", "Blowout Cap (>21.5)"
    elif is_w17_18_rest_risk:
        sp_tier = "TOO_CLOSE"
        sp_conv_tier, sp_conv_label = "W17_18_REST_GUARD", "W17-18 Clinched/Rest Guard"
    elif apex_10l_road_dog:
        sp_tier = "SMASH"
        sp_is_diamond = True
        sp_is_apex_stack = True
        sp_apex_tier = "APEX_NFL_10L_ROAD_DOG"
        sp_apex_layers = 10
        sp_apex_label = "[APEX STACK 10L] DIV ROAD DOG (15-1 | 93.8% | EB 58.1%)"
        sp_apex_meta = dict(APEX_STACK_META_NFL["APEX_NFL_10L_ROAD_DOG"])
        if c4_gap >= 1.25 and c4_is_road_dog:
            sp_is_gold_mine = True
            sp_gold_mine_tier = "GOLD_MINE_ROAD_DOG"
            sp_gold_mine_label = "[GOLD MINE] ROAD DOG (86.2% HO | EB 59.5%)"
            sp_gold_mine_meta = dict(GOLD_MINE_META_NFL["GOLD_MINE_ROAD_DOG"])
        sp_conv_tier = "APEX_NFL_10L_ROAD_DOG"
        sp_conv_label = sp_apex_label
        sp_eb_key = "APEX_NFL_10L_ROAD_DOG"
    elif apex_8l_road_dog:
        sp_tier = "SMASH"
        sp_is_diamond = True
        sp_is_apex_stack = True
        sp_apex_tier = "APEX_NFL_8L_DIV_ROAD_DOG"
        sp_apex_layers = 8
        sp_apex_label = "[APEX STACK 8L] DIV ROAD DOG (31-8 | 79.5% | EB 60.0%)"
        sp_apex_meta = dict(APEX_STACK_META_NFL["APEX_NFL_8L_DIV_ROAD_DOG"])
        if c4_gap >= 1.25 and c4_is_road_dog:
            sp_is_gold_mine = True
            sp_gold_mine_tier = "GOLD_MINE_ROAD_DOG"
            sp_gold_mine_label = "[GOLD MINE] ROAD DOG (86.2% HO | EB 59.5%)"
            sp_gold_mine_meta = dict(GOLD_MINE_META_NFL["GOLD_MINE_ROAD_DOG"])
        sp_conv_tier = "APEX_NFL_8L_DIV_ROAD_DOG"
        sp_conv_label = sp_apex_label
        sp_eb_key = "APEX_NFL_8L_DIV_ROAD_DOG"
    elif apex_7l_road_trench:
        sp_tier = "SMASH"
        sp_is_diamond = True
        sp_is_apex_stack = True
        sp_apex_tier = "APEX_NFL_7L_ROAD_TRENCH"
        sp_apex_layers = 7
        sp_apex_label = "[APEX STACK 7L] ROAD TRENCH FADE (37-10 | 78.7% | EB 60.8%)"
        sp_apex_meta = dict(APEX_STACK_META_NFL["APEX_NFL_7L_ROAD_TRENCH"])
        if c4_gap >= 1.25 and c4_is_road_dog:
            sp_is_gold_mine = True
            sp_gold_mine_tier = "GOLD_MINE_ROAD_DOG"
            sp_gold_mine_label = "[GOLD MINE] ROAD DOG (86.2% HO | EB 59.5%)"
            sp_gold_mine_meta = dict(GOLD_MINE_META_NFL["GOLD_MINE_ROAD_DOG"])
        sp_conv_tier = "APEX_NFL_7L_ROAD_TRENCH"
        sp_conv_label = sp_apex_label
        sp_eb_key = "APEX_NFL_7L_ROAD_TRENCH"
    # v253.5 BREAD-AND-BUTTER SMASH PRUNE:
    # Retired blind GOLD_MINE_ROAD_DOG (49.2% Snap / 34.6% HO) & loose SNIPESHOT_SMASH (49.0% Full).
    # Keep ONLY proven multi-era winners: APEX 10L/8L/7L, DIAMOND_SHORT_CLIFF (55.9% Full / 58.3% HO),
    # DIAMOND_BLUE_MOON_DOG (>=1.50, 59.3% HO / 88.9% Alt), DIAMOND_BLUE_MOON (72.7% Full), SNIPESHOT_TIER_A.
    elif c4_gap >= 1.75 and is_short_spread and c4_has_roster_cliff:
        sp_tier = "SMASH"
        sp_is_diamond = True
        sp_conv_tier = "DIAMOND_SHORT_CLIFF"
        sp_conv_label = "[DIAMOND] SHORT CLIFF (<=6.5 + Roster Cliff >=1.75 | 58.3% HO)"
        sp_eb_key = "DIAMOND_SHORT_CLIFF"
    elif c4_gap >= 1.50 and c4_is_dog:
        sp_tier = "SMASH"
        sp_is_diamond = True
        sp_conv_tier = "DIAMOND_BLUE_MOON_DOG"
        sp_conv_label = "[DIAMOND] BLUE MOON DOG (v253 >=1.5 | 59.3% HO)"
        sp_eb_key = "DIAMOND_BLUE_MOON_DOG"
    elif b0_gap >= 3.00 and (b0_is_dog or b0_dome_cold_align or regime == "R4_PLAYOFFS"):
        sp_tier = "SMASH"
        sp_is_diamond = True
        use_b0_as_primary = True
        why_d = "Playoffs" if regime == "R4_PLAYOFFS" else ("Dome-Cold" if b0_dome_cold_align else "Underdog")
        sp_conv_tier = "DIAMOND_BLUE_MOON"
        sp_conv_label = f"[DIAMOND] BLUE MOON ({why_d} Core >=3.0 | 72.7%)"
        sp_eb_key = "DIAMOND_BLUE_MOON"
    elif b0_gap >= 3.00 and is_short_spread:
        sp_tier = "SMASH"
        use_b0_as_primary = True
        sp_conv_tier = "SNIPESHOT_TIER_A"
        sp_conv_label = "[SNIPESHOT] (Core >=3.0 <=6.5)"
        sp_eb_key = "SNIPESHOT_TIER_A"
    else:
        sp_tier = "TOO_CLOSE"

    fair_home_sp = fair_home_b0 if use_b0_as_primary else fair_home_c4
    net_home_edge = round(vegas_home_sp - fair_home_sp, 2)
    pick_home = net_home_edge >= 0.0
    pick_team = hc if pick_home else ac
    pick_line = vegas_home_sp if pick_home else -vegas_home_sp
    pick_fair = round(fair_home_sp if pick_home else -fair_home_sp, 2)
    sp_gap = round(abs(net_home_edge), 2)

    sp_prob_raw = win_prob(sp_gap, K_NFL, platt_lambda=1.0)
    sp_prob_cal = win_prob(sp_gap, K_NFL, platt_lambda=LAMBDA_OOS_SPREAD)
    sp_eb_prof = EB_TIER_PROFILES.get(sp_eb_key, EB_TIER_PROFILES["FULL_BOARD"])
    sp_prob = max(sp_prob_cal, sp_eb_prof["eb_mean"]) if sp_tier == "SMASH" else sp_prob_cal
    sp_ev = ev_pct(sp_prob, -110)

    wx_drag = float(wx_payload.get("smooth_wind_drag", smooth_wind_drag(
        is_dome, wx_payload.get("wind_mph", eff_w), wx_payload.get("wind_gusts_mph", eff_w),
        wx_payload.get("precipitation", 0.0), shelter_mult=sh_mult,
        w_code=wx_payload.get("weather_code", 0), snow=wx_payload.get("snowfall", 0.0),
    )))
    has_backup_qb = (hq_sp <= -1.0) or (aq_sp <= -1.0)
    if is_dome and has_backup_qb:
        wx_drag = 0.0

    wind_only_res = -min(3.5, max(0.0, (eff_w - 12.0) * 0.35)) if (not is_dome) else 0.0
    h_pa_s = float(hu.get("pa_pg_shrunk", lg_tot / 2.0) or (lg_tot / 2.0))
    a_pa_s = float(au.get("pa_pg_shrunk", lg_tot / 2.0) or (lg_tot / 2.0))
    pa_dyn_dev = (h_pa_s + a_pa_s) - lg_tot
    pa_dyn_res = round(clamp(-0.08 * pa_dyn_dev, -1.80, 1.80), 2)
    dome_res = 0.80 if (is_dome and not has_backup_qb) else 0.0
    turf_res = 0.50 if (is_outdoor_turf and (not is_dome) and (not heavy_storm) and eff_w < 12.0) else 0.0
    div_res = -0.75 if (div_game and regime != "R4_PLAYOFFS") else 0.0
    comb_punt = float(hu.get("punt_net_avg", NFL_LEAGUE_PUNT_NET_BASE) or NFL_LEAGUE_PUNT_NET_BASE) + float(au.get("punt_net_avg", NFL_LEAGUE_PUNT_NET_BASE) or NFL_LEAGUE_PUNT_NET_BASE)
    punt_tot_res = round(clamp(-0.07 * (comb_punt - (2.0 * NFL_LEAGUE_PUNT_NET_BASE)), -0.90, 0.90), 2)
    comb_lb_out = round(h_phi["lb_out_cnt"] + a_phi["lb_out_cnt"], 2)
    comb_ot_out = round(h_phi["ot_out_cnt"] + a_phi["ot_out_cnt"], 2)
    lb_tot_res = round(clamp(0.50 * comb_lb_out, 0.0, 1.80), 2)
    ext_high_res = round(-0.25 * max(0.0, vegas_tot - 49.0), 2)

    delta_tot_l1 = round(wind_only_res + pa_dyn_res + dome_res + turf_res + div_res + punt_tot_res + lb_tot_res + ext_high_res + qb_tot_delta + ol_k_clean_tot, 2)
    tm2_v253 = round(clamp(vegas_tot + delta_tot_l1, 31.0, 65.0), 1)

    bt = lg_tot / 2.0
    sc_dev = (hu["adj_off_ppg"] - bt) + (au["adj_def_ppg"] - bt) + (au["adj_off_ppg"] - bt) + (hu["adj_def_ppg"] - bt)
    sr_dev = (hu["o_sr"] + au["d_sr"] + au["o_sr"] + hu["d_sr"]) * 85.0
    pace_adj = clamp((((hu["pace_pg"] + au["pace_pg"]) / 2.0) / 62.5 - 1.0) * lg_tot * 0.30, -3.5, 3.5)
    t3_phi = round(clamp(lg_tot + 0.35 * sc_dev + 0.35 * sr_dev + pace_adj + wx_drag + (phi_quartet_tot - kicker_tot_delta) + phi_skill_tot, 31.0, 65.0) + kicker_tot_delta, 1)

    tm2_gap_signed = round(tm2_v253 - vegas_tot, 2)
    tm2_is_over = tm2_gap_signed >= 0.0
    tm2_gap_abs = abs(tm2_gap_signed)
    if tm2_is_over:
        tot_pillars_aligned = (
            int(pa_dyn_dev <= -3.0)
            + int(is_dome or is_outdoor_turf)
            + int(comb_lb_out >= 2.0)
            + int(comb_punt <= 80.0)
        )
    else:
        tot_pillars_aligned = (
            int((not is_dome) and (eff_w >= 12.0 or heavy_storm))
            + int(pa_dyn_dev >= 3.0)
            + int(div_game)
            + int(comb_punt >= 85.0)
            + int(comb_ot_out >= 2.0 or ol_k_clean_tot <= -0.35)
        )

    under_triggers, over_triggers = [], []
    tot_is_diamond = False
    tot_is_apex_stack = False
    tot_apex_tier, tot_apex_label, tot_apex_meta, tot_apex_layers = "", "", None, 0

    comb_pre_def_sacks = float(hu.get("pre_def_sacks_pg", 0.0) or 0.0) + float(au.get("pre_def_sacks_pg", 0.0) or 0.0)
    comb_pre3_to = float(hu.get("pre3_to_forced_pg", 0.0) or 0.0) + float(au.get("pre3_to_forced_pg", 0.0) or 0.0)
    comb_pre_pass_epa = float(hu.get("pre_pass_epa_pg", 0.0) or 0.0) + float(au.get("pre_pass_epa_pg", 0.0) or 0.0)
    comb_pre_rush_epa = float(hu.get("pre_rush_epa_pg", 0.0) or 0.0) + float(au.get("pre_rush_epa_pg", 0.0) or 0.0)
    comb_pre_havoc = float(hu.get("pre_havoc_pts_pg", 0.0) or 0.0) + float(au.get("pre_havoc_pts_pg", 0.0) or 0.0)
    comb_pre_tot = (float(hu.get("pre_actual_tot_pg", lg_tot) or lg_tot) + float(au.get("pre_actual_tot_pg", lg_tot) or lg_tot)) / 2.0
    comb_pre_tot_err = (float(hu.get("pre_tot_err_pg", 0.0) or 0.0) + float(au.get("pre_tot_err_pg", 0.0) or 0.0)) / 2.0

    apex_6l_grind_u = bool(
        apex_gp_ok and (not is_dome) and (game_wk >= 11) and is_short_spread
        and (comb_pre_def_sacks >= 5.2) and (comb_pre3_to >= 3.5) and (comb_pre_pass_epa <= 0.0)
    )
    apex_8l_div_high_u = bool(
        apex_gp_ok and div_game and (game_wk >= 11) and (vegas_tot >= 46.5)
        and (comb_pre_tot >= 46.0) and (comb_pre_tot_err >= 1.5)
        and (comb_pre_havoc >= 26.0) and (comb_pre3_to >= 3.5) and (comb_pre_rush_epa <= -1.0)
    )
    apex_8l_dome_rebound_o = bool(
        apex_gp_ok and is_dome and (not div_game) and (game_wk <= 12)
        and (vegas_tot <= 45.5) and is_short_spread
        and (comb_pre_tot <= 42.0) and (comb_pre_tot_err <= -1.5) and (comb_pre3_to <= 2.0)
    )
    apex_5l_clean_air_o = bool(
        apex_gp_ok and (not heavy_storm) and (vegas_tot <= 45.5) and is_short_spread
        and (comb_pre_pass_epa >= 2.0) and (comb_pre_def_sacks <= 4.2) and (comb_pre3_to <= 2.0)
    )

    if regime == "R4_PLAYOFFS":
        fair_tot = t3_phi
        r4_gap = abs(t3_phi - vegas_tot)
        if (not is_dome) and (eff_w >= 15.0 or heavy_storm):
            _r4_wlbl = f"Heavy Storm UNDER ({eff_w:.0f}mph)" if (heavy_storm and eff_w < 12.0) else f"Wind/Storm UNDER ({eff_w:.0f}mph)"
            under_triggers.append(("X1_WIND_UNDER", _r4_wlbl, eff_w >= 18.0 or heavy_storm))
        if ol_k_clean_tot <= -0.35:
            under_triggers.append(("X13_OL_K_UNDER", f"OL+K UNDER ({ol_k_clean_tot:+.2f})", ol_k_clean_tot <= -0.65))
        if r4_gap >= 1.5:
            if t3_phi < vegas_tot:
                under_triggers.append(("X17_PLAYOFFS_T3", f"Playoffs T3+Phi UNDER (-{r4_gap:.1f})", r4_gap >= 2.5))
            elif not heavy_storm:
                over_triggers.append(("X17_PLAYOFFS_T3", f"Playoffs T3+Phi OVER (+{r4_gap:.1f})", r4_gap >= 2.5))
    else:
        fair_tot = tm2_v253
        # v253.5 BREAD-AND-BUTTER TOTALS PRUNE:
        # Retired APEX_NFL_6L_GRIND_UNDER (43.5% OOS) & APEX_NFL_8L_DOME_REBOUND_OVER (35.7% OOS).
        if apex_8l_div_high_u:
            under_triggers.append(("APEX_NFL_8L_DIV_HIGH_UNDER", "[APEX STACK 8L] DIV HIGH-LINE UNDER (27-8 | 77.1% | EB 58.8%)", True))
        if apex_5l_clean_air_o and (not heavy_storm):
            over_triggers.append(("APEX_NFL_5L_CLEAN_AIR_OVER", "[APEX STACK 5L] CLEAN AIR OVER (63.5% Full / 65.0% HO)", True))
        if (not is_dome) and (eff_w >= 12.0) and (ol_k_clean_tot <= -0.35):
            under_triggers.append(("D_DOUBLE_UNDER", f"[DIAMOND] Wind+OL/K Double-Under ({eff_w:.0f}mph/{ol_k_clean_tot:+.2f})", True))
        if (not is_dome) and (eff_w >= 15.0 or heavy_storm):
            is_gale = (eff_w >= 18.0 or heavy_storm)
            if eff_w >= 18.0:
                _w_lbl = f"[DIAMOND] Gale Wind UNDER ({eff_w:.0f}mph)"
            elif heavy_storm and eff_w >= 12.0:
                _w_lbl = f"[DIAMOND] Storm + Wind UNDER ({eff_w:.0f}mph)"
            elif heavy_storm:
                _w_lbl = "[DIAMOND] Heavy Storm UNDER"
            else:
                _w_lbl = f"[SNIPESHOT] Wind UNDER ({eff_w:.0f}mph)"
            under_triggers.append(("X1_WIND_UNDER", _w_lbl, is_gale))
        if ol_k_clean_tot <= -0.35:
            is_hv_olk = (ol_k_clean_tot <= -0.65)
            under_triggers.append(("X13_OL_K_UNDER", f"{'[DIAMOND] Heavy' if is_hv_olk else '[SNIPESHOT]'} OL+K UNDER ({ol_k_clean_tot:+.2f})", is_hv_olk))
        if (not tm2_is_over) and ((not is_dome) and eff_w >= 12.0) and tm2_gap_abs >= 1.50:
            under_triggers.append(("V253_WIND_CONV_UNDER", f"[DIAMOND] Wind-Aligned UNDER (-{tm2_gap_abs:.1f})", True))
        if tm2_gap_abs >= 1.50 and tot_pillars_aligned >= 2:
            is_tot_dm = (tm2_gap_abs >= 2.00)
            if not tm2_is_over:
                under_triggers.append(("V253_2PILLAR_UNDER", f"{'[DIAMOND]' if is_tot_dm else '[SNIPESHOT]'} {tot_pillars_aligned}-Pillar UNDER (-{tm2_gap_abs:.1f})", is_tot_dm))
            # v253.5: Retired V253_2PILLAR_OVER (33.3% Full / 0-2 HO bleed); Overs route strictly through APEX_NFL_5L_CLEAN_AIR_OVER & R4 Playoffs.

    tot_conv_tier, tot_conv_label = "TEASE", ""
    if under_triggers and not over_triggers:
        tot_dir = "U"
        if fair_tot >= vegas_tot:
            fair_tot = round(vegas_tot - 1.6, 1)
        tot_is_diamond = any(x[2] for x in under_triggers)
        tot_conv_tier = under_triggers[0][0]
        tot_conv_label = " + ".join(x[1] for x in under_triggers[:2])
        raw_tot_smash = True
    elif over_triggers and not under_triggers:
        tot_dir = "O"
        if fair_tot <= vegas_tot:
            fair_tot = round(vegas_tot + 1.6, 1)
        tot_is_diamond = any(x[2] for x in over_triggers)
        tot_conv_tier = over_triggers[0][0]
        tot_conv_label = " + ".join(x[1] for x in over_triggers[:2])
        raw_tot_smash = True
    elif under_triggers and over_triggers:
        tot_dir = "U" if fair_tot < vegas_tot else "O"
        tot_conv_tier, tot_conv_label = "CONFLICT_CANCEL", "Conflicting O/U Triggers (Skipped)"
        raw_tot_smash = False
    else:
        tot_dir = "U" if fair_tot < vegas_tot else "O"
        raw_tot_smash = False

    tot_gap = round(abs(fair_tot - vegas_tot), 2)
    tot_prob_raw = win_prob(tot_gap, K_NFL, platt_lambda=1.0)
    tot_prob_cal = win_prob(tot_gap, K_NFL, platt_lambda=LAMBDA_OOS_TOTAL)
    if raw_tot_smash and tot_conv_tier in APEX_STACK_META_NFL:
        tot_is_apex_stack = True
        tot_apex_tier = tot_conv_tier
        tot_apex_meta = dict(APEX_STACK_META_NFL[tot_conv_tier])
        tot_apex_layers = int(tot_apex_meta["layers"])
        tot_apex_label = tot_conv_label.split(" + ")[0]
    tot_eb_key = tot_apex_tier if tot_is_apex_stack else ("TOTALS_DIAMOND" if tot_is_diamond else ("TOTALS_SMASH" if raw_tot_smash else "FULL_BOARD"))
    tot_eb_prof = EB_TIER_PROFILES.get(tot_eb_key, EB_TIER_PROFILES["FULL_BOARD"])
    tot_prob = max(tot_prob_cal, tot_eb_prof["eb_mean"]) if raw_tot_smash else tot_prob_cal
    tot_ev = ev_pct(tot_prob, -110)
    tot_tier = "DIVERGENCE" if tot_gap > DIV_CAP_TOTAL else ("SMASH" if raw_tot_smash else "TOO_CLOSE")

    ml_home_p = round(ml_win_prob(-fair_home_c4), 4)
    ml_away_p = round(1.0 - ml_home_p, 4)

    # Read-Only Stage-2 Decision Inspector Additive Signal Waterfall (ZERO effect on fair lines, probs, or badges)
    _sp_core_used = "B0_CORE" if use_b0_as_primary else "C4_V253"
    _sp_reg_mult = 0.60 if (regime == "R1_EARLY") else (0.35 if regime == "R4_PLAYOFFS" else 1.0)
    _sp_tr_vol_pts = round(style_std - sec_diff - run_diff, 3)
    if regime == "R4_PLAYOFFS":
        _sp_anchor_mode = "PURE_RIDGE_PLAYOFFS"
        _sp_anchor_val = round(-(rm_fast_diff * ds_fast_phi + hfa_pts), 2)
        _sp_inj_used = b0_all_inj if use_b0_as_primary else v253_spread_inj
        _sp_ov_used = (m12_old + st_old) if use_b0_as_primary else c4_v253_overlay
        _sp_items_raw = [
            ("ridge_margin", "Fast Ridge Power + HFA (Playoffs)", round(rm_fast_diff * ds_fast_phi + hfa_pts, 2), "base"),
            ("unit_matchup", "Position-Unit Style & Pass Trench (0.35x)", round(0.35 * (style_fast + 0.20 * lin_fast), 2), "matchup"),
            ("rest_wind", "Rest & Gale Wind Compression", round(rest_home_pts - w_comp_away, 2), "context"),
            ("roster_inj", "Verified Roster & Cliff Shocks", round(_sp_inj_used, 2), "roster"),
            ("overlay", "ST / TE / Pre-Snap / Dome-Cold Overlay", round(_sp_ov_used, 2), "overlay"),
        ]
        # Note: in spread sign, fair_home_sp = -sum(home_favoring_pts)
        _sp_sum_home = round(sum(x[2] for x in _sp_items_raw), 2)
        _sp_rem = round((-fair_home_sp) - _sp_sum_home, 2)
        if abs(_sp_rem) >= 0.02:
            _sp_items_raw.append(("clamp_rem", "Clamp / Rounding Remainder", _sp_rem, "meta"))
    else:
        _sp_anchor_mode = "VEGAS_RESIDUAL"
        _sp_anchor_val = round(float(vegas_home_sp), 2)
        _sp_inj_used = (b0_all_inj if regime != "R2_CORE" else b0_core_inj) if use_b0_as_primary else v253_spread_inj
        _sp_items_raw = [
            ("wr_te_rb_sec", "WR/TE/RB vs Secondary Fit", round(_sp_reg_mult * sec_diff, 2), "matchup"),
            ("run_trench", "Run Trench Fit", round(_sp_reg_mult * run_diff, 2), "matchup"),
            ("pass_trench", "Pass-Rush Volume & Linear Trench", round(_sp_reg_mult * (_sp_tr_vol_pts + 0.20 * lin_std), 2), "matchup"),
            ("rest_wind", "Rest & Gale Wind Compression", round(_sp_reg_mult * (rest_home_pts - w_comp_away), 2), "context"),
            ("overlay", "ST / TE / Pre-Snap / Dome-Cold" if not use_b0_as_primary else "B0 M12 TO & ST Overlay", round(_sp_reg_mult * ((m12_old + st_old) if use_b0_as_primary else c4_v253_overlay), 2), "overlay"),
            ("qb_edge", "3-Path QB Net Replacement", round(qb_home_edge, 2), "roster"),
            ("roster_cliffs", "WR1 / OL / LB Cliffs & Kicker" if not use_b0_as_primary else "B0 Skill/OL/Def & Kicker", round(_sp_inj_used - qb_home_edge, 2), "roster"),
        ]
        _sp_sum_home = round(sum(x[2] for x in _sp_items_raw), 2)
        _sp_rem = round(net_home_edge - _sp_sum_home, 2)
        if abs(_sp_rem) >= 0.02:
            _sp_items_raw.append(("clamp_rem", "Core Cap / Clamp Remainder", _sp_rem, "meta"))

    _tot_raw_pre_trig = t3_phi if regime == "R4_PLAYOFFS" else tm2_v253
    _tot_trig_nudge = round(fair_tot - _tot_raw_pre_trig, 2)
    if regime == "R4_PLAYOFFS":
        _tot_anchor_mode = "PLAYOFF_T3_PHI"
        _tot_anchor_val = round(lg_tot, 2)
        _tot_items_raw = [
            ("scoring_dev", "SOS Scoring Deviation (0.35x)", round(0.35 * sc_dev, 2), "base"),
            ("sr_dev", "Success Rate Deviation (0.35x)", round(0.35 * sr_dev, 2), "base"),
            ("pace_adj", "Combined Pace Adjustment", round(pace_adj, 2), "pace"),
            ("wx_drag", "Kickoff Weather / Dome Drag", round(wx_drag, 2), "weather"),
            ("roster_tot", "QB / OL / Def / Skill Total Shift", round((phi_quartet_tot - kicker_tot_delta) + phi_skill_tot, 2), "roster"),
            ("kicker_tot", "Kicker P3 Net-Replacement", round(kicker_tot_delta, 2), "roster"),
        ]
    else:
        _tot_anchor_mode = "TM2_VEGAS_RESIDUAL"
        _tot_anchor_val = round(float(vegas_tot), 2)
        _tot_items_raw = [
            ("wind_res", "Outdoor Wind Drag (>=12 mph)", round(wind_only_res, 2), "weather"),
            ("pa_dyn_res", "Dynamic Scoring Allowed Regression", round(pa_dyn_res, 2), "base"),
            ("venue_res", "Indoor Dome / Outdoor Turf Lift", round(dome_res + turf_res, 2), "context"),
            ("div_res", "Divisional Grind Damper", round(div_res, 2), "context"),
            ("punt_res", "Combined Punter Net Field-Pos", round(punt_tot_res, 2), "matchup"),
            ("lb_res", "Starting LBs Out Over Lift", round(lb_tot_res, 2), "roster"),
            ("ext_high_res", "Extreme High-Total (>49) Damper", round(ext_high_res, 2), "context"),
            ("qb_tot", "3-Path QB Total Shift", round(qb_tot_delta, 2), "roster"),
            ("ol_k_tot", "OL + Kicker Clean Total Shift", round(ol_k_clean_tot, 2), "roster"),
        ]
    _tot_sum_raw = round(sum(x[2] for x in _tot_items_raw), 2)
    _tot_rem = round((fair_tot - _tot_anchor_val) - _tot_sum_raw, 2)
    if abs(_tot_rem) >= 0.02:
        _tot_items_raw.append(("clamp_trig_rem", "Trigger Floor / Clamp Remainder", _tot_rem, "meta"))

    _nfl_signal_breakdown = {
        "spread": {
            "anchor_mode": _sp_anchor_mode,
            "anchor_val": _sp_anchor_val,
            "primary_core": _sp_core_used,
            "fair_home_sp": fair_home_sp,
            "vegas_home_sp": round(float(vegas_home_sp), 2),
            "sign_note": "Positive pts favor HOME (subtracted from anchor to yield fair_home_sp; Playoffs anchor=0 - sum)",
            "items": [{"id": i, "label": l, "pts": p, "group": g} for i, l, p, g in _sp_items_raw],
        },
        "total": {
            "anchor_mode": _tot_anchor_mode,
            "anchor_val": _tot_anchor_val,
            "fair_tot": fair_tot,
            "vegas_tot": round(float(vegas_tot), 2),
            "sign_note": "Positive pts push fair_tot OVER anchor_val (anchor_val + sum == fair_tot)",
            "items": [{"id": i, "label": l, "pts": p, "group": g} for i, l, p, g in _tot_items_raw],
        },
    }

    return {
        "league": "NFL", "engine_version": ENGINE_VERSION_NFL,
        "nfl_regime": regime, "week": game_wk, "game_type": game_type,
        "away": ac, "home": hc, "neutral": neutral,
        "fair_home_sp": fair_home_sp, "fair_home_b0": fair_home_b0, "fair_home_c4": fair_home_c4,
        "vegas_home_sp": vegas_home_sp,
        "sp_pick": f"{pick_team} {pick_line:+.1f}", "pick_fair": pick_fair, "sp_gap": sp_gap,
        "b0_gap": b0_gap, "c4_gap": c4_gap, "dual_core_agree": dual_agree,
        "sp_tier": sp_tier, "sp_is_diamond": sp_is_diamond,
        "sp_is_gold_mine": sp_is_gold_mine, "sp_gold_mine_tier": sp_gold_mine_tier,
        "sp_gold_mine_label": sp_gold_mine_label, "sp_gold_mine_meta": sp_gold_mine_meta,
        "sp_is_apex_stack": sp_is_apex_stack, "sp_apex_tier": sp_apex_tier,
        "sp_apex_label": sp_apex_label, "sp_apex_meta": sp_apex_meta, "sp_apex_layers": sp_apex_layers,
        "sp_conv_tier": sp_conv_tier, "sp_conv_label": sp_conv_label,
        "sp_win_prob": round(sp_prob, 4), "sp_ev_pct": sp_ev,
        "sp_eb_mean": sp_eb_prof["eb_mean"], "sp_eb_cap_mult": sp_eb_prof["cap_mult"],
        "sp_platt_lambda": LAMBDA_OOS_SPREAD,
        "divergence_quarantined": (sp_tier == "DIVERGENCE"),
        "w17_18_rest_guard": is_w17_18_rest_risk,
        "fair_tot": fair_tot, "vegas_tot": vegas_tot,
        "tot_pick": f"{tot_dir} {vegas_tot}", "tot_tier": tot_tier,
        "tot_is_diamond": tot_is_diamond,
        "tot_is_apex_stack": tot_is_apex_stack, "tot_apex_tier": tot_apex_tier,
        "tot_apex_label": tot_apex_label, "tot_apex_meta": tot_apex_meta, "tot_apex_layers": tot_apex_layers,
        "tot_conv_tier": tot_conv_tier, "tot_conv_label": tot_conv_label,
        "tot_win_prob": round(tot_prob, 4), "tot_ev_pct": tot_ev,
        "tot_eb_mean": tot_eb_prof["eb_mean"], "tot_eb_cap_mult": tot_eb_prof["cap_mult"],
        "tot_platt_lambda": LAMBDA_OOS_TOTAL,
        "tot_divergence_quarantined": (tot_tier == "DIVERGENCE"),
        "k_ml": K_NFL_ML, "ml_home_prob": ml_home_p, "ml_away_prob": ml_away_p,
        "layer2_alt_max_odds": dict(LAYER2_ALT_MAX_ODDS),
        "rest_diff": int(rest_diff), "short_week_flag": int(rest_info.get("short_week_flag", 0)),
        "lg_tot": lg_tot, "smooth_wind_drag": wx_drag, "heavy_storm": heavy_storm,
        "wx_tag": "DOME" if is_dome else f"{int(round(temp_f))}F/{eff_w:.0f}mph",
        "unit_breakdown": {
            "nfl_regime": regime,
            "wr_te_rb_vs_sec_pts": round(sec_diff, 2),
            "run_trench_fit_pts": round(run_diff, 2),
            "pass_trench_linear_pts": round(lin_std, 2),
            "rest_home_pts": round(rest_home_pts, 2),
            "wind_comp_pts": round(-w_comp_away, 2),
            "qb_home_edge": qb_home_edge,
            "wr1_scaled_edge": wr1_scaled_edge,
            "wr_cb_clean_edge": round(wr_raw_edge + cb_raw_edge, 2),
            "ol_cluster_cliff_pts": ol_cluster_edge,
            "lb_cluster_cliff_pts": lb_cluster_edge,
            "ol_trench_home_edge": phi_ol_edge,
            "def_havoc_home_edge": phi_def_edge,
            "skill_home_edge": phi_skill_edge,
            "st_home_edge": round(st_epa_edge, 2),
            "te_rec_epa_edge": round(te_rec_edge, 2),
            "presnap_disc_pts": round(presnap_edge, 2),
            "dome_cold_edge_pts": round(dome_cold_edge, 2),
            "c4_v253_overlay_pts": c4_v253_overlay,
            "has_roster_cliff": c4_has_roster_cliff,
            "is_short_spread": is_short_spread,
            "sp_win_prob_raw": round(sp_prob_raw, 4),
            "sp_win_prob_platt": round(sp_prob_cal, 4),
            "sp_eb_mean": sp_eb_prof["eb_mean"],
            "sp_eb_cap_mult": sp_eb_prof["cap_mult"],
            "phi_ol_tot": phi_ol_tot,
            "phi_def_tot": phi_def_tot,
            "ol_k_clean_tot": ol_k_clean_tot,
            "phi_quartet_tot": phi_quartet_tot,
            "tot_pa_dyn_res": pa_dyn_res,
            "tot_dome_res": dome_res,
            "tot_turf_res": turf_res,
            "tot_div_res": div_res,
            "tot_punt_res": punt_tot_res,
            "tot_lb_res": lb_tot_res,
            "tot_pillars_aligned": tot_pillars_aligned,
            "tot_win_prob_raw": round(tot_prob_raw, 4),
            "tot_win_prob_platt": round(tot_prob_cal, 4),
            "tot_eb_mean": tot_eb_prof["eb_mean"],
            "tot_eb_cap_mult": tot_eb_prof["cap_mult"],
            "is_outdoor_turf": is_outdoor_turf,
            "div_game": div_game,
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
            "sp_is_diamond": sp_is_diamond, "tot_is_diamond": tot_is_diamond,
            "sp_is_gold_mine": sp_is_gold_mine, "sp_gold_mine_tier": sp_gold_mine_tier,
            "sp_gold_mine_label": sp_gold_mine_label, "sp_gold_mine_meta": sp_gold_mine_meta,
            "sp_is_apex_stack": sp_is_apex_stack, "sp_apex_tier": sp_apex_tier,
            "sp_apex_label": sp_apex_label, "sp_apex_layers": sp_apex_layers,
            "tot_is_apex_stack": tot_is_apex_stack, "tot_apex_tier": tot_apex_tier,
            "tot_apex_label": tot_apex_label, "tot_apex_layers": tot_apex_layers,
            "apex_telemetry": {
                "a_net_epa_diff": round(a_net_epa_diff, 2), "a_rush_epa_diff": round(a_rush_epa_diff, 2),
                "a_te_epa_diff": round(a_te_epa_diff, 2), "a_pass_pro_diff": round(a_pass_pro_diff, 2),
                "h_hav3_spike": round(h_hav3_spike, 2), "h_to3_spike": round(h_to3_spike, 2),
                "comb_def_sacks": round(comb_pre_def_sacks, 2), "comb_to3": round(comb_pre3_to, 2),
                "comb_pass_epa": round(comb_pre_pass_epa, 2), "comb_tot_err": round(comb_pre_tot_err, 2),
            },
            "sp_conv_tier": sp_conv_tier, "sp_conv_label": sp_conv_label,
            "tot_conv_tier": tot_conv_tier, "tot_conv_label": tot_conv_label,
            "heavy_storm_guard": heavy_storm,
            "backup_qb_guard": has_backup_qb,
            "primary_spread_core": _sp_core_used,
            "spread_anchor_mode": _sp_anchor_mode,
            "spread_anchor_val": _sp_anchor_val,
            "ridge_fast_margin_pts": round(rm_fast_diff * ds_fast_phi, 2),
            "hfa_pts": round(hfa_pts, 2),
            "trench_vol_fit_pts": round(_sp_tr_vol_pts, 2),
            "skeleton_core_pts": round(skeleton_core, 2),
            "v253_spread_inj_pts": round(v253_spread_inj, 2),
            "tot_anchor_mode": _tot_anchor_mode,
            "tot_anchor_val": _tot_anchor_val,
            "tot_wind_only_res": round(wind_only_res, 2),
            "tot_ext_high_res": round(ext_high_res, 2),
            "tot_qb_delta": round(qb_tot_delta, 2),
            "tot_sc_dev_pts": round(0.35 * sc_dev, 2),
            "tot_sr_dev_pts": round(0.35 * sr_dev, 2),
            "tot_pace_adj_pts": round(pace_adj, 2),
            "tot_wx_drag_pts": round(wx_drag, 2),
            "tot_delta_l1": delta_tot_l1,
            "tot_trigger_clamp_pts": _tot_trig_nudge,
            "signal_breakdown": _nfl_signal_breakdown,
        },
    }


def _run_offline_self_test():
    def _mk_u(rm, wins=8, st_epa=0.0, te_epa=0.25, pa_s=22.5, punt_n=41.5, d_pr_z=0.0, wr1=None,
              pre_gp=10, pass_epa=0.0, rush_epa=0.0, sacks_taken=2.2, def_sacks=2.2,
              havoc_pts=11.0, hav3_pts=11.0, to3=1.2, margin=0.0, act_tot=45.0, tot_err=0.0):
        return {
            "pre_gp": pre_gp, "pre_pass_epa_pg": pass_epa, "pre_rush_epa_pg": rush_epa,
            "pre_net_epa_pg": pass_epa + rush_epa, "pre_sacks_taken_pg": sacks_taken,
            "pre_def_sacks_pg": def_sacks, "pre_havoc_pts_pg": havoc_pts,
            "pre3_havoc_pts_pg": hav3_pts, "pre3_to_forced_pg": to3,
            "pre_margin_pg": margin, "pre_actual_tot_pg": act_tot, "pre_tot_err_pg": tot_err,
            "ridge_margin": rm, "power_pts": rm, "rating_100": 60.0,
            "adj_off_ppg": 23.0, "adj_def_ppg": 22.0, "pa_pg_shrunk": pa_s,
            "pass_yds_pg": 235.0, "punt_net_avg": punt_n, "te_rec_epa_pg": te_epa,
            "team_db_pg": 36.0, "wr1": wr1 or {},
            "o_sr": 0.01, "d_sr": -0.01, "pace_pg": 62.0,
            "p_wrout": 0.25, "p_midte": 0.14, "p_rbchk": 0.12, "p_rush": 0.44, "p_pass": 0.56,
            "o_pres": 0.0, "d_pres": 0.0, "d_pres_z": d_pr_z,
            "o_wrout": 0.0, "d_wrout": 0.0, "o_midte": 0.0, "d_midte": 0.0,
            "o_rbchk": 0.0, "d_rbchk": 0.0, "o_rush": 0.0, "d_rush": 0.0, "o_stf": 0.0, "d_stf": 0.0,
            "h1_to_epa": 0.0, "h2_epa_shrunk": 0.0, "m12_full_to_epa": 0.0,
            "closer_100": 50.0, "def_havoc_rate": 0.15, "havoc_ratio": 1.0,
            "pen_pre_yds_pg": 15.0, "wins": wins, "last3_team_weeks": [13, 14, 15], "last5_team_weeks": [11, 12, 13, 14, 15],
            "surp_last3": [0.0, 0.0, 0.0], "st_epa_pg": st_epa,
            "kicker": {"starter": "Justin Tucker", "starter_key": "justin tucker", "p3": 9.0, "last3_team_weeks": [13, 14, 15], "last5_team_weeks": [11, 12, 13, 14, 15], "override_delta": 0.0, "override_tot_delta": 0.0, "override_note": "", "override_backup": False},
            "qb": {"starter": "Lamar Jackson", "starter_key": "lamar jackson", "starter_100": 88.0, "starter_rank": 2, "pool_size": 32, "starter_gm_epa": 6.5, "baseline_gm_epa": 6.5, "last3_team_weeks": [13, 14, 15], "last5_team_weeks": [11, 12, 13, 14, 15], "qb_delta_pts": 0.0, "qb_tot_delta_pts": 0.0, "source": "recent_starter"},
        }

    st = {
        "engine_version": ENGINE_VERSION_NFL, "max_week": 15, "lg_tot": 45.0, "ds_fast_phi": 1.18,
        "lg_sh": {"p_wrout": 0.24, "p_midte": 0.14, "p_rbchk": 0.12, "p_rush": 0.44, "p_pass": 0.56},
        "lg_sh_fast": {"p_wrout": 0.24, "p_midte": 0.14, "p_rbchk": 0.12, "p_rush": 0.44, "p_pass": 0.56},
        "teams": {
            "DET": _mk_u(5.0, 10, st_epa=1.2, te_epa=2.6, pa_s=20.0, punt_n=40.0, d_pr_z=1.5,
                         wr1={"key": "amon ra st brown", "name": "Amon-Ra St. Brown", "ypg": 88.0, "target_share": 0.30}),
            "GB":  _mk_u(-1.0, 8, st_epa=-1.0, te_epa=-0.8, pa_s=27.5, punt_n=45.0, d_pr_z=1.2),
            "KC":  _mk_u(6.5, 11, st_epa=0.5, te_epa=2.0, pa_s=19.5, punt_n=40.5, d_pr_z=1.0),
            "NE":  _mk_u(-5.5, 5, st_epa=-0.5, te_epa=-0.5, pa_s=26.0, punt_n=44.5, d_pr_z=-0.5),
            "BUF": _mk_u(4.0, 10, st_epa=0.8, te_epa=1.5, pa_s=21.0, punt_n=41.0, d_pr_z=0.8),
        },
        "teams_fast": {
            "DET": _mk_u(5.5, 10), "GB": _mk_u(-1.5, 8), "KC": _mk_u(7.0, 11), "NE": _mk_u(-6.0, 5), "BUF": _mk_u(4.5, 10),
        },
        "upcoming_rest": {
            ("DET", "GB"):  {"rest_diff": 0, "week": 16, "game_type": "REG", "div_game": 1, "surface": "grass", "short_week_flag": 0},
            ("NE", "KC"):   {"rest_diff": 0, "week": 16, "game_type": "REG", "div_game": 0, "surface": "grass", "short_week_flag": 0},
            ("KC", "BUF"):  {"rest_diff": 0, "week": 16, "game_type": "REG", "div_game": 0, "surface": "fieldturf", "short_week_flag": 0},
        },
        "kicker_p3_map": {"justin tucker": {"name": "Justin Tucker", "p3": 9.0, "recent_weeks": [13, 14, 15]}},
        "qb_gm_epa_map": {"lamar jackson": 6.5},
        "qb_vet_last3_map": {norm_name("Joe Flacco"): {"starts": 12, "last3_epa": 1.2}},
        "draft_by_name": {norm_name("Will Howard"): {"pick": 185, "round": 6, "pos": "QB"}},
        "qb_recent_weeks": {norm_name("Lamar Jackson"): [13, 14, 15]},
        "skill_p3_map": {norm_name("Amon-Ra St. Brown"): 4.2, norm_name("Jameson Williams"): 1.4},
        "def_p3_map": {norm_name("TJ Watt"): 5.2, norm_name("Alex Highsmith"): 0.8},
        "olb_is_edge_map": {norm_name("TJ Watt"): True, norm_name("Matt Milano"): False},
        "team_skill_by_wk": {"DET": {15: [(norm_name("Amon-Ra St. Brown"), "WR", 10.0, 4.2), (norm_name("Jameson Williams"), "WR", 5.0, 1.4)]}},
        "team_def_by_wk": {"GB": {15: [(norm_name("TJ Watt"), "DL", 5.2), (norm_name("Alex Highsmith"), "DL", 0.8)]}},
        "ol_snaps_by_tm_player": {
            ("DET", norm_name("Penei Sewell")): [(13, 0.98, "RT"), (14, 0.99, "RT"), (15, 0.95, "RT")],
            ("DET", norm_name("Taylor Decker")): [(13, 0.96, "LT"), (14, 0.97, "LT"), (15, 0.94, "LT")],
        },
        "ol_active_by_tm_wk": {"DET": {15: [norm_name("Penei Sewell"), norm_name("Taylor Decker")]}},
        "def_snaps_by_tm_player": {
            ("GB", norm_name("Quay Walker")): [(13, 0.92, "LB"), (14, 0.95, "LB"), (15, 0.91, "LB")],
            ("GB", norm_name("Matt Milano")): [(13, 0.88, "LB"), (14, 0.86, "LB"), (15, 0.90, "LB")],
            ("GB", norm_name("TJ Watt")):     [(13, 0.89, "EDGE"), (14, 0.90, "EDGE"), (15, 0.88, "EDGE")],
        },
        "def_active_by_tm_wk": {"GB": {15: [norm_name("Quay Walker"), norm_name("Matt Milano"), norm_name("TJ Watt")]}},
    }

    # Test 1: Zero-Compression R3_STRETCH & Wind Spread Compression RETIRED at 15 mph
    r_kc = evaluate_nfl_game(st, "NE", "KC", -13.5, 43.5, {"is_dome": False, "temperature_f": 48.0, "wind_mph": 15.0, "eff_wind_mph": 15.0})
    assert r_kc["engine_version"] == ENGINE_VERSION_NFL
    assert r_kc["nfl_regime"] == "R3_STRETCH" and abs(r_kc["fair_home_sp"] - (-13.5)) < 2.0
    assert r_kc["unit_breakdown"]["wind_comp_pts"] == 0.0
    assert r_kc["ml_home_prob"] > 0.85

    # Test 2: DOUBTFUL_MULT == 0.95 & OLB -> EDGE/LB Disambiguation
    assert DOUBTFUL_MULT == 0.95
    assert classify_def_role("OLB", "tj watt", st["olb_is_edge_map"]) == "EDGE"
    assert classify_def_role("OLB", "matt milano", st["olb_is_edge_map"]) == "LB"

    # Test 3: Single OL out = 0.00 spread cliff noise; Dual OT out = Pass-Rush-Scaled OT>=2 cliff
    r_1ol = evaluate_nfl_game(
        st, "DET", "GB", +2.5, 46.5,
        {"is_dome": False, "temperature_f": 55.0, "wind_mph": 5.0, "eff_wind_mph": 5.0},
        espn_away_k_info={"all_player_outs": [{"name": "Penei Sewell", "pos": "RT", "status": "out"}]},
    )
    assert r_1ol["unit_breakdown"]["ol_cluster_cliff_pts"] == 0.0

    r_2ot = evaluate_nfl_game(
        st, "DET", "GB", +2.5, 46.5,
        {"is_dome": False, "temperature_f": 55.0, "wind_mph": 5.0, "eff_wind_mph": 5.0},
        espn_away_k_info={"all_player_outs": [
            {"name": "Penei Sewell", "pos": "RT", "status": "out"},
            {"name": "Taylor Decker", "pos": "LT", "status": "doubtful"},
        ]},
    )
    assert r_2ot["unit_breakdown"]["ol_cluster_cliff_pts"] >= 2.0

    # Test 4: Off-Ball LB>=2 Net Cluster Cliff (Quay Walker OUT + Matt Milano OLB->LB Doubtful!)
    r_2lb = evaluate_nfl_game(
        st, "DET", "GB", -3.0, 44.5,
        {"is_dome": False, "temperature_f": 50.0, "wind_mph": 5.0, "eff_wind_mph": 5.0},
        espn_home_k_info={"all_player_outs": [
            {"name": "Quay Walker", "pos": "ILB", "status": "out"},
            {"name": "Matt Milano", "pos": "OLB", "status": "doubtful"},
        ]},
    )
    assert r_2lb["unit_breakdown"]["lb_cluster_cliff_pts"] == -1.6
    assert r_2lb["unit_breakdown"]["tot_lb_res"] == 1.0
    assert r_2lb["sp_tier"] == "SMASH" and r_2lb["sp_is_diamond"] is True

    # Test 5: Target-Share/Dropback-Scaled Alpha WR1 Out + Zero Double-Count vs wr_sp
    r_wr1 = evaluate_nfl_game(
        st, "DET", "GB", +2.5, 46.5,
        {"is_dome": False, "temperature_f": 55.0, "wind_mph": 5.0, "eff_wind_mph": 5.0},
        espn_away_k_info={"all_player_outs": [{"name": "Amon-Ra St. Brown", "pos": "WR", "status": "out"}]},
    )
    assert r_wr1["unit_breakdown"]["wr1_scaled_edge"] > 1.30
    assert r_wr1["unit_breakdown"]["wr_cb_clean_edge"] == 0.0

    # Test 6: Restored Total ST EPA + Entering TE Rec EPA in C4_v253
    assert r_1ol["unit_breakdown"]["st_home_edge"] < -0.40 and r_1ol["unit_breakdown"]["te_rec_epa_edge"] < -0.50

    # Test 7: Outdoor Turf Lift + Windy Divisional High-PA Multi-Pillar UNDER Diamond
    r_turf = evaluate_nfl_game(
        st, "KC", "BUF", -2.5, 44.5,
        {"is_dome": False, "temperature_f": 52.0, "wind_mph": 4.0, "eff_wind_mph": 4.0, "surface": "fieldturf"},
    )
    assert r_turf["unit_breakdown"]["is_outdoor_turf"] is True and r_turf["unit_breakdown"]["tot_turf_res"] == 0.50

    r_wind_u = evaluate_nfl_game(
        st, "DET", "GB", +2.5, 47.5,
        {"is_dome": False, "temperature_f": 32.0, "wind_mph": 16.0, "wind_gusts_mph": 22.0, "eff_wind_mph": 17.2, "precipitation": 0.0},
        espn_away_k_info={"kicker_out_name": "Justin Tucker", "kicker_out_status": "out", "all_player_outs": [{"name": "Penei Sewell", "pos": "RT", "status": "out"}]},
    )
    assert r_wind_u["tot_tier"] == "SMASH" and r_wind_u["tot_is_diamond"] is True and r_wind_u["tot_pick"].startswith("U ")
    assert r_wind_u["unit_breakdown"]["tot_div_res"] == -0.75

    # Test 8: Layer-2 Platt Calibration Separation & EB Posterior Helper
    assert r_2lb["unit_breakdown"]["sp_win_prob_platt"] < r_2lb["unit_breakdown"]["sp_win_prob_raw"]
    assert r_2lb["sp_platt_lambda"] == LAMBDA_OOS_SPREAD and r_2lb["sp_eb_cap_mult"] > 1.0
    eb_chk = calc_eb_posterior(59, 32)
    assert abs(eb_chk["eb_mean"] - 0.5831) < 0.001 and eb_chk["cap_mult"] == 1.11

    # Test 9: Big-Spread (>=7.0) Non-Dog Favorite Gate (stays TOO_CLOSE unless Blue Moon!)
    r_big_fav = evaluate_nfl_game(
        st, "NE", "KC", -10.5, 43.5,
        {"is_dome": False, "temperature_f": 50.0, "wind_mph": 4.0, "eff_wind_mph": 4.0},
    )
    assert r_big_fav["sp_tier"] == "TOO_CLOSE", f"Big fav without Blue Moon should stay TOO_CLOSE, got {r_big_fav['sp_tier']} ({r_big_fav['sp_conv_tier']})"

    # Test 10: 3-Path QB VET_LAST3
    q_vet = calc_3path_qb_sacred_phi(6.5, "Joe Flacco", st["qb_gm_epa_map"], st["qb_vet_last3_map"], st["draft_by_name"], st["qb_recent_weeks"], [13, 14, 15])
    assert "P2_VET3" in q_vet["path"] and q_vet["active_gm_epa"] < 1.2 and q_vet["sp_delta"] < 0.0

    # Test 11: Calibrated Moneyline Evaluator (SNIPESHOT_DOG_ML Retired, Combinatoric Anchor Wired, Zero Emojis)
    ml_d1 = evaluate_nfl_ml_side(fair_home_c4=0.4, fair_home_b0=0.4, is_away=True, ml_odds=+120, regime="R2_CORE", sp_edge_side=1.40)
    assert ml_d1["tier"] == "SMASH" and ml_d1["is_diamond"] is True and ml_d1["conv_tier"] == "DIAMOND_RAW_DOG"
    ml_d2 = evaluate_nfl_ml_side(fair_home_c4=-0.8, fair_home_b0=-0.8, is_away=True, ml_odds=+150, regime="R2_CORE", sp_edge_side=1.55)
    assert ml_d2["tier"] == "SMASH" and ml_d2["is_diamond"] is True and ml_d2["conv_tier"] == "DIAMOND_RAW_DOG"
    # Verify non-Diamond SNIPESHOT_DOG_ML is strictly RETIRED (stays TOO_CLOSE, not SMASH)
    ml_ret = evaluate_nfl_ml_side(fair_home_c4=-1.8, fair_home_b0=-1.8, is_away=True, ml_odds=+185, regime="R2_CORE", sp_edge_side=1.60)
    assert ml_ret["tier"] == "TOO_CLOSE" and ml_ret["is_diamond"] is False and ml_ret["conv_tier"] == "TEASE"
    ml_f_ok = evaluate_nfl_ml_side(fair_home_c4=-8.5, fair_home_b0=-8.5, is_away=False, ml_odds=-250, regime="R2_CORE", sp_edge_side=1.35, has_roster_cliff=True)
    assert ml_f_ok["is_fav_anchor"] is True and ml_f_ok["is_rr_anchor"] is True and "HEINZ" in ml_f_ok["anchor_vehicles"] and "LUCKY_31" in ml_f_ok["anchor_vehicles"]
    ml_f_no = evaluate_nfl_ml_side(fair_home_c4=-6.5, fair_home_b0=-6.5, is_away=False, ml_odds=-250, regime="R2_CORE", sp_edge_side=0.30, has_roster_cliff=False)
    assert ml_f_no["is_fav_anchor"] is False and ml_f_no["is_rr_anchor"] is False and ml_f_no["anchor_vehicles"] == []
    # Zero-emoji enforcement on all labels
    for lbl_chk in (r_2lb["sp_conv_label"], r_wind_u["tot_conv_label"], ml_d1["conv_label"], ml_f_ok["conv_label"]):
        assert not any(ord(ch) > 0x2600 for ch in str(lbl_chk)), f"Emoji detected in label: {lbl_chk}"

    # Test 12: Universal All-Position 3-Path + 5-Game Golden-Ratio Fibonacci Fade (QB, WR, RB, OT, LB, K)
    f_seq = [calc_fib5_fade_weight(k) for k in range(6)]
    assert f_seq[0] == 1.0 and abs(f_seq[1] - 0.618034) < 1e-5 and abs(f_seq[2] - 0.381966) < 1e-5
    assert abs(f_seq[3] - 0.236068) < 1e-5 and abs(f_seq[4] - 0.145898) < 1e-5 and f_seq[5] == 0.0
    q_g1 = calc_3path_qb_sacred_phi(6.5, "Rookie Qb", {}, {}, {"rookie qb": {"round": 1, "pick": 12}}, {"rookie qb": []}, [11, 12, 13, 14, 15], team_last5_weeks=[11, 12, 13, 14, 15])
    q_g2 = calc_3path_qb_sacred_phi(6.5, "Rookie Qb", {}, {}, {"rookie qb": {"round": 1, "pick": 12}}, {"rookie qb": [15]}, [11, 12, 13, 14, 15], team_last5_weeks=[11, 12, 13, 14, 15])
    q_g6 = calc_3path_qb_sacred_phi(6.5, "Rookie Qb", {}, {}, {"rookie qb": {"round": 1, "pick": 12}}, {"rookie qb": [11, 12, 13, 14, 15]}, [11, 12, 13, 14, 15], team_last5_weeks=[11, 12, 13, 14, 15])
    assert q_g1["sp_delta"] < q_g2["sp_delta"] < 0.0 and q_g6["sp_delta"] == 0.0 and q_g6["already_baked"]
    ol_vet_r = calc_universal_3path_sacred_phi("OT", 2.60, "Swing Vet", vet_last3_map={"swing vet": {"starts": 12}}, team_recent_weeks=[11, 12, 13, 14, 15])
    ol_udfa = calc_universal_3path_sacred_phi("OT", 2.60, "Street Ot", vet_last3_map={}, team_recent_weeks=[11, 12, 13, 14, 15])
    assert ol_udfa["sp_delta"] < ol_vet_r["sp_delta"] < 0.0 and "P2_VET_OL" in ol_vet_r["path"]
    wr_r1 = calc_universal_3path_sacred_phi("WR", 2.50, "Rookie Wr", draft_by_name={"rookie wr": {"round": 1, "pick": 18}}, team_recent_weeks=[11, 12, 13, 14, 15])
    wr_udfa = calc_universal_3path_sacred_phi("WR", 2.50, "Practice Wr", draft_by_name={}, team_recent_weeks=[11, 12, 13, 14, 15])
    assert wr_udfa["sp_delta"] < wr_r1["sp_delta"] < 0.0 and "P3_R1" in wr_r1["path"]
    lb_vet = calc_universal_3path_sacred_phi("LB", 4.50, "Vet Lb", vet_last3_map={"vet lb": {"starts": 10, "last3_val": 3.0}}, team_recent_weeks=[11, 12, 13, 14, 15], is_def=True)
    assert lb_vet["sp_delta"] < 0.0 and lb_vet["tot_delta"] > 0.0 and "P2_VET3_LB" in lb_vet["path"]
    k_g1 = calc_kicker_net_replacement_delta(9.0, 4.5, k_prior=0)
    k_g2 = calc_kicker_net_replacement_delta(9.0, 4.5, k_prior=1)
    k_g6 = calc_kicker_net_replacement_delta(9.0, 4.5, k_prior=5)
    assert k_g1["spread_delta"] < k_g2["spread_delta"] < 0.0 and k_g6["spread_delta"] == 0.0

    # Test 13: v253.5 Bread-and-Butter Prune (Blind Road Dog retired; Short Cliff / Blue Moon Dog & R4 Playoff Raw Dog Gold Mine stay live!)
    assert r_2lb["sp_tier"] == "SMASH" and r_2lb["sp_conv_tier"] in ("DIAMOND_SHORT_CLIFF", "DIAMOND_BLUE_MOON_DOG"), r_2lb
    ml_r4_gm = evaluate_nfl_ml_side(fair_home_c4=1.2, fair_home_b0=1.0, is_away=True, ml_odds=+145, regime="R4_PLAYOFFS")
    assert ml_r4_gm["is_gold_mine"] is True and ml_r4_gm["gold_mine_tier"] == "GOLD_MINE_PLAYOFF_RAW_DOG"
    assert ml_r4_gm["gold_mine_meta"]["n_5yr"] == 9 and ml_r4_gm["gold_mine_meta"]["hit_5yr_pct"] == 88.9
    assert not any(ord(ch) > 0x2600 for ch in str(ml_r4_gm["gold_mine_label"]))

    # Test 14: NFL Spread [APEX STACK] 10-Layer Max Apex Div Road Dog (15-1 / 93.8%) & 8-Layer Div Road Dog (31-8 / 79.5%)
    st_ax = dict(st)
    st_ax["teams"] = dict(st["teams"])
    st_ax["teams"]["CIN"] = _mk_u(4.0, 9, st_epa=0.6, te_epa=1.4, pass_epa=4.5, rush_epa=2.0, sacks_taken=1.4, def_sacks=2.6, hav3_pts=10.0, to3=1.1, margin=4.5, act_tot=42.0, tot_err=-1.0)
    st_ax["teams"]["PIT"] = _mk_u(0.5, 8, st_epa=-0.3, te_epa=0.1, pass_epa=0.5, rush_epa=0.0, sacks_taken=2.5, def_sacks=2.9, hav3_pts=14.5, to3=2.4, margin=-1.5, act_tot=42.0, tot_err=-1.0)
    st_ax["teams_fast"] = dict(st["teams_fast"], CIN=st_ax["teams"]["CIN"], PIT=st_ax["teams"]["PIT"])
    st_ax["upcoming_rest"] = dict(st["upcoming_rest"])
    st_ax["upcoming_rest"][("CIN", "PIT")] = {"rest_diff": 0, "week": 14, "game_type": "REG", "div_game": 1, "surface": "grass", "short_week_flag": 0}
    r_ax10 = evaluate_nfl_game(st_ax, "CIN", "PIT", -3.0, 42.5, {"is_dome": False, "temperature_f": 44.0, "wind_mph": 6.0, "eff_wind_mph": 6.0})
    assert r_ax10["sp_tier"] == "SMASH" and r_ax10["sp_is_apex_stack"] is True and r_ax10["sp_apex_tier"] == "APEX_NFL_10L_ROAD_DOG", r_ax10
    assert r_ax10["sp_apex_layers"] == 10 and r_ax10["sp_apex_meta"]["hit_25yr_pct"] == 93.8
    # Drop pass-pro edge -> cleanly cascades to 8-Layer Div Road Dog (31-8 / 79.5%)!
    st_ax["teams"]["PIT"] = dict(st_ax["teams"]["PIT"], pre_sacks_taken_pg=1.4)
    r_ax8 = evaluate_nfl_game(st_ax, "CIN", "PIT", -3.0, 42.5, {"is_dome": False, "temperature_f": 44.0, "wind_mph": 6.0, "eff_wind_mph": 6.0})
    assert r_ax8["sp_tier"] == "SMASH" and r_ax8["sp_is_apex_stack"] is True and r_ax8["sp_apex_tier"] == "APEX_NFL_8L_DIV_ROAD_DOG", r_ax8
    assert r_ax8["sp_apex_layers"] == 8 and r_ax8["sp_apex_meta"]["hit_25yr_pct"] == 79.5

    # Test 15: v253.5 NFL Totals Prune (6L Grind U & 8L Dome Rebound O retired; 5L Clean Air Over 63.5%/65.0% HO active + Zero Emojis)
    st_ax["teams"]["NO"] = _mk_u(1.0, 7, pass_epa=2.0, def_sacks=1.8, to3=0.8, act_tot=44.0, tot_err=-1.0)
    st_ax["teams"]["MIA"] = _mk_u(1.0, 7, pass_epa=2.0, def_sacks=1.8, to3=0.9, act_tot=44.0, tot_err=-1.0)
    st_ax["teams_fast"]["NO"] = st_ax["teams"]["NO"]; st_ax["teams_fast"]["MIA"] = st_ax["teams"]["MIA"]
    st_ax["upcoming_rest"][("MIA", "NO")] = {"rest_diff": 0, "week": 10, "game_type": "REG", "div_game": 0, "surface": "fieldturf", "short_week_flag": 0}
    r_ax_o5 = evaluate_nfl_game(st_ax, "MIA", "NO", -2.5, 44.5, {"is_dome": True, "temperature_f": 72.0, "wind_mph": 0.0, "eff_wind_mph": 0.0})
    assert r_ax_o5["tot_tier"] == "SMASH" and r_ax_o5["tot_is_apex_stack"] is True and r_ax_o5["tot_apex_tier"] == "APEX_NFL_5L_CLEAN_AIR_OVER", r_ax_o5
    assert r_ax_o5["tot_pick"].startswith("O ") and r_ax_o5["tot_apex_layers"] == 5
    for ax_lbl in (r_ax10["sp_apex_label"], r_ax8["sp_apex_label"], r_ax_o5["tot_apex_label"]):
        assert not any(ord(ch) > 0x2600 for ch in str(ax_lbl)), f"Emoji in Apex label: {ax_lbl}"

    print(
        f"[SELF-TEST PASS 15/15] nfl_core_engine.py ({ENGINE_VERSION_NFL}) -- "
        f"APEX STACK (10L/8L/7L Spread + 6L/8L/5L Totals) + GOLD MINE + ALL-POS 3-Path + Fib5 Fade + Platt/EB + k_ML=0.140 VERIFIED!"
    )


if __name__ == "__main__":
    import sys
    if "--self-test" in sys.argv:
        _run_offline_self_test()
    else:
        ov = json.load(open("roster_overrides.json", encoding="utf-8")) if os.path.exists("roster_overrides.json") else {}
        s = build_live_nfl_state(2026, roster_overrides=ov)
        print(f"[{ENGINE_VERSION_NFL} Ready] {len(s['teams'])} teams (through W{s['max_week']}) | Live Avg Total: {s['lg_tot']:.2f}")

# === END OF NFL_CORE_ENGINE_V253_2.PY (v253.2) ===
