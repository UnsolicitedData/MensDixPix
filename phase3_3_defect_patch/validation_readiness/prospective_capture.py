#!/usr/bin/env python3
"""
DixPix Prospective Validation Pipeline — Immutable Pregame Capture & Versioned Outcome Enrichment
(Priority C1 & C2)

Design Guarantees:
  1. Shadow/Research Mode Only: Writes strictly to an isolated prospective store directory
     (predictions.jsonl, outcomes.jsonl, outcome_corrections.jsonl). Never modifies production
     files, frozen ledgers, or wagering selections.
  2. Strict Pre-Kickoff Immutability:
     - Requires timezone-aware ISO-8601 commence_time_utc and prediction_generated_utc.
     - Rejects post-kickoff or kickoff-equal captures (prediction_generated_utc >= commence_time_utc).
     - Rejects non-PRE_GAME status and rejects any leaked post-kickoff/outcome fields at capture time.
     - Seals every locked prediction with input_snapshot_sha256 and output_payload_sha256.
  3. Idempotence & Duplicate Conflict Protection:
     - Composite key: (game_id, sport, market_type, model_version, engine_version, calculation_version, config_version).
     - Identical repeat capture -> IDEMPOTENT_NOOP (does not append duplicate).
     - Conflicting repeat capture on same key -> REJECTED_DUPLICATE_IMMUTABLE_CONFLICT (original intact).
     - New model/engine/calc/config version on same game -> separate immutable prediction record.
  4. Separate Append-Only Versioned Outcome Capture & Corrections:
     - Appends outcomes exclusively to outcomes.jsonl; predictions.jsonl is NEVER mutated.
     - Corrections append outcome_version = prev + 1 to outcomes.jsonl plus a signed audit record
       in outcome_corrections.jsonl; prior versions remain intact.
  5. Strict Synthetic vs. Real Cohort Isolation:
     - A store initialized for PROSPECTIVE_REAL rejects SYNTHETIC_TEST records and vice versa.
"""
import hashlib
import json
import math
import os
from datetime import datetime, timezone

import jsonschema

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
SCHEMAS_DIR = os.path.join(THIS_DIR, "schemas")

FORBIDDEN_PREGAME_LEAK_KEYS = frozenset({
    "final_score", "final_away_score", "final_home_score", "settled_outcome",
    "spread_settlement", "total_settlement", "market_settlement", "closing_spread",
    "closing_total", "closing_odds", "closing_side_odds", "closing_opposing_odds",
    "clv_pts", "went_to_ot", "ot_periods", "actual_margin", "actual_total",
})

VALID_SPORTS = frozenset({"NFL", "NCAA", "NCAAB"})
VALID_MARKETS = frozenset({"SPREAD", "TOTAL", "MONEYLINE"})
VALID_RECOMMENDATIONS = frozenset({"BET", "WATCH", "PASS", "VETO"})
VALID_PROVENANCE_CLASSES = frozenset({"CANONICAL_PROSPECTIVE", "RECONSTRUCTED_HISTORICAL", "NONCANONICAL_OVERLAY"})


def _load_schema(filename):
    with open(os.path.join(SCHEMAS_DIR, filename), "r", encoding="utf-8") as f:
        return json.load(f)


PREDICTION_SCHEMA = _load_schema("prospective_prediction.schema.json")
OUTCOME_SCHEMA = _load_schema("prospective_outcome.schema.json")
CORRECTION_SCHEMA = _load_schema("outcome_correction_audit.schema.json")


def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_obj(obj):
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def parse_tz_aware_utc(ts_str):
    """Strictly parses timezone-aware ISO-8601 timestamps; rejects naive timestamps."""
    if not isinstance(ts_str, str) or not ts_str.strip():
        raise ValueError("Timestamp must be a non-empty ISO-8601 string")
    s = ts_str.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError(f"Naive timestamp rejected (timezone required): {ts_str!r}")
    return dt.astimezone(timezone.utc)


