#!/usr/bin/env python3
"""
DIXPIX MEN'S COLLEGE BASKETBALL (NCAAB) — ISOLATED LIVE SCRAPER & AUTO-GRADER (v336.5)
100% Isolated from Football (NEVER reads or writes data.json, scraper.py, or v250_core_engine.py).
Target Feed: ./hoops_data.json  |  Consumed by: js/app_controller.js (v268.7 HoopsState) & js/math_engine.js (v336.0)

Pipeline:
  1. Pulls live & recent Men's CBB events + opening/closing odds (`timestamped_odds` & `odd.closing`)
     from theScore (`api.thescore.com/ncaab/events`) concurrently with ESPN MBB Scoreboard & Ridge Core.
  2. 3-Tier Live Odds Chain:
       - Tier 1: The Odds API (`basketball_ncaab`, Key #1 -> Key #2 failover) enriched with theScore
                 Open -> Current Steam & missing-market backfill (totals/MLs/mid-majors).
       - Tier 2 (#1 $0 Backup): theScore (`THESCORE_FREE`) full D-I board with open/current odds.
       - Tier 3 (#2 $0 Backup): ESPN Free Odds (`ESPN_FREE`).
  3. Unordered ESPN MBB Scoreboard sync across [today - 4d .. today + 3d] (groups=50&limit=400) for
     exact neutral-site/venue metadata, automatic Postseason Regime detection (`REGULAR` / `CONF_TOURNEY` /
     `MARCH_MADNESS`), and score grading with automatic score-swap on flipped neutral matchups.
  4. Runs ncaab_core_engine.py (v336.0: Clean D-I Flat-Decay Ridge C3, T1 Asymmetric Tempo, PBP Clutch FT
     & Pressure/Zone splits, Block 3 Convergence, Dome Sightline Under & Auto Postseason Guards).
  5. Enforces PRE-TIP LOCK FIREWALL + theScore Closing Line Value (CLV) & Missed-Window Receipt Backfill,
     locks Flagship 5-Pack & Porky's Fades, auto-grades finals into all 7 Ledger Vaults, and writes
     ./hoops_data.json atomically.
"""

import argparse
import json
import math
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import requests

import ncaab_core_engine as ncaab

HOOPS_DATA_FILE = "hoops_data.json"
ROSTER_OVERRIDES_FILE = "hoops_roster_overrides.json"
POLL_INTERVAL_SECONDS = 14400  # 4 hours in --daemon mode

ODDS_API_KEYS = [
    ("KEY_1", os.environ.get("DIXPIX_ODDS_API_KEY", "").strip()),
    ("KEY_2", os.environ.get("DIXPIX_ODDS_API_KEY_2", "").strip()),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixHoopsScraper/336.5",
    "Accept": "application/json",
}

THESCORE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

BLUE_BALLS_MARGIN = 3.0
SMASH_EV_CUTOFF = 10.0
PASS_EV_CUTOFF = -19.0
ML_DOG_SMASH_FLOOR = 0.587
BLOWOUT_SMASH_CAP = 22.5

# Comprehensive fallback/legacy code aliases -> canonical ESPN MBB abbreviations
HOOPS_SCRAPER_CODE_ALIASES = {
    "ILLS": "ILST", "MURS": "MUR", "COPS": "COPP", "MTS": "MSM", "MTST": "MSM",
    "GRAS": "GRAM", "NICS": "NICH", "JACS": "JKST", "CLES": "CLE", "ORES": "ORST",
    "BCU": "COOK", "BETH": "COOK", "IDST": "IDST", "UCD": "UCD", "LOYC": "LUC",
    "L-IL": "LUC", "LIL": "LUC", "LOY": "LUC", "LOYOLA": "LUC", "L-MD": "LOY",
    "UALR": "LR", "NCO": "UNCO", "COC": "COFC", "CHAR": "COFC", "COFC": "COFC",
    "HCU": "HCU", "HC": "HC", "TAMU": "TAMU", "TA&M": "TAMU",
    "MAN": "MAN", "WAG": "WAG", "MTSU": "MTSU", "UAB": "UAB", "GB": "GB",
    "UND": "UND", "NCAT": "NCAT", "HOW": "HOW", "IOWA": "IOWA", "OU": "OU",
    "DUKE": "DUKE", "NEB": "NEB", "LIB": "LIB", "CLT": "CLT", "UIC": "UIC",
    "FAU": "FAU", "CSU": "CSU", "NEV": "NEV", "CONN": "UCONN", "STJ": "SJU",
    "WISC": "WIS", "MIZ": "MIZZ", "SC": "SCAR", "KU": "KAN", "OKLA": "OU",
    "BAMA": "ALA", "SFLA": "USF", "SMISS": "USM", "LATECH": "LT", "BOIS": "BSU",
    "M-OH": "MIOH", "UL": "ULL", "UMASS": "MASS", "NCSU": "NCST",
    "SAMH": "SHSU", "SHST": "SHSU", "SEMO": "SEMO", "SELA": "SELA",
    "NWST": "NWST", "MVSU": "MVSU", "PVAM": "PV", "TXSO": "TXSO",
    "ALST": "ALST", "ALCN": "ALCN", "AAMU": "AAMU", "UAPB": "UAPB",
    "FAMU": "FAMU", "MDES": "UMES", "DSU": "DSU", "MSU": "MSU", "MORG": "MORG",
    "SCST": "SCST", "NORF": "NORF", "NORS": "NORF", "NCCU": "NCCU",
    "CHSO": "CHSO", "WEBB": "GWEB", "PRES": "PRES", "UPST": "UPST",
    "UNCA": "UNCA", "UNCG": "UNCG", "UNCW": "UNCW", "WCU": "WCU",
    "ETSU": "ETSU", "VMI": "VMI", "CIT": "CIT", "WOF": "WOF", "FUR": "FUR",
    "SAM": "SAM", "MER": "MER", "UTC": "UTC", "CHATT": "UTC",
    "NIU": "NIU", "SIU": "SIU", "EIU": "EIU", "WIU": "WIU", "SIUE": "SIUE",
    "NKU": "NKU", "EKU": "EKU", "WKU": "WKU", "EMU": "EMU", "WMU": "WMU", "CMU": "CMU",
    "EWU": "EWU", "NAU": "NAU", "SUU": "SUU", "UVU": "UVU", "GCU": "GCU",
    "NMSU": "NMSU", "UNM": "UNM", "SJSU": "SJSU", "SDSU": "SDSU", "FRES": "FRES",
    "UNLV": "UNLV", "USU": "USU", "WYO": "WYO", "AFA": "AFA", "HAW": "HAW",
    "UCSB": "UCSB", "UCSD": "UCSD", "UCI": "UCI", "UCR": "UCR", "LBSU": "LBSU",
    "CSUN": "CSUN", "CSUF": "CSUF", "CSUB": "CSUB", "CP": "CP", "SAC": "SAC",
    "PORT": "PORT", "PRST": "PRST", "GONZ": "GONZ", "SMC": "SMC", "SCU": "SCU",
    "LMU": "LMU", "PEP": "PEP", "USD": "USD", "USF": "USF", "PAC": "PAC",
    "WSU": "WSU", "ORST": "ORST", "CAL": "CAL", "STAN": "STAN", "UCLA": "UCLA",
    "USC": "USC", "ARIZ": "ARIZ", "ASU": "ASU", "COLO": "COLO", "UTAH": "UTAH",
    "BYU": "BYU", "TCU": "TCU", "TTU": "TTU", "BAY": "BAY", "HOU": "HOU",
    "UCF": "UCF", "CIN": "CIN", "WVU": "WVU", "ISU": "ISU", "KSU": "KSU",
    "OKST": "OKST", "TEX": "TEX", "ARK": "ARK", "LSU": "LSU", "MISS": "MISS",
    "MSST": "MSST", "AUB": "AUB", "UGA": "UGA", "FLA": "FLA", "TENN": "TENN",
    "VAN": "VAN", "UK": "UK", "UNC": "UNC", "WAKE": "WAKE", "CLEM": "CLEM",
    "GT": "GT", "FSU": "FSU", "MIA": "MIA", "VT": "VT", "UVA": "UVA",
    "PITT": "PITT", "SYR": "SYR", "BC": "BC", "ND": "ND", "SMU": "SMU",
}

_SCRAPER_SAINT_NEXT = {
    "john", "johns", "joseph", "josephs", "mary", "marys", "louis", "bonaventure",
    "peter", "peters", "thomas", "francis", "stephen", "charles", "elizabeth",
    "clair", "cloud", "edward", "leo", "rose", "xavier", "martin", "anselm",
}

_STOP_NAME_TOKENS = {"university", "college", "of", "the", "at", "and", "&"}


def canon_hoops_code(raw):
    c = str(raw or "").strip().upper()
    if not c:
        return ""
    c = HOOPS_SCRAPER_CODE_ALIASES.get(c, c)
    mapped = ncaab.map_hoops_code(c)
    return HOOPS_SCRAPER_CODE_ALIASES.get(mapped, mapped)


_PAREN_DISAMBIG_MAP = {
    "chi": "chicago", "il": "chicago", "ill": "chicago",
    "md": "maryland", "oh": "ohio", "fl": "florida", "fla": "florida",
    "pa": "pennsylvania", "ca": "california", "ny": "new york",
    "nc": "north carolina", "mn": "minnesota", "la": "louisiana",
    "tx": "texas", "va": "virginia", "in": "indiana", "ma": "massachusetts",
    "nj": "new jersey", "ct": "connecticut", "ga": "georgia", "sc": "south carolina",
}


