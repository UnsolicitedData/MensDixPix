#!/usr/bin/env python3
"""
DIXPIX DAVINCI CLOSED-LOOP AUTO-TUNING CALIBRATOR (v1.0 -- NFL / NCAAF / MEN'S CBB)
===================================================================================
100% isolated to DaVinci Mode (NEVER mutates Tip, Balls Deep, Layer 1/2 ratings, or Ledger grades).

Closed-Loop Learning Workflow:
  1. At Pre-Kick / Pre-Tip Lock: freezes a compact top-6 (Football) or top-8 (CBB) `davinci_players`
     snapshot (~0.6 KB/game) inside the ledger receipt.
  2. When a game grades FINAL: pulls the real player box score via $0 ESPN Summary JSON
     (`site.api.espn.com/.../summary?event={eid}`), attaches compact `actual_player_box` to the receipt,
     and snaps the DaVinci 4-Stage Cascade to the ACTUAL final margin & total (separating
     score-prediction error from game-script-to-player elasticity error).
  3. Updates rolling Empirical Bayes calibration multipliers & regime-bucketed elasticity slopes
     (`close`, `blowout`, `shootout`/`uptempo`, `grind`, `global`), clamped strictly inside
     [0.84, 1.18] (N0=24 shrinkage prior) so single outlier games can never destabilize future sliders.
  4. Persists `davinci_calibration` in `data.json` / `hoops_data.json` for live browser consumption
     by `js/davinci_engine.js`, while expiring raw per-game `actual_player_box` after 30d (CBB) / 60d (FB).
"""

from datetime import datetime, timedelta, timezone
import math
import re
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixDaVinciCalibrator/1.0",
    "Accept": "application/json",
}

CAL_VERSION = "v1.1_dampened_committee_closed_loop_davinci"
EB_PRIOR_N0 = 24.0
MULT_LO = 0.84
MULT_HI = 1.18
MAX_ESPN_BOX_FETCHES_PER_RUN = 16


def _clamp(v, lo, hi):
    return max(lo, min(hi, float(v)))


def _soft_stack_mult(d_fib, d_def, d_ovd, cap=0.15):
    raw_d = float(d_fib) + float(d_def) + float(d_ovd)
    return 1.0 + cap * math.tanh(raw_d / max(0.05, float(cap)))


def _norm_player_key(name):
    return re.sub(r"[^a-z0-9]+", " ", str(name or "").lower()).strip()


def _parse_score_str(score_str):
    if not score_str or not isinstance(score_str, str):
        return None
    m = re.search(r"\s(\d+)\s*-\s*[A-Za-z0-9().&]+\s+(\d+)", score_str)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None


def _safe_float(v, default=0.0):
    if v in (None, "", "--", "NA", "NaN"):
        return float(default)
    try:
        x = float(v)
        return x if (not math.isnan(x) and not math.isinf(x)) else float(default)
    except Exception:
        return float(default)


# ==============================================================================
# 1. COMPACT PRE-LOCK SNAPSHOT BUILDER (~0.6 KB PER GAME)
# ==============================================================================
def compact_davinci_players_for_snapshot(players_list, sport="football"):
    """Compacts `davinci_players` to essential numeric fields for lightweight ledger freezing."""
    if not isinstance(players_list, list) or not players_list:
        return []
    out = []
    if sport == "ncaab":
        for p in players_list[:8]:
            if not isinstance(p, dict) or not p.get("name"):
                continue
            out.append({
                "pos": str(p.get("slot") or p.get("pos") or "G/F"),
                "starter": bool(p.get("starter", True)),
                "name": str(p["name"]),
                "mpg": round(_safe_float(p.get("mpg"), 24.0), 1),
                "ppg": round(_safe_float(p.get("ppg"), 8.0), 1),
                "rpg": round(_safe_float(p.get("rpg"), 3.5), 1),
                "apg": round(_safe_float(p.get("apg"), 2.0), 1),
                "tpm_pg": round(_safe_float(p.get("tpm_pg"), 1.0), 1),
                "fib5_form_ratio": round(_safe_float(p.get("fib5_form_ratio"), 1.0), 3),
                "var_pts": round(_safe_float(p.get("var_pts"), 22.0), 1),
            })
        return out

    # Football (NFL / NCAA)
    for p in players_list[:7]:
        if not isinstance(p, dict) or not p.get("name"):
            continue
        role = str(p.get("role") or "").upper()
        item = {
            "pos": str(p.get("pos") or role),
            "role": role,
            "name": str(p["name"]),
            "fib5_form_ratio": round(_safe_float(p.get("fib5_form_ratio"), 1.0), 3),
            "var_yds": round(_safe_float(p.get("var_yds"), 480.0), 1),
        }
        if role == "QB":
            item.update({
                "pass_yds_pg": round(_safe_float(p.get("pass_yds_pg"), 220.0), 1),
                "pass_att_pg": round(_safe_float(p.get("pass_att_pg"), 31.0), 1),
                "pass_td_pg": round(_safe_float(p.get("pass_td_pg"), 1.4), 2),
                "rush_yds_pg": round(_safe_float(p.get("rush_yds_pg"), 16.0), 1),
            })
        elif role == "RB":
            item.update({
                "car_pg": round(_safe_float(p.get("car_pg"), 11.0), 1),
                "rush_yds_pg": round(_safe_float(p.get("rush_yds_pg"), 52.0), 1),
                "rec_pg": round(_safe_float(p.get("rec_pg"), 2.0), 1),
                "rec_yds_pg": round(_safe_float(p.get("rec_yds_pg"), 15.0), 1),
                "td_pg": round(_safe_float(p.get("td_pg"), 0.45), 2),
                "carry_share": round(_safe_float(p.get("carry_share"), 0.0), 3),
                "target_share": round(_safe_float(p.get("target_share"), 0.0), 3),
            })
        else:
            item.update({
                "rec_pg": round(_safe_float(p.get("rec_pg"), 3.5), 1),
                "rec_yds_pg": round(_safe_float(p.get("rec_yds_pg"), 46.0), 1),
                "td_pg": round(_safe_float(p.get("td_pg"), 0.35), 2),
                "target_share": round(_safe_float(p.get("target_share"), 0.0), 3),
            })
        out.append(item)
    return out