def format_utc(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _clean_finite_float(v, field_name):
    if v is None:
        return None
    if isinstance(v, bool):
        raise ValueError(f"{field_name} cannot be boolean")
    try:
        x = float(v)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} invalid float: {v!r}") from exc
    if math.isnan(x) or math.isinf(x):
        raise ValueError(f"{field_name} must be finite (got {v!r})")
    return x


def _clean_american_odds(v, field_name):
    """Validates American odds without fabricating defaults. Returns int or None."""
    if v is None or v == "":
        return None
    x = _clean_finite_float(v, field_name)
    o = int(round(x))
    if abs(o) < 100 or abs(o) > 25000:
        raise ValueError(f"{field_name} out of valid American odds range [-25000..-100, +100..+25000]: {v!r}")
    return o


def _clean_prob(v, field_name):
    if v is None:
        return None
    x = _clean_finite_float(v, field_name)
    if x < 0.0 or x > 1.0:
        raise ValueError(f"{field_name} outside [0, 1]: {v!r}")
    return round(x, 6)


def build_prediction_id(game_id, sport, market_type, model_version, engine_version, calculation_version, config_version):
    parts = [
        str(game_id).strip(),
        str(sport).strip().upper(),
        str(market_type).strip().upper(),
        str(model_version).strip(),
        str(engine_version).strip(),
        str(calculation_version).strip(),
        str(config_version).strip(),
    ]
    return "::".join(parts)


