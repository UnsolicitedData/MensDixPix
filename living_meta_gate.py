#!/usr/bin/env python3
"""
DIXPIX UNIFIED LAYER-2 "LIVING META-GATE" SHADOW ENGINE (v2.0 — NFL · NCAA FBS · MEN'S CBB)
===========================================================================================
Strictly Layer-2, read-only shadow conviction & Empirical-Bayes adaptive gatekeeper across
all three DixPix sports (Spreads AND Totals). NEVER modifies Layer-1 fair lines, win probs,
or existing static SMASH/TEASE/PASS badges.

Architecture:
  1. Strictly Causal Empirical-Bayes Learning:
       Walks chronologically through historical_ledger.entries (date/week D uses strictly
       outcomes settled < D) updating time-decayed Beta-Binomial posteriors + bounded CLV
       tilts for every atomic Spread & Total signal.
  2. Calibrated Multi-Signal Log-Odds Stacking (v2.0):
       Replaces raw binary walls with continuous 0-100 conviction scoring (damped 0.48x per
       signal so correlated tags stay calibrated and never spam 100+ sniper alerts).
  3. Built-In Risk Brakes & Adaptive Selectivity:
       - Hard blowout brake: >22.5 CBB / >21.5 FB spreads & DIVERGENCE blind spots are
         transparently scored as LIVING_QUARANTINED (never stamped LIVING_SMASH/SNIPER).
       - Dynamic self-tightening floor + Top-K slate cap (Top 3/day CBB; Top 3/week NFL/NCAA)
         so thin/sloppy slates cleanly return 0 plays instead of forcing action.
  4. Zero-Dependency Drop-In Hooks:
       - attach_hoops_living_gate(payload)    -> hooks cleanly into hoops_scraper.py
       - attach_football_living_gate(payload) -> hooks cleanly into scraper.py
"""

import math
from collections import defaultdict

LIVING_GATE_VERSION = "v2.0_living_meta_gate_tri_sport_eb_shadow"


def _clamp(v, lo, hi):
    return max(lo, min(hi, float(v)))


def _f(val, default=None):
    if val is None or val == "":
        return default
    try:
        x = float(val)
        return x if math.isfinite(x) else default
    except (TypeError, ValueError):
        return default


def _summarize(res_list, clvs=None):
    h = sum(1 for r in res_list if r == "HIT")
    m = sum(1 for r in res_list if r == "MISS")
    bb = sum(1 for r in res_list if r == "BLUE_BALLS")
    p = sum(1 for r in res_list if r == "PUSH")
    n = h + m + bb
    pct = round((h / n) * 100.0, 1) if n else 0.0
    units = round(h * (100.0 / 110.0) - (m + bb), 2)
    roi = round((units / n) * 100.0, 1) if n else 0.0
    avg_clv = round(sum(clvs) / len(clvs), 2) if clvs else None
    return {
        "W": h, "L": m, "BB": bb, "P": p, "N": n,
        "hit_pct": pct, "units": units, "roi_pct": roi,
        "avg_clv": avg_clv,
    }