# ==============================================================================
# 2. FREE ESPN ACTUAL PLAYER BOX SCORE FETCHER ($0 CREDITS)
# ==============================================================================
def fetch_espn_actual_player_box(event_id, league="NFL", home_code="", away_code="", swapped=False):
    """Fetches actual completed player box scores from ESPN Summary JSON ($0, zero API key)."""
    eid = str(event_id or "").strip()
    if not eid or eid.startswith(("ts_", "thescore_")):
        return None
    if eid.startswith("espn_"):
        eid = eid[5:]
    lg = str(league or "NFL").upper()
    if lg == "NCAAB":
        url = f"https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/summary?event={eid}"
    elif lg == "NCAA":
        url = f"https://site.api.espn.com/apis/site/v2/sports/football/college-football/summary?event={eid}"
    else:
        url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={eid}"

    try:
        r = requests.get(url, headers=HEADERS, timeout=7)
        if r.status_code != 200:
            return None
        data = r.json()
    except Exception:
        return None

    box = data.get("boxscore") or {}
    players_groups = box.get("players") or []
    if not players_groups:
        return None

    # Determine home/away mapping from header competitors when present
    hdr_comp = ((data.get("header") or {}).get("competitions") or [{}])[0]
    espn_home_tid, espn_away_tid = "", ""
    for comp in (hdr_comp.get("competitors") or []):
        tid = str((comp.get("team") or {}).get("id") or "")
        if comp.get("homeAway") == "home":
            espn_home_tid = tid
        elif comp.get("homeAway") == "away":
            espn_away_tid = tid

    if swapped:
        espn_home_tid, espn_away_tid = espn_away_tid, espn_home_tid

    hc_u = str(home_code or "").upper()
    ac_u = str(away_code or "").upper()
    out_sides = {"home": {}, "away": {}}

    for idx_g, grp in enumerate(players_groups):
        t_obj = grp.get("team") or {}
        tid = str(t_obj.get("id") or "")
        ab = str(t_obj.get("abbreviation") or "").upper()
        if tid and tid == espn_home_tid:
            side = "home"
        elif tid and tid == espn_away_tid:
            side = "away"
        elif ab and hc_u and ab == hc_u:
            side = "home"
        elif ab and ac_u and ab == ac_u:
            side = "away"
        else:
            side = "away" if idx_g == 0 else "home"

        side_map = out_sides[side]

        if lg == "NCAAB":
            for st_blk in (grp.get("statistics") or []):
                labels = [str(x or "").upper() for x in (st_blk.get("labels") or st_blk.get("names") or [])]
                if not labels:
                    continue
                i_min = labels.index("MIN") if "MIN" in labels else -1
                i_pts = labels.index("PTS") if "PTS" in labels else -1
                i_reb = labels.index("REB") if "REB" in labels else -1
                i_ast = labels.index("AST") if "AST" in labels else -1
                i_3pt = next((k for k, lbl in enumerate(labels) if lbl in ("3PT", "3PM", "3FG")), -1)
                for ath_row in (st_blk.get("athletes") or []):
                    ath = ath_row.get("athlete") or {}
                    nm = str(ath.get("displayName") or ath.get("shortName") or "").strip()
                    stats = ath_row.get("stats") or []
                    if not nm or not stats:
                        continue
                    def _g(ix):
                        return stats[ix] if (0 <= ix < len(stats)) else "0"
                    tpm_v = 0.0
                    raw_3 = str(_g(i_3pt))
                    if "-" in raw_3:
                        tpm_v = _safe_float(raw_3.split("-", 1)[0], 0.0)
                    else:
                        tpm_v = _safe_float(raw_3, 0.0)
                    min_v = _safe_float(str(_g(i_min)).split(":", 1)[0], 0.0)
                    if min_v <= 0.0 and _safe_float(_g(i_pts), 0.0) <= 0.0:
                        continue
                    side_map[nm] = {
                        "min": round(min_v, 1),
                        "pts": round(_safe_float(_g(i_pts), 0.0), 1),
                        "reb": round(_safe_float(_g(i_reb), 0.0), 1),
                        "ast": round(_safe_float(_g(i_ast), 0.0), 1),
                        "tpm": round(tpm_v, 1),
                    }
        else:
            # Football passing / rushing / receiving
            for st_blk in (grp.get("statistics") or []):
                cat = str(st_blk.get("name") or "").lower()
                if cat not in ("passing", "rushing", "receiving"):
                    continue
                labels = [str(x or "").upper() for x in (st_blk.get("labels") or st_blk.get("keys") or [])]
                i_yds = labels.index("YDS") if "YDS" in labels else -1
                i_td = labels.index("TD") if "TD" in labels else -1
                i_rec = labels.index("REC") if "REC" in labels else -1
                i_car = labels.index("CAR") if "CAR" in labels else -1
                for ath_row in (st_blk.get("athletes") or []):
                    ath = ath_row.get("athlete") or {}
                    nm = str(ath.get("displayName") or ath.get("shortName") or "").strip()
                    stats = ath_row.get("stats") or []
                    if not nm or not stats:
                        continue
                    rec_p = side_map.setdefault(nm, {})
                    def _gf(ix):
                        return _safe_float(stats[ix], 0.0) if (0 <= ix < len(stats)) else 0.0
                    if cat == "passing":
                        rec_p["pass_yds"] = round(_gf(i_yds), 1)
                        rec_p["pass_td"] = int(round(_gf(i_td)))
                    elif cat == "rushing":
                        rec_p["rush_yds"] = round(_gf(i_yds), 1)
                        rec_p["car"] = int(round(_gf(i_car)))
                        rec_p["tds"] = int(rec_p.get("tds", 0)) + int(round(_gf(i_td)))
                    elif cat == "receiving":
                        rec_p["rec"] = int(round(_gf(i_rec)))
                        rec_p["rec_yds"] = round(_gf(i_yds), 1)
                        rec_p["tds"] = int(rec_p.get("tds", 0)) + int(round(_gf(i_td)))

    if not out_sides["home"] and not out_sides["away"]:
        return None
    # Trim each side to top 10 highest-volume players to keep JSON lean
    for side in ("home", "away"):
        if len(out_sides[side]) > 10:
            if lg == "NCAAB":
                ranked = sorted(out_sides[side].items(), key=lambda kv: (kv[1].get("min", 0), kv[1].get("pts", 0)), reverse=True)
            else:
                ranked = sorted(out_sides[side].items(), key=lambda kv: (kv[1].get("pass_yds", 0) + kv[1].get("rush_yds", 0) + kv[1].get("rec_yds", 0)), reverse=True)
            out_sides[side] = dict(ranked[:10])
    return out_sides


