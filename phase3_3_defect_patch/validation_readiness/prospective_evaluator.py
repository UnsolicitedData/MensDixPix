#!/usr/bin/env python3
"""
DixPix Pre-Registered Prospective Statistical Validation Evaluator (Priority C3 & C4)
Implements every metric and gate specified in STATISTICAL_VALIDATION_PROTOCOL.md and
SAMPLE_ADEQUACY_GATES.json without mutating any captured records.
"""
import json
import math
import os
import random
from collections import defaultdict
from datetime import datetime, timezone

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_GATES_PATH = os.path.join(THIS_DIR, "SAMPLE_ADEQUACY_GATES.json")


def clamp(v, lo, hi):
    return max(lo, min(hi, float(v)))


def american_to_decimal(odds):
    o = float(odds)
    return (o / 100.0) + 1.0 if o > 0 else (100.0 / abs(o)) + 1.0


def american_to_implied_prob(odds):
    o = float(odds)
    return (100.0 / (o + 100.0)) if o > 0 else (abs(o) / (abs(o) + 100.0))


def two_way_no_vig_prob(side_odds, opp_odds):
    """Proper two-sided vig removal ONLY when both prices are observed and valid."""
    if side_odds is None or opp_odds is None:
        return None
    pa = american_to_implied_prob(side_odds)
    pb = american_to_implied_prob(opp_odds)
    if (pa + pb) <= 0.0:
        return None
    return pa / (pa + pb)


def settle_flat_profit(settlement, odds):
    if settlement == "PUSH":
        return 0.0
    if settlement == "HIT":
        return american_to_decimal(odds) - 1.0
    if settlement == "MISS":
        return -1.0
    return None


def wilson_ci_95(wins, total, z=1.959963984540054):
    if total <= 0:
        return [None, None]
    p = wins / total
    denom = 1.0 + (z * z) / total
    center = (p + (z * z) / (2.0 * total)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * total)) / total)) / denom
    return [round(max(0.0, center - half) * 100.0, 2), round(min(1.0, center + half) * 100.0, 2)]


def bootstrap_mean_ci(values, n_boot=2000, seed=20261230):
    vals = [float(x) for x in values if x is not None]
    n = len(vals)
    if n == 0:
        return {"n": 0, "mean": None, "ci95": [None, None]}
    obs = sum(vals) / n
    if n < 5:
        return {"n": n, "mean": round(obs, 5), "ci95": [None, None]}
    rng = random.Random(seed)
    means = []
    for _ in range(n_boot):
        s = sum(rng.choices(vals, k=n)) / n
        means.append(s)
    means.sort()
    lo = means[int(0.025 * n_boot)]
    hi = means[int(0.975 * n_boot)]
    return {"n": n, "mean": round(obs, 5), "ci95": [round(lo, 5), round(hi, 5)]}


def compute_bucket_calibration(pairs):
    """pairs = list of (prob, y in {0.0, 1.0})."""
    bins_spec = [
        ("<0.50", 0.0, 0.50),
        ("0.50-0.55", 0.50, 0.55),
        ("0.55-0.60", 0.55, 0.60),
        ("0.60-0.65", 0.60, 0.65),
        ("0.65-0.70", 0.65, 0.70),
        ("0.70+", 0.70, 1.01),
    ]
    n_tot = len(pairs)
    if n_tot == 0:
        return None, []
    ece = 0.0
    out_bins = []
    for lbl, lo, hi in bins_spec:
        sub = [(p, y) for p, y in pairs if lo <= p < hi]
        if not sub:
            continue
        mp = sum(x[0] for x in sub) / len(sub)
        wins = sum(1 for x in sub if x[1] >= 0.5)
        my = wins / len(sub)
        ece += (len(sub) / n_tot) * abs(mp - my)
        out_bins.append({
            "bucket": lbl,
            "n": len(sub),
            "predicted_win_rate_pct": round(mp * 100.0, 2),
            "observed_win_rate_pct": round(my * 100.0, 2),
            "observed_ci95_pct": wilson_ci_95(wins, len(sub)),
        })
    return round(ece, 5), out_bins


