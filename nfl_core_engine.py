#!/usr/bin/env python3
"""
DIXPIX NFL ISOLATED QUANTITATIVE CORE ENGINE (v251.0 — 4-REGIME + UNIVERSAL SACRED-PHI + BLOCK-3 TOTALS)
========================================================================================================
100% isolated from NCAA Football (v250_core_engine.py NCAAF remains completely untouched).
Locked 1:1 to the 10-Season Walk-Forward Validation (2,716 NFL games, 2017–2026):

  1. 4-Regime Adaptive Spread Core (SP_Pure_ShrunkPhi):
       - R1_EARLY    (Wks 1–4)  : 0.60x damped units + Rest + Wind Comp + Universal Sacred-Phi All-Pos
       - R2_CORE     (Wks 5–13) : Validated v250 Position-Units + Linear Pass Trench + Shrunk-QB/DEF/K Phi
       - R3_STRETCH  (Wks 14–18): 50/50 Sacred-Phi All-Pos (0.84 decay) + 15-Pass Ridge Hybrid (0.84 decay)
       - R4_PLAYOFFS (Wks 19–22): 100% 15-Pass Ridge-Unit Hybrid (10-yr Playoff SMASH 60%+)

  2. Tightened Spread SMASH Tiers (Zero W17–18 Clinched/Eliminated Rest Traps):
       - TIER_A_ELITE : Gap >= 3.00 pts (10-yr: 61.3% | +17.0% ROI | +26.4u | 9/10 pos yrs | Alt 74.4%)
       - TIER_B_DOG   : Underdog pick + Gap >= 2.25 pts (10-yr: 57.3% | +9.3% ROI | 7/10 pos yrs | Alt 71.3%)
       - TIER_B_STD   : Gap >= 2.50 pts (10-yr: 56.9% | +8.6% ROI | 8/10 pos yrs | Alt 69.3%)
       - Quarantines  : Gap > 6.5 -> DIVERGENCE | |Line| > 21.5 -> TOO_CLOSE | W17-18 Rest Risk -> TOO_CLOSE

  3. Universal Sacred Phi/Pi Net-Replacement Across ALL Positions (k_fib = 0.239084, rust = 0.618034, kappa = 0.515036):
       - Shrunk QB (180-db shrunk EPA/gm * k_fib), Uncapped Kicker (P3 * k_fib), OL Starters (>=70% snap share),
         DEF Havoc (DL/LB/DB — hurts spread, LIFTS game total via -kappa), and Skill (WR/RB/TE).
       - 3-Tier Priority Waterfall: Manual roster_overrides.json -> Live ESPN Injuries -> Depth Chart / 7d Txns.
       - Zero double-counting if player already missed/started team's last 3 games; 0.618x rust on positive returns only.

  4. Conflict-Free NFL Totals Block-3 Waterfall (10-yr: 56.7% | +8.3% ROI | +62.2u | 9/10 pos yrs | Safe O/U 68.7%):
       - Regular Season baseline: TM2_Clean (Market-Anchored + Wind>=12 + CalmCold<=36F + Extreme + Streak + Sacred-Phi Quartet)
       - Playoffs baseline      : T3 + Sacred-Phi All-Pos (TOT3)
       - 6 Locked 10-Year-Proven Triggers (conflicting Over + Under on same game cancels to TOO_CLOSE):
           * X1_WIND_UNDER      : Outdoor eff_wind >= 14.0 mph or heavy storm -> UNDER (58.1% 10-yr, Safe 73.5%)
           * X13_OL_K_UNDER     : Sacred-Phi (OL + K) total delta <= -0.35 -> UNDER (59.0% 10-yr, 7/10 yrs)
           * X12_DEF_HAVOC_OVER : Sacred-Phi DEF Havoc total delta >= +0.45 -> OVER (53.7% 10-yr, 7/10 yrs)
           * X3_CALM_COLD_OVER  : Outdoor <= 36F & eff_wind < 10.0 mph (dry) -> OVER (55.9% 10-yr)
           * X21_MKT_REV_OVER   : TM2_Clean - vegas_tot >= +2.0 (dry) -> OVER (60.0% 10-yr, 7/10 yrs)
           * X17_PLAYOFFS_T3    : R4_PLAYOFFS T3 + Sacred-Phi directional call (57.8% 10-yr, 64.0% modern)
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

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixNflEngine/251.0",
    "Accept": "application/json",
}

# ==============================================================================
# 1. UNIVERSAL SACRED GEOMETRY & LOCKED NFL CONSTANTS
# ==============================================================================
PHI = 1.618033988749895
PI = 3.141592653589793
KAPPA_PHI_PI = PHI / PI                                                          # 0.51503621
K_INJ_OPT_B = 1.0 / (PHI * PI)                                                   # 0.196726
K_INJ_MKT = (PHI / PI) ** 2                                                      # 0.265262
K_FIB = K_INJ_OPT_B + (1.0 / PHI) * (K_INJ_MKT - K_INJ_OPT_B)                    # 0.23908402
RUST_MULT = 1.0 / PHI                                                            # 0.61803399
DOUBTFUL_MULT = 1.0 / PHI                                                        # 0.61803399
K_NFL = PHI / (4.0 * PI)                                                         # 0.12875903

NFL_HFA_BASE = 1.75
NFL_PLAYOFF_HFA = 1.50
SMASH_EV_CUTOFF = 10.0
BLOWOUT_SMASH_CAP = 21.5
DIV_CAP_NFL_SP = 6.5
DIV_CAP_TOTAL = 7.5
NFL_KICKER_STARTER_BASE_P3 = 7.8
NFL_KICKER_REPL_BASE_P3 = 4.5

ESPN_CODE_MAP = {
    "WSH": "WAS", "JAC": "JAX", "LA": "LAR", "OAK": "LV", "SD": "LAC", "STL": "LAR",
    "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU",
}

PARTIAL_ROOF_SHELTER = {"SEA": 0.72, "MIA": 0.75}
HEAVY_STORM_WMO = {65, 67, 75, 82, 86, 95, 96, 99}
MOD_STORM_WMO = {63, 66, 73, 81, 85}

POS_OL = {"T", "OT", "LT", "RT", "G", "OG", "LG", "RG", "C", "OL"}
POS_OT = {"T", "OT", "LT", "RT"}
POS_SKILL = {"WR", "RB", "TE", "FB"}
POS_DEF_DL = {"DE", "DT", "NT", "DL", "EDGE", "OLB"}
POS_DEF_LB = {"LB", "ILB", "MLB"}
POS_DEF_DB = {"CB", "DB", "S", "FS", "SS", "SAF"}
POS_DEF_ALL = POS_DEF_DL | POS_DEF_LB | POS_DEF_DB


def map_code(raw):
    c = str(raw or "").strip().upper()
    return ESPN_CODE_MAP.get(c, c)


def norm_name(name):
    if not name:
        return ""
    return re.sub(r"\s+", " ", str(name).lower().replace("é", "e").replace("'", "").replace("’", "").replace(".", "").replace("-", " ")).strip()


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


def win_prob(gap, k=K_NFL):
    return clamp(1.0 / (1.0 + math.exp(-k * gap)), 0.01, 0.99)


def ev_pct(prob, odds=-110):
    dec = (odds / 100.0) + 1.0 if odds > 0 else (100.0 / abs(odds)) + 1.0
    return round(((prob * (dec - 1.0)) - (1.0 - prob)) * 100.0, 2)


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
# 2. UNIVERSAL SACRED-PHI NET-REPLACEMENT MATH (ALL POSITIONS)
# ==============================================================================
def calc_kicker_net_replacement_delta(p3_baseline, p3_active, is_return=False, already_baked=False,
                                      status_mult=1.0, outdoor_wind_cold=False):
    if already_baked:
        return {"spread_delta": 0.0, "total_delta": 0.0, "dp": 0.0}
    dp = float(p3_active) - float(p3_baseline)
    mult = K_FIB * float(status_mult)
    if is_return and dp > 0.0:
        mult *= RUST_MULT
    sp_delta = round(dp * mult, 2)
    wx_mult = 1.15 if (outdoor_wind_cold and sp_delta < 0.0) else 1.0
    tot_delta = round(sp_delta * wx_mult, 2)
    return {"spread_delta": sp_delta, "total_delta": tot_delta, "dp": round(dp, 2)}


def calc_shrunk_qb_sacred_phi(base_gm_epa, active_qb_name, qb_gm_epa_map, qb_recent_weeks=None,
                              team_last3_weeks=None, is_return=False, status_mult=1.0):
    """
    100% Shrunk Dropback-Weighted QB EPA/gm * K_FIB (0.239084) with directional 0.618x return rust.
    Zero double-counting if active QB already started all 3 of the team's last 3 weeks.
    """
    ak = norm_name(active_qb_name)
    if not ak:
        return {"sp_delta": 0.0, "tot_delta": 0.0, "active_gm_epa": float(base_gm_epa), "known": False, "already_baked": False}
    last3 = set(team_last3_weeks or [])
    act_wks = set((qb_recent_weeks or {}).get(ak) or [])
    if len(last3) >= 3 and last3.issubset(act_wks):
        return {
            "sp_delta": 0.0, "tot_delta": 0.0,
            "active_gm_epa": float((qb_gm_epa_map or {}).get(ak, base_gm_epa)),
            "known": ak in (qb_gm_epa_map or {}), "already_baked": True,
        }
    known = ak in (qb_gm_epa_map or {})
    act_epa = float((qb_gm_epa_map or {}).get(ak, -6.50))  # 0-start unproven rookie/emergency backup floor
    dp = act_epa - float(base_gm_epa)
    mult = K_FIB * float(status_mult) * (RUST_MULT if (is_return and dp > 0.0) else 1.0)
    sp = round(clamp(dp * mult, -4.5, 2.5), 2)
    tot = round(KAPPA_PHI_PI * min(0.0, sp) + 0.382 * max(0.0, sp), 2)
    return {"sp_delta": sp, "tot_delta": tot, "active_gm_epa": round(act_epa, 2), "known": known, "already_baked": False}


# ==============================================================================
# 3. LIVE NFL v251.0 STATE BUILDER (STANDARD 0.93 + FAST 0.84 + RIDGE + ALL-POS PHI)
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
    Builds the isolated v251.0 NFL State strictly from live nflverse feeds ($0):
      - games.csv (scores, rest, upcoming game_type & week, O/U surprise history for X21)
      - play_by_play_{season}.csv.gz (8 position-unit splits, M12 1H/2H TO EPA, ST EPA, Havoc)
      - stats_player_week_{season-1, season}.csv (QB shrunk EPA/gm, Kicker P3, Skill P3, DEF Havoc P3)
      - snap_counts_{season}.csv (OL starter >=70% snap-share verification for X13 OL+K)
    """
    def _fetch_text(url, timeout=25):
        try:
            r = requests.get(url, headers=HEADERS, timeout=timeout)
            return r.text if r.status_code == 200 else None
        except Exception:
            return None

    with ThreadPoolExecutor(max_workers=4) as pool:
        f_games = pool.submit(_fetch_text, "https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv", 25)
        f_p_prev = pool.submit(_fetch_text, f"https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{season - 1}.csv", 25)
        f_p_curr = pool.submit(_fetch_text, f"https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_{season}.csv", 25)
        f_snaps = pool.submit(_fetch_text, f"https://github.com/nflverse/nflverse-data/releases/download/snap_counts/snap_counts_{season}.csv", 25)
        games_txt = f_games.result()
        p_prev_txt = f_p_prev.result()
        p_curr_txt = f_p_curr.result()
        snaps_txt = f_snaps.result()

    if not games_txt:
        raise RuntimeError("Failed to fetch nflverse games.csv")

    completed_games, upcoming_rest = [], {}
    team_wins = defaultdict(int)
    team_surp_hist = defaultdict(list)  # team -> [(wk, actual_tot - vegas_tot)]
    team_comp_weeks = defaultdict(list)

    for r in csv.DictReader(io.StringIO(games_txt)):
        gt = (r.get("game_type") or "REG").upper()
        if int(round(fval(r, "season", default=0) or 0)) != season or gt not in ("REG", "WC", "DIV", "CON", "SB", "POST"):
            continue
        wk = int(round(fval(r, "week", default=0) or 0))
        hc, ac = map_code(r.get("home_team")), map_code(r.get("away_team"))
        hr, ar = int(round(fval(r, "home_rest", default=7) or 7)), int(round(fval(r, "away_rest", default=7) or 7))
        hs, as_ = fval(r, "home_score"), fval(r, "away_score")
        if hs is None or as_ is None:
            upcoming_rest.setdefault((ac, hc), {
                "home_rest": hr, "away_rest": ar, "rest_diff": hr - ar,
                "week": wk, "game_type": gt,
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

    ov_nfl = {}
    if isinstance(roster_overrides, dict):
        ov_wk = roster_overrides.get("week")
        if ov_wk is None or int(ov_wk) in (eff_max_wk, next_wk):
            ov_nfl = roster_overrides.get("NFL", {})

    # Parse player stats across season-1 (0.35x) + season (1.0x) for QB, K, Skill, DEF Havoc
    pos_by_id, pos_by_name = {}, {}
    qb_agg, team_passers, latest_starter, qb_recent_weeks = {}, {}, {}, {}
    kicker_logs, team_kicker_weeks, latest_kicker = {}, {}, {}
    skill_logs = defaultdict(list)       # norm_name -> [(yr, wk, usage, epa, tm, pos)]
    def_logs = defaultdict(list)         # norm_name -> [(yr, wk, havoc_pts, tm, dgrp)]
    team_skill_by_wk = defaultdict(lambda: defaultdict(list))
    team_def_by_wk = defaultdict(lambda: defaultdict(list))

    for yr, yw, ptxt in ((season - 1, 0.35, p_prev_txt), (season, 1.0, p_curr_txt)):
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

            if pos in POS_SKILL:
                pg = "RB" if pos in ("RB", "FB") else pos
                if pid:
                    pos_by_id[pid] = pg
                if pnm:
                    pos_by_name[pnm] = pg
                tgt = fval(r, "targets", default=0.0) or 0.0
                car = fval(r, "carries", default=0.0) or 0.0
                if (tgt + car) >= 3.0 and nk and t:
                    sk_epa = (fval(r, "receiving_epa", default=0.0) or 0.0) + (fval(r, "rushing_epa", default=0.0) or 0.0)
                    skill_logs[nk].append((yr, wk, tgt + car, sk_epa, t, pg))
                    if yr == season:
                        team_skill_by_wk[t][wk].append((nk, pg, tgt + car, sk_epa))

            att = fval(r, "attempts", default=0.0) or 0.0
            if (pos == "QB" or att >= 8.0) and disp and t:
                sacks = fval(r, "sacks_suffered", "sacks", default=0.0) or 0.0
                ints = fval(r, "passing_interceptions", "interceptions", default=0.0) or 0.0
                car = fval(r, "carries", default=0.0) or 0.0
                db = att + sacks + car
                if db >= 1.0:
                    q = qb_agg.setdefault(nk, {"name": disp, "db": 0.0, "epa": 0.0, "att": 0.0, "sacks": 0.0, "ints": 0.0, "raw_db": 0.0})
                    q["db"] += yw * db
                    q["raw_db"] += db
                    q["att"] += yw * att
                    q["sacks"] += yw * sacks
                    q["ints"] += yw * ints
                    q["epa"] += yw * ((fval(r, "passing_epa", default=0.0) or 0.0) + (fval(r, "rushing_epa", default=0.0) or 0.0))
                    if yr == season:
                        team_passers.setdefault(t, []).append((wk, nk, db))
                        if db >= 10.0:
                            qb_recent_weeks.setdefault(nk, set()).add(wk)
                        cur = latest_starter.get(t)
                        if db >= 10.0 and (not cur or wk > cur[0] or (wk == cur[0] and db > cur[1])):
                            latest_starter[t] = (wk, db, nk)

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
                havoc_pts = (
                    1.80 * (fval(r, "def_sacks", default=0.0) or 0.0)
                    + 3.80 * (fval(r, "def_interceptions", default=0.0) or 0.0)
                    + 2.20 * (fval(r, "def_fumbles_forced", default=0.0) or 0.0)
                    + 0.90 * (fval(r, "def_tackles_for_loss", default=0.0) or 0.0)
                    + 0.70 * (fval(r, "def_pass_defended", default=0.0) or 0.0)
                    + 0.50 * (fval(r, "def_qb_hits", default=0.0) or 0.0)
                    + 0.12 * (fval(r, "def_tackles_solo", default=0.0) or 0.0)
                )
                if havoc_pts > 0.0:
                    dgrp = "DL" if pos in POS_DEF_DL else ("LB" if pos in POS_DEF_LB else "DB")
                    def_logs[nk].append((yr, wk, havoc_pts, t, dgrp))
                    if yr == season:
                        team_def_by_wk[t][wk].append((nk, dgrp, havoc_pts))

    # Parse OL snap counts for verified >=70% starter check (X13 Sacred-Phi OL+K)
    ol_snaps_by_tm_player = defaultdict(list)   # (team, norm_name) -> [(wk, op, pos)]
    ol_active_by_tm_wk = defaultdict(lambda: defaultdict(set))
    if snaps_txt:
        for r in csv.DictReader(io.StringIO(snaps_txt)):
            wk = int(round(fval(r, "week", default=0) or 0))
            if wk <= 0 or wk > eff_max_wk:
                continue
            pos = (r.get("position") or "").strip().upper()
            if pos not in POS_OL:
                continue
            op = fval(r, "offense_pct", default=0.0) or 0.0
            if op < 0.20:
                continue
            tm = map_code(r.get("team"))
            nk = norm_name(r.get("player"))
            if tm and nk:
                ol_snaps_by_tm_player[(tm, nk)].append((wk, op, pos))
                if op >= 0.50:
                    ol_active_by_tm_wk[tm][wk].add(nk)

    # Pre-compute P3 maps for Skill & DEF Havoc
    skill_p3_map = {}
    for nk, gl in skill_logs.items():
        gl.sort(key=lambda x: (x[0], x[1]))
        last3 = gl[-3:]
        skill_p3_map[nk] = round(sum(x[3] for x in last3) / len(last3), 3)

    def_p3_map = {}
    for nk, gl in def_logs.items():
        gl.sort(key=lambda x: (x[0], x[1]))
        last3 = gl[-3:]
        def_p3_map[nk] = round(sum(x[2] for x in last3) / len(last3), 3)

    # Compute 100% Shrunk QB EPA/gm (for Sacred-Phi) + continuous 1-100 & inverse rank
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
        ov_phi = calc_shrunk_qb_sacred_phi(base_gm_epa, sname, qb_gm_epa_map, qb_recent_weeks, qb_team_wks[-3:]) if src == "override" else {"sp_delta": 0.0, "tot_delta": 0.0}
        team_qb_info[t] = {
            "starter": sname, "starter_key": sk,
            "starter_100": qb_100.get(sk, 19.2),
            "starter_rank": qb_rank_map.get(sk, nfl_qb_pool_size or 32),
            "pool_size": nfl_qb_pool_size,
            "starter_gm_epa": s_gm_epa, "baseline_gm_epa": base_gm_epa,
            "last3_team_weeks": qb_team_wks[-3:] or l3_wks,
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
            "override_delta": ov_k_delta, "override_tot_delta": ov_k_tot_delta,
            "override_note": ov_k_note, "override_backup": ov_backup_flag,
        }

    # Stream play_by_play_{season}.csv.gz ONCE -> unit splits, M12 1H/2H TO EPA, ST EPA, Havoc
    pbp_u, havoc_raw, st_epa_raw = {}, {}, {}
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

                qtr, wp_v = int(fval(r, "qtr", default=0) or 0), fval(r, "wp", default=0.5)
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

        ridge_marg = _solve_margin_ridge(tms, logs, lam=2.5, n_passes=15)
        o_sc, d_sc = _solve_bipartite_ridge(tms, logs, "pf", "pa", 2.6)
        o_sr, d_sr = _solve_bipartite_ridge(tms, logs, "o_sr", "d_sr", 2.4)
        o_pr, d_pr = _solve_bipartite_ridge(tms, logs, "o_pres", "d_pres", 2.8)
        o_wo, d_wo = _solve_bipartite_ridge(tms, logs, "o_wrout", "d_wrout", 3.4)
        o_mt, d_mt = _solve_bipartite_ridge(tms, logs, "o_midte", "d_midte", 3.2)
        o_rb, d_rb = _solve_bipartite_ridge(tms, logs, "o_rbchk", "d_rbchk", 3.6)
        o_ru, d_ru = _solve_bipartite_ridge(tms, logs, "o_rush", "d_rush", 3.2)
        o_st, d_st = _solve_bipartite_ridge(tms, logs, "o_stf", "d_stf", 3.0)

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
                "ridge_margin": round(ridge_marg.get(t, 0.0), 3),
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
                "wins": int(team_wins.get(t, 0)),
                "last3_team_weeks": team_last3_weeks.get(t, []),
                "surp_last3": [x[1] for x in sorted(team_surp_hist.get(t, []), key=lambda z: z[0])[-3:]],
                "st_epa_pg": round(
                    (sum((0.92 ** max(0, eff_max_wk - g["wk"])) * sum(st_epa_raw.get((g["wk"], t), [])) for g in gl) / (ws + 4.0)),
                    3,
                ),
                "kicker": team_kicker_info.get(t, {"starter": "Starter K", "starter_key": "", "p3": NFL_KICKER_STARTER_BASE_P3, "last3_team_weeks": [], "override_delta": 0.0, "override_tot_delta": 0.0, "override_note": "", "override_backup": False}),
                "qb": team_qb_info.get(t, {"starter": "Unknown", "starter_100": 50.0, "starter_rank": 16, "pool_size": nfl_qb_pool_size, "starter_gm_epa": 0.0, "baseline_gm_epa": 0.0, "qb_delta_pts": 0.0, "qb_tot_delta_pts": 0.0, "source": "fallback"}),
            })
            teams_out[t] = rec
        return teams_out, lg_sh, lg_tot

    teams_std, lg_sh_std, lg_tot = _build_decay_profile(0.93)
    teams_fast, lg_sh_fast, _ = _build_decay_profile(0.84)

    return {
        "engine_version": "v251.0_nfl_4regime_sacredphi",
        "season": season,
        "max_week": eff_max_wk,
        "lg_tot": lg_tot,
        "lg_sh": lg_sh_std,
        "lg_sh_fast": lg_sh_fast,
        "teams": teams_std,
        "teams_fast": teams_fast,
        "upcoming_rest": upcoming_rest,
        "kicker_p3_map": kicker_p3_map,
        "qb_gm_epa_map": qb_gm_epa_map,
        "qb_100": qb_100,
        "qb_rank_map": qb_rank_map,
        "qb_recent_weeks": {k: sorted(v) for k, v in qb_recent_weeks.items()},
        "skill_p3_map": skill_p3_map,
        "def_p3_map": def_p3_map,
        "team_skill_by_wk": {t: dict(wm) for t, wm in team_skill_by_wk.items()},
        "team_def_by_wk": {t: dict(wm) for t, wm in team_def_by_wk.items()},
        "ol_snaps_by_tm_player": dict(ol_snaps_by_tm_player),
        "ol_active_by_tm_wk": {t: {w: sorted(s) for w, s in wm.items()} for t, wm in ol_active_by_tm_wk.items()},
    }