# ==============================================================================
# 3. 1:1 PYTHON MIRROR OF DAVINCI 4-STAGE CASCADE (SNAPPED TO ACTUAL SCORE)
# ==============================================================================
def _match_actual_player(p_name, side_actual_map):
    if not p_name or not isinstance(side_actual_map, dict):
        return None
    if p_name in side_actual_map:
        return side_actual_map[p_name]
    nk = _norm_player_key(p_name)
    for k, v in side_actual_map.items():
        if _norm_player_key(k) == nk:
            return v
    toks = nk.split()
    if len(toks) >= 2 and len(toks[-1]) >= 4:
        for k, v in side_actual_map.items():
            kt = _norm_player_key(k).split()
            if len(kt) >= 2 and kt[-1] == toks[-1] and kt[0][:1] == toks[0][:1]:
                return v
    return None


def _football_regime_bucket(abs_margin, total_pts, is_ncaa=False, high_wind=False):
    if high_wind or total_pts <= (45.0 if is_ncaa else 40.0):
        return "grind"
    if total_pts >= (58.0 if is_ncaa else 50.0):
        return "shootout"
    if abs_margin >= 11.0:
        return "blowout"
    return "close"


def _hoops_regime_bucket(abs_margin, total_pts):
    if abs_margin >= 15.0:
        return "blowout"
    if total_pts >= 152.0:
        return "uptempo"
    if total_pts <= 134.0:
        return "grind"
    return "close"