class LivingMetaGate:
    """
    Sport-aware strictly causal Empirical-Bayes Layer-2 Living Meta-Gate (Spreads + Totals).
    """

    SPORT_PRIORS = {
        "NCAAB": {
            # Spreads
            "SP_GAP_SWEET":    (0.545, 28.0),
            "SP_GAP_WIDE":     (0.555, 24.0),
            "SP_FADE_HOT3W":   (0.555, 26.0),
            "SP_AGREE_HOT3W":  (0.465, 28.0),
            "SP_CLUTCH_FT":    (0.555, 24.0),
            "SP_CLUTCH_FULL":  (0.535, 24.0),
            "SP_PRESS_ZONE":   (0.545, 24.0),
            "SP_CONF_MATURE":  (0.545, 24.0),
            "SP_PRICE_DISC":   (0.555, 24.0),
            "SP_CHASE_STEAM":  (0.470, 24.0),
            "SP_TIGHT_LINE":   (0.515, 26.0),
            "SP_MID_LINE":     (0.538, 24.0),
            "SP_BIG_LINE":     (0.545, 24.0),
            # Totals
            "TOT_UNDER":       (0.525, 28.0),
            "TOT_OVER":        (0.525, 28.0),
            "TOT_GAP_MOD":     (0.535, 26.0),
            "TOT_GAP_WIDE":    (0.515, 26.0),
            "TOT_SLOW_GRIND":  (0.555, 24.0),
            "TOT_FAST_FADE":   (0.548, 24.0),
            "TOT_Z7_DOME":     (0.570, 22.0),
            "TOT_PRICE_DISC":  (0.545, 24.0),
            "TOT_CHASE_STEAM": (0.485, 24.0),
        },
        "NFL": {
            # Spreads
            "SP_GAP_SWEET":    (0.550, 24.0),
            "SP_GAP_STRONG":   (0.565, 22.0),
            "SP_DOG":          (0.545, 24.0),
            "SP_FAV":          (0.515, 24.0),
            "SP_SHORT_SPREAD": (0.545, 24.0),
            "SP_MID_SPREAD":   (0.520, 24.0),
            "SP_BIG_SPREAD":   (0.530, 22.0),
            "SP_ROSTER_CLIFF": (0.555, 24.0),
            "SP_TRENCH_ALIGN": (0.545, 24.0),
            "SP_DUAL_AGREE":   (0.545, 24.0),
            "SP_DIAMOND_TAG":  (0.575, 24.0),
            "SP_PRICE_DISC":   (0.545, 22.0),
            "SP_CHASE_STEAM":  (0.485, 22.0),
            # Totals
            "TOT_UNDER":       (0.530, 24.0),
            "TOT_OVER":        (0.520, 24.0),
            "TOT_GAP_MOD":     (0.540, 24.0),
            "TOT_WIND_STORM":  (0.580, 24.0),
            "TOT_DOME_TURF":   (0.540, 24.0),
            "TOT_DIV_UNDER":   (0.545, 24.0),
            "TOT_OL_K_UNDER":  (0.560, 22.0),
            "TOT_DIAMOND_TAG": (0.570, 24.0),
        },
        "NCAA": {
            # Spreads
            "SP_GAP_SWEET":    (0.540, 24.0),
            "SP_GAP_STRONG":   (0.550, 24.0),
            "SP_DOG":          (0.540, 26.0),
            "SP_FAV":          (0.515, 26.0),
            "SP_SHORT_SPREAD": (0.545, 24.0),
            "SP_MID_SPREAD":   (0.525, 24.0),
            "SP_BIG_SPREAD":   (0.525, 24.0),
            "SP_TRENCH_ALIGN": (0.550, 24.0),
            "SP_DUAL_AGREE":   (0.545, 24.0),
            "SP_PORTAL_EDGE":  (0.540, 22.0),
            "SP_BOWL_GUARD":   (0.470, 24.0),
            "SP_DIAMOND_TAG":  (0.570, 24.0),
            # Totals
            "TOT_UNDER":       (0.525, 26.0),
            "TOT_OVER":        (0.540, 26.0),
            "TOT_GAP_MOD":     (0.545, 26.0),
            "TOT_GAP_WIDE":    (0.555, 24.0),
            "TOT_WIND_STORM":  (0.575, 22.0),
            "TOT_ALT_Z7_U":    (0.560, 22.0),
            "TOT_SVC_ACAD_U":  (0.555, 20.0),
            "TOT_DOME_OVER":   (0.545, 24.0),
            "TOT_DIAMOND_TAG": (0.575, 24.0),
        },
    }

    SPORT_CFG = {
        "NCAAB": {"decay": 0.985, "base_floor": 57.5, "sniper_floor": 61.5, "blowout_cap": 22.5, "max_per_slate": 3, "min_sp_gap": 1.25, "min_tot_gap": 2.0},
        "NFL":   {"decay": 0.975, "base_floor": 56.5, "sniper_floor": 60.5, "blowout_cap": 21.5, "max_per_slate": 3, "min_sp_gap": 1.25, "min_tot_gap": 1.5},
        "NCAA":  {"decay": 0.980, "base_floor": 57.0, "sniper_floor": 61.0, "blowout_cap": 21.5, "max_per_slate": 3, "min_sp_gap": 1.50, "min_tot_gap": 2.0},
    }

    def __init__(self, sport="NCAAB"):
        self.sport = str(sport or "NCAAB").upper()
        if self.sport not in self.SPORT_PRIORS:
            self.sport = "NCAAB"
        cfg = self.SPORT_CFG[self.sport]
        self.decay = cfg["decay"]
        self.base_floor = cfg["base_floor"]
        self.sniper_floor = cfg["sniper_floor"]
        self.blowout_cap = cfg["blowout_cap"]
        self.max_per_slate = cfg["max_per_slate"]
        self.min_sp_gap = cfg["min_sp_gap"]
        self.min_tot_gap = cfg["min_tot_gap"]
        self.clv_weight = 0.010

        self.state = {}
        for k, (p0, n0) in self.SPORT_PRIORS[self.sport].items():
            self.state[k] = {
                "a0": p0 * n0, "b0": (1.0 - p0) * n0,
                "w_eff": 0.0, "l_eff": 0.0,
                "clv_sum": 0.0, "clv_w": 0.0, "n_obs": 0,
            }
        self.recent_hits_sp = []
        self.recent_hits_tot = []

    def posterior_prob(self, sig_name):
        st = self.state.get(sig_name)
        if not st:
            return 0.5238
        a = st["a0"] + st["w_eff"]
        b = st["b0"] + st["l_eff"]
        p_raw = a / max(1e-9, a + b)
        clv_avg = (st["clv_sum"] / st["clv_w"]) if st["clv_w"] > 1e-6 else 0.0
        return _clamp(p_raw + self.clv_weight * _clamp(clv_avg, -2.0, 2.0), 0.38, 0.70)

    def _dyn_floor_adj(self, market):
        hist = self.recent_hits_sp if market == "spread" else self.recent_hits_tot
        if len(hist) < 8:
            return 0.0
        tail = hist[-20:]
        hr = sum(tail) / float(len(tail))
        if hr < 0.50:
            return round(min(3.5, (0.5238 - hr) * 24.0), 2)
        if hr > 0.63:
            return round(max(-1.0, -(hr - 0.63) * 8.0), 2)
        return 0.0

    def score_market(self, market, feat):
        sigs = feat.get("sigs") or []
        gap = float(feat.get("gap", 0.0) or 0.0)
        is_div = bool(feat.get("is_divergence", False))
        is_blowout = bool(market == "spread" and abs(float(feat.get("vegas_line", 0.0) or 0.0)) > self.blowout_cap)
        min_gap = self.min_sp_gap if market == "spread" else self.min_tot_gap

        if int(feat.get("min_gp", 10) or 10) < 4 or gap < min_gap:
            return {
                "score": 0.0, "p_est": 0.50, "tier": "PASS", "sigs": sigs,
                "pos_sigs": 0, "eff_floor": self.base_floor, "eff_sniper": self.sniper_floor,
                "quarantined": False, "reason": "Sub-threshold edge",
            }

        base_lo = math.log(0.5238 / 0.4762)
        delta_lo = 0.0
        pos_sigs = 0
        neg_sigs = 0
        sig_map = {}
        for s in sigs:
            p = self.posterior_prob(s)
            lo = math.log(p / (1.0 - p)) - base_lo
            # Damped 0.48x stacking keeps multi-signal scores sharp & well-calibrated
            delta_lo += 0.48 * lo
            if p >= 0.535:
                pos_sigs += 1
            elif p <= 0.500:
                neg_sigs += 1
            sig_map[s] = round(p * 100.0, 1)

        # Smooth continuous gap lift with soft tail taper above 6.5 pts
        edge_lo = 0.032 * min(gap, 6.0) - 0.020 * max(0.0, gap - 7.5)
        p_est = _clamp(1.0 / (1.0 + math.exp(-(base_lo + delta_lo + edge_lo))), 0.36, 0.74)
        score = round(p_est * 100.0, 2)

        adj = self._dyn_floor_adj(market)
        eff_base = round(self.base_floor + adj, 2)
        eff_sniper = round(self.sniper_floor + adj, 2)

        if is_div or is_blowout:
            reason = "Divergence quarantine" if is_div else f"Blowout brake (>{self.blowout_cap})"
            return {
                "score": score, "p_est": round(p_est, 4), "tier": "LIVING_QUARANTINED",
                "sigs": sigs, "sig_posteriors": sig_map, "pos_sigs": pos_sigs,
                "eff_floor": eff_base, "eff_sniper": eff_sniper,
                "quarantined": True, "reason": reason,
            }

        if feat.get("hard_veto"):
            tier = "LIVING_VETO"
            reason = str(feat.get("veto_reason") or "Guardrail veto")
        elif score >= eff_sniper and pos_sigs >= 2 and neg_sigs == 0:
            tier = "LIVING_SNIPER"
            reason = f"{pos_sigs} hot signals aligned (0 red flags)"
        elif score >= eff_base and pos_sigs >= 2:
            tier = "LIVING_SMASH"
            reason = f"{pos_sigs} live signals aligned"
        else:
            tier = "TEASE"
            reason = "Below dynamic conviction floor"

        return {
            "score": score, "p_est": round(p_est, 4), "tier": tier,
            "sigs": sigs, "sig_posteriors": sig_map, "pos_sigs": pos_sigs,
            "eff_floor": eff_base, "eff_sniper": eff_sniper,
            "quarantined": False, "reason": reason,
        }

    def update(self, market, sigs, outcome, clv_pts=None, was_triggered=False):
        if outcome not in ("HIT", "MISS", "BLUE_BALLS"):
            return
        hit = 1.0 if outcome == "HIT" else 0.0
        for s in sigs:
            st = self.state.get(s)
            if not st:
                continue
            st["w_eff"] = st["w_eff"] * self.decay + hit
            st["l_eff"] = st["l_eff"] * self.decay + (1.0 - hit)
            if clv_pts is not None:
                st["clv_sum"] = st["clv_sum"] * self.decay + float(clv_pts)
                st["clv_w"] = st["clv_w"] * self.decay + 1.0
            st["n_obs"] += 1
        if was_triggered:
            (self.recent_hits_sp if market == "spread" else self.recent_hits_tot).append(1 if hit > 0.5 else 0)

    def health_table(self):
        out = {}
        for k, st in self.state.items():
            out[k] = {
                "post_pct": round(self.posterior_prob(k) * 100.0, 1),
                "n_obs": st["n_obs"],
                "avg_clv": round(st["clv_sum"] / st["clv_w"], 2) if st["clv_w"] > 1e-6 else 0.0,
            }
        return out