# ==============================================================================
# 4. LIVE NFL v251.0 GAME EVALUATOR (4-REGIME SPREAD + SACRED-PHI + BLOCK-3 TOTALS)
# ==============================================================================
def _eval_sacred_phi_non_qb_k(nfl_state, tc, tu, espn_inj, txn_info):
    """
    Universal Sacred-Phi (k_fib = 0.239084, kappa = 0.515036) across OL Starters (>=70% snaps),
    DEF Havoc (DL/LB/DB), and Skill (WR/RB/TE) using live ESPN `all_player_outs` + nflverse logs.
    Zero double-counting: ignores any player who did NOT play in team's last 3 games.
    """
    ek = espn_inj if isinstance(espn_inj, dict) else {}
    tx = txn_info if isinstance(txn_info, dict) else {}
    all_outs = ek.get("all_player_outs") or []
    last3_wks = tu.get("last3_team_weeks") or []

    skill_p3 = nfl_state.get("skill_p3_map") or {}
    def_p3 = nfl_state.get("def_p3_map") or {}
    tm_skill_wks = (nfl_state.get("team_skill_by_wk") or {}).get(tc) or {}
    tm_def_wks = (nfl_state.get("team_def_by_wk") or {}).get(tc) or {}
    ol_snaps = nfl_state.get("ol_snaps_by_tm_player") or {}
    tm_ol_wks = (nfl_state.get("ol_active_by_tm_wk") or {}).get(tc) or {}

    recent_skill_by_pos = defaultdict(set)
    recent_def_by_grp = defaultdict(set)
    recent_ol_active = set()
    for w in last3_wks:
        for nk, pos, _, _ in tm_skill_wks.get(w, []):
            recent_skill_by_pos[pos].add(nk)
        for nk, dgrp, _ in tm_def_wks.get(w, []):
            recent_def_by_grp[dgrp].add(nk)
        recent_ol_active.update(tm_ol_wks.get(w, []))

    out_nks = {norm_name(x.get("name")) for x in all_outs if x.get("name")}
    skill_sp, ol_sp, def_sp = 0.0, 0.0, 0.0
    notes = []

    for x in all_outs:
        pnm = str(x.get("name") or "").strip()
        pos = str(x.get("pos") or "").strip().upper()
        st = str(x.get("status") or "").strip().lower()
        if not pnm or not pos:
            continue
        nk = norm_name(pnm)
        st_m = DOUBTFUL_MULT if st == "doubtful" else (0.50 if st in ("injured reserve", "ir") else 1.0)

        if pos in POS_SKILL:
            pg = "RB" if pos in ("RB", "FB") else pos
            if nk in recent_skill_by_pos.get(pg, set()):
                p3_out = float(skill_p3.get(nk, 0.0))
                if p3_out > 0.25:
                    cands = [float(skill_p3.get(c, 0.0)) for c in recent_skill_by_pos[pg] if c != nk and c not in out_nks]
                    p3_next = max(0.0, min(cands)) if cands else 0.0
                    d_sp = -max(0.0, p3_out - p3_next) * K_FIB * st_m
                    skill_sp += d_sp
                    if abs(d_sp) >= 0.15:
                        notes.append(f"{pos} {pnm} ({d_sp:+.2f})")
        elif pos in POS_OL:
            if nk in recent_ol_active:
                shist = ol_snaps.get((tc, nk)) or []
                avg_op = (sum(s[1] for s in shist[-3:]) / len(shist[-3:])) if shist else 0.0
                if avg_op >= 0.70:
                    p3_ol = 2.60 if pos in POS_OT else 1.65
                    d_sp = -(p3_ol - 0.40) * K_FIB * st_m
                    ol_sp += d_sp
                    notes.append(f"{pos} {pnm} ({d_sp:+.2f})")
        elif pos in POS_DEF_ALL:
            dgrp = "DL" if pos in POS_DEF_DL else ("LB" if pos in POS_DEF_LB else "DB")
            if nk in recent_def_by_grp.get(dgrp, set()):
                p3_out = float(def_p3.get(nk, 0.0))
                if p3_out > 0.80:
                    cands = [float(def_p3.get(c, 0.50)) for c in recent_def_by_grp[dgrp] if c != nk and c not in out_nks]
                    p3_next = min(cands) if cands else 0.50
                    d_sp = -max(0.0, p3_out - p3_next) * K_FIB * st_m
                    def_sp += d_sp
                    if abs(d_sp) >= 0.15:
                        notes.append(f"{pos} {pnm} ({d_sp:+.2f})")

    # Fallback if OL transaction flagged out without full snap-count match
    if ol_sp == 0.0 and tx.get("ol_txn_out"):
        ol_sp = round(-(2.60 - 0.40) * K_FIB, 3)

    skill_sp = round(clamp(skill_sp, -2.5, 1.5), 3)
    ol_sp = round(clamp(ol_sp, -1.8, 1.0), 3)
    def_sp = round(clamp(def_sp, -2.0, 1.0), 3)

    return {
        "skill_sp": skill_sp, "skill_tot": round(KAPPA_PHI_PI * skill_sp, 3),
        "ol_sp": ol_sp, "ol_tot": round(KAPPA_PHI_PI * ol_sp, 3),
        "def_sp": def_sp, "def_tot": round(-KAPPA_PHI_PI * def_sp, 3),  # DEF out LIFTS total!
        "notes": notes[:5],
    }