def _project_football_baseline_snapped(snap, league, h_pts, a_pts):
    """Computes UNCALIBRATED baseline 4-Stage DaVinci projections snapped to actual final score.
    Using uncalibrated baseline projections guarantees EB shrinkage never double-compounds!"""
    is_ncaa = (str(league or "NFL").upper() == "NCAA")
    lg_avg = 26.5 if is_ncaa else 22.5
    pool_n = 136.0 if is_ncaa else 32.0
    env = snap.get("environmental_payload") or {}
    is_dome = bool(env.get("is_dome", False))
    eff_w = 0.0 if is_dome else _safe_float(env.get("eff_wind_mph", env.get("wind_mph", 0.0)), 0.0)
    heavy_storm = (not is_dome) and (bool(env.get("heavy_storm", False)) or _safe_float(env.get("precipitation"), 0.0) >= 2.3)
    wind_pass_trim = _clamp(1.0 - max(0.0, eff_w - 12.0) * 0.013 - (0.07 if heavy_storm else 0.0), 0.76, 1.0) if ((not is_dome) and (eff_w >= 14.0 or heavy_storm)) else 1.0
    wind_rush_boost = (1.0 + (1.0 - wind_pass_trim) * 0.55) if wind_pass_trim < 1.0 else 1.0

    tt = snap.get("team_telemetry") or {}
    results = []
    for side, opp_side, my_pts, opp_pts in (("home", "away", float(h_pts), float(a_pts)), ("away", "home", float(a_pts), float(h_pts))):
        tel = tt.get(side) or {}
        opp_tel = tt.get(opp_side) or {}
        roster = tel.get("davinci_players") or []
        if not roster:
            continue
        team_margin = my_pts - opp_pts
        base_off = _clamp(_safe_float(tel.get("adj_off_ppg"), lg_avg), 12.0, 46.0)
        opp_def = _clamp(_safe_float(opp_tel.get("adj_def_ppg"), lg_avg), 12.0, 44.0)
        opp_def_rk = _safe_float(opp_tel.get("def_rank"), pool_n / 2.0)
        opp_pass_rk = _safe_float(opp_tel.get("def_pass_rank"), opp_def_rk)
        opp_rush_rk = _safe_float(opp_tel.get("def_rush_rank"), opp_def_rk)
        opp_def_soft = _clamp((opp_def_rk - pool_n / 2.0) / (pool_n / 2.0), -1.0, 1.0)
        opp_pass_soft = _clamp((opp_pass_rk - pool_n / 2.0) / (pool_n / 2.0), -1.0, 1.0)
        opp_rush_soft = _clamp((opp_rush_rk - pool_n / 2.0) / (pool_n / 2.0), -1.0, 1.0)

        # v1.1 Dampened tanh Stack + Committee Pool Conservation (1:1 parity with js/davinci_engine.js v1.3)
        f_ovd = _clamp(((base_off / lg_avg) * (opp_def / lg_avg)) ** 0.24, 0.91, 1.09)
        base_pr = _clamp(_safe_float(tel.get("pass_rate"), 0.48 if is_ncaa else 0.56), 0.16, 0.74)
        base_rr = 1.0 - base_pr
        vol_f = _clamp(my_pts / base_off, 0.68, 1.40)
        pr_shift = _clamp((-team_margin * 0.0085) - (1.0 - wind_pass_trim) * 0.30, -0.18, 0.18)
        eff_pr = _clamp(base_pr + pr_shift, 0.18, 0.78)
        eff_rr = 1.0 - eff_pr
        pass_tilt = _clamp((eff_pr / max(0.16, base_pr)) * (vol_f ** 0.18) * wind_pass_trim, 0.72, 1.38)
        rush_tilt = _clamp((eff_rr / max(0.22, base_rr)) * (vol_f ** 0.20) * wind_rush_boost, 0.68, 1.38)
        top_starve = (team_margin <= -10.0)

        active_rbs = [p for p in roster if str(p.get("role") or "").upper() == "RB"]
        qb_raw = next((p for p in roster if str(p.get("role") or "").upper() == "QB"), None)
        qb_base_car = _clamp(_safe_float((qb_raw or {}).get("car_pg"), 5.5 if is_ncaa else 3.6), 1.0, 14.0)
        base_rb_car_sum = sum(max(1.5, _safe_float(r.get("car_pg"), _safe_float(r.get("carry_share"), 0.35) * 24.0)) for r in active_rbs)
        team_plays = _clamp(_safe_float(tel.get("pace_pg"), 68.5 if is_ncaa else 62.5) * (vol_f ** 0.24), 48.0, 86.0)
        non_rb_rush_share = _clamp((qb_base_car + 1.4) / max(18.0, base_rb_car_sum + qb_base_car + 1.4), 0.11, 0.28)
        rb_w = []
        for idx_r, r in enumerate(active_rbs):
            cs = _safe_float(r.get("carry_share"), 0.0)
            cp = _safe_float(r.get("car_pg"), 0.0)
            rb_w.append(cs if cs > 0.04 else (cp if cp > 0.5 else (0.58 if idx_r == 0 else (0.30 if idx_r == 1 else 0.12))))
        rb_w_sum = sum(rb_w) or 1.0
        rb_share_map = {}
        for idx_r, r in enumerate(active_rbs):
            sh = (rb_w[idx_r] / rb_w_sum) if len(active_rbs) >= 2 else _clamp(_safe_float(r.get("carry_share"), 0.66), 0.52, 0.74)
            rb_share_map[_norm_player_key(r.get("name"))] = sh

        qb_proj_y = None
        rb_staging = []
        rec_staging = []

        for p in roster:
            role = str(p.get("role") or "").upper()
            f5_r = _clamp(1.0 + (_safe_float(p.get("fib5_form_ratio"), 1.0) - 1.0) * 0.42, 0.94, 1.06)
            if role == "QB":
                base_y = _safe_float(p.get("pass_yds_pg"), 0.0)
                if base_y < 80.0:
                    continue
                f_pvd = _clamp(1.0 + opp_pass_soft * 0.050, 0.92, 1.08)
                if f_pvd < 1.0 and (eff_pr >= 0.58 or team_margin <= -4.0):
                    f_pvd = 1.0 - ((1.0 - f_pvd) * 0.50)
                comp_m = _soft_stack_mult(f5_r - 1.0, f_pvd - 1.0, (f_ovd - 1.0) * 0.65, 0.15)
                f_scr = _clamp(0.35 * (vol_f ** 0.45) + 0.65 * pass_tilt, 0.72, 1.30)
                proj = round(_clamp(base_y * _clamp(comp_m * f_scr, 0.70, 1.32), 125.0, 395.0), 1)
                qb_proj_y = proj
                results.append({"side": side, "name": p["name"], "stat": "qb_pass_yds", "proj": proj, "tol_abs": 45.0, "tol_pct": 0.22, "margin": team_margin})
            elif role == "RB":
                base_y = _safe_float(p.get("rush_yds_pg"), 0.0)
                if base_y < 22.0:
                    continue
                f_pvd = _clamp(1.0 + opp_rush_soft * 0.055, 0.92, 1.08)
                comp_e = _soft_stack_mult(f5_r - 1.0, f_pvd - 1.0, (f_ovd - 1.0) * 0.55, 0.15)
                car_m = _clamp(rush_tilt * (vol_f ** 0.26) * (0.80 if top_starve else 1.0), 0.62, 1.32)
                raw_y = _clamp(base_y * car_m * (comp_e ** 0.85), 12.0, 175.0)
                base_ypc = _clamp(base_y / max(3.0, _safe_float(p.get("car_pg"), 12.0)), 3.2, 5.8)
                rb_staging.append({
                    "name": p["name"], "raw_y": raw_y, "ypc": base_ypc, "eff": comp_e,
                    "share": rb_share_map.get(_norm_player_key(p.get("name")), 0.50),
                })
            elif role in ("WR", "TE"):
                base_y = _safe_float(p.get("rec_yds_pg"), 0.0)
                base_r = _safe_float(p.get("rec_pg"), 0.0)
                f_pvd = _clamp(1.0 + opp_pass_soft * 0.055, 0.92, 1.08)
                comp_e = _soft_stack_mult(f5_r - 1.0, f_pvd - 1.0, (f_ovd - 1.0) * 0.50, 0.15)
                rec_m = _clamp(comp_e * pass_tilt * (vol_f ** 0.26), 0.68, 1.38)
                if base_y >= 24.0:
                    proj_y = round(_clamp(base_y * rec_m * (wind_pass_trim if role == "WR" else 1.0), 10.0, 175.0), 1)
                    rec_staging.append({"side": side, "name": p["name"], "stat": "wr_rec_yds", "proj": proj_y, "tol_abs": 22.0, "tol_pct": 0.32, "margin": team_margin})
                if base_r >= 3.0:
                    proj_r = round(_clamp(base_r * (rec_m ** 0.80), 1.0, 13.0), 1)
                    results.append({"side": side, "name": p["name"], "stat": "wr_rec", "proj": proj_r, "tol_abs": 2.0, "tol_pct": 0.32, "margin": team_margin})

        if rb_staging:
            team_rush_att = _clamp(team_plays * eff_rr, 14.0, 44.0)
            rb_pool_car = max(10.0, team_rush_att * (1.0 - non_rb_rush_share))
            sh_tot = max(0.1, sum(r["share"] for r in rb_staging))
            avg_ypc = sum(r["ypc"] * r["share"] for r in rb_staging) / sh_tot
            avg_eff = sum(r["eff"] * r["share"] for r in rb_staging) / sh_tot
            pool_yds = _clamp(rb_pool_car * avg_ypc * (avg_eff ** 0.85), 42.0, 215.0)
            for r in rb_staging:
                py = pool_yds * r["share"] * _clamp(r["ypc"] / max(3.2, avg_ypc), 0.88, 1.14)
                final_y = round(_clamp((0.65 * py) + (0.35 * r["raw_y"]), 12.0, 165.0), 1)
                results.append({"side": side, "name": r["name"], "stat": "rb_rush_yds", "proj": final_y, "tol_abs": 22.0, "tol_pct": 0.30, "margin": team_margin})

        if rec_staging:
            if qb_proj_y and sum(x["proj"] for x in rec_staging) > 40.0:
                ratio = _clamp((qb_proj_y * 0.78) / sum(x["proj"] for x in rec_staging), 0.78, 1.15)
                for x in rec_staging:
                    x["proj"] = round(x["proj"] * ratio, 1)
            results.extend(rec_staging)
    return results, (eff_w >= 14.0 or heavy_storm)