# ==============================================================================
# FEATURE EXTRACTORS — MEN'S CBB (NCAAB), NFL & NCAA FBS
# ==============================================================================
def extract_cbb_features(obj, is_ledger=False):
    if is_ledger:
        sr = obj.get("spread_record") or {}
        tr = obj.get("total_record") or {}
        snap = obj.get("pre_tip_snapshot") or {}
        vm = snap.get("v250_model") or {}
        tt = snap.get("team_telemetry") or {}
        env = snap.get("environmental_payload") or {}
        pick_home = bool(sr.get("is_home", vm.get("pick_home", False)))
        sp_line = float(_f(sr.get("vegas_line"), _f(vm.get("pick_line"), 0.0)) or 0.0)
        sp_proj = float(_f(sr.get("tip_proj"), _f(vm.get("pick_fair"), sp_line)) or sp_line)
        sp_tier = str(sr.get("tier_badge") or vm.get("sp_tier") or "TOO_CLOSE").upper()
        sp_steam = _f(sr.get("steam_pts"), _f(vm.get("steam_for_pick")))
        sp_clv = _f(sr.get("clv_pts"))

        tot_line = float(_f(tr.get("vegas_line"), _f(vm.get("vegas_tot"), 144.5)) or 144.5)
        tot_proj = float(_f(tr.get("tip_proj"), _f(vm.get("fair_tot"), tot_line)) or tot_line)
        _raw_td = str(tr.get("direction") or tr.get("tip_direction") or vm.get("tot_dir") or "").strip().upper()
        tot_dir = _raw_td[0] if _raw_td in ("O", "U", "OVER", "UNDER") else ("U" if tot_proj < tot_line else "O")
        tot_tier = str(tr.get("tier_badge") or vm.get("tot_tier") or "TOO_CLOSE").upper()
        tot_steam = _f(tr.get("steam_pts"))
        tot_clv = _f(tr.get("clv_pts"))
    else:
        vm = obj.get("v250_model") or {}
        tt = obj.get("team_telemetry") or {}
        env = obj.get("environmental_payload") or {}
        pick_home = bool(vm.get("pick_home", False))
        sp_line = float(_f(vm.get("pick_line"), 0.0) or 0.0)
        sp_proj = float(_f(vm.get("pick_fair"), sp_line) or sp_line)
        sp_tier = str(vm.get("sp_tier") or "TOO_CLOSE").upper()
        sp_steam = _f(vm.get("steam_for_pick"))
        sp_clv = None

        tot_line = float(_f(vm.get("vegas_tot"), 144.5) or 144.5)
        tot_proj = float(_f(vm.get("fair_tot"), tot_line) or tot_line)
        _raw_td2 = str(vm.get("tot_dir") or "").strip().upper()
        tot_dir = _raw_td2[0] if _raw_td2 in ("O", "U", "OVER", "UNDER") else ("U" if tot_proj < tot_line else "O")
        tot_tier = str(vm.get("tot_tier") or "TOO_CLOSE").upper()
        raw_t_st = _f(obj.get("total_steam"))
        tot_steam = (-raw_t_st if tot_dir == "U" else raw_t_st) if raw_t_st is not None else None
        tot_clv = None

    ht = tt.get("home") or {}
    at = tt.get("away") or {}
    sp_gap = round(abs(sp_line - sp_proj), 2)
    tot_gap = round(abs(tot_line - tot_proj), 2)

    hs = int(_f(ht.get("signed_streak"), _f(ht.get("active_win_streak"), 0)) or 0)
    as_ = int(_f(at.get("signed_streak"), _f(at.get("active_win_streak"), 0)) or 0)
    hot_h = (hs >= 3 and as_ <= 1)
    hot_a = (as_ >= 3 and hs <= 1)
    fight_hot = (pick_home and hot_a) or ((not pick_home) and hot_h)
    agree_hot = (pick_home and hot_h) or ((not pick_home) and hot_a)

    h_cft = float(_f(ht.get("clutch_ft_pct"), _f(ht.get("ft_pct"), 72.0)) or 72.0)
    a_cft = float(_f(at.get("clutch_ft_pct"), _f(at.get("ft_pct"), 72.0)) or 72.0)
    cft_e = _clamp((h_cft - a_cft) * 0.14, -2.0, 2.0)
    cfull_e = _clamp(cft_e + (_f(ht.get("clutch_margin"), 0.0) - _f(at.get("clutch_margin"), 0.0)) * 0.25 + (_f(ht.get("clutch_tov"), 0.0) - _f(at.get("clutch_tov"), 0.0)) * 0.45, -2.5, 2.5)
    pz_e = float(_f(vm.get("pz_edge_home"), 0.0) or 0.0)

    h_conf = str(ht.get("conference") or "").strip().lower()
    a_conf = str(at.get("conference") or "").strip().lower()
    is_conf = bool(vm.get("is_conf_play") or (h_conf and a_conf and h_conf == a_conf))
    min_gp = int(_f(vm.get("min_gp"), min(_f(ht.get("games_played"), 10) or 10, _f(at.get("games_played"), 10) or 10)) or 10)

    sp_sigs = []
    if 1.5 <= sp_gap <= 4.9:
        sp_sigs.append("SP_GAP_SWEET")
    elif sp_gap >= 5.0:
        sp_sigs.append("SP_GAP_WIDE")
    if fight_hot:
        sp_sigs.append("SP_FADE_HOT3W")
    if agree_hot:
        sp_sigs.append("SP_AGREE_HOT3W")
    if (pick_home == (cft_e >= 0.0)) and abs(cft_e) >= 0.35:
        sp_sigs.append("SP_CLUTCH_FT")
    if (pick_home == (cfull_e >= 0.0)) and abs(cfull_e) >= 0.45:
        sp_sigs.append("SP_CLUTCH_FULL")
    if (pick_home == (pz_e >= 0.0)) and abs(pz_e) >= 0.35:
        sp_sigs.append("SP_PRESS_ZONE")
    if is_conf and min_gp >= 11:
        sp_sigs.append("SP_CONF_MATURE")
    if sp_steam is not None:
        if sp_steam <= -1.0:
            sp_sigs.append("SP_PRICE_DISC")
        elif sp_steam >= 1.0:
            sp_sigs.append("SP_CHASE_STEAM")
    avl = abs(sp_line)
    if avl <= 6.5:
        sp_sigs.append("SP_TIGHT_LINE")
    elif avl <= 14.5:
        sp_sigs.append("SP_MID_LINE")
    elif avl <= 22.5:
        sp_sigs.append("SP_BIG_LINE")

    # Totals signals
    h_pace = float(_f(ht.get("pace_poss"), 68.4) or 68.4)
    a_pace = float(_f(at.get("pace_poss"), 68.4) or 68.4)
    slow_p = min(h_pace, a_pace)
    avg_p = (h_pace + a_pace) / 2.0
    avg_ftr = (float(_f(ht.get("ftr"), 32.0) or 32.0) + float(_f(at.get("ftr"), 32.0) or 32.0)) / 2.0
    elev_m = float(_f(env.get("elevation_m"), _f(obj.get("venue_elev_m"), 180.0)) or 180.0)
    sight = str(env.get("sightline_type") or obj.get("sightline_type") or "campus").lower()

    tot_sigs = ["TOT_UNDER" if tot_dir == "U" else "TOT_OVER"]
    if 2.0 <= tot_gap <= 5.5:
        tot_sigs.append("TOT_GAP_MOD")
    elif tot_gap > 5.5:
        tot_sigs.append("TOT_GAP_WIDE")
    if tot_dir == "U" and min_gp >= 10:
        if slow_p <= 65.5 and avg_p <= 68.5 and avg_ftr <= 35.5:
            tot_sigs.append("TOT_SLOW_GRIND")
        if avg_p >= 71.0 and tot_line >= 152.0:
            tot_sigs.append("TOT_FAST_FADE")
        if elev_m >= 1280.0 or sight in ("dome", "ballroom"):
            tot_sigs.append("TOT_Z7_DOME")
    if tot_steam is not None:
        if tot_steam <= -1.0:
            tot_sigs.append("TOT_PRICE_DISC")
        elif tot_steam >= 1.0:
            tot_sigs.append("TOT_CHASE_STEAM")

    return {
        "spread": {
            "sigs": sp_sigs, "gap": sp_gap, "vegas_line": sp_line,
            "is_divergence": (sp_tier == "DIVERGENCE"),
            "min_gp": min_gp, "hard_veto": agree_hot, "veto_reason": "Hot-Streak 3+W Chalk Veto",
            "clv_pts": sp_clv,
        },
        "total": {
            "sigs": tot_sigs, "gap": tot_gap, "vegas_line": tot_line,
            "is_divergence": (tot_tier == "DIVERGENCE"),
            "min_gp": min_gp, "hard_veto": False, "clv_pts": tot_clv,
        },
    }