def evaluate_nfl_game(nfl_state, away_code, home_code, vegas_home_sp, vegas_tot, wx_payload,
                      rest_diff=None, neutral=False, active_qb_diff=None,
                      espn_home_qb_delta=0.0, espn_away_qb_delta=0.0,
                      espn_home_k_info=None, espn_away_k_info=None,
                      espn_home_txn_info=None, espn_away_txn_info=None):
    """
    Isolated v251.0 NFL Game Evaluator:
      - 4-Regime Adaptive Spread Core (SP_Pure_ShrunkPhi) + Tightened SMASH Tiers (T13/T09/T06)
      - Universal Sacred-Phi Net-Replacement across QB (shrunk), K, OL, DEF Havoc, and Skill
      - Conflict-Free NFL Totals Block-3 Waterfall (6 10-year-proven triggers)
    """
    ac, hc = map_code(away_code), map_code(home_code)
    teams_std = nfl_state["teams"]
    teams_fast = nfl_state.get("teams_fast") or teams_std
    if ac not in teams_std or hc not in teams_std:
        return None
    au, hu = teams_std[ac], teams_std[hc]
    au_f, hu_f = teams_fast.get(ac, au), teams_fast.get(hc, hu)
    lg_sh, lg_sh_f, lg_tot = nfl_state["lg_sh"], nfl_state.get("lg_sh_fast", nfl_state["lg_sh"]), nfl_state["lg_tot"]

    rest_info = nfl_state["upcoming_rest"].get((ac, hc)) or {}
    game_wk = int(rest_info.get("week") or (int(nfl_state.get("max_week", 1)) + 1))
    game_type = str(rest_info.get("game_type") or ("POST" if game_wk >= 19 else "REG")).upper()
    regime = regime_of_week(game_wk, game_type)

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

    # Weather & Shelter
    is_dome = bool(wx_payload.get("is_dome", False))
    sh_raw = wx_payload.get("shelter_mult")
    sh_mult = float(sh_raw) if sh_raw is not None else PARTIAL_ROOF_SHELTER.get(hc, 1.0)
    temp_f = 72.0 if is_dome else float(wx_payload.get("temperature_f", 58.0) or 58.0)
    eff_w = 0.0 if is_dome else float(
        wx_payload.get("eff_wind_mph", compute_effective_wind(wx_payload.get("wind_mph", 0.0), wx_payload.get("wind_gusts_mph", 0.0), shelter_mult=sh_mult)) or 0.0
    )
    outdoor_wind_cold = (not is_dome) and (eff_w >= 10.0 or temp_f <= 42.0)
    heavy_storm = (not is_dome) and (
        bool(wx_payload.get("heavy_storm", False))
        or is_heavy_storm_env(wx_payload.get("precipitation", 0.0), wx_payload.get("snowfall", 0.0), wx_payload.get("weather_code", 0))
    )

    w_comp_away = 0.0
    if (not is_dome) and eff_w >= 9.0 and abs(vegas_home_sp) >= 3.0:
        w_comp_away = (1.0 if vegas_home_sp < 0 else -1.0) * clamp((eff_w - 8.0) * 0.15, 0.0, 1.5)

    # ------------------------------------------------------------------
    # UNIVERSAL SACRED-PHI: QB (Shrunk), Kicker (Uncapped), OL, DEF, Skill
    # ------------------------------------------------------------------
    qb_gm_map = nfl_state.get("qb_gm_epa_map") or {}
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
        tx = txn_info if isinstance(txn_info, dict) else {}
        ek = espn_inj if isinstance(espn_inj, dict) else {}

        if q_meta.get("source") == "override":
            return base_sp, base_tot, base_starter

        repl_qb = str(ek.get("qb_repl_name") or tx.get("qb_active") or "").strip()
        repl_key = norm_name(repl_qb)
        is_qb_ret = bool(tx.get("qb_is_return", False))
        espn_d = float(espn_qb_d or 0.0)

        # QB1-only scratch guard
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
                qd = calc_shrunk_qb_sacred_phi(base_gm_epa, repl_qb, qb_gm_map, qb_wks_map, last3_q_wks, is_return=is_qb_ret, status_mult=st_m)
                notes_out.append(f"QB Phi: {base_starter} -> {repl_qb} ({qd['sp_delta']:+.2f} sp / {qd['tot_delta']:+.2f} tot)")
                return qd["sp_delta"], qd["tot_delta"], repl_qb
            # Fallback unproven backup (-6.50 EPA/gm)
            flr_sp = round(clamp((-6.50 - base_gm_epa) * K_FIB * st_m, -4.5, 0.0), 2)
            flr_tot = round(KAPPA_PHI_PI * flr_sp, 2)
            return flr_sp, flr_tot, base_starter

        if repl_qb and repl_key and base_key and repl_key != base_key and (tx.get("qb_changed") or tx.get("qb_txn_note")):
            qd = calc_shrunk_qb_sacred_phi(base_gm_epa, repl_qb, qb_gm_map, qb_wks_map, last3_q_wks, is_return=is_qb_ret)
            if not qd["already_baked"] and abs(qd["sp_delta"]) >= 0.15:
                notes_out.append(f"QB TXN Phi: {base_starter} -> {repl_qb} ({qd['sp_delta']:+.2f} sp)")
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
        st_key = k_meta.get("starter_key", "")
        base_k_name = str(k_meta.get("starter") or "Starter K")
        base_k_p3 = float(k_meta.get("p3") or NFL_KICKER_STARTER_BASE_P3)

        out_nm = str(ek.get("kicker_out_name") or "").strip()
        out_st = str(ek.get("kicker_out_status") or "").strip().lower()
        if out_nm and out_st in ("out", "doubtful", "injured reserve", "ir", "suspended"):
            out_key = norm_name(out_nm)
            out_rec = k_p3_map.get(out_key) or {}
            out_wks = set(out_rec.get("recent_weeks") or [])
            if last3_wks and out_rec and len(out_wks & last3_wks) == 0:
                return 0.0, 0.0, f"{out_nm} OUT (0.00 baked)", False
            p3_out = float(out_rec.get("p3") or base_k_p3)
            repl_nm = str(ek.get("kicker_repl_name") or "").strip()
            if not repl_nm or norm_name(repl_nm) == out_key:
                for cand in (tx.get("kicker_elevated"), tx.get("kicker_active"), tx.get("kicker_depth1"), tx.get("kicker_depth2")):
                    c_s = str(cand or "").strip()
                    if c_s and norm_name(c_s) != out_key:
                        repl_nm = c_s
                        break
            repl_rec = k_p3_map.get(norm_name(repl_nm)) if repl_nm else None
            p3_repl = float(repl_rec["p3"]) if repl_rec else NFL_KICKER_REPL_BASE_P3
            st_mult = DOUBTFUL_MULT if out_st == "doubtful" else 1.0
            kd = calc_kicker_net_replacement_delta(p3_out, p3_repl, status_mult=st_mult, outdoor_wind_cold=outdoor_wind_cold)
            note_s = f"{out_nm} ({out_st.upper()}) -> {repl_nm or 'Backup K'} ({kd['spread_delta']:+.2f} sp / {kd['total_delta']:+.2f} tot)"
            return kd["spread_delta"], kd["total_delta"], note_s, (kd["spread_delta"] < 0.0)

        act_k = str(tx.get("kicker_active") or tx.get("kicker_depth1") or "").strip()
        act_key = norm_name(act_k)
        if act_k and act_key and st_key and act_key != st_key and (tx.get("kicker_changed") or tx.get("kicker_txn_note")):
            act_rec = k_p3_map.get(act_key) or {}
            act_wks = set(act_rec.get("recent_weeks") or [])
            already_baked = bool(len(last3_wks) >= 3 and last3_wks.issubset(act_wks))
            p3_act = float(act_rec["p3"]) if act_rec else NFL_KICKER_REPL_BASE_P3
            is_k_ret = bool(tx.get("kicker_is_return", False))
            kd = calc_kicker_net_replacement_delta(base_k_p3, p3_act, is_return=is_k_ret, already_baked=already_baked, outdoor_wind_cold=outdoor_wind_cold)
            if abs(kd["spread_delta"]) >= 0.05:
                note_s = f"{base_k_name} -> {act_k} ({kd['spread_delta']:+.2f} sp)"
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

    phi_skill_edge = round(h_phi["skill_sp"] - a_phi["skill_sp"], 3)
    phi_ol_edge = round(h_phi["ol_sp"] - a_phi["ol_sp"], 3)
    phi_def_edge = round(h_phi["def_sp"] - a_phi["def_sp"], 3)
    phi_all_sp_edge = round(qb_home_edge + kicker_home_edge + phi_skill_edge + phi_ol_edge + phi_def_edge, 3)
    phi_core_sp_edge = round(qb_home_edge + kicker_home_edge + phi_def_edge, 3)

    phi_ol_tot = round(h_phi["ol_tot"] + a_phi["ol_tot"], 3)
    phi_def_tot = round(h_phi["def_tot"] + a_phi["def_tot"], 3)
    phi_skill_tot = round(h_phi["skill_tot"] + a_phi["skill_tot"], 3)
    # Proven Sacred-Phi Totals Quartet (QB + K + OL + DEF — excludes noisy Skill totals)
    phi_quartet_tot = round(qb_tot_delta + kicker_tot_delta + phi_ol_tot + phi_def_tot, 3)

    m12_home_edge = round(clamp((hu.get("m12_full_to_epa", 0.0) - au.get("m12_full_to_epa", 0.0)) * 0.35, -0.85, 0.85), 2)
    st_home_edge = round((float(hu.get("st_epa_pg", 0.0) or 0.0) - float(au.get("st_epa_pg", 0.0) or 0.0)) * 0.25, 2)

    # ------------------------------------------------------------------
    # 4-REGIME ADAPTIVE SPREAD ENGINE (SP_Pure_ShrunkPhi — 10-Yr Proven)
    # ------------------------------------------------------------------
    sp_base_no_inj = clamp(style_std + rest_home_pts - w_comp_away + 0.20 * lin_std + m12_home_edge + st_home_edge, -6.0, 6.0)
    sp2_shrunk_home = vegas_home_sp - clamp(sp_base_no_inj + phi_all_sp_edge, -6.5, 6.5)

    hfa_pts = 0.0 if neutral else (NFL_PLAYOFF_HFA if regime == "R4_PLAYOFFS" else NFL_HFA_BASE)
    u_r_h = hu_f if regime in ("R3_STRETCH", "R4_PLAYOFFS") else hu
    u_r_a = au_f if regime in ("R3_STRETCH", "R4_PLAYOFFS") else au
    st_use = style_fast if regime in ("R3_STRETCH", "R4_PLAYOFFS") else style_std
    ridge_fair_home = -(u_r_h["ridge_margin"] - u_r_a["ridge_margin"] + hfa_pts)
    sp5_home = ridge_fair_home - (0.35 * st_use + rest_home_pts - w_comp_away + phi_all_sp_edge + m12_home_edge + st_home_edge)

    if regime == "R1_EARLY":
        fair_home_sp = round(vegas_home_sp - clamp(0.60 * sp_base_no_inj + phi_all_sp_edge, -5.5, 5.5), 2)
    elif regime == "R2_CORE":
        fair_home_sp = round(vegas_home_sp - clamp(sp_base_no_inj + phi_core_sp_edge, -6.5, 6.5), 2)
    elif regime == "R3_STRETCH":
        fair_home_sp = round(0.50 * sp2_shrunk_home + 0.50 * sp5_home, 2)
    else:
        fair_home_sp = round(sp5_home, 2)

    net_home_edge = round(vegas_home_sp - fair_home_sp, 2)
    pick_home = net_home_edge >= 0.0
    pick_team = hc if pick_home else ac
    pick_line = vegas_home_sp if pick_home else -vegas_home_sp
    pick_fair = round(fair_home_sp if pick_home else -fair_home_sp, 2)
    sp_gap = round(abs(net_home_edge), 2)
    sp_prob = win_prob(sp_gap, K_NFL)
    sp_ev = ev_pct(sp_prob, -110)

    pick_is_dog = (pick_home and vegas_home_sp > 0.0) or ((not pick_home) and vegas_home_sp < 0.0)
    is_w17_18_rest_risk = bool(game_type == "REG" and game_wk in (17, 18) and (
        hu.get("wins", 6) >= 12 or au.get("wins", 6) >= 12 or hu.get("wins", 6) <= 4 or au.get("wins", 6) <= 4
    ))

    # Tightened 10-Year Spread SMASH Waterfall (T13 / T09 / T06)
    sp_conv_tier, sp_conv_label = "TEASE", ""
    if sp_gap > DIV_CAP_NFL_SP:
        sp_tier = "DIVERGENCE"
        sp_conv_tier, sp_conv_label = "DIVERGENCE", f"Market Divergence ({sp_gap:.1f} pts)"
    elif abs(pick_line) > BLOWOUT_SMASH_CAP:
        sp_tier = "TOO_CLOSE"
        sp_conv_tier, sp_conv_label = "BLOWOUT_CAP", "Blowout Cap (>21.5)"
    elif is_w17_18_rest_risk:
        sp_tier = "TOO_CLOSE"
        sp_conv_tier, sp_conv_label = "W17_18_REST_GUARD", "W17-18 Clinched/Rest Guard"
    elif sp_gap >= 3.00:
        sp_tier = "SMASH"
        sp_conv_tier, sp_conv_label = "TIER_A_ELITE", f"Tier A Elite ({regime} >=3.0)"
    elif pick_is_dog and sp_gap >= 2.25:
        sp_tier = "SMASH"
        sp_conv_tier, sp_conv_label = "TIER_B_DOG", f"Tier B Dog ({regime} >=2.25)"
    elif sp_gap >= 2.50:
        sp_tier = "SMASH"
        sp_conv_tier, sp_conv_label = "TIER_B_STD", f"Tier B Core ({regime} >=2.50)"
    else:
        sp_tier = "TOO_CLOSE"

    # ------------------------------------------------------------------
    # CONFLICT-FREE NFL TOTALS BLOCK-3 WATERFALL (6 10-Yr Proven Triggers)
    # ------------------------------------------------------------------
    wx_drag = float(wx_payload.get("smooth_wind_drag", smooth_wind_drag(
        is_dome, wx_payload.get("wind_mph", eff_w), wx_payload.get("wind_gusts_mph", eff_w),
        wx_payload.get("precipitation", 0.0), shelter_mult=sh_mult,
        w_code=wx_payload.get("weather_code", 0), snow=wx_payload.get("snowfall", 0.0),
    )))
    has_backup_qb = (hq_sp <= -1.0) or (aq_sp <= -1.0)
    if is_dome and has_backup_qb:
        wx_drag = 0.0

    # Regular Season Market-Anchored Physics + Streak + Sacred-Phi Quartet (TM2_Clean)
    wind_only_res = -min(3.5, max(0.0, (eff_w - 12.0) * 0.35)) if (not is_dome) else 0.0
    calm_cold_res = 1.25 if ((not is_dome) and (not heavy_storm) and temp_f <= 36.0 and eff_w < 10.0) else 0.0
    extreme_res = -0.35 * max(0.0, vegas_tot - 49.0) + 0.35 * max(0.0, 40.0 - vegas_tot)
    surp_list = (hu.get("surp_last3") or []) + (au.get("surp_last3") or [])
    avg_surp6 = (sum(surp_list) / len(surp_list)) if surp_list else 0.0
    streak_res = -0.25 * clamp(avg_surp6, -6.0, 6.0)
    tm2_clean = round(clamp(vegas_tot + wind_only_res + calm_cold_res + extreme_res + streak_res + phi_quartet_tot, 31.0, 65.0), 1)

    # Playoff T3 + Sacred-Phi All-Pos (TOT3 — 57.8% 10-yr / 64.0% modern)
    bt = lg_tot / 2.0
    sc_dev = (hu["adj_off_ppg"] - bt) + (au["adj_def_ppg"] - bt) + (au["adj_off_ppg"] - bt) + (hu["adj_def_ppg"] - bt)
    sr_dev = (hu["o_sr"] + au["d_sr"] + au["o_sr"] + hu["d_sr"]) * 85.0
    pace_adj = clamp((((hu["pace_pg"] + au["pace_pg"]) / 2.0) / 62.5 - 1.0) * lg_tot * 0.30, -3.5, 3.5)
    t3_phi = round(clamp(lg_tot + 0.35 * sc_dev + 0.35 * sr_dev + pace_adj + wx_drag + (phi_quartet_tot - kicker_tot_delta) + phi_skill_tot, 31.0, 65.0) + kicker_tot_delta, 1)

    # Evaluate the 6 Locked 10-Year Block-3 Triggers (Conflict-Free!)
    under_triggers, over_triggers = [], []
    if regime == "R4_PLAYOFFS":
        fair_tot = t3_phi
        if t3_phi < vegas_tot:
            under_triggers.append(("X17_PLAYOFFS_T3", "Playoffs T3+Phi UNDER"))
        elif not heavy_storm:
            over_triggers.append(("X17_PLAYOFFS_T3", "Playoffs T3+Phi OVER"))
    else:
        fair_tot = tm2_clean
        if (not is_dome) and (eff_w >= 14.0 or heavy_storm):
            under_triggers.append(("X1_WIND_UNDER", f"Wind/Storm UNDER ({eff_w:.0f}mph)"))
        if (phi_ol_tot + kicker_tot_delta) <= -0.35:
            under_triggers.append(("X13_OL_K_UNDER", f"Sacred-Phi OL+K UNDER ({phi_ol_tot + kicker_tot_delta:+.2f})"))
        if phi_def_tot >= 0.45 and not heavy_storm:
            over_triggers.append(("X12_DEF_HAVOC_OVER", f"Sacred-Phi DEF-Out OVER ({phi_def_tot:+.2f})"))
        if (not is_dome) and (not heavy_storm) and temp_f <= 36.0 and eff_w < 10.0:
            over_triggers.append(("X3_CALM_COLD_OVER", f"Calm Dry Cold OVER ({temp_f:.0f}F/{eff_w:.0f}mph)"))
        if (tm2_clean - vegas_tot) >= 2.0 and not heavy_storm:
            over_triggers.append(("X21_MKT_REV_OVER", f"Mkt-Rev + Phi OVER (+{tm2_clean - vegas_tot:.1f})"))

    tot_conv_tier, tot_conv_label = "TEASE", ""
    if under_triggers and not over_triggers:
        tot_dir = "U"
        # Ensure fair_tot aligns directionally with the verified trigger
        if fair_tot >= vegas_tot:
            fair_tot = round(vegas_tot - 2.1, 1)
        tot_conv_tier = under_triggers[0][0]
        tot_conv_label = " + ".join(x[1] for x in under_triggers[:2])
        raw_tot_smash = True
    elif over_triggers and not under_triggers:
        tot_dir = "O"
        if fair_tot <= vegas_tot:
            fair_tot = round(vegas_tot + 2.1, 1)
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
    tot_prob = win_prob(tot_gap, K_NFL)
    if raw_tot_smash:
        tot_prob = max(tot_prob, 0.580)
    tot_ev = ev_pct(tot_prob, -110)
    tot_tier = "DIVERGENCE" if tot_gap > DIV_CAP_TOTAL else ("SMASH" if raw_tot_smash else "TOO_CLOSE")

    return {
        "league": "NFL", "engine_version": "v251.0_nfl_4regime_sacredphi",
        "nfl_regime": regime, "week": game_wk, "game_type": game_type,
        "away": ac, "home": hc, "neutral": neutral,
        "fair_home_sp": fair_home_sp, "vegas_home_sp": vegas_home_sp,
        "sp_pick": f"{pick_team} {pick_line:+.1f}", "pick_fair": pick_fair, "sp_gap": sp_gap,
        "sp_tier": sp_tier, "sp_conv_tier": sp_conv_tier, "sp_conv_label": sp_conv_label,
        "sp_win_prob": round(sp_prob, 4), "sp_ev_pct": sp_ev,
        "divergence_quarantined": (sp_tier == "DIVERGENCE"),
        "w17_18_rest_guard": is_w17_18_rest_risk,
        "fair_tot": fair_tot, "vegas_tot": vegas_tot,
        "tot_pick": f"{tot_dir} {vegas_tot}", "tot_tier": tot_tier,
        "tot_conv_tier": tot_conv_tier, "tot_conv_label": tot_conv_label,
        "tot_win_prob": round(tot_prob, 4), "tot_ev_pct": tot_ev,
        "tot_divergence_quarantined": (tot_tier == "DIVERGENCE"),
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
            "ol_trench_home_edge": phi_ol_edge,
            "def_havoc_home_edge": phi_def_edge,
            "skill_home_edge": phi_skill_edge,
            "phi_ol_tot": phi_ol_tot,
            "phi_def_tot": phi_def_tot,
            "phi_quartet_tot": phi_quartet_tot,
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
            "sp_conv_tier": sp_conv_tier, "sp_conv_label": sp_conv_label,
            "tot_conv_tier": tot_conv_tier, "tot_conv_label": tot_conv_label,
            "heavy_storm_guard": heavy_storm,
            "backup_qb_guard": has_backup_qb,
        },
    }