def _project_hoops_baseline_snapped(snap, h_pts, a_pts):
    """Computes UNCALIBRATED baseline 4-Stage CBB DaVinci projections snapped to actual final score."""
    abs_margin = abs(float(h_pts) - float(a_pts))
    is_blowout = (abs_margin >= 16.0)
    is_tight = (abs_margin <= 5.0)
    tt = snap.get("team_telemetry") or {}
    sight = str(snap.get("sightline_type") or (snap.get("environmental_payload") or {}).get("sightline_type") or "campus")
    sight_drag = 0.90 if sight == "dome" else (0.92 if sight == "ballroom" else 1.0)
    results = []

    for side, opp_side, my_pts in (("home", "away", float(h_pts)), ("away", "home", float(a_pts))):
        tel = tt.get(side) or {}
        opp_tel = tt.get(opp_side) or {}
        roster = tel.get("davinci_players") or []
        if not roster:
            continue
        pool_n = _safe_float(opp_tel.get("def_pool_size"), 364.0)
        sum_ppg = sum(_safe_float(p.get("ppg"), 0.0) for p in roster)
        base_tm = _clamp(sum_ppg if sum_ppg > 40.0 else _safe_float(tel.get("adj_o"), 105.0) * 0.68, 56.0, 96.0)
        sc_f = _clamp(my_pts / base_tm, 0.72, 1.36)
        adj_o = _safe_float(tel.get("adj_o"), 105.5)
        opp_d = _safe_float(opp_tel.get("adj_d"), 105.5)
        opp_rk = _safe_float(opp_tel.get("def_rank"), pool_n / 2.0)
        opp_soft = _clamp((opp_rk - pool_n / 2.0) / (pool_n / 2.0), -1.0, 1.0)
        f_ovd = _clamp(((adj_o / 105.5) * (opp_d / 105.5)) ** 0.36, 0.88, 1.15)
        opp_dreb = _safe_float(opp_tel.get("dreb_pct"), 71.0)
        opp_zone = bool(opp_tel.get("is_zone_def") or opp_tel.get("def_style") == "ZONE_SHELL")
        opp_press = bool(opp_tel.get("is_pressure_def") or opp_tel.get("def_style") == "PRESSURE")
        reb_m = _clamp(1.0 + (71.0 - opp_dreb) * 0.015 + (my_pts - base_tm) * 0.004, 0.85, 1.20)
        ast_m = _clamp(sc_f * (1.09 if opp_zone else (0.93 if opp_press else 1.0)), 0.78, 1.28)

        for idx_p, p in enumerate(roster[:7]):
            is_st = bool(p.get("starter", idx_p < 5))
            f5 = _clamp(1.0 + (_safe_float(p.get("fib5_form_ratio"), 1.0) - 1.0) * 0.52, 0.85, 1.18)
            f_st1 = _clamp(f5 * _clamp(1.0 + opp_soft * 0.065, 0.93, 1.08), 0.83, 1.22)
            min_m = (0.90 if is_st else 1.22) if is_blowout else ((1.06 if is_st else 0.88) if is_tight else 1.0)
            pts_m = _clamp(f_st1 * (f_ovd ** 0.45) * sc_f * min_m, 0.65, 1.48)
            if _safe_float(p.get("ppg"), 0.0) >= 6.5:
                proj_p = round(_clamp(_safe_float(p.get("ppg"), 10.0) * pts_m, 2.5, 38.0), 1)
                results.append({"side": side, "name": p["name"], "stat": "cbb_pts", "proj": proj_p, "tol_abs": 4.5, "tol_pct": 0.28, "is_starter": is_st, "is_blowout": is_blowout})
            if _safe_float(p.get("rpg"), 0.0) >= 4.5:
                proj_r = round(_clamp(_safe_float(p.get("rpg"), 4.0) * reb_m * (f_st1 ** 0.35) * min_m, 0.8, 18.0), 1)
                results.append({"side": side, "name": p["name"], "stat": "cbb_reb", "proj": proj_r, "tol_abs": 2.5, "tol_pct": 0.32, "is_starter": is_st, "is_blowout": is_blowout})
            if _safe_float(p.get("apg"), 0.0) >= 3.0:
                proj_a = round(_clamp(_safe_float(p.get("apg"), 2.5) * ast_m * min_m, 0.5, 13.5), 1)
                results.append({"side": side, "name": p["name"], "stat": "cbb_ast", "proj": proj_a, "tol_abs": 2.0, "tol_pct": 0.34, "is_starter": is_st, "is_blowout": is_blowout})
            if _safe_float(p.get("tpm_pg"), 0.0) >= 1.6:
                proj_3 = round(_clamp(_safe_float(p.get("tpm_pg"), 1.5) * (pts_m ** 0.85) * sight_drag * (1.10 if opp_zone else 1.0), 0.2, 7.0), 1)
                results.append({"side": side, "name": p["name"], "stat": "cbb_tpm", "proj": proj_3, "tol_abs": 1.2, "tol_pct": 0.40, "is_starter": is_st, "is_blowout": is_blowout})
    return results


# ==============================================================================
# 4. EMPIRICAL BAYES AUTO-TUNING ENGINE (IDEMPOTENT, TOLERANCE-CLAMPED)
# ==============================================================================
def _init_calibration_state(sport="football"):
    return {
        "version": CAL_VERSION,
        "sport": sport,
        "prior_n0": EB_PRIOR_N0,
        "clamp_bounds": [MULT_LO, MULT_HI],
        "games_learned": 0,
        "obs_learned": 0,
        "overall_within_tol_pct": 0.0,
        "last_updated": "",
        "calibrated_game_ids": [],
        "leagues": {},
    }


def _recompute_bucket_params(bkt):
    n = int(bkt.get("n", 0) or 0)
    sp = float(bkt.get("sum_proj", 0.0) or 0.0)
    sa = float(bkt.get("sum_actual", 0.0) or 0.0)
    sae = float(bkt.get("sum_abs_err", 0.0) or 0.0)
    wt = int(bkt.get("within_tol_n", 0) or 0)
    raw_mult = (sa / sp) if (n > 0 and sp > 1.0) else 1.0
    w_eb = n / (n + EB_PRIOR_N0) if n > 0 else 0.0
    learned_mult = _clamp(1.0 + w_eb * (raw_mult - 1.0), MULT_LO, MULT_HI)
    bkt["learned_mult"] = round(learned_mult, 4)
    bkt["raw_mult"] = round(_clamp(raw_mult, 0.50, 1.60), 4)
    bkt["eb_weight"] = round(w_eb, 3)
    bkt["mae"] = round(sae / n, 2) if n > 0 else 0.0
    bkt["bias_pct"] = round((raw_mult - 1.0) * 100.0, 2) if n > 0 else 0.0
    bkt["within_tol_pct"] = round((wt / n) * 100.0, 1) if n > 0 else 0.0