def canon_hoops_name(name):
    """Self-contained canonical team-name normalizer with parenthetical disambiguator expansion."""
    if not name:
        return ""
    s = str(name).lower()
    s = s.replace("é", "e").replace("á", "a").replace("ó", "o").replace("í", "i").replace("ú", "u")
    s = s.replace("’", "'")
    # Expand parenthetical tags BEFORE stripping punctuation (e.g. "Loyola (Chi)" -> "loyola chicago")
    s = re.sub(
        r"\(\s*([a-z.]+)\s*\)",
        lambda m: " " + _PAREN_DISAMBIG_MAP.get(m.group(1).replace(".", "").strip(), m.group(1).replace(".", "").strip()) + " ",
        s,
    )
    s = re.sub(r"'s\b", "s", s)
    s = s.replace("'", " ").replace(".", " ").replace("-", " ")
    s = re.sub(r"[^a-z0-9&\s]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    # School-specific Odds API / theScore aliases
    s = re.sub(r"^loyola\s+chi\b", "loyola chicago", s)
    s = re.sub(r"^loyola\s+il\b", "loyola chicago", s)
    s = re.sub(r"^loyola\s+md\b", "loyola maryland", s)
    s = re.sub(r"^arkansas\s+little\s+rock\b", "little rock", s)
    s = re.sub(r"^ualr\b", "little rock", s)
    s = re.sub(r"^college\s+of\s+charleston\b", "charleston", s)
    s = re.sub(r"^c\s+of\s+c\b", "charleston", s)
    s = re.sub(r"^n\s+colorado\b", "northern colorado", s)
    s = re.sub(r"^miami\s+oh\b", "miami ohio", s)
    s = re.sub(r"^miami\s+fl\b", "miami florida", s)
    s = re.sub(r"\bsaint\b", "st", s)
    s = re.sub(r"\bmt\b", "mount", s)
    s = re.sub(r"\bn\s+carolina\b", "north carolina", s)
    s = re.sub(r"\bs\s+carolina\b", "south carolina", s)
    s = re.sub(r"\bn\s+dakota\b", "north dakota", s)
    s = re.sub(r"\bs\s+dakota\b", "south dakota", s)
    s = re.sub(r"\bw\s+virginia\b", "west virginia", s)
    s = re.sub(r"\bcal\s+st\b", "cal state", s)
    s = re.sub(r"\ba\s+and\s+t\b", "a&t", s)
    s = re.sub(r"\ba\s+and\s+m\b", "a&m", s)
    toks = s.split()
    out = []
    for i, tk in enumerate(toks):
        if tk == "st" and i > 0:
            nxt = toks[i + 1] if i + 1 < len(toks) else ""
            prev = toks[i - 1]
            if nxt not in _SCRAPER_SAINT_NEXT and prev not in ("mount", "mt", "fort", "ft"):
                out.append("state")
            else:
                out.append(tk)
        else:
            out.append(tk)
    joined = " ".join(out)
    return ncaab.norm_hoops_name(joined) or joined


def build_ncaab_state_lookup_index(ncaab_state):
    """Builds canonical-name, mascot-stripped variant, and canonical-code secondary indexes over ncaab_state."""
    by_canon = {}
    by_code = {}
    by_variant = {}
    seen_objs = []
    for raw_k, tm in ((ncaab_state or {}).get("by_name") or {}).items():
        if not isinstance(tm, dict):
            continue
        code_c = canon_hoops_code(tm.get("code") or "")
        if code_c and code_c not in by_code:
            by_code[code_c] = tm
        names = [raw_k, tm.get("name"), tm.get("full_name"), tm.get("display_name"), tm.get("short_name")]
        vars_set = set()
        for nm in names:
            if not nm:
                continue
            cn = canon_hoops_name(nm)
            if cn:
                by_canon.setdefault(cn, tm)
                vars_set |= _team_name_variants(nm)
        for v in vars_set:
            by_variant.setdefault(v, tm)
        seen_objs.append((tm, vars_set, code_c))
    return {"by_canon": by_canon, "by_code": by_code, "by_variant": by_variant, "all": seen_objs}


def resolve_ncaab_team_state(ncaab_state, state_idx, full_name="", code_hint="", espn_full="", espn_code=""):
    """
    Resolves an Odds API / theScore team into its real rated ncaab_state record so
    parenthetical aliases like 'Loyola (Chi) Ramblers' never fall back to an unrated default.
    Returns (team_dict_or_None, canonical_eval_name, canonical_code).
    """
    by_name = (ncaab_state or {}).get("by_name") or {}
    # 1. Direct ESPN displayName match (SportsDataverse uses ESPN's exact displayName!)
    for cand_nm in (espn_full, full_name):
        if not cand_nm:
            continue
        hit = by_name.get(ncaab.norm_hoops_name(cand_nm))
        if hit:
            return hit, (hit.get("full_name") or hit.get("name") or cand_nm), canon_hoops_code(hit.get("code") or espn_code or code_hint)
        cn = canon_hoops_name(cand_nm)
        hit = state_idx["by_canon"].get(cn)
        if hit:
            return hit, (hit.get("full_name") or hit.get("name") or cand_nm), canon_hoops_code(hit.get("code") or espn_code or code_hint)

    # 2. Canonical code match (ESPN code first, then hint)
    for cand_c in (espn_code, code_hint):
        cc = canon_hoops_code(cand_c)
        if cc and cc in state_idx["by_code"]:
            hit = state_idx["by_code"][cc]
            return hit, (hit.get("full_name") or hit.get("name") or espn_full or full_name), cc

    # 3. Mascot-stripped school variant match
    for cand_nm in (espn_full, full_name):
        if not cand_nm:
            continue
        for v in _team_name_variants(cand_nm):
            hit = state_idx["by_variant"].get(v)
            if hit:
                return hit, (hit.get("full_name") or hit.get("name") or cand_nm), canon_hoops_code(hit.get("code") or espn_code or code_hint)

    # 4. High-threshold token-overlap fallback
    best_tm, best_sc = None, 0.0
    for tm, vars_set, cc in state_idx["all"]:
        sc = _name_match_score(espn_full or full_name, espn_code or code_hint, vars_set, cc)
        if sc >= 0.82 and sc > best_sc:
            best_sc = sc
            best_tm = tm
    if best_tm:
        return best_tm, (best_tm.get("full_name") or best_tm.get("name") or espn_full or full_name), canon_hoops_code(best_tm.get("code") or espn_code or code_hint)

    return None, (espn_full or full_name), canon_hoops_code(espn_code or code_hint or make_fallback_code(full_name))


def _team_name_variants(full_name="", short_name="", location="", mascot=""):
    """Generates exact & mascot-stripped canonical variants for resilient ESPN <-> Odds API matching."""
    out = set()
    for raw in (full_name, short_name, location):
        if not raw:
            continue
        cn = canon_hoops_name(raw)
        if cn:
            out.add(cn)
            toks = cn.split()
            if len(toks) >= 2:
                out.add(" ".join(toks[:-1]))
            if len(toks) >= 3:
                out.add(" ".join(toks[:-2]))
    if full_name and mascot:
        stripped = re.sub(r"\s+" + re.escape(str(mascot).strip()) + r"$", "", str(full_name).strip(), flags=re.I)
        cn_s = canon_hoops_name(stripped)
        if cn_s:
            out.add(cn_s)
    out.discard("")
    return out


def _team_tokens(name_str):
    cn = canon_hoops_name(name_str)
    return {t for t in cn.split() if t and t not in _STOP_NAME_TOKENS and len(t) >= 2}


def _name_match_score(query_name, query_code, cand_variants, cand_code):
    qc = canon_hoops_code(query_code)
    cc = canon_hoops_code(cand_code)
    if qc and cc and qc == cc:
        return 1.0
    q_vars = _team_name_variants(query_name)
    if q_vars and cand_variants and (q_vars & cand_variants):
        return 0.96
    qt = _team_tokens(query_name)
    if not qt:
        return 0.0
    best = 0.0
    for cv in cand_variants:
        ct = {t for t in cv.split() if t and t not in _STOP_NAME_TOKENS and len(t) >= 2}
        if not ct:
            continue
        inter = len(qt & ct)
        if inter == 0:
            continue
        score = inter / float(min(len(qt), len(ct)))
        if inter >= 2 or (len(qt) == 1 and inter == 1 and len(ct) <= 2):
            best = max(best, score * 0.90)
    return best


# ==============================================================================
# 1. theScore PUBLIC API — OPEN/CURRENT/CLOSING ODDS, STEAM & CLV ENGINE ($0)
# ==============================================================================
def _match_thescore_team_tok(tok, team_obj):
    if not tok or not isinstance(team_obj, dict):
        return False
    t_up = str(tok).strip().upper()
    t_nk = ncaab.norm_hoops_name(tok)
    for k in ("abbreviation", "short_name", "medium_name", "name", "full_name", "location", "market"):
        v = team_obj.get(k)
        if not v:
            continue
        v_up = str(v).strip().upper()
        if t_up == v_up or ncaab.map_hoops_code(t_up) == ncaab.map_hoops_code(v_up):
            return True
        if t_nk and t_nk == ncaab.norm_hoops_name(v):
            return True
    return False


def _parse_thescore_spread_str(line_str, home_obj, away_obj):
    """Parses theScore spread strings like 'DUKE -6.5', 'PK', 'EVEN', or '-6.5' into home_spread."""
    if line_str is None:
        return None
    if isinstance(line_str, (int, float)):
        return float(line_str)
    s = str(line_str).strip()
    if not s:
        return None
    if "," in s:
        s = s.split(",", 1)[0].strip()
    su = s.upper()
    if su in ("PK", "PICK", "EVEN", "EV", "0", "0.0"):
        return 0.0
    m = re.match(r"^([A-Z0-9&.\-\s']+?)\s+([+-]?\d+(?:\.\d+)?)$", su)
    if m:
        tok, num_s = m.group(1).strip(), m.group(2)
        val = ncaab.fval({"v": num_s}, "v")
        if val is None:
            return None
        if _match_thescore_team_tok(tok, home_obj):
            return float(val)
        if _match_thescore_team_tok(tok, away_obj):
            return float(-val)
        h_full = str((home_obj or {}).get("full_name") or "").upper()
        a_full = str((away_obj or {}).get("full_name") or "").upper()
        if tok in h_full and tok not in a_full:
            return float(val)
        if tok in a_full and tok not in h_full:
            return float(-val)
    bare = ncaab.fval({"v": su}, "v")
    return float(bare) if bare is not None else None


def _parse_thescore_ou_str(ou_val, closing_str=None):
    v = ncaab.fval({"v": ou_val}, "v")
    if v is not None and 85.0 <= v <= 230.0:
        return float(v)
    if closing_str:
        m = re.search(r"o\s*/\s*u\s*([0-9]+(?:\.[0-9]+)?)", str(closing_str), re.I)
        if m:
            v2 = ncaab.fval({"v": m.group(1)}, "v")
            if v2 is not None and 85.0 <= v2 <= 230.0:
                return float(v2)
    return None


def parse_thescore_event_odds(ev):
    """
    Extracts current/closing AND opening spread, total, and moneyline from a theScore event.
    Reads `timestamped_odds` (first snapshot = open, last snapshot = latest/close) AND `odd`.
    """
    if not isinstance(ev, dict):
        return None
    h_obj = ev.get("home_team") or {}
    a_obj = ev.get("away_team") or {}
    odd = ev.get("odd") or {}
    ts_list = ev.get("timestamped_odds") or []

    home_sp = None
    tot = None
    home_ml = None
    away_ml = None
    open_sp = None
    open_tot = None

    if isinstance(ts_list, list) and ts_list:
        for snap in ts_list:
            if not isinstance(snap, dict):
                continue
            sp_s = ncaab.fval(snap, "point_spread_home", "home_spread", "spread_home")
            tot_s = ncaab.fval(snap, "total", "over_under")
            hml_s = ncaab.fval(snap, "money_line_home", "home_money_line")
            aml_s = ncaab.fval(snap, "money_line_away", "away_money_line")
            if sp_s is not None:
                if open_sp is None:
                    open_sp = float(sp_s)
                home_sp = float(sp_s)
            if tot_s is not None and 85.0 <= tot_s <= 230.0:
                if open_tot is None:
                    open_tot = float(tot_s)
                tot = float(tot_s)
            if hml_s is not None and abs(hml_s) >= 100:
                home_ml = int(round(hml_s))
            if aml_s is not None and abs(aml_s) >= 100:
                away_ml = int(round(aml_s))

    if isinstance(odd, dict) and odd:
        if home_sp is None:
            num_sp = ncaab.fval(odd, "point_spread_home", "home_spread", "home_point_spread")
            if num_sp is not None:
                home_sp = float(num_sp)
        if home_sp is None and odd.get("line"):
            home_sp = _parse_thescore_spread_str(odd.get("line"), h_obj, a_obj)
        if home_sp is None and odd.get("closing"):
            home_sp = _parse_thescore_spread_str(odd.get("closing"), h_obj, a_obj)

        if tot is None:
            tot = _parse_thescore_ou_str(odd.get("over_under") or odd.get("total"), odd.get("closing"))

        # Note: theScore's odd.home_odd / odd.away_odd hold spread/total display strings (e.g. '-8.5', 'T:144.5')
        # so ONLY read explicit money_line_* fields and enforce |ML| >= 100.
        if home_ml is None:
            hml = ncaab.fval(odd, "money_line_home", "home_money_line")
            if hml is not None and abs(hml) >= 100:
                home_ml = int(round(hml))
        if away_ml is None:
            aml = ncaab.fval(odd, "money_line_away", "away_money_line")
            if aml is not None and abs(aml) >= 100:
                away_ml = int(round(aml))

    if home_sp is None and tot is None and home_ml is None:
        return None

    ev_status = str(ev.get("event_status") or ev.get("status") or "").lower()
    is_closed = bool(ev_status in ("final", "in_progress", "completed", "post"))

    return {
        "home_spread": home_sp,
        "total": tot,
        "home_ml": home_ml,
        "away_ml": away_ml,
        "open_home_sp": open_sp,
        "open_tot": open_tot,
        "closing_home_sp": home_sp if is_closed else None,
        "closing_tot": tot if is_closed else None,
        "event_status": ev_status,
    }


def _build_synthetic_odds_game(game_id_str, commence_iso, home_full, away_full, home_code, away_code, od, book_key, book_title):
    """Wraps free odds (theScore or ESPN) into the exact consensus bookmaker schema used by extract_consensus_markets."""
    markets = []
    if od.get("home_spread") is not None:
        markets.append({
            "key": "spreads",
            "outcomes": [
                {"name": home_full, "point": float(od["home_spread"]), "price": -110},
                {"name": away_full, "point": float(-od["home_spread"]), "price": -110},
            ],
        })
    if od.get("total") is not None:
        markets.append({
            "key": "totals",
            "outcomes": [
                {"name": "Over", "point": float(od["total"]), "price": -110},
                {"name": "Under", "point": float(od["total"]), "price": -110},
            ],
        })
    if od.get("home_ml") is not None and od.get("away_ml") is not None:
        markets.append({
            "key": "h2h",
            "outcomes": [
                {"name": home_full, "price": int(round(od["home_ml"]))},
                {"name": away_full, "price": int(round(od["away_ml"]))},
            ],
        })
    if not markets:
        return None
    return {
        "id": game_id_str,
        "commence_time": commence_iso,
        "home_team": home_full,
        "away_team": away_full,
        "home_code_hint": home_code,
        "away_code_hint": away_code,
        "odds_source_hint": book_key,
        "bookmakers": [{"key": book_key, "title": book_title, "markets": markets}],
    }


def fetch_thescore_hoops_odds(now_utc=None, days_back=2, days_forward=3):
    """
    Pulls all NCAAB events from api.thescore.com across [today - days_back .. today + days_forward]
    in 12-hour UTC slices (rpp=250).
    Returns:
      - ts_lookup: unordered index (direct + reversed orientation with auto-inverted spreads/MLs)
      - ts_pregame_games: Odds-API-compatible list of pre-game events for $0 primary failover & mid-major backfill
      - stats: dict(events_total, events_with_odds, open_close_pairs)
    """
    ref = now_utc or datetime.now(timezone.utc)
    d0 = (ref - timedelta(days=days_back)).date()
    d1 = (ref + timedelta(days=days_forward)).date()
    slices = []
    cur = d0
    while cur <= d1:
        nxt = cur + timedelta(days=1)
        c_s, n_s = cur.strftime("%Y-%m-%d"), nxt.strftime("%Y-%m-%d")
        slices.append((c_s, f"{c_s}T08:00:00Z,{c_s}T21:00:00Z"))
        slices.append((c_s, f"{c_s}T21:00:00Z,{n_s}T08:00:00Z"))
        cur = nxt

    def _pull_slice(item):
        day_iso, rng = item
        url = f"https://api.thescore.com/ncaab/events?game_date.in={rng}&rpp=250"
        for _ in range(2):
            try:
                r = requests.get(url, headers=THESCORE_HEADERS, timeout=14)
                if r.status_code == 200:
                    data = r.json()
                    if isinstance(data, list):
                        return day_iso, data
                elif r.status_code == 429:
                    time.sleep(1.0)
            except Exception:
                time.sleep(0.35)
        return day_iso, []

    ts_lookup = {}
    ts_pregame_games = []
    seen_ids = set()
    ev_total = 0
    ev_odds = 0
    ev_open_close = 0

    with ThreadPoolExecutor(max_workers=4) as pool:
        for day_iso, ev_list in pool.map(_pull_slice, slices):
            for ev in ev_list:
                if not isinstance(ev, dict):
                    continue
                eid = ev.get("id")
                if eid in seen_ids:
                    continue
                seen_ids.add(eid)
                ev_total += 1
                od = parse_thescore_event_odds(ev)
                if not od:
                    continue
                ev_odds += 1
                if od.get("open_home_sp") is not None and od.get("home_spread") is not None:
                    ev_open_close += 1

                h_obj = ev.get("home_team") or {}
                a_obj = ev.get("away_team") or {}
                h_ab = ncaab.map_hoops_code(h_obj.get("abbreviation"))
                a_ab = ncaab.map_hoops_code(a_obj.get("abbreviation"))
                h_full = str(h_obj.get("full_name") or h_obj.get("name") or h_ab).strip()
                a_full = str(a_obj.get("full_name") or a_obj.get("name") or a_ab).strip()

                raw_gd = str(ev.get("game_date") or "").strip()
                commence_iso = raw_gd
                if commence_iso and not commence_iso.endswith("Z"):
                    commence_iso = commence_iso[:19] + "Z" if len(commence_iso) >= 19 else f"{day_iso}T00:00:00Z"

                rec = dict(od)
                rec.update({
                    "thescore_id": eid,
                    "commence_time": commence_iso,
                    "home_code": h_ab, "away_code": a_ab,
                    "home_full": h_full, "away_full": a_full,
                    "swapped": False,
                })
                rev_rec = {
                    "thescore_id": eid,
                    "commence_time": commence_iso,
                    "home_code": a_ab, "away_code": h_ab,
                    "home_full": a_full, "away_full": h_full,
                    "home_spread": (-od["home_spread"]) if od["home_spread"] is not None else None,
                    "total": od["total"],
                    "home_ml": od["away_ml"],
                    "away_ml": od["home_ml"],
                    "open_home_sp": (-od["open_home_sp"]) if od["open_home_sp"] is not None else None,
                    "open_tot": od["open_tot"],
                    "closing_home_sp": (-od["closing_home_sp"]) if od["closing_home_sp"] is not None else None,
                    "closing_tot": od["closing_tot"],
                    "event_status": od["event_status"],
                    "swapped": True,
                }

                h_nks = {ncaab.norm_hoops_name(h_obj.get(k)) for k in ("full_name", "name", "medium_name", "short_name") if h_obj.get(k)}
                a_nks = {ncaab.norm_hoops_name(a_obj.get(k)) for k in ("full_name", "name", "medium_name", "short_name") if a_obj.get(k)}
                h_nks.discard(""); a_nks.discard("")

                d_dt = datetime.strptime(day_iso, "%Y-%m-%d").date()
                day_keys = [
                    day_iso,
                    (d_dt - timedelta(days=1)).strftime("%Y-%m-%d"),
                    (d_dt + timedelta(days=1)).strftime("%Y-%m-%d"),
                ]
                for dk in day_keys:
                    if a_ab and h_ab:
                        ts_lookup.setdefault(f"{dk}|code:{a_ab}__{h_ab}", rec)
                        ts_lookup.setdefault(f"{dk}|code:{h_ab}__{a_ab}", rev_rec)
                    for an in a_nks:
                        for hn in h_nks:
                            ts_lookup.setdefault(f"{dk}|name:{an}__{hn}", rec)
                            ts_lookup.setdefault(f"{dk}|name:{hn}__{an}", rev_rec)

                # Also index dateless latest entry as gentle fallback for ledger lookup
                if a_ab and h_ab:
                    ts_lookup.setdefault(f"any|code:{a_ab}__{h_ab}", rec)
                    ts_lookup.setdefault(f"any|code:{h_ab}__{a_ab}", rev_rec)
                for an in a_nks:
                    for hn in h_nks:
                        ts_lookup.setdefault(f"any|name:{an}__{hn}", rec)
                        ts_lookup.setdefault(f"any|name:{hn}__{an}", rev_rec)

                if od["event_status"] in ("pre_game", "pre", "scheduled", ""):
                    syn = _build_synthetic_odds_game(
                        f"thescore_{eid}", commence_iso, h_full, a_full, h_ab, a_ab, od,
                        "thescore", "theScore Free Odds",
                    )
                    if syn:
                        ts_pregame_games.append(syn)

    stats = {"events_total": ev_total, "events_with_odds": ev_odds, "open_close_pairs": ev_open_close}
    print(f"[theScore - NCAAB] Synced {ev_total} events ({ev_odds} w/odds, {ev_open_close} w/Open->Current history)", flush=True)
    return ts_lookup, ts_pregame_games, stats


def lookup_thescore_hoops_odds(ts_lookup, date_iso, away_code, home_code, away_full="", home_full=""):
    """Unordered theScore odds lookup with +/-1d tolerance and automatic neutral-site spread/ML flip."""
    if not ts_lookup:
        return None
    dt_s = str(date_iso or "")[:10]
    ac = ncaab.map_hoops_code(away_code)
    hc = ncaab.map_hoops_code(home_code)
    an = ncaab.norm_hoops_name(away_full)
    hn = ncaab.norm_hoops_name(home_full)

    prefixes = [dt_s, "any"] if dt_s else ["any"]
    for pref in prefixes:
        if an and hn:
            hit = ts_lookup.get(f"{pref}|name:{an}__{hn}")
            if hit:
                return hit
        if ac and hc:
            hit = ts_lookup.get(f"{pref}|code:{ac}__{hc}")
            if hit:
                return hit
    return None


# ==============================================================================
# 2. UNORDERED ESPN MBB SCOREBOARD, VENUE & SECONDARY FREE-ODDS FETCHERS
# ==============================================================================
def _parse_espn_odds_list(odds_list, home_code, away_code):
    """Extracts home_spread, total, home_ml, away_ml from ESPN pickcenter/odds."""
    if not odds_list or not isinstance(odds_list, list):
        return None
    hc = ncaab.map_hoops_code(home_code)
    ac = ncaab.map_hoops_code(away_code)
    for od in odds_list:
        if not isinstance(od, dict):
            continue
        ou = ncaab.fval(od, "overUnder")
        sp = None
        details = str(od.get("details") or "").strip().upper()
        if details == "EVEN":
            sp = 0.0
        elif details:
            m = re.match(r"^([A-Z0-9&.\-\s]+?)\s+([+-]?\d+(?:\.\d+)?)$", details)
            if m:
                tok = ncaab.map_hoops_code(m.group(1).strip())
                val = ncaab.fval({"v": m.group(2)}, "v")
                if val is not None:
                    if tok == hc:
                        sp = val
                    elif tok == ac:
                        sp = -val
        if sp is None and od.get("spread") is not None:
            raw_sp = ncaab.fval(od, "spread")
            h_fav = (od.get("homeTeamOdds") or {}).get("favorite")
            a_fav = (od.get("awayTeamOdds") or {}).get("favorite")
            if raw_sp is not None:
                sp = -abs(raw_sp) if h_fav is True else (abs(raw_sp) if a_fav is True else raw_sp)

        h_ml = ncaab.fval(od.get("homeTeamOdds") or {}, "moneyLine")
        a_ml = ncaab.fval(od.get("awayTeamOdds") or {}, "moneyLine")
        if sp is not None or ou is not None:
            return {
                "home_spread": float(sp) if sp is not None else 0.0,
                "total": float(ou) if ou is not None else 144.5,
                "home_ml": int(round(h_ml)) if h_ml is not None else None,
                "away_ml": int(round(a_ml)) if a_ml is not None else None,
            }
    return None


def fetch_espn_hoops_events(now_utc=None, days_back=4, days_forward=3):
    """
    Pulls ESPN Men's CBB scoreboard across [today - days_back .. today + days_forward]
    and indexes every event by date (+/-1d) + dateless fallback across:
      - Canonical & raw ESPN abbreviations (direct + reversed)
      - Full displayName, shortDisplayName, location, and mascot-stripped school variants (direct + reversed)
      - Structured event list for token-overlap fallback so 100% of D-I matchups resolve cleanly.
    """
    ref = now_utc or datetime.now(timezone.utc)
    ymd_list = [(ref + timedelta(days=d)).strftime("%Y%m%d") for d in range(-days_back, days_forward + 1)]
    lookup = {"__events__": []}
    free_odds_games = []
    seen_event_ids = set()

    def _pull_day(ymd):
        url = f"https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=400&dates={ymd}"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=12)
            if resp.status_code == 200:
                return resp.json().get("events") or []
        except Exception:
            pass
        return []

    with ThreadPoolExecutor(max_workers=6) as pool:
        day_results = list(pool.map(_pull_day, ymd_list))

    for events in day_results:
        for ev in events:
            eid = str(ev.get("id") or "").strip()
            if not eid or eid in seen_event_ids:
                continue
            seen_event_ids.add(eid)
            comps = ev.get("competitions") or []
            if not comps:
                continue
            c0 = comps[0]
            st_type = (c0.get("status") or {}).get("type") or {}
            state = st_type.get("state") or "pre"
            completed = bool(st_type.get("completed", False))
            cs = c0.get("competitors") or []
            hc = next((c for c in cs if c.get("homeAway") == "home"), None)
            ac = next((c for c in cs if c.get("homeAway") == "away"), None)
            if not hc or not ac:
                continue

            ht = hc.get("team") or {}
            at = ac.get("team") or {}
            h_raw_ab = str(ht.get("abbreviation") or "").strip().upper()
            a_raw_ab = str(at.get("abbreviation") or "").strip().upper()
            h_abbr = canon_hoops_code(h_raw_ab)
            a_abbr = canon_hoops_code(a_raw_ab)
            h_full = str(ht.get("displayName") or ht.get("name") or h_abbr).strip()
            a_full = str(at.get("displayName") or at.get("name") or a_abbr).strip()
            h_short = str(ht.get("shortDisplayName") or "").strip()
            a_short = str(at.get("shortDisplayName") or "").strip()
            h_loc = str(ht.get("location") or "").strip()
            a_loc = str(at.get("location") or "").strip()
            h_masc = str(ht.get("name") or "").strip()
            a_masc = str(at.get("name") or "").strip()

            h_vars = _team_name_variants(h_full, h_short, h_loc, h_masc)
            a_vars = _team_name_variants(a_full, a_short, a_loc, a_masc)
            h_sc = int(round(float(hc.get("score") or 0)))
            a_sc = int(round(float(ac.get("score") or 0)))

            venue = c0.get("venue") or {}
            addr = venue.get("address") or {}
            commence_iso = str(c0.get("date") or ev.get("date") or "")
            if commence_iso and not commence_iso.endswith("Z"):
                commence_iso = commence_iso[:16] + ":00Z" if len(commence_iso) == 16 else commence_iso
            ev_date_iso = commence_iso[:10]

            notes = c0.get("notes") or []
            headline = " | ".join(str(n.get("headline") or "") for n in notes if isinstance(n, dict))
            st_num = int((ev.get("season") or {}).get("type") or 2)
            post_regime, post_round = ncaab.classify_hoops_postseason(headline, st_num, ev_date_iso)

            base_rec = {
                "event_id": eid,
                "commence_time": commence_iso,
                "date_iso": ev_date_iso,
                "state": state,
                "completed": completed,
                "home_code": h_abbr, "away_code": a_abbr,
                "home_full": h_full, "away_full": a_full,
                "home_score": h_sc, "away_score": a_sc,
                "neutral_site": bool(c0.get("neutralSite", False) or post_regime == "MARCH_MADNESS"),
                "postseason_regime": post_regime,
                "tournament_round": post_round,
                "headline": headline,
                "venue_name": str(venue.get("fullName") or "").strip(),
                "venue_city": str(addr.get("city") or "").strip(),
                "venue_state": str(addr.get("state") or "").strip(),
                "venue_country": str(addr.get("country") or "USA").strip(),
                "indoor": bool(venue.get("indoor", True)),
                "swapped": False,
                "_home_vars": h_vars,
                "_away_vars": a_vars,
            }
            rev_rec = dict(base_rec)
            rev_rec.update({
                "home_code": a_abbr, "away_code": h_abbr,
                "home_full": a_full, "away_full": h_full,
                "home_score": a_sc, "away_score": h_sc,
                "swapped": True,
                "_home_vars": a_vars,
                "_away_vars": h_vars,
            })

            lookup["__events__"].append((base_rec, rev_rec))

            day_prefixes = ["any"]
            if ev_date_iso:
                try:
                    d0 = datetime.strptime(ev_date_iso, "%Y-%m-%d").date()
                    day_prefixes = [
                        ev_date_iso,
                        (d0 - timedelta(days=1)).strftime("%Y-%m-%d"),
                        (d0 + timedelta(days=1)).strftime("%Y-%m-%d"),
                        "any",
                    ]
                except ValueError:
                    day_prefixes = [ev_date_iso, "any"]

            a_codes = {c for c in (a_abbr, a_raw_ab) if c}
            h_codes = {c for c in (h_abbr, h_raw_ab) if c}

            for pref in day_prefixes:
                for ac_k in a_codes:
                    for hc_k in h_codes:
                        k_dir = f"{pref}|code:{ac_k}__{hc_k}"
                        k_rev = f"{pref}|code:{hc_k}__{ac_k}"
                        if pref == ev_date_iso or k_dir not in lookup:
                            lookup[k_dir] = base_rec
                        lookup.setdefault(k_rev, rev_rec)
                for av in a_vars:
                    for hv in h_vars:
                        k_dir = f"{pref}|name:{av}__{hv}"
                        k_rev = f"{pref}|name:{hv}__{av}"
                        if pref == ev_date_iso or k_dir not in lookup:
                            lookup[k_dir] = base_rec
                        lookup.setdefault(k_rev, rev_rec)

            parsed_od = _parse_espn_odds_list(c0.get("odds"), h_abbr, a_abbr)
            if parsed_od and state == "pre":
                syn = _build_synthetic_odds_game(
                    f"espn_{eid}", commence_iso, h_full, a_full, h_abbr, a_abbr, parsed_od,
                    "espnbet", "ESPN Free Odds",
                )
                if syn:
                    free_odds_games.append(syn)

    return lookup, free_odds_games


