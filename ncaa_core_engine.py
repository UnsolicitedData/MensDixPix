#!/usr/bin/env python3
"""
DIXPIX NCAA FBS ISOLATED QUANTITATIVE CORE ENGINE (v1.0 -- 23-YR REAL-LINE VERIFIED + ALL-POS 3-PATH FIB5 + TIGHTENED BADGES)
=============================================================================================================================
100% isolated from NFL (nfl_core_engine_v253_2.py untouched) & Men's CBB (ncaab_core_engine.py untouched).
Locked 1:1 to the 23-Season Zero-Leakage Real-Line Walk-Forward Audit (17,795 Real Spreads | 16,086 Steam | 2004-2026):

  1. LAYER 1 -- PURE SPORT PHYSICS CORE (C4: 100% Zero Vegas Odds/Vig; -0.425 pts MAE lift vs frozen v250):
       - Spread Core (C4 Pure Physics):
           * 55% 15-Pass Margin Ridge (0.91 decay, +/-35 cap) + 45% Opponent-Adjusted EPA/play Ridge (adv_team_gamelog).
           * Trench Core (Top 23-Yr Era-Invariant Signals): Stuff Rate (t=+7.00, Post-NIL t=+3.87) +
             Line Yards/Carry (t=+6.54, Post-NIL t=+3.13) + Rush EPA/play (t=+4.17).
           * Special Teams EPA (100% Era-Invariant: Pre-NIL +0.0331 vs Post-NIL +0.0339, t=+3.90).
           * Dynamic Talent Composite Prior (t=+7.07) + NIL/Portal-Damped (0.35x) Returning Production Prior.
           * Symmetric Neutral M11 10-Zone Elevation + M7 Barometric/Wind/Storm Physics.
           * RETIRED (Killed): M12 Turnover spread chase (inverted Post-NIL t=-2.20), M13 Spoiler (40.94% Raw Dog trap),
             and noisy QB-Havoc spread overlay (degraded MAE by +0.046 pts).
       - Universal All-Position 3-Path + 5-Game Golden-Ratio Fibonacci Backup Fade (STRICTLY Verified Pre-Game Wires):
           * Applies ONLY to verified pre-game wires (ESPN Injury Wire + 4-Tier Auto Bowl Portal Wire + roster_overrides.json).
           * Path 1 (ACTIVE_FIB5): Smooth fade [1.000, 0.618, 0.382, 0.236, 0.146, 0.000] across backup Games 1-5 (0.00 Game 6+).
           * Path 2 (VET_LAST3): Prior 3-season / Portal starts shrunk 50/50 toward replacement floor.
           * Path 3 (PEDIGREE_FLOOR): Unproven 0-start replacement scaled by team Blue-Chip Recruiting Composite Tier.
           * Uncapped NCAA Kicker P3 Net-Replacement (k_fib = 0.239084, 5-game Fib fade, 1.15x cold/wind total amp).
       - Totals Core (T1 Clean v250):
           * Retires Dome Under trap (+1.40 dome floor) & trims over-taxed Service Academy penalty (-5.5 both / -1.5 one).

  2. LAYER 2 -- MARKET-RESIDUAL CALIBRATION (C8), PLATT/EB CAPS & NFL-GRADE TIGHTENED BADGE WATERFALL:
       - Quarantines: DIVERGENCE (C4 > 6.0 Top-25 / > 8.5 Unranked, or C8 > 6.5), BLOWOUT_CAP (> 21.5),
                      NY6_CFP_GUARD (quarantines NY6/CFP spreads: 40.86% / -21.99% ROI historical trap),
                      NON_CFP_BOWL_DOG_GUARD (portal/HC/QB1 blowout cliff).
       - Spread Badges (Zero Box-Score Leakage, Pre-NIL & Post-NIL Invariant):
           * [DIAMOND] BLUE MOON DOG   : Underdog & C8 >= 1.50 (or >= 1.25 + Trench/ST >= +1.0) [54.3% Full / 55.1% Post-NIL]
           * [DIAMOND] STRETCH CORE    : W12-15 / Conf Champ & Pure-L1 C4 >= 3.50 & C4/C8 agree [55.31% Full: 55.30% Pre / 55.32% Post]
           * [DIAMOND] ELITE RESIDUAL  : C8 >= 2.25 (Dog, or Fav w/ Trench/ST >= +1.0 outside W5-11 3.5..7 trap) [54.4% Post-NIL]
           * [SNIPESHOT] DOG SMASH     : Underdog & C8 >= 1.00 [54.30% Full / 55.06% Post-NIL / 67.7% +3.5 Alt]
           * [SNIPESHOT] FAV CONFLUENCE: Favorite strictly requires C8 >= 2.00 AND C4 >= 2.50 AND Trench/ST >= +1.0
       - Totals Block-3 Triggers (Clean Non-Conflicting; Excl-55.5 Verified):
           * [DIAMOND] EARLY W1-4      : W1-4 & |T1 gap| >= 2.50 [60.09% / +14.71% ROI / 72.5% +4.0 Safe]
           * [DIAMOND] WIDE GAP        : |T1 gap| >= 4.50 [55.12% / +5.24% ROI excl 55.5]
           * [DIAMOND] GALE/STORM UNDER: Outdoor eff_wind >= 18 mph or heavy storm
           * [SNIPESHOT] WIND UNDER    : Outdoor eff_wind >= 15 mph
           * [SNIPESHOT] OVER GAP3     : Dry Over >= +3.00 [54.07% / +3.22% ROI excl 55.5]
           * [SNIPESHOT] ALT Z7+ UNDER : Zone 7+ Altitude & Under >= 2.00 [53.95% / +2.99% ROI excl 55.5]
           * [SNIPESHOT] HIGH-TOT UNDER: Vegas >= 60.0 & Under >= 2.00 [53.12% / +1.42% ROI]
       - Moneyline Evaluator (evaluate_ncaa_ml_side):
           * [DIAMOND] SHORT RAW DOG ML: Dog <= +3.5 (<= +185), C8 flips fav, C8_edge >= 1.25 [58.39% SU / 60.0% Post-NIL / ~+24.8% ROI]
           * [DIAMOND] RANKED DOG ML   : DOG_TOP25_ONLY <= +200, C8_edge >= 0.75 [~+12.7% Post-NIL est ROI]
           * [ANCHOR] FAV PARLAY ANCHOR: Fav -350..-181 & (EV >= +2.5% OR (C8_edge >= 1.50 & Trench aligned)), non-NY6.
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
from datetime import datetime, timezone
import requests

try:
    import pyarrow.parquet as pq
    HAS_PYARROW = True
except Exception:
    pq = None
    HAS_PYARROW = False

try:
    import v250_core_engine as _v250_shared
except Exception:
    _v250_shared = None

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixNcaaEngine/1.0",
    "Accept": "application/json",
}

# ==============================================================================
# 1. UNIVERSAL SACRED GEOMETRY & LOCKED NCAA v1.0 CONSTANTS
# ==============================================================================
ENGINE_VERSION_NCAA = "v1.3.1_ncaa_l4form_pace_comp_fibpi_optout_z7guard"

PHI = 1.618033988749895
PI = 3.141592653589793
KAPPA_PHI_PI = PHI / PI                                       # 0.51503621
K_INJ_OPT_B = 1.0 / (PHI * PI)                                # 0.196726
K_INJ_MKT = (PHI / PI) ** 2                                   # 0.265262
K_FIB = K_INJ_OPT_B + (1.0 / PHI) * (K_INJ_MKT - K_INJ_OPT_B) # 0.23908402
RUST_MULT = 1.0 / PHI                                         # 0.61803399
DOUBTFUL_MULT = 0.61803399                                    # NCAA Doubtful (higher play-through variance than NFL)

K_NFL = PHI / (4.0 * PI)                                      # 0.12875903
K_NCAA_SP = round(K_NFL / PHI, 6)                             # 0.079577
K_NCAA_TOT = round(K_NFL * 0.786, 6)                          # 0.101205
K_NCAA_ML = 0.105                                             # Empirical CFB Spread-to-ML slope

NCAA_HFA_BASE = 2.60
SMASH_EV_CUTOFF = 10.0
PASS_EV_CUTOFF = -19.0
BLOWOUT_SMASH_CAP = 21.5
DIV_CAP_TOP25_SP = 6.0
DIV_CAP_UNRANKED_SP = 8.5
DIV_CAP_C8_SP = 6.5
DIV_CAP_TOTAL = 7.5

# Layer-2 Platt & Empirical Bayes Constants
LAMBDA_OOS_NCAA_SP = 0.54
LAMBDA_OOS_NCAA_TOT = 0.56
EB_PRIOR_MEAN_110 = 110.0 / 210.0
EB_PRIOR_N = 100.0

# Universal 5-Game Golden-Ratio Fibonacci Backup Fade (shared 1:1 with NFL v253.2)
FIB5_FADE_WEIGHTS = (1.000000, 0.618034, 0.381966, 0.236068, 0.145898, 0.000000)

# Locked 23-Yr / Post-NIL Zero-Leakage LCD Badge Empirical Bayes Profiles (17,795 Clean Spreads)
GOLD_MINE_META_NCAA = {
    "GOLD_MINE_CONF_CHAMP": {
        "hit_5yr_pct": 80.0,
        "record_5yr": "8-2-1BB (All CC SMASH) | 4-0 (CC SMASH Favs)",
        "eb_pct": 54.89,
        "n_5yr": 10,
        "roi_full_pct": 52.73,
        "sample_note": "Ultra-rare (n=10, ~2/yr); 80.0% straight (+52.7% ROI, +5.27u), EB-shrunk 54.9% -- do not over-size",
        "rule": "CONF_CHAMP regime (neutral-site converged L1 Ridge) + |Fair Spread - Vegas| >= 3.50 (zero alt lines)",
    },
}

APEX_STACK_META_NCAA = {
    "APEX_NCAA_CONF_CHAMP": {
        "layers": 4,
        "hit_25yr_pct": 80.0,
        "record_25yr": "8-2-1BB (All CC SMASH | Favs 4-0 | 90.0% +6 Alt)",
        "eb_pct": 54.89,
        "n_full": 10,
        "roi_full_pct": 52.73,
        "alt_pct": 90.0,
        "sample_note": "4-Layer Neutral Converged Conf Champ (n=10): 80.0% Straight (+52.7% ROI) / 90.0% +6 Alt; EB 54.9%",
        "rule": "CONF_CHAMP Neutral Regime + Converged L1 C4 Ridge + |C4 - Vegas| >= 3.50 + Non-Divergent / <=21.5 Cap",
    },
    "APEX_NCAA_TRENCH_HOT_DOG": {
        "layers": 6,
        "hit_25yr_pct": 70.97,
        "record_25yr": "Post-NIL 71.0% | Full 70.4% Short Hot Dog | 79.2%+ +6 Alt",
        "eb_pct": 64.48,
        "n_full": 62,
        "roi_full_pct": 35.48,
        "alt_pct": 79.2,
        "sample_note": "6-Layer Dual-Core Short Trench Hot Dog (Pre- & Post-NIL invariant): 70.4%-71.0% Straight / 79.2% +6 Alt; EB 64.5%",
        "rule": "Underdog <=+7.0 + Dual-Core Agree (C4 >=4.0 & C8 >=1.5) + Def Stuff >+0.02 + Off Line Yds >+0.25 + Streak Diff >=+2 + Non-NY6",
    },
}

NCAA_EB_PROFILES = {
    "APEX_NCAA_CONF_CHAMP":     {"eb_mean": 0.5489, "raw_pct": 80.00, "post_pct": 80.00, "alt6_pct": 90.0, "cap_mult": 1.05},
    "APEX_NCAA_TRENCH_HOT_DOG": {"eb_mean": 0.6448, "raw_pct": 70.40, "post_pct": 70.97, "alt6_pct": 79.2, "cap_mult": 1.15},
    "GOLD_MINE_CONF_CHAMP":     {"eb_mean": 0.5489, "raw_pct": 80.00, "post_pct": 80.00, "alt6_pct": 90.0, "cap_mult": 1.05},
    "DIAMOND_HOT_DOG":          {"eb_mean": 0.6448, "raw_pct": 69.35, "post_pct": 70.97, "alt6_pct": 79.2, "cap_mult": 1.15},
    "DIAMOND_EARLY_BIG_DOG":    {"eb_mean": 0.6352, "raw_pct": 69.23, "post_pct": 66.67, "alt6_pct": 77.1, "cap_mult": 1.12},
    "DIAMOND_UNRK_ROAD_DOG":    {"eb_mean": 0.6110, "raw_pct": 63.48, "post_pct": 60.33, "alt6_pct": 75.2, "cap_mult": 1.08},
    "DIAMOND_CORE_SHORT_DOG":   {"eb_mean": 0.6047, "raw_pct": 64.71, "post_pct": 70.73, "alt6_pct": 76.1, "cap_mult": 1.08},
    "DIAMOND_TRENCH_SHORT_DOG": {"eb_mean": 0.6019, "raw_pct": 63.49, "post_pct": 64.06, "alt6_pct": 76.0, "cap_mult": 1.06},
    "SNIPESHOT_TRENCH_DOG":     {"eb_mean": 0.6015, "raw_pct": 61.36, "post_pct": 63.95, "alt6_pct": 75.6, "cap_mult": 1.04},
    "SNIPESHOT_4PILLAR_DOG":    {"eb_mean": 0.6003, "raw_pct": 62.40, "post_pct": 62.50, "alt6_pct": 74.0, "cap_mult": 1.04},
    "SNIPESHOT_UNRK_SHORT_DOG": {"eb_mean": 0.5982, "raw_pct": 61.21, "post_pct": 59.65, "alt6_pct": 77.8, "cap_mult": 1.02},
    "TOTALS_DIAMOND_EARLY":     {"eb_mean": 0.5777, "raw_pct": 60.09, "post_pct": 60.00, "alt6_pct": 72.5, "cap_mult": 1.10},
    "TOTALS_DIAMOND_WIDE":      {"eb_mean": 0.5471, "raw_pct": 55.12, "post_pct": 55.12, "alt6_pct": 65.7, "cap_mult": 1.04},
    "TOTALS_SMASH":             {"eb_mean": 0.5381, "raw_pct": 54.07, "post_pct": 54.07, "alt6_pct": 64.4, "cap_mult": 0.98},
    "FULL_BOARD":               {"eb_mean": 0.5238, "raw_pct": 52.38, "post_pct": 52.38, "alt6_pct": 65.0, "cap_mult": 0.85},
}

NCAA_KICKER_STARTER_BASE_P3 = 7.20
NCAA_KICKER_REPL_BASE_P3 = 4.20

NCAA_POS_REPL_FLOOR = {
    "QB": 32.0,    # 1-100 scale unproven backup floor (P4 blue-chip raises via Path 3)
    "WR": 2.0,     # Rolling 3-gm receiving pts/impact proxy
    "RB": 2.0,
    "TE": 1.2,
    "OL": 0.40,    # Swing OL replacement floor (vs 2.20 starter)
    "DEF": 1.00,   # Replacement havoc/gm
    "K":  4.20,
}

SERVICE_ACADEMY_CODES = {"ARMY", "NAVY", "AFA"}
ELITE_FCS_KEYWORDS = ("south dakota state", "montana state", "montana grizzlies", "south dakota coyotes", "villanova", "idaho vandals", "uc davis", "tarleton", "mercer")

ESPN_CODE_MAP = {
    "TA&M": "TAMU", "MIZ": "MIZZ", "SC": "SCAR", "KU": "KAN",
    "M-OH": "MIOH", "UL": "ULL", "BOIS": "BSU", "BUFF": "UB",
    "UCONN": "CONN", "UMASS": "MASS", "TLS": "TLSA", "OKLA": "OU",
    "BAMA": "ALA", "SFLA": "USF", "SMISS": "USM", "LATECH": "LT",
    "SACST": "SAC", "CSUS": "SAC", "IU": "IND", "NCSU": "NCST",
    "NU": "NW", "DELA": "DEL", "UD": "DEL", "JAXST": "JVST",
    "JSU": "JVST", "WISC": "WIS", "K-STATE": "KSU", "MOSTATE": "MOST",
    "MTS": "MTSU", "MT": "MTSU", "APPST": "APP", "COAST": "CCU",
}

HIGH_ALT_VENUES_M = {
    "WYO": 2200, "AFA": 2026, "COLO": 1634, "UNM": 1554, "CSU": 1525,
    "USU": 1435, "UTAH": 1420, "BYU": 1417, "NEV": 1405, "NMSU": 1190,
    "UTEP": 1189, "APP": 1016, "TTU": 976, "BSU": 823, "WSU": 775,
    "ARIZ": 738, "VT": 627, "UNLV": 610, "ASU": 355, "PSU": 354,
}

DOME_VENUE_KEYWORDS = (
    "dome", "superdome", "alamodome", "jma wireless", "carrier dome",
    "allegiant stadium", "at&t stadium", "cowboys stadium", "mercedes-benz stadium",
    "lucas oil stadium", "ford field", "state farm stadium", "university of phoenix stadium",
    "nrg stadium", "reliant stadium", "sofi stadium", "chase field", "georgia dome",
)

NY6_CFP_KEYWORDS = (
    "cfp", "college football playoff", "national championship",
    "rose bowl", "sugar bowl", "orange bowl", "fiesta bowl", "cotton bowl", "peach bowl",
    "semifinal", "quarterfinal", "first round",
)

# Locked C8 Zero-Leakage OOS Residual Coefficients (23-Yr Verified, Portal-Damped Returning Production 0.35x)
# Inputs are expressed in natural physical point/rate units -> output = Layer-2 market-residual edge favoring HOME
C8_RESIDUAL_WEIGHTS = {
    "c4_pure_edge_home":       0.265,   # Pure Layer-1 C4 divergence vs Vegas (largest driver; z-scaled +2.10)
    "talent_diff_home":        0.0052,  # Recruiting composite diff (~250 std -> +1.30 pts)
    "returning_all_diff_home": 0.65,    # Portal-damped 0.35x vs Pre-NIL (+1.85 -> +0.65)
    "pre_stuff_diff_home":     6.20,    # Trench Stuff Rate diff (t=+7.00, Post-NIL t=+3.87)
    "pre_line_yds_diff_home":  0.62,    # Trench Line Yards/Carry diff (t=+6.54, Post-NIL t=+3.13)
    "pre_st_epa_diff_home":    0.24,    # Special Teams EPA/gm diff (t=+3.90, 100% era-invariant)
    "pre_qb_qbr_diff_home":    0.032,   # Entering QB adjQBR/100 diff (+0.60 z-weight)
    "pre_recent_surge_diff":   0.045,   # L3 vs season margin surge
    "elev_psi":               -0.22,    # M11 Altitude residual
    "rest_diff_home":          0.035,   # Bye/rest residual
    "is_conf_game":           -0.38,    # Conference game home-bias compression
    "neutral_site":            0.22,
}


# ==============================================================================
# 2. CORE UTILITIES, UNIVERSAL 3-PATH + 5-GAME FIB FADE & WEATHER/ELEVATION
# ==============================================================================
def map_code(raw):
    c = str(raw or "").strip().upper()
    return ESPN_CODE_MAP.get(c, c)


def norm_name(name):
    return re.sub(r"[^a-z0-9]", "", str(name or "").lower())


def norm_name_spaced(name):
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", str(name or "").lower().replace("é", "e").replace("'", "").replace("’", "").replace(".", "").replace("-", " "))).strip()


def clamp(v, lo, hi):
    return max(lo, min(hi, float(v)))


def fval(row, *keys, default=None):
    for k in keys:
        v = row.get(k)
        if v not in (None, "", "NA", "NaN", "None", "null", "nan"):
            try:
                x = float(v)
                if not math.isnan(x) and not math.isinf(x):
                    return x
            except (ValueError, TypeError):
                pass
    return default


def win_prob(gap, k, platt_lambda=1.0):
    z = clamp(-float(k) * float(platt_lambda) * float(gap), -35.0, 35.0)
    return clamp(1.0 / (1.0 + math.exp(z)), 0.005, 0.995)


def ml_win_prob(team_fair_margin):
    """Empirical CFB spread-to-ML conversion (k_ML = 0.105)."""
    return win_prob(team_fair_margin, K_NCAA_ML, platt_lambda=1.0)


def ev_pct(prob, odds=-110):
    o = float(odds or -110)
    dec = (o / 100.0) + 1.0 if o > 0 else (100.0 / max(1.0, abs(o))) + 1.0
    return round(((float(prob) * (dec - 1.0)) - (1.0 - float(prob))) * 100.0, 2)


def rating_to_100(pts, scale=22.0):
    return round(clamp(50.0 + 48.0 * math.tanh(float(pts) / float(scale)), 1.0, 99.9), 1)


def calc_fib5_fade_weight(k_prior):
    """
    Universal 5-Game Golden-Ratio Fibonacci Backup Fade (1:1 Shared Across NFL & NCAAF):
      k=0 (Game 1): 1.000 | k=1 (Game 2): 0.618 | k=2 (Game 3): 0.382
      k=3 (Game 4): 0.236 | k=4 (Game 5): 0.146 | k>=5 (Game 6+): 0.000 (100% baked)
    """
    k = max(0, int(k_prior or 0))
    return FIB5_FADE_WEIGHTS[k] if k < len(FIB5_FADE_WEIGHTS) else 0.0


# v1.3.1 Tiered Fibonacci-of-Pi Per-Starter Injury / Opt-Out Ladder (Signed Offense vs. Defense)
# Base unit per starter tier: T1 = phi/pi (0.5150), T2 = 1/pi (0.3183), T3 = 1/(phi*pi) (0.1967)
# Additional starters on the same unit taper cleanly by golden-ratio decay phi^(-k) [1.000, 0.618, 0.382, 0.236, 0.146...]
NCAA_OPT_TIER_FIB_PI = {
    1: PHI / PI,           # 0.515036 (Tier 1: OL/OT/OG/C, WR, RB, EDGE/DE)
    2: 1.0 / PI,           # 0.318310 (Tier 2: TE, CB, DL/DT, LB)
    3: 1.0 / (PHI * PI),   # 0.196726 (Tier 3: S, DB, generic starter)
}
NCAA_OFF_POS_TIER = {"OL": 1, "OT": 1, "OG": 1, "C": 1, "WR": 1, "RB": 1, "TE": 2}
NCAA_DEF_POS_TIER = {"EDGE": 1, "DE": 1, "DL": 2, "DT": 2, "LB": 2, "CB": 2, "S": 3, "DB": 3}


def calc_tiered_fib_pi_starter_sum(n_starters, tier_weights=None, fade_mult=1.0):
    """Sums tiered Fib-of-Pi impact across n injured/opted-out starters: sum_{k=0}^{n-1} base_k * phi^(-k)."""
    n = max(0, int(n_starters or 0))
    if n == 0 or float(fade_mult or 0.0) <= 0.0:
        return 0.0
    ws = sorted((tier_weights or [NCAA_OPT_TIER_FIB_PI[2]] * n), reverse=True)
    if len(ws) < n:
        avg_w = sum(ws) / len(ws)
        ws = ws + [avg_w] * (n - len(ws))
    ws = ws[:n]
    raw_sum = sum(ws[k] * (PHI ** (-k)) for k in range(n))
    return round(raw_sum * float(fade_mult), 2)


def calc_ncaa_optout_fib_pi_total(ov_dict, fallback_optout_pts=0.0, fade_mult=1.0):
    """
    Signed Tiered Fibonacci-of-Pi Totals Impact for injured / opted-out non-QB starters:
      - Explicit manual total_delta_pts always wins Priority 1.
      - Offensive starters out (WR/RB/TE/OL) push Total DOWN (-).
      - Defensive starters out (EDGE/DE/DL/DT/LB/CB/S/DB) push Total UP (+).
      - Each additional starter tapers by phi^(-k), converging naturally without zeroing out or blowing up.
    """
    if not isinstance(ov_dict, dict):
        return 0.0
    if ov_dict.get("total_delta_pts") is not None:
        return round(float(ov_dict["total_delta_pts"]) * float(fade_mult), 2)
    n_out = int(ov_dict.get("non_qb_optout_count", 0) or 0)
    note = str(ov_dict.get("note") or "")
    pos_tokens = []
    for grp in re.findall(r"\(([A-Z0-9/,\s]+)\)", note.upper()):
        for tok in re.split(r"[/,\s]+", grp.strip()):
            if tok in NCAA_OFF_POS_TIER or tok in NCAA_DEF_POS_TIER:
                pos_tokens.append(tok)
    if n_out <= 0:
        m_cnt = re.search(r"\b(\d+)\s+opt[- ]?out", note.lower())
        if m_cnt:
            n_out = int(m_cnt.group(1))
        elif abs(float(fallback_optout_pts or 0.0)) >= 0.1:
            n_out = max(1, int(round(abs(float(fallback_optout_pts)) / 0.75)))
    if n_out <= 0:
        return 0.0

    off_toks = [t for t in pos_tokens if t in NCAA_OFF_POS_TIER]
    def_toks = [t for t in pos_tokens if t in NCAA_DEF_POS_TIER]
    if off_toks or def_toks:
        tot_t = len(off_toks) + len(def_toks)
        n_off = int(round(n_out * (len(off_toks) / tot_t)))
        n_def = max(0, n_out - n_off)
        if off_toks and n_off == 0:
            n_off, n_def = 1, max(0, n_out - 1)
        if def_toks and n_def == 0:
            n_def, n_off = 1, max(0, n_out - 1)
        off_ws = [NCAA_OPT_TIER_FIB_PI[NCAA_OFF_POS_TIER[off_toks[i % len(off_toks)]]] for i in range(n_off)]
        def_ws = [NCAA_OPT_TIER_FIB_PI[NCAA_DEF_POS_TIER[def_toks[i % len(def_toks)]]] for i in range(n_def)]
        off_drag = -calc_tiered_fib_pi_starter_sum(n_off, off_ws, fade_mult=fade_mult)
        def_lift = +calc_tiered_fib_pi_starter_sum(n_def, def_ws, fade_mult=fade_mult)
        return round(clamp(off_drag + def_lift, -3.5, 3.5), 2)
    # Untagged generic opt-outs: gentle damped Tier-3 Fib-of-Pi net drag (never blunt 0.30 * optout_pts)
    return round(-calc_tiered_fib_pi_starter_sum(n_out, [NCAA_OPT_TIER_FIB_PI[3]] * n_out, fade_mult=0.50 * float(fade_mult)), 2)


def calc_universal_ncaa_3path_sacred_phi(pos_group, baseline_val, active_player_name,
                                         cur_val_map=None, vet_last3_map=None,
                                         blue_chip_ratio=0.25, k_prior=0, m_missed=None,
                                         is_return=False, status_mult=1.0,
                                         sp_clamp=(-6.5, 2.5), is_def=False):
    """
    UNIVERSAL NCAA ALL-POSITION 3-PATH + 5-GAME FIBONACCI FADE (Strictly Verified Pre-Game Wires Only):
      - Path 1 (ACTIVE_FIB5)   : Smooth 5-game Golden-Ratio fade [1.000, 0.618, 0.382, 0.236, 0.146, 0.000].
      - Path 2 (VET_PORTAL_L3) : Transfer/veteran backup with prior FBS starts -> 50/50 shrunk toward floor.
      - Path 3 (BLUE_CHIP_FLR) : Unproven freshman/0-start backup -> scaled by team Blue-Chip Recruiting Ratio
                                 (e.g. Georgia/Alabama 0.75 BCR backup QB loses ~1.8 pts less than G5 0.05 BCR backup!).
    """
    pg = str(pos_group or "QB").upper()
    ak = norm_name(active_player_name)
    bcr = clamp(float(blue_chip_ratio or 0.25), 0.0, 0.90)
    flr_base = float(NCAA_POS_REPL_FLOOR.get(pg, 1.0))

    if is_return:
        fade_m = 1.0 - calc_fib5_fade_weight(max(1, int(m_missed if m_missed is not None else 3)))
    else:
        fade_m = calc_fib5_fade_weight(k_prior)
    if fade_m <= 0.0:
        return {"sp_delta": 0.0, "tot_delta": 0.0, "active_val": float(baseline_val), "path": "FIB5_BAKED", "fade_mult": 0.0}

    # Path 3 Blue-Chip recruiting floor scales unproven backup quality realistically by program depth
    if pg == "QB":
        p3_flr = round(flr_base + 14.0 * bcr, 2)  # 32.0 (G5) -> 43.2 (Elite P4 Blue-Chip 4/5-star QB2)
        unit_scale = 0.12                         # ~40 pts on 1-100 QB scale -> ~4.8 pts raw (separates P4 BCR vs G5 cleanly)
    elif pg == "OL":
        p3_flr = round(flr_base + 0.65 * bcr, 2)
        unit_scale = 1.0
    elif pg == "K":
        p3_flr = round(flr_base + 1.00 * bcr, 2)
        unit_scale = 1.0
    else:
        p3_flr = round(flr_base + 0.80 * bcr, 2)
        unit_scale = 1.0

    ak_sp = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", "", str(active_player_name or "").lower())).strip()
    cur_m = cur_val_map or {}
    vet_m = vet_last3_map or {}
    cur_hit_k = ak if (ak and ak in cur_m) else (ak_sp if (ak_sp and ak_sp in cur_m) else None)
    vet_rec = (vet_m.get(ak) if ak else None) or (vet_m.get(ak_sp) if ak_sp else None)
    if cur_hit_k is not None:
        act_val, path_lbl = float(cur_m[cur_hit_k]), f"P1_CUR_{pg}"
    elif vet_rec and vet_rec.get("starts", 0) >= 1:
        raw_v = float(vet_rec.get("last3_val", p3_flr))
        act_val = raw_v if is_return else round(0.50 * raw_v + 0.50 * p3_flr, 2)
        path_lbl = f"P2_VET_{pg}({vet_rec['starts']}st)"
    else:
        act_val, path_lbl = p3_flr, f"P3_BCR_{pg}({bcr:.2f})"

    dp = (act_val - float(baseline_val)) * unit_scale
    rust_m = RUST_MULT if (is_return and dp > 0.0) else 1.0
    mult = K_FIB * float(status_mult) * fade_m * rust_m
    if pg == "QB":
        # QB 1-100 scale already calibrated to point value; apply direct fade * rust * status_mult
        sp = round(clamp(dp * float(status_mult) * fade_m * rust_m, sp_clamp[0], sp_clamp[1]), 2)
        tot = round(0.65 * min(0.0, sp) + 0.30 * max(0.0, sp), 2)
    elif pg == "K":
        sp = round(dp * mult, 2)
        tot = sp
    elif is_def:
        sp = round(clamp(dp * mult, sp_clamp[0], sp_clamp[1]), 2)
        tot = round(-KAPPA_PHI_PI * sp, 2)
    else:
        sp = round(clamp(dp * mult, sp_clamp[0], sp_clamp[1]), 2)
        tot = round(KAPPA_PHI_PI * sp, 2)
    return {
        "sp_delta": sp, "tot_delta": tot, "active_val": round(act_val, 2),
        "path": f"{path_lbl}[f={fade_m:.2f}]", "fade_mult": round(fade_m, 4),
    }


def calc_kicker_net_replacement_delta(p3_baseline, p3_active, is_return=False, already_baked=False,
                                      status_mult=1.0, outdoor_wind_cold=False, k_prior=0, m_missed=None):
    """Uncapped NCAA Kicker P3 Net-Replacement with 5-Game Fibonacci Fade (1:1 parity with NFL v253.2)."""
    if already_baked:
        return {"spread_delta": 0.0, "total_delta": 0.0, "dp": 0.0, "fade_mult": 0.0}
    dp = float(p3_active) - float(p3_baseline)
    fade_m = (1.0 - calc_fib5_fade_weight(max(1, int(m_missed)))) if (is_return and m_missed is not None) else (1.0 if is_return else calc_fib5_fade_weight(k_prior))
    if fade_m <= 0.0:
        return {"spread_delta": 0.0, "total_delta": 0.0, "dp": round(dp, 2), "fade_mult": 0.0}
    mult = K_FIB * float(status_mult) * fade_m * (RUST_MULT if (is_return and dp > 0.0) else 1.0)
    sp_delta = round(dp * mult, 2)
    wx_mult = 1.15 if (outdoor_wind_cold and sp_delta < 0.0) else 1.0
    tot_delta = round(sp_delta * wx_mult, 2)
    return {"spread_delta": sp_delta, "total_delta": tot_delta, "dp": round(dp, 2), "fade_mult": round(fade_m, 4)}


def compute_effective_wind(wind_mph, gusts_mph=0.0, shelter_mult=1.0):
    if _v250_shared and hasattr(_v250_shared, "compute_effective_wind"):
        return _v250_shared.compute_effective_wind(wind_mph, gusts_mph, shelter_mult)
    w = max(0.0, float(wind_mph or 0.0))
    g = max(w, float(gusts_mph or w))
    return round((w + min(5.0, 0.20 * max(0.0, g - w))) * float(shelter_mult or 1.0), 2)


HEAVY_STORM_PRECIP_MM = 2.3


def is_heavy_storm_env(precip=0.0, snow=0.0, w_code=0):
    if _v250_shared and hasattr(_v250_shared, "is_heavy_storm_env"):
        return _v250_shared.is_heavy_storm_env(precip, snow, w_code)
    p, sn, wc = float(precip or 0.0), float(snow or 0.0), int(w_code or 0)
    return bool(p >= HEAVY_STORM_PRECIP_MM or sn >= 1.5 or wc in (65, 67, 75, 82, 86, 95, 96, 99))


def smooth_wind_drag(is_dome, wind_mph, gusts_mph=0.0, precip=0.0, shelter_mult=1.0, w_code=0, snow=0.0):
    if _v250_shared and hasattr(_v250_shared, "smooth_wind_drag"):
        return _v250_shared.smooth_wind_drag(is_dome, wind_mph, gusts_mph, precip, shelter_mult, w_code, snow)
    if is_dome:
        return 0.85
    eff_w = compute_effective_wind(wind_mph, gusts_mph, shelter_mult)
    w_over = max(0.0, eff_w - 7.0)
    w_drag = -min(4.5, 0.12 * w_over + 0.012 * (w_over ** 2))
    eff_p = max(0.0, float(precip or 0.0)) + 1.5 * max(0.0, float(snow or 0.0))
    p_drag = -min(5.0, 1.10 * (eff_p ** 0.65)) if eff_p > 0.05 else 0.0
    if is_heavy_storm_env(precip, snow, w_code):
        p_drag = min(p_drag, -3.2)
    return round(max(-8.0, w_drag + p_drag), 2)


def calc_m11_elevation(home_c, away_c, neutral=False, venue_elev_m=None, home_elev_m=None, away_elev_m=None):
    if _v250_shared and hasattr(_v250_shared, "calc_m11_elevation"):
        return _v250_shared.calc_m11_elevation(home_c, away_c, neutral=neutral, venue_elev_m=venue_elev_m, home_elev_m=home_elev_m, away_elev_m=away_elev_m)
    hc, ac = map_code(home_c), map_code(away_c)
    hh = float(home_elev_m if home_elev_m is not None else HIGH_ALT_VENUES_M.get(hc, 180))
    ha = float(away_elev_m if away_elev_m is not None else HIGH_ALT_VENUES_M.get(ac, 180))
    hv = float(venue_elev_m if venue_elev_m is not None else (180.0 if neutral else hh))
    dft = (hv - ha) * 3.28084
    vft = hv * 3.28084
    zones = [(100, 0.0), (200, 0.0), (300, 0.0), (500, 0.0), (1000, 0.0), (1500, -0.35), (2200, -0.65), (3400, -1.10), (5500, -1.75), (99999, -2.60)]
    zi, ap = 1, 0.0
    for idx, (mf, a) in enumerate(zones, 1):
        if abs(dft) <= mf:
            zi, ap = idx, a
            break
    psi = ap if dft >= 0 else round(ap * 0.30, 2)
    td = -1.80 if (dft >= 0 and vft >= 6000) else (-0.90 if (dft >= 0 and zi >= 7 and vft >= 4500) else 0.0)
    return {"zone": zi, "delta_ft": round(dft), "psi_elev": round(psi, 2), "tot_drag": round(td, 2), "q1_signal": (zi >= 7 and dft >= 1500)}


# ==============================================================================
# 3. LIVE SPORTSDATAVERSE + ESPN NCAA FBS STATE BUILDER (EXACT team_id JOINS)
# ==============================================================================
def _download_sdv_table(tag, season, filenames, timeout=30):
    base = f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/{tag}"
    for fn in filenames:
        if fn.endswith(".parquet") and not HAS_PYARROW:
            continue
        try:
            r = requests.get(f"{base}/{fn}", headers=HEADERS, timeout=timeout)
            if r.status_code != 200 or len(r.content) < 128:
                continue
            if fn.endswith(".parquet"):
                tbl = pq.read_table(io.BytesIO(r.content))
                cols = [re.sub(r"[^a-z0-9]", "", c.lower()) for c in tbl.column_names]
                pd_d = tbl.to_pydict()
                n = tbl.num_rows
                cl = [pd_d[o] for o in tbl.column_names]
                return [{cols[j]: cl[j][i] for j in range(len(cols))} for i in range(n)]
            txt = gzip.decompress(r.content).decode("utf-8", errors="replace") if (fn.endswith(".gz") or r.content[:2] == b"\x1f\x8b") else r.text
            rdr = csv.DictReader(io.StringIO(txt))
            if not rdr.fieldnames:
                continue
            cmap = {k: re.sub(r"[^a-z0-9]", "", k.lower()) for k in rdr.fieldnames if k}
            return [{cmap[k]: v for k, v in row.items() if k in cmap} for row in rdr]
        except Exception:
            continue
    return []


def parse_ncaa_roster_overrides(roster_overrides=None, ref_date=None):
    # v1.2.1: Always parse directly in ncaa_core_engine so qb_cleared, non_qb_optout_count,
    # watch_notes & qb_verified_recent are NEVER stripped by legacy v250_core_engine!
    if not isinstance(roster_overrides, dict):
        return {}
    raw_ncaa = roster_overrides.get("NCAA")
    if not isinstance(raw_ncaa, dict):
        return {}
    today_str = str(ref_date or datetime.now(timezone.utc).strftime("%Y-%m-%d"))[:10]
    parsed = {}
    for raw_k, entry in raw_ncaa.items():
        if not raw_k or str(raw_k).startswith("_") or not isinstance(entry, dict) or entry.get("enabled") is False:
            continue
        exp = str(entry.get("expires") or "").strip()[:10]
        if exp and len(exp) == 10 and today_str > exp:
            continue
        clean_ov = {
            "raw_key": str(raw_k).strip(),
            "qb_delta_pts": round(clamp(float(entry.get("qb_delta_pts", 0.0) or 0.0), -7.5, 2.0), 2),
            "qb_cleared": bool(entry.get("qb_cleared", False)),
            "qb_verified_recent": bool(entry.get("qb_verified_recent", False)),
            "roster_optout_pts": round(clamp(float(entry.get("roster_optout_pts", 0.0) or 0.0), -8.0, 0.0), 2),
            "non_qb_optout_count": int(entry.get("non_qb_optout_count", 0) or 0),
            "qb_out_name": str(entry.get("qb_out_name") or "").strip(),
            "optout_players": list(entry.get("optout_players") or []),
            "total_delta_pts": round(clamp(float(entry["total_delta_pts"]), -6.5, 2.5), 2) if entry.get("total_delta_pts") not in (None, "") else None,
            "hc_changed": bool(entry.get("hc_changed", False)),
            "lt_or_rb_pass_pro_out": bool(entry.get("lt_or_rb_pass_pro_out", False)),
            "is_third_string_qb": bool(entry.get("is_third_string_qb", False)),
            "kicker_out": str(entry.get("kicker_out") or "").strip(),
            "kicker_returning": str(entry.get("kicker_returning") or "").strip(),
            "kicker_repl": str(entry.get("kicker_repl") or "").strip(),
            "kicker_p3_out": entry.get("kicker_p3_out"),
            "kicker_p3_repl": entry.get("kicker_p3_repl"),
            "kicker_p3_ret": entry.get("kicker_p3_ret"),
            "k_prior": int(entry.get("k_prior", 0) or 0),
            "txn_notes": list(entry.get("txn_notes") or []),
            "watch_notes": list(entry.get("watch_notes") or []),
            "rotowire_wire": list(entry.get("rotowire_wire") or []),
            "note": str(entry.get("note") or "").strip(),
        }
        ck, nk, nks = map_code(raw_k), norm_name(raw_k), norm_name_spaced(raw_k)
        if ck: parsed[f"code:{ck}"] = clean_ov
        if nk: parsed[f"name:{nk}"] = clean_ov
        if nks: parsed[f"name:{nks}"] = clean_ov
    return parsed


def apply_ncaa_overrides_to_state(ncaa_state, roster_overrides=None, ref_date=None):
    """Attaches auto-scraped (plus manual) NCAA Bowl opt-out/portal/HC overrides onto a built ncaa_state."""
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
        print(f"[ncaa_core_engine v1.0 Bowl Wire] Attached live opt-out/portal/HC overrides for {n_ov_teams} FBS team(s).")
    return ncaa_state


def build_live_ncaa_state(season=2026, cutoff_date=None, roster_overrides=None):
    """
    Builds full isolated NCAA FBS v1.0 live state via exact integer team_id joins across:
      - ESPN FBS Standings + Completed Scoreboard (Weeks 1-16 + Postseason Bowls/CFP)
      - SportsDataverse adv_team_gamelog (Adj EPA/play, Stuff Rate, Line Yards/Carry, Rush EPA, ST EPA)
      - SportsDataverse team_box + player_box (QB adjQBR/1-100, Kicker P3, player_owner_map for Bowl Wire)
      - SportsDataverse cfb_team_talent (talent_composite, blue_chip_ratio) & cfb_returning_production (overall_returning)
    """
    fbs_names, fbs_codes, tid_to_name, tid_to_code = set(), set(), {}, {}
    try:
        r = requests.get("https://site.api.espn.com/apis/v2/sports/football/college-football/standings?group=80", headers=HEADERS, timeout=15)
        if r.status_code == 200:
            def _walk(nd):
                if not isinstance(nd, dict): return
                for ent in nd.get("standings", {}).get("entries", []):
                    tm = ent.get("team", {})
                    tid = str(tm.get("id") or "").strip()
                    raw_disp = tm.get("displayName") or tm.get("name") or ""
                    dn, ab = norm_name(raw_disp), map_code(tm.get("abbreviation"))
                    if dn: fbs_names.add(dn)
                    if ab: fbs_codes.add(ab)
                    if tid:
                        if dn: tid_to_name[tid] = dn
                        if ab: tid_to_code[tid] = ab
                for ch in nd.get("children", []): _walk(ch)
            _walk(r.json())
    except Exception:
        pass

    scores = {}
    max_wk_seen = 1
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
                    "dt": dt, "wk": int(wk or 15), "stype": stype, "neu": bool(c0.get("neutralSite", False)),
                    "hid": str(ht.get("id") or ""), "aid": str(at.get("id") or ""),
                    "hn": norm_name(ht.get("displayName") or ht.get("name")), "an": norm_name(at.get("displayName") or at.get("name")),
                    "hn_sp": norm_name_spaced(ht.get("displayName") or ht.get("name")), "an_sp": norm_name_spaced(at.get("displayName") or at.get("name")),
                    "ha": map_code(ht.get("abbreviation")), "aa": map_code(at.get("abbreviation")),
                    "hp": hs, "ap": as_,
                }
        except Exception:
            pass
        return out

    ncaa_queries = [(2, w) for w in range(1, 17)] + [(3, 1), (3, None)]
    with ThreadPoolExecutor(max_workers=8) as pool:
        f_adv = pool.submit(_download_sdv_table, "espn_cfb_adv_team_gamelog", season, [f"adv_team_gamelog_{season}.parquet", f"adv_team_gamelog_{season}.csv.gz", f"adv_team_gamelog_{season}.csv"], 35)
        f_box = pool.submit(_download_sdv_table, "espn_cfb_team_box", season, [f"team_box_{season}.parquet", f"team_box_{season}.csv.gz", f"team_box_{season}.csv"], 30)
        f_pbox = pool.submit(_download_sdv_table, "espn_cfb_player_box", season, [f"player_box_{season}.parquet", f"player_box_{season}.csv.gz", f"player_box_{season}.csv"], 40)
        f_tal = pool.submit(_download_sdv_table, "cfb_team_talent", season, [f"cfb_team_talent_{season}.parquet", f"cfb_team_talent_{season-1}.parquet", f"cfb_team_talent_{season}.csv"], 25)
        f_ret = pool.submit(_download_sdv_table, "cfb_returning_production", season, [f"cfb_returning_production_{season}.parquet", f"cfb_returning_production_{season-1}.parquet", f"cfb_returning_production_{season}.csv"], 25)
        for res in pool.map(_fwk, ncaa_queries):
            scores.update(res)
        adv_rows = f_adv.result()
        box_rows = f_box.result()
        pbox_rows = f_pbox.result()
        tal_rows = f_tal.result()
        ret_rows = f_ret.result()

    for gm in scores.values():
        if gm["stype"] == 2 and gm["wk"] > max_wk_seen:
            max_wk_seen = gm["wk"]
        if gm["hid"]:
            tid_to_name.setdefault(gm["hid"], gm["hn"])
            tid_to_code.setdefault(gm["hid"], gm["ha"])
        if gm["aid"]:
            tid_to_name.setdefault(gm["aid"], gm["an"])
            tid_to_code.setdefault(gm["aid"], gm["aa"])

    # Index adv_team_gamelog & team_box by (gid, team_id) and (gid, team_name)
    adv_by_gt = {}
    for r in adv_rows:
        gid = str(r.get("gameid") or "").split(".")[0].strip()
        tid = str(r.get("teamid") or "").split(".")[0].strip()
        if not gid or not tid:
            continue
        adv_by_gt[(gid, tid)] = {
            "plays": fval(r, "scrimmageplays"),
            "epa_pp": fval(r, "epaperplay"),
            "pass_epa_pp": fval(r, "epapassingperplay"),
            "rush_epa_pp": fval(r, "eparushingperplay"),
            "st_epa": fval(r, "epaspecialteams", "epasp"),
            "stuff_rate": fval(r, "rushingstuffrate"),
            "line_yds": fval(r, "lineyardspercarry"),
        }

    box_by_gt = {}
    for r in box_rows:
        gid = str(r.get("gameid") or "").split(".")[0].strip()
        tid = str(r.get("teamid") or "").split(".")[0].strip()
        if not gid or not tid:
            continue
        ra = fval(r, "rushingattempts", default=0.0) or 0.0
        ps = re.split(r"[-/]", str(r.get("completionattempts") or ""))
        pa = float(ps[1]) if (len(ps) >= 2 and ps[1].strip().isdigit()) else 0.0
        pl = (ra + pa) if (25 <= ra + pa <= 130) else 68.5
        tos = fval(r, "turnovers", default=0.0) or 0.0
        _tot_rp = ra + pa
        _prate = (pa / _tot_rp) if _tot_rp >= 20.0 else None
        box_by_gt[(gid, tid)] = {"plays": pl, "tos": tos, "pass_att": pa, "rush_att": ra, "pass_rate": _prate}

    # Index talent & returning production by team_id (fallback team_name)
    talent_by_tid, talent_by_name = {}, {}
    for r in tal_rows:
        tid = str(r.get("teamid") or "").split(".")[0].strip()
        tc = fval(r, "talentcomposite")
        bcr = fval(r, "bluechipratio")
        tn = norm_name(r.get("team") or "")
        if tc is not None:
            obj = {"talent_composite": tc, "blue_chip_ratio": bcr if bcr is not None else 0.25}
            if tid: talent_by_tid[tid] = obj
            if tn: talent_by_name[tn] = obj

    ret_by_tid = {}
    for r in ret_rows:
        tid = str(r.get("teamid") or "").split(".")[0].strip()
        rv = fval(r, "overallreturning", "offreturning")
        if tid and rv is not None:
            ret_by_tid[tid] = rv

    # Parse player_box for QB adjQBR/1-100, Kicker P3, RB/WR/DEF forensic lineup, and exact player_owner_map (zero team bleed for Bowl Wire!)
    qb_agg = defaultdict(lambda: defaultdict(lambda: {"name": "", "att": 0.0, "comp": 0.0, "yds": 0.0, "tds": 0.0, "ints": 0.0, "rush_yds": 0.0, "rush_car": 0.0, "rush_tds": 0.0, "qbr_s": 0.0, "qbr_n": 0, "gids": set(), "gm_pass": {}}))
    rb_agg = defaultdict(lambda: defaultdict(lambda: {"name": "", "car": 0.0, "yds": 0.0, "tds": 0.0, "gids": set(), "gm_rush": {}}))
    rec_agg = defaultdict(lambda: defaultdict(lambda: {"name": "", "rec": 0.0, "yds": 0.0, "tds": 0.0, "pos": "WR", "gids": set(), "gm_rec": {}}))
    def_agg = defaultdict(lambda: defaultdict(lambda: {"name": "", "tkl": 0.0, "sacks": 0.0, "tfl": 0.0, "ints": 0.0, "pd": 0.0, "pos": "DEF", "gids": set()}))
    k_logs = defaultdict(lambda: defaultdict(list))
    player_owner_map = {}
    for r in pbox_rows:
        tid = str(r.get("teamid") or "").split(".")[0].strip()
        gid = str(r.get("gameid") or "").split(".")[0].strip()
        anm = str(r.get("athletename") or "").strip()
        if not tid or not anm:
            continue
        nk_p = norm_name(anm)
        nk_p_sp = norm_name_spaced(anm)
        t_code = tid_to_code.get(tid, "")
        if nk_p_sp and t_code:
            player_owner_map.setdefault(nk_p_sp, set()).add(t_code)
        cat = str(r.get("category") or "").strip().lower()
        comp_att = re.split(r"[-/]", str(r.get("completionspassingattempts") or ""))
        comp_n = float(comp_att[0]) if (len(comp_att) >= 2 and comp_att[0].strip().isdigit()) else 0.0
        att = float(comp_att[1]) if (len(comp_att) >= 2 and comp_att[1].strip().isdigit()) else 0.0
        if att >= 1.0 or cat == "passing":
            q = qb_agg[tid][nk_p]
            q["name"] = anm
            q["att"] += att
            q["comp"] += comp_n
            _py_v = fval(r, "passingyards", default=0.0) or 0.0
            q["yds"] += _py_v
            q["tds"] += fval(r, "passingtouchdowns", default=0.0) or 0.0
            q["ints"] += fval(r, "interceptions", default=0.0) or 0.0
            qbr = fval(r, "adjqbr")
            if qbr is not None and 0.0 <= qbr <= 100.0:
                q["qbr_s"] += qbr; q["qbr_n"] += 1
            if gid:
                q["gids"].add(gid)
                _gdt = (scores.get(gid) or {}).get("dt") or gid
                q["gm_pass"][gid] = (_gdt, q["gm_pass"].get(gid, (_gdt, 0.0))[1] + _py_v)
        fg_s = re.split(r"[-/]", str(r.get("fieldgoalsmadefieldgoalattempts") or ""))
        xp_s = re.split(r"[-/]", str(r.get("extrapointsmadeextrapointattempts") or ""))
        fg_m = float(fg_s[0]) if (len(fg_s) >= 2 and fg_s[0].strip().isdigit()) else 0.0
        fg_a = float(fg_s[1]) if (len(fg_s) >= 2 and fg_s[1].strip().isdigit()) else 0.0
        xp_m = float(xp_s[0]) if (len(xp_s) >= 2 and xp_s[0].strip().isdigit()) else 0.0
        xp_a = float(xp_s[1]) if (len(xp_s) >= 2 and xp_s[1].strip().isdigit()) else 0.0
        if fg_a >= 1.0 or xp_a >= 1.0 or cat == "kicking":
            kpts = fval(r, "totalkickingpoints")
            if kpts is None:
                kpts = 3.0 * fg_m + xp_m
            k_logs[tid][nk_p].append((gid, kpts, anm))
        raw_pos_p = str(r.get("athletepositionabbreviation") or r.get("position") or "").strip().upper()
        car_v = fval(r, "rushingattempts", "carries", default=0.0) or 0.0
        r_yds = fval(r, "rushingyards", default=0.0) or 0.0
        if (car_v >= 1.0 or cat == "rushing") and (raw_pos_p == "QB" or nk_p in qb_agg[tid]):
            q_r = qb_agg[tid][nk_p]
            if not q_r["name"]: q_r["name"] = anm
            q_r["rush_car"] += car_v
            q_r["rush_yds"] += r_yds
            q_r["rush_tds"] += (fval(r, "rushingtouchdowns", default=0.0) or 0.0)
        if (car_v >= 1.0 or cat == "rushing") and raw_pos_p != "QB":
            rb_e = rb_agg[tid][nk_p]
            rb_e["name"] = anm
            rb_e["car"] += car_v
            rb_e["yds"] += r_yds
            rb_e["tds"] += (fval(r, "rushingtouchdowns", default=0.0) or 0.0)
            if gid:
                rb_e["gids"].add(gid)
                _gdt = (scores.get(gid) or {}).get("dt") or gid
                rb_e["gm_rush"][gid] = (_gdt, rb_e["gm_rush"].get(gid, (_gdt, 0.0))[1] + r_yds)
        rec_v = fval(r, "receptions", default=0.0) or 0.0
        rec_y = fval(r, "receivingyards", default=0.0) or 0.0
        if rec_v >= 1.0 or cat == "receiving":
            re_e = rec_agg[tid][nk_p]
            re_e["name"] = anm
            re_e["rec"] += rec_v
            re_e["yds"] += rec_y
            re_e["tds"] += (fval(r, "receivingtouchdowns", default=0.0) or 0.0)
            if raw_pos_p in ("WR", "TE", "RB"):
                re_e["pos"] = raw_pos_p
            if gid:
                re_e["gids"].add(gid)
                _gdt = (scores.get(gid) or {}).get("dt") or gid
                re_e["gm_rec"][gid] = (_gdt, re_e["gm_rec"].get(gid, (_gdt, 0.0))[1] + rec_y)
        tkl_v = fval(r, "totaltackles", "tackles", "solotackles", default=0.0) or 0.0
        sck_v = fval(r, "sacks", "defensivesacks", default=0.0) or 0.0
        tfl_v = fval(r, "tacklesforloss", default=0.0) or 0.0
        dint_v = fval(r, "interceptions", default=0.0) or 0.0 if cat in ("defensive", "interceptions") else 0.0
        pd_v = fval(r, "passesdefended", "passdeflections", default=0.0) or 0.0
        if cat in ("defensive", "interceptions") or tkl_v >= 1.0 or sck_v >= 0.5 or tfl_v >= 0.5 or pd_v >= 1.0:
            df_e = def_agg[tid][nk_p]
            df_e["name"] = anm
            df_e["tkl"] += tkl_v
            df_e["sacks"] += sck_v
            df_e["tfl"] += tfl_v
            df_e["ints"] += dint_v
            df_e["pd"] += pd_v
            if raw_pos_p in ("DE", "EDGE", "DT", "DL", "NT", "LB", "ILB", "OLB", "MLB", "CB", "DB", "S", "FS", "SS"):
                df_e["pos"] = raw_pos_p
            if gid: df_e["gids"].add(gid)

    def _is_fbs(nk, ab):
        return (not any(kw in nk for kw in ELITE_FCS_KEYWORDS)) and ((nk in fbs_names) or (ab in fbs_codes))

    gbf, code_map, name_to_tid, name_to_spaced = {}, {}, {}, {}
    for gid, gm in scores.items():
        sides = [
            (gm["hn"], gm["ha"], gm["hid"], gm["hp"], True),
            (gm["an"], gm["aa"], gm["aid"], gm["ap"], False),
        ]
        for i in (0, 1):
            mn, ma, mid, pf, ish = sides[i]
            on, oa, oid, pa, _ = sides[1 - i]
            if not _is_fbs(mn, ma):
                continue
            code_map[mn] = ma
            if mid: name_to_tid[mn] = mid
            sp_nm = gm.get("hn_sp") if ish else gm.get("an_sp")
            if sp_nm: name_to_spaced[mn] = sp_nm
            ha = 0.0 if gm["neu"] else (1.30 if ish else -1.30)
            pfn, pan = max(0.0, pf - ha), max(0.0, pa + ha)
            rm = pfn - pan
            cm = clamp(rm, -35.0, 35.0)
            if rm != cm:
                pfn, pan = max(0.0, pfn - (rm - cm) * 0.5), max(0.0, pan + (rm - cm) * 0.5)
            madv = adv_by_gt.get((gid, mid)) or {}
            oadv = adv_by_gt.get((gid, oid)) or {}
            mb = box_by_gt.get((gid, mid)) or {}
            ob = box_by_gt.get((gid, oid)) or {}
            opl = madv.get("plays") or mb.get("plays", 68.5)
            dpl = oadv.get("plays") or ob.get("plays", 68.5)

            def _dopt(k_a, rev=False):
                va, vb = madv.get(k_a), oadv.get(k_a)
                if va is None or vb is None: return None
                return float(vb - va) if rev else float(va - vb)

            gbf.setdefault(mn, []).append({
                "opp": on, "ofbs": _is_fbs(on, oa), "pf": pfn, "pa": pan, "raw_pf": pf, "raw_pa": pa,
                "opl": float(opl), "dpl": float(dpl), "dt": gm["dt"],
                "off_epa": madv.get("epa_pp"), "def_epa": oadv.get("epa_pp"),
                "net_rush_epa": _dopt("rush_epa_pp"),
                "net_st_epa": _dopt("st_epa"),
                "net_line_yds": _dopt("line_yds"),
                "net_stuff_rate": _dopt("stuff_rate", rev=True),  # Opponent stuffed MORE minus my stuff = my trench edge
                "pass_rate": mb.get("pass_rate"),
                "def_pass_epa": oadv.get("pass_epa_pp"),
                "def_rush_epa": oadv.get("rush_epa_pp"),
            })

    vf = [k for k, gl in gbf.items() if len(gl) >= 2]
    for k in vf:
        gbf[k].sort(key=lambda g: g["dt"])
        for i, g in enumerate(gbf[k]):
            g["w"] = 0.91 ** (len(gbf[k]) - 1 - i)

    fpf = [g["pf"] for k in vf for g in gbf[k] if g["ofbs"]]
    lg_ppg = (sum(fpf) / len(fpf)) if fpf else 25.75
    lg_tot = round(lg_ppg * 2.0, 2)

    # 15-Pass Margin Ridge
    RIDGE = 1.4
    aop, adp = {k: 0.0 for k in vf}, {k: 0.0 for k in vf}
    for _ in range(15):
        nop, ndp = {}, {}
        for k in vf:
            gl = gbf[k]
            ws = sum(g["w"] for g in gl)
            nop[k] = sum(g["w"] * ((g["pf"] - lg_ppg) - (adp.get(g["opp"], 0.0) if g["ofbs"] else 13.5)) for g in gl) / (ws + RIDGE)
            ndp[k] = sum(g["w"] * ((g["pa"] - lg_ppg) - (aop.get(g["opp"], 0.0) if g["ofbs"] else -11.5)) for g in gl) / (ws + RIDGE)
        mop, mdp = sum(nop.values()) / max(1, len(vf)), sum(ndp.values()) / max(1, len(vf))
        aop = {k: v - mop for k, v in nop.items()}
        adp = {k: v - mdp for k, v in ndp.items()}

    # 10-Pass Opponent-Adjusted EPA/play Ridge (exact C4 engine core!)
    has_epa_tms = [k for k in vf if any(g["off_epa"] is not None for g in gbf[k])]
    aoe, ade = {k: 0.0 for k in vf}, {k: 0.0 for k in vf}
    if len(has_epa_tms) >= 20:
        e_all = [g["off_epa"] for k in has_epa_tms for g in gbf[k] if g["off_epa"] is not None]
        lg_e = sum(e_all) / max(1, len(e_all))
        for _ in range(10):
            noe, nde = {}, {}
            for k in vf:
                gl = gbf[k]
                go = [g for g in gl if g["off_epa"] is not None]
                gd = [g for g in gl if g["def_epa"] is not None]
                noe[k] = sum(g["w"] * ((g["off_epa"] - lg_e) - ade.get(g["opp"], 0.0)) for g in go) / (sum(g["w"] for g in go) + 2.2) if go else 0.0
                nde[k] = sum(g["w"] * ((g["def_epa"] - lg_e) - aoe.get(g["opp"], 0.0)) for g in gd) / (sum(g["w"] for g in gd) + 2.2) if gd else 0.0
            meo, med = sum(noe.values()) / max(1, len(vf)), sum(nde.values()) / max(1, len(vf))
            aoe = {k: v - meo for k, v in noe.items()}
            ade = {k: v - med for k, v in nde.items()}

    avg_ws = sum(sum(g["w"] for g in gbf[k]) for k in vf) / max(1, len(vf))
    deshrink = (avg_ws + RIDGE) / max(1.0, avg_ws)

    def _wavg_opt(gl, key):
        pts = [(g["w"], g[key]) for g in gl if g.get(key) is not None]
        return round(sum(w * v for w, v in pts) / max(1e-9, sum(w for w, _ in pts)), 4) if pts else None

    def _build_ncaa_forensic_lineup(qb_m, k_m, rbs, recs, defs):
        off_l, def_l, st_l = [], [], []
        if qb_m and qb_m.get("starter") and qb_m.get("starter") != "Unknown":
            off_l.append({"pos": "QB1", "name": qb_m["starter"], "meta": f"({qb_m.get('starter_100', 50):.0f})"})
        rb_sorted = sorted((rbs or {}).values(), key=lambda x: (x["yds"], x["car"]), reverse=True)
        qb_nm_low = str((qb_m or {}).get("starter") or "").lower()
        rb_added = 0
        for item in rb_sorted:
            if rb_added >= 2: break
            if item["name"].lower() == qb_nm_low: continue
            rb_added += 1
            ypg = item["yds"] / max(1, len(item["gids"]))
            off_l.append({"pos": f"RB{rb_added}", "name": item["name"], "meta": f"{ypg:.0f} ypg"})
        rec_sorted = sorted((recs or {}).values(), key=lambda x: (x["yds"], x["rec"]), reverse=True)
        wr_n = 0
        te_added = False
        for item in rec_sorted:
            if item["pos"] == "TE" and not te_added:
                te_added = True
                ypg = item["yds"] / max(1, len(item["gids"]))
                off_l.append({"pos": "TE1", "name": item["name"], "meta": f"{ypg:.0f} ypg"})
            elif item["pos"] != "RB" and wr_n < 3:
                wr_n += 1
                ypg = item["yds"] / max(1, len(item["gids"]))
                off_l.append({"pos": f"WR{wr_n}", "name": item["name"], "meta": f"{ypg:.0f} ypg"})
            if wr_n >= 3 and te_added:
                break
        def_sorted = sorted(
            (defs or {}).values(),
            key=lambda x: (x["tkl"] + 3.5 * x["sacks"] + 2.0 * x["tfl"] + 4.0 * x["ints"] + 1.5 * x["pd"]),
            reverse=True,
        )
        for item in def_sorted[:6]:
            bits = []
            if item["tkl"] >= 1: bits.append(f"{int(round(item['tkl']))}tkl")
            if item["sacks"] >= 1.0: bits.append(f"{item['sacks']:.1f}sck")
            elif item["ints"] >= 1.0: bits.append(f"{int(round(item['ints']))}INT")
            elif item["tfl"] >= 1.5: bits.append(f"{item['tfl']:.1f}TFL")
            def_l.append({"pos": item["pos"] or "DEF", "name": item["name"], "meta": " ".join(bits)})
        if k_m and k_m.get("starter") and k_m.get("starter") != "Starter K":
            st_l.append({"pos": "K1", "name": k_m["starter"], "meta": f"P3 {float(k_m.get('p3', 7.2)):.1f}"})
        return {"source": "sdv_player_box", "off": off_l, "ol": [], "def": def_l, "st": st_l}

    def _build_ncaa_davinci_players(qb_m, q_dict, rbs, recs):
        out_p = []
        def _fib5_ncaa(gm_map, fallback, min_var):
            pairs = sorted((gm_map or {}).values(), key=lambda x: str(x[0]))
            vals = [float(x[1]) for x in pairs]
            if not vals:
                return round(fallback, 1), 1.0, round(fallback, 1), round(max(min_var, (fallback * 0.36) ** 2), 1), []
            l3 = sum(vals[-3:]) / len(vals[-3:])
            l5 = vals[-5:]
            fib_w = [13.0, 8.0, 5.0, 3.0, 2.0][:len(l5)]
            f5 = sum(v * w for v, w in zip(reversed(l5), fib_w)) / max(1.0, sum(fib_w))
            raw_rat = (f5 / fallback) if fallback > 2.0 else 1.0
            shrink = len(l5) / (len(l5) + 1.5)
            f5_rat = clamp(1.0 + (raw_rat - 1.0) * shrink, 0.72, 1.32)
            if len(vals) >= 3:
                mu = sum(vals) / len(vals)
                var_v = max(min_var, sum((v - mu) ** 2 for v in vals) / max(1, len(vals) - 1))
            else:
                var_v = max(min_var, (fallback * 0.36) ** 2)
            return round(f5, 1), round(f5_rat, 3), round(l3, 1), round(var_v, 1), [round(v, 1) for v in l5]

        qb_nm = str((qb_m or {}).get("starter") or "").strip()
        qb_k = norm_name(qb_nm)
        qd = (q_dict or {}).get(qb_k)
        if not qd and q_dict:
            qd = max(q_dict.values(), key=lambda x: x["att"])
            if not qb_nm or qb_nm == "Unknown":
                qb_nm = qd["name"]
        if qb_nm and qb_nm != "Unknown":
            if qd and len(qd["gids"]) >= 1:
                gp = float(max(1, len(qd["gids"])))
                py = qd["yds"] / gp
                f5_y, f5_r, l3_y, v_y, l5_y = _fib5_ncaa(qd.get("gm_pass"), py, 2200.0)
                out_p.append({
                    "pos": "QB1", "role": "QB", "name": qb_nm, "gp": int(gp),
                    "pass_yds_pg": round(py, 1), "pass_att_pg": round(qd["att"] / gp, 1),
                    "comp_pg": round(qd["comp"] / gp, 1), "pass_td_pg": round(qd["tds"] / gp, 2),
                    "int_pg": round(qd["ints"] / gp, 2), "car_pg": round(qd["rush_car"] / gp, 1),
                    "rush_yds_pg": round(qd["rush_yds"] / gp, 1), "td_pg": round(qd["rush_tds"] / gp, 2),
                    "var_yds": v_y, "l3_yds": l3_y,
                    "fib5_yds": f5_y, "fib5_form_ratio": f5_r, "l5_yds": l5_y,
                    "share": 1.0, "book_props": {},
                })
            else:
                out_p.append({
                    "pos": "QB1", "role": "QB", "name": qb_nm, "gp": 0,
                    "pass_yds_pg": 225.0, "pass_att_pg": 31.0, "comp_pg": 19.5, "pass_td_pg": 1.60,
                    "int_pg": 0.70, "car_pg": 5.5, "rush_yds_pg": 22.0, "td_pg": 0.25,
                    "var_yds": 3400.0, "l3_yds": 225.0,
                    "fib5_yds": 225.0, "fib5_form_ratio": 1.0, "l5_yds": [],
                    "share": 1.0, "book_props": {},
                })
        qb_low = qb_nm.lower()
        rb_list = [x for x in (rbs or {}).values() if x["name"].lower() != qb_low]
        rb_list.sort(key=lambda x: (x["yds"], x["car"]), reverse=True)
        tot_car = max(1.0, sum(x["car"] for x in rb_list))
        for idx_r, item in enumerate(rb_list[:2], 1):
            gp = float(max(1, len(item["gids"])))
            ry = item["yds"] / gp
            rec_hit = (recs or {}).get(norm_name(item["name"]))
            rec_pg = (rec_hit["rec"] / gp) if rec_hit else 1.2
            recy_pg = (rec_hit["yds"] / gp) if rec_hit else 10.0
            td_pg = (item["tds"] + (rec_hit["tds"] if rec_hit else 0.0)) / gp
            f5_y, f5_r, l3_y, v_y, l5_y = _fib5_ncaa(item.get("gm_rush"), ry, 260.0)
            out_p.append({
                "pos": f"RB{idx_r}", "role": "RB", "name": item["name"], "gp": int(gp),
                "car_pg": round(item["car"] / gp, 1), "rush_yds_pg": round(ry, 1),
                "tgts_pg": round(rec_pg * 1.35, 1), "rec_pg": round(rec_pg, 1), "rec_yds_pg": round(recy_pg, 1),
                "td_pg": round(td_pg, 2), "carry_share": round(item["car"] / tot_car, 3),
                "target_share": 0.09 if idx_r == 1 else 0.05,
                "var_yds": v_y, "l3_yds": l3_y,
                "fib5_yds": f5_y, "fib5_form_ratio": f5_r, "l5_yds": l5_y,
                "book_props": {},
            })
        rec_list = [x for x in (recs or {}).values() if x["pos"] != "RB" and x["name"].lower() != qb_low]
        rec_list.sort(key=lambda x: (x["yds"], x["rec"]), reverse=True)
        tot_rec = max(1.0, sum(x["rec"] for x in rec_list))
        wr_n = 0
        te_n = 0
        for item in rec_list:
            is_te = (item["pos"] == "TE")
            if is_te and te_n >= 1:
                continue
            if (not is_te) and wr_n >= 3:
                continue
            gp = float(max(1, len(item["gids"])))
            rec_pg = item["rec"] / gp
            recy_pg = item["yds"] / gp
            if is_te:
                te_n += 1
                plbl, role_s = f"TE{te_n}", "TE"
            else:
                wr_n += 1
                plbl, role_s = f"WR{wr_n}", "WR"
            f5_y, f5_r, l3_y, v_y, l5_y = _fib5_ncaa(item.get("gm_rec"), recy_pg, 280.0)
            out_p.append({
                "pos": plbl, "role": role_s, "name": item["name"], "gp": int(gp),
                "car_pg": 0.0, "rush_yds_pg": 0.0,
                "tgts_pg": round(rec_pg * 1.45, 1), "rec_pg": round(rec_pg, 1), "rec_yds_pg": round(recy_pg, 1),
                "td_pg": round(item["tds"] / gp, 2), "carry_share": 0.0,
                "target_share": round(item["rec"] / tot_rec, 3),
                "var_yds": v_y, "l3_yds": l3_y,
                "fib5_yds": f5_y, "fib5_form_ratio": f5_r, "l5_yds": l5_y,
                "book_props": {},
            })
            if wr_n >= 3 and te_n >= 1:
                break
        return out_p

    teams_by_code, teams_by_name, uniq = {}, {}, []
    qb_pool_for_rank = []
    for k in vf:
        gl = gbf[k]
        ws, gp = sum(g["w"] for g in gl), len(gl)
        power_pts = round((aop[k] - adp[k]) * deshrink, 3)
        ab = code_map.get(k, "")
        tid = name_to_tid.get(k, "")
        l3 = gl[-3:]
        surge = round((sum(x["pf"] - x["pa"] for x in l3) / len(l3)) - (sum(x["pf"] - x["pa"] for x in gl) / gp), 2)
        # v1.3.0 Opponent-Adjusted L4 Team Form (margin & EPA vs converged Ridge opponent ratings)
        l4 = gl[-4:]
        l4_adj_margins = [
            ((x["pf"] - lg_ppg) - (adp.get(x["opp"], 0.0) if x["ofbs"] else 13.5))
            - ((x["pa"] - lg_ppg) - (aop.get(x["opp"], 0.0) if x["ofbs"] else -11.5))
            for x in l4
        ]
        l4_raw_pwr = sum(l4_adj_margins) / max(1, len(l4_adj_margins))
        l4_w_shrunk = len(l4_adj_margins) / (len(l4_adj_margins) + 1.5)
        l4_power_pts = round(l4_w_shrunk * l4_raw_pwr + (1.0 - l4_w_shrunk) * power_pts, 3)
        l4_epa_vals = [
            ((x["off_epa"] - lg_e) - ade.get(x["opp"], 0.0)) - ((x["def_epa"] - lg_e) - aoe.get(x["opp"], 0.0))
            for x in l4 if (k in has_epa_tms and x.get("off_epa") is not None and x.get("def_epa") is not None)
        ] if len(has_epa_tms) >= 20 else []
        season_net_epa = (aoe[k] - ade[k]) if k in has_epa_tms else None
        if l4_epa_vals and season_net_epa is not None:
            l4_e_shrunk = len(l4_epa_vals) / (len(l4_epa_vals) + 1.5)
            l4_adj_net_epa = round(l4_e_shrunk * (sum(l4_epa_vals) / len(l4_epa_vals)) + (1.0 - l4_e_shrunk) * season_net_epa, 4)
        else:
            l4_adj_net_epa = round(season_net_epa, 4) if season_net_epa is not None else None
        signed_streak = 0
        for gx in reversed(gl):
            won = float(gx.get("raw_pf", 0)) > float(gx.get("raw_pa", 0))
            if signed_streak == 0:
                signed_streak = 1 if won else -1
            elif (signed_streak > 0 and won):
                signed_streak += 1
            elif (signed_streak < 0 and not won):
                signed_streak -= 1
            else:
                break

        # QB summary
        q_dict = qb_agg.get(tid) or {}
        if q_dict:
            _, qd = max(q_dict.items(), key=lambda kv: kv[1]["att"])
            qbr_val = round(qd["qbr_s"] / qd["qbr_n"], 1) if qd["qbr_n"] > 0 else 55.0
            anya = (qd["yds"] + 20.0 * qd["tds"] - 50.0 * qd["ints"]) / max(1.0, qd["att"])
            shrunk_anya = (anya * qd["att"] + 6.15 * 95.0) / (qd["att"] + 95.0)
            q100 = rating_to_100(shrunk_anya - 6.15, scale=2.6)
            qb_obj = {"starter": qd["name"] or "Unknown", "starter_100": q100, "adj_qbr": qbr_val, "att": int(qd["att"]), "starter_rank": None, "pool_size": 0}
            if qd["att"] >= 30:
                qb_pool_for_rank.append((q100, k))
        else:
            qb_obj = {"starter": "Unknown", "starter_100": 50.0, "adj_qbr": 55.0, "att": 0, "starter_rank": None, "pool_size": 0}

        # Kicker P3 summary
        k_dict = k_logs.get(tid) or {}
        if k_dict:
            _, k_gl = max(k_dict.items(), key=lambda kv: len(kv[1]))
            k_p3 = round(sum(x[1] for x in k_gl[-3:]) / len(k_gl[-3:]), 2)
            k_obj = {"starter": k_gl[-1][2], "p3": k_p3, "games": len(k_gl)}
        else:
            k_obj = {"starter": "Starter K", "p3": NCAA_KICKER_STARTER_BASE_P3, "games": 0}

        tal_rec = talent_by_tid.get(tid) or talent_by_name.get(k) or {"talent_composite": 650.0, "blue_chip_ratio": 0.25}
        ret_val = ret_by_tid.get(tid, 0.58)

        rec = {
            "name": k, "code": ab, "team_id": tid, "gp": gp,
            "power_pts": power_pts, "rating_100": rating_to_100(power_pts, scale=22.0),
            "adj_off_ppg": round(lg_ppg + aop[k], 2), "adj_def_ppg": round(lg_ppg + adp[k], 2),
            "pace_pg": round(sum(g["w"] * (0.60 * g["opl"] + 0.40 * g["dpl"]) for g in gl) / ws, 1),
            "adj_net_epa": round(aoe[k] - ade[k], 4) if k in has_epa_tms else None,
            "stuff_rate_net": _wavg_opt(gl, "net_stuff_rate") or 0.0,
            "line_yds_net": _wavg_opt(gl, "net_line_yds") or 0.0,
            "rush_epa_net": _wavg_opt(gl, "net_rush_epa") or 0.0,
            "st_epa_pg": _wavg_opt(gl, "net_st_epa") or 0.0,
            "pass_rate": round(clamp(_wavg_opt(gl, "pass_rate") or 0.48, 0.14, 0.72), 4),
            "rush_rate": round(1.0 - clamp(_wavg_opt(gl, "pass_rate") or 0.48, 0.14, 0.72), 4),
            "def_pass_epa": round(_wavg_opt(gl, "def_pass_epa") or 0.0, 4),
            "def_rush_epa": round(_wavg_opt(gl, "def_rush_epa") or 0.0, 4),
            "recent_surge": surge,
            "l4_power_pts": l4_power_pts,
            "l4_adj_net_epa": l4_adj_net_epa,
            "signed_streak": int(signed_streak),
            "talent_composite": float(tal_rec["talent_composite"]),
            "blue_chip_ratio": float(tal_rec["blue_chip_ratio"]),
            "returning_all": float(ret_val),
            "qb": qb_obj, "kicker": k_obj,
            "forensic_lineup": _build_ncaa_forensic_lineup(qb_obj, k_obj, rb_agg.get(tid), rec_agg.get(tid), def_agg.get(tid)),
            "davinci_players": _build_ncaa_davinci_players(qb_obj, qb_agg.get(tid), rb_agg.get(tid), rec_agg.get(tid)),
        }
        uniq.append(rec)
        teams_by_name[k] = rec
        if name_to_spaced.get(k):
            teams_by_name[name_to_spaced[k]] = rec
        if ab:
            teams_by_code[ab] = rec

    qb_pool_for_rank.sort(reverse=True)
    for rk_i, (_, t_k) in enumerate(qb_pool_for_rank, 1):
        teams_by_name[t_k]["qb"]["starter_rank"] = rk_i
        teams_by_name[t_k]["qb"]["pool_size"] = len(qb_pool_for_rank)

    uniq.sort(key=lambda r: r["power_pts"], reverse=True)
    _n_fbs = len(uniq)
    for idx, rec in enumerate(uniq, 1):
        rec["power_rank"] = idx
        rec["def_pool_size"] = _n_fbs
    for idx, rec in enumerate(sorted(uniq, key=lambda r: r["adj_off_ppg"], reverse=True), 1):
        rec["off_rank"] = idx
    for idx, rec in enumerate(sorted(uniq, key=lambda r: r["adj_def_ppg"]), 1):
        rec["def_rank"] = idx
    for idx, rec in enumerate(sorted(uniq, key=lambda r: (r.get("def_pass_epa", 0.0), r["adj_def_ppg"])), 1):
        rec["def_pass_rank"] = idx
    for idx, rec in enumerate(sorted(uniq, key=lambda r: (r.get("def_rush_epa", 0.0), -r.get("stuff_rate_net", 0.0))), 1):
        rec["def_rush_rank"] = idx

    state = {
        "engine_version": ENGINE_VERSION_NCAA,
        "season": season, "max_week": max_wk_seen, "lg_tot": lg_tot,
        "by_code": teams_by_code, "by_name": teams_by_name, "ranked": uniq,
        "bowl_overrides": {}, "player_owner_map": {k: sorted(v) for k, v in player_owner_map.items()},
    }
    return apply_ncaa_overrides_to_state(state, roster_overrides=roster_overrides, ref_date=cutoff_date)


# ==============================================================================
# 4. NCAA v1.0 MONEYLINE EVALUATOR (TIGHTENED NFL-GRADE PARITY)
# ==============================================================================
def evaluate_ncaa_ml_side(fair_home_c8, fair_home_c4, vegas_home_sp, is_away, ml_odds,
                          regime="W5_11_CORE", is_div_quar=False, is_ny6_cfp=False,
                          is_ranked_dog_only=False, trench_st_side=0.0,
                          bowl_dog_veto=False, is_conf_game=False,
                          opp_streak=None, pick_streak=None):
    """
    23-Year LCD-Calibrated NCAA Moneyline Evaluator (v1.1 -- Zero Box-Score Leakage):
      - [DIAMOND] ROAD RAW DOG ML  : Road Dog <= +3.5 (<= +185), Dual-Core (C8 & C4) flips outright fav
                                     [23-Yr: 30-15 (66.67% SU, +41.5% est ROI) | Pre 70.8% | Post 61.9%]
      - [DIAMOND] SHORT RAW DOG ML : Dog <= +3.5 (<= +185), C8 flips outright fav & sp_edge >= 1.50 (or Conf Flip)
                                     [23-Yr: 133-87 (60.45% SU, +29.4% ROI) | Conf: 61.78% SU (66.7% Post-NIL)]
      - [ANCHOR] FAV PARLAY ANCHOR : Fav -350..-181 & (EV >= +2.5% OR (C8 edge >= 1.50 & Trench >= +1.0)), non-NY6.
      - RETIRED: Standalone Ranked Dog ML (crashed to 28.6% / -24.3% ROI Post-NIL).
    """
    m_c8 = float(fair_home_c8) if is_away else -float(fair_home_c8)
    m_c4 = float(fair_home_c4) if is_away else -float(fair_home_c4)
    p_c8 = ml_win_prob(m_c8)
    p_c4 = ml_win_prob(m_c4)
    odds = int(ml_odds or -110)
    ev = ev_pct(p_c8, odds)
    side_line = -float(vegas_home_sp) if is_away else float(vegas_home_sp)
    sp_edge = (float(fair_home_c8) - float(vegas_home_sp)) if is_away else (float(vegas_home_sp) - float(fair_home_c8))
    c4_edge = (float(fair_home_c4) - float(vegas_home_sp)) if is_away else (float(vegas_home_sp) - float(fair_home_c4))
    is_dog = bool(odds > 0 or side_line > 0.0)

    ml_is_diamond = False
    ml_tier = "TOO_CLOSE"
    ml_conv_tier = "TEASE"
    ml_conv_label = ""
    ml_fav_anchor = False
    ml_anchor_vehicles = []

    if is_div_quar:
        ml_tier, ml_conv_tier, ml_conv_label = "DIVERGENCE", "DIVERGENCE", "[QUARANTINE] Market Divergence"
    elif is_ny6_cfp:
        ml_tier, ml_conv_tier, ml_conv_label = "TOO_CLOSE", "NY6_CFP_GUARD", "[GUARD] NY6/CFP ML Quarantine"
    elif is_dog:
        _is_bowl_ml_reg = str(regime or "").upper() in ("NON_CFP_BOWL", "NY6_CFP_BOWL")
        _ml_fight_hot = (
            (not _is_bowl_ml_reg)
            and str(regime or "").upper() != "CONF_CHAMP"
            and opp_streak is not None and pick_streak is not None
            and int(opp_streak) >= 3 and int(pick_streak) <= 1
        )
        if bowl_dog_veto:
            ml_tier, ml_conv_tier, ml_conv_label = "TOO_CLOSE", "BOWL_DOG_GUARD", "[GUARD] Non-CFP Bowl Portal/HC Veto"
        elif _is_bowl_ml_reg:
            ml_tier, ml_conv_tier, ml_conv_label = "TOO_CLOSE", "BOWL_ML_GUARD", "[GUARD] Bowl Raw Dog ML Veto (37.9% SU Hist)"
        elif _ml_fight_hot:
            ml_tier, ml_conv_tier, ml_conv_label = "TOO_CLOSE", "FIGHT_HOT_VETO", f"[GUARD] Fight-Hot Streak Veto (Opp {int(opp_streak)}W)"
        elif is_away and m_c8 > 0.0 and m_c4 > 0.0 and side_line <= 3.5 and odds <= 185 and c4_edge >= 2.0:
            ml_tier, ml_is_diamond = "SMASH", True
            ml_conv_tier = "DIAMOND_ROAD_DOG_ML_FLIP"
            ml_conv_label = "[DIAMOND] ROAD RAW DOG ML (Dual Flip <=+3.5 | 66.7% SU)"
        elif m_c8 > 0.0 and side_line <= 3.5 and odds <= 185 and (sp_edge >= 1.50 or is_conf_game):
            ml_tier, ml_is_diamond = "SMASH", True
            ml_conv_tier = "DIAMOND_SHORT_RAW_DOG"
            ml_conv_label = "[DIAMOND] SHORT RAW DOG ML (<=+3.5 Flip | 60.5% SU)"
        elif ev <= PASS_EV_CUTOFF:
            ml_tier = "PASS"
    else:
        if -350 <= odds <= -181 and (ev >= 2.5 or (sp_edge >= 1.50 and float(trench_st_side or 0.0) >= 1.0)):
            ml_fav_anchor = True
            ml_conv_tier = "FAV_ANCHOR"
            ml_conv_label = "[ANCHOR] RR / PATENT / LUCKY 31 / HEINZ"
            ml_anchor_vehicles = ["RR", "PATENT", "YANKEE", "LUCKY_15", "LUCKY_31", "HEINZ"]
        if ev >= SMASH_EV_CUTOFF and p_c8 >= 0.55 and sp_edge >= 1.50:
            ml_tier = "SMASH"
            if ml_conv_tier == "TEASE":
                ml_conv_tier = "ML_FAV_SMASH"
                ml_conv_label = "[SMASH] ML Favorite Value"
        elif ev <= PASS_EV_CUTOFF:
            ml_tier = "PASS"

    is_raw_dog = bool(is_dog and ml_tier == "SMASH" and ml_is_diamond)
    return {
        "prob": round(p_c8, 4), "prob_c4": round(p_c4, 4), "ev_pct": ev,
        "tier": ml_tier, "is_diamond": ml_is_diamond, "is_raw_dog": is_raw_dog,
        "is_fav_anchor": ml_fav_anchor, "is_rr_anchor": ml_fav_anchor,
        "anchor_vehicles": ml_anchor_vehicles, "conv_tier": ml_conv_tier, "conv_label": ml_conv_label,
    }


# ==============================================================================
# 5. ISOLATED NCAA v1.0 GAME EVALUATOR (LAYER 1 C4 + LAYER 2 C8 + TIGHT BADGES)
# ==============================================================================
def evaluate_ncaa_game(ncaa_state, away_code, home_code, vegas_home_sp, vegas_tot, wx_payload,
                       is_top25=False, neutral=False, away_tz_shift=0, away_name="", home_name="",
                       espn_home_qb_delta=0.0, espn_away_qb_delta=0.0,
                       espn_home_k_info=None, espn_away_k_info=None,
                       home_elev_m=None, away_elev_m=None,
                       week=None, is_conf_game=False, is_conf_champ=False,
                       is_bowl=False, is_ny6_cfp=False, bowl_headline="",
                       home_rank=99, away_rank=99, rest_diff=0):
    ac, hc = map_code(away_code), map_code(home_code)
    bn = ncaa_state.get("by_name") or {}
    bc = ncaa_state.get("by_code") or {}
    am = bn.get(norm_name(away_name)) or bn.get(norm_name_spaced(away_name)) or bc.get(ac)
    hm = bn.get(norm_name(home_name)) or bn.get(norm_name_spaced(home_name)) or bc.get(hc)
    if not am or not hm:
        return None

    wx = wx_payload if isinstance(wx_payload, dict) else {}
    game_wk = int(week or ncaa_state.get("max_week") or 8)
    hl_low = str(bowl_headline or "").lower()
    if (not is_ny6_cfp) and is_bowl and any(kw in hl_low for kw in NY6_CFP_KEYWORDS):
        is_ny6_cfp = True
    is_non_cfp_bowl = bool(is_bowl and not is_ny6_cfp)

    if is_ny6_cfp: regime = "NY6_CFP_BOWL"
    elif is_non_cfp_bowl: regime = "NON_CFP_BOWL"
    elif is_conf_champ: regime = "CONF_CHAMP"
    elif game_wk <= 4: regime = "W1_4_EARLY"
    elif game_wk <= 11: regime = "W5_11_CORE"
    else: regime = "W12_15_STRETCH"

    # Environment: M11 Elevation + M7 Wind/Storm + Circadian TZ
    hfa = 0.0 if neutral else NCAA_HFA_BASE
    elev = calc_m11_elevation(
        hc, ac, neutral=neutral,
        venue_elev_m=wx.get("elevation_m"), home_elev_m=home_elev_m, away_elev_m=away_elev_m,
    )
    is_dome = bool(wx.get("is_dome", False))
    sh_mult = float(wx.get("shelter_mult", 1.0) or 1.0)
    eff_w = float(wx.get("eff_wind_mph", compute_effective_wind(wx.get("wind_mph", 0.0), wx.get("wind_gusts_mph", 0.0), sh_mult)) or 0.0)
    temp_f = float(wx.get("temperature_f", 56.0) or 56.0)
    if wx.get("heavy_storm_verified") is not None:
        heavy_storm = (not is_dome) and bool(wx.get("heavy_storm", False))
    else:
        heavy_storm = (not is_dome) and (
            bool(wx.get("heavy_storm", False))
            or is_heavy_storm_env(wx.get("precipitation", 0.0), wx.get("snowfall", 0.0), wx.get("weather_code", 0))
        )
    heavy_storm_diamond_ok = (not is_dome) and bool(
        wx.get("heavy_storm_diamond_eligible") if wx.get("heavy_storm_diamond_eligible") is not None else heavy_storm
    )
    tz_home_pts = round(min(0.85, 0.24 * abs(int(away_tz_shift or 0)) * (1.25 if int(away_tz_shift or 0) > 0 else 0.80)), 2) if (away_tz_shift and not neutral) else 0.0

    # Verified Pre-Game Roster/Injury/Bowl Wires ONLY (Universal All-Position 3-Path + 5-Game Fib Fade)
    ov_map = ncaa_state.get("bowl_overrides") or {}
    h_ov = ov_map.get(f"code:{hc}") or ov_map.get(f"name:{norm_name(home_name)}") or ov_map.get(f"name:{norm_name_spaced(home_name)}") or hm.get("bowl_override") or {}
    a_ov = ov_map.get(f"code:{ac}") or ov_map.get(f"name:{norm_name(away_name)}") or ov_map.get(f"name:{norm_name_spaced(away_name)}") or am.get("bowl_override") or {}

    h_fade = calc_fib5_fade_weight(h_ov.get("k_prior", 0))
    a_fade = calc_fib5_fade_weight(a_ov.get("k_prior", 0))
    h_qb_ov = round(float(h_ov.get("qb_delta_pts", 0.0) or 0.0) * h_fade, 2)
    a_qb_ov = round(float(a_ov.get("qb_delta_pts", 0.0) or 0.0) * a_fade, 2)
    # v1.2.1 ACTIVE QB CLEARANCE OVERRIDE: If breaking news confirms QB1 is expected to play (qb_cleared=True),
    # zero out stale ESPN game-summary injury shock so old "Out" flags never ghost-dock a returning starter!
    h_qb_espn = 0.0 if bool(h_ov.get("qb_cleared")) else float(espn_home_qb_delta or 0.0)
    a_qb_espn = 0.0 if bool(a_ov.get("qb_cleared")) else float(espn_away_qb_delta or 0.0)
    eff_home_qb = 0.0 if (bool(h_ov.get("qb_cleared")) and h_qb_ov == 0.0) else (min(h_qb_espn, h_qb_ov) if h_qb_ov < 0 else (h_qb_ov if h_qb_ov > 0 else h_qb_espn))
    eff_away_qb = 0.0 if (bool(a_ov.get("qb_cleared")) and a_qb_ov == 0.0) else (min(a_qb_espn, a_qb_ov) if a_qb_ov < 0 else (a_qb_ov if a_qb_ov > 0 else a_qb_espn))
    qb_inj_home_edge = round(eff_home_qb - eff_away_qb, 2)  # positive favors HOME

    h_optout_pts = round(float(h_ov.get("roster_optout_pts", 0.0) or 0.0) * h_fade, 2)
    a_optout_pts = round(float(a_ov.get("roster_optout_pts", 0.0) or 0.0) * a_fade, 2)
    optout_home_edge = round(h_optout_pts - a_optout_pts, 2)  # positive favors HOME

    outdoor_wc = (not is_dome) and (eff_w >= 10.0 or temp_f <= 42.0)
    def _resolve_ncaa_k(tm_rec, ov_s, espn_k):
        ov_d = ov_s if isinstance(ov_s, dict) else {}
        ek = espn_k if isinstance(espn_k, dict) else {}
        k_meta = tm_rec.get("kicker") or {}
        base_p3 = float(k_meta.get("p3") or NCAA_KICKER_STARTER_BASE_P3)
        k_pr = int(ov_d.get("k_prior", 0) or 0)
        if ov_d.get("kicker_returning"):
            p3_ret = float(ov_d.get("kicker_p3_ret") or base_p3)
            p3_cur = float(ov_d.get("kicker_p3_repl") or NCAA_KICKER_REPL_BASE_P3)
            kd = calc_kicker_net_replacement_delta(p3_cur, p3_ret, is_return=True, outdoor_wind_cold=outdoor_wc, m_missed=max(1, k_pr or 3))
            return kd["spread_delta"], kd["total_delta"], f"{ov_d['kicker_returning']} RET 0.618x ({kd['spread_delta']:+.2f})", False
        out_nm = str(ov_d.get("kicker_out") or ek.get("kicker_out_name") or "").strip()
        out_st = "out" if ov_d.get("kicker_out") else str(ek.get("kicker_out_status") or "").strip().lower()
        if not out_nm or out_st not in ("out", "doubtful", "injured reserve", "ir", "suspended"):
            return 0.0, 0.0, "", False
        p3_out = float(ov_d.get("kicker_p3_out") or base_p3)
        bcr = float(tm_rec.get("blue_chip_ratio", 0.25))
        p3_repl = float(ov_d.get("kicker_p3_repl") or round(NCAA_KICKER_REPL_BASE_P3 + 1.0 * bcr, 2))
        st_m = DOUBTFUL_MULT if out_st == "doubtful" else 1.0
        kd = calc_kicker_net_replacement_delta(p3_out, p3_repl, status_mult=st_m, outdoor_wind_cold=outdoor_wc, k_prior=k_pr)
        repl_lbl = str(ov_d.get("kicker_repl") or ek.get("kicker_repl_name") or "Backup K")
        return kd["spread_delta"], kd["total_delta"], f"{out_nm} ({out_st.upper()}) -> {repl_lbl} ({kd['spread_delta']:+.2f} | f={kd['fade_mult']:.2f})", (kd["spread_delta"] < 0.0)

    hk_sp, hk_tot, hk_note, hk_bak = _resolve_ncaa_k(hm, h_ov, espn_home_k_info)
    ak_sp, ak_tot, ak_note, ak_bak = _resolve_ncaa_k(am, a_ov, espn_away_k_info)
    kicker_home_edge = round(hk_sp - ak_sp, 2)
    kicker_tot_delta = round(hk_tot + ak_tot, 2)

    # ==========================================================================
    # LAYER 1A: PURE SPORT PHYSICS TOTAL BASE (COMPUTED FIRST -- 100% VEGAS-FREE!)
    #   v1.3.1: Tiered Fibonacci-of-Pi per-starter opt-out/injury totals (Offense -, Defense +)
    # ==========================================================================
    lg_tot = float(ncaa_state.get("lg_tot") or 51.5)
    bt = lg_tot / 2.0
    sc_dev = (hm["adj_off_ppg"] - bt) + (am["adj_def_ppg"] - bt) + (am["adj_off_ppg"] - bt) + (hm["adj_def_ppg"] - bt)
    avg_matchup_pace = clamp((float(hm.get("pace_pg", 68.5) or 68.5) + float(am.get("pace_pg", 68.5) or 68.5)) / 2.0, 56.0, 82.0)
    pace_adj = clamp((avg_matchup_pace / 68.5 - 1.0) * lg_tot * 0.30, -3.5, 3.5)
    both_svc = (hc in SERVICE_ACADEMY_CODES and ac in SERVICE_ACADEMY_CODES)
    one_svc = (hc in SERVICE_ACADEMY_CODES or ac in SERVICE_ACADEMY_CODES)
    run_bleed = -5.5 if both_svc else (-1.5 if one_svc else 0.0)
    wx_drag = float(wx.get("smooth_wind_drag", smooth_wind_drag(is_dome, wx.get("wind_mph", eff_w), wx.get("wind_gusts_mph", eff_w), wx.get("precipitation", 0.0), sh_mult, wx.get("weather_code", 0), wx.get("snowfall", 0.0))))
    has_backup_qb = (eff_home_qb <= -2.0) or (eff_away_qb <= -2.0)
    if is_dome:
        wx_drag = 0.0 if has_backup_qb else max(1.40, wx_drag)
    qb_tot_drag = 0.65 * (min(0.0, eff_home_qb) + min(0.0, eff_away_qb)) + 0.30 * (max(0.0, eff_home_qb) + max(0.0, eff_away_qb))
    h_tot_ov = calc_ncaa_optout_fib_pi_total(h_ov, fallback_optout_pts=h_optout_pts, fade_mult=h_fade)
    a_tot_ov = calc_ncaa_optout_fib_pi_total(a_ov, fallback_optout_pts=a_optout_pts, fade_mult=a_fade)
    optout_tot_drag = round(clamp(h_tot_ov + a_tot_ov, -6.5, 6.5), 2)
    fair_tot = round(clamp(lg_tot + 0.72 * sc_dev + pace_adj + run_bleed + wx_drag + elev["tot_drag"] + qb_tot_drag + optout_tot_drag, 30.0, 78.0) + kicker_tot_delta, 1)

    # ==========================================================================
    # LAYER 1B: PURE SPORT PHYSICS SPREAD CORE (C4 -- 100% ZERO VEGAS ODDS/VIG!)
    #   v1.3.0: Opponent-adjusted L4 team form (22% tilt for gp >= 6, capped +/-4.5 pts)
    #           + live matchup pace EPA scaling + pure-L1 low-total margin compression
    # ==========================================================================
    h_gp = int(hm.get("gp", 0) or 0)
    a_gp = int(am.get("gp", 0) or 0)
    h_pwr_base = float(hm["power_pts"])
    a_pwr_base = float(am["power_pts"])
    h_pwr_l4 = float(hm["l4_power_pts"]) if (h_gp >= 6 and hm.get("l4_power_pts") is not None) else h_pwr_base
    a_pwr_l4 = float(am["l4_power_pts"]) if (a_gp >= 6 and am.get("l4_power_pts") is not None) else a_pwr_base
    l4_form_home_pts = round(clamp(0.22 * ((h_pwr_l4 - h_pwr_base) - (a_pwr_l4 - a_pwr_base)), -4.5, 4.5), 2)

    ridge_home_margin = (h_pwr_base - a_pwr_base) + l4_form_home_pts + hfa + tz_home_pts - elev["psi_elev"]
    has_epa = (hm.get("adj_net_epa") is not None and am.get("adj_net_epa") is not None)
    if has_epa:
        h_epa_base = float(hm["adj_net_epa"])
        a_epa_base = float(am["adj_net_epa"])
        h_epa_eff = (0.78 * h_epa_base + 0.22 * float(hm["l4_adj_net_epa"])) if (h_gp >= 6 and hm.get("l4_adj_net_epa") is not None) else h_epa_base
        a_epa_eff = (0.78 * a_epa_base + 0.22 * float(am["l4_adj_net_epa"])) if (a_gp >= 6 and am.get("l4_adj_net_epa") is not None) else a_epa_base
        epa_home_margin = (h_epa_eff - a_epa_eff) * avg_matchup_pace + hfa + tz_home_pts - elev["psi_elev"]
    else:
        epa_home_margin = ridge_home_margin
    c2_home_margin = (0.55 * ridge_home_margin + 0.45 * epa_home_margin) if has_epa else ridge_home_margin

    # Trench + Special Teams Core (23-Yr & Post-NIL Era-Invariant Signals)
    stuff_diff = float(hm.get("stuff_rate_net", 0.0) or 0.0) - float(am.get("stuff_rate_net", 0.0) or 0.0)
    line_yds_diff = float(hm.get("line_yds_net", 0.0) or 0.0) - float(am.get("line_yds_net", 0.0) or 0.0)
    rush_epa_diff = float(hm.get("rush_epa_net", 0.0) or 0.0) - float(am.get("rush_epa_net", 0.0) or 0.0)
    st_epa_diff = float(hm.get("st_epa_pg", 0.0) or 0.0) - float(am.get("st_epa_pg", 0.0) or 0.0)

    trench_pts = (
        clamp(stuff_diff * 14.0, -2.5, 2.5)
        + clamp(line_yds_diff * 1.40, -2.0, 2.0)
        + clamp(rush_epa_diff * 4.50, -1.5, 1.5)
    )
    st_pts = clamp(st_epa_diff * 0.45, -1.5, 1.5)
    trench_st_home = round(0.55 * trench_pts + st_pts, 2)

    # Dynamic Talent Prior + Portal-Damped (0.35x) Returning Production Prior
    wk_prior_w = 1.00 if game_wk <= 4 else (0.60 if game_wk <= 7 else 0.30)
    tal_diff = float(hm.get("talent_composite", 650.0)) - float(am.get("talent_composite", 650.0))
    ret_diff = float(hm.get("returning_all", 0.58)) - float(am.get("returning_all", 0.58))
    talent_prior_pts = round(clamp(tal_diff * 0.014, -6.0, 6.0) * wk_prior_w, 2)
    ret_prior_pts = round(clamp(ret_diff * 3.5, -2.0, 2.0) * 0.35 * wk_prior_w, 2)

    # Full Pure Layer-1 C4 Margin & Fair Home Spread (Pre-Roster & Post-Roster explicitly tracked!)
    low_tot_comp_mult = round(clamp(fair_tot / max(38.0, lg_tot), 0.82, 1.00), 4) if fair_tot < lg_tot else 1.0
    verified_roster_home = round(qb_inj_home_edge + optout_home_edge + kicker_home_edge, 2)
    pre_roster_c4_margin = (c2_home_margin + trench_st_home + talent_prior_pts + ret_prior_pts) * low_tot_comp_mult
    pre_roster_fair_home_c4 = round(-pre_roster_c4_margin, 2)
    c4_home_margin = pre_roster_c4_margin + verified_roster_home
    fair_home_c4 = round(-c4_home_margin, 2)
    c4_edge_home = round(float(vegas_home_sp) - fair_home_c4, 2)

    # ==========================================================================
    # LAYER 2: CALIBRATED MARKET-RESIDUAL SCORE (C8) + TIGHTENED BADGE WATERFALL
    # ==========================================================================
    h_qbr = float((hm.get("qb") or {}).get("adj_qbr", (hm.get("qb") or {}).get("starter_100", 55.0)))
    a_qbr = float((am.get("qb") or {}).get("adj_qbr", (am.get("qb") or {}).get("starter_100", 55.0)))
    surge_diff = float(hm.get("recent_surge", 0.0) or 0.0) - float(am.get("recent_surge", 0.0) or 0.0)

    # Only add unpriced portion of verified_roster_home in C8 so we NEVER double-count opt-outs Vegas already moved for!
    if verified_roster_home < 0.0:
        unpriced_roster_home = min(0.0, max(verified_roster_home, c4_edge_home))
    elif verified_roster_home > 0.0:
        unpriced_roster_home = max(0.0, min(verified_roster_home, c4_edge_home))
    else:
        unpriced_roster_home = 0.0

    c8_residual_home = (
        C8_RESIDUAL_WEIGHTS["c4_pure_edge_home"] * clamp(c4_edge_home, -14.0, 14.0)
        + C8_RESIDUAL_WEIGHTS["talent_diff_home"] * clamp(tal_diff, -450.0, 450.0)
        + C8_RESIDUAL_WEIGHTS["returning_all_diff_home"] * clamp(ret_diff, -0.50, 0.50)
        + C8_RESIDUAL_WEIGHTS["pre_stuff_diff_home"] * clamp(stuff_diff, -0.15, 0.15)
        + C8_RESIDUAL_WEIGHTS["pre_line_yds_diff_home"] * clamp(line_yds_diff, -1.5, 1.5)
        + C8_RESIDUAL_WEIGHTS["pre_st_epa_diff_home"] * clamp(st_epa_diff, -3.0, 3.0)
        + C8_RESIDUAL_WEIGHTS["pre_qb_qbr_diff_home"] * clamp(h_qbr - a_qbr, -35.0, 35.0)
        + C8_RESIDUAL_WEIGHTS["pre_recent_surge_diff"] * clamp(surge_diff, -20.0, 20.0)
        + C8_RESIDUAL_WEIGHTS["elev_psi"] * elev["psi_elev"]
        + C8_RESIDUAL_WEIGHTS["rest_diff_home"] * clamp(float(rest_diff or 0), -10.0, 10.0)
        + C8_RESIDUAL_WEIGHTS["is_conf_game"] * (1.0 if is_conf_game else 0.0)
        + C8_RESIDUAL_WEIGHTS["neutral_site"] * (1.0 if neutral else 0.0)
        + 0.60 * unpriced_roster_home
    )
    c8_edge_home = round(clamp(c8_residual_home, -9.0, 9.0), 2)
    fair_home_c8 = round(float(vegas_home_sp) - c8_edge_home, 2)

    c8_pick_home = c8_edge_home >= 0.0
    c8_gap = round(abs(c8_edge_home), 2)
    c8_pick_line = float(vegas_home_sp) if c8_pick_home else -float(vegas_home_sp)
    c8_is_dog = c8_pick_line > 0.0
    c8_is_road_dog = bool(c8_is_dog and (not c8_pick_home))
    c8_trench_side = round(trench_st_home if c8_pick_home else -trench_st_home, 2)

    c4_pick_home = c4_edge_home >= 0.0
    c4_gap = round(abs(c4_edge_home), 2)
    c4_signed_on_c8 = round(c4_edge_home if c8_pick_home else -c4_edge_home, 2)
    dual_agree = (c4_pick_home == c8_pick_home)

    # Exact LCD Physical & Situational Factors (1:1 with 23-Year Zero-Leakage LCD Discovery Report)
    side_stuff = stuff_diff if c8_pick_home else -stuff_diff
    side_lyds = line_yds_diff if c8_pick_home else -line_yds_diff
    side_st_epa = st_epa_diff if c8_pick_home else -st_epa_diff
    side_qbr = (h_qbr - a_qbr) if c8_pick_home else (a_qbr - h_qbr)
    side_tal = tal_diff if c8_pick_home else -tal_diff
    h_stk = int(hm.get("signed_streak", 0) or 0)
    a_stk = int(am.get("signed_streak", 0) or 0)
    c8_streak_diff = (h_stk - a_stk) if c8_pick_home else (a_stk - h_stk)
    c4_streak_diff = (h_stk - a_stk) if c4_pick_home else (a_stk - h_stk)
    c4_pick_line = float(vegas_home_sp) if c4_pick_home else -float(vegas_home_sp)
    c4_is_dog = c4_pick_line > 0.0

    trench_pos = bool(side_stuff > 0.02 and side_lyds > 0.25)
    both_unranked = bool(int(home_rank or 99) > 25 and int(away_rank or 99) > 25 and not is_top25)
    n_pillars = (
        int(c4_signed_on_c8 >= 2.0)
        + int(side_stuff > 0.02)
        + int(side_lyds > 0.25)
        + int(side_st_epa > 0.05)
        + int(side_qbr > 5.0)
        + int(side_tal > 40.0)
    )

    div_cap_c4 = DIV_CAP_TOP25_SP if is_top25 else DIV_CAP_UNRANKED_SP
    is_div = bool((c4_gap > div_cap_c4 and c8_gap > 3.5) or c8_gap > DIV_CAP_C8_SP)

    # Non-CFP Bowl Underdog Guard (1:1 parity with scraper.py: HC departed, QB1 <= -1.5, >= 2 opt-outs, or opt-outs <= -1.50)
    pick_ov = h_ov if c8_pick_home else a_ov
    bowl_dog_guard = bool(
        is_non_cfp_bowl and c8_is_dog and (
            bool(pick_ov.get("hc_changed"))
            or float(pick_ov.get("qb_delta_pts", 0.0) or 0.0) <= -1.5
            or int(pick_ov.get("non_qb_optout_count", 0) or 0) >= 2
            or float(pick_ov.get("roster_optout_pts", 0.0) or 0.0) <= -1.50
        )
    )

    sp_is_diamond = False
    sp_is_gold_mine = False
    sp_gold_mine_tier, sp_gold_mine_label, sp_gold_mine_meta = "", "", None
    sp_is_apex_stack = False
    sp_apex_tier, sp_apex_label, sp_apex_meta, sp_apex_layers = "", "", None, 0
    use_c4_as_primary = False
    sp_conv_tier, sp_conv_label = "TEASE", ""
    sp_eb_key = "FULL_BOARD"

    if is_div:
        sp_tier = "DIVERGENCE"
        sp_conv_tier, sp_conv_label = "DIVERGENCE", f"Market Divergence (C4 {c4_gap:.1f} / C8 {c8_gap:.1f})"
    elif abs(float(vegas_home_sp)) > BLOWOUT_SMASH_CAP:
        sp_tier = "TOO_CLOSE"
        sp_conv_tier, sp_conv_label = "BLOWOUT_CAP", "Blowout Cap (>21.5)"
    elif is_ny6_cfp:
        sp_tier = "TOO_CLOSE"
        sp_conv_tier, sp_conv_label = "NY6_CFP_GUARD", "[GUARD] NY6/CFP Spread Quarantine"
    elif bowl_dog_guard:
        sp_tier = "TOO_CLOSE"
        sp_conv_tier, sp_conv_label = "BOWL_DOG_GUARD", "[GUARD] Non-CFP Bowl Portal/HC Veto"
    elif (not is_bowl) and (not is_conf_champ) and ((a_stk if c8_pick_home else h_stk) >= 3) and ((h_stk if c8_pick_home else a_stk) <= 1):
        sp_tier = "TOO_CLOSE"
        _opp_hot_stk = a_stk if c8_pick_home else h_stk
        _pick_cold_stk = h_stk if c8_pick_home else a_stk
        sp_conv_tier, sp_conv_label = "FIGHT_HOT_VETO", f"[GUARD] Fight-Hot Streak Veto (Opp {_opp_hot_stk}W vs {_pick_cold_stk:+d})"
    # --- TIER 0: [APEX STACK] + [GOLD MINE] CONFERENCE CHAMPIONSHIP CONVERGED SMASH (8-2 / 80.0% STRAIGHT | n=10 | EB 54.9%) ---
    elif regime == "CONF_CHAMP" and c4_gap >= 3.50:
        sp_tier, sp_is_diamond, sp_is_gold_mine, use_c4_as_primary = "SMASH", True, True, True
        sp_gold_mine_tier = "GOLD_MINE_CONF_CHAMP"
        _cc_sub = "Fav 4-0" if (not c4_is_dog) else "8-2 CC"
        sp_gold_mine_label = f"[GOLD MINE] CONF CHAMP SMASH ({_cc_sub} | 80.0% | n=10 | EB 54.9%)"
        sp_gold_mine_meta = dict(GOLD_MINE_META_NCAA["GOLD_MINE_CONF_CHAMP"])
        sp_is_apex_stack = True
        sp_apex_tier = "APEX_NCAA_CONF_CHAMP"
        sp_apex_layers = 4
        sp_apex_label = f"[APEX STACK 4L] CONF CHAMP ({_cc_sub} | 80.0% | EB 54.9%)"
        sp_apex_meta = dict(APEX_STACK_META_NCAA["APEX_NCAA_CONF_CHAMP"])
        sp_conv_tier = "GOLD_MINE_CONF_CHAMP"
        sp_conv_label = sp_gold_mine_label
        sp_eb_key = "GOLD_MINE_CONF_CHAMP"
    # --- v1.2.0 BREAD-AND-BUTTER SPREAD SMASH (65.0% Post-NIL / 66.7% HO / 5/5 Post-NIL yrs!) ---
    # Retired dead Post-NIL bleeders: DIAMOND_HOT_DOG (45.3% Post-NIL, 0/5y), DIAMOND_CORE_SHORT_DOG (46.7% Full),
    # DIAMOND_TRENCH_SHORT_DOG (47.4% Post-NIL), SNIPESHOT_UNRK_SHORT_DOG (41.7% Post-NIL / 30.0% HO).
    elif regime == "W1_4_EARLY" and c8_is_dog and c8_pick_line >= 10.5 and c8_gap >= 1.50 and c4_signed_on_c8 >= 2.50:
        sp_tier, sp_is_diamond = "SMASH", True
        sp_conv_tier = "DIAMOND_EARLY_BIG_DOG"
        sp_conv_label = f"[DIAMOND] W1-4 BIG DOG (Dual C8 {c8_gap:.1f} / L1 {c4_signed_on_c8:.1f} | 83.3% Post-NIL)"
        sp_eb_key = "DIAMOND_EARLY_BIG_DOG"
    elif c8_is_road_dog and both_unranked and c8_gap >= 1.50 and c4_signed_on_c8 >= 2.50:
        sp_tier, sp_is_diamond = "SMASH", True
        sp_conv_tier = "DIAMOND_UNRK_ROAD_DOG"
        sp_conv_label = f"[DIAMOND] UNRANKED ROAD DOG (Dual {c8_gap:.1f}/{c4_signed_on_c8:.1f} | 64.4% Post-NIL)"
        sp_eb_key = "DIAMOND_UNRK_ROAD_DOG"
    elif c8_is_dog and c8_gap >= 2.00 and c4_signed_on_c8 >= 3.00 and n_pillars >= 4:
        sp_tier, sp_is_diamond = "SMASH", True
        sp_conv_tier = "SNIPESHOT_4PILLAR_DOG"
        sp_conv_label = f"[DIAMOND] 4-PILLAR DOG (Dual {c8_gap:.1f}/{c4_signed_on_c8:.1f} | 80.0% Post-NIL)"
        sp_eb_key = "SNIPESHOT_4PILLAR_DOG"
    elif c8_is_dog and c8_gap >= 1.50 and trench_pos:
        sp_tier = "SMASH"
        sp_conv_tier = "SNIPESHOT_TRENCH_DOG"
        sp_conv_label = f"[SNIPESHOT] TRENCH DOG (C8 {c8_gap:.1f} + Stuff/LYds | 63.6% Post-NIL)"
        sp_eb_key = "SNIPESHOT_TRENCH_DOG"
    else:
        sp_tier = "TOO_CLOSE"

    fair_home_sp = fair_home_c4 if use_c4_as_primary else fair_home_c8
    net_home_edge = round(float(vegas_home_sp) - fair_home_sp, 2)
    pick_home = net_home_edge >= 0.0
    pick_team = hc if pick_home else ac
    pick_line = float(vegas_home_sp) if pick_home else -float(vegas_home_sp)
    pick_fair = round(fair_home_sp if pick_home else -fair_home_sp, 2)
    sp_gap = round(abs(net_home_edge), 2)

    sp_prob_raw = win_prob(sp_gap, K_NCAA_SP, platt_lambda=1.0)
    sp_prob_cal = win_prob(sp_gap, K_NCAA_SP, platt_lambda=LAMBDA_OOS_NCAA_SP)
    sp_eb_prof = NCAA_EB_PROFILES.get(sp_eb_key, NCAA_EB_PROFILES["FULL_BOARD"])
    sp_prob = max(sp_prob_cal, sp_eb_prof["eb_mean"]) if sp_tier == "SMASH" else sp_prob_cal
    sp_ev = ev_pct(sp_prob, -110)

    # ==========================================================================
    # TOTALS BLOCK-3 WATERFALL (Uses Layer-1A Pure fair_tot Computed Above)
    # ==========================================================================
    tot_edge_over = round(fair_tot - float(vegas_tot), 2)
    tot_gap = round(abs(tot_edge_over), 2)
    t_is_over = tot_edge_over >= 0.0

    under_triggers, over_triggers = [], []
    if (not is_dome) and (eff_w >= 15.0 or heavy_storm_diamond_ok):
        is_gale_wind = (eff_w >= 18.0)
        is_diamond_wx = (is_gale_wind or heavy_storm_diamond_ok)
        _wx_cc = wx.get("weather_crosscheck") if isinstance(wx.get("weather_crosscheck"), dict) else {}
        _metar_ok = str(_wx_cc.get("metar_status") or "").startswith("CONFIRMED_")
        _metar_tag = " METAR" if _metar_ok else ""
        if is_gale_wind and heavy_storm_diamond_ok:
            wx_lbl = f"[DIAMOND] Gale Storm UNDER ({eff_w:.0f}mph{_metar_tag})"
        elif is_gale_wind:
            wx_lbl = f"[DIAMOND] Gale Wind UNDER ({eff_w:.0f}mph)"
        elif heavy_storm_diamond_ok:
            wx_lbl = f"[DIAMOND] Heavy Storm UNDER (Rain/{eff_w:.0f}mph{_metar_tag})"
        else:
            wx_lbl = f"[SNIPESHOT] Wind UNDER ({eff_w:.0f}mph)"
        under_triggers.append(("X1_WIND_UNDER", wx_lbl, is_diamond_wx, "TOTALS_DIAMOND_WIDE" if is_diamond_wx else "TOTALS_SMASH"))
    # v1.2.0 BREAD-AND-BUTTER TOTALS PRUNE (58.3% Full / 57.4% Post-NIL | Retired TT5_OVER_GAP3 -16.7u & TT6_WIDE_GAP -12.4u!)
    # Also enforces Total Environment Conflict Guard (blocks Overs into high-wind/cold/service-academy/high-line >=60 grind signals).
    _tot_over_conflict = bool(((not is_dome) and (eff_w >= 14.0 or float(wx.get("temperature_f", 60.0) or 60.0) <= 38.0)) or one_svc or float(vegas_tot) >= 60.0)
    if regime == "W1_4_EARLY" and 2.50 <= tot_gap <= DIV_CAP_TOTAL:
        if t_is_over and (not heavy_storm) and (not _tot_over_conflict):
            over_triggers.append(("TT1_EARLY_W1_4", f"[DIAMOND] Early W1-4 OVER (+{tot_gap:.1f} | 58.9%)", True, "TOTALS_DIAMOND_EARLY"))
        elif not t_is_over:
            under_triggers.append(("TT1_EARLY_W1_4", f"[DIAMOND] Early W1-4 UNDER (-{tot_gap:.1f} | 58.9%)", True, "TOTALS_DIAMOND_EARLY"))
    if (not t_is_over) and elev["zone"] >= 7 and float(elev.get("tot_drag", 0.0) or 0.0) < 0.0 and 2.00 <= tot_gap <= DIV_CAP_TOTAL:
        under_triggers.append(("TT4_ALT_Z7_UNDER", f"[DIAMOND] Alt Z{elev['zone']} UNDER (-{tot_gap:.1f} | 58.0%)", True, "TOTALS_SMASH"))
    # TT2_HIGH_TOT_UNDER (53.1%) retired in v1.1 LCD tightness pass

    tot_is_diamond = False
    tot_conv_tier, tot_conv_label = "TEASE", ""
    tot_eb_key = "FULL_BOARD"
    if under_triggers and not over_triggers:
        tot_dir = "U"
        if fair_tot >= float(vegas_tot):
            fair_tot = round(float(vegas_tot) - 2.0, 1)
            tot_gap = 2.0
        tot_is_diamond = any(x[2] for x in under_triggers)
        tot_conv_tier = under_triggers[0][0]
        tot_conv_label = " + ".join(x[1] for x in under_triggers[:2])
        tot_eb_key = under_triggers[0][3]
        raw_tot_smash = True
    elif over_triggers and not under_triggers:
        tot_dir = "O"
        tot_is_diamond = any(x[2] for x in over_triggers)
        tot_conv_tier = over_triggers[0][0]
        tot_conv_label = " + ".join(x[1] for x in over_triggers[:2])
        tot_eb_key = over_triggers[0][3]
        raw_tot_smash = True
    elif under_triggers and over_triggers:
        tot_dir = "U" if fair_tot < float(vegas_tot) else "O"
        tot_conv_tier, tot_conv_label = "CONFLICT_CANCEL", "Conflicting O/U Triggers (Skipped)"
        raw_tot_smash = False
    else:
        tot_dir = "U" if fair_tot < float(vegas_tot) else "O"
        raw_tot_smash = False

    tot_prob_raw = win_prob(tot_gap, K_NCAA_TOT, platt_lambda=1.0)
    tot_prob_cal = win_prob(tot_gap, K_NCAA_TOT, platt_lambda=LAMBDA_OOS_NCAA_TOT)
    tot_eb_prof = NCAA_EB_PROFILES.get(tot_eb_key, NCAA_EB_PROFILES["FULL_BOARD"])
    tot_prob = max(tot_prob_cal, tot_eb_prof["eb_mean"]) if raw_tot_smash else tot_prob_cal
    tot_ev = ev_pct(tot_prob, -110)
    _eff_tot_div_cap = 10.5 if (raw_tot_smash and tot_conv_tier == "X1_WIND_UNDER") else DIV_CAP_TOTAL
    tot_tier = "DIVERGENCE" if tot_gap > _eff_tot_div_cap else ("SMASH" if raw_tot_smash else "TOO_CLOSE")

    h_qb, a_qb = hm.get("qb") or {}, am.get("qb") or {}
    home_ranked_dog = bool(int(home_rank or 99) <= 25 and int(away_rank or 99) > 25 and float(vegas_home_sp) > 0.0)
    away_ranked_dog = bool(int(away_rank or 99) <= 25 and int(home_rank or 99) > 25 and float(vegas_home_sp) < 0.0)

    # Read-Only Stage-2 Decision Inspector Additive Signal Waterfall (ZERO effect on fair lines, probs, or badges)
    _ncaa_base_ridge_home = round(h_pwr_base - a_pwr_base, 2)
    _ncaa_base_epa_home = round((h_epa_eff - a_epa_eff) * avg_matchup_pace, 2) if has_epa else _ncaa_base_ridge_home
    _ncaa_c2_core_no_env = round(c2_home_margin - (hfa + tz_home_pts - elev["psi_elev"]), 2)
    _ncaa_low_tot_comp_pts = round(pre_roster_c4_margin - (c2_home_margin + trench_st_home + talent_prior_pts + ret_prior_pts), 2)
    _c4_items = [
        ("c2_power_epa", "55% Ridge + 45% EPA Power Core", _ncaa_c2_core_no_env, "base"),
        ("hfa_env", "Home Field / Travel / M11 Altitude", round(hfa + tz_home_pts - elev["psi_elev"], 2), "context"),
        ("trench_st", "Trench (Stuff/LYds/Rush) + Special Teams", round(trench_st_home, 2), "matchup"),
        ("priors", "Talent Composite + Damped Returning Prior", round(talent_prior_pts + ret_prior_pts, 2), "base"),
        ("low_tot_comp", "Low-Total Margin Compression", _ncaa_low_tot_comp_pts, "context"),
        ("verified_roster", "Verified QB / Portal Opt-Outs / Kicker", round(verified_roster_home, 2), "roster"),
    ]
    _c4_rem = round((-fair_home_c4) - sum(x[2] for x in _c4_items), 2)
    if abs(_c4_rem) >= 0.02:
        _c4_items.append(("clamp_rem", "Rounding Remainder", _c4_rem, "meta"))

    _c8_c4_pts = round(C8_RESIDUAL_WEIGHTS["c4_pure_edge_home"] * clamp(c4_edge_home, -14.0, 14.0), 2)
    _c8_tal_pts = round(C8_RESIDUAL_WEIGHTS["talent_diff_home"] * clamp(tal_diff, -450.0, 450.0), 2)
    _c8_ret_pts = round(C8_RESIDUAL_WEIGHTS["returning_all_diff_home"] * clamp(ret_diff, -0.50, 0.50), 2)
    _c8_tr_pts = round(
        C8_RESIDUAL_WEIGHTS["pre_stuff_diff_home"] * clamp(stuff_diff, -0.15, 0.15)
        + C8_RESIDUAL_WEIGHTS["pre_line_yds_diff_home"] * clamp(line_yds_diff, -1.5, 1.5), 2
    )
    _c8_st_pts = round(C8_RESIDUAL_WEIGHTS["pre_st_epa_diff_home"] * clamp(st_epa_diff, -3.0, 3.0), 2)
    _c8_qb_pts = round(C8_RESIDUAL_WEIGHTS["pre_qb_qbr_diff_home"] * clamp(h_qbr - a_qbr, -35.0, 35.0), 2)
    _c8_srg_pts = round(C8_RESIDUAL_WEIGHTS["pre_recent_surge_diff"] * clamp(surge_diff, -20.0, 20.0), 2)
    _c8_sit_pts = round(
        C8_RESIDUAL_WEIGHTS["elev_psi"] * elev["psi_elev"]
        + C8_RESIDUAL_WEIGHTS["rest_diff_home"] * clamp(float(rest_diff or 0), -10.0, 10.0)
        + C8_RESIDUAL_WEIGHTS["is_conf_game"] * (1.0 if is_conf_game else 0.0)
        + C8_RESIDUAL_WEIGHTS["neutral_site"] * (1.0 if neutral else 0.0), 2
    )
    _c8_ros_pts = round(0.60 * unpriced_roster_home, 2)
    _c8_items = [
        ("c8_c4_edge", "Layer-1 C4 Divergence vs Market", _c8_c4_pts, "base"),
        ("c8_talent_ret", "Talent Composite & Returning Prod", round(_c8_tal_pts + _c8_ret_pts, 2), "base"),
        ("c8_trench_st", "Stuff Rate / Line Yds / ST Residual", round(_c8_tr_pts + _c8_st_pts, 2), "matchup"),
        ("c8_qb_surge", "Entering QB QBR & L3 Margin Surge", round(_c8_qb_pts + _c8_srg_pts, 2), "matchup"),
        ("c8_situational", "Altitude / Rest / Conf / Neutral", _c8_sit_pts, "context"),
        ("c8_unpriced_roster", "Unpriced Verified Roster / Opt-Out", _c8_ros_pts, "roster"),
    ]
    _c8_rem = round(c8_edge_home - sum(x[2] for x in _c8_items), 2)
    if abs(_c8_rem) >= 0.02:
        _c8_items.append(("clamp_rem", "Residual Cap / Rounding Remainder", _c8_rem, "meta"))

    _ncaa_tot_items = [
        ("tot_scoring", "SOS Off/Def Scoring Dev (0.72x)", round(0.72 * sc_dev, 2), "base"),
        ("tot_pace", "Matchup Pace Adjustment", round(pace_adj, 2), "pace"),
        ("tot_svc", "Service Academy Clock Bleed", round(run_bleed, 2), "context"),
        ("tot_wx", "Kickoff Weather / Dome Drag", round(wx_drag, 2), "weather"),
        ("tot_elev", "M11 Mountain Altitude Drag", round(elev["tot_drag"], 2), "context"),
        ("tot_qb", "Verified QB Injury Total Shift", round(qb_tot_drag, 2), "roster"),
        ("tot_optout", "Tiered Fib-of-Pi Opt-Out Shift", round(optout_tot_drag, 2), "roster"),
        ("tot_kicker", "Kicker P3 Net-Replacement", round(kicker_tot_delta, 2), "roster"),
    ]
    _ncaa_tot_rem = round((fair_tot - lg_tot) - sum(x[2] for x in _ncaa_tot_items), 2)
    if abs(_ncaa_tot_rem) >= 0.02:
        _ncaa_tot_items.append(("clamp_trig_rem", "Trigger Floor / Bounds Remainder", _ncaa_tot_rem, "meta"))

    _ncaa_signal_breakdown = {
        "spread": {
            "anchor_mode": "PURE_L1_C4" if use_c4_as_primary else "C8_VEGAS_RESIDUAL",
            "anchor_val": 0.0 if use_c4_as_primary else round(float(vegas_home_sp), 2),
            "primary_core": "C4_PURE" if use_c4_as_primary else "C8_RESIDUAL",
            "fair_home_sp": fair_home_sp,
            "vegas_home_sp": round(float(vegas_home_sp), 2),
            "sign_note": "Positive pts favor HOME (fair_home_sp = anchor_val - sum(items))",
            "items": [{"id": i, "label": l, "pts": p, "group": g} for i, l, p, g in (_c4_items if use_c4_as_primary else _c8_items)],
            "c4_pure_items": [{"id": i, "label": l, "pts": p, "group": g} for i, l, p, g in _c4_items],
        },
        "total": {
            "anchor_mode": "PURE_L1_LEAGUE_BASE",
            "anchor_val": round(lg_tot, 2),
            "fair_tot": fair_tot,
            "vegas_tot": round(float(vegas_tot), 2),
            "sign_note": "Positive pts push fair_tot OVER lg_tot (anchor_val + sum(items) == fair_tot)",
            "items": [{"id": i, "label": l, "pts": p, "group": g} for i, l, p, g in _ncaa_tot_items],
        },
    }

    return {
        "league": "NCAA", "engine_version": ENGINE_VERSION_NCAA,
        "ncaa_regime": regime, "week": game_wk,
        "away": ac, "home": hc, "neutral": neutral,
        "fair_home_sp": fair_home_sp, "fair_home_c4": fair_home_c4, "fair_home_c8": fair_home_c8,
        "vegas_home_sp": float(vegas_home_sp),
        "sp_pick": f"{pick_team} {pick_line:+.1f}", "pick_fair": pick_fair, "sp_gap": sp_gap,
        "c4_gap": c4_gap, "c8_gap": c8_gap, "dual_core_agree": dual_agree,
        "sp_tier": sp_tier, "sp_is_diamond": sp_is_diamond,
        "sp_is_gold_mine": sp_is_gold_mine, "sp_gold_mine_tier": sp_gold_mine_tier,
        "sp_gold_mine_label": sp_gold_mine_label, "sp_gold_mine_meta": sp_gold_mine_meta,
        "sp_is_apex_stack": sp_is_apex_stack, "sp_apex_tier": sp_apex_tier,
        "sp_apex_label": sp_apex_label, "sp_apex_meta": sp_apex_meta, "sp_apex_layers": sp_apex_layers,
        "sp_conv_tier": sp_conv_tier, "sp_conv_label": sp_conv_label,
        "sp_win_prob": round(sp_prob, 4), "sp_ev_pct": sp_ev,
        "sp_eb_mean": sp_eb_prof["eb_mean"], "sp_eb_cap_mult": sp_eb_prof["cap_mult"],
        "sp_platt_lambda": LAMBDA_OOS_NCAA_SP,
        "divergence_quarantined": is_div, "top25_spread_quarantined": bool(is_top25 and is_div),
        "ny6_cfp_guard": is_ny6_cfp, "bowl_dog_guard": bowl_dog_guard, "fight_hot_veto": (sp_conv_tier == "FIGHT_HOT_VETO"),
        "home_ranked_dog_only": home_ranked_dog, "away_ranked_dog_only": away_ranked_dog,
        "trench_st_home": trench_st_home,
        "fair_tot": fair_tot, "vegas_tot": float(vegas_tot),
        "tot_pick": f"{tot_dir} {vegas_tot}", "tot_tier": tot_tier,
        "tot_is_diamond": tot_is_diamond,
        "tot_conv_tier": tot_conv_tier, "tot_conv_label": tot_conv_label,
        "tot_win_prob": round(tot_prob, 4), "tot_ev_pct": tot_ev,
        "tot_eb_mean": tot_eb_prof["eb_mean"], "tot_eb_cap_mult": tot_eb_prof["cap_mult"],
        "tot_platt_lambda": LAMBDA_OOS_NCAA_TOT,
        "tot_divergence_quarantined": (tot_tier == "DIVERGENCE"),
        "k_ml": K_NCAA_ML,
        "ml_home_prob": round(ml_win_prob(-fair_home_c8), 4),
        "ml_away_prob": round(1.0 - ml_win_prob(-fair_home_c8), 4),
        "lg_tot": lg_tot, "smooth_wind_drag": wx_drag, "heavy_storm": heavy_storm,
        "wx_tag": "DOME" if is_dome else f"{int(round(temp_f))}F/{eff_w:.0f}mph",
        "elev_1q_signal": elev["q1_signal"],
        "optout_baked_in": True,
        "bowl_overrides": {
            "has_override": bool(h_ov or a_ov),
            "optout_baked_in": True,
            "pre_roster_fair_home_c4": pre_roster_fair_home_c4,
            "post_roster_fair_home_c4": fair_home_c4,
            "home_qb_delta": round(h_qb_ov, 2), "away_qb_delta": round(a_qb_ov, 2),
            "home_optout_pts": round(h_optout_pts, 2), "away_optout_pts": round(a_optout_pts, 2),
            "optout_net_home_spread_shift": round(-optout_home_edge, 2),
            "optout_tot_drag": optout_tot_drag,
            "home_hc_changed": bool(h_ov.get("hc_changed", False)), "away_hc_changed": bool(a_ov.get("hc_changed", False)),
            "home_note": h_ov.get("note", ""), "away_note": a_ov.get("note", ""),
        },
        "ncaa_breakdown": {
            "ncaa_regime": regime,
            "c4_pure_fair_home": fair_home_c4,
            "c8_residual_fair_home": fair_home_c8,
            "l4_form_home_pts": l4_form_home_pts,
            "low_tot_comp_mult": low_tot_comp_mult,
            "avg_matchup_pace": round(avg_matchup_pace, 1),
            "optout_tot_fib_pi": optout_tot_drag,
            "trench_st_home_pts": trench_st_home,
            "trench_pos": trench_pos,
            "n_pillars": n_pillars,
            "streak_diff": c4_streak_diff if use_c4_as_primary else c8_streak_diff,
            "both_unranked": both_unranked,
            "talent_prior_home_pts": talent_prior_pts,
            "returning_prior_home_pts": ret_prior_pts,
            "verified_roster_home_pts": verified_roster_home,
            "qb_inj_home_edge": qb_inj_home_edge,
            "optout_home_diff": round(-optout_home_edge, 2),
            "kicker_home_edge": kicker_home_edge,
            "kicker_tot_delta": kicker_tot_delta,
            "home_kicker_delta": hk_sp, "away_kicker_delta": ak_sp,
            "home_kicker_tot_delta": hk_tot, "away_kicker_tot_delta": ak_tot,
            "home_kicker_note": hk_note, "away_kicker_note": ak_note,
            "home_backup_kicker": hk_bak, "away_backup_kicker": ak_bak,
            "home_txn_notes": list(h_ov.get("txn_notes") or []) + ([f"K: {hk_note}"] if hk_note else []),
            "away_txn_notes": list(a_ov.get("txn_notes") or []) + ([f"K: {ak_note}"] if ak_note else []),
            "home_txn_alert": bool(h_ov.get("txn_notes") or hk_note),
            "away_txn_alert": bool(a_ov.get("txn_notes") or ak_note),
            "sp_is_diamond": sp_is_diamond, "tot_is_diamond": tot_is_diamond,
            "sp_is_gold_mine": sp_is_gold_mine, "sp_gold_mine_tier": sp_gold_mine_tier,
            "sp_gold_mine_label": sp_gold_mine_label, "sp_gold_mine_meta": sp_gold_mine_meta,
            "sp_is_apex_stack": sp_is_apex_stack, "sp_apex_tier": sp_apex_tier,
            "sp_apex_label": sp_apex_label, "sp_apex_layers": sp_apex_layers,
            "sp_conv_tier": sp_conv_tier, "sp_conv_label": sp_conv_label,
            "tot_conv_tier": tot_conv_tier, "tot_conv_label": tot_conv_label,
            "home_qb": f"{h_qb.get('starter', 'Unknown')} (#{h_qb.get('starter_rank') or '--'}/{h_qb.get('pool_size') or '--'} | {h_qb.get('starter_100', 50.0)})",
            "away_qb": f"{a_qb.get('starter', 'Unknown')} (#{a_qb.get('starter_rank') or '--'}/{a_qb.get('pool_size') or '--'} | {a_qb.get('starter_100', 50.0)})",
            "primary_spread_core": "C4_PURE" if use_c4_as_primary else "C8_RESIDUAL",
            "base_ridge_home_pts": _ncaa_base_ridge_home,
            "base_epa_home_pts": _ncaa_base_epa_home,
            "c2_blend_home_pts": round(c2_home_margin, 2),
            "hfa_home_pts": round(hfa, 2),
            "tz_home_pts": round(tz_home_pts, 2),
            "elev_home_pts": round(-elev["psi_elev"], 2),
            "elev_zone": elev["zone"],
            "trench_only_home_pts": round(0.55 * trench_pts, 2),
            "st_only_home_pts": round(st_pts, 2),
            "low_tot_comp_delta_pts": _ncaa_low_tot_comp_pts,
            "c8_c4_edge_pts": _c8_c4_pts,
            "c8_talent_pts": _c8_tal_pts,
            "c8_returning_pts": _c8_ret_pts,
            "c8_trench_pts": _c8_tr_pts,
            "c8_st_pts": _c8_st_pts,
            "c8_qb_qbr_pts": _c8_qb_pts,
            "c8_surge_pts": _c8_srg_pts,
            "c8_situational_pts": _c8_sit_pts,
            "c8_unpriced_roster_pts": _c8_ros_pts,
            "tot_lg_base": round(lg_tot, 2),
            "tot_scoring_dev_pts": round(0.72 * sc_dev, 2),
            "tot_pace_adj_pts": round(pace_adj, 2),
            "tot_run_bleed_pts": round(run_bleed, 2),
            "tot_wx_drag_pts": round(wx_drag, 2),
            "tot_elev_drag_pts": round(elev["tot_drag"], 2),
            "tot_qb_drag_pts": round(qb_tot_drag, 2),
            "tot_optout_drag_pts": round(optout_tot_drag, 2),
            "tot_kicker_delta_pts": round(kicker_tot_delta, 2),
            "signal_breakdown": _ncaa_signal_breakdown,
        },
    }


# ==============================================================================
# 6. COMPREHENSIVE OFFLINE SELF-TEST SUITE (12 ASSERTIONS -- ZERO NETWORK!)
# ==============================================================================
def _run_offline_self_test():
    def _mk_tm(code, name, pwr, epa, stuff=0.0, lyds=0.0, repa=0.0, st=0.0, tal=720.0, bcr=0.45, ret=0.60, off_p=30.0, def_p=22.0, pace=70.0, qbr=72.0, streak=0):
        return {
            "code": code, "name": norm_name(name), "team_id": code, "gp": 9,
            "power_pts": pwr, "rating_100": rating_to_100(pwr),
            "adj_off_ppg": off_p, "adj_def_ppg": def_p, "pace_pg": pace,
            "adj_net_epa": epa, "stuff_rate_net": stuff, "line_yds_net": lyds,
            "rush_epa_net": repa, "st_epa_pg": st, "recent_surge": 1.0, "signed_streak": streak,
            "talent_composite": tal, "blue_chip_ratio": bcr, "returning_all": ret,
            "qb": {"starter": f"{code} QB1", "starter_100": qbr, "adj_qbr": qbr, "starter_rank": 15, "pool_size": 134},
            "kicker": {"starter": f"{code} K1", "p3": 8.0, "games": 9},
        }

    tms = {
        "UGA": _mk_tm("UGA", "Georgia", 18.0, 0.22, stuff=0.08, lyds=0.80, repa=0.10, st=1.5, tal=980.0, bcr=0.78, off_p=35.0, def_p=16.0, streak=2),
        "ALA": _mk_tm("ALA", "Alabama", 15.0, 0.18, stuff=0.04, lyds=0.40, repa=0.06, st=0.8, tal=940.0, bcr=0.72, off_p=33.0, def_p=18.0, streak=1),
        "ISU": _mk_tm("ISU", "Iowa State", 4.5, 0.07, stuff=0.05, lyds=0.50, repa=0.05, st=1.1, tal=710.0, bcr=0.22, off_p=28.0, def_p=20.0, streak=3),
        "KSU": _mk_tm("KSU", "Kansas State", 5.5, 0.06, stuff=-0.02, lyds=-0.20, repa=-0.02, st=-0.4, tal=690.0, bcr=0.20, off_p=27.0, def_p=22.0, streak=0),
        "WYO": _mk_tm("WYO", "Wyoming", -4.0, -0.04, stuff=0.02, lyds=0.10, repa=0.01, st=0.2, tal=540.0, bcr=0.05, off_p=21.0, def_p=24.0, pace=64.0, streak=-1),
        "SJSU": _mk_tm("SJSU", "San Jose State", -3.0, -0.02, stuff=-0.01, lyds=-0.10, repa=-0.01, st=-0.2, tal=530.0, bcr=0.05, off_p=22.0, def_p=25.0, pace=65.0, streak=0),
        "ARMY": _mk_tm("ARMY", "Army", 2.0, 0.04, off_p=27.0, def_p=22.0, pace=60.0),
        "NAVY": _mk_tm("NAVY", "Navy", 1.5, 0.03, off_p=26.0, def_p=23.0, pace=61.0),
    }
    st = {
        "engine_version": ENGINE_VERSION_NCAA, "season": 2026, "max_week": 10, "lg_tot": 52.0,
        "by_code": tms, "by_name": {v["name"]: v for v in tms.values()}, "ranked": list(tms.values()),
        "bowl_overrides": {}, "player_owner_map": {},
    }
    calm_wx = {"is_dome": False, "temperature_f": 62.0, "wind_mph": 5.0, "wind_gusts_mph": 7.0, "precipitation": 0.0}

    # Test 1: v1.2.0 Bread-and-Butter [DIAMOND] 4-PILLAR DOG / [SNIPESHOT] TRENCH DOG (Hot Dog retired after 45.3% Post-NIL bleed!)
    r_dog = evaluate_ncaa_game(st, "KSU", "ISU", vegas_home_sp=+3.0, vegas_tot=49.5, wx_payload=calm_wx, week=9)
    assert r_dog["sp_tier"] == "SMASH" and r_dog["sp_conv_tier"] in ("SNIPESHOT_4PILLAR_DOG", "SNIPESHOT_TRENCH_DOG"), r_dog

    # Test 2: [DIAMOND] SHORT RAW DOG ML & ROAD RAW DOG ML (60.5%-66.7% SU verified!)
    ml_dog = evaluate_ncaa_ml_side(r_dog["fair_home_c8"], r_dog["fair_home_c4"], +3.0, is_away=False, ml_odds=+130, regime="W5_11_CORE")
    assert ml_dog["tier"] == "SMASH" and ml_dog["is_diamond"] is True and ml_dog["conv_tier"] == "DIAMOND_SHORT_RAW_DOG", ml_dog
    ml_rd = evaluate_ncaa_ml_side(fair_home_c8=+1.5, fair_home_c4=+2.5, vegas_home_sp=-2.5, is_away=True, ml_odds=+125, regime="W8")
    assert ml_rd["tier"] == "SMASH" and ml_rd["is_diamond"] is True and ml_rd["conv_tier"] == "DIAMOND_ROAD_DOG_ML_FLIP", ml_rd

    # Test 3: NY6/CFP Spread & ML Quarantine Guard (blocks 40.86% historical trap)
    r_ny6 = evaluate_ncaa_game(st, "KSU", "ISU", vegas_home_sp=+3.0, vegas_tot=49.5, wx_payload=calm_wx, is_bowl=True, is_ny6_cfp=True, neutral=True)
    assert r_ny6["sp_tier"] == "TOO_CLOSE" and r_ny6["sp_conv_tier"] == "NY6_CFP_GUARD"
    ml_ny6 = evaluate_ncaa_ml_side(r_ny6["fair_home_c8"], r_ny6["fair_home_c4"], +3.0, is_away=False, ml_odds=+130, is_ny6_cfp=True)
    assert ml_ny6["tier"] == "TOO_CLOSE" and ml_ny6["conv_tier"] == "NY6_CFP_GUARD"

    # Test 4: [DIAMOND] UNRANKED ROAD DOG (64.4% Post-NIL / 65.7% HO, 5/5y verified!)
    r_unrk_rd = evaluate_ncaa_game(st, "ISU", "KSU", vegas_home_sp=-3.5, vegas_tot=49.5, wx_payload=calm_wx, week=8, home_rank=99, away_rank=99)
    assert r_unrk_rd["sp_tier"] == "SMASH" and r_unrk_rd["sp_is_diamond"] is True and r_unrk_rd["sp_conv_tier"] == "DIAMOND_UNRK_ROAD_DOG", r_unrk_rd

    # Test 5: Standalone Favorites strictly stay TOO_CLOSE (retired 51.8% fav noise)
    r_fav_trap = evaluate_ncaa_game(st, "ALA", "UGA", vegas_home_sp=-4.5, vegas_tot=52.5, wx_payload=calm_wx, week=8, is_conf_game=True)
    assert r_fav_trap["sp_tier"] == "TOO_CLOSE", r_fav_trap

    # Test 6: [DIAMOND] Early W1-4 Totals (60.1% verified)
    r_w2 = evaluate_ncaa_game(st, "ALA", "UGA", vegas_home_sp=-4.5, vegas_tot=45.5, wx_payload=calm_wx, week=2)
    assert r_w2["tot_tier"] == "SMASH" and r_w2["tot_is_diamond"] is True and "TT1_EARLY_W1_4" in r_w2["tot_conv_tier"]

    # Test 7: Altitude Zone 7+ Under (WYO 2200m hosting sea-level SJSU)
    r_alt = evaluate_ncaa_game(st, "SJSU", "WYO", vegas_home_sp=-1.5, vegas_tot=46.5, wx_payload=calm_wx, week=7)
    assert r_alt["tot_tier"] == "SMASH" and r_alt["tot_pick"].startswith("U")

    # Test 8: Gale Wind Under + Heavy Storm Over Block
    gale_wx = {"is_dome": False, "temperature_f": 38.0, "wind_mph": 22.0, "wind_gusts_mph": 30.0, "precipitation": 4.2}
    r_gale = evaluate_ncaa_game(st, "ALA", "UGA", vegas_home_sp=-4.5, vegas_tot=44.5, wx_payload=gale_wx, week=10)
    assert r_gale["tot_tier"] == "SMASH" and r_gale["tot_pick"].startswith("U") and r_gale["tot_is_diamond"] is True

    # Test 9: Non-CFP Bowl Portal/HC Dog Veto Guard
    st_ov = dict(st)
    st_ov["bowl_overrides"] = {"code:ISU": {"hc_changed": True, "qb_delta_pts": 0.0, "roster_optout_pts": 0.0, "k_prior": 0, "note": "HC Departed Before Bowl"}}
    r_bov = evaluate_ncaa_game(st_ov, "KSU", "ISU", vegas_home_sp=+3.5, vegas_tot=49.5, wx_payload=calm_wx, is_bowl=True, neutral=True)
    assert r_bov["bowl_dog_guard"] is True and r_bov["sp_tier"] == "TOO_CLOSE" and r_bov["sp_conv_tier"] == "BOWL_DOG_GUARD"

    # Test 10: Universal All-Position 3-Path + Blue-Chip Path 3 + 5-Game Fib Fade
    q_p4 = calc_universal_ncaa_3path_sacred_phi("QB", 82.0, "Freshman Qb", blue_chip_ratio=0.78, k_prior=0)
    q_g5 = calc_universal_ncaa_3path_sacred_phi("QB", 82.0, "Freshman Qb", blue_chip_ratio=0.05, k_prior=0)
    q_g2 = calc_universal_ncaa_3path_sacred_phi("QB", 82.0, "Freshman Qb", blue_chip_ratio=0.05, k_prior=1)
    q_g6 = calc_universal_ncaa_3path_sacred_phi("QB", 82.0, "Freshman Qb", blue_chip_ratio=0.05, k_prior=5)
    assert q_g5["sp_delta"] < q_p4["sp_delta"] < 0.0
    assert q_g5["sp_delta"] < q_g2["sp_delta"] < 0.0 and q_g6["sp_delta"] == 0.0
    ol_vet = calc_universal_ncaa_3path_sacred_phi("OL", 2.20, "Portal Ot", vet_last3_map={"portal ot": {"starts": 8, "last3_val": 1.80}}, blue_chip_ratio=0.40, k_prior=0)
    assert ol_vet["sp_delta"] < 0.0 and "P2_VET_OL" in ol_vet["path"]

    # Test 11: Combinatoric Fav Anchor ML
    ml_anc = evaluate_ncaa_ml_side(fair_home_c8=-9.0, fair_home_c4=-10.0, vegas_home_sp=-6.5, is_away=False, ml_odds=-240, regime="W8", trench_st_side=1.8)
    assert ml_anc["is_fav_anchor"] is True and "HEINZ" in ml_anc["anchor_vehicles"]

    # Test 12: Zero-Emoji Check on All Output Labels
    for lbl in (r_dog["sp_conv_label"], r_w2["tot_conv_label"], ml_dog["conv_label"], ml_anc["conv_label"]):
        assert not any(ord(ch) > 0x2600 for ch in str(lbl)), f"Emoji found: {lbl}"

    # Test 13: Divergence Quarantine fires cleanly on extreme market mismatch
    r_div = evaluate_ncaa_game(st, "KSU", "UGA", vegas_home_sp=+2.5, vegas_tot=52.5, wx_payload=calm_wx, week=9)
    assert r_div["sp_tier"] == "DIVERGENCE" and r_div["divergence_quarantined"] is True

    # Test 14: NCAA Gold Mine Identifier (CONF_CHAMP SMASH >= 3.50 + <3.50 stays TOO_CLOSE + n=10 & EB 54.9% disclosure + zero emojis)
    r_cc_small = evaluate_ncaa_game(st, "ALA", "UGA", vegas_home_sp=-1.5, vegas_tot=51.5, wx_payload=calm_wx, week=15, is_conf_champ=True, neutral=True)
    assert r_cc_small["sp_is_gold_mine"] is False and r_cc_small["sp_tier"] == "TOO_CLOSE", r_cc_small
    r_cc_gm = evaluate_ncaa_game(st, "ALA", "UGA", vegas_home_sp=+0.5, vegas_tot=51.5, wx_payload=calm_wx, week=15, is_conf_champ=True, neutral=True)
    assert r_cc_gm["sp_tier"] == "SMASH" and r_cc_gm["sp_is_gold_mine"] is True and r_cc_gm["sp_gold_mine_tier"] == "GOLD_MINE_CONF_CHAMP", r_cc_gm
    assert r_cc_gm["sp_gold_mine_meta"]["n_5yr"] == 10 and r_cc_gm["sp_gold_mine_meta"]["eb_pct"] == 54.89
    assert not any(ord(ch) > 0x2600 for ch in str(r_cc_gm["sp_gold_mine_label"]))

    # Test 15: NCAA [APEX STACK] 4L Conf Champ (80.0%) + Zero Emojis
    assert r_cc_gm["sp_is_apex_stack"] is True and r_cc_gm["sp_apex_tier"] == "APEX_NCAA_CONF_CHAMP" and r_cc_gm["sp_apex_layers"] == 4
    assert not any(ord(ch) > 0x2600 for ch in str(r_cc_gm["sp_apex_label"])), f"Emoji in NCAA Apex label: {r_cc_gm['sp_apex_label']}"

    # Test 16: 2.3 mm/hr heavy storm threshold fires cleanly
    assert is_heavy_storm_env(2.3, 0.0, 61) is True and is_heavy_storm_env(2.2, 0.0, 61) is False
    # Test 17: METAR/NWS Southwest dry-turf hold blocks false [DIAMOND] while keeping Over blocked
    sw_dry_wx = {
        "is_dome": False, "temperature_f": 63.0, "wind_mph": 10.0, "wind_gusts_mph": 12.0,
        "eff_wind_mph": 10.4, "precipitation": 3.2, "snowfall": 0.0, "weather_code": 95,
        "heavy_storm": True, "heavy_storm_verified": True, "heavy_storm_diamond_eligible": False,
        "weather_crosscheck": {"metar_status": "SW_DRY_HIGH_POP_CAUTION"},
    }
    r_sw_hold = evaluate_ncaa_game(st, "ALA", "UGA", vegas_home_sp=-4.5, vegas_tot=49.5, wx_payload=sw_dry_wx, week=10)
    assert r_sw_hold["heavy_storm"] is True and r_sw_hold["tot_is_diamond"] is False and r_sw_hold["tot_conv_tier"] != "X1_WIND_UNDER", r_sw_hold
    sw_wet_wx = dict(sw_dry_wx, heavy_storm_diamond_eligible=True, weather_crosscheck={"metar_status": "CONFIRMED_PRECIP"})
    r_sw_wet = evaluate_ncaa_game(st, "ALA", "UGA", vegas_home_sp=-4.5, vegas_tot=49.5, wx_payload=sw_wet_wx, week=10)
    assert r_sw_wet["tot_tier"] == "SMASH" and r_sw_wet["tot_is_diamond"] is True and "METAR" in r_sw_wet["tot_conv_label"], r_sw_wet

    # Test 18: v1.3.0 Bowl Raw-Dog ML Hard Veto
    ml_bowl_dog = evaluate_ncaa_ml_side(fair_home_c8=+1.5, fair_home_c4=+2.5, vegas_home_sp=-2.0, is_away=True, ml_odds=+115, regime="NON_CFP_BOWL")
    assert ml_bowl_dog["tier"] == "TOO_CLOSE" and ml_bowl_dog["is_diamond"] is False and ml_bowl_dog["conv_tier"] == "BOWL_ML_GUARD", ml_bowl_dog

    # Test 19: v1.3.0 Opponent-Adjusted L4 Team Form
    st_l4 = json.loads(json.dumps(st))
    st_l4["by_code"]["ISU"]["l4_power_pts"] = 14.5
    st_l4["by_name"]["iowastate"] = st_l4["by_code"]["ISU"]
    r_l4_base = evaluate_ncaa_game(st, "KSU", "ISU", vegas_home_sp=+3.0, vegas_tot=49.5, wx_payload=calm_wx, week=12)
    r_l4_hot = evaluate_ncaa_game(st_l4, "KSU", "ISU", vegas_home_sp=+3.0, vegas_tot=49.5, wx_payload=calm_wx, week=12)
    assert r_l4_hot["fair_home_c4"] < r_l4_base["fair_home_c4"] - 0.8 and r_l4_hot["ncaa_breakdown"]["l4_form_home_pts"] > 1.5

    # Test 20: v1.3.0 Pure-L1 Low-Total Spread Compression
    st_grind = json.loads(json.dumps(st))
    st_grind["by_code"]["IOWA"] = _mk_tm("IOWA", "Iowa", 8.0, 0.08, off_p=21.0, def_p=12.0, pace=61.0, streak=6)
    st_grind["by_code"]["ND"] = _mk_tm("ND", "Notre Dame", 21.0, 0.24, off_p=34.0, def_p=14.0, pace=65.0, streak=5)
    st_grind["by_name"]["iowa"] = st_grind["by_code"]["IOWA"]
    st_grind["by_name"]["notredame"] = st_grind["by_code"]["ND"]
    r_grind = evaluate_ncaa_game(st_grind, "IOWA", "ND", vegas_home_sp=-9.5, vegas_tot=43.5, wx_payload={"is_dome": True}, is_bowl=True, is_ny6_cfp=True, neutral=True, week=17)
    assert r_grind["ncaa_breakdown"]["low_tot_comp_mult"] < 0.95 and r_grind["fair_home_c4"] > -13.0, r_grind

    # Test 21: v1.3.0 Regular-Season FIGHT_HOT Veto
    st_fh = json.loads(json.dumps(st))
    st_fh["by_code"]["KSU"]["signed_streak"] = 4
    st_fh["by_code"]["ISU"]["signed_streak"] = 0
    st_fh["by_name"]["kansasstate"] = st_fh["by_code"]["KSU"]
    st_fh["by_name"]["iowastate"] = st_fh["by_code"]["ISU"]
    r_fh = evaluate_ncaa_game(st_fh, "KSU", "ISU", vegas_home_sp=+3.0, vegas_tot=49.5, wx_payload=calm_wx, week=10)
    assert r_fh["sp_tier"] == "TOO_CLOSE" and r_fh["sp_conv_tier"] == "FIGHT_HOT_VETO" and r_fh["fight_hot_veto"] is True, r_fh

    # Test 22: v1.3.0 Verified Storm X1_WIND_UNDER Divergence Exemption (up to 10.5 pts)
    r_storm_gap = evaluate_ncaa_game(st, "ALA", "UGA", vegas_home_sp=-4.5, vegas_tot=52.5, wx_payload=gale_wx, week=10)
    assert r_storm_gap["tot_tier"] == "SMASH" and r_storm_gap["tot_conv_tier"] == "X1_WIND_UNDER", r_storm_gap

    # Test 23: v1.3.1 Sea-Level Z7 Descent Guard (blocks false Alt Z7 UNDER in Honolulu sea-level bowls!)
    honolulu_wx = {"is_dome": False, "temperature_f": 79.0, "wind_mph": 10.0, "wind_gusts_mph": 14.0, "precipitation": 0.0, "elevation_m": 12}
    r_hon = evaluate_ncaa_game(st, "SJSU", "WYO", vegas_home_sp=-5.0, vegas_tot=45.5, wx_payload=honolulu_wx, neutral=True, is_bowl=True, home_elev_m=610, away_elev_m=30, week=17)
    assert r_hon["tot_conv_tier"] != "TT4_ALT_Z7_UNDER" and r_hon["tot_tier"] == "TOO_CLOSE", r_hon

    # Test 24: v1.3.1 Tiered Fib-of-Pi Opt-Out Totals (Def opt-outs LIFT total, Off opt-outs DRAG total)
    def_lift = calc_ncaa_optout_fib_pi_total({"non_qb_optout_count": 4, "note": "Auto: 4 opt-out/portal (DL/EDGE/S) [ActionNet]"})
    off_drag = calc_ncaa_optout_fib_pi_total({"non_qb_optout_count": 2, "note": "Auto: 2 opt-out/portal (WR/RB) [ActionNet]"})
    assert def_lift > 0.70 and off_drag < -0.70, (def_lift, off_drag)

    # Test 25: v1.3.1 Mixed Hawaii Bowl Opt-Outs (UNLV 4 DEF + SDSU 8 CB/S/TE/WR) -> Slight Upward Net Shift (NOT -2.9 drag!)
    st_haw = json.loads(json.dumps(st))
    st_haw["bowl_overrides"] = {
        "code:WYO": {"roster_optout_pts": -3.6, "non_qb_optout_count": 4, "note": "Auto: 4 opt-out/portal (DL/EDGE/S)"},
        "code:SJSU": {"roster_optout_pts": -6.0, "non_qb_optout_count": 8, "note": "Auto: 8 opt-out/portal (CB/S/TE/WR)"},
    }
    r_haw = evaluate_ncaa_game(st_haw, "SJSU", "WYO", vegas_home_sp=-5.0, vegas_tot=45.5, wx_payload=honolulu_wx, neutral=True, is_bowl=True, home_elev_m=610, away_elev_m=30, week=17)
    assert r_haw["bowl_overrides"]["optout_tot_drag"] > 0.0 and r_haw["tot_tier"] == "TOO_CLOSE", r_haw["bowl_overrides"]

    print(f"[SELF-TEST PASS 25/25] ncaa_core_engine.py ({ENGINE_VERSION_NCAA}) -- L4 Form + Low-Tot Comp + Tiered Fib-of-Pi Opt-Outs + Sea-Level Z7 Guard + Bowl ML & Fight-Hot Vetoes VERIFIED!")


if __name__ == "__main__":
    import sys
    if "--self-test" in sys.argv:
        _run_offline_self_test()
    else:
        ov = json.load(open("roster_overrides.json", encoding="utf-8")) if os.path.exists("roster_overrides.json") else {}
        s = build_live_ncaa_state(2026, roster_overrides=ov)
        print(f"[{ENGINE_VERSION_NCAA} Ready] {len(s['ranked'])} FBS teams (through W{s['max_week']}) | Live Avg Total: {s['lg_tot']:.2f}")

# === END OF NCAA_CORE_ENGINE.PY (v1.0) ===
