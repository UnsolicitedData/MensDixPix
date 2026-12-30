#!/usr/bin/env python3
"""
DixPix Live Prospective Shadow Capture Adapter (Priority C2 & C3)
Connects canonical DixPix prediction outputs (data.json for NFL/NCAA, hoops_data.json for NCAAB,
or live in-process game card dicts from scraper.py / hoops_scraper.py) to ProspectiveValidationStore
in SHADOW_RESEARCH / PROSPECTIVE_REAL mode.

Strict Guarantees:
  1. Zero parallel model: reads canonical v250_model & props_board outputs directly; never recomputes
     fair spreads, fair totals, win probabilities, EV, or tier badges.
  2. Dual pre-kickoff anti-leakage gate:
     - Requires BOTH prediction_generated_utc < commence_time_utc AND capture_utc < commence_time_utc.
     - Rejects any game that has already kicked off at capture time (REJECTED_ALREADY_STARTED_AT_CAPTURE_CLOCK).
  3. Full decision preservation: captures BET, WATCH, PASS, and VETO records for SPREAD, TOTAL,
     and MONEYLINE markets. Never filters to recommended wagers only.
  4. Honest missing-price handling: missing market prices remain null (MISSING_MARKET_PRICE);
     never fabricates -110 or default odds.
  5. Shadow isolation: writes ONLY to the configured ProspectiveValidationStore directory; never
     mutates data.json, hoops_data.json, frozen ledgers, or production selections.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
from datetime import datetime, timezone

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
VR_DIR = os.path.abspath(os.path.join(THIS_DIR, "..", "..", "validation_readiness"))

_spec = importlib.util.spec_from_file_location("prospective_capture", os.path.join(VR_DIR, "prospective_capture.py"))
_pc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_pc)

ProspectiveValidationStore = _pc.ProspectiveValidationStore
parse_tz_aware_utc = _pc.parse_tz_aware_utc
format_utc = _pc.format_utc
sha256_obj = _pc.sha256_obj


def _norm_str(v):
    return str(v or "").strip()


def _parse_int_odds(v):
    if v is None or v == "" or isinstance(v, bool):
        return None
    try:
        x = int(round(float(v)))
        return x if 100 <= abs(x) <= 25000 else None
    except (TypeError, ValueError):
        return None


def _parse_float(v):
    if v is None or v == "" or isinstance(v, bool):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _find_prop(props_board, market_type, preferred_team=None):
    if not isinstance(props_board, list):
        return None
    cands = [p for p in props_board if isinstance(p, dict) and str(p.get("market_type") or p.get("market") or "").lower() == market_type]
    if not cands:
        return None
    if preferred_team:
        pt = preferred_team.strip().upper()
        for p in cands:
            if str(p.get("team") or "").strip().upper() == pt:
                return p
            if str(p.get("player") or "").strip().upper().startswith(pt + " "):
                return p
    return cands[0]


def _extract_veto_reasons(game, vm, prop, market_type):
    reasons = []
    if market_type == "SPREAD":
        if vm.get("divergence_quarantined") or (prop and prop.get("divergence_quarantined")):
            reasons.append("divergence_quarantined")
        if vm.get("top25_spread_quarantined") or game.get("top25_spread_quarantined"):
            reasons.append("top25_spread_quarantined")
        if vm.get("w17_18_rest_guard"):
            reasons.append("w17_18_rest_guard")
        if vm.get("bowl_dog_guard"):
            reasons.append("bowl_dog_guard")
        if vm.get("ny6_cfp_guard"):
            reasons.append("ny6_cfp_guard")
        if vm.get("fight_hot_veto"):
            reasons.append("fight_hot_veto")
        if vm.get("hot_streak_veto"):
            reasons.append("hot_streak_veto")
        if vm.get("reverse_steam_veto"):
            reasons.append("reverse_steam_veto")
    elif market_type == "TOTAL":
        if vm.get("tot_divergence_quarantined") or (prop and prop.get("divergence_quarantined")):
            reasons.append("tot_divergence_quarantined")
        if vm.get("w17_18_rest_guard"):
            reasons.append("w17_18_rest_guard")
    elif market_type == "MONEYLINE":
        if prop and prop.get("divergence_quarantined"):
            reasons.append("divergence_quarantined")
        if prop is None:
            reasons.append("missing_market_price")
    return sorted(set(reasons))


def _classify_recommendation(tier_raw, veto_reasons, has_price, ev_pct):
    tier = _norm_str(tier_raw).upper() or "TOO_CLOSE"
    if not has_price:
        return "PASS", False
    if veto_reasons and tier in ("DIVERGENCE", "QUARANTINED", "VETO"):
        return "VETO", False
    if any("quarantined" in v or "veto" in v for v in veto_reasons):
        return "VETO", False
    if tier in ("SMASH", "DIAMOND", "GOLD_MINE", "APEX", "ELITE", "VALUE", "LEAN"):
        if ev_pct is not None and ev_pct >= 0.0:
            return "BET", True
        return "WATCH", False
    if tier == "DIVERGENCE":
        return "VETO", False
    if ev_pct is not None and ev_pct >= 2.0:
        return "WATCH", False
    return "PASS", False


def _extract_player_availability(game, vm, sport, gen_utc):
    optouts = game.get("portal_optout_summary") or []
    tt = game.get("team_telemetry") or {}
    h_tt, a_tt = tt.get("home") or {}, tt.get("away") or {}

    qb_change = False
    c8_active = False
    notes_parts = []
    source = None

    if sport == "NCAA":
        for line in optouts:
            s = str(line)
            notes_parts.append(s)
            if "QB1" in s and ("out/portal" in s.lower() or "out" in s.lower() or "questionable" in s.lower() or "undecided" in s.lower()):
                qb_change = True
        if vm.get("fair_home_c8") is not None or game.get("optout_baked_in") or vm.get("optout_baked_in"):
            c8_active = True
        source = "data.json::portal_optout_summary" if optouts else "data.json::team_telemetry"
        status = "PREGAME_PORTAL_OPTOUT_LOGGED" if optouts else "NO_OPTOUT_ALERTS_LOGGED"
    elif sport == "NFL":
        for side_lbl, t_obj in (("HOME", h_tt), ("AWAY", a_tt)):
            qbs = t_obj.get("qb_starter")
            dlt = _parse_float(t_obj.get("qb_replacement_delta"))
            third = bool(t_obj.get("is_third_string_qb"))
            if third or (dlt is not None and abs(dlt) > 1e-6):
                qb_change = True
            if qbs:
                notes_parts.append(f"{side_lbl}_QB={qbs}(3rd={third},delta={dlt})")
        source = "data.json::team_telemetry"
        status = "PREGAME_TELEMETRY_LOGGED"
    else:
        source = "hoops_data.json::team_telemetry"
        status = "PREGAME_TELEMETRY_LOGGED"

    return {
        "status": status,
        "source": source,
        "retrieved_utc": gen_utc,
        "notes": " | ".join(notes_parts)[:1000],
        "qb_change_flag": qb_change,
        "c8_roster_factor_active": c8_active,
    }


def build_canonical_market_payloads(game, slate_info, cohort_type="PROSPECTIVE_REAL"):
    """
    Translates ONE canonical game card from data.json or hoops_data.json into up to 3
    ProspectiveValidationStore payloads (SPREAD, TOTAL, MONEYLINE) without recomputing
    any model numbers.
    """
    gid = _norm_str(game.get("game_id"))
    sport = _norm_str(game.get("league") or ("NCAAB" if gid.startswith("NCAAB_") else ("NCAA" if gid.startswith("NCAA_") else "NFL"))).upper()
    home_team = _norm_str(game.get("home_team")).upper()
    away_team = _norm_str(game.get("away_team")).upper()
    vm = game.get("v250_model") or {}
    pb = game.get("props_board") or []

    model_ver = _norm_str((slate_info or {}).get("telemetry_version")) or "unknown_telemetry_version"
    engine_ver = _norm_str(vm.get("engine_version")) or model_ver
    calc_ver = "canonical_export_v1"
    cfg_ver = "pre_registered_protocol_v1.0.0"

    gen_utc = _norm_str(game.get("locked_at_utc") or (slate_info or {}).get("last_updated"))
    kick_utc = _norm_str(game.get("commence_time"))

    regime = _norm_str(
        vm.get("nfl_regime") or vm.get("ncaa_regime") or vm.get("postseason_regime") or game.get("postseason_regime") or "REGULAR"
    ).upper()

    fair_sp = _parse_float(vm.get("fair_home_sp"))
    fair_tot = _parse_float(vm.get("fair_tot"))
    v_sp = _parse_float(vm.get("vegas_home_sp"))
    v_tot = _parse_float(vm.get("vegas_tot"))
    sportsbook = _norm_str(game.get("odds_source")) or "canonical_feed_consensus"

    pa_prov = _extract_player_availability(game, vm, sport, gen_utc)
    input_snap = {
        "game_id": gid,
        "sport": sport,
        "commence_time": kick_utc,
        "slate_last_updated": (slate_info or {}).get("last_updated"),
        "telemetry_version": model_ver,
        "v250_model": vm,
        "props_board": pb,
        "portal_optout_summary": game.get("portal_optout_summary"),
    }

    payloads = []

    # 1. SPREAD
    sp_pick_str = _norm_str(vm.get("sp_pick"))
    if sport == "NCAAB":
        sp_pick_home = vm.get("pick_home")
        sp_side = "HOME" if sp_pick_home is True else ("AWAY" if sp_pick_home is False else ("HOME" if (v_sp is not None and fair_sp is not None and (v_sp - fair_sp) >= 0) else "AWAY"))
        sp_pick_label = f"{vm.get('pick_team', '')} {vm.get('pick_line', '')}".strip()
    else:
        if sp_pick_str.upper().startswith(home_team + " "):
            sp_side = "HOME"
        elif sp_pick_str.upper().startswith(away_team + " "):
            sp_side = "AWAY"
        elif v_sp is not None and fair_sp is not None:
            sp_side = "HOME" if (v_sp - fair_sp) >= 0.0 else "AWAY"
        else:
            sp_side = "NONE"
        sp_pick_label = sp_pick_str or f"{home_team if sp_side == 'HOME' else away_team} {v_sp}"

    sp_team = home_team if sp_side == "HOME" else (away_team if sp_side == "AWAY" else None)
    sp_prop = _find_prop(pb, "spread", preferred_team=sp_team)
    sp_side_o = _parse_int_odds(sp_prop.get("base_odds_over") if sp_prop else None)
    sp_opp_o = _parse_int_odds(sp_prop.get("base_odds_under") if sp_prop else None)
    sp_cal_p = _parse_float(vm.get("sp_win_prob"))
    sp_raw_p = _parse_float(sp_prop.get("balls_deep_win_prob") if sp_prop else None)
    sp_ev = _parse_float(vm.get("sp_ev_pct"))
    sp_tier = _norm_str(vm.get("sp_tier") or (sp_prop.get("tier_badge") if sp_prop else "") or "TOO_CLOSE").upper()
    sp_vetos = _extract_veto_reasons(game, vm, sp_prop, "SPREAD")
    sp_rec, sp_act = _classify_recommendation(sp_tier, sp_vetos, sp_side_o is not None, sp_ev)

    payloads.append(("SPREAD", {
        "cohort_type": cohort_type,
        "record_provenance_class": "CANONICAL_PROSPECTIVE",
        "game_id": gid,
        "sport": sport,
        "market_type": "SPREAD",
        "regime": regime,
        "home_team": home_team,
        "away_team": away_team,
        "model_version": model_ver,
        "engine_version": engine_ver,
        "calculation_version": calc_ver,
        "config_version": cfg_ver,
        "prediction_generated_utc": gen_utc,
        "pregame_status": "PRE_GAME",
        "commence_time_utc": kick_utc,
        "fair_spread": fair_sp,
        "fair_total": fair_tot,
        "model_probabilities": {
            "raw_win_prob": sp_raw_p,
            "calibrated_win_prob": sp_cal_p,
            "calibration_method": "canonical_engine_platt_eb",
            "platt_lambda": _parse_float(vm.get("sp_platt_lambda")),
            "pick_side": sp_side,
            "pick_label": sp_pick_label,
        },
        "market_snapshot": {
            "sportsbook": sportsbook,
            "line": v_sp,
            "side_price_american": sp_side_o,
            "opposing_price_american": sp_opp_o,
            "snapshot_timestamp_utc": gen_utc,
        },
        "decision": {
            "ev_pct": sp_ev,
            "tier": sp_tier,
            "recommendation": sp_rec,
            "veto_reasons": sp_vetos,
            "is_actionable": sp_act,
        },
        "player_availability_provenance": pa_prov,
        "input_snapshot_id": f"SNAP::{gid}::{gen_utc}",
    }, input_snap))

    # 2. TOTAL
    tot_dir = _norm_str(vm.get("tot_dir") or vm.get("tot_pick")).upper()
    if tot_dir.startswith("O"):
        tot_side = "OVER"
    elif tot_dir.startswith("U"):
        tot_side = "UNDER"
    elif fair_tot is not None and v_tot is not None:
        tot_side = "OVER" if fair_tot >= v_tot else "UNDER"
    else:
        tot_side = "NONE"
    tot_pick_label = _norm_str(vm.get("tot_pick")) or (f"{'O' if tot_side == 'OVER' else 'U'} {v_tot}" if v_tot is not None else "")
    tot_prop = _find_prop(pb, "total")
    tot_side_o = _parse_int_odds(tot_prop.get("base_odds_over") if tot_prop else None)
    tot_opp_o = _parse_int_odds(tot_prop.get("base_odds_under") if tot_prop else None)
    tot_cal_p = _parse_float(vm.get("tot_win_prob"))
    tot_raw_p = _parse_float(tot_prop.get("balls_deep_win_prob") if tot_prop else None)
    tot_ev = _parse_float(vm.get("tot_ev_pct"))
    tot_tier = _norm_str(vm.get("tot_tier") or (tot_prop.get("tier_badge") if tot_prop else "") or "TOO_CLOSE").upper()
    tot_vetos = _extract_veto_reasons(game, vm, tot_prop, "TOTAL")
    tot_rec, tot_act = _classify_recommendation(tot_tier, tot_vetos, tot_side_o is not None, tot_ev)

    payloads.append(("TOTAL", {
        "cohort_type": cohort_type,
        "record_provenance_class": "CANONICAL_PROSPECTIVE",
        "game_id": gid,
        "sport": sport,
        "market_type": "TOTAL",
        "regime": regime,
        "home_team": home_team,
        "away_team": away_team,
        "model_version": model_ver,
        "engine_version": engine_ver,
        "calculation_version": calc_ver,
        "config_version": cfg_ver,
        "prediction_generated_utc": gen_utc,
        "pregame_status": "PRE_GAME",
        "commence_time_utc": kick_utc,
        "fair_spread": fair_sp,
        "fair_total": fair_tot,
        "model_probabilities": {
            "raw_win_prob": tot_raw_p,
            "calibrated_win_prob": tot_cal_p,
            "calibration_method": "canonical_engine_platt_eb",
            "platt_lambda": _parse_float(vm.get("tot_platt_lambda")),
            "pick_side": tot_side,
            "pick_label": tot_pick_label,
        },
        "market_snapshot": {
            "sportsbook": sportsbook,
            "line": v_tot,
            "side_price_american": tot_side_o,
            "opposing_price_american": tot_opp_o,
            "snapshot_timestamp_utc": gen_utc,
        },
        "decision": {
            "ev_pct": tot_ev,
            "tier": tot_tier,
            "recommendation": tot_rec,
            "veto_reasons": tot_vetos,
            "is_actionable": tot_act,
        },
        "player_availability_provenance": pa_prov,
        "input_snapshot_id": f"SNAP::{gid}::{gen_utc}",
    }, input_snap))

    # 3. MONEYLINE (honest missing-price preservation — NEVER fabricate -110!)
    ml_home_p = _parse_float(vm.get("ml_home_prob"))
    ml_away_p = _parse_float(vm.get("ml_away_prob"))
    ml_props = [p for p in pb if isinstance(p, dict) and str(p.get("market_type") or "").lower() == "moneyline"]
    # Pick highest-EV ML prop if present, else canonical favorite side from ml_home_prob/ml_away_prob
    ml_prop = None
    if ml_props:
        ml_prop = max(ml_props, key=lambda p: _parse_float(p.get("ev_pct")) if _parse_float(p.get("ev_pct")) is not None else -999.0)
    if ml_prop is not None:
        ml_team = _norm_str(ml_prop.get("team")).upper()
        ml_side = "HOME" if ml_team == home_team else ("AWAY" if ml_team == away_team else ("AWAY" if ml_prop.get("is_away_player") else "HOME"))
        ml_side_o = _parse_int_odds(ml_prop.get("base_odds_over"))
        ml_opp_o = _parse_int_odds(ml_prop.get("base_odds_under"))
        ml_cal_p = _parse_float(ml_prop.get("model_win_prob")) or (ml_home_p if ml_side == "HOME" else ml_away_p)
        ml_raw_p = _parse_float(ml_prop.get("balls_deep_win_prob"))
        ml_ev = _parse_float(ml_prop.get("ev_pct"))
        ml_tier = _norm_str(ml_prop.get("tier_badge") or "TOO_CLOSE").upper()
        ml_pick_label = _norm_str(ml_prop.get("player")) or f"{ml_team} ML"
    else:
        if ml_home_p is not None and ml_away_p is not None:
            ml_side = "HOME" if ml_home_p >= ml_away_p else "AWAY"
            ml_cal_p = ml_home_p if ml_side == "HOME" else ml_away_p
        else:
            ml_side = "NONE"
            ml_cal_p = None
        ml_raw_p = None
        ml_side_o = None
        ml_opp_o = None
        ml_ev = None
        ml_tier = "TOO_CLOSE"
        ml_pick_label = f"{home_team if ml_side == 'HOME' else away_team} ML (UNPRICED)" if ml_side != "NONE" else "UNPRICED"

    ml_vetos = _extract_veto_reasons(game, vm, ml_prop, "MONEYLINE")
    ml_rec, ml_act = _classify_recommendation(ml_tier, ml_vetos, ml_side_o is not None, ml_ev)

    payloads.append(("MONEYLINE", {
        "cohort_type": cohort_type,
        "record_provenance_class": "CANONICAL_PROSPECTIVE",
        "game_id": gid,
        "sport": sport,
        "market_type": "MONEYLINE",
        "regime": regime,
        "home_team": home_team,
        "away_team": away_team,
        "model_version": model_ver,
        "engine_version": engine_ver,
        "calculation_version": calc_ver,
        "config_version": cfg_ver,
        "prediction_generated_utc": gen_utc,
        "pregame_status": "PRE_GAME",
        "commence_time_utc": kick_utc,
        "fair_spread": fair_sp,
        "fair_total": fair_tot,
        "model_probabilities": {
            "raw_win_prob": ml_raw_p,
            "calibrated_win_prob": ml_cal_p,
            "calibration_method": "canonical_engine_ml_logistic",
            "platt_lambda": _parse_float(vm.get("k_ml")),
            "pick_side": ml_side,
            "pick_label": ml_pick_label,
        },
        "market_snapshot": {
            "sportsbook": sportsbook if ml_side_o is not None else None,
            "line": 0.0 if ml_side_o is not None else None,
            "side_price_american": ml_side_o,
            "opposing_price_american": ml_opp_o,
            "snapshot_timestamp_utc": gen_utc if ml_side_o is not None else None,
        },
        "decision": {
            "ev_pct": ml_ev,
            "tier": ml_tier,
            "recommendation": ml_rec,
            "veto_reasons": ml_vetos,
            "is_actionable": ml_act,
        },
        "player_availability_provenance": pa_prov,
        "input_snapshot_id": f"SNAP::{gid}::{gen_utc}",
    }, input_snap))

    return payloads


def capture_slate_blob(blob, store, capture_utc_iso, source_label="canonical_feed"):
    """
    Captures all strictly pregame games from a canonical data.json or hoops_data.json blob
    into `store` (SHADOW_RESEARCH), enforcing BOTH:
      - prediction_generated_utc < commence_time_utc (enforced by ProspectiveValidationStore)
      - capture_utc < commence_time_utc (enforced here so already-started games are NEVER captured)
    """
    cap_dt = parse_tz_aware_utc(capture_utc_iso)
    slate_info = blob.get("slate_info") or {}
    games = blob.get("games") or []

    summary = {
        "source_label": source_label,
        "capture_utc": format_utc(cap_dt),
        "slate_last_updated": slate_info.get("last_updated"),
        "telemetry_version": slate_info.get("telemetry_version"),
        "games_inspected": len(games),
        "games_eligible_pregame": 0,
        "games_rejected_already_started": 0,
        "games_rejected_invalid_kickoff": 0,
        "predictions_locked_new": 0,
        "predictions_idempotent_noop": 0,
        "predictions_rejected": 0,
        "by_market": {},
        "by_recommendation": {},
        "by_price_class": {},
        "rejection_reasons": {},
    }

    for g in games:
        if not isinstance(g, dict):
            continue
        kick_raw = g.get("commence_time")
        try:
            kick_dt = parse_tz_aware_utc(kick_raw)
        except ValueError:
            summary["games_rejected_invalid_kickoff"] += 1
            summary["rejection_reasons"]["INVALID_KICKOFF_TIMESTAMP"] = summary["rejection_reasons"].get("INVALID_KICKOFF_TIMESTAMP", 0) + 1
            continue

        if cap_dt >= kick_dt:
            summary["games_rejected_already_started"] += 1
            summary["rejection_reasons"]["REJECTED_ALREADY_STARTED_AT_CAPTURE_CLOCK"] = summary["rejection_reasons"].get("REJECTED_ALREADY_STARTED_AT_CAPTURE_CLOCK", 0) + 1
            continue

        summary["games_eligible_pregame"] += 1
        mkt_payloads = build_canonical_market_payloads(g, slate_info, cohort_type=store.cohort_type)
        for mkt, pl, snap in mkt_payloads:
            res = store.capture_prediction(pl, input_snapshot=snap)
            st = res["status"]
            if st == "LOCKED_CAPTURED":
                summary["predictions_locked_new"] += 1
            elif st == "IDEMPOTENT_NOOP":
                summary["predictions_idempotent_noop"] += 1
            else:
                summary["predictions_rejected"] += 1
                summary["rejection_reasons"][st] = summary["rejection_reasons"].get(st, 0) + 1

            rec = res.get("record")
            if rec is not None:
                summary["by_market"][mkt] = summary["by_market"].get(mkt, 0) + 1
                rv = rec["decision"]["recommendation"]
                summary["by_recommendation"][rv] = summary["by_recommendation"].get(rv, 0) + 1
                pc = rec["market_snapshot"]["price_class"]
                summary["by_price_class"][pc] = summary["by_price_class"].get(pc, 0) + 1

    return summary


def main():
    ap = argparse.ArgumentParser(description="DixPix Prospective Shadow Capture Adapter (SHADOW_RESEARCH)")
    ap.add_argument("--data-json", default=None, help="Path to canonical data.json (NFL/NCAA)")
    ap.add_argument("--hoops-json", default=None, help="Path to canonical hoops_data.json (NCAAB)")
    ap.add_argument("--store-dir", required=True, help="Isolated prospective shadow store directory")
    ap.add_argument("--cohort-type", default="PROSPECTIVE_REAL", choices=["PROSPECTIVE_REAL", "SYNTHETIC_TEST"])
    ap.add_argument("--capture-utc", default=None, help="Override capture wall-clock ISO-8601 UTC (default: now)")
    ap.add_argument("--report-out", default=None, help="Optional path to write JSON capture run summary")
    args = ap.parse_args()

    cap_iso = args.capture_utc or format_utc(datetime.now(timezone.utc))
    store = ProspectiveValidationStore(args.store_dir, cohort_type=args.cohort_type)

    run_rep = {
        "adapter_version": "1.0.0",
        "execution_mode": "SHADOW_RESEARCH",
        "cohort_type": args.cohort_type,
        "capture_utc": cap_iso,
        "store_dir": os.path.abspath(args.store_dir),
        "feeds": {},
    }
    for key, fp in (("football_data_json", args.data_json), ("ncaab_hoops_data_json", args.hoops_json)):
        if fp and os.path.isfile(fp):
            with open(fp, "r", encoding="utf-8") as f:
                blob = json.load(f)
            run_rep["feeds"][key] = capture_slate_blob(blob, store, capture_utc_iso=cap_iso, source_label=os.path.basename(fp))

    if args.report_out:
        with open(args.report_out, "w", encoding="utf-8") as f:
            json.dump(run_rep, f, indent=2)
            f.write("\n")
    print(json.dumps(run_rep, indent=2))


if __name__ == "__main__":
    main()