def lookup_espn_hoops_event(espn_lookup, away_code, home_code, away_full="", home_full="", date_iso=""):
    """
    Multi-tier unordered ESPN MBB lookup (date-aware +/-1d):
      1. Exact canonical name & mascot-stripped school variants
      2. Canonical & raw code pairs
      3. Token-overlap fuzzy fallback (both teams >= 0.72 & date within +/-1d)
    """
    if not espn_lookup:
        return None
    dt_s = str(date_iso or "")[:10]
    prefixes = [dt_s, "any"] if dt_s else ["any"]

    ac = canon_hoops_code(away_code)
    hc = canon_hoops_code(home_code)
    raw_ac = str(away_code or "").strip().upper()
    raw_hc = str(home_code or "").strip().upper()
    a_vars = _team_name_variants(away_full)
    h_vars = _team_name_variants(home_full)

    for pref in prefixes:
        if a_vars and h_vars:
            for av in a_vars:
                for hv in h_vars:
                    hit = espn_lookup.get(f"{pref}|name:{av}__{hv}")
                    if hit:
                        return hit
        for ac_k in ({ac, raw_ac} - {""}):
            for hc_k in ({hc, raw_hc} - {""}):
                hit = espn_lookup.get(f"{pref}|code:{ac_k}__{hc_k}")
                if hit:
                    return hit

    ev_pairs = espn_lookup.get("__events__") or []
    if not ev_pairs or (not away_full and not home_full):
        return None

    target_date = None
    if dt_s:
        try:
            target_date = datetime.strptime(dt_s, "%Y-%m-%d").date()
        except ValueError:
            target_date = None

    best_rec = None
    best_score = 0.0
    for base_rec, rev_rec in ev_pairs:
        if target_date and base_rec.get("date_iso"):
            try:
                ev_d = datetime.strptime(base_rec["date_iso"], "%Y-%m-%d").date()
                if abs((ev_d - target_date).days) > 1:
                    continue
            except ValueError:
                pass
        sa1 = _name_match_score(away_full, away_code, base_rec["_away_vars"], base_rec["away_code"])
        sh1 = _name_match_score(home_full, home_code, base_rec["_home_vars"], base_rec["home_code"])
        if sa1 >= 0.72 and sh1 >= 0.72:
            sc1 = sa1 + sh1 + 0.02
            if sc1 > best_score:
                best_score = sc1
                best_rec = base_rec
        sa2 = _name_match_score(away_full, away_code, rev_rec["_away_vars"], rev_rec["away_code"])
        sh2 = _name_match_score(home_full, home_code, rev_rec["_home_vars"], rev_rec["home_code"])
        if sa2 >= 0.72 and sh2 >= 0.72:
            sc2 = sa2 + sh2
            if sc2 > best_score:
                best_score = sc2
                best_rec = rev_rec

    return best_rec