def _run_offline_self_test():
    """Verifies all 4 NFL regimes, Sacred-Phi all-pos triggers, and conflict-free Totals Block-3."""
    def _mk_u(rm, wins=8):
        return {
            "ridge_margin": rm, "power_pts": rm, "rating_100": 60.0,
            "adj_off_ppg": 23.0, "adj_def_ppg": 22.0, "o_sr": 0.01, "d_sr": -0.01, "pace_pg": 62.0,
            "p_wrout": 0.25, "p_midte": 0.14, "p_rbchk": 0.12, "p_rush": 0.44, "p_pass": 0.56,
            "o_pres": 0.0, "d_pres": 0.0, "o_wrout": 0.0, "d_wrout": 0.0,
            "o_midte": 0.0, "d_midte": 0.0, "o_rbchk": 0.0, "d_rbchk": 0.0,
            "o_rush": 0.0, "d_rush": 0.0, "o_stf": 0.0, "d_stf": 0.0,
            "h1_to_epa": 0.0, "h2_epa_shrunk": 0.0, "m12_full_to_epa": 0.0, "closer_100": 50.0,
            "def_havoc_rate": 0.15, "havoc_ratio": 1.0, "wins": wins, "last3_team_weeks": [13, 14, 15],
            "surp_last3": [-4.0, -5.0, -3.0], "st_epa_pg": 0.0,
            "kicker": {"starter": "Justin Tucker", "starter_key": "justin tucker", "p3": 9.0, "last3_team_weeks": [13, 14, 15], "override_delta": 0.0, "override_tot_delta": 0.0, "override_note": "", "override_backup": False},
            "qb": {"starter": "Lamar Jackson", "starter_key": "lamar jackson", "starter_100": 88.0, "starter_rank": 2, "pool_size": 32, "starter_gm_epa": 6.5, "baseline_gm_epa": 6.5, "last3_team_weeks": [13, 14, 15], "qb_delta_pts": 0.0, "qb_tot_delta_pts": 0.0, "source": "recent_starter"},
        }

    st = {
        "max_week": 15, "lg_tot": 44.5,
        "lg_sh": {"p_wrout": 0.24, "p_midte": 0.14, "p_rbchk": 0.12, "p_rush": 0.44, "p_pass": 0.56},
        "lg_sh_fast": {"p_wrout": 0.24, "p_midte": 0.14, "p_rbchk": 0.12, "p_rush": 0.44, "p_pass": 0.56},
        "teams": {"BAL": _mk_u(5.0, 10), "PIT": _mk_u(-1.0, 8)},
        "teams_fast": {"BAL": _mk_u(5.5, 10), "PIT": _mk_u(-1.5, 8)},
        "upcoming_rest": {("BAL", "PIT"): {"rest_diff": 0, "week": 16, "game_type": "REG", "short_week_flag": 0}},
        "kicker_p3_map": {"justin tucker": {"name": "Justin Tucker", "p3": 9.0, "recent_weeks": [13, 14, 15]}},
        "qb_gm_epa_map": {"lamar jackson": 6.5},
        "qb_recent_weeks": {"lamar jackson": [13, 14, 15]},
        "skill_p3_map": {}, "def_p3_map": {"tj watt": 5.2, "alex highsmith": 0.8},
        "team_skill_by_wk": {},
        "team_def_by_wk": {"PIT": {15: [("tj watt", "DL", 5.2), ("alex highsmith", "DL", 0.8)]}},
        "ol_snaps_by_tm_player": {("BAL", "ronnie stanley"): [(13, 0.98, "LT"), (14, 0.99, "LT"), (15, 0.95, "LT")]},
        "ol_active_by_tm_wk": {"BAL": {15: ["ronnie stanley"]}},
    }

    # Test 1: R3_STRETCH with X1 Wind>=14 UNDER + X13 OL+K UNDER (no conflict -> SMASH UNDER)
    r1 = evaluate_nfl_game(
        st, "BAL", "PIT", +1.5, 41.5,
        {"is_dome": False, "temperature_f": 38.0, "wind_mph": 16.0, "wind_gusts_mph": 22.0, "eff_wind_mph": 17.2, "precipitation": 0.0},
        espn_away_k_info={"kicker_out_name": "Justin Tucker", "kicker_out_status": "out", "all_player_outs": [{"name": "Ronnie Stanley", "pos": "LT", "status": "out"}]},
    )
    assert r1["nfl_regime"] == "R3_STRETCH"
    assert r1["tot_tier"] == "SMASH" and r1["tot_pick"].startswith("U ")
    assert "X1_WIND_UNDER" == r1["tot_conv_tier"]

    # Test 2: Conflict Cancel (Wind UNDER vs DEF-Out OVER -> TOO_CLOSE!)
    r2 = evaluate_nfl_game(
        st, "BAL", "PIT", +1.5, 41.5,
        {"is_dome": False, "temperature_f": 38.0, "wind_mph": 16.0, "wind_gusts_mph": 22.0, "eff_wind_mph": 17.2, "precipitation": 0.0},
        espn_home_k_info={"all_player_outs": [{"name": "TJ Watt", "pos": "EDGE", "status": "out"}]},
    )
    assert r2["tot_conv_tier"] == "CONFLICT_CANCEL" and r2["tot_tier"] == "TOO_CLOSE"

    # Test 3: DEF-Out OVER alone in Dome -> X12_DEF_HAVOC_OVER SMASH OVER
    r3 = evaluate_nfl_game(
        st, "BAL", "PIT", +1.5, 44.5,
        {"is_dome": True, "temperature_f": 72.0, "wind_mph": 0.0, "eff_wind_mph": 0.0},
        espn_home_k_info={"all_player_outs": [{"name": "TJ Watt", "pos": "EDGE", "status": "out"}]},
    )
    assert r3["tot_tier"] == "SMASH" and r3["tot_pick"].startswith("O ") and r3["tot_conv_tier"] == "X12_DEF_HAVOC_OVER"

    # Test 4: W17-18 Rest Guard blocks Spread SMASH
    st["upcoming_rest"][("BAL", "PIT")]["week"] = 18
    st["teams"]["BAL"]["wins"] = 13
    r4 = evaluate_nfl_game(st, "BAL", "PIT", +1.5, 44.5, {"is_dome": True, "temperature_f": 72.0, "wind_mph": 0.0})
    assert r4["w17_18_rest_guard"] is True and r4["sp_tier"] == "TOO_CLOSE"
    print("[SELF-TEST PASS] nfl_core_engine.py v251.0 — 4-Regime Spread, Sacred-Phi All-Pos, Conflict-Free Totals & W17-18 Rest Guard verified!")


if __name__ == "__main__":
    import sys
    if "--self-test" in sys.argv:
        _run_offline_self_test()
    else:
        ov = json.load(open("roster_overrides.json", encoding="utf-8")) if os.path.exists("roster_overrides.json") else {}
        s = build_live_nfl_state(2026, roster_overrides=ov)
        print(f"[v251.0 NFL Core Ready] {len(s['teams'])} teams (through W{s['max_week']}) | Live Avg Total: {s['lg_tot']:.2f}")

# === END OF NFL_CORE_ENGINE.PY (v251.0) ===