def _record_obs(lg_blk, stat_key, regime_key, proj_val, act_val, tol_abs, tol_pct):
    err = abs(float(act_val) - float(proj_val))
    in_tol = bool(err <= max(float(tol_abs), float(proj_val) * float(tol_pct)))
    stats_map = lg_blk.setdefault("stats", {})
    st_node = stats_map.setdefault(stat_key, {})
    for rk in ("global", regime_key):
        b = st_node.setdefault(rk, {"n": 0, "sum_proj": 0.0, "sum_actual": 0.0, "sum_abs_err": 0.0, "within_tol_n": 0})
        b["n"] += 1
        b["sum_proj"] = round(b["sum_proj"] + float(proj_val), 2)
        b["sum_actual"] = round(b["sum_actual"] + float(act_val), 2)
        b["sum_abs_err"] = round(b["sum_abs_err"] + err, 2)
        if in_tol:
            b["within_tol_n"] += 1
        _recompute_bucket_params(b)
    return in_tol


def _recompute_learned_slopes(lg_blk, sport="football"):
    """Auto-tunes continuous DaVinci elasticity slopes from blowout vs. close-game residual ratios."""
    stats_map = lg_blk.get("stats") or {}
    slopes = lg_blk.setdefault("slopes", {})
    if sport == "ncaab":
        # Auto-tune CBB blowout starter trim (baseline 0.90) & bench boost (baseline 1.22)
        st_b = lg_blk.get("_cbb_blowout_starter") or {}
        bn_b = lg_blk.get("_cbb_blowout_bench") or {}
        if st_b.get("n", 0) >= 6 and st_b.get("sum_proj", 0) > 10:
            r_st = st_b["sum_actual"] / st_b["sum_proj"]
            w = st_b["n"] / (st_b["n"] + EB_PRIOR_N0)
            slopes["blowout_starter_mult"] = round(_clamp(0.90 * (1.0 + w * (r_st - 1.0)), 0.78, 0.98), 4)
        else:
            slopes.setdefault("blowout_starter_mult", 0.90)
        if bn_b.get("n", 0) >= 6 and bn_b.get("sum_proj", 0) > 10:
            r_bn = bn_b["sum_actual"] / bn_b["sum_proj"]
            w = bn_b["n"] / (bn_b["n"] + EB_PRIOR_N0)
            slopes["blowout_bench_mult"] = round(_clamp(1.22 * (1.0 + w * (r_bn - 1.0)), 1.08, 1.38), 4)
        else:
            slopes.setdefault("blowout_bench_mult", 1.22)
    else:
        # Auto-tune Football margin-to-pass-rate slope (baseline 0.0085 per pt of margin)
        trail_p = lg_blk.get("_fb_trail_pass") or {}
        lead_r = lg_blk.get("_fb_lead_rush") or {}
        adj_factor = 1.0
        n_eff = 0
        if trail_p.get("n", 0) >= 6 and trail_p.get("sum_proj", 0) > 50:
            r_tp = trail_p["sum_actual"] / trail_p["sum_proj"]
            w = trail_p["n"] / (trail_p["n"] + EB_PRIOR_N0)
            adj_factor *= (1.0 + w * (r_tp - 1.0) * 0.60)
            n_eff += trail_p["n"]
        if lead_r.get("n", 0) >= 6 and lead_r.get("sum_proj", 0) > 50:
            r_lr = lead_r["sum_actual"] / lead_r["sum_proj"]
            w = lead_r["n"] / (lead_r["n"] + EB_PRIOR_N0)
            adj_factor *= (1.0 + w * (r_lr - 1.0) * 0.60)
            n_eff += lead_r["n"]
        slopes["margin_pass_slope"] = round(_clamp(0.0085 * adj_factor, 0.0055, 0.0125), 5) if n_eff > 0 else 0.0085