def fetch_live_hoops_odds(thescore_fallback, espn_fallback):
    """
    3-Tier Live Odds Failover:
      1. The Odds API (KEY_1 -> KEY_2) + appends any D-I pre-game matchups only on theScore.
      2. theScore (`THESCORE_FREE` — #1 $0 backup with full D-I coverage & open/current lines).
      3. ESPN (`ESPN_FREE` — #2 $0 backup).
    """
    credits_rem = "N/A"
    primary_games = None
    key_slot_used = "ESPN_FREE"

    for slot_lbl, api_key in ODDS_API_KEYS:
        if not api_key or api_key == "PASTE_YOUR_API_KEY_HERE":
            continue
        url = (
            f"https://api.the-odds-api.com/v4/sports/basketball_ncaab/odds/"
            f"?apiKey={api_key}&regions=us&markets=spreads,totals,h2h&oddsFormat=american"
        )
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                rem = resp.headers.get("x-requests-remaining", "Unknown")
                if isinstance(data, list) and len(data) > 0:
                    print(f"[Odds API - NCAAB ({slot_lbl})] Pulled {len(data)} matchups | Credits Remaining: {rem}")
                    primary_games = data
                    key_slot_used = slot_lbl
                    credits_rem = rem
                    break
                print(f"[Odds API - NCAAB ({slot_lbl})] Returned 0 matchups (Credits: {rem}).")
            else:
                print(f"[Odds API - NCAAB ({slot_lbl})] HTTP {resp.status_code} — trying failover.")
        except Exception as e:
            print(f"[Odds API - NCAAB ({slot_lbl})] Error: {e} — trying failover.")

    if primary_games is not None:
        # Supplement with any pre-game matchups present on theScore that The Odds API omitted
        # Deduplicate using canonical names, mascot-stripped variants, AND canonical codes so
        # 'Loyola (Chi) Ramblers @ FAU' (Odds API) and 'Loyola Chicago @ Florida Atlantic' (theScore) never duplicate!
        seen_pairs = set()
        for g in primary_games:
            hv = _team_name_variants(g.get("home_team", ""))
            av = _team_name_variants(g.get("away_team", ""))
            for a_k in av:
                for h_k in hv:
                    seen_pairs.add((a_k, h_k))
                    seen_pairs.add((h_k, a_k))
            hc = canon_hoops_code(g.get("home_code_hint", ""))
            ac = canon_hoops_code(g.get("away_code_hint", ""))
            if hc and ac:
                seen_pairs.add((f"code:{ac}", f"code:{hc}"))
                seen_pairs.add((f"code:{hc}", f"code:{ac}"))

        added_ts = 0
        for tg in (thescore_fallback or []):
            hv = _team_name_variants(tg.get("home_team", ""))
            av = _team_name_variants(tg.get("away_team", ""))
            hc = canon_hoops_code(tg.get("home_code_hint", ""))
            ac = canon_hoops_code(tg.get("away_code_hint", ""))
            dup = False
            if hc and ac and (f"code:{ac}", f"code:{hc}") in seen_pairs:
                dup = True
            if not dup:
                for a_k in av:
                    for h_k in hv:
                        if (a_k, h_k) in seen_pairs:
                            dup = True
                            break
                    if dup:
                        break
            if not dup and av and hv:
                for a_k in av:
                    for h_k in hv:
                        seen_pairs.add((a_k, h_k))
                        seen_pairs.add((h_k, a_k))
                if hc and ac:
                    seen_pairs.add((f"code:{ac}", f"code:{hc}"))
                    seen_pairs.add((f"code:{hc}", f"code:{ac}"))
                primary_games.append(tg)
                added_ts += 1
        if added_ts > 0:
            print(f"[theScore Supplement] Added {added_ts} extra D-I matchups missed by Odds API ($0 credits).", flush=True)
        return primary_games, f"{key_slot_used}+THESCORE", credits_rem

    if thescore_fallback and len(thescore_fallback) > 0:
        print(f"[theScore Free Odds Failover - NCAAB] Using {len(thescore_fallback)} live matchups ($0 credits).", flush=True)
        return thescore_fallback, "THESCORE_FREE", "0 (Free)"

    print(f"[ESPN Free Odds Fallback - NCAAB] Using {len(espn_fallback)} live matchups ($0 credits).", flush=True)
    return espn_fallback, "ESPN_FREE", "0 (Free)"


# ==============================================================================
# 3. SCHEDULE FATIGUE, ODDS EXTRACTION & PROPS BOARD BUILDER
# ==============================================================================
def compute_recent_load(play_dates_list, game_date_str):
    """Computes is_b2b, games_in_4_days, and days_since_last_game from ESPN recent schedule."""
    if not play_dates_list or not game_date_str:
        return False, 1, 3
    try:
        g_dt = datetime.strptime(game_date_str[:10], "%Y-%m-%d").date()
    except ValueError:
        return False, 1, 3

    prior = []
    for ds in play_dates_list:
        try:
            d = datetime.strptime(ds[:10], "%Y-%m-%d").date()
            if d < g_dt:
                prior.append(d)
        except ValueError:
            continue
    if not prior:
        return False, 1, 4
    last_d = max(prior)
    days_rest = (g_dt - last_d).days
    is_b2b = (days_rest == 1)
    g_in_4 = 1 + sum(1 for d in prior if 1 <= (g_dt - d).days <= 3)
    return is_b2b, g_in_4, min(7, days_rest)


def extract_consensus_markets(bookmakers, home_full, away_full, ts_odds=None):
    """
    Extracts consensus DraftKings/FanDuel/first-bookmaker Spread, Total & Moneyline,
    then fills any missing market fields + Opening Lines (`open_home_sp`, `open_tot`) from theScore.
    """
    pref_order = {"draftkings": 0, "fanduel": 1, "betmgm": 2, "caesars": 3, "thescore": 4, "espnbet": 5}
    sorted_bks = sorted(bookmakers or [], key=lambda b: pref_order.get(str(b.get("key") or "").lower(), 50))

    h_nk = ncaab.norm_hoops_name(home_full)
    a_nk = ncaab.norm_hoops_name(away_full)

    home_sp, home_sp_odds, away_sp_odds = None, -110, -110
    tot_line, over_odds, under_odds = None, -110, -110
    home_ml, away_ml = None, None
    odds_src = ""

    for bk in sorted_bks:
        bk_key = str(bk.get("key") or "").lower()
        for mk in bk.get("markets") or []:
            k = mk.get("key")
            outs = mk.get("outcomes") or []
            if k == "spreads" and home_sp is None and len(outs) >= 2:
                for o in outs:
                    onk = ncaab.norm_hoops_name(o.get("name"))
                    if onk == h_nk:
                        home_sp = float(o.get("point", 0.0))
                        home_sp_odds = int(round(float(o.get("price", -110))))
                    elif onk == a_nk:
                        away_sp_odds = int(round(float(o.get("price", -110))))
                if home_sp is None:
                    home_sp = float(outs[0].get("point", 0.0))
                    home_sp_odds = int(round(float(outs[0].get("price", -110))))
                    away_sp_odds = int(round(float(outs[1].get("price", -110))))
                if not odds_src:
                    odds_src = bk_key or "odds_api"
            elif k == "totals" and tot_line is None and len(outs) >= 2:
                for o in outs:
                    nm = str(o.get("name") or "").lower()
                    if nm == "over":
                        tot_line = float(o.get("point", 144.5))
                        over_odds = int(round(float(o.get("price", -110))))
                    elif nm == "under":
                        under_odds = int(round(float(o.get("price", -110))))
            elif k == "h2h" and home_ml is None and len(outs) >= 2:
                for o in outs:
                    onk = ncaab.norm_hoops_name(o.get("name"))
                    if onk == h_nk:
                        home_ml = int(round(float(o.get("price", -110))))
                    elif onk == a_nk:
                        away_ml = int(round(float(o.get("price", -110))))

    # Enrich & backfill any missing spreads / totals / MLs + opening lines from theScore
    ts = ts_odds if isinstance(ts_odds, dict) else {}
    if home_sp is None and ts.get("home_spread") is not None:
        home_sp = float(ts["home_spread"])
        if not odds_src:
            odds_src = "thescore"
    if tot_line is None and ts.get("total") is not None:
        tot_line = float(ts["total"])
    if home_ml is None and ts.get("home_ml") is not None:
        home_ml = int(round(ts["home_ml"]))
    if away_ml is None and ts.get("away_ml") is not None:
        away_ml = int(round(ts["away_ml"]))

    if home_sp is None and tot_line is None and home_ml is None:
        return None

    final_sp = home_sp if home_sp is not None else 0.0
    final_tot = tot_line if tot_line is not None else 144.5
    open_sp = float(ts["open_home_sp"]) if ts.get("open_home_sp") is not None else None
    open_tot = float(ts["open_tot"]) if ts.get("open_tot") is not None else None

    return {
        "home_spread": final_sp,
        "home_spread_odds": home_sp_odds,
        "away_spread_odds": away_sp_odds,
        "total": final_tot,
        "over_odds": over_odds,
        "under_odds": under_odds,
        "home_ml": home_ml,
        "away_ml": away_ml,
        "open_home_sp": open_sp,
        "open_tot": open_tot,
        "spread_steam_home": round(final_sp - open_sp, 1) if open_sp is not None else 0.0,
        "total_steam": round(final_tot - open_tot, 1) if open_tot is not None else 0.0,
        "odds_source": odds_src or "thescore",
    }


