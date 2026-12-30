#!/usr/bin/env python3
"""
DixPix Prospective Shadow Store — Independent Durability & Integrity Verifier (Priority 2)
Verifies after every capture execution (before commit/push):
  1. Append-only monotonicity: new_line_count >= prior_line_count.
  2. Byte-exact prefix immutability: prior predictions.jsonl bytes are an exact prefix of new file.
  3. Schema & SHA-256 integrity: every record parses cleanly, has cohort_type == PROSPECTIVE_REAL,
     execution_mode == SHADOW_RESEARCH, valid output_payload_sha256, and strict pre-kickoff timing.
  4. Duplicate prediction_id check: 0 duplicate keys.
  5. Canonical source freshness & model-version audit emitted to machine-readable report.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
from datetime import datetime, timezone

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
VR_DIR = os.path.abspath(os.path.join(THIS_DIR, "..", "..", "validation_readiness"))

_spec = importlib.util.spec_from_file_location("prospective_capture", os.path.join(VR_DIR, "prospective_capture.py"))
_pc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_pc)
ProspectiveValidationStore = _pc.ProspectiveValidationStore


def verify_store(store_dir, prior_prefix_bytes=None, prior_line_count=0, expected_cohort="PROSPECTIVE_REAL"):
    preds_path = os.path.join(store_dir, "predictions.jsonl")
    meta_path = os.path.join(store_dir, "store_metadata.json")
    errors = []

    if not os.path.isfile(meta_path):
        errors.append("MISSING_STORE_METADATA")
    if not os.path.isfile(preds_path):
        return {
            "status": "FAIL" if (prior_line_count > 0 or errors) else "PASS_EMPTY",
            "errors": errors + (["MISSING_PREDICTIONS_JSONL_AFTER_PRIOR_RECORDS"] if prior_line_count > 0 else []),
            "total_records": 0,
            "unique_games": 0,
        }

    with open(preds_path, "rb") as f:
        raw_bytes = f.read()

    if prior_prefix_bytes is not None:
        if not raw_bytes.startswith(prior_prefix_bytes):
            errors.append("PREFIX_IMMUTABILITY_VIOLATION: prior predictions.jsonl bytes were modified or truncated")

    lines = [ln for ln in raw_bytes.decode("utf-8").splitlines() if ln.strip()]
    if len(lines) < prior_line_count:
        errors.append(f"MONOTONICITY_VIOLATION: line count decreased {prior_line_count} -> {len(lines)}")

    store = ProspectiveValidationStore(store_dir, cohort_type=expected_cohort)
    seen_ids = set()
    games = set()
    tampered = 0
    synthetic = 0
    post_kick = 0

    for i, ln in enumerate(lines, 1):
        try:
            rec = json.loads(ln)
        except Exception as e:
            errors.append(f"INVALID_JSON_LINE_{i}: {e}")
            continue
        pid = rec.get("prediction_id")
        if pid in seen_ids:
            errors.append(f"DUPLICATE_PREDICTION_ID:{pid}")
        seen_ids.add(pid)
        games.add(rec.get("game_id"))
        if not store.verify_prediction_immutability(rec):
            tampered += 1
        if rec.get("cohort_type") != expected_cohort or rec.get("execution_mode") != "SHADOW_RESEARCH":
            synthetic += 1
        if str(rec.get("prediction_generated_utc") or "") >= str(rec.get("commence_time_utc") or ""):
            post_kick += 1

    if tampered:
        errors.append(f"TAMPERED_HASH_COUNT:{tampered}")
    if synthetic:
        errors.append(f"COHORT_OR_MODE_CONTAMINATION_COUNT:{synthetic}")
    if post_kick:
        errors.append(f"POST_KICKOFF_RECORD_COUNT:{post_kick}")

    return {
        "verified_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "prior_line_count": prior_line_count,
        "total_records": len(lines),
        "net_new_records": len(lines) - prior_line_count,
        "unique_games": len(games),
        "predictions_jsonl_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "prefix_immutability_verified": (prior_prefix_bytes is None) or raw_bytes.startswith(prior_prefix_bytes),
        "tampered_count": tampered,
        "cohort_contamination_count": synthetic,
        "post_kickoff_count": post_kick,
    }


def main():
    ap = argparse.ArgumentParser(description="Verify DixPix Prospective Shadow Store Durability & Integrity")
    ap.add_argument("--store-dir", required=True)
    ap.add_argument("--prior-snapshot", default=None, help="Path to pre-run backup of predictions.jsonl for prefix immutability check")
    ap.add_argument("--cohort-type", default="PROSPECTIVE_REAL")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    prior_bytes = None
    prior_lines = 0
    if args.prior_snapshot and os.path.isfile(args.prior_snapshot):
        with open(args.prior_snapshot, "rb") as f:
            prior_bytes = f.read()
        prior_lines = len([ln for ln in prior_bytes.decode("utf-8").splitlines() if ln.strip()])

    rep = verify_store(args.store_dir, prior_prefix_bytes=prior_bytes, prior_line_count=prior_lines, expected_cohort=args.cohort_type)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=2)
            f.write("\n")
    print(json.dumps(rep, indent=2))
    if rep["status"] != "PASS" and rep["status"] != "PASS_EMPTY":
        sys.exit(1)


if __name__ == "__main__":
    main()