def update_davinci_calibration(existing_cal, ledger_entries, sport="football", espn_event_id_resolver=None, now_utc=None):
    """
    Runs once per scraper cycle after ledger auto-grading:
      1. Finds FINAL ledger entries with a frozen pre-lock snapshot not yet calibrated.
      2. Fetches compact ESPN actual player box score (if not already present; capped per run).
      3. Snaps baseline DaVinci math to actual final score, learns residuals into Empirical Bayes
         calibration buckets & elasticity slopes, and stamps `davinci_receipt_audit` onto the entry.
      4. Expires raw `actual_player_box` older than 30d (CBB) / 60d (Football) while keeping learned slopes.
    """
    now_dt = now_utc or datetime.now(timezone.utc)
    cal = dict(existing_cal) if isinstance(existing_cal, dict) and existing_cal.get("leagues") is not None else _init_calibration_state(sport)
    cal["version"] = CAL_VERSION
    cal["sport"] = sport
    cal["prior_n0"] = EB_PRIOR_N0
    cal["clamp_bounds"] = [MULT_LO, MULT_HI]
    calibrated_ids = set(cal.get("calibrated_game_ids") or [])
    leagues_map = cal.setdefault("leagues", {})

    fetches_done = 0
    newly_learned_games = 0
    snap_key = "pre_tip_snapshot" if sport == "ncaab" else "pre_kick_snapshot"
    expiry_days = 30 if sport == "ncaab" else 60
    cutoff_exp = now_dt - timedelta(days=expiry_days)

    for gid, ent in (ledger_entries or {}).items():
        if not isinstance(ent, dict) or ent.get("status") != "FINAL":
            continue

        # Storage hygiene: expire old raw actual_player_box once already learned
        if gid in calibrated_ids and ent.get("actual_player_box"):
            c_str = str(ent.get("commence_time") or ent.get("date_label") or "")[:10]
            try:
                if len(c_str) == 10 and datetime.strptime(c_str, "%Y-%m-%d").replace(tzinfo=timezone.utc) < cutoff_exp:
                    ent.pop("actual_player_box", None)
            except Exception:
                pass
            continue

        if gid in calibrated_ids:
            continue

        snap = ent.get(snap_key)
        if not isinstance(snap, dict):
            continue
        tt = snap.get("team_telemetry") or {}
        if not ((tt.get("home") or {}).get("davinci_players") or (tt.get("away") or {}).get("davinci_players")):
            continue

        parsed_sc = _parse_score_str(ent.get("final_score"))
        if not parsed_sc:
            continue
        a_pts, h_pts = parsed_sc
        lg = "NCAAB" if sport == "ncaab" else str(ent.get("league") or ("NCAA" if str(gid).startswith("NCAA_") else "NFL")).upper()

        # Obtain actual box score (reuse existing or fetch once from free ESPN Summary)
        act_box = ent.get("actual_player_box")
        if not isinstance(act_box, dict):
            if fetches_done >= MAX_ESPN_BOX_FETCHES_PER_RUN:
                continue
            eid = str(ent.get("espn_event_id") or "")
            swapped = False
            if (not eid) and callable(espn_event_id_resolver):
                resolved = espn_event_id_resolver(ent)
                if isinstance(resolved, tuple):
                    eid, swapped = str(resolved[0] or ""), bool(resolved[1])
                elif resolved:
                    eid = str(resolved)
            if not eid:
                continue
            fetches_done += 1
            act_box = fetch_espn_actual_player_box(eid, lg, ent.get("home_team", ""), ent.get("away_team", ""), swapped=swapped)
            if not act_box:
                continue
            ent["actual_player_box"] = act_box

        # Snap uncalibrated DaVinci baseline to actual score and compare every matched player!
        lg_blk = leagues_map.setdefault(lg, {"games": 0, "obs": 0, "within_tol_n": 0, "stats": {}, "slopes": {}})
        matched_n = 0
        matched_tol = 0

        if sport == "ncaab":
            regime = _hoops_regime_bucket(abs(h_pts - a_pts), h_pts + a_pts)
            projs = _project_hoops_baseline_snapped(snap, h_pts, a_pts)
            stat_field_map = {"cbb_pts": "pts", "cbb_reb": "reb", "cbb_ast": "ast", "cbb_tpm": "tpm"}
            for pr in projs:
                act_p = _match_actual_player(pr["name"], act_box.get(pr["side"]))
                if not act_p:
                    continue
                af = stat_field_map[pr["stat"]]
                if af not in act_p:
                    continue
                act_v = float(act_p[af])
                in_tol = _record_obs(lg_blk, pr["stat"], regime, pr["proj"], act_v, pr["tol_abs"], pr["tol_pct"])
                matched_n += 1
                if in_tol:
                    matched_tol += 1
                if pr["stat"] == "cbb_pts" and pr.get("is_blowout"):
                    k_b = "_cbb_blowout_starter" if pr.get("is_starter") else "_cbb_blowout_bench"
                    sb = lg_blk.setdefault(k_b, {"n": 0, "sum_proj": 0.0, "sum_actual": 0.0})
                    sb["n"] += 1
                    sb["sum_proj"] = round(sb["sum_proj"] + pr["proj"], 2)
                    sb["sum_actual"] = round(sb["sum_actual"] + act_v, 2)
        else:
            is_ncaa = (lg == "NCAA")
            projs, high_w = _project_football_baseline_snapped(snap, lg, h_pts, a_pts)
            regime = _football_regime_bucket(abs(h_pts - a_pts), h_pts + a_pts, is_ncaa=is_ncaa, high_wind=high_w)
            stat_field_map = {"qb_pass_yds": "pass_yds", "rb_rush_yds": "rush_yds", "wr_rec_yds": "rec_yds", "wr_rec": "rec"}
            for pr in projs:
                act_p = _match_actual_player(pr["name"], act_box.get(pr["side"]))
                if not act_p:
                    continue
                af = stat_field_map[pr["stat"]]
                if af not in act_p:
                    continue
                act_v = float(act_p[af])
                in_tol = _record_obs(lg_blk, pr["stat"], regime, pr["proj"], act_v, pr["tol_abs"], pr["tol_pct"])
                matched_n += 1
                if in_tol:
                    matched_tol += 1
                if pr["stat"] == "qb_pass_yds" and pr.get("margin", 0.0) <= -8.0:
                    sb = lg_blk.setdefault("_fb_trail_pass", {"n": 0, "sum_proj": 0.0, "sum_actual": 0.0})
                    sb["n"] += 1
                    sb["sum_proj"] = round(sb["sum_proj"] + pr["proj"], 2)
                    sb["sum_actual"] = round(sb["sum_actual"] + act_v, 2)
                elif pr["stat"] == "rb_rush_yds" and pr.get("margin", 0.0) >= 8.0:
                    sb = lg_blk.setdefault("_fb_lead_rush", {"n": 0, "sum_proj": 0.0, "sum_actual": 0.0})
                    sb["n"] += 1
                    sb["sum_proj"] = round(sb["sum_proj"] + pr["proj"], 2)
                    sb["sum_actual"] = round(sb["sum_actual"] + act_v, 2)

        if matched_n > 0:
            lg_blk["games"] = int(lg_blk.get("games", 0)) + 1
            lg_blk["obs"] = int(lg_blk.get("obs", 0)) + matched_n
            lg_blk["within_tol_n"] = int(lg_blk.get("within_tol_n", 0)) + matched_tol
            lg_blk["within_tol_pct"] = round((lg_blk["within_tol_n"] / max(1, lg_blk["obs"])) * 100.0, 1)
            _recompute_learned_slopes(lg_blk, sport=sport)
            calibrated_ids.add(gid)
            newly_learned_games += 1
            ent["davinci_receipt_audit"] = {
                "regime": regime,
                "matched_stats": matched_n,
                "within_tol_n": matched_tol,
                "within_tol_pct": round((matched_tol / matched_n) * 100.0, 1),
                "learned_at_utc": now_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            }

    # Roll up global summary
    tot_g = sum(int(v.get("games", 0)) for v in leagues_map.values())
    tot_o = sum(int(v.get("obs", 0)) for v in leagues_map.values())
    tot_wt = sum(int(v.get("within_tol_n", 0)) for v in leagues_map.values())
    cal["games_learned"] = tot_g
    cal["obs_learned"] = tot_o
    cal["overall_within_tol_pct"] = round((tot_wt / tot_o) * 100.0, 1) if tot_o > 0 else 0.0
    cal["calibrated_game_ids"] = sorted(calibrated_ids)[-1200:]
    cal["last_updated"] = now_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    if newly_learned_games > 0:
        print(
            f"[DaVinci Auto-Tune ({sport.upper()})] Learned {newly_learned_games} new FINAL receipt(s) "
            f"| Total: {tot_g} games, {tot_o} player-stats, {cal['overall_within_tol_pct']}% within tolerance.",
            flush=True,
        )
    return cal