def make_fallback_code(full_name):
    toks = [t for t in re.sub(r"[^A-Za-z0-9\s]", "", str(full_name or "TEAM")).upper().split() if t not in ("UNIVERSITY", "OF", "THE")]
    if not toks:
        return "TEAM"
    if len(toks) == 1:
        return toks[0][:4]
    return (toks[0][:3] + toks[1][:1])[:4]


# ==============================================================================
# 4. AUTO-GRADER, CLV TRACKER & ISOLATED 7-VAULT HISTORICAL LEDGER
# ==============================================================================
def grade_spread(is_home, line, home_sc, away_sc):
    margin = (home_sc - away_sc) if is_home else (away_sc - home_sc)
    diff = margin + float(line)
    if diff > 0:
        return "HIT", 0.0
    if diff == 0:
        return "PUSH", 0.0
    miss = round(abs(diff), 1)
    return ("BLUE_BALLS" if miss <= BLUE_BALLS_MARGIN else "MISS"), miss


def grade_total(direction, line, home_sc, away_sc):
    tot = home_sc + away_sc
    if tot == float(line):
        return "PUSH", 0.0
    diff = (float(line) - tot) if str(direction).upper() == "U" else (tot - float(line))
    if diff > 0:
        return "HIT", 0.0
    miss = round(abs(diff), 1)
    return ("BLUE_BALLS" if miss <= BLUE_BALLS_MARGIN else "MISS"), miss


def calc_spread_clv(locked_pick_line, closing_pick_line):
    """Positive CLV = locked a better number than close (e.g. -6.5 locked vs -8.0 close -> +1.5; +6.5 vs +5.0 -> +1.5)."""
    if locked_pick_line is None or closing_pick_line is None:
        return None
    return round(float(locked_pick_line) - float(closing_pick_line), 1)


def calc_total_clv(direction, locked_tot, closing_tot):
    """Positive CLV = beat closing total (Under: locked > close; Over: close > locked)."""
    if locked_tot is None or closing_tot is None:
        return None
    if str(direction).upper() == "U":
        return round(float(locked_tot) - float(closing_tot), 1)
    return round(float(closing_tot) - float(locked_tot), 1)