def extract_football_features(obj, sport="NFL", is_ledger=False):
    lg = str(sport or obj.get("league") or "NFL").upper()
    if is_ledger:
        sr = obj.get("spread_record") or {}
        tr = obj.get("total_record") or {}
        snap = obj.get("pre_kick_snapshot") or {}
        vm = snap.get("v250_model") or {}
        env = snap.get("environmental_payload") or {}
        sp_line = float(_f(sr.get("vegas_closing_line"), _f(sr.get("vegas_line"), 0.0)) or 0.0)
        sp_proj = float(_f(sr.get("tip_proj"), sp_line) or sp_line)
        sp_tier = str(sr.get("tier_badge") or vm.get("sp_tier") or "TOO_CLOSE").upper()
        sp_conv = str(sr.get("conv_tier") or vm.get("sp_conv_tier") or "").upper()
        sp_is_dm = bool(sr.get("is_diamond") or vm.get("sp_is_diamond"))
        hc = str(obj.get("home_team") or "")
        ac = str(obj.get("away_team") or "")
        pick_tm = str(sr.get("pick_team") or "")
        pick_home = (pick_tm == hc) if pick_tm else (sp_line == _f(snap.get("vegas_home_spread"), sp_line))
        sp_clv = None
        if sr.get("live_closing_line") is not None and sr.get("vegas_closing_line") is not None:
            sp_clv = round(float(sr["vegas_closing_line"]) - float(sr["live_closing_line"]), 1)

        tot_dir = str(tr.get("tip_direction") or ("U" if str(vm.get("tot_pick") or "").startswith("U") else "O")).upper()
        tot_line = float(_f(tr.get("vegas_closing_line"), _f(tr.get("vegas_line"), 45.5)) or 45.5)
        tot_proj = float(_f(tr.get("tip_proj"), tot_line) or tot_line)
        tot_tier = str(tr.get("tier_badge") or vm.get("tot_tier") or "TOO_CLOSE").upper()
        tot_conv = str(tr.get("conv_tier") or vm.get("tot_conv_tier") or "").upper()
        tot_is_dm = bool(tr.get("is_diamond") or vm.get("tot_is_diamond"))
        tot_clv = None
        if tr.get("live_closing_line") is not None and tr.get("vegas_closing_line") is not None:
            d_c = float(tr["vegas_closing_line"]) - float(tr["live_closing_line"])
            tot_clv = round(d_c if tot_dir == "U" else -d_c, 1)
        steam_h = None
    else:
        vm = obj.get("v250_model") or {}
        env = obj.get("environmental_payload") or {}
        hc = str(obj.get("home_team") or "")
        ac = str(obj.get("away_team") or "")
        v_hsp = float(_f(vm.get("vegas_home_sp"), 0.0) or 0.0)
        f_hsp = float(_f(vm.get("fair_home_sp"), v_hsp) or v_hsp)
        pick_home = (v_hsp - f_hsp) >= 0.0
        sp_line = v_hsp if pick_home else -v_hsp
        sp_proj = f_hsp if pick_home else -f_hsp
        sp_tier = str(vm.get("sp_tier") or "TOO_CLOSE").upper()
        sp_conv = str(vm.get("sp_conv_tier") or "").upper()
        sp_is_dm = bool(vm.get("sp_is_diamond"))
        sp_clv = None
        tot_pick = str(vm.get("tot_pick") or "")
        tot_dir = "U" if tot_pick.startswith("U") else ("O" if tot_pick.startswith("O") else ("U" if _f(vm.get("fair_tot"), 45.0) < _f(vm.get("vegas_tot"), 45.0) else "O"))
        tot_line = float(_f(vm.get("vegas_tot"), 45.5) or 45.5)
        tot_proj = float(_f(vm.get("fair_tot"), tot_line) or tot_line)
        tot_tier = str(vm.get("tot_tier") or "TOO_CLOSE").upper()
        tot_conv = str(vm.get("tot_conv_tier") or "").upper()
        tot_is_dm = bool(vm.get("tot_is_diamond"))
        tot_clv = None
        raw_st_ag_h = _f(obj.get("steam_against_home_pts"))
        steam_h = (-raw_st_ag_h if pick_home else raw_st_ag_h) if raw_st_ag_h is not None else None

    sp_gap = round(abs(sp_line - sp_proj), 2)
    tot_gap = round(abs(tot_line - tot_proj), 2)
    is_dog = sp_line > 0.0
    avl = abs(sp_line)
    is_dome = bool(env.get("is_dome", False))
    eff_w = float(_f(env.get("eff_wind_mph"), _f(env.get("wind_mph"), 0.0)) or 0.0)
    heavy_storm = bool(env.get("heavy_storm", False))
    elev_m = float(_f(env.get("elevation_m"), 150.0) or 150.0)

    sp_sigs = []
    if 1.25 <= sp_gap < 3.0:
        sp_sigs.append("SP_GAP_SWEET")
    elif sp_gap >= 3.0:
        sp_sigs.append("SP_GAP_STRONG")
    sp_sigs.append("SP_DOG" if is_dog else "SP_FAV")
    if avl <= 6.5:
        sp_sigs.append("SP_SHORT_SPREAD")
    elif avl <= 14.5:
        sp_sigs.append("SP_MID_SPREAD")
    elif avl <= 21.5:
        sp_sigs.append("SP_BIG_SPREAD")
    if vm.get("dual_core_agree"):
        sp_sigs.append("SP_DUAL_AGREE")
    if sp_is_dm:
        sp_sigs.append("SP_DIAMOND_TAG")

    hard_veto = False
    veto_reason = ""
    if lg == "NFL":
        ub = vm.get("unit_breakdown") or {}
        if ub.get("has_roster_cliff"):
            sp_sigs.append("SP_ROSTER_CLIFF")
        tr_home = float(_f(ub.get("pass_trench_linear_pts"), 0.0) or 0.0) + float(_f(ub.get("run_trench_fit_pts"), 0.0) or 0.0)
        if (tr_home if pick_home else -tr_home) >= 0.75:
            sp_sigs.append("SP_TRENCH_ALIGN")
        if steam_h is not None:
            if steam_h <= -1.0:
                sp_sigs.append("SP_PRICE_DISC")
            elif steam_h >= 1.0:
                sp_sigs.append("SP_CHASE_STEAM")
        if vm.get("w17_18_rest_guard") or sp_conv == "W17_18_REST_GUARD":
            hard_veto, veto_reason = True, "W17-18 Rest Risk Guard"

        tot_sigs = ["TOT_UNDER" if tot_dir == "U" else "TOT_OVER"]
        if tot_gap >= 1.5:
            tot_sigs.append("TOT_GAP_MOD")
        if (not is_dome) and (eff_w >= 14.0 or heavy_storm) and tot_dir == "U":
            tot_sigs.append("TOT_WIND_STORM")
        if (is_dome or ub.get("is_outdoor_turf")) and tot_dir == "O":
            tot_sigs.append("TOT_DOME_TURF")
        if ub.get("div_game") and tot_dir == "U":
            tot_sigs.append("TOT_DIV_UNDER")
        if float(_f(ub.get("ol_k_clean_tot"), 0.0) or 0.0) <= -0.35 and tot_dir == "U":
            tot_sigs.append("TOT_OL_K_UNDER")
        if tot_is_dm:
            tot_sigs.append("TOT_DIAMOND_TAG")
    else:
        nb = vm.get("ncaa_breakdown") or {}
        bov = vm.get("bowl_overrides") or {}
        tr_home = float(_f(vm.get("trench_st_home"), _f(nb.get("trench_st_home_pts"), 0.0)) or 0.0)
        if (tr_home if pick_home else -tr_home) >= 0.75:
            sp_sigs.append("SP_TRENCH_ALIGN")
        opt_sh = float(_f(bov.get("optout_net_home_spread_shift"), 0.0) or 0.0)
        if abs(opt_sh) >= 1.5 and ((opt_sh < 0 and pick_home) or (opt_sh > 0 and not pick_home)):
            sp_sigs.append("SP_PORTAL_EDGE")
        if vm.get("bowl_dog_guard") or sp_conv in ("BOWL_DOG_GUARD", "NY6_CFP_GUARD", "FIGHT_HOT_VETO"):
            sp_sigs.append("SP_BOWL_GUARD")
            hard_veto = True
            veto_reason = sp_conv or "Bowl/CFP Guard"

        tot_sigs = ["TOT_UNDER" if tot_dir == "U" else "TOT_OVER"]
        if 2.0 <= tot_gap < 4.5:
            tot_sigs.append("TOT_GAP_MOD")
        elif tot_gap >= 4.5:
            tot_sigs.append("TOT_GAP_WIDE")
        if (not is_dome) and (eff_w >= 15.0 or heavy_storm) and tot_dir == "U":
            tot_sigs.append("TOT_WIND_STORM")
        if elev_m >= 1280.0 and tot_dir == "U":
            tot_sigs.append("TOT_ALT_Z7_U")
        if (hc in ("ARMY", "NAVY", "AFA") or ac in ("ARMY", "NAVY", "AFA")) and tot_dir == "U":
            tot_sigs.append("TOT_SVC_ACAD_U")
        if is_dome and tot_dir == "O":
            tot_sigs.append("TOT_DOME_OVER")
        if tot_is_dm:
            tot_sigs.append("TOT_DIAMOND_TAG")

    return {
        "spread": {
            "sigs": sp_sigs, "gap": sp_gap, "vegas_line": sp_line,
            "is_divergence": (sp_tier == "DIVERGENCE"),
            "min_gp": 10, "hard_veto": hard_veto, "veto_reason": veto_reason,
            "clv_pts": sp_clv,
        },
        "total": {
            "sigs": tot_sigs, "gap": tot_gap, "vegas_line": tot_line,
            "is_divergence": (tot_tier == "DIVERGENCE"),
            "min_gp": 10, "hard_veto": False, "clv_pts": tot_clv,
        },
    }