def summarize_slice(joined_rows, n_boot=2000, seed=20261230):
    """Computes full pre-registered statistical suite on a slice of (pred, outcome) tuples."""
    ordered = sorted(joined_rows, key=lambda x: (x[0]["commence_time_utc"], x[0]["game_id"], x[0]["prediction_id"]))
    n_total = len(ordered)
    if n_total == 0:
        return {"n_total": 0, "n_decisive": 0, "n_pushes": 0}

    decisive = [(p, o) for p, o in ordered if o["market_settlement"] in ("HIT", "MISS")]
    pushes = sum(1 for _, o in ordered if o["market_settlement"] == "PUSH")
    hits = sum(1 for _, o in decisive if o["market_settlement"] == "HIT")
    misses = len(decisive) - hits

    cal_pairs = []
    raw_pairs = []
    cal_brier_vals, cal_ll_vals = [], []
    raw_brier_vals, raw_ll_vals = [], []

    # Two-way market benchmark pairs (strictly TWO_WAY_OBSERVED)
    mkt_brier_diffs, mkt_ll_diffs = [], []
    mkt_brier_vals, mkt_ll_vals = [], []
    single_sided_cnt = 0
    missing_price_cnt = 0

    for p, o in decisive:
        y = 1.0 if o["market_settlement"] == "HIT" else 0.0
        cp = p["model_probabilities"].get("calibrated_win_prob")
        rp = p["model_probabilities"].get("raw_win_prob")
        if cp is not None:
            cpc = clamp(cp, 1e-6, 1.0 - 1e-6)
            cb = (cpc - y) ** 2
            cl = -(y * math.log(cpc) + (1.0 - y) * math.log(1.0 - cpc))
            cal_pairs.append((cpc, y))
            cal_brier_vals.append(cb)
            cal_ll_vals.append(cl)
        if rp is not None:
            rpc = clamp(rp, 1e-6, 1.0 - 1e-6)
            raw_pairs.append((rpc, y))
            raw_brier_vals.append((rpc - y) ** 2)
            raw_ll_vals.append(-(y * math.log(rpc) + (1.0 - y) * math.log(1.0 - rpc)))

        ms = p["market_snapshot"]
        if ms["price_class"] == "TWO_WAY_OBSERVED":
            mp = two_way_no_vig_prob(ms["side_price_american"], ms["opposing_price_american"])
            if mp is not None and cp is not None:
                mpc = clamp(mp, 1e-6, 1.0 - 1e-6)
                mb = (mpc - y) ** 2
                ml = -(y * math.log(mpc) + (1.0 - y) * math.log(1.0 - mpc))
                mkt_brier_vals.append(mb)
                mkt_ll_vals.append(ml)
                cpc = clamp(cp, 1e-6, 1.0 - 1e-6)
                mkt_brier_diffs.append(((cpc - y) ** 2) - mb)
                mkt_ll_diffs.append((-(y * math.log(cpc) + (1.0 - y) * math.log(1.0 - cpc))) - ml)
        elif ms["price_class"] == "SINGLE_SIDED_OBSERVED":
            single_sided_cnt += 1
        else:
            missing_price_cnt += 1

    # MAE for SPREAD and TOTAL
    sp_mod_errs, sp_vg_errs = [], []
    tot_mod_errs, tot_vg_errs = [], []
    for p, o in ordered:
        act_margin = float(o["final_home_score"] - o["final_away_score"])
        act_tot = float(o["final_home_score"] + o["final_away_score"])
        if p["market_type"] == "SPREAD" and p.get("fair_spread") is not None:
            sp_mod_errs.append(abs((-p["fair_spread"]) - act_margin))
            ref_sp = o.get("closing_spread") if o.get("closing_spread") is not None else p["market_snapshot"].get("line")
            if ref_sp is not None:
                sp_vg_errs.append(abs((-ref_sp) - act_margin))
        elif p["market_type"] == "TOTAL" and p.get("fair_total") is not None:
            tot_mod_errs.append(abs(p["fair_total"] - act_tot))
            ref_tot = o.get("closing_total") if o.get("closing_total") is not None else p["market_snapshot"].get("line")
            if ref_tot is not None:
                tot_vg_errs.append(abs(ref_tot - act_tot))

    # CLV
    clvs = [o["clv_pts"] for _, o in ordered if o.get("clv_pts") is not None]
    clv_ci = bootstrap_mean_ci(clvs, n_boot=n_boot, seed=seed)
    clv_sorted = sorted(clvs)
    clv_med = (clv_sorted[len(clv_sorted) // 2] if len(clv_sorted) % 2 == 1
               else (clv_sorted[len(clv_sorted) // 2 - 1] + clv_sorted[len(clv_sorted) // 2]) / 2.0) if clv_sorted else None

    # Flat-stake PnL, ROI, and Max Drawdown strictly on observed executable prices
    profits = []
    cum = peak = mdd = 0.0
    for p, o in ordered:
        side_o = p["market_snapshot"].get("side_price_american")
        if side_o is None:
            continue
        prof = settle_flat_profit(o["market_settlement"], side_o)
        if prof is None:
            continue
        if o["market_settlement"] != "PUSH":
            profits.append(prof)
        cum += prof
        if cum > peak:
            peak = cum
        else:
            mdd = max(mdd, peak - cum)

    roi_ci = bootstrap_mean_ci([x * 100.0 for x in profits], n_boot=n_boot, seed=seed + 1)
    ece_cal, buckets_cal = compute_bucket_calibration(cal_pairs)

    return {
        "n_total": n_total,
        "n_decisive": len(decisive),
        "n_pushes": pushes,
        "hits": hits,
        "misses": misses,
        "directional_accuracy_pct": round(hits / len(decisive) * 100.0, 2) if decisive else None,
        "directional_accuracy_ci95_pct": wilson_ci_95(hits, len(decisive)),
        "calibrated_brier": round(sum(cal_brier_vals) / len(cal_brier_vals), 5) if cal_brier_vals else None,
        "calibrated_logloss": round(sum(cal_ll_vals) / len(cal_ll_vals), 5) if cal_ll_vals else None,
        "raw_brier": round(sum(raw_brier_vals) / len(raw_brier_vals), 5) if raw_brier_vals else None,
        "raw_logloss": round(sum(raw_ll_vals) / len(raw_ll_vals), 5) if raw_ll_vals else None,
        "ece": ece_cal,
        "calibration_buckets": buckets_cal,
        "market_benchmark_two_way": {
            "n_pairs": len(mkt_brier_vals),
            "single_sided_excluded": single_sided_cnt,
            "missing_price_excluded": missing_price_cnt,
            "market_novig_brier": round(sum(mkt_brier_vals) / len(mkt_brier_vals), 5) if mkt_brier_vals else None,
            "market_novig_logloss": round(sum(mkt_ll_vals) / len(mkt_ll_vals), 5) if mkt_ll_vals else None,
            "model_minus_market_brier": bootstrap_mean_ci(mkt_brier_diffs, n_boot=n_boot, seed=seed + 2),
            "model_minus_market_logloss": bootstrap_mean_ci(mkt_ll_diffs, n_boot=n_boot, seed=seed + 3),
        },
        "mae": {
            "spread_n": len(sp_mod_errs),
            "spread_model_mae": round(sum(sp_mod_errs) / len(sp_mod_errs), 4) if sp_mod_errs else None,
            "spread_vegas_mae": round(sum(sp_vg_errs) / len(sp_vg_errs), 4) if sp_vg_errs else None,
            "total_n": len(tot_mod_errs),
            "total_model_mae": round(sum(tot_mod_errs) / len(tot_mod_errs), 4) if tot_mod_errs else None,
            "total_vegas_mae": round(sum(tot_vg_errs) / len(tot_vg_errs), 4) if tot_vg_errs else None,
        },
        "clv": {
            "n": len(clvs),
            "mean": clv_ci["mean"],
            "median": round(clv_med, 4) if clv_med is not None else None,
            "positive_clv_pct": round(sum(1 for x in clvs if x > 0) / len(clvs) * 100.0, 2) if clvs else None,
            "ci95": clv_ci["ci95"],
        },
        "staking_flat_1u": {
            "n_priced_decisive": len(profits),
            "net_units": round(sum(profits), 3),
            "roi_pct": round(sum(profits) / len(profits) * 100.0, 2) if profits else None,
            "roi_ci95_pct": roi_ci["ci95"],
            "max_drawdown_u": round(mdd, 3),
        },
    }


def evaluate_prospective_store(store, gates_path=DEFAULT_GATES_PATH, allow_synthetic_unit_test=False, n_boot=2000):
    """
    Runs the complete pre-registered statistical evaluation over a ProspectiveValidationStore.
    Strictly excludes reconstructed/noncanonical records and refuses synthetic cohorts unless
    allow_synthetic_unit_test=True is explicitly requested for software testing.
    """
    if store.cohort_type == "SYNTHETIC_TEST" and not allow_synthetic_unit_test:
        raise ValueError("SYNTHETIC_COHORT_BLOCKED: Refusing to evaluate SYNTHETIC_TEST store as real prospective evidence")

    with open(gates_path, "r", encoding="utf-8") as f:
        gates = json.load(f)

    preds = store.load_predictions()
    latest_outcomes = store.latest_outcomes_by_prediction()
    seed = int(gates["statistical_confidence_criteria"].get("bootstrap_seed", 20261230))

    exclusions = {
        "total_predictions_scanned": len(preds),
        "tampered_hash_rejected": 0,
        "synthetic_rejected": 0,
        "reconstructed_or_noncanonical_excluded": 0,
        "missing_outcome_pending": 0,
        "ungraded_outcome_excluded": 0,
        "admitted_canonical_prospective": 0,
    }

    admitted = []
    for p in preds:
        if not store.verify_prediction_immutability(p):
            exclusions["tampered_hash_rejected"] += 1
            continue
        if p.get("cohort_type") == "SYNTHETIC_TEST" and not allow_synthetic_unit_test:
            exclusions["synthetic_rejected"] += 1
            continue
        if p.get("record_provenance_class") != "CANONICAL_PROSPECTIVE":
            exclusions["reconstructed_or_noncanonical_excluded"] += 1
            continue
        out = latest_outcomes.get(p["prediction_id"])
        if out is None:
            exclusions["missing_outcome_pending"] += 1
            continue
        if out.get("market_settlement") == "UNGRADED":
            exclusions["ungraded_outcome_excluded"] += 1
            continue
        exclusions["admitted_canonical_prospective"] += 1
        admitted.append((p, out))

    # Decision-class slices (preserving bets, passes, and vetoes!)
    bets_only = [(p, o) for p, o in admitted if p["decision"]["recommendation"] == "BET"]
    pass_watch = [(p, o) for p, o in admitted if p["decision"]["recommendation"] in ("PASS", "WATCH")]
    vetoed_only = [(p, o) for p, o in admitted if p["decision"]["recommendation"] == "VETO"]

    overall_all = summarize_slice(admitted, n_boot=n_boot, seed=seed)
    overall_bets = summarize_slice(bets_only, n_boot=n_boot, seed=seed + 10)
    overall_pw = summarize_slice(pass_watch, n_boot=n_boot, seed=seed + 20)
    overall_veto = summarize_slice(vetoed_only, n_boot=n_boot, seed=seed + 30)

    def _stratify(key_fn):
        grp = defaultdict(list)
        for pair in admitted:
            grp[key_fn(pair[0])].append(pair)
        return {k: summarize_slice(v, n_boot=n_boot, seed=seed + 100) for k, v in sorted(grp.items())}

    by_sport = _stratify(lambda p: p["sport"])
    by_market = _stratify(lambda p: p["market_type"])
    by_model_version = _stratify(lambda p: p["model_version"])
    by_regime = _stratify(lambda p: p["regime"])

    # Evaluate Sample Adequacy & Statistical Gates (Priority C4)
    min_req = gates["minimum_sample_requirements"]
    c8_n = sum(1 for p, o in admitted if p["sport"] == "NCAA" and p["player_availability_provenance"].get("c8_roster_factor_active") and o["market_settlement"] in ("HIT", "MISS"))
    ot_by_sport = {
        sp: sum(1 for p, o in admitted if p["sport"] == sp and o.get("went_to_ot") is True)
        for sp in ("NFL", "NCAA", "NCAAB")
    }

    gate_checks = {
        "overall_decisive_n": {"observed": overall_all["n_decisive"], "required": min_req["overall_decisive_predictions"], "passed": overall_all["n_decisive"] >= min_req["overall_decisive_predictions"]},
        "actionable_bets_n": {"observed": overall_bets["n_decisive"], "required": min_req["actionable_bets_minimum"], "passed": overall_bets["n_decisive"] >= min_req["actionable_bets_minimum"]},
        "two_way_market_pairs_n": {"observed": overall_all.get("market_benchmark_two_way", {}).get("n_pairs", 0), "required": min_req["two_way_observed_market_benchmark_pairs"], "passed": overall_all.get("market_benchmark_two_way", {}).get("n_pairs", 0) >= min_req["two_way_observed_market_benchmark_pairs"]},
        "clv_observations_n": {"observed": overall_all.get("clv", {}).get("n", 0), "required": min_req["closing_line_value_observations"], "passed": overall_all.get("clv", {}).get("n", 0) >= min_req["closing_line_value_observations"]},
        "per_sport_decisive_n": {
            sp: {"observed": by_sport.get(sp, {}).get("n_decisive", 0), "required": req_n, "passed": by_sport.get(sp, {}).get("n_decisive", 0) >= req_n}
            for sp, req_n in min_req["per_sport_decisive_predictions"].items()
        },
        "def_c3_c8_0_6000x_prospective_n": {
            "observed": c8_n,
            "required": min_req["def_c3_c8_roster_0_6000x_affected_ncaa_games"],
            "passed": c8_n >= min_req["def_c3_c8_roster_0_6000x_affected_ncaa_games"],
            "status": "UNCALIBRATED_PENDING_PROSPECTIVE_POWER" if c8_n < min_req["def_c3_c8_roster_0_6000x_affected_ncaa_games"] else "ADEQUATE_FOR_CONFIRMATORY_TEST",
        },
        "empirical_ot_events_by_sport": {
            sp: {"observed": ot_by_sport[sp], "required": min_req["empirical_overtime_events_per_sport"], "passed": ot_by_sport[sp] >= min_req["empirical_overtime_events_per_sport"]}
            for sp in ("NFL", "NCAA", "NCAAB")
        },
    }

    all_sample_gates_pass = (
        gate_checks["overall_decisive_n"]["passed"]
        and gate_checks["actionable_bets_n"]["passed"]
        and gate_checks["two_way_market_pairs_n"]["passed"]
        and gate_checks["clv_observations_n"]["passed"]
        and all(v["passed"] for v in gate_checks["per_sport_decisive_n"].values())
    )

    brier_ci = overall_all.get("market_benchmark_two_way", {}).get("model_minus_market_brier", {}).get("ci95", [None, None])
    ll_ci = overall_all.get("market_benchmark_two_way", {}).get("model_minus_market_logloss", {}).get("ci95", [None, None])
    brier_sup = (brier_ci[1] is not None and brier_ci[1] < 0.0)
    ll_sup = (ll_ci[1] is not None and ll_ci[1] < 0.0)

    if store.cohort_type == "SYNTHETIC_TEST":
        verdict = "SYNTHETIC_SOFTWARE_TEST_ONLY_NOT_EMPIRICAL_EVIDENCE"
    elif not all_sample_gates_pass:
        verdict = "INSUFFICIENT_SAMPLE_HOLD"
    elif brier_sup and ll_sup:
        verdict = "CONFIRMATORY_STATISTICAL_SUPERIORITY_MET_READY_FOR_GOVERNANCE_REVIEW"
    else:
        verdict = "SAMPLE_ADEQUATE_NO_CONFIRMATORY_SUPERIORITY_HOLD"

    return {
        "evaluation_protocol_version": "1.0.0",
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "evaluation_type": "SYNTHETIC_UNIT_TEST" if store.cohort_type == "SYNTHETIC_TEST" else "CONFIRMATORY_PROSPECTIVE",
        "cohort_type": store.cohort_type,
        "verdict": verdict,
        "exclusion_accounting": exclusions,
        "overall": {
            "ALL_PREDICTIONS": overall_all,
            "ACTIONABLE_BETS_ONLY": overall_bets,
            "PASS_AND_WATCH_ONLY": overall_pw,
            "VETOED_ONLY": overall_veto,
        },
        "stratified": {
            "by_sport": by_sport,
            "by_market_type": by_market,
            "by_model_version": by_model_version,
            "by_regime": by_regime,
        },
        "sample_adequacy_gates": gate_checks,
    }