def _parse_utc_iso(iso_str):
    if not iso_str:
        return None
    try:
        return datetime.strptime(str(iso_str)[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    except Exception:
        return None


def _entry_pair_sig(away_full, home_full, away_code, home_code, date_iso):
    an = canon_hoops_name(away_full) or canon_hoops_code(away_code).lower()
    hn = canon_hoops_name(home_full) or canon_hoops_code(home_code).lower()
    dt = str(date_iso or "")[:10]
    if not an or not hn:
        return None
    return (tuple(sorted((an, hn))), dt)


def update_and_grade_hoops_ledger(existing_ledger, active_games, espn_lookup, ts_lookup, now_utc, flagship_slots, porkys_by_gid):
    raw_entries = dict((existing_ledger or {}).get("entries") or {})
    entries = {}

    # 0. Deduplicate any legacy fallback-code duplicates (e.g. ILLS@MURS vs ILST@MUR on same date)
    sig_to_gid = {}
    for gid, ent in raw_entries.items():
        if not isinstance(ent, dict):
            continue
        dt_s = ent.get("date_label") or str(ent.get("commence_time") or "")[:10]
        sig = _entry_pair_sig(ent.get("away_full_name", ""), ent.get("home_full_name", ""), ent.get("away_team", ""), ent.get("home_team", ""), dt_s)
        if sig and sig in sig_to_gid:
            prev_gid = sig_to_gid[sig]
            prev_ent = entries[prev_gid]
            prev_rank = (2 if prev_ent.get("status") == "FINAL" else (1 if prev_ent.get("is_locked") else 0))
            cur_rank = (2 if ent.get("status") == "FINAL" else (1 if ent.get("is_locked") else 0))
            if cur_rank > prev_rank:
                del entries[prev_gid]
                entries[gid] = ent
                sig_to_gid[sig] = gid
            continue
        entries[gid] = ent
        if sig:
            sig_to_gid[sig] = gid

    # 1. Upsert pre-tip / active games into ledger entries & freeze snapshot when tip-off hits
    for g in active_games:
        gid = g["game_id"]
        dt_s = str(g.get("commence_time") or "")[:10]
        espn_m = lookup_espn_hoops_event(
            espn_lookup, g["away_team"], g["home_team"],
            g["away_full_name"], g["home_full_name"], date_iso=dt_s,
        )
        comm_dt = _parse_utc_iso(g.get("commence_time"))
        started = bool((comm_dt and now_utc >= comm_dt) or (espn_m and espn_m["state"] in ("in", "post")))

        sig = _entry_pair_sig(g["away_full_name"], g["home_full_name"], g["away_team"], g["home_team"], dt_s)
        prev_gid = gid if gid in entries else (sig_to_gid.get(sig) if sig else None)
        prev = entries.get(prev_gid) if prev_gid else None
        if prev and prev.get("is_locked"):
            continue

        vm = g["v250_model"]
        pick_home = vm["pick_home"]
        sp_line = vm["pick_line"]
        sp_team = vm["pick_team"]
        sp_label = f"{sp_team} {sp_line:+.1f}"
        tot_dir = vm["tot_dir"]
        tot_line = vm["vegas_tot"]
        tot_label = f"{g['away_team']}/{g['home_team']} {tot_dir} {tot_line}"

        sp_k = getattr(ncaab, "NCAAB_SPREAD_LOGISTIC_K", getattr(ncaab, "NCAAB_LOGISTIC_K", 0.088))
        tot_k = getattr(ncaab, "NCAAB_TOTAL_LOGISTIC_K", getattr(ncaab, "NCAAB_TOT_LOGISTIC_K", 0.088))
        ml_k = getattr(ncaab, "NCAAB_ML_LOGISTIC_K", 0.175)

        bd_home_sp = float(vm.get("fair_home_bd", vm["fair_home_sp"]))
        bd_pick_fair = round(bd_home_sp if pick_home else -bd_home_sp, 2)
        bd_sp_prob = ncaab.win_prob(float(sp_line) - bd_pick_fair, sp_k)
        bd_sp_ev = ncaab.calc_ev_and_kelly(bd_sp_prob, -110)["ev_pct"]

        bd_fair_tot = float(vm.get("fair_tot_bd", vm["fair_tot"]))
        bd_tot_prob = max(0.50, ncaab.win_prob(abs(bd_fair_tot - float(tot_line)), tot_k))
        bd_tot_ev = ncaab.calc_ev_and_kelly(bd_tot_prob, -110)["ev_pct"]

        open_home_sp = g.get("open_home_sp")
        open_tot = g.get("open_tot")
        open_pick_line = (float(open_home_sp) if pick_home else float(-open_home_sp)) if open_home_sp is not None else None
        sp_steam_for_pick = round(open_pick_line - sp_line, 1) if open_pick_line is not None else None
        tot_steam_for_pick = calc_total_clv(tot_dir, open_tot, tot_line) if open_tot is not None else None

        ml_pick_home = vm["fair_home_sp"] <= 0.0
        ml_team = g["home_team"] if ml_pick_home else g["away_team"]
        ml_win_pct = round(ncaab.win_prob(abs(vm["fair_home_sp"]), ml_k) * 100.0, 1)
        ml_is_dog = bool((ml_pick_home and vm["vegas_home_sp"] > 0) or ((not ml_pick_home) and vm["vegas_home_sp"] < 0))
        ml_odds = None
        for p in g.get("props_board") or []:
            if p.get("market_type") == "moneyline" and p.get("team") == ml_team:
                ml_odds = p.get("base_odds_over")
                break

        fp_info = flagship_slots.get(gid) or {}
        sp_slot = fp_info.get("spread_slot", "")
        tot_slot = fp_info.get("total_slot", "")
        cushion = vm["safe_cushion"]
        tot_floor_line = (math.floor(tot_line + 5.0) + 0.5) if tot_dir == "U" else (math.floor(tot_line - 5.0) + 0.5)
        tot_ceil_line = (math.floor(tot_line - 4.0) + 0.5) if tot_dir == "U" else (math.floor(tot_line + 4.0) + 0.5)
        sp_ceil_line = math.floor(sp_line - 3.5) + 0.5

        pork = porkys_by_gid.get(gid)
        porkys_record = None
        if pork:
            porkys_record = {
                "porkys_slot": pork.get("porkys_slot", "DAY-SHIFT TRAP #1"),
                "is_core_three": bool(pork.get("is_core_three", True)),
                "trap_label": pork["trap_label"],
                "trap_line": pork["trap_line"],
                "trap_proj": round(-vm["pick_fair"], 2),
                "trap_ev_pct": pork["trap_ev_pct"],
                "fade_label": sp_label,
                "fade_team": sp_team,
                "fade_is_home": pick_home,
                "fade_line": sp_line,
                "fade_proj": round(vm["pick_fair"], 2),
                "fade_ev_pct": vm["sp_ev_pct"],
                "safe_floor_hook": cushion["alt_line"],
                "safe_floor_label": cushion["alt_label"],
                "safe_floor_win_pct": cushion.get("alt_prob_pct", 78.0),
                "result_floor": "PENDING",
                "result_straight": "PENDING",
                "floor_miss_by": 0.0,
                "straight_miss_by": 0.0,
                "trap_dodged": False,
            }

        entry_obj = {
            "game_id": gid,
            "league": "NCAAB",
            "date_label": dt_s,
            "commence_time": g["commence_time"],
            "matchup": f"{g['away_team']} @ {g['home_team']}",
            "away_team": g["away_team"], "home_team": g["home_team"],
            "away_full_name": g["away_full_name"], "home_full_name": g["home_full_name"],
            "venue_name": g["venue_name"], "neutral_site": g["neutral_site"],
            "postseason_regime": g.get("postseason_regime", "REGULAR"),
            "status": "LOCKED" if started else "PENDING",
            "is_locked": started,
            "final_score": "",
            "trap_avoided": False,
            "trap_pick_label": pork["trap_label"] if pork else "",
            "trap_vegas_line": pork["trap_line"] if pork else None,
            "trap_tip_ev_pct": pork["trap_ev_pct"] if pork else None,
            "porkys_record": porkys_record,
            "spread_record": {
                "pick_team": sp_team, "is_home": pick_home, "pick_label": sp_label,
                "vegas_line": sp_line, "odds": -110,
                "open_line": open_pick_line, "steam_pts": sp_steam_for_pick,
                "closing_line": None, "clv_pts": None,
                "tip_proj": round(vm["pick_fair"], 2),
                "tip_win_pct": round(vm["sp_win_prob"] * 100.0, 1),
                "tip_ev_pct": vm["sp_ev_pct"],
                "bd_proj": bd_pick_fair,
                "bd_win_pct": round(bd_sp_prob * 100.0, 1),
                "bd_ev_pct": bd_sp_ev,
                "tier_badge": vm["sp_tier"],
                "conv_tier": vm.get("conv_tier", ""),
                "conv_label": vm.get("conv_label", ""),
                "is_tier_a": vm.get("conv_tier") == "TIER_A_X7",
                "is_p1_elite": vm.get("conv_tier") in ("TIER_A_X7", "TIER_B_X10"),
                "safe_floor_line": cushion["alt_line"],
                "safe_floor_label": cushion["alt_label"],
                "safe_floor_win_pct": cushion.get("alt_prob_pct", 78.0),
                "ceiling_line": sp_ceil_line,
                "bd_alt_label": f"Alt {sp_ceil_line:+.1f} (+145)",
                "flagship_slot": sp_slot,
                "result_tip": "PENDING", "result_bd": "PENDING", "result_floor": "PENDING", "result_ceiling": "PENDING",
                "miss_by_pts": 0.0, "floor_miss_by": 0.0, "ceiling_miss_by": 0.0,
            },
            "total_record": {
                "direction": tot_dir, "pick_label": tot_label,
                "vegas_line": tot_line, "odds": -110,
                "open_line": open_tot, "steam_pts": tot_steam_for_pick,
                "closing_line": None, "clv_pts": None,
                "tip_proj": vm["fair_tot"],
                "tip_win_pct": round(vm["tot_win_prob"] * 100.0, 1),
                "tip_ev_pct": vm["tot_ev_pct"],
                "bd_proj": round(bd_fair_tot, 1),
                "bd_win_pct": round(bd_tot_prob * 100.0, 1),
                "bd_ev_pct": bd_tot_ev,
                "tier_badge": vm["tot_tier"],
                "conv_label": vm.get("tot_trigger_label", ""),
                "safe_floor_line": tot_floor_line,
                "safe_floor_label": f"Alt {tot_dir} {tot_floor_line:.1f} (-175)",
                "safe_floor_win_pct": 76.0,
                "ceiling_line": tot_ceil_line,
                "bd_alt_label": f"Alt {tot_dir} {tot_ceil_line:.1f} (+155)",
                "flagship_slot": tot_slot,
                "result_tip": "PENDING", "result_bd": "PENDING", "result_floor": "PENDING", "result_ceiling": "PENDING",
                "miss_by_pts": 0.0, "floor_miss_by": 0.0, "ceiling_miss_by": 0.0,
            },
            "ml_record": {
                "pick_team": ml_team, "ml_odds": ml_odds,
                "is_underdog": ml_is_dog, "is_upset_pick": ml_is_dog,
                "tip_win_pct": ml_win_pct, "result_tip": "PENDING",
            },
            "pre_tip_snapshot": {
                "locked_at_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "vegas_home_sp": vm["vegas_home_sp"], "vegas_tot": vm["vegas_tot"],
                "open_home_sp": open_home_sp, "open_tot": open_tot,
                "odds_source": g.get("odds_source", ""),
                "venue_name": g["venue_name"], "venue_elev_m": g["venue_elev_m"],
                "neutral_site": g["neutral_site"], "sightline_type": g["sightline_type"],
                "environmental_payload": g.get("environmental_payload") or {},
                "circadian_payload": g.get("circadian_payload") or {},
                "team_telemetry": g.get("team_telemetry") or {},
                "v250_model": vm,
            },
        }
        if prev_gid and prev_gid != gid and prev_gid in entries:
            del entries[prev_gid]
        entries[gid] = entry_obj
        if sig:
            sig_to_gid[sig] = gid

    # 2. Enforce PRE-TIP CLOCK LOCK & auto-grade ALL non-FINAL entries against ESPN MBB + theScore CLV
    locked_cnt = 0
    graded_cnt = 0
    for gid, ent in entries.items():
        if ent.get("status") == "FINAL":
            continue

        dt_s = ent.get("date_label") or str(ent.get("commence_time") or "")[:10]
        comm_dt = _parse_utc_iso(ent.get("commence_time"))

        # Clock-based PRE-TIP LOCK FIREWALL: even if dropped from Odds API, lock once tip-off passes!
        if comm_dt and now_utc >= comm_dt and not ent.get("is_locked"):
            ent["is_locked"] = True
            ent["status"] = "LOCKED"
            locked_cnt += 1

        espn_m = lookup_espn_hoops_event(
            espn_lookup, ent.get("away_team", ""), ent.get("home_team", ""),
            ent.get("away_full_name", ""), ent.get("home_full_name", ""),
            date_iso=dt_s,
        )
        if not espn_m:
            continue

        if espn_m["state"] == "in":
            if not ent.get("is_locked"):
                locked_cnt += 1
            ent["is_locked"] = True
            ent["status"] = "LOCKED"
            continue

        if not (espn_m["state"] == "post" or espn_m["completed"]):
            continue

        h_sc, a_sc = int(espn_m["home_score"]), int(espn_m["away_score"])
        ent["status"] = "FINAL"
        ent["is_locked"] = True
        ent["final_score"] = f"{ent['away_team']} {a_sc} - {ent['home_team']} {h_sc}"
        graded_cnt += 1

        ts_close = lookup_thescore_hoops_odds(
            ts_lookup, dt_s,
            ent.get("away_team", ""), ent.get("home_team", ""),
            ent.get("away_full_name", ""), ent.get("home_full_name", ""),
        )

        sr = ent.get("spread_record")
        if sr:
            is_h = bool(sr.get("is_home", sr.get("pick_team") == ent.get("home_team")))
            if ts_close and ts_close.get("home_spread") is not None:
                c_home = float(ts_close["home_spread"])
                c_pick = c_home if is_h else -c_home
                sr["closing_line"] = round(c_pick, 1)
                sr["clv_pts"] = calc_spread_clv(sr.get("vegas_line"), c_pick)
                if sr.get("open_line") is None and ts_close.get("open_home_sp") is not None:
                    o_home = float(ts_close["open_home_sp"])
                    sr["open_line"] = round(o_home if is_h else -o_home, 1)
            res_t, miss_t = grade_spread(is_h, sr["vegas_line"], h_sc, a_sc)
            res_f, miss_f = grade_spread(is_h, sr.get("safe_floor_line", sr["vegas_line"] + 4.5), h_sc, a_sc)
            res_c, miss_c = grade_spread(is_h, sr.get("ceiling_line", sr["vegas_line"] - 3.5), h_sc, a_sc)
            sr["result_tip"] = res_t
            sr["result_bd"] = res_t
            sr["result_floor"] = res_f
            sr["result_ceiling"] = res_c
            sr["miss_by_pts"] = miss_t
            sr["floor_miss_by"] = miss_f
            sr["ceiling_miss_by"] = miss_c

            trap_ev = ent.get("trap_tip_ev_pct")
            if trap_ev is None:
                fade_wp = float(sr.get("tip_win_pct", 50.0)) / 100.0
                opp_wp = max(0.01, min(0.99, 1.0 - fade_wp))
                trap_ev = ncaab.calc_ev_and_kelly(opp_wp, -110)["ev_pct"]
            if float(trap_ev) <= PASS_EV_CUTOFF:
                trap_res, _ = grade_spread(not is_h, -float(sr["vegas_line"]), h_sc, a_sc)
                ent["trap_avoided"] = (trap_res != "HIT")
                if not ent.get("trap_pick_label"):
                    trap_tm = ent["away_team"] if is_h else ent["home_team"]
                    ent["trap_pick_label"] = f"{trap_tm} {-float(sr['vegas_line']):+.1f}"
                    ent["trap_vegas_line"] = -float(sr["vegas_line"])
                    ent["trap_tip_ev_pct"] = round(float(trap_ev), 2)

        pr = ent.get("porkys_record")
        if isinstance(pr, dict) and sr:
            is_h_fade = bool(pr.get("fade_is_home", sr.get("is_home", pr.get("fade_team") == ent.get("home_team"))))
            f_hook = float(pr.get("safe_floor_hook", sr.get("safe_floor_line", sr["vegas_line"] + 4.5)))
            f_line = float(pr.get("fade_line", sr["vegas_line"]))
            pf_res, pf_miss = grade_spread(is_h_fade, f_hook, h_sc, a_sc)
            ps_res, ps_miss = grade_spread(is_h_fade, f_line, h_sc, a_sc)
            pr["result_floor"] = pf_res
            pr["floor_miss_by"] = pf_miss
            pr["result_straight"] = ps_res
            pr["straight_miss_by"] = ps_miss
            trap_r, _ = grade_spread(not is_h_fade, -f_line, h_sc, a_sc)
            pr["trap_dodged"] = (trap_r != "HIT")

        tr = ent.get("total_record")
        if tr:
            d_c = tr.get("direction", "O")
            if ts_close and ts_close.get("total") is not None:
                c_tot = float(ts_close["total"])
                tr["closing_line"] = round(c_tot, 1)
                tr["clv_pts"] = calc_total_clv(d_c, tr.get("vegas_line"), c_tot)
                if tr.get("open_line") is None and ts_close.get("open_tot") is not None:
                    tr["open_line"] = round(float(ts_close["open_tot"]), 1)
            rt, mt = grade_total(d_c, tr["vegas_line"], h_sc, a_sc)
            rf, mf = grade_total(d_c, tr.get("safe_floor_line", tr["vegas_line"]), h_sc, a_sc)
            rc, mc = grade_total(d_c, tr.get("ceiling_line", tr["vegas_line"]), h_sc, a_sc)
            tr["result_tip"] = rt
            tr["result_bd"] = rt
            tr["result_floor"] = rf
            tr["result_ceiling"] = rc
            tr["miss_by_pts"] = mt
            tr["floor_miss_by"] = mf
            tr["ceiling_miss_by"] = mc

        mr = ent.get("ml_record")
        if mr:
            if h_sc == a_sc:
                mr["result_tip"] = "PUSH"
            else:
                winner = ent["home_team"] if h_sc > a_sc else ent["away_team"]
                mr["result_tip"] = "HIT" if mr.get("pick_team") == winner else "MISS"

    print(f"[Hoops Ledger Sync] Total Entries: {len(entries)} | Newly Locked: {locked_cnt} | Newly Graded FINAL: {graded_cnt}", flush=True)
    return {"entries": entries}


# ==============================================================================
# 5. MASTER HOOPS PAYLOAD BUILDER (ATOMIC WRITE -> ./hoops_data.json)
# ==============================================================================
def build_hoops_payload():
    now_utc = datetime.now(timezone.utc)
    now_iso = now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
    season_yr = ncaab.current_cbb_season(now_utc)

    old_payload = {}
    if os.path.exists(HOOPS_DATA_FILE):
        try:
            with open(HOOPS_DATA_FILE, "r", encoding="utf-8") as f:
                old_payload = json.load(f)
        except Exception:
            old_payload = {}
    old_games_by_id = {g["game_id"]: g for g in (old_payload.get("games") or []) if isinstance(g, dict) and g.get("game_id")}
    old_ledger_by_id = ((old_payload.get("historical_ledger") or {}).get("entries") or {})

    roster_ov = {}
    if os.path.exists(ROSTER_OVERRIDES_FILE):
        try:
            with open(ROSTER_OVERRIDES_FILE, "r", encoding="utf-8") as f:
                roster_ov = json.load(f)
        except Exception:
            roster_ov = {}

    t0 = time.time()
    print(f"[1/4] Building live {season_yr} D-I Men's CBB ratings + ESPN schedules + theScore odds...", flush=True)
    with ThreadPoolExecutor(max_workers=3) as boot_pool:
        f_state = boot_pool.submit(ncaab.build_live_ncaab_state, season_yr, None, roster_ov)
        f_espn = boot_pool.submit(fetch_espn_hoops_events, now_utc, 4, 3)
        f_ts = boot_pool.submit(fetch_thescore_hoops_odds, now_utc, 2, 3)
        ncaab_state = f_state.result()
        espn_lookup, espn_free_odds = f_espn.result()
        ts_lookup, ts_free_odds, ts_stats = f_ts.result()
    print(f"[2/4] Core + ESPN + theScore synced in {time.time() - t0:.1f}s | Fetching basketball_ncaab odds...", flush=True)
    odds_games, key_slot, credits_rem = fetch_live_hoops_odds(ts_free_odds, espn_free_odds)

    # Pre-geocode ONLY active-slate cities concurrently (10-40 cities in ~2s instead of 364 sequentially!)
    active_geo_tasks = []
    seen_city_keys = set()
    for og in odds_games:
        hf = str(og.get("home_team") or "").strip()
        af = str(og.get("away_team") or "").strip()
        for nm in (hf, af):
            tm = ncaab_state["by_name"].get(ncaab.norm_hoops_name(nm))
            if tm and tm.get("home_city"):
                ck = (tm.get("home_city", ""), tm.get("home_state", ""), tm.get("home_country", "USA"))
                if ck not in seen_city_keys:
                    seen_city_keys.add(ck)
                    active_geo_tasks.append(ck)
        ev_pre = lookup_espn_hoops_event(espn_lookup, og.get("away_code_hint", ""), og.get("home_code_hint", ""), af, hf, date_iso=str(og.get("commence_time") or "")[:10])
        if ev_pre and ev_pre.get("venue_city"):
            ck = (ev_pre.get("venue_city", ""), ev_pre.get("venue_state", ""), ev_pre.get("venue_country", "USA"))
            if ck not in seen_city_keys:
                seen_city_keys.add(ck)
                active_geo_tasks.append(ck)
    if active_geo_tasks:
        print(f"[3/4] Syncing exact coordinates/elevation for {len(active_geo_tasks)} active-slate cities...", flush=True)
        with ThreadPoolExecutor(max_workers=8) as gpool:
            list(gpool.map(lambda t: ncaab.geocode_city_open_meteo(t[0], t[1], t[2]), active_geo_tasks))
    print(f"[4/4] Evaluating {len(odds_games)} matchups & auto-grading finals ({time.time() - t0:.1f}s elapsed)...", flush=True)

    state_idx = build_ncaab_state_lookup_index(ncaab_state)
    games_slate = []
    seen_gids = set()
    seen_espn_eids = set()
    seen_pair_dates = set()
    steam_matched_cnt = 0

    for og in odds_games:
        home_full = str(og.get("home_team") or "").strip()
        away_full = str(og.get("away_team") or "").strip()
        commence_str = str(og.get("commence_time") or "").strip()
        if not home_full or not away_full:
            continue

        # Pre-resolve ESPN event first so we get canonical ESPN codes, display names & exact tip-off timestamp (eliminates 'TBD' cards!)
        pre_home_c = canon_hoops_code(og.get("home_code_hint") or make_fallback_code(home_full))
        pre_away_c = canon_hoops_code(og.get("away_code_hint") or make_fallback_code(away_full))
        espn_ev = lookup_espn_hoops_event(espn_lookup, pre_away_c, pre_home_c, away_full, home_full, date_iso=commence_str[:10])
        if (not commence_str or len(commence_str) < 16) and espn_ev and espn_ev.get("commence_time"):
            commence_str = str(espn_ev["commence_time"])

        # Limit active board to games within [-8 hours .. +72 hours] so daily hoops stays crisp
        comm_dt = None
        if commence_str:
            try:
                comm_dt = datetime.strptime(commence_str[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
                if comm_dt > (now_utc + timedelta(hours=72)) or comm_dt < (now_utc - timedelta(hours=8)):
                    continue
            except Exception:
                pass

        espn_h_full = (espn_ev or {}).get("home_full", "")
        espn_a_full = (espn_ev or {}).get("away_full", "")
        espn_h_code = (espn_ev or {}).get("home_code", "")
        espn_a_code = (espn_ev or {}).get("away_code", "")

        hm_state, eval_home_name, home_code = resolve_ncaab_team_state(
            ncaab_state, state_idx, home_full, og.get("home_code_hint", ""), espn_h_full, espn_h_code
        )
        am_state, eval_away_name, away_code = resolve_ncaab_team_state(
            ncaab_state, state_idx, away_full, og.get("away_code_hint", ""), espn_a_full, espn_a_code
        )
        if espn_h_code:
            home_code = canon_hoops_code(espn_h_code)
        if espn_a_code:
            away_code = canon_hoops_code(espn_a_code)

        date_iso = commence_str[:10] or (espn_ev or {}).get("date_iso") or now_utc.strftime("%Y-%m-%d")
        date_tok = date_iso.replace("-", "")
        game_id = f"NCAAB_{away_code}_{home_code}_{date_tok}"
        pair_sig = _entry_pair_sig(eval_away_name, eval_home_name, away_code, home_code, date_iso)
        espn_eid = (espn_ev or {}).get("event_id")

        if game_id in seen_gids or (espn_eid and espn_eid in seen_espn_eids) or (pair_sig and pair_sig in seen_pair_dates):
            continue
        seen_gids.add(game_id)
        if espn_eid:
            seen_espn_eids.add(espn_eid)
        if pair_sig:
            seen_pair_dates.add(pair_sig)

        ts_od = lookup_thescore_hoops_odds(ts_lookup, date_iso, away_code, home_code, away_full, home_full)

        # PRE-TIP LOCK FIREWALL: Never overwrite live/started games with halftime odds!
        # If a game started between 4-hour cron runs and has NO frozen snapshot yet, use theScore's
        # pre-tip/closing receipt so the ledger still captures & grades the closing line cleanly.
        is_started = bool((comm_dt and now_utc >= comm_dt) or (espn_ev and espn_ev["state"] in ("in", "post")))
        if is_started:
            preserved = old_games_by_id.get(game_id)
            if preserved:
                games_slate.append(preserved)
                print(f"[PRE-TIP LOCK] Preserved frozen pre-tip lines for live/final {game_id}")
                continue
            elif not (ts_od and ts_od.get("closing_home_sp") is not None):
                continue
            else:
                # Backfill missed-window started game from theScore's frozen closing receipt ONLY
                mkt = extract_consensus_markets([], home_full, away_full, ts_odds=ts_od)
                if not mkt:
                    continue
                print(f"[theScore Closing Backfill] Captured missed-window closing receipt for {game_id}")
        else:
            mkt = extract_consensus_markets(og.get("bookmakers"), home_full, away_full, ts_odds=ts_od)
            if not mkt:
                continue

        # Zero-Request First-Seen Opener Lock: preserve first-seen spread/total across 4-hour scrapes
        # whenever theScore's bulk list endpoint returns timestamped_odds: []!
        prev_g = old_games_by_id.get(game_id) or {}
        prev_snap = (old_ledger_by_id.get(game_id) or {}).get("pre_tip_snapshot") or {}
        if mkt.get("open_home_sp") is None:
            prior_open_sp = prev_g.get("open_home_sp")
            if prior_open_sp is None:
                prior_open_sp = prev_snap.get("open_home_sp")
            if prior_open_sp is None:
                prior_open_sp = (prev_g.get("v250_model") or {}).get("vegas_home_sp")
            if prior_open_sp is None:
                prior_open_sp = prev_snap.get("vegas_home_sp")
            mkt["open_home_sp"] = float(prior_open_sp) if prior_open_sp is not None else float(mkt["home_spread"])
            mkt["spread_steam_home"] = round(float(mkt["home_spread"]) - float(mkt["open_home_sp"]), 1)
        if mkt.get("open_tot") is None:
            prior_open_tot = prev_g.get("open_tot")
            if prior_open_tot is None:
                prior_open_tot = prev_snap.get("open_tot")
            if prior_open_tot is None:
                prior_open_tot = (prev_g.get("v250_model") or {}).get("vegas_tot")
            if prior_open_tot is None:
                prior_open_tot = prev_snap.get("vegas_tot")
            mkt["open_tot"] = float(prior_open_tot) if prior_open_tot is not None else float(mkt["total"])
            mkt["total_steam"] = round(float(mkt["total"]) - float(mkt["open_tot"]), 1)

        if mkt.get("open_home_sp") is not None:
            steam_matched_cnt += 1

        # Location-Synced Venue & Neutral-Site Resolution
        v_info = ncaab.resolve_hoops_venue(espn_ev, home_code, home_team_meta=hm_state)
        is_neutral = bool(v_info["neutral_site"])

        ncaab.ensure_team_campus_geo(am_state)
        ncaab.ensure_team_campus_geo(hm_state)
        a_lat = (am_state or {}).get("home_lat", 39.50)
        a_lon = (am_state or {}).get("home_lon", -86.15)
        a_elev = (am_state or {}).get("home_elev_m", 180)
        a_tz = (am_state or {}).get("home_tz", -5)
        h_lat = (hm_state or {}).get("home_lat", v_info["lat"])
        h_lon = (hm_state or {}).get("home_lon", v_info["lon"])
        h_elev = (hm_state or {}).get("home_elev_m", v_info["elev_m"])
        h_tz = (hm_state or {}).get("home_tz", v_info["tz"])

        away_miles = ncaab.calc_haversine_miles(a_lat, a_lon, v_info["lat"], v_info["lon"])
        home_miles = ncaab.calc_haversine_miles(h_lat, h_lon, v_info["lat"], v_info["lon"]) if is_neutral else 0.0
        away_tz_shift = v_info["tz"] - a_tz
        home_tz_shift = (v_info["tz"] - h_tz) if is_neutral else 0

        a_b2b, a_g4, a_rest = compute_recent_load((am_state or {}).get("recent_play_dates", []), commence_str)
        h_b2b, h_g4, h_rest = compute_recent_load((hm_state or {}).get("recent_play_dates", []), commence_str)
        rest_diff = h_rest - a_rest

        tipoff_local_hour = 19
        if comm_dt:
            tipoff_local_hour = (comm_dt + timedelta(hours=v_info["tz"])).hour

        env_payload = {
            "elevation_m": v_info["elev_m"],
            "venue_name": v_info["venue_name"],
            "venue_city": v_info["venue_city"],
            "venue_state": v_info["venue_state"],
            "sightline_type": v_info["sightline_type"],
            "neutral_site": is_neutral,
        }
        circ_payload = {
            "away_travel_miles": away_miles,
            "home_travel_miles": home_miles,
            "away_tz_shift": away_tz_shift,
            "home_tz_shift": home_tz_shift,
            "away_elev_m": a_elev,
            "home_elev_m": h_elev,
            "away_is_b2b": a_b2b,
            "home_is_b2b": h_b2b,
            "away_games_in_4_days": a_g4,
            "home_games_in_4_days": h_g4,
            "rest_differential_days": rest_diff,
        }

        post_regime = (espn_ev or {}).get("postseason_regime") or ncaab.classify_hoops_postseason("", 2, date_iso)[0]
        post_round = (espn_ev or {}).get("tournament_round") or ""
        ev = ncaab.evaluate_ncaab_game(
            ncaab_state, away_code, home_code,
            mkt["home_spread"], mkt["total"],
            env_payload, circ_payload, v_info,
            away_name=eval_away_name, home_name=eval_home_name,
            tipoff_local_hour=tipoff_local_hour,
            postseason_regime=post_regime,
        )

        # Unrated-team & Blind-Spot ML Quarantine Guard: if either team failed D-I rating match (games_played == 0),
        # force DIVERGENCE quarantine across Spread, Total, AND Moneyline so phantom edges never trigger SMASH or RAW DOG!
        unrated_team_alert = bool(
            int((ev["home_tel"] or {}).get("games_played") or 0) == 0
            or int((ev["away_tel"] or {}).get("games_played") or 0) == 0
        )
        if unrated_team_alert:
            ev["divergence_quarantined"] = True
            ev["tot_divergence_quarantined"] = True
            ev["sp_tier"] = "DIVERGENCE"
            ev["tot_tier"] = "DIVERGENCE"
            ev["conv_priority"] = 0.0
            ev["tot_priority"] = 0.0
        ml_quarantined = bool(unrated_team_alert or ev.get("divergence_quarantined"))

        # Build props_board matching app_controller.js HoopsState v268.7 1:1 (Block 3 + Auto Postseason + Steam + ML Quarantine)
        sp_opp_badge = "DIVERGENCE" if ev.get("divergence_quarantined") else ("PASS" if (ev["sp_tier"] == "SMASH" and ev["conv_tier"] in ("TIER_A_X7", "TIER_B_X10", "TIER_C_X1")) else "TOO_CLOSE")
        open_home_sp = mkt.get("open_home_sp")
        open_tot = mkt.get("open_tot")
        props_board = [
            {
                "player": f"{home_code} Spread ({mkt['home_spread']:+.1f})",
                "team": home_code, "market_type": "spread", "is_home_spread": True, "is_away_player": False,
                "base_line": mkt["home_spread"], "open_line": open_home_sp,
                "base_odds_over": mkt["home_spread_odds"], "base_odds_under": mkt["away_spread_odds"],
                "tier_badge": ev["sp_tier"] if ev["pick_home"] else sp_opp_badge,
                "divergence_quarantined": ev["divergence_quarantined"],
                "conv_tier": ev["conv_tier"] if ev["pick_home"] else "",
                "conv_label": ev["conv_label"] if ev["pick_home"] else "",
                "conv_priority": ev["conv_priority"] if ev["pick_home"] else 0.0,
                "hot_streak_veto": ev["hot_streak_veto"] if ev["pick_home"] else False,
            },
            {
                "player": f"{away_code} Spread ({-mkt['home_spread']:+.1f})",
                "team": away_code, "market_type": "spread", "is_home_spread": False, "is_away_player": True,
                "base_line": -mkt["home_spread"], "open_line": (-open_home_sp if open_home_sp is not None else None),
                "base_odds_over": mkt["away_spread_odds"], "base_odds_under": mkt["home_spread_odds"],
                "tier_badge": ev["sp_tier"] if (not ev["pick_home"]) else sp_opp_badge,
                "divergence_quarantined": ev["divergence_quarantined"],
                "conv_tier": ev["conv_tier"] if (not ev["pick_home"]) else "",
                "conv_label": ev["conv_label"] if (not ev["pick_home"]) else "",
                "conv_priority": ev["conv_priority"] if (not ev["pick_home"]) else 0.0,
                "hot_streak_veto": ev["hot_streak_veto"] if (not ev["pick_home"]) else False,
            },
            {
                "player": f"{away_code}@{home_code} Total ({ev['tot_dir']} {mkt['total']})",
                "team": home_code, "market_type": "total", "is_away_player": False,
                "base_line": mkt["total"], "open_line": open_tot,
                "base_odds_over": mkt["over_odds"], "base_odds_under": mkt["under_odds"],
                "tier_badge": ev["tot_tier"],
                "divergence_quarantined": ev["tot_divergence_quarantined"],
                "conv_tier": "TOT_SMASH" if ev["tot_tier"] == "SMASH" else "",
                "conv_label": ev["tot_trigger_label"],
                "conv_priority": ev["tot_priority"],
            },
        ]
        if mkt["home_ml"] is not None and mkt["away_ml"] is not None:
            props_board.append({
                "player": f"{home_code} ML ({mkt['home_ml']:+d})",
                "team": home_code, "market_type": "moneyline", "is_away_player": False,
                "base_line": 0.0, "base_odds_over": mkt["home_ml"], "base_odds_under": mkt["away_ml"],
                "is_underdog": mkt["home_ml"] > 0,
                "divergence_quarantined": ml_quarantined,
                "tier_badge": "DIVERGENCE" if ml_quarantined else "",
            })
            props_board.append({
                "player": f"{away_code} ML ({mkt['away_ml']:+d})",
                "team": away_code, "market_type": "moneyline", "is_away_player": True,
                "base_line": 0.0, "base_odds_over": mkt["away_ml"], "base_odds_under": mkt["home_ml"],
                "is_underdog": mkt["away_ml"] > 0,
                "divergence_quarantined": ml_quarantined,
                "tier_badge": "DIVERGENCE" if ml_quarantined else "",
            })

        ht, at = ev["home_tel"], ev["away_tel"]
        games_slate.append({
            "game_id": game_id,
            "league": "NCAAB",
            "away_team": away_code, "home_team": home_code,
            "away_full_name": eval_away_name, "home_full_name": eval_home_name,
            "unrated_team_alert": unrated_team_alert,
            "commence_time": commence_str,
            "tipoff_local_hour": tipoff_local_hour,
            "neutral_site": is_neutral,
            "postseason_regime": post_regime,
            "tournament_round": post_round,
            "odds_source": mkt.get("odds_source", ""),
            "open_home_sp": open_home_sp,
            "open_tot": open_tot,
            "spread_steam_home": mkt.get("spread_steam_home", 0.0),
            "total_steam": mkt.get("total_steam", 0.0),
            "venue_name": v_info["venue_name"],
            "venue_city": v_info["venue_city"],
            "venue_state": v_info["venue_state"],
            "venue_lat": v_info["lat"],
            "venue_lon": v_info["lon"],
            "venue_elev_m": v_info["elev_m"],
            "sightline_type": v_info["sightline_type"],
            "is_top25": ev["is_top25"],
            "home_conf": ht.get("conference", ""),
            "away_conf": at.get("conference", ""),
            "environmental_payload": env_payload,
            "circadian_payload": circ_payload,
            "team_telemetry": {
                "home": {
                    "games_played": ht.get("games_played", 0),
                    "adj_o": ht["adj_o"], "adj_d": ht["adj_d"], "net_rtg": ht["net_rtg"],
                    "rating_100": ht.get("rating_100", 50.0), "power_rank": ht.get("power_rank", 180),
                    "poll_rank": ht.get("poll_rank"), "conference": ht.get("conference", ""),
                    "pace_poss": ht["pace_poss"], "off_sec_poss": ht.get("off_sec_poss", 17.5), "def_sec_poss": ht.get("def_sec_poss", 17.5),
                    "stl_pct": ht["stl_pct"], "blk_pct": ht["blk_pct"],
                    "net_tov_pct": ht["net_tov_pct"], "ft_pct": ht["ft_pct"], "ftr": ht["ftr"],
                    "clutch_ft_pct": ht.get("clutch_ft_pct", ht["ft_pct"]), "clutch_fta": ht.get("clutch_fta", 0),
                    "clutch_margin": ht.get("clutch_margin", 0.0), "clutch_tov": ht.get("clutch_tov", 0.0), "h2_surge": ht.get("h2_surge", 0.0),
                    "def_style": ht.get("def_style", "BALANCED"),
                    "is_pressure_def": ht.get("is_pressure_def", False), "is_zone_def": ht.get("is_zone_def", False),
                    "vs_press": ht.get("vs_press", 0.0), "vs_zone": ht.get("vs_zone", 0.0),
                    "oreb_pct": ht["oreb_pct"], "dreb_pct": ht["dreb_pct"],
                    "bench_min_pct": ht["bench_min_pct"],
                    "active_win_streak": ht.get("active_win_streak", 0), "signed_streak": ht.get("signed_streak", 0),
                    "star_injury_delta": ht.get("star_injury_delta", 0.0),
                    "hc_changed": ht.get("hc_changed", False), "star_out_lock": ht.get("star_out_lock", False),
                },
                "away": {
                    "games_played": at.get("games_played", 0),
                    "adj_o": at["adj_o"], "adj_d": at["adj_d"], "net_rtg": at["net_rtg"],
                    "rating_100": at.get("rating_100", 50.0), "power_rank": at.get("power_rank", 180),
                    "poll_rank": at.get("poll_rank"), "conference": at.get("conference", ""),
                    "pace_poss": at["pace_poss"], "off_sec_poss": at.get("off_sec_poss", 17.5), "def_sec_poss": at.get("def_sec_poss", 17.5),
                    "stl_pct": at["stl_pct"], "blk_pct": at["blk_pct"],
                    "net_tov_pct": at["net_tov_pct"], "ft_pct": at["ft_pct"], "ftr": at["ftr"],
                    "clutch_ft_pct": at.get("clutch_ft_pct", at["ft_pct"]), "clutch_fta": at.get("clutch_fta", 0),
                    "clutch_margin": at.get("clutch_margin", 0.0), "clutch_tov": at.get("clutch_tov", 0.0), "h2_surge": at.get("h2_surge", 0.0),
                    "def_style": at.get("def_style", "BALANCED"),
                    "is_pressure_def": at.get("is_pressure_def", False), "is_zone_def": at.get("is_zone_def", False),
                    "vs_press": at.get("vs_press", 0.0), "vs_zone": at.get("vs_zone", 0.0),
                    "oreb_pct": at["oreb_pct"], "dreb_pct": at["dreb_pct"],
                    "bench_min_pct": at["bench_min_pct"],
                    "active_win_streak": at.get("active_win_streak", 0), "signed_streak": at.get("signed_streak", 0),
                    "star_injury_delta": at.get("star_injury_delta", 0.0),
                    "hc_changed": at.get("hc_changed", False), "star_out_lock": at.get("star_out_lock", False),
                },
            },
            "v250_model": {
                "postseason_regime": ev["postseason_regime"],
                "fair_home_sp": ev["fair_home_sp"], "fair_home_bd": ev["fair_home_bd"],
                "vegas_home_sp": ev["vegas_home_sp"], "fair_tot": ev["fair_tot"],
                "fair_tot_bd": ev["fair_tot_bd"], "vegas_tot": ev["vegas_tot"],
                "lg_ppp100": ev["lg_ppp100"], "lg_pace": ev["lg_pace"], "lg_sec": ev["lg_sec"],
                "proj_poss": ev["proj_poss"], "poss_asym": ev["poss_asym"], "slow_pace": ev["slow_pace"],
                "pick_home": ev["pick_home"], "pick_team": ev["pick_team"], "pick_line": ev["pick_line"],
                "pick_fair": ev["pick_fair"], "sp_win_prob": ev["sp_win_prob"], "sp_ev_pct": ev["sp_ev_pct"],
                "sp_tier": ev["sp_tier"], "conv_tier": ev["conv_tier"], "conv_label": ev["conv_label"],
                "conv_priority": ev["conv_priority"], "hot_streak_veto": ev["hot_streak_veto"],
                "pz_edge_home": ev["pz_edge_home"], "is_mature": ev["is_mature"], "min_gp": ev["min_gp"],
                "tot_dir": ev["tot_dir"], "tot_win_prob": ev["tot_win_prob"],
                "tot_ev_pct": ev["tot_ev_pct"], "tot_tier": ev["tot_tier"],
                "tot_trigger_label": ev["tot_trigger_label"], "tot_priority": ev["tot_priority"],
                "safe_cushion": ev["safe_cushion"],
            },
            "props_board": props_board,
        })

    # Assign Flagship 5-Pack & Porky's Fades by VERIFIED BLOCK 3 + AUTO POSTSEASON PRIORITY (v336.5)
    cands = []
    porkys_by_gid = {}
    for g in games_slate:
        vm = g["v250_model"]
        sp_prio = float(vm.get("conv_priority", 0.0) or 0.0)
        tot_prio = float(vm.get("tot_priority", 0.0) or 0.0)
        if vm["sp_tier"] == "SMASH" and sp_prio >= 100.0 and abs(vm["pick_line"]) <= BLOWOUT_SMASH_CAP:
            cands.append((sp_prio, g["game_id"], "spread"))
            opp_prob = 1.0 - vm["sp_win_prob"]
            opp_ev = ncaab.calc_ev_and_kelly(opp_prob, -110)["ev_pct"]
            if opp_ev <= PASS_EV_CUTOFF or vm.get("conv_tier") in ("TIER_A_X7", "TIER_C_X1"):
                trap_team = g["away_team"] if vm["pick_home"] else g["home_team"]
                porkys_by_gid[g["game_id"]] = {
                    "trap_label": f"{trap_team} {-vm['pick_line']:+.1f}",
                    "trap_line": -vm["pick_line"],
                    "trap_ev_pct": min(opp_ev, -19.5),
                }
        if vm["tot_tier"] == "SMASH" and tot_prio >= 180.0:
            cands.append((tot_prio, g["game_id"], "total"))

    # Rank top-5 Porky's traps into 3-Pick Core (Day-Shift Trap #1-3) + 2-Pick Flex
    ranked_porkys = sorted(porkys_by_gid.items(), key=lambda kv: float(kv[1].get("trap_ev_pct", 0.0)))
    porkys_by_gid = {}
    for p_idx, (pgid, pval) in enumerate(ranked_porkys[:5], 1):
        pval = dict(pval)
        pval["porkys_slot"] = f"DAY-SHIFT TRAP #{p_idx}" if p_idx <= 3 else f"KEEP IT IN YOUR PANTS #{p_idx}"
        pval["is_core_three"] = (p_idx <= 3)
        porkys_by_gid[pgid] = pval

    cands.sort(key=lambda x: x[0], reverse=True)
    flagship_slots = {}
    used_g, sp_n, tot_n, slot_i = set(), 0, 0, 0
    has_post = any(g.get("postseason_regime", "REGULAR") != "REGULAR" for g in games_slate)
    tot_cap = 3 if has_post else 2
    for prio_v, gid, mk in cands:
        if slot_i >= 5:
            break
        if gid in used_g:
            continue
        if mk == "spread" and sp_n >= 4:
            continue
        if mk == "total" and tot_n >= tot_cap:
            continue
        slot_i += 1
        used_g.add(gid)
        lbl = f"MÉNAGE À TROIS #{slot_i}" if slot_i <= 3 else f"5-PACK FLEX #{slot_i}"
        flagship_slots.setdefault(gid, {})[f"{mk}_slot"] = lbl
        if mk == "spread": sp_n += 1
        else: tot_n += 1

    updated_ledger = update_and_grade_hoops_ledger(
        old_payload.get("historical_ledger"), games_slate, espn_lookup, ts_lookup, now_utc, flagship_slots, porkys_by_gid
    )
    ncaab.save_venue_cache()

    return {
        "slate_info": {
            "league": "NCAAB",
            "season": season_yr,
            "last_updated": now_iso,
            "telemetry_version": "v336.5_ncaab_thescore_clv_postseason",
            "odds_api_key_slot": key_slot,
            "odds_api_credits_remaining": credits_rem,
            "thescore_events_synced": ts_stats.get("events_with_odds", 0),
            "thescore_open_close_matched": steam_matched_cnt,
            "teams_rated": len(ncaab_state["ranked"]),
            "pbp_games_loaded": ncaab_state.get("pbp_games_loaded", 0),
            "games_active": len(games_slate),
            "ranked_teams": ncaab_state["ranked_names"],
        },
        "games": games_slate,
        "historical_ledger": updated_ledger,
    }


def write_atomic_json(payload, filepath=HOOPS_DATA_FILE):
    tmp = f"{filepath}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    os.replace(tmp, filepath)


def main():
    parser = argparse.ArgumentParser(description="DixPix Men's CBB Isolated Live Scraper (v336.5 — theScore + Postseason)")
    parser.add_argument("--once", action="store_true", help="Run a single scrape/grade pass and exit (default for GitHub Actions).")
    parser.add_argument("--daemon", action="store_true", help="Run continuously every 4 hours.")
    args = parser.parse_args()

    if args.daemon:
        print("=========================================================")
        print(" DIXPIX MEN'S CBB ENGINE — ISOLATED HOOPS DAEMON (v336.5)")
        print(f" Target Feed: ./{HOOPS_DATA_FILE} | Cadence: {POLL_INTERVAL_SECONDS}s")
        print("=========================================================")
        while True:
            try:
                payload = build_hoops_payload()
                write_atomic_json(payload)
                si = payload["slate_info"]
                print(f"[SUCCESS] Wrote {HOOPS_DATA_FILE}: {si['games_active']} active games | {si['teams_rated']} D-I teams | Key: {si['odds_api_key_slot']} ({si['odds_api_credits_remaining']}) | theScore: {si['thescore_events_synced']}g ({si['thescore_open_close_matched']} w/steam)")
            except Exception as e:
                print(f"[ERROR] Hoops daemon pass failed: {e}")
            time.sleep(POLL_INTERVAL_SECONDS)
    else:
        payload = build_hoops_payload()
        write_atomic_json(payload)
        si = payload["slate_info"]
        print(f"[SUCCESS] Wrote {HOOPS_DATA_FILE}: {si['games_active']} active games | {si['teams_rated']} D-I teams | Key: {si['odds_api_key_slot']} ({si['odds_api_credits_remaining']}) | theScore: {si['thescore_events_synced']}g ({si['thescore_open_close_matched']} w/steam)")


if __name__ == "__main__":
    main()