# ==============================================================================
# CAUSAL WALK-FORWARD TRAINER & PAYLOAD ATTACHER (HOOPS + FOOTBALL)
# ==============================================================================
def run_causal_living_gate_for_sport(sport, ledger_entries, active_games):
    sport_u = str(sport or "NCAAB").upper()
    gate = LivingMetaGate(sport=sport_u)
    is_cbb = (sport_u == "NCAAB")

    finals = [
        e for e in (ledger_entries or {}).values()
        if isinstance(e, dict)
        and str(e.get("league") or ("NCAAB" if is_cbb else "NFL")).upper() == sport_u
        and str(e.get("status") or "").upper() == "FINAL"
    ]
    finals.sort(key=lambda e: str(e.get("date_label") or e.get("commence_time") or ""))

    # Group chronologically by slate key (date for CBB; week bucket for NFL/NCAA)
    by_slate = defaultdict(list)
    for e in finals:
        dt_s = str(e.get("date_label") or str(e.get("commence_time") or "")[:10])
        if is_cbb:
            sk = dt_s[:10]
        else:
            # 4-day football week cluster using ISO year-week
            try:
                from datetime import datetime
                d0 = datetime.strptime(dt_s[:10], "%Y-%m-%d").date()
                iso = d0.isocalendar()
                sk = f"{iso[0]}-W{iso[1]:02d}"
            except Exception:
                sk = dt_s[:10]
        by_slate[sk].append(e)

    sp_static_smash, sp_living_all, sp_living_topk, sp_living_sniper = [], [], [], []
    tot_static_smash, tot_living_all, tot_living_topk, tot_living_sniper = [], [], [], []
    ledger_shadow_map = {}

    for sk in sorted(by_slate.keys()):
        slate_ents = by_slate[sk]
        scored = []
        for e in slate_ents:
            feats = extract_cbb_features(e, is_ledger=True) if is_cbb else extract_football_features(e, sport=sport_u, is_ledger=True)
            sc_sp = gate.score_market("spread", feats["spread"])
            sc_tot = gate.score_market("total", feats["total"])
            sr = e.get("spread_record") or {}
            tr = e.get("total_record") or {}
            r_sp = sr.get("result_tip")
            r_tot = tr.get("result_tip")
            if sr.get("tier_badge") == "SMASH" and r_sp in ("HIT", "MISS", "BLUE_BALLS", "PUSH"):
                sp_static_smash.append(r_sp)
            if tr.get("tier_badge") == "SMASH" and r_tot in ("HIT", "MISS", "BLUE_BALLS", "PUSH"):
                tot_static_smash.append(r_tot)
            scored.append((e, feats, sc_sp, sc_tot, r_sp, r_tot))

        # Rank Top-K qualified per slate (1:1 causal selection)
        sp_qual = [x for x in scored if x[2]["tier"] in ("LIVING_SMASH", "LIVING_SNIPER") and x[4] in ("HIT", "MISS", "BLUE_BALLS", "PUSH")]
        sp_qual.sort(key=lambda x: x[2]["score"], reverse=True)
        sp_topk_ids = {x[0]["game_id"] for x in sp_qual[:gate.max_per_slate]}

        tot_qual = [x for x in scored if x[3]["tier"] in ("LIVING_SMASH", "LIVING_SNIPER") and x[5] in ("HIT", "MISS", "BLUE_BALLS", "PUSH")]
        tot_qual.sort(key=lambda x: x[3]["score"], reverse=True)
        tot_topk_ids = {x[0]["game_id"] for x in tot_qual[:gate.max_per_slate]}

        for e, feats, sc_sp, sc_tot, r_sp, r_tot in scored:
            gid = e.get("game_id")
            sp_in_topk = gid in sp_topk_ids
            tot_in_topk = gid in tot_topk_ids
            if r_sp in ("HIT", "MISS", "BLUE_BALLS", "PUSH"):
                if sc_sp["tier"] in ("LIVING_SMASH", "LIVING_SNIPER"):
                    sp_living_all.append(r_sp)
                    if sc_sp["tier"] == "LIVING_SNIPER":
                        sp_living_sniper.append(r_sp)
                    if sp_in_topk:
                        sp_living_topk.append(r_sp)
            if r_tot in ("HIT", "MISS", "BLUE_BALLS", "PUSH"):
                if sc_tot["tier"] in ("LIVING_SMASH", "LIVING_SNIPER"):
                    tot_living_all.append(r_tot)
                    if sc_tot["tier"] == "LIVING_SNIPER":
                        tot_living_sniper.append(r_tot)
                    if tot_in_topk:
                        tot_living_topk.append(r_tot)
            ledger_shadow_map[gid] = {
                "spread": {"score": sc_sp["score"], "tier": sc_sp["tier"], "in_topk": sp_in_topk},
                "total":  {"score": sc_tot["score"], "tier": sc_tot["tier"], "in_topk": tot_in_topk},
            }

        # Strictly post-slate posterior update
        for e, feats, sc_sp, sc_tot, r_sp, r_tot in scored:
            gid = e.get("game_id")
            if r_sp in ("HIT", "MISS", "BLUE_BALLS"):
                gate.update("spread", sc_sp["sigs"], r_sp, clv_pts=feats["spread"].get("clv_pts"), was_triggered=(gid in sp_topk_ids))
            if r_tot in ("HIT", "MISS", "BLUE_BALLS"):
                gate.update("total", sc_tot["sigs"], r_tot, clv_pts=feats["total"].get("clv_pts"), was_triggered=(gid in tot_topk_ids))

    # Score live active games for this sport
    active_for_sport = [
        g for g in (active_games or [])
        if isinstance(g, dict) and str(g.get("league") or ("NCAAB" if is_cbb else "NFL")).upper() == sport_u
    ]
    active_scored = []
    for g in active_for_sport:
        feats = extract_cbb_features(g, is_ledger=False) if is_cbb else extract_football_features(g, sport=sport_u, is_ledger=False)
        sc_sp = gate.score_market("spread", feats["spread"])
        sc_tot = gate.score_market("total", feats["total"])
        active_scored.append((g, sc_sp, sc_tot))

    sp_act_q = [x for x in active_scored if x[1]["tier"] in ("LIVING_SMASH", "LIVING_SNIPER")]
    sp_act_q.sort(key=lambda x: x[1]["score"], reverse=True)
    sp_act_top = {x[0].get("game_id") for x in sp_act_q[:gate.max_per_slate]}

    tot_act_q = [x for x in active_scored if x[2]["tier"] in ("LIVING_SMASH", "LIVING_SNIPER")]
    tot_act_q.sort(key=lambda x: x[2]["score"], reverse=True)
    tot_act_top = {x[0].get("game_id") for x in tot_act_q[:gate.max_per_slate]}

    active_board_summary = []
    for g, sc_sp, sc_tot in active_scored:
        gid = g.get("game_id")
        sp_obj = dict(sc_sp, is_slate_topk=(gid in sp_act_top))
        tot_obj = dict(sc_tot, is_slate_topk=(gid in tot_act_top))
        g["living_gate"] = {
            "version": LIVING_GATE_VERSION,
            "mode": "SHADOW_READ_ONLY",
            "spread": sp_obj,
            "total": tot_obj,
        }
        vm = g.get("v250_model") or {}
        active_board_summary.append({
            "game_id": gid,
            "matchup": f"{g.get('away_team')} @ {g.get('home_team')}",
            "sp_pick": vm.get("sp_pick") or f"{vm.get('pick_team')} {float(_f(vm.get('pick_line'), 0.0) or 0.0):+.1f}",
            "sp_static": vm.get("sp_tier"),
            "sp_score": sp_obj["score"],
            "sp_tier": sp_obj["tier"],
            "sp_topk": sp_obj["is_slate_topk"],
            "tot_pick": vm.get("tot_pick") or f"{vm.get('tot_dir')} {vm.get('vegas_tot')}",
            "tot_static": vm.get("tot_tier"),
            "tot_score": tot_obj["score"],
            "tot_tier": tot_obj["tier"],
            "tot_topk": tot_obj["is_slate_topk"],
        })

    # Stamp shadow tags onto ledger entries (non-destructive)
    for gid, sh in ledger_shadow_map.items():
        ent = (ledger_entries or {}).get(gid)
        if isinstance(ent, dict):
            ent["living_gate_shadow"] = sh

    return {
        "version": LIVING_GATE_VERSION,
        "sport": sport_u,
        "mode": "SHADOW_READ_ONLY",
        "n_finals_trained": len(finals),
        "max_per_slate": gate.max_per_slate,
        "blowout_cap": gate.blowout_cap,
        "spread_audit": {
            "static_smash": _summarize(sp_static_smash),
            "living_all_qualified": _summarize(sp_living_all),
            "living_topk_per_slate": _summarize(sp_living_topk),
            "living_sniper_only": _summarize(sp_living_sniper),
        },
        "total_audit": {
            "static_smash": _summarize(tot_static_smash),
            "living_all_qualified": _summarize(tot_living_all),
            "living_topk_per_slate": _summarize(tot_living_topk),
            "living_sniper_only": _summarize(tot_living_sniper),
        },
        "signal_health": gate.health_table(),
        "active_slate": sorted(active_board_summary, key=lambda x: max(x["sp_score"], x["tot_score"]), reverse=True),
    }