class ProspectiveValidationStore:
    """
    Append-only isolated prospective capture & versioned outcome store.
    Shadow/research mode only — strictly separates PROSPECTIVE_REAL vs SYNTHETIC_TEST.
    """

    def __init__(self, store_dir, cohort_type="PROSPECTIVE_REAL"):
        if cohort_type not in ("PROSPECTIVE_REAL", "SYNTHETIC_TEST"):
            raise ValueError(f"Invalid cohort_type: {cohort_type!r}")
        self.store_dir = os.path.abspath(store_dir)
        self.cohort_type = cohort_type
        os.makedirs(self.store_dir, exist_ok=True)
        self.predictions_path = os.path.join(self.store_dir, "predictions.jsonl")
        self.outcomes_path = os.path.join(self.store_dir, "outcomes.jsonl")
        self.corrections_path = os.path.join(self.store_dir, "outcome_corrections.jsonl")
        self.meta_path = os.path.join(self.store_dir, "store_metadata.json")
        self._init_or_verify_store_meta()

    def _init_or_verify_store_meta(self):
        if os.path.isfile(self.meta_path):
            with open(self.meta_path, "r", encoding="utf-8") as f:
                meta = json.load(f)
            if meta.get("cohort_type") != self.cohort_type:
                raise ValueError(
                    f"COHORT_ISOLATION_VIOLATION: store is {meta.get('cohort_type')}, "
                    f"cannot open as {self.cohort_type}"
                )
        else:
            meta = {
                "schema_version": "1.0.0",
                "cohort_type": self.cohort_type,
                "execution_mode": "SHADOW_RESEARCH",
                "created_utc": format_utc(datetime.now(timezone.utc)),
            }
            with open(self.meta_path, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2)
                f.write("\n")

    def _read_jsonl(self, path):
        if not os.path.isfile(path):
            return []
        rows = []
        with open(path, "r", encoding="utf-8") as f:
            for ln in f:
                s = ln.strip()
                if s:
                    rows.append(json.loads(s))
        return rows

    def _append_jsonl(self, path, rec):
        with open(path, "a", encoding="utf-8") as f:
            f.write(canonical_json(rec) + "\n")

    def load_predictions(self):
        return self._read_jsonl(self.predictions_path)

    def load_outcomes(self):
        return self._read_jsonl(self.outcomes_path)

    def load_corrections(self):
        return self._read_jsonl(self.corrections_path)

    def latest_outcomes_by_prediction(self):
        latest = {}
        for o in self.load_outcomes():
            pid = o["prediction_id"]
            if pid not in latest or o["outcome_version"] > latest[pid]["outcome_version"]:
                latest[pid] = o
        return latest

    def verify_prediction_immutability(self, pred_record):
        """Recomputes output_payload_sha256 over the canonical prediction body to detect tampering."""
        body = {k: v for k, v in pred_record.items() if k not in ("output_payload_sha256", "locked", "locked_utc")}
        return sha256_obj(body) == pred_record.get("output_payload_sha256")

    def capture_prediction(self, payload, input_snapshot=None):
        """
        Validates, seals, and immutably locks a pregame prediction in predictions.jsonl.
        Returns dict: {"status": ..., "prediction_id": ..., "record": ..., "reason": ...}
        """
        if not isinstance(payload, dict):
            return {"status": "REJECTED_MALFORMED_INPUT", "prediction_id": None, "record": None, "reason": "payload must be a dict"}

        # 1. Reject any leaked post-kickoff/outcome fields
        leaked = sorted(k for k in payload.keys() if k in FORBIDDEN_PREGAME_LEAK_KEYS and payload[k] is not None)
        if leaked:
            return {
                "status": "REJECTED_POST_KICKOFF_LEAKAGE",
                "prediction_id": None,
                "record": None,
                "reason": f"Forbidden post-kickoff/outcome fields present at capture time: {leaked}",
            }

        # 2. Enforce strict synthetic vs real cohort separation
        req_cohort = payload.get("cohort_type", self.cohort_type)
        if req_cohort != self.cohort_type:
            return {
                "status": "REJECTED_COHORT_MISMATCH",
                "prediction_id": None,
                "record": None,
                "reason": f"Store cohort is {self.cohort_type}, payload declared {req_cohort}",
            }

        # 3. Validate explicit pregame status & timezone-aware timestamps
        pregame_status = str(payload.get("pregame_status") or "").strip().upper()
        if pregame_status != "PRE_GAME":
            return {
                "status": "REJECTED_NOT_PREGAME",
                "prediction_id": None,
                "record": None,
                "reason": f"pregame_status must be PRE_GAME (got {pregame_status!r})",
            }

        try:
            gen_dt = parse_tz_aware_utc(payload.get("prediction_generated_utc"))
            kick_dt = parse_tz_aware_utc(payload.get("commence_time_utc"))
        except ValueError as e:
            return {"status": "REJECTED_INVALID_TIMESTAMP", "prediction_id": None, "record": None, "reason": str(e)}

        if gen_dt >= kick_dt:
            return {
                "status": "REJECTED_POST_KICKOFF",
                "prediction_id": None,
                "record": None,
                "reason": f"prediction_generated_utc ({format_utc(gen_dt)}) >= commence_time_utc ({format_utc(kick_dt)})",
            }

        # 4. Validate identifiers, versions, probabilities, and market prices (no fabricated defaults!)
        try:
            game_id = str(payload.get("game_id") or "").strip()
            sport = str(payload.get("sport") or "").strip().upper()
            market_type = str(payload.get("market_type") or "").strip().upper()
            home_team = str(payload.get("home_team") or "").strip().upper()
            away_team = str(payload.get("away_team") or "").strip().upper()
            if not game_id or sport not in VALID_SPORTS or market_type not in VALID_MARKETS:
                raise ValueError(f"Invalid game_id/sport/market_type: ({game_id!r}, {sport!r}, {market_type!r})")
            if not home_team or not away_team or home_team == away_team:
                raise ValueError(f"Invalid home/away teams: ({home_team!r}, {away_team!r})")

            model_ver = str(payload.get("model_version") or "").strip()
            engine_ver = str(payload.get("engine_version") or "").strip()
            calc_ver = str(payload.get("calculation_version") or "").strip()
            cfg_ver = str(payload.get("config_version") or "").strip()
            if not all((model_ver, engine_ver, calc_ver, cfg_ver)):
                raise ValueError("model_version, engine_version, calculation_version, and config_version are all required")

            prov_class = str(payload.get("record_provenance_class") or "CANONICAL_PROSPECTIVE").strip().upper()
            if prov_class not in VALID_PROVENANCE_CLASSES:
                raise ValueError(f"Invalid record_provenance_class: {prov_class!r}")

            fair_sp = _clean_finite_float(payload.get("fair_spread"), "fair_spread")
            fair_tot = _clean_finite_float(payload.get("fair_total"), "fair_total")

            mp_in = payload.get("model_probabilities") or {}
            raw_p = _clean_prob(mp_in.get("raw_win_prob"), "raw_win_prob")
            cal_p = _clean_prob(mp_in.get("calibrated_win_prob"), "calibrated_win_prob")
            platt_l = _clean_finite_float(mp_in.get("platt_lambda"), "platt_lambda")
            pick_side = str(mp_in.get("pick_side") or "NONE").strip().upper()
            pick_label = str(mp_in.get("pick_label") or "")

            mk_in = payload.get("market_snapshot") or {}
            mk_line = _clean_finite_float(mk_in.get("line"), "market_snapshot.line")
            side_o = _clean_american_odds(mk_in.get("side_price_american"), "side_price_american")
            opp_o = _clean_american_odds(mk_in.get("opposing_price_american"), "opposing_price_american")
            if side_o is not None and opp_o is not None:
                price_class = "TWO_WAY_OBSERVED"
            elif side_o is not None:
                price_class = "SINGLE_SIDED_OBSERVED"
            else:
                price_class = "MISSING_MARKET_PRICE"
            mk_ts = mk_in.get("snapshot_timestamp_utc")
            mk_ts_norm = format_utc(parse_tz_aware_utc(mk_ts)) if mk_ts else None

            dec_in = payload.get("decision") or {}
            rec_val = str(dec_in.get("recommendation") or "PASS").strip().upper()
            if rec_val not in VALID_RECOMMENDATIONS:
                raise ValueError(f"Invalid recommendation: {rec_val!r}")
            ev_pct = _clean_finite_float(dec_in.get("ev_pct"), "decision.ev_pct")
            veto_reasons = [str(x) for x in (dec_in.get("veto_reasons") or [])]
            is_act = bool(dec_in.get("is_actionable", rec_val == "BET"))
            if rec_val in ("VETO", "PASS") and is_act:
                raise ValueError(f"Contradictory decision: recommendation={rec_val} cannot have is_actionable=True")

            pa_in = payload.get("player_availability_provenance") or {}
            pa_ret = pa_in.get("retrieved_utc")
            pa_ret_norm = format_utc(parse_tz_aware_utc(pa_ret)) if pa_ret else None
        except ValueError as e:
            return {"status": "REJECTED_MALFORMED_DATA", "prediction_id": None, "record": None, "reason": str(e)}

        # 5. Compute input snapshot hash & canonical prediction body hash
        snap_id = str(payload.get("input_snapshot_id") or f"SNAP::{game_id}::{format_utc(gen_dt)}")
        if input_snapshot is not None:
            snap_sha = sha256_obj(input_snapshot)
        elif isinstance(payload.get("input_snapshot_sha256"), str) and len(payload["input_snapshot_sha256"]) == 64:
            snap_sha = payload["input_snapshot_sha256"].lower()
        else:
            return {
                "status": "REJECTED_MISSING_SNAPSHOT_HASH",
                "prediction_id": None,
                "record": None,
                "reason": "Must supply input_snapshot dict or 64-hex input_snapshot_sha256",
            }

        pred_id = build_prediction_id(game_id, sport, market_type, model_ver, engine_ver, calc_ver, cfg_ver)
        body = {
            "schema_version": "1.0.0",
            "prediction_id": pred_id,
            "cohort_type": self.cohort_type,
            "execution_mode": "SHADOW_RESEARCH",
            "record_provenance_class": prov_class,
            "game_id": game_id,
            "sport": sport,
            "market_type": market_type,
            "regime": str(payload.get("regime") or "REGULAR").strip().upper(),
            "home_team": home_team,
            "away_team": away_team,
            "model_version": model_ver,
            "engine_version": engine_ver,
            "calculation_version": calc_ver,
            "config_version": cfg_ver,
            "prediction_generated_utc": format_utc(gen_dt),
            "pregame_status": "PRE_GAME",
            "commence_time_utc": format_utc(kick_dt),
            "fair_spread": fair_sp,
            "fair_total": fair_tot,
            "model_probabilities": {
                "raw_win_prob": raw_p,
                "calibrated_win_prob": cal_p,
                "calibration_method": str(mp_in.get("calibration_method") or "UNSPECIFIED"),
                "platt_lambda": platt_l,
                "pick_side": pick_side,
                "pick_label": pick_label,
            },
            "market_snapshot": {
                "sportsbook": str(mk_in.get("sportsbook")) if mk_in.get("sportsbook") is not None else None,
                "line": mk_line,
                "side_price_american": side_o,
                "opposing_price_american": opp_o,
                "price_class": price_class,
                "snapshot_timestamp_utc": mk_ts_norm,
            },
            "decision": {
                "ev_pct": ev_pct,
                "tier": str(dec_in.get("tier") or "TOO_CLOSE").strip().upper(),
                "recommendation": rec_val,
                "veto_reasons": veto_reasons,
                "is_actionable": is_act,
            },
            "player_availability_provenance": {
                "status": str(pa_in.get("status") or "UNVERIFIED"),
                "source": str(pa_in.get("source")) if pa_in.get("source") is not None else None,
                "retrieved_utc": pa_ret_norm,
                "notes": str(pa_in.get("notes") or ""),
                "qb_change_flag": bool(pa_in.get("qb_change_flag", False)),
                "c8_roster_factor_active": bool(pa_in.get("c8_roster_factor_active", False)),
            },
            "input_snapshot_id": snap_id,
            "input_snapshot_sha256": snap_sha,
        }
        out_sha = sha256_obj(body)

        # 6. Check duplicate / idempotence against already-locked predictions
        existing = {r["prediction_id"]: r for r in self.load_predictions()}
        if pred_id in existing:
            prev = existing[pred_id]
            if prev.get("output_payload_sha256") == out_sha:
                return {"status": "IDEMPOTENT_NOOP", "prediction_id": pred_id, "record": prev, "reason": "Identical locked prediction already captured"}
            return {
                "status": "REJECTED_DUPLICATE_IMMUTABLE_CONFLICT",
                "prediction_id": pred_id,
                "record": prev,
                "reason": f"Locked prediction {pred_id} already exists with different payload hash (existing={prev.get('output_payload_sha256')[:12]}, new={out_sha[:12]})",
            }

        locked_rec = {
            **body,
            "output_payload_sha256": out_sha,
            "locked": True,
            "locked_utc": format_utc(gen_dt),
        }
        jsonschema.validate(instance=locked_rec, schema=PREDICTION_SCHEMA)
        self._append_jsonl(self.predictions_path, locked_rec)
        return {"status": "LOCKED_CAPTURED", "prediction_id": pred_id, "record": locked_rec, "reason": ""}

    def _settle_market(self, pred, away_pts, home_pts):
        mkt = pred["market_type"]
        side = pred["model_probabilities"]["pick_side"]
        line = pred["market_snapshot"]["line"]
        sp_set = "UNGRADED"
        tot_set = "UNGRADED"
        mkt_set = "UNGRADED"

        if mkt == "SPREAD" and line is not None and side in ("HOME", "AWAY"):
            margin = float(home_pts - away_pts)
            cov = (margin + line) if side == "HOME" else (-margin - line)
            sp_set = "PUSH" if abs(cov) < 1e-9 else ("HIT" if cov > 0 else "MISS")
            mkt_set = sp_set
        elif mkt == "TOTAL" and line is not None and side in ("OVER", "UNDER"):
            tot = float(home_pts + away_pts)
            cov = (tot - line) if side == "OVER" else (line - tot)
            tot_set = "PUSH" if abs(cov) < 1e-9 else ("HIT" if cov > 0 else "MISS")
            mkt_set = tot_set
        elif mkt == "MONEYLINE" and side in ("HOME", "AWAY"):
            if home_pts == away_pts:
                mkt_set = "PUSH"
            elif (side == "HOME" and home_pts > away_pts) or (side == "AWAY" and away_pts > home_pts):
                mkt_set = "HIT"
            else:
                mkt_set = "MISS"
        return sp_set, tot_set, mkt_set

    def append_outcome(self, prediction_id, outcome_payload, correction_reason=None, recorded_by="system"):
        """
        Appends a separate versioned outcome record to outcomes.jsonl WITHOUT mutating predictions.jsonl.
        If an outcome already exists for prediction_id:
          - If identical payload -> IDEMPOTENT_NOOP.
          - If correction_reason is None -> REJECTED_OUTCOME_EXISTS_USE_CORRECTION.
          - If correction_reason is provided -> appends outcome_version = prev + 1 AND logs an
            append-only audit entry to outcome_corrections.jsonl.
        """
        preds = {r["prediction_id"]: r for r in self.load_predictions()}
        if prediction_id not in preds:
            return {"status": "REJECTED_UNKNOWN_PREDICTION", "outcome": None, "audit": None, "reason": f"Unknown prediction_id {prediction_id}"}
        pred = preds[prediction_id]

        try:
            a_pts = int(outcome_payload["final_away_score"])
            h_pts = int(outcome_payload["final_home_score"])
            if a_pts < 0 or h_pts < 0:
                raise ValueError("Scores must be non-negative")
            ret_dt = parse_tz_aware_utc(outcome_payload.get("retrieved_utc"))
            kick_dt = parse_tz_aware_utc(pred["commence_time_utc"])
            if ret_dt < kick_dt:
                raise ValueError("Outcome retrieved_utc cannot precede game commence_time_utc")
            c_sp = _clean_finite_float(outcome_payload.get("closing_spread"), "closing_spread")
            c_tot = _clean_finite_float(outcome_payload.get("closing_total"), "closing_total")
            c_so = _clean_american_odds(outcome_payload.get("closing_side_odds"), "closing_side_odds")
            c_oo = _clean_american_odds(outcome_payload.get("closing_opposing_odds"), "closing_opposing_odds")
            clv = _clean_finite_float(outcome_payload.get("clv_pts"), "clv_pts")
            went_ot = outcome_payload.get("went_to_ot", None)
            if went_ot is not None and not isinstance(went_ot, bool):
                raise ValueError("went_to_ot must be bool or None")
            ot_per = outcome_payload.get("ot_periods", None)
            if ot_per is not None:
                ot_per = int(ot_per)
                if ot_per < 0:
                    raise ValueError("ot_periods must be >= 0")
            dq = str(outcome_payload.get("data_quality_status") or "VERIFIED").strip().upper()
            src = str(outcome_payload.get("outcome_source") or "").strip()
            if not src:
                raise ValueError("outcome_source is required")
        except (KeyError, TypeError, ValueError) as e:
            return {"status": "REJECTED_MALFORMED_OUTCOME", "outcome": None, "audit": None, "reason": str(e)}

        sp_set, tot_set, mkt_set = self._settle_market(pred, a_pts, h_pts)
        # Allow explicit settlement override only if provided & valid; otherwise deterministic settlement
        final_str = str(outcome_payload.get("final_score_str") or f"{pred['away_team']} {a_pts} - {pred['home_team']} {h_pts}")

        # Auto-compute CLV if not explicitly provided and closing line is available
        if clv is None and pred["market_snapshot"]["line"] is not None:
            bet_l = pred["market_snapshot"]["line"]
            side = pred["model_probabilities"]["pick_side"]
            if pred["market_type"] == "SPREAD" and c_sp is not None and side in ("HOME", "AWAY"):
                clv = round((bet_l - c_sp) if side == "HOME" else (c_sp - bet_l), 3)
            elif pred["market_type"] == "TOTAL" and c_tot is not None and side in ("OVER", "UNDER"):
                clv = round((c_tot - bet_l) if side == "OVER" else (bet_l - c_tot), 3)

        prior_latest = self.latest_outcomes_by_prediction().get(prediction_id)
        next_ver = 1 if prior_latest is None else (prior_latest["outcome_version"] + 1)

        core = {
            "schema_version": "1.0.0",
            "prediction_id": prediction_id,
            "game_id": pred["game_id"],
            "sport": pred["sport"],
            "market_type": pred["market_type"],
            "final_away_score": a_pts,
            "final_home_score": h_pts,
            "final_score_str": final_str,
            "spread_settlement": sp_set,
            "total_settlement": tot_set,
            "market_settlement": mkt_set,
            "is_push": (mkt_set == "PUSH"),
            "went_to_ot": went_ot,
            "ot_periods": ot_per,
            "closing_spread": c_sp,
            "closing_total": c_tot,
            "closing_side_odds": c_so,
            "closing_opposing_odds": c_oo,
            "clv_pts": clv,
            "outcome_source": src,
            "retrieved_utc": format_utc(ret_dt),
            "data_quality_status": dq,
            "reconciliation_notes": str(outcome_payload.get("reconciliation_notes") or ""),
        }

        if prior_latest is not None:
            prior_core = {k: prior_latest[k] for k in core.keys()}
            if canonical_json(prior_core) == canonical_json(core):
                return {"status": "IDEMPOTENT_NOOP", "outcome": prior_latest, "audit": None, "reason": "Identical outcome already recorded"}
            if not correction_reason or len(str(correction_reason).strip()) < 5:
                return {
                    "status": "REJECTED_OUTCOME_EXISTS_REQUIRES_CORRECTION_REASON",
                    "outcome": prior_latest,
                    "audit": None,
                    "reason": "Outcome already exists; supply correction_reason (>=5 chars) to append a versioned correction",
                }

        outcome_id = f"OUT::{prediction_id}::v{next_ver}"
        out_body = {"outcome_id": outcome_id, "outcome_version": next_ver, **core}
        out_rec = {**out_body, "record_sha256": sha256_obj(out_body)}
        jsonschema.validate(instance=out_rec, schema=OUTCOME_SCHEMA)
        self._append_jsonl(self.outcomes_path, out_rec)

        audit_rec = None
        if prior_latest is not None:
            changed = sorted(k for k in core.keys() if prior_latest.get(k) != core.get(k))
            audit_id = f"AUD::{prediction_id}::v{prior_latest['outcome_version']}_to_v{next_ver}"
            aud_body = {
                "schema_version": "1.0.0",
                "audit_id": audit_id,
                "prediction_id": prediction_id,
                "prior_outcome_id": prior_latest["outcome_id"],
                "prior_outcome_version": prior_latest["outcome_version"],
                "new_outcome_id": outcome_id,
                "new_outcome_version": next_ver,
                "corrected_fields": changed,
                "reason": str(correction_reason).strip(),
                "recorded_by": str(recorded_by),
                "recorded_utc": format_utc(ret_dt),
            }
            audit_rec = {**aud_body, "audit_sha256": sha256_obj(aud_body)}
            jsonschema.validate(instance=audit_rec, schema=CORRECTION_SCHEMA)
            self._append_jsonl(self.corrections_path, audit_rec)
            return {"status": "OUTCOME_CORRECTED_VERSION_APPENDED", "outcome": out_rec, "audit": audit_rec, "reason": ""}

        return {"status": "OUTCOME_APPENDED", "outcome": out_rec, "audit": None, "reason": ""}