def _run_self_test():
    # Offline unit test verifying EB shrinkage, tolerance clamps, slope auto-tuning & idempotency
    now = datetime(2026, 12, 27, 23, 0, tzinfo=timezone.utc)
    mock_fb_entries = {}
    for i in range(1, 26):
        gid = f"NFL_CIN_BAL_2026_W{i}"
        mock_fb_entries[gid] = {
            "game_id": gid, "league": "NFL", "status": "FINAL",
            "home_team": "BAL", "away_team": "CIN", "final_score": "CIN 17 - BAL 31",
            "commence_time": "2026-12-20T18:00:00Z",
            "pre_kick_snapshot": {
                "environmental_payload": {"is_dome": False, "wind_mph": 6.0},
                "team_telemetry": {
                    "home": {
                        "adj_off_ppg": 26.0, "adj_def_ppg": 20.0, "def_rank": 10, "def_pass_rank": 12, "def_rush_rank": 8, "pass_rate": 0.48,
                        "davinci_players": [
                            {"pos": "QB1", "role": "QB", "name": "Lamar Jackson", "pass_yds_pg": 230.0, "fib5_form_ratio": 1.02, "var_yds": 2200},
                            {"pos": "RB1", "role": "RB", "name": "Derrick Henry", "rush_yds_pg": 92.0, "car_pg": 19.0, "fib5_form_ratio": 1.05, "var_yds": 600},
                        ],
                    },
                    "away": {
                        "adj_off_ppg": 25.0, "adj_def_ppg": 24.0, "def_rank": 22, "def_pass_rank": 24, "def_rush_rank": 20, "pass_rate": 0.60,
                        "davinci_players": [
                            {"pos": "QB1", "role": "QB", "name": "Joe Burrow", "pass_yds_pg": 270.0, "fib5_form_ratio": 1.00, "var_yds": 2400},
                            {"pos": "WR1", "role": "WR", "name": "Ja'Marr Chase", "rec_yds_pg": 95.0, "rec_pg": 7.0, "fib5_form_ratio": 1.04, "var_yds": 850},
                        ],
                    },
                },
            },
            # Simulate actual rush yards running ~12% above baseline blowout proj & trailing QB pass yards ~6% higher
            "actual_player_box": {
                "home": {"Lamar Jackson": {"pass_yds": 225, "pass_td": 2}, "Derrick Henry": {"rush_yds": 154, "car": 24, "tds": 2}},
                "away": {"Joe Burrow": {"pass_yds": 292, "pass_td": 2}, "Ja'Marr Chase": {"rec": 8, "rec_yds": 104, "tds": 1}},
            },
        }
    cal1 = update_davinci_calibration(None, mock_fb_entries, sport="football", now_utc=now)
    assert cal1["games_learned"] == 25 and cal1["obs_learned"] == 125
    nfl_c = cal1["leagues"]["NFL"]
    rb_mult = nfl_c["stats"]["rb_rush_yds"]["blowout"]["learned_mult"]
    assert 1.00 < rb_mult <= MULT_HI, f"Expected RB blowout mult in (1.0, 1.18], got {rb_mult}"
    assert 0.0055 <= nfl_c["slopes"]["margin_pass_slope"] <= 0.0125

    # Idempotency check: running a second time must NOT double-count any game!
    cal2 = update_davinci_calibration(cal1, mock_fb_entries, sport="football", now_utc=now)
    assert cal2["games_learned"] == 25 and cal2["obs_learned"] == 125

    # CBB self-test
    mock_cbb = {
        "NCAAB_DUKE_UNC_20261226": {
            "game_id": "NCAAB_DUKE_UNC_20261226", "league": "NCAAB", "status": "FINAL",
            "home_team": "UNC", "away_team": "DUKE", "final_score": "DUKE 88 - UNC 68",
            "commence_time": "2026-12-26T23:00:00Z",
            "pre_tip_snapshot": {
                "sightline_type": "campus",
                "team_telemetry": {
                    "home": {"adj_o": 112, "adj_d": 100, "def_rank": 60, "dreb_pct": 72, "davinci_players": [
                        {"pos": "G", "starter": True, "name": "RJ Davis", "ppg": 18.0, "rpg": 3.5, "apg": 4.0, "tpm_pg": 2.6, "fib5_form_ratio": 1.0},
                        {"pos": "G", "starter": False, "name": "Bench Guard", "ppg": 8.0, "rpg": 2.0, "apg": 1.5, "tpm_pg": 1.0, "fib5_form_ratio": 1.0},
                    ]},
                    "away": {"adj_o": 118, "adj_d": 95, "def_rank": 12, "dreb_pct": 74, "davinci_players": [
                        {"pos": "F", "starter": True, "name": "Cooper Flagg", "ppg": 20.0, "rpg": 8.0, "apg": 4.2, "tpm_pg": 1.8, "fib5_form_ratio": 1.05},
                    ]},
                },
            },
            "actual_player_box": {
                "home": {"RJ Davis": {"min": 29, "pts": 14, "reb": 3, "ast": 3, "tpm": 2}, "Bench Guard": {"min": 21, "pts": 11, "reb": 3, "ast": 2, "tpm": 2}},
                "away": {"Cooper Flagg": {"min": 31, "pts": 22, "reb": 9, "ast": 5, "tpm": 2}},
            },
        }
    }
    cal_bb = update_davinci_calibration(None, mock_cbb, sport="ncaab", now_utc=now)
    assert cal_bb["games_learned"] == 1 and cal_bb["obs_learned"] >= 5
    print(f"[SELF-TEST PASS 5/5] davinci_calibrator.py ({CAL_VERSION}) -- FB 25g/125obs (RB blowout mult={rb_mult:.3f}x, slope={nfl_c['slopes']['margin_pass_slope']}) + CBB + Idempotency VERIFIED!")


if __name__ == "__main__":
    import sys
    if "--self-test" in sys.argv:
        _run_self_test()