def attach_hoops_living_gate(payload):
    """Attaches Layer-2 Living Meta-Gate v2.0 shadow state & per-game scores onto hoops_data.json payload."""
    if not isinstance(payload, dict):
        return payload
    entries = (payload.get("historical_ledger") or {}).get("entries") or {}
    games = payload.get("games") or []
    summary = run_causal_living_gate_for_sport("NCAAB", entries, games)
    payload["living_meta_gate"] = summary
    return summary


def attach_football_living_gate(payload):
    """Attaches Layer-2 Living Meta-Gate v2.0 shadow state & per-game scores onto data.json payload (NFL + NCAA)."""
    if not isinstance(payload, dict):
        return payload
    entries = (payload.get("historical_ledger") or {}).get("entries") or {}
    games = payload.get("games") or []
    nfl_sum = run_causal_living_gate_for_sport("NFL", entries, games)
    ncaa_sum = run_causal_living_gate_for_sport("NCAA", entries, games)
    out = {
        "version": LIVING_GATE_VERSION,
        "mode": "SHADOW_READ_ONLY",
        "NFL": nfl_sum,
        "NCAA": ncaa_sum,
    }
    payload["living_meta_gate"] = out
    return out


if __name__ == "__main__":
    import json, os
    for fn, fn_attach in (("hoops_data (1).json", attach_hoops_living_gate), ("data (3).json", attach_football_living_gate)):
        if not os.path.exists(fn):
            continue
        blob = json.load(open(fn, encoding="utf-8"))
        res = fn_attach(blob)
        print(f"\n=== SELF-TEST: {fn} ===")
        if "NFL" in res:
            for lg in ("NFL", "NCAA"):
                s = res[lg]
                print(f"  [{lg} | {s['n_finals_trained']} finals]")
                print(f"    SP Static SMASH : {s['spread_audit']['static_smash']}")
                print(f"    SP Living All   : {s['spread_audit']['living_all_qualified']}")
                print(f"    SP Living Top-3 : {s['spread_audit']['living_topk_per_slate']}")
                print(f"    SP Living Sniper: {s['spread_audit']['living_sniper_only']}")
                print(f"    TO Static SMASH : {s['total_audit']['static_smash']}")
                print(f"    TO Living All   : {s['total_audit']['living_all_qualified']}")
                print(f"    TO Living Top-3 : {s['total_audit']['living_topk_per_slate']}")
                sp_hits = [r for r in s["active_slate"] if r["sp_topk"]]
                tot_hits = [r for r in s["active_slate"] if r["tot_topk"]]
                print(f"    Active Top-3 SP : {[(r['matchup'], r['sp_pick'], r['sp_score'], r['sp_tier']) for r in sp_hits]}")
                print(f"    Active Top-3 TO : {[(r['matchup'], r['tot_pick'], r['tot_score'], r['tot_tier']) for r in tot_hits]}")
        else:
            s = res
            print(f"  [NCAAB | {s['n_finals_trained']} finals]")
            print(f"    SP Static SMASH : {s['spread_audit']['static_smash']}")
            print(f"    SP Living All   : {s['spread_audit']['living_all_qualified']}")
            print(f"    SP Living Top-3 : {s['spread_audit']['living_topk_per_slate']}")
            print(f"    SP Living Sniper: {s['spread_audit']['living_sniper_only']}")
            print(f"    TO Static SMASH : {s['total_audit']['static_smash']}")
            print(f"    TO Living All   : {s['total_audit']['living_all_qualified']}")
            print(f"    TO Living Top-3 : {s['total_audit']['living_topk_per_slate']}")
            sp_hits = [r for r in s["active_slate"] if r["sp_topk"]]
            tot_hits = [r for r in s["active_slate"] if r["tot_topk"]]
            print(f"    Active Top-3 SP : {[(r['matchup'], r['sp_pick'], r['sp_score'], r['sp_tier']) for r in sp_hits]}")
            print(f"    Active Top-3 TO : {[(r['matchup'], r['tot_pick'], r['tot_score'], r['tot_tier']) for r in tot_hits]}")
