#!/usr/bin/env python3
"""
DIXPIX MEN'S COLLEGE BASKETBALL (NCAAB) — ISOLATED LIVE SCRAPER & AUTO-GRADER (v338.3 — PER-GAME ENGINE VERSIONING + LOCK INTEGRITY + LIVING META-GATE SHADOW + CENTERED 55/45 TEMPO + OOS PLATT + UNIFIED RECEIPT PARITY + 4-SOURCE MEN'S CBB BREAKING WIRE (ESPN INJ + PER-TEAM NEWS + GOOGLE NEWS RSS + ACTIVE CLEARED + MARKET-SANITY STAR GUARD) + T-3M PRE-TIP CARD & LEDGER LOCK FIREWALL + PRESERVED PRE-TIP LOCK TIMESTAMPS + POSTED-TO-CLOSE CLV + SWEET-SPOT MENAGE CURATION + GWR/FLOI ALIASES + FEED-GHOST PURGE + ZERO-BLEED SPORT FIREWALL + AUTO ROSTER TRANSACTIONS/INCOMING RETURNS + UNIFIED 6-PACK + TIGHTENED BLOCK 3 + FIB NET-REPLACEMENT)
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
     locks Flagship 6-Pack & Porky's 6-Pack Fades, auto-grades finals into all 7 Ledger Vaults, and writes
     ./hoops_data.json atomically.
"""

import argparse
import html
import json
import math
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import requests

import ncaab_core_engine as ncaab

try:
    import why_engine as why_eng
    HAS_WHY_ENGINE = True
except Exception as _why_err:
    why_eng = None
    HAS_WHY_ENGINE = False
    print(f"[WHY Engine Notice] why_engine unavailable ({_why_err}); client fallback remains active.")

try:
    import davinci_calibrator as dv_cal
    HAS_DV_CAL = True
except Exception as _dv_cal_err:
    dv_cal = None
    HAS_DV_CAL = False
    print(f"[DaVinci Calibrator Notice] davinci_calibrator unavailable ({_dv_cal_err}); live baseline slopes active.")

try:
    import living_meta_gate as living_gate
    HAS_LIVING_GATE = True
except Exception as _lg_err:
    living_gate = None
    HAS_LIVING_GATE = False
    print(f"[Living Meta-Gate Notice] living_meta_gate unavailable ({_lg_err}); shadow Layer-2 skipped.")

HOOPS_DATA_FILE = "hoops_data.json"
ROSTER_OVERRIDES_FILE = "hoops_roster_overrides.json"
POLL_INTERVAL_SECONDS = 14400  # 4 hours in --daemon mode

ODDS_API_KEYS = [
    ("KEY_1", os.environ.get("DIXPIX_ODDS_API_KEY", "").strip()),
    ("KEY_2", os.environ.get("DIXPIX_ODDS_API_KEY_2", "").strip()),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixHoopsScraper/336.8",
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
PRE_TIP_LOCK_LEAD_MINUTES = 3  # Freeze cards & ledger receipts 3 min before scheduled tip-off


def _is_inside_tip_lock_window(comm_dt, ref_utc=None):
    """True once live UTC wall-clock reaches T - PRE_TIP_LOCK_LEAD_MINUTES before tip-off."""
    if not comm_dt:
        return False
    now_chk = datetime.now(timezone.utc)
    if ref_utc and ref_utc > now_chk:
        now_chk = ref_utc
    return now_chk >= (comm_dt - timedelta(minutes=PRE_TIP_LOCK_LEAD_MINUTES))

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
    "GWR": "GW", "GWU": "GW", "FLOI": "FIU", "FIUP": "FIU",
}

_SCRAPER_SAINT_NEXT = {
    "john", "johns", "joseph", "josephs", "mary", "marys", "louis", "bonaventure",
    "peter", "peters", "thomas", "francis", "stephen", "charles", "elizabeth",
    "clair", "cloud", "edward", "leo", "rose", "xavier", "martin", "anselm",
}

_STOP_NAME_TOKENS = {"university", "college", "of", "the", "at", "and", "&"}


def normalize_utc_iso(raw_ts, fallback_date_iso=""):
    """Normalizes ISO-8601, RFC-2822 (theScore: 'Sat, 19 Dec 2026 18:00:00 -0000'), and legacy
    truncated strings ('Sat, 19 Dec 2026 18Z') into strict UTC 'YYYY-MM-DDTHH:MM:SSZ'.
    Prevents malformed game_id suffixes like 'Sat, 19 De' permanently."""
    s = str(raw_ts or "").strip()
    if s:
        m_iso = re.match(r"^(\d{4}-\d{2}-\d{2})[T ](\d{2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?(Z|[+-]\d{2}:?\d{2})?$", s)
        if m_iso:
            d_part, hh, mm, ss, tz_part = m_iso.group(1), m_iso.group(2), m_iso.group(3), m_iso.group(4) or "00", m_iso.group(5) or "Z"
            iso_norm = f"{d_part}T{hh}:{mm}:{ss}" + ("+00:00" if tz_part == "Z" else (tz_part[:3] + ":" + tz_part[3:] if len(tz_part) == 5 else tz_part))
            try:
                dt = datetime.fromisoformat(iso_norm).astimezone(timezone.utc)
                return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            except Exception:
                return f"{d_part}T{hh}:{mm}:{ss}Z"
        try:
            dt = parsedate_to_datetime(s)
            if dt is not None:
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                else:
                    dt = dt.astimezone(timezone.utc)
                return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
        except Exception:
            pass
        m_trunc = re.match(r"^[A-Za-z]{3},?\s+(\d{1,2})\s+([A-Za-z]{3})\s+(\d{4})(?:\s+(\d{1,2})(?::(\d{2}))?)?", s)
        if m_trunc:
            day_i, mon_s, yr_s = int(m_trunc.group(1)), m_trunc.group(2).title(), int(m_trunc.group(3))
            hh_i = int(m_trunc.group(4) or 0)
            mm_i = int(m_trunc.group(5) or 0)
            try:
                dt = datetime.strptime(f"{yr_s}-{mon_s}-{day_i:02d} {hh_i:02d}:{mm_i:02d}:00", "%Y-%b-%d %H:%M:%S").replace(tzinfo=timezone.utc)
                return dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            except Exception:
                pass
        if re.match(r"^\d{4}-\d{2}-\d{2}$", s):
            return f"{s}T00:00:00Z"

    fb = str(fallback_date_iso or "").strip()[:10]
    if re.match(r"^\d{4}-\d{2}-\d{2}$", fb):
        return f"{fb}T00:00:00Z"
    return ""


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
    s = re.sub(r"^gw\b", "george washington", s)
    s = re.sub(r"^florida\s+int\s*l\b", "fiu", s)
    s = re.sub(r"^florida\s+international\b", "fiu", s)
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


def _extract_thescore_final_scores(ev):
    """Extracts (home_score, away_score, is_final) from a theScore event (box_score.score or top-level)."""
    if not isinstance(ev, dict):
        return None, None, False
    st = str(ev.get("event_status") or ev.get("status") or "").strip().lower()
    is_final = st in ("final", "completed", "post", "final_ot") or st.startswith("final")
    if not is_final:
        return None, None, False
    bs = ev.get("box_score") or {}
    sc = bs.get("score") if isinstance(bs, dict) else {}
    h_sc = a_sc = None
    if isinstance(sc, dict):
        h_blk = sc.get("home")
        a_blk = sc.get("away")
        if isinstance(h_blk, dict):
            h_sc = ncaab.fval(h_blk, "score", "total", "points")
        elif h_blk is not None:
            h_sc = ncaab.fval({"v": h_blk}, "v")
        if isinstance(a_blk, dict):
            a_sc = ncaab.fval(a_blk, "score", "total", "points")
        elif a_blk is not None:
            a_sc = ncaab.fval({"v": a_blk}, "v")
    if h_sc is None or a_sc is None:
        h_sc = ncaab.fval(ev, "home_score", "home_team_score")
        a_sc = ncaab.fval(ev, "away_score", "away_team_score")
    if h_sc is None or a_sc is None:
        return None, None, False
    hi, ai = int(round(h_sc)), int(round(a_sc))
    if hi <= 0 and ai <= 0:
        return None, None, False
    return hi, ai, True


def fetch_thescore_hoops_odds(now_utc=None, days_back=4, days_forward=3):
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

    ts_lookup = {"__finals__": {}}
    ts_pregame_games = []
    seen_ids = set()
    ev_total = 0
    ev_odds = 0
    ev_open_close = 0
    ev_finals = 0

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

                h_obj = ev.get("home_team") or {}
                a_obj = ev.get("away_team") or {}
                h_ab = canon_hoops_code(h_obj.get("abbreviation"))
                a_ab = canon_hoops_code(a_obj.get("abbreviation"))
                h_full = str(h_obj.get("full_name") or h_obj.get("name") or h_ab).strip()
                a_full = str(a_obj.get("full_name") or a_obj.get("name") or a_ab).strip()

                raw_gd = str(ev.get("game_date") or "").strip()
                commence_iso = normalize_utc_iso(raw_gd, fallback_date_iso=day_iso)
                ev_day_iso = commence_iso[:10] if len(commence_iso) >= 10 else day_iso

                h_nks = {ncaab.norm_hoops_name(h_obj.get(k)) for k in ("full_name", "name", "medium_name", "short_name") if h_obj.get(k)}
                a_nks = {ncaab.norm_hoops_name(a_obj.get(k)) for k in ("full_name", "name", "medium_name", "short_name") if a_obj.get(k)}
                h_nks |= _team_name_variants(h_full, str(h_obj.get("short_name") or ""), str(h_obj.get("location") or ""))
                a_nks |= _team_name_variants(a_full, str(a_obj.get("short_name") or ""), str(a_obj.get("location") or ""))
                h_nks.discard(""); a_nks.discard("")

                d_dt = datetime.strptime(ev_day_iso, "%Y-%m-%d").date()
                day_keys = [
                    ev_day_iso,
                    (d_dt - timedelta(days=1)).strftime("%Y-%m-%d"),
                    (d_dt + timedelta(days=1)).strftime("%Y-%m-%d"),
                ]

                # Index final scores into ts_lookup["__finals__"] even if odds already cleared!
                fh_sc, fa_sc, is_fin = _extract_thescore_final_scores(ev)
                if is_fin:
                    ev_finals += 1
                    f_rec = {
                        "event_id": f"ts_{eid}", "commence_time": commence_iso, "date_iso": ev_day_iso,
                        "state": "post", "completed": True,
                        "home_code": h_ab, "away_code": a_ab, "home_full": h_full, "away_full": a_full,
                        "home_score": fh_sc, "away_score": fa_sc, "swapped": False, "source": "thescore",
                    }
                    f_rev = dict(f_rec)
                    f_rev.update({
                        "home_code": a_ab, "away_code": h_ab, "home_full": a_full, "away_full": h_full,
                        "home_score": fa_sc, "away_score": fh_sc, "swapped": True,
                    })
                    f_idx = ts_lookup["__finals__"]
                    for dk in day_keys:
                        if a_ab and h_ab:
                            f_idx.setdefault(f"{dk}|code:{a_ab}__{h_ab}", f_rec)
                            f_idx.setdefault(f"{dk}|code:{h_ab}__{a_ab}", f_rev)
                        for an in a_nks:
                            for hn in h_nks:
                                f_idx.setdefault(f"{dk}|name:{an}__{hn}", f_rec)
                                f_idx.setdefault(f"{dk}|name:{hn}__{an}", f_rev)

                od = parse_thescore_event_odds(ev)
                if not od:
                    continue
                ev_odds += 1
                if od.get("open_home_sp") is not None and od.get("home_spread") is not None:
                    ev_open_close += 1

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

    stats = {"events_total": ev_total, "events_with_odds": ev_odds, "open_close_pairs": ev_open_close, "events_final": ev_finals}
    print(f"[theScore - NCAAB] Synced {ev_total} events ({ev_odds} w/odds, {ev_finals} FINAL w/scores, {ev_open_close} w/Open->Current history)", flush=True)
    return ts_lookup, ts_pregame_games, stats


def lookup_thescore_hoops_odds(ts_lookup, date_iso, away_code, home_code, away_full="", home_full=""):
    """Unordered theScore odds lookup with +/-1d tolerance and automatic neutral-site spread/ML flip."""
    if not ts_lookup:
        return None
    dt_s = str(date_iso or "")[:10]
    valid_dt = bool(re.match(r"^\d{4}-\d{2}-\d{2}$", dt_s))
    ac = canon_hoops_code(away_code)
    hc = canon_hoops_code(home_code)
    a_vars = _team_name_variants(away_full)
    h_vars = _team_name_variants(home_full)
    an = ncaab.norm_hoops_name(away_full)
    hn = ncaab.norm_hoops_name(home_full)
    if an: a_vars.add(an)
    if hn: h_vars.add(hn)

    prefixes = [dt_s] if valid_dt else ["any"]
    for pref in prefixes:
        if a_vars and h_vars:
            for av in a_vars:
                for hv in h_vars:
                    hit = ts_lookup.get(f"{pref}|name:{av}__{hv}")
                    if hit:
                        return hit
        if ac and hc:
            hit = ts_lookup.get(f"{pref}|code:{ac}__{hc}")
            if hit:
                return hit
    return None


def lookup_thescore_hoops_final(ts_lookup, date_iso, away_code, home_code, away_full="", home_full=""):
    """Fallback final-score lookup from theScore's already-fetched events whenever ESPN fails/blocks."""
    f_idx = (ts_lookup or {}).get("__finals__") if isinstance(ts_lookup, dict) else None
    if not f_idx:
        return None
    dt_s = normalize_utc_iso(date_iso)[:10] if date_iso else ""
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", dt_s):
        return None
    ac = canon_hoops_code(away_code)
    hc = canon_hoops_code(home_code)
    a_vars = _team_name_variants(away_full)
    h_vars = _team_name_variants(home_full)
    for av in a_vars:
        for hv in h_vars:
            hit = f_idx.get(f"{dt_s}|name:{av}__{hv}")
            if hit:
                return hit
    if ac and hc:
        hit = f_idx.get(f"{dt_s}|code:{ac}__{hc}")
        if hit:
            return hit
    return None


# ==============================================================================
# 2. UNORDERED ESPN MBB SCOREBOARD, VENUE & SECONDARY FREE-ODDS FETCHERS
# ==============================================================================
def _parse_espn_american_ml(raw_val):
    if raw_val is None or raw_val == "":
        return None
    try:
        if isinstance(raw_val, str):
            s = raw_val.strip().upper()
            if s in ("EVEN", "EV", "PK"):
                return 100
            v = int(round(float(s.replace("+", ""))))
        else:
            v = int(round(float(raw_val)))
        return v if (100 <= abs(v) <= 100000) else None
    except Exception:
        return None


def _extract_espn_hoops_ml_pair(odds_list):
    """Extracts (home_ml, away_ml) from ESPN MBB scoreboard or Core Odds API items
    (supports flat homeTeamOdds.moneyLine AND nested moneyline.home.close/current/open.odds)."""
    if not odds_list or not isinstance(odds_list, list):
        return None, None

    def _prov_rank(od):
        prov = od.get("provider") or {}
        nm = str(prov.get("name") or prov.get("displayName") or "").lower()
        pid = str(prov.get("id") or "")
        if "draftkings" in nm or pid == "100":
            return 0
        if "espn" in nm or pid == "58":
            return 1
        if "fanduel" in nm:
            return 2
        if "betmgm" in nm or "mgm" in nm:
            return 3
        return 20

    def _nested_ml(ml_blk, side_key):
        s_obj = (ml_blk or {}).get(side_key) or {}
        if not isinstance(s_obj, dict):
            return None
        for sub_k in ("close", "current", "open"):
            sub = s_obj.get(sub_k)
            if isinstance(sub, dict):
                v = _parse_espn_american_ml(sub.get("odds") or sub.get("american") or sub.get("line"))
                if v is not None:
                    return v
        return _parse_espn_american_ml(s_obj.get("odds") or s_obj.get("moneyLine"))

    for od in sorted([x for x in odds_list if isinstance(x, dict)], key=_prov_rank):
        h_ml = _parse_espn_american_ml((od.get("homeTeamOdds") or {}).get("moneyLine"))
        a_ml = _parse_espn_american_ml((od.get("awayTeamOdds") or {}).get("moneyLine"))
        if h_ml is None or a_ml is None:
            ml_nested = od.get("moneyline") or {}
            if h_ml is None:
                h_ml = _nested_ml(ml_nested, "home")
            if a_ml is None:
                a_ml = _nested_ml(ml_nested, "away")
        if h_ml is not None and a_ml is not None:
            return h_ml, a_ml
    return None, None


def _fetch_espn_core_hoops_ml(event_id):
    """Queries ESPN's $0 Core Odds API for a single Men's CBB event's live moneyline pair."""
    if not event_id:
        return None, None
    url = f"https://sports.core.api.espn.com/v2/sports/basketball/leagues/mens-college-basketball/events/{event_id}/competitions/{event_id}/odds"
    try:
        r = requests.get(url, headers=THESCORE_HEADERS, timeout=6)
        if r.status_code == 200:
            items = (r.json() or {}).get("items") or []
            return _extract_espn_hoops_ml_pair(items)
    except Exception:
        pass
    return None, None


def _parse_espn_odds_list(odds_list, home_code, away_code):
    """Extracts home_spread, total, home_ml, away_ml from ESPN pickcenter/odds."""
    if not odds_list or not isinstance(odds_list, list):
        return None
    hc = canon_hoops_code(home_code)
    ac = canon_hoops_code(away_code)
    ml_h_best, ml_a_best = _extract_espn_hoops_ml_pair(odds_list)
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

        h_ml = _parse_espn_american_ml((od.get("homeTeamOdds") or {}).get("moneyLine")) or ml_h_best
        a_ml = _parse_espn_american_ml((od.get("awayTeamOdds") or {}).get("moneyLine")) or ml_a_best
        if sp is not None or ou is not None or (h_ml is not None and a_ml is not None):
            return {
                "home_spread": float(sp) if sp is not None else 0.0,
                "total": float(ou) if ou is not None else 144.5,
                "home_ml": int(h_ml) if h_ml is not None else None,
                "away_ml": int(a_ml) if a_ml is not None else None,
            }
    return None


def fetch_espn_hoops_events(now_utc=None, days_back=5, days_forward=3, extra_ymd_dates=None):
    """
    Pulls ESPN Men's CBB scoreboard one day at a time (groups=50&limit=400&dates=YYYYMMDD)
    across [today - days_back .. today + days_forward] PLUS any extra_ymd_dates belonging to
    ungraded LOCKED ledger entries, with 2-attempt retry per day and date-safe indexing.
    """
    ref = now_utc or datetime.now(timezone.utc)
    ymd_set = {(ref + timedelta(days=d)).strftime("%Y%m%d") for d in range(-days_back, days_forward + 1)}
    if extra_ymd_dates:
        for d_s in sorted(extra_ymd_dates)[:21]:
            if re.match(r"^\d{8}$", str(d_s)):
                ymd_set.add(str(d_s))
    ymd_list = sorted(ymd_set)
    lookup = {"__events__": []}
    free_odds_games = []
    seen_event_ids = set()

    espn_errors = []

    def _pull_day(ymd):
        urls = [
            f"https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=400&dates={ymd}",
            f"https://site.web.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=400&dates={ymd}",
        ]
        last_err = ""
        for u in urls:
            for attempt in range(2):
                try:
                    resp = requests.get(u, headers=THESCORE_HEADERS, timeout=14)
                    if resp.status_code == 200:
                        evs = resp.json().get("events") or []
                        if evs:
                            return ymd, evs, ""
                        last_err = "HTTP 200 (0 events)"
                    else:
                        last_err = f"HTTP {resp.status_code}"
                        if resp.status_code in (429, 500, 502, 503, 504):
                            time.sleep(0.6 * (attempt + 1))
                        else:
                            break
                except Exception as ex:
                    last_err = type(ex).__name__
                    time.sleep(0.4 * (attempt + 1))
        return ymd, [], last_err

    with ThreadPoolExecutor(max_workers=3) as pool:
        day_results = list(pool.map(_pull_day, ymd_list))

    espn_final_cnt = 0
    for ymd, events, err_s in day_results:
        if err_s and not events:
            espn_errors.append(f"{ymd}:{err_s}")
        for ev in events:
            eid = str(ev.get("id") or "").strip()
            if not eid or eid in seen_event_ids:
                continue
            seen_event_ids.add(eid)
            comps = ev.get("competitions") or []
            if not comps:
                continue
            c0 = comps[0]
            st_type = (c0.get("status") or {}).get("type") or (ev.get("status") or {}).get("type") or {}
            state = str(st_type.get("state") or "pre").lower()
            completed = bool(st_type.get("completed", False)) or (state == "post")
            if completed or state == "post":
                espn_final_cnt += 1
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
            commence_iso = normalize_utc_iso(c0.get("date") or ev.get("date") or "")
            ev_date_iso = commence_iso[:10] if len(commence_iso) >= 10 else ""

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

    err_txt = f" | Warnings: {espn_errors[:5]}" if espn_errors else ""
    print(f"[ESPN MBB Sync] Pulled {len(seen_event_ids)} events ({espn_final_cnt} FINAL) across {len(ymd_list)} dates{err_txt}", flush=True)
    return lookup, free_odds_games


def lookup_espn_hoops_event(espn_lookup, away_code, home_code, away_full="", home_full="", date_iso=""):
    """
    Multi-tier unordered ESPN MBB lookup with strict ±2-day date gating (prevents conference rematches
    from ever cross-grading older entries):
      1. Exact canonical name & mascot-stripped school variants on date (±1d indexed)
      2. Canonical & raw code pairs on date (±1d indexed)
      3. Full-event scan with token-overlap fallback (both teams >= 0.72 & date within ±2d)
    """
    if not espn_lookup:
        return None
    dt_norm = normalize_utc_iso(date_iso)[:10] if date_iso else ""
    target_date = None
    if dt_norm and re.match(r"^\d{4}-\d{2}-\d{2}$", dt_norm):
        try:
            target_date = datetime.strptime(dt_norm, "%Y-%m-%d").date()
        except ValueError:
            target_date = None

    prefixes = [dt_norm] if target_date else ["any"]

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
    if not ev_pairs:
        return None

    best_rec = None
    best_score = 0.0
    for base_rec, rev_rec in ev_pairs:
        if target_date and base_rec.get("date_iso"):
            try:
                ev_d = datetime.strptime(base_rec["date_iso"], "%Y-%m-%d").date()
                if abs((ev_d - target_date).days) > 2:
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


def check_hoops_odds_api_balances():
    """Zero-credit check of /v4/sports/ for KEY_1 and KEY_2 so both balances publish in slate_info."""
    out = {"key_1_remaining": None, "key_2_remaining": None}
    for slot_lbl, api_key in ODDS_API_KEYS:
        if not api_key or api_key == "PASTE_YOUR_API_KEY_HERE":
            continue
        try:
            r = requests.get(f"https://api.the-odds-api.com/v4/sports/?apiKey={api_key}", headers=HEADERS, timeout=8)
            rem = r.headers.get("x-requests-remaining")
            if rem is not None:
                out["key_1_remaining" if slot_lbl == "KEY_1" else "key_2_remaining"] = rem
        except Exception:
            pass
    print(f"[Odds API Balances (0 credits)] KEY_1: {out['key_1_remaining']} left | KEY_2: {out['key_2_remaining']} left", flush=True)
    return out


def backfill_hoops_moneylines_from_espn(games_list, espn_free_odds, espn_lookup):
    """$0 Men's CBB Moneyline Backfill (ESPN Scoreboard -> ESPN Core Odds API).
    Ensures Men's CBB Moneylines stay populated on THESCORE_FREE failover and --free-odds runs."""
    if not games_list:
        return games_list

    def _has_h2h(g):
        return any(m.get("key") == "h2h" for b in (g.get("bookmakers") or []) for m in (b.get("markets") or []))

    def _attach_h2h(g, h_ml, a_ml):
        bks = g.get("bookmakers") or []
        if not bks:
            return False
        bks[0].setdefault("markets", []).append({
            "key": "h2h",
            "outcomes": [
                {"name": g.get("home_team", ""), "price": int(h_ml)},
                {"name": g.get("away_team", ""), "price": int(a_ml)},
            ],
        })
        return True

    missing = [g for g in games_list if (g.get("bookmakers") and not _has_h2h(g))]
    if not missing:
        return games_list

    # Pass 1: Index moneylines already pulled from ESPN Scoreboard ($0)
    espn_ml_lk = {}
    for eg in (espn_free_odds or []):
        eh_full, ea_full = eg.get("home_team", ""), eg.get("away_team", "")
        h2h_m = next((m for b in (eg.get("bookmakers") or []) for m in (b.get("markets") or []) if m.get("key") == "h2h"), None)
        if not h2h_m:
            continue
        outs = h2h_m.get("outcomes") or []
        h_o = next((o for o in outs if o.get("name") == eh_full), None)
        a_o = next((o for o in outs if o.get("name") == ea_full), None)
        if not (h_o and a_o and h_o.get("price") is not None and a_o.get("price") is not None):
            continue
        h_px, a_px = int(h_o["price"]), int(a_o["price"])
        eh_c = canon_hoops_code(eg.get("home_code_hint", ""))
        ea_c = canon_hoops_code(eg.get("away_code_hint", ""))
        if ea_c and eh_c:
            espn_ml_lk[f"code:{ea_c}__{eh_c}"] = (h_px, a_px)
            espn_ml_lk.setdefault(f"code:{eh_c}__{ea_c}", (a_px, h_px))
        for av in _team_name_variants(ea_full):
            for hv in _team_name_variants(eh_full):
                espn_ml_lk[f"name:{av}__{hv}"] = (h_px, a_px)
                espn_ml_lk.setdefault(f"name:{hv}__{av}", (a_px, h_px))

    filled_sb = 0
    for g in missing:
        h_full, a_full = g.get("home_team", ""), g.get("away_team", "")
        hc = canon_hoops_code(g.get("home_code_hint", ""))
        ac = canon_hoops_code(g.get("away_code_hint", ""))
        hit = espn_ml_lk.get(f"code:{ac}__{hc}") if (ac and hc) else None
        if not hit:
            for av in _team_name_variants(a_full):
                for hv in _team_name_variants(h_full):
                    hit = espn_ml_lk.get(f"name:{av}__{hv}")
                    if hit:
                        break
                if hit:
                    break
        if hit and _attach_h2h(g, hit[0], hit[1]):
            filled_sb += 1

    # Pass 2: ESPN Core Odds API ($0 concurrent fetch for any remaining games missing h2h)
    core_tasks = []
    for g in missing:
        if _has_h2h(g):
            continue
        h_full, a_full = g.get("home_team", ""), g.get("away_team", "")
        hc = canon_hoops_code(g.get("home_code_hint") or make_fallback_code(h_full))
        ac = canon_hoops_code(g.get("away_code_hint") or make_fallback_code(a_full))
        dt_iso = normalize_utc_iso(g.get("commence_time") or "")[:10]
        ev = lookup_espn_hoops_event(espn_lookup, ac, hc, a_full, h_full, date_iso=dt_iso)
        if ev and ev.get("event_id") and ev.get("state") == "pre":
            core_tasks.append((g, ev["event_id"], bool(ev.get("swapped"))))

    filled_core = 0
    if core_tasks:
        core_tasks = core_tasks[:60]

        def _pull_core(task):
            g_obj, eid, is_sw = task
            h_ml, a_ml = _fetch_espn_core_hoops_ml(eid)
            if h_ml is not None and a_ml is not None:
                return g_obj, (a_ml, h_ml) if is_sw else (h_ml, a_ml)
            return g_obj, None

        with ThreadPoolExecutor(max_workers=8) as ml_pool:
            for g_obj, ml_pair in ml_pool.map(_pull_core, core_tasks):
                if ml_pair and _attach_h2h(g_obj, ml_pair[0], ml_pair[1]):
                    filled_core += 1

    if filled_sb + filled_core > 0:
        print(
            f"[Free ML Backfill - NCAAB] Filled {filled_sb + filled_core}/{len(missing)} missing Moneyline(s) "
            f"(ESPN-Board={filled_sb}, ESPN-Core={filled_core} | $0 credits).",
            flush=True,
        )
    return games_list


def fetch_live_hoops_odds(thescore_fallback, espn_fallback, free_only=False):
    """
    3-Tier Live Odds Failover (+ --free-odds $0 Mode):
      1. The Odds API (KEY_1 -> KEY_2) + appends any D-I pre-game matchups only on theScore.
      2. theScore (`THESCORE_FREE` — #1 $0 backup with full D-I coverage & open/current lines).
      3. ESPN (`ESPN_FREE` — #2 $0 backup).
    """
    use_free_only = bool(free_only) or (os.environ.get("DIXPIX_FREE_ODDS_ONLY", "").strip().lower() in ("1", "true", "yes"))
    credits_rem = "N/A"
    primary_games = None
    key_slot_used = "ESPN_FREE"

    if use_free_only:
        print("[Free-Odds Mode ($0) - NCAAB] Skipping The Odds API (0 credits used) -> theScore + ESPN ML.", flush=True)

    for slot_lbl, api_key in ([] if use_free_only else ODDS_API_KEYS):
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
        slot_tag = "THESCORE_FREE_MODE" if use_free_only else "THESCORE_FREE"
        print(f"[theScore Free Odds {'Mode' if use_free_only else 'Failover'} - NCAAB] Using {len(thescore_fallback)} live matchups ($0 credits).", flush=True)
        return thescore_fallback, slot_tag, "0 (Free)"

    slot_tag = "ESPN_FREE_MODE" if use_free_only else "ESPN_FREE"
    print(f"[ESPN Free Odds {'Mode' if use_free_only else 'Fallback'} - NCAAB] Using {len(espn_fallback)} live matchups ($0 credits).", flush=True)
    return espn_fallback, slot_tag, "0 (Free)"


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
    norm = normalize_utc_iso(iso_str)
    if not norm:
        return None
    try:
        return datetime.strptime(norm[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    except Exception:
        return None


def _parse_hoops_score_str(score_str):
    if not score_str or not isinstance(score_str, str):
        return None
    m = re.search(r"\s(\d+)\s*-\s*[A-Za-z0-9().&]+\s+(\d+)", score_str)
    if m:
        return int(m.group(1)), int(m.group(2))
    return None


def _entry_pair_sig(away_full, home_full, away_code, home_code, date_iso):
    ac = canon_hoops_code(away_code)
    hc = canon_hoops_code(home_code)
    an = canon_hoops_name(away_full) or ac.lower()
    hn = canon_hoops_name(home_full) or hc.lower()
    dt = normalize_utc_iso(date_iso)[:10] if date_iso else ""
    if not an or not hn:
        return None
    return (tuple(sorted((an, hn))), dt)


def _hoops_teams_match_unordered(a1_code, h1_code, a1_full, h1_full, a2_code, h2_code, a2_full, h2_full):
    """Returns True if two CBB matchups represent the same two schools (direct or reversed),
    handling alias codes (UALR/LR, NCO/UNCO, COC/COFC) AND mascot-stripped school names."""
    c1a, c1h = canon_hoops_code(a1_code), canon_hoops_code(h1_code)
    c2a, c2h = canon_hoops_code(a2_code), canon_hoops_code(h2_code)
    if c1a and c1h and c2a and c2h and sorted((c1a, c1h)) == sorted((c2a, c2h)):
        return True
    v1a = _team_name_variants(a1_full)
    v1h = _team_name_variants(h1_full)
    v2a = _team_name_variants(a2_full)
    v2h = _team_name_variants(h2_full)
    if v1a and v1h and v2a and v2h:
        if (v1a & v2a) and (v1h & v2h):
            return True
        if (v1a & v2h) and (v1h & v2a):
            return True
    return False


def _hoops_within_window(dt1, dt2, max_hours=36):
    if dt1 is not None and dt2 is not None:
        return abs((dt1 - dt2).total_seconds()) <= max_hours * 3600
    return True


def _canonicalize_hoops_entry_in_place(gid, ent):
    """Repairs malformed RFC-2822 timestamps ('Sat, 19 De') and legacy alias codes (UALR/NCO/COC)
    on an existing ledger entry so duplicates collapse cleanly onto one canonical key."""
    ent = dict(ent)
    old_a = str(ent.get("away_team") or "").strip().upper()
    old_h = str(ent.get("home_team") or "").strip().upper()
    new_a = canon_hoops_code(old_a)
    new_h = canon_hoops_code(old_h)

    raw_comm = ent.get("commence_time") or ""
    raw_dl = ent.get("date_label") or ""
    norm_comm = normalize_utc_iso(raw_comm, fallback_date_iso=raw_dl if re.match(r"^\d{4}-\d{2}-\d{2}$", str(raw_dl)) else "")
    if norm_comm:
        ent["commence_time"] = norm_comm
        ent["date_label"] = norm_comm[:10]
    elif re.match(r"^\d{4}-\d{2}-\d{2}$", str(raw_dl)[:10]):
        ent["date_label"] = str(raw_dl)[:10]

    if new_a and new_h and (new_a != old_a or new_h != old_h):
        ent["away_team"] = new_a
        ent["home_team"] = new_h
        ent["matchup"] = f"{new_a} @ {new_h}"
        sr = ent.get("spread_record")
        if isinstance(sr, dict) and sr.get("pick_team"):
            pt_new = canon_hoops_code(sr["pick_team"])
            if pt_new != sr["pick_team"]:
                sr["pick_team"] = pt_new
                if sr.get("vegas_line") is not None:
                    sr["pick_label"] = f"{pt_new} {float(sr['vegas_line']):+.1f}"
        mr = ent.get("ml_record")
        if isinstance(mr, dict) and mr.get("pick_team"):
            mr["pick_team"] = canon_hoops_code(mr["pick_team"])
        pr = ent.get("porkys_record")
        if isinstance(pr, dict) and pr.get("fade_team"):
            pr["fade_team"] = canon_hoops_code(pr["fade_team"])

    dt_clean = str(ent.get("date_label") or "")[:10]
    has_clean_date = bool(re.match(r"^\d{4}-\d{2}-\d{2}$", dt_clean))
    new_gid = f"NCAAB_{new_a}_{new_h}_{dt_clean.replace('-', '')}" if (new_a and new_h and has_clean_date) else gid
    ent["game_id"] = new_gid
    return new_gid, ent


def _find_matching_hoops_entry(entries, gid, away_code, home_code, away_full, home_full, comm_dt):
    """Finds an existing CBB ledger entry by exact gid OR unordered canonical pair within ±36h."""
    if gid in entries:
        ex = entries[gid]
        ex_dt = _parse_utc_iso(ex.get("commence_time") or ex.get("date_label"))
        if _hoops_within_window(comm_dt, ex_dt, 36):
            return gid, ex
    for k, ex in entries.items():
        if not isinstance(ex, dict):
            continue
        if not _hoops_teams_match_unordered(
            away_code, home_code, away_full, home_full,
            ex.get("away_team", ""), ex.get("home_team", ""),
            ex.get("away_full_name", ""), ex.get("home_full_name", ""),
        ):
            continue
        ex_dt = _parse_utc_iso(ex.get("commence_time") or ex.get("date_label"))
        if comm_dt is not None and ex_dt is not None:
            if abs((comm_dt - ex_dt).total_seconds()) <= 36 * 3600:
                return k, ex
        elif ex_dt is None:
            return k, ex
    return None, None



def _classify_hoops_lock_integrity(commence_str, locked_at_str, has_snapshot, is_closing_backfill=False):
    """Classifies CBB snapshot lock timing honestly without altering historical timestamps."""
    if not has_snapshot:
        return "LEGACY_NO_SNAPSHOT", None
    dt_k = _parse_utc_iso(commence_str)
    dt_l = _parse_utc_iso(locked_at_str)
    if not dt_k or not dt_l:
        return "TIMESTAMP_UNVERIFIED", None
    delta_min = round((dt_l - dt_k).total_seconds() / 60.0, 2)
    if is_closing_backfill:
        return "MISSED_WINDOW_CLOSING_BACKFILL", delta_min
    if delta_min <= 0.0:
        return "PRE_START_VERIFIED", delta_min
    return "POST_START_LOCK_FLAG", delta_min


def _audit_hoops_entry_provenance(ent):
    """Non-destructive read-only forensic provenance audit for every Men's CBB ledger entry."""
    if not isinstance(ent, dict):
        return
    snap = ent.get("pre_tip_snapshot")
    has_snap = isinstance(snap, dict) and bool(snap)
    is_cb = bool(snap.get("is_closing_backfill")) if has_snap else False
    lock_status, lock_delta = _classify_hoops_lock_integrity(
        ent.get("commence_time") or ent.get("date_label"),
        snap.get("locked_at_utc") if has_snap else None,
        has_snap,
        is_closing_backfill=is_cb,
    )
    ent["lock_integrity"] = lock_status
    ent["lock_delta_min"] = lock_delta
    if has_snap:
        snap["lock_integrity"] = lock_status
        snap["lock_delta_min"] = lock_delta
    if not ent.get("engine_version"):
        _snap_ev = ((snap.get("v250_model") or {}).get("engine_version")) if has_snap else None
        if _snap_ev:
            ent["engine_version"] = str(_snap_ev)
        else:
            ent["engine_version_status"] = "LEGACY_UNSTAMPED"
    else:
        ent["engine_version_status"] = "VERIFIED"

    if not has_snap:
        ent["snapshot_parity_status"] = "NO_SNAPSHOT"
        ent["snapshot_parity_notes"] = []
        return

    vm = snap.get("v250_model") if isinstance(snap.get("v250_model"), dict) else None
    notes = []
    sr = ent.get("spread_record") if isinstance(ent.get("spread_record"), dict) else None
    tr = ent.get("total_record") if isinstance(ent.get("total_record"), dict) else None
    if sr and vm:
        if sr.get("pick_team") and vm.get("pick_team") and canon_hoops_code(sr["pick_team"]) != canon_hoops_code(vm["pick_team"]):
            notes.append(f"SPREAD_SIDE_MISMATCH: receipt={sr.get('pick_team')} vs snapshot={vm.get('pick_team')}")
        if sr.get("tip_proj") is not None and vm.get("pick_fair") is not None and abs(float(sr["tip_proj"]) - float(vm["pick_fair"])) > 0.35:
            notes.append(f"SPREAD_PROJ_DRIFT: receipt={sr.get('tip_proj')} vs snapshot={vm.get('pick_fair')}")
    if tr and vm:
        r_dir = str(tr.get("tip_direction") or tr.get("direction") or "").upper()[:1]
        s_dir = str(vm.get("tot_dir") or "").upper()[:1]
        if r_dir and s_dir and r_dir != s_dir:
            notes.append(f"TOTAL_DIR_MISMATCH: receipt={r_dir} vs snapshot={s_dir}")
        if tr.get("tip_proj") is not None and vm.get("fair_tot") is not None and abs(float(tr["tip_proj"]) - float(vm["fair_tot"])) > 0.35:
            notes.append(f"TOTAL_PROJ_DRIFT: receipt={tr.get('tip_proj')} vs snapshot={vm.get('fair_tot')}")
    ent["snapshot_parity_status"] = "SNAPSHOT_DRIFT_FLAG" if notes else "VERIFIED"
    ent["snapshot_parity_notes"] = notes

def update_and_grade_hoops_ledger(existing_ledger, active_games, espn_lookup, ts_lookup, now_utc, flagship_slots, porkys_by_gid):
    raw_entries = dict((existing_ledger or {}).get("entries") or {})
    entries = {}

    # 0. Self-healing canonicalization + Unordered ±36h Deduplication
    clusters = []
    for raw_gid, raw_ent in raw_entries.items():
        if not isinstance(raw_ent, dict):
            continue
        # STRICT ZERO-BLEED FIREWALL: Never allow Football (NFL/NCAA) entries inside hoops_data.json
        _rlg = str(raw_ent.get("league") or "NCAAB").upper()
        if _rlg in ("NFL", "NCAA", "NCAAF") or str(raw_gid).startswith(("NFL_", "NCAA_")):
            continue
        had_clean_gid = bool(re.match(r"^NCAAB_[A-Z0-9&]+_[A-Z0-9&]+_\d{8}$", str(raw_gid)))
        had_clean_iso = bool(re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}", str(raw_ent.get("commence_time") or "")))
        canon_gid, ent = _canonicalize_hoops_entry_in_place(raw_gid, raw_ent)
        ent_dt = _parse_utc_iso(ent.get("commence_time") or ent.get("date_label"))
        item = (canon_gid, ent, ent_dt, had_clean_gid, had_clean_iso)

        placed = False
        for cl in clusters:
            ref_gid, ref_ent, ref_dt, _, _ = cl[0]
            if not _hoops_teams_match_unordered(
                ent.get("away_team", ""), ent.get("home_team", ""),
                ent.get("away_full_name", ""), ent.get("home_full_name", ""),
                ref_ent.get("away_team", ""), ref_ent.get("home_team", ""),
                ref_ent.get("away_full_name", ""), ref_ent.get("home_full_name", ""),
            ):
                continue
            if _hoops_within_window(ent_dt, ref_dt, 36):
                cl.append(item)
                placed = True
                break
        if not placed:
            clusters.append([item])

    collapsed_cnt = 0
    for cl in clusters:
        if len(cl) == 1:
            cgid, cent, _, _, _ = cl[0]
            entries[cgid] = cent
            continue
        collapsed_cnt += len(cl) - 1

        def _hoops_rank(it):
            cgid, e, edt, clean_gid, clean_iso = it
            st = str(e.get("status") or "").upper()
            sc = 0
            if st == "FINAL":
                sc += 100
            elif e.get("is_locked") or st == "LOCKED":
                sc += 50
            if clean_gid:
                sc += 20
            if clean_iso:
                sc += 15
            if e.get("final_score"):
                sc += 10
            if (e.get("spread_record") or {}).get("tier_badge") != "DIVERGENCE":
                sc += 5
            if e.get("pre_tip_snapshot"):
                sc += 4
            return sc

        cl.sort(key=_hoops_rank, reverse=True)
        best_gid, best_e, _, _, _ = cl[0]
        best_e = dict(best_e)
        ba, bh = best_e.get("away_team", ""), best_e.get("home_team", "")

        for _, alt_e, _, _, _ in cl[1:]:
            same_orient = (alt_e.get("away_team") == ba and alt_e.get("home_team") == bh)
            if not best_e.get("final_score") and alt_e.get("final_score"):
                if same_orient:
                    best_e["final_score"] = alt_e["final_score"]
                else:
                    sc_pair = _parse_hoops_score_str(alt_e.get("final_score"))
                    if sc_pair:
                        best_e["final_score"] = f"{ba} {sc_pair[1]} - {bh} {sc_pair[0]}"
                if best_e.get("final_score"):
                    best_e["status"] = "FINAL"
                    best_e["is_locked"] = True
            if same_orient and not best_e.get("pre_tip_snapshot") and alt_e.get("pre_tip_snapshot"):
                best_e["pre_tip_snapshot"] = alt_e["pre_tip_snapshot"]

        entries[best_gid] = best_e

    if collapsed_cnt > 0:
        print(f"[Hoops Ledger Dedup v336.8] Collapsed {collapsed_cnt} duplicate/alias/malformed-date entry(s); {len(entries)} unique entries remain.", flush=True)

    # 1. Upsert pre-tip / active games into ledger entries & freeze snapshot when tip-off hits
    for g in active_games:
        gid = g["game_id"]
        dt_s = normalize_utc_iso(g.get("commence_time"))[:10] or now_utc.strftime("%Y-%m-%d")
        espn_m = lookup_espn_hoops_event(
            espn_lookup, g["away_team"], g["home_team"],
            g["away_full_name"], g["home_full_name"], date_iso=dt_s,
        )
        comm_dt = _parse_utc_iso(g.get("commence_time"))
        started = bool(
            _is_inside_tip_lock_window(comm_dt, now_utc)
            or (espn_m and espn_m["state"] in ("in", "post"))
            or g.get("is_card_locked")
        )

        prev_gid, prev = _find_matching_hoops_entry(
            entries, gid, g["away_team"], g["home_team"],
            g["away_full_name"], g["home_full_name"], comm_dt
        )
        if prev and (prev.get("is_locked") or prev.get("status") == "FINAL"):
            continue
        # T-3M PRE-TIP LOCK FIREWALL: Once inside T-3 min (or live), seal the existing pre-tip receipt
        # WITHOUT overwriting its lines, projections, or original pre-tip locked_at_utc timestamp!
        if prev and started:
            prev["is_locked"] = True
            if prev.get("status") != "FINAL":
                prev["status"] = "LOCKED"
            entries[prev_gid] = prev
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
        sp_lam = getattr(ncaab, "LAMBDA_OOS_NCAAB_SP", 0.618)
        tot_lam = getattr(ncaab, "LAMBDA_OOS_NCAAB_TOT", 0.550)
        ml_k = getattr(ncaab, "NCAAB_ML_LOGISTIC_K", 0.140)

        bd_home_sp = float(vm.get("fair_home_bd", vm["fair_home_sp"]))
        bd_pick_fair = round(bd_home_sp if pick_home else -bd_home_sp, 2)
        bd_sp_prob = ncaab.win_prob(float(sp_line) - bd_pick_fair, sp_k, platt_lambda=sp_lam)
        bd_sp_ev = ncaab.calc_ev_and_kelly(bd_sp_prob, -110)["ev_pct"]

        bd_fair_tot = float(vm.get("fair_tot_bd", vm["fair_tot"]))
        bd_tot_prob = max(0.50, ncaab.win_prob(abs(bd_fair_tot - float(tot_line)), tot_k, platt_lambda=tot_lam))
        bd_tot_ev = ncaab.calc_ev_and_kelly(bd_tot_prob, -110)["ev_pct"]

        open_home_sp = g.get("open_home_sp")
        open_tot = g.get("open_tot")
        open_pick_line = (float(open_home_sp) if pick_home else float(-open_home_sp)) if open_home_sp is not None else None
        sp_steam_for_pick = round(open_pick_line - sp_line, 1) if open_pick_line is not None else None
        tot_steam_for_pick = calc_total_clv(tot_dir, open_tot, tot_line) if open_tot is not None else None

        # Preserve first-seen posted_line on the same side across pre-tip scrapes so CLV is NEVER wiped to 0.00 at tip-off!
        prev_sr = (prev or {}).get("spread_record") or {}
        prev_tr = (prev or {}).get("total_record") or {}
        same_sp_side = bool(prev_sr and canon_hoops_code(prev_sr.get("pick_team", "")) == canon_hoops_code(sp_team))
        sp_posted_line = (
            prev_sr.get("posted_line") if (same_sp_side and prev_sr.get("posted_line") is not None)
            else (prev_sr.get("vegas_line") if (same_sp_side and prev_sr.get("vegas_line") is not None)
                  else (open_pick_line if open_pick_line is not None else sp_line))
        )
        same_tot_dir = bool(prev_tr and str(prev_tr.get("direction", "")).upper() == str(tot_dir).upper())
        tot_posted_line = (
            prev_tr.get("posted_line") if (same_tot_dir and prev_tr.get("posted_line") is not None)
            else (prev_tr.get("vegas_line") if (same_tot_dir and prev_tr.get("vegas_line") is not None)
                  else (open_tot if open_tot is not None else tot_line))
        )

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

        _cbb_eng_ver = str(vm.get("engine_version") or g.get("engine_version") or getattr(ncaab, "ENGINE_VERSION_NCAAB", "v338.2_ncaab_centered55_platt_cal"))
        _snap_lock_ts = g.get("locked_at_utc") or now_utc.strftime("%Y-%m-%dT%H:%M:%SZ")
        _is_cb_snap = bool(g.get("is_closing_backfill", False))
        _lk_stat_h, _lk_dmin_h = _classify_hoops_lock_integrity(g.get("commence_time"), _snap_lock_ts, True, is_closing_backfill=_is_cb_snap)
        entry_obj = {
            "game_id": gid,
            "league": "NCAAB",
            "engine_version": _cbb_eng_ver,
            "engine_version_status": "VERIFIED",
            "lock_integrity": _lk_stat_h,
            "lock_delta_min": _lk_dmin_h,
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
                "open_line": open_pick_line, "posted_line": sp_posted_line, "steam_pts": sp_steam_for_pick,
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
                "is_x5": vm.get("conv_tier") == "TIER_E_X5",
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
                "direction": tot_dir, "tip_direction": tot_dir, "pick_label": tot_label,
                "vegas_line": tot_line, "odds": -110,
                "open_line": open_tot, "posted_line": tot_posted_line, "steam_pts": tot_steam_for_pick,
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
                "locked_at_utc": _snap_lock_ts,
                "lock_integrity": _lk_stat_h,
                "lock_delta_min": _lk_dmin_h,
                "is_closing_backfill": _is_cb_snap,
                "engine_version": _cbb_eng_ver,
                "vegas_home_sp": vm["vegas_home_sp"], "vegas_tot": vm["vegas_tot"],
                "open_home_sp": open_home_sp, "open_tot": open_tot,
                "odds_source": g.get("odds_source", ""),
                "venue_name": g["venue_name"], "venue_elev_m": g["venue_elev_m"],
                "neutral_site": g["neutral_site"], "sightline_type": g["sightline_type"],
                "environmental_payload": g.get("environmental_payload") or {},
                "circadian_payload": g.get("circadian_payload") or {},
                "team_telemetry": {
                    k: dict(
                        {tk: tv for tk, tv in (v or {}).items() if tk != "davinci_players"},
                        **({"davinci_players": dv_cal.compact_davinci_players_for_snapshot(v["davinci_players"], "ncaab") if HAS_DV_CAL else list(v["davinci_players"])[:8]} if (v and v.get("davinci_players")) else {})
                    )
                    for k, v in (g.get("team_telemetry") or {}).items()
                },
                "v250_model": vm,
            },
        }
        if prev_gid and prev_gid != gid and prev_gid in entries:
            del entries[prev_gid]
        entries[gid] = entry_obj

    # 1b. Unified Schema Parity (v338.2): ensure every CBB ledger total_record carries explicit tip_direction + direction
    for _hgid, _hent in entries.items():
        _htr = _hent.get("total_record")
        if not isinstance(_htr, dict):
            continue
        _hv = _htr.get("vegas_line")
        _hp = _htr.get("tip_proj")
        if _hv is not None and _hp is not None:
            _hdir = "U" if float(_hp) < float(_hv) else "O"
            _htr["direction"] = _hdir
            _htr["tip_direction"] = _hdir
            _hsnap_vm = ((_hent.get("pre_tip_snapshot") or {}).get("v250_model"))
            if isinstance(_hsnap_vm, dict):
                _hsnap_vm["tot_dir"] = _hdir
        elif _htr.get("direction") and not _htr.get("tip_direction"):
            _htr["tip_direction"] = str(_htr["direction"]).upper()[:1]

    # 2. Enforce PRE-TIP CLOCK LOCK & auto-grade ALL non-FINAL entries against ESPN MBB + theScore CLV
    locked_cnt = 0
    graded_cnt = 0
    for gid, ent in entries.items():
        if ent.get("status") == "FINAL":
            continue

        dt_s = ent.get("date_label") or str(ent.get("commence_time") or "")[:10]
        comm_dt = _parse_utc_iso(ent.get("commence_time"))

        # Clock-based T-3M PRE-TIP LOCK FIREWALL: even if dropped from Odds API, lock 3 min before tip-off!
        if comm_dt and _is_inside_tip_lock_window(comm_dt, now_utc) and not ent.get("is_locked"):
            ent["is_locked"] = True
            ent["status"] = "LOCKED"
            locked_cnt += 1

        espn_m = lookup_espn_hoops_event(
            espn_lookup, ent.get("away_team", ""), ent.get("home_team", ""),
            ent.get("away_full_name", ""), ent.get("home_full_name", ""),
            date_iso=dt_s,
        )
        if not (espn_m and (espn_m.get("state") == "post" or espn_m.get("completed"))):
            ts_fin = lookup_thescore_hoops_final(
                ts_lookup, dt_s,
                ent.get("away_team", ""), ent.get("home_team", ""),
                ent.get("away_full_name", ""), ent.get("home_full_name", ""),
            )
            if ts_fin:
                espn_m = ts_fin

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

        if espn_m.get("event_id") and not ent.get("espn_event_id"):
            ent["espn_event_id"] = str(espn_m["event_id"])
            if espn_m.get("swapped"):
                ent["_espn_swapped"] = True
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
            if ts_close and ts_close.get("open_home_sp") is not None and sr.get("open_line") is None:
                o_home = float(ts_close["open_home_sp"])
                sr["open_line"] = round(o_home if is_h else -o_home, 1)
            c_pick = None
            if ts_close and ts_close.get("home_spread") is not None:
                c_home = float(ts_close["home_spread"])
                c_pick = round(c_home if is_h else -c_home, 1)
            elif sr.get("vegas_line") is not None:
                c_pick = round(float(sr["vegas_line"]), 1)
            if c_pick is not None:
                sr["closing_line"] = c_pick
                ref_sp = sr.get("posted_line")
                if ref_sp is None:
                    ref_sp = sr.get("open_line") if (sr.get("open_line") is not None and abs(float(sr.get("vegas_line", c_pick)) - c_pick) < 1e-6) else sr.get("vegas_line")
                sr["clv_pts"] = calc_spread_clv(ref_sp, c_pick)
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
            d_c = str(tr.get("tip_direction") or tr.get("direction") or ("U" if float(tr.get("tip_proj", 0)) < float(tr.get("vegas_line", 0)) else "O")).upper()
            if ts_close and ts_close.get("open_tot") is not None and tr.get("open_line") is None:
                tr["open_line"] = round(float(ts_close["open_tot"]), 1)
            c_tot = round(float(ts_close["total"]), 1) if (ts_close and ts_close.get("total") is not None) else (round(float(tr["vegas_line"]), 1) if tr.get("vegas_line") is not None else None)
            if c_tot is not None:
                tr["closing_line"] = c_tot
                ref_tot = tr.get("posted_line")
                if ref_tot is None:
                    ref_tot = tr.get("open_line") if (tr.get("open_line") is not None and abs(float(tr.get("vegas_line", c_tot)) - c_tot) < 1e-6) else tr.get("vegas_line")
                tr["clv_pts"] = calc_total_clv(d_c, ref_tot, c_tot)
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

    # 2b. Non-Destructive CLV Backfill on existing FINAL entries where clv_pts is None/0.0 but open_line != closing_line
    clv_backfilled = 0
    for _fgid, _fent in entries.items():
        if _fent.get("status") != "FINAL":
            continue
        _fsr = _fent.get("spread_record")
        if isinstance(_fsr, dict) and (_fsr.get("clv_pts") is None or abs(float(_fsr.get("clv_pts") or 0.0)) < 1e-6):
            _f_ref = _fsr.get("posted_line") if _fsr.get("posted_line") is not None else _fsr.get("open_line")
            _f_cls = _fsr.get("closing_line") if _fsr.get("closing_line") is not None else _fsr.get("vegas_line")
            if _f_ref is not None and _f_cls is not None and abs(float(_f_ref) - float(_f_cls)) >= 0.1:
                _fsr["closing_line"] = round(float(_f_cls), 1)
                _fsr["clv_pts"] = calc_spread_clv(_f_ref, _f_cls)
                clv_backfilled += 1
        _ftr = _fent.get("total_record")
        if isinstance(_ftr, dict) and (_ftr.get("clv_pts") is None or abs(float(_ftr.get("clv_pts") or 0.0)) < 1e-6):
            _t_ref = _ftr.get("posted_line") if _ftr.get("posted_line") is not None else _ftr.get("open_line")
            _t_cls = _ftr.get("closing_line") if _ftr.get("closing_line") is not None else _ftr.get("vegas_line")
            if _t_ref is not None and _t_cls is not None and abs(float(_t_ref) - float(_t_cls)) >= 0.1:
                _ftr["closing_line"] = round(float(_t_cls), 1)
                _ftr["clv_pts"] = calc_total_clv(_ftr.get("tip_direction") or _ftr.get("direction") or "O", _t_ref, _t_cls)
                clv_backfilled += 1
    if clv_backfilled > 0:
        print(f"[Hoops CLV Backfill v337.4] Populated real Open/Posted->Close CLV on {clv_backfilled} finalized receipt(s).", flush=True)

    # 3. Phantom Feed-Ghost Purge (e.g., mis-mapped 'CP @ PUR' when Purdue actually played 'CBU @ PUR' FINAL):
    #    Drop any >14h past-tipoff ungraded entry whose team already went FINAL in another game that same day,
    #    OR any >36h past-tipoff ungraded entry that matches NEITHER ESPN nor theScore (cancelled/postponed/feed error).
    final_team_dates = {}
    for _fgid, _fent in entries.items():
        if _fent.get("status") == "FINAL":
            _fdt = _parse_utc_iso(_fent.get("commence_time") or _fent.get("date_label"))
            if _fdt:
                for _ftm in (canon_hoops_code(_fent.get("away_team", "")), canon_hoops_code(_fent.get("home_team", ""))):
                    if _ftm:
                        final_team_dates.setdefault(_ftm, []).append((_fdt, _fgid))

    ghost_purged = []
    for _gid in list(entries.keys()):
        _ent = entries[_gid]
        if _ent.get("status") == "FINAL":
            continue
        _cdt = _parse_utc_iso(_ent.get("commence_time") or _ent.get("date_label"))
        if not _cdt:
            continue
        _hrs_past = (now_utc - _cdt).total_seconds() / 3600.0
        if _hrs_past < 14.0:
            continue
        _ac_g = canon_hoops_code(_ent.get("away_team", ""))
        _hc_g = canon_hoops_code(_ent.get("home_team", ""))
        _team_played_other_final = False
        for _tm_g in (_ac_g, _hc_g):
            for _fdt, _fgid in final_team_dates.get(_tm_g, []):
                if _fgid != _gid and abs((_fdt - _cdt).total_seconds()) <= 24 * 3600:
                    _team_played_other_final = True
                    break
            if _team_played_other_final:
                break
        if _team_played_other_final or _hrs_past >= 36.0:
            ghost_purged.append(f"{_ent.get('matchup')} ({_ent.get('date_label')})")
            del entries[_gid]
    if ghost_purged:
        print(f"[Hoops Ghost Purge v337.3] Removed {len(ghost_purged)} unmatched/mis-mapped past-tip ghost(s): {ghost_purged[:8]}", flush=True)

    stale_locked = []
    for _gid, _ent in entries.items():
        if _ent.get("status") != "FINAL" and _ent.get("is_locked"):
            _cdt = _parse_utc_iso(_ent.get("commence_time"))
            if _cdt and (now_utc - _cdt).total_seconds() >= 4 * 3600:
                stale_locked.append(f"{_ent.get('matchup')} ({_ent.get('date_label')})")
    stale_msg = f" | Ungraded >4h Locked: {len(stale_locked)} {stale_locked[:5]}" if stale_locked else ""
    _cbb_post_cnt = 0
    _cbb_cb_cnt = 0
    _cbb_drift_cnt = 0
    for _h_ent in entries.values():
        _audit_hoops_entry_provenance(_h_ent)
        if _h_ent.get("lock_integrity") == "POST_START_LOCK_FLAG":
            _cbb_post_cnt += 1
        elif _h_ent.get("lock_integrity") == "MISSED_WINDOW_CLOSING_BACKFILL":
            _cbb_cb_cnt += 1
        if _h_ent.get("snapshot_parity_status") == "SNAPSHOT_DRIFT_FLAG":
            _cbb_drift_cnt += 1
    print(f"[Hoops Ledger Sync] Total Entries: {len(entries)} | Newly Locked: {locked_cnt} | Newly Graded FINAL: {graded_cnt} | Provenance(PostStart:{_cbb_post_cnt}, Backfill:{_cbb_cb_cnt}, Drift:{_cbb_drift_cnt}){stale_msg}", flush=True)
    return {"entries": entries}


# ==============================================================================
# 5. MASTER HOOPS PAYLOAD BUILDER (ATOMIC WRITE -> ./hoops_data.json)
# ==============================================================================


def fetch_rotowire_cbb_rss(now_utc=None, max_age_days=7, limit=100):
    """Isolated RotoWire Men's CBB RSS adapter (swappable to commercial wire in 1 function)."""
    ref_now = now_utc or datetime.now(timezone.utc)
    cutoff_ts = (ref_now - timedelta(days=max_age_days)).timestamp()
    out = []
    try:
        rr = requests.get(
            "https://www.rotowire.com/rss/news.php?sport=CBB",
            headers={"User-Agent": "Mozilla/5.0 (compatible; DixPixNewsBot/1.0)"},
            timeout=7,
        )
        if rr.status_code != 200 or "<item>" not in rr.text:
            return out
        for m_item in re.findall(r"(?is)<item>(.*?)</item>", rr.text)[:limit]:
            m_t = re.search(r"(?is)<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", m_item)
            m_d = re.search(r"(?is)<description>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</description>", m_item)
            m_p = re.search(r"(?is)<pubDate>(.*?)</pubDate>", m_item)
            hl = html.unescape(re.sub(r"<[^>]+>", " ", m_t.group(1) if m_t else "")).strip()
            ds = html.unescape(re.sub(r"<[^>]+>", " ", m_d.group(1) if m_d else "")).strip()
            if not hl:
                continue
            pub_ts = 0.0
            pub_iso = ""
            if m_p:
                try:
                    pdt = parsedate_to_datetime(m_p.group(1).strip())
                    pdt = pdt.replace(tzinfo=timezone.utc) if pdt.tzinfo is None else pdt.astimezone(timezone.utc)
                    pub_ts = pdt.timestamp()
                    pub_iso = pdt.strftime("%Y-%m-%dT%H:%M:%SZ")
                except Exception:
                    pass
            if pub_ts > 0.0 and pub_ts < cutoff_ts:
                continue
            p_nm = ""
            if ":" in hl:
                left_p = re.sub(r"\s*\([^)]*\)\s*$", "", hl.split(":", 1)[0]).strip()
                if 2 <= len(left_p.split()) <= 4 and re.match(r"^[A-Z][a-zA-Z'’-]+(?:\s+[A-Za-z'’.-]+){1,3}$", left_p):
                    p_nm = left_p
            out.append({
                "player": p_nm,
                "headline": hl,
                "description": ds,
                "published": pub_iso,
                "_pub_ts": pub_ts,
                "_src": "RotoWire",
            })
    except Exception:
        pass
    return out


def fetch_auto_hoops_roster_transactions(now_utc=None, active_teams=None, player_box_map=None):
    """
    v338.1 $0 MEN'S CBB 4-SOURCE LIVE BREAKING ROSTER & CLEARANCE WIRE:
      1. ESPN MBB League Injuries JSON (official Out / Doubtful / Questionable feed)
      2. ESPN MBB General News (14-day window)
      3. ESPN MBB Per-Team News (targeted for active-slate teams)
      4. Google News RSS Beat-Writer Breaking Wire (4-day window for active-slate teams)
    """
    ref_dt = now_utc or datetime.now(timezone.utc)
    cutoff_dt = ref_dt - timedelta(days=14)
    recent_48h_ts = (ref_dt - timedelta(hours=48)).timestamp()

    CLEARED_KWS = (
        "reinstated", "cleared to play", "expected to play", "expected to start", "expected to return",
        "expected back", "likely to play", "probable to play", "trending toward playing", "will play",
        "will start", "plans to play", "set to play", "set to return", "available to play", "full go",
        "good to go", "waiver granted", "granted waiver", "tro granted", "restraining order",
        "injunction granted", "returns from suspension", "returning from suspension",
        "eligible immediately", "made eligible", "cleared for debut", "back in the lineup",
    )
    OUT_KWS = (
        "ruled out", "will not play", "won't play", "out for tonight", "out for today",
        "out for the season", "out indefinitely", "done for the season", "season-ending",
        "season ending", "undergoing surgery", "torn acl", "suspended", "suspension",
        "dismissed", "left the team", "leave of absence", "stepped away", "stepping away",
        "ruled ineligible", "academically ineligible", "entered the transfer portal",
    )
    WATCH_KWS = (
        "questionable", "game-time decision", "game time decision", "uncertain", "undecided", "day-to-day", "day to day",
    )

    active_list = list(active_teams or [])
    active_by_norm = {}
    for _at in active_list:
        _nm = str(_at.get("name") or "").strip()
        _cd = str(_at.get("code") or "").strip().upper()
        if _nm:
            active_by_norm[canon_hoops_name(_nm)] = (_nm, _cd)
        if _cd:
            active_by_norm[f"code:{_cd}"] = (_nm or _cd, _cd)

    team_id_pairs = []
    if active_list:
        try:
            rt = requests.get("https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/teams?limit=400", headers=HEADERS, timeout=8)
            if rt.status_code == 200:
                seen_tids = set()
                for sp in (rt.json().get("sports") or []):
                    for lg in (sp.get("leagues") or []):
                        for tw in (lg.get("teams") or []):
                            t = tw.get("team") or {}
                            tid = str(t.get("id") or "").strip()
                            if not tid or tid in seen_tids:
                                continue
                            ab = canon_hoops_code(t.get("abbreviation") or "")
                            dn = canon_hoops_name(t.get("displayName") or t.get("name") or "")
                            loc = canon_hoops_name(t.get("location") or "")
                            hit = active_by_norm.get(dn) or active_by_norm.get(loc) or (active_by_norm.get(f"code:{ab}") if ab else None)
                            if hit:
                                seen_tids.add(tid)
                                team_id_pairs.append((hit[0], tid))
        except Exception:
            pass

    def _pull_espn_inj():
        try:
            r = requests.get("https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/injuries", headers=HEADERS, timeout=9)
            return r.json() if r.status_code == 200 else None
        except Exception:
            return None

    def _pull_espn_gen_news():
        try:
            r = requests.get("https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/news?limit=100", headers=HEADERS, timeout=9)
            return (r.json().get("articles") or []) if r.status_code == 200 else []
        except Exception:
            return []

    def _pull_espn_team_news(pair):
        t_nm, tid = pair
        res = []
        try:
            r = requests.get(f"https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/news?team={tid}&limit=8", headers=HEADERS, timeout=6)
            if r.status_code == 200:
                for a in (r.json().get("articles") or []):
                    if isinstance(a, dict):
                        ac = dict(a); ac["_forced_team"] = t_nm; ac["_src"] = "ESPN-TeamNews"
                        res.append(ac)
        except Exception:
            pass
        return res

    def _pull_cbb_rss(t_nm):
        res = []
        q_str = f'"{t_nm}" basketball ("expected to play" OR "cleared" OR "will play" OR "ruled out" OR "suspended" OR "injury") when:4d'
        try:
            url_r = f"https://news.google.com/rss/search?q={requests.utils.quote(q_str)}&hl=en-US&gl=US&ceid=US:en"
            rr = requests.get(url_r, headers={"User-Agent": "Mozilla/5.0 (compatible; DixPixNewsBot/1.0)"}, timeout=6)
            if rr.status_code != 200 or "<item>" not in rr.text:
                return res
            for m_item in re.findall(r"(?is)<item>(.*?)</item>", rr.text)[:6]:
                m_t = re.search(r"(?is)<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", m_item)
                m_d = re.search(r"(?is)<description>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</description>", m_item)
                m_p = re.search(r"(?is)<pubDate>(.*?)</pubDate>", m_item)
                hl_r = html.unescape(re.sub(r"<[^>]+>", " ", m_t.group(1) if m_t else "")).strip()
                ds_r = html.unescape(re.sub(r"<[^>]+>", " ", m_d.group(1) if m_d else "")).strip()
                pub_ts = 0.0
                if m_p:
                    try:
                        pdt = parsedate_to_datetime(m_p.group(1).strip())
                        pdt = pdt.replace(tzinfo=timezone.utc) if pdt.tzinfo is None else pdt.astimezone(timezone.utc)
                        pub_ts = pdt.timestamp()
                    except Exception:
                        pass
                if hl_r:
                    res.append({"headline": hl_r, "description": ds_r, "_pub_ts": pub_ts, "_forced_team": t_nm, "_src": "BreakingRSS"})
        except Exception:
            pass
        return res

    # Build active-slate CBB player -> team_name index from player_box_map for exact RotoWire attribution
    cbb_player_to_team = {}
    if isinstance(player_box_map, dict) and active_list:
        for _at_p in active_list:
            _nm_p = str(_at_p.get("name") or "").strip()
            _cd_p = str(_at_p.get("code") or "").strip().upper()
            _pb_p = player_box_map.get(_cd_p) or player_box_map.get(canon_hoops_name(_nm_p)) or {}
            for _pk_p in (_pb_p.get("players") or {}).keys():
                if _pk_p:
                    cbb_player_to_team.setdefault(_pk_p, set()).add(_nm_p)

    with ThreadPoolExecutor(max_workers=11) as pool:
        f_inj = pool.submit(_pull_espn_inj)
        f_gen = pool.submit(_pull_espn_gen_news)
        f_rw_cbb = pool.submit(fetch_rotowire_cbb_rss, ref_dt, 7, 100)
        f_tn = [pool.submit(_pull_espn_team_news, p) for p in team_id_pairs[:48]]
        rss_teams = [t["name"] for t in active_list if t.get("name")][:32]
        f_rs = [pool.submit(_pull_cbb_rss, tn) for tn in rss_teams]
        espn_inj_json = f_inj.result()
        all_articles = list(f_gen.result() or [])
        for fx in f_tn + f_rs:
            try:
                all_articles.extend(fx.result() or [])
            except Exception:
                pass
        rw_cbb_raw = []
        try:
            rw_cbb_raw = f_rw_cbb.result() or []
        except Exception:
            rw_cbb_raw = []

    for _rwc in rw_cbb_raw:
        _rwc_copy = dict(_rwc)
        _p_k = re.sub(r"[^a-z0-9 ]", "", str(_rwc_copy.get("player") or "").lower()).strip()
        _matched_tm = ""
        if _p_k and _p_k in cbb_player_to_team and len(cbb_player_to_team[_p_k]) == 1:
            _matched_tm = next(iter(cbb_player_to_team[_p_k]))
        if not _matched_tm and active_list:
            _bl_low = f"{_rwc_copy.get('headline', '')} {_rwc_copy.get('description', '')}".lower()
            for _at_m in active_list:
                _tn_m = str(_at_m.get("name") or "").strip()
                if len(_tn_m) >= 5 and re.search(rf"\b{re.escape(_tn_m.lower())}\b", _bl_low):
                    _matched_tm = _tn_m
                    break
        if _matched_tm:
            _rwc_copy["_forced_team"] = _matched_tm
            all_articles.append(_rwc_copy)

    out_map = {}
    def _ensure_rec(tk):
        return out_map.setdefault(tk, {
            "out_by_key": {}, "out_ts": {}, "ret_by_key": {}, "clr_by_key": {}, "clr_ts": {},
            "watch_notes": [], "rotowire_wire": [], "notes": [],
        })

    if isinstance(espn_inj_json, dict):
        for blk in (espn_inj_json.get("injuries") or []):
            t_disp = str(blk.get("displayName") or (blk.get("team") or {}).get("displayName") or "").strip()
            t_ab = canon_hoops_code((blk.get("team") or {}).get("abbreviation") or "")
            if active_by_norm:
                hit_a = active_by_norm.get(canon_hoops_name(t_disp)) or (active_by_norm.get(f"code:{t_ab}") if t_ab else None)
                if not hit_a:
                    continue
                t_disp = hit_a[0]
            if not t_disp:
                continue
            for inj in (blk.get("injuries") or []):
                st_low = str(inj.get("status") or "").strip().lower()
                det = inj.get("details") or {}
                blob_i = " ".join([
                    st_low, str(inj.get("shortComment") or ""), str(inj.get("longComment") or ""),
                    str(det.get("type") or ""), str(det.get("detail") or ""),
                ]).lower()
                ath = inj.get("athlete") or {}
                pnm = str(ath.get("displayName") or ath.get("shortName") or "").strip()
                if not pnm:
                    continue
                pk = re.sub(r"[^a-z0-9 ]", "", pnm.lower()).strip()
                rec = _ensure_rec(t_disp)
                if any(k in blob_i for k in CLEARED_KWS):
                    rec["clr_by_key"][pk] = pnm
                    rec["out_by_key"].pop(pk, None)
                elif st_low in ("out", "suspended") or any(k in blob_i for k in OUT_KWS):
                    rec["out_by_key"][pk] = pnm
                    rec["notes"].append(f"INJ OUT: {pnm} [ESPN-Inj]")
                elif st_low in ("doubtful", "questionable") or any(k in blob_i for k in WATCH_KWS):
                    wn = f"{pnm} ({st_low or 'questionable'}) [ESPN-Inj]"
                    if wn not in rec["watch_notes"]:
                        rec["watch_notes"].append(wn)

    timed = []
    for art in all_articles:
        if not isinstance(art, dict):
            continue
        pts = float(art.get("_pub_ts") or 0.0)
        if pts <= 0.0:
            pub_s = str(art.get("published") or "")[:19]
            if pub_s:
                try:
                    pts = datetime.strptime(pub_s, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
                except Exception:
                    pts = 0.0
        if pts > 0.0 and pts < cutoff_dt.timestamp():
            continue
        timed.append((pts, art))
    timed.sort(key=lambda x: x[0])

    _BAD_PN = {"college basketball", "transfer portal", "head coach", "ncaa tournament", "march madness", "big ten", "big east", "sec tournament"}
    for pts, art in timed:
        src_l = str(art.get("_src") or "ESPN-News")
        hl = str(art.get("headline") or "").strip()
        desc = str(art.get("description") or "").strip()
        blob = f"{hl}. {desc}"
        low = blob.lower()
        is_clr = any(k in low for k in CLEARED_KWS)
        is_out = (not is_clr) and any(k in low for k in OUT_KWS)
        is_wat = (not is_clr) and (not is_out) and any(k in low for k in WATCH_KWS)
        if not (is_clr or is_out or is_wat):
            continue
        team_keys = set()
        if art.get("_forced_team"):
            team_keys.add(str(art["_forced_team"]))
        else:
            for cat in (art.get("categories") or []):
                t_cat = cat.get("team") or {}
                t_nm = str(t_cat.get("description") or cat.get("description") or "").strip()
                if t_nm and len(t_nm) >= 3:
                    team_keys.add(t_nm)
        if not team_keys:
            continue
        p_names = []
        if src_l == "RotoWire" and art.get("player"):
            _rwp = str(art["player"]).strip()
            if _rwp and _rwp.lower() not in _BAD_PN:
                p_names.append(_rwp)
        for m in re.findall(r"\b(?:G|F|C|PG|SG|SF|PF|Guard|Forward|Center|Star)\s+([A-Z][a-zA-Z'’-]+\s+[A-Z][a-zA-Z'’-]+)", blob):
            if m.strip().lower() not in _BAD_PN and m.strip() not in p_names:
                p_names.append(m.strip())
        if not p_names:
            for m in re.findall(r"\b([A-Z][a-z'’-]+\s+[A-Z][a-z'’-]+)\s+(?:expected|cleared|will play|will start|ruled out|suspended|dismissed|reinstated|eligible|returns|returning|questionable|leaving|ineligible)", blob):
                if m.strip().lower() not in _BAD_PN:
                    p_names.append(m.strip())
        if not p_names:
            continue
        for tk in team_keys:
            rec = _ensure_rec(tk)
            if src_l == "RotoWire":
                rw_st_c = "CLEARED" if is_clr else ("OUT" if is_out else "WATCH")
                rw_ent_h = {
                    "player": p_names[0] if p_names else str(art.get("player") or "").strip(),
                    "headline": hl[:120],
                    "status": rw_st_c,
                    "pub_utc": str(art.get("published") or ""),
                    "source": "RotoWire",
                }
                if not any(x.get("headline") == rw_ent_h["headline"] for x in rec["rotowire_wire"]):
                    rec["rotowire_wire"].append(rw_ent_h)
                    rec["rotowire_wire"] = rec["rotowire_wire"][-4:]
            for pn in p_names[:2]:
                pk = re.sub(r"[^a-z0-9 ]", "", pn.lower()).strip()
                if not pk:
                    continue
                if is_clr:
                    if pts == 0.0 or pts >= rec["out_ts"].get(pk, 0.0):
                        rec["clr_by_key"][pk] = pn
                        rec["clr_ts"][pk] = max(pts, rec["clr_ts"].get(pk, 0.0))
                        rec["out_by_key"].pop(pk, None)
                        rec["ret_by_key"][pk] = pn
                        rec["watch_notes"] = [w for w in rec["watch_notes"] if pk not in re.sub(r"[^a-z0-9 ]", "", w.lower())]
                        rec["notes"].append(f"CLEARED/RET: {pn} [{src_l}]")
                elif is_out:
                    if pts == 0.0 or pts > rec["clr_ts"].get(pk, 0.0):
                        rec["out_by_key"][pk] = pn
                        rec["out_ts"][pk] = max(pts, rec["out_ts"].get(pk, 0.0))
                        rec["clr_by_key"].pop(pk, None)
                        rec["notes"].append(f"OUT: {pn} [{src_l}]")
                elif is_wat and pk not in rec["clr_by_key"] and pk not in rec["out_by_key"]:
                    wn = f"{pn} questionable/GTD [{src_l}]"
                    if wn not in rec["watch_notes"]:
                        rec["watch_notes"].append(wn)

    cleaned = {}
    for tk, rec in out_map.items():
        outs = list(rec["out_by_key"].values())
        rets = list(rec["ret_by_key"].values())
        clrs = list(rec["clr_by_key"].values())
        wats = list(rec["watch_notes"])
        rws = list(rec["rotowire_wire"])
        if outs or rets or clrs or wats or rws:
            max_out_ts = max(rec["out_ts"].values(), default=0.0)
            cleaned[tk] = {
                "out_players": outs,
                "returning_players": rets,
                "cleared_players": clrs,
                "star_cleared": bool(clrs and not outs),
                "star_verified_recent": bool(outs and max_out_ts >= recent_48h_ts),
                "watch_notes": wats[:3],
                "rotowire_wire": rws,
                "txn_note": " | ".join(dict.fromkeys(rec["notes"]))[:160],
            }
    if cleaned:
        print(f"[Hoops 4-Source Breaking Wire v338.1] Synced live roster/clearance intel for {len(cleaned)} D-I team(s) ($0).", flush=True)
    return cleaned


def pull_live_hoops_book_props(odds_event_id, players_list):
    """Phase 2 Optional Live Sportsbook Player Prop Hook for Men's CBB (DEFAULT OFF = $0 credits).
    Flip on via `--props` or `DIXPIX_PULL_PLAYER_PROPS=1` when using a 20K+ Odds API key."""
    if not odds_event_id or not players_list:
        return players_list
    if str(odds_event_id).startswith(("espn_", "thescore_")):
        return players_list
    api_key = next((k for _, k in ODDS_API_KEYS if k and k != "PASTE_YOUR_API_KEY_HERE"), "")
    if not api_key:
        return players_list
    markets = "player_points,player_rebounds,player_assists,player_threes"
    url = f"https://api.the-odds-api.com/v4/sports/basketball_ncaab/events/{odds_event_id}/odds?apiKey={api_key}&regions=us&markets={markets}&oddsFormat=american"
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        if r.status_code != 200:
            return players_list
        bks = (r.json() or {}).get("bookmakers") or []
        pref = {"draftkings": 0, "fanduel": 1, "betmgm": 2, "caesars": 3}
        bks.sort(key=lambda b: pref.get(str(b.get("key") or "").lower(), 50))
        by_nm = {re.sub(r"[^a-z0-9 ]", "", str(p.get("name") or "").lower()).strip(): p for p in players_list if p.get("name")}
        for bk in bks:
            bk_nm = str(bk.get("title") or bk.get("key") or "Book")
            for mk in (bk.get("markets") or []):
                mkey = str(mk.get("key") or "")
                for o in (mk.get("outcomes") or []):
                    desc = re.sub(r"[^a-z0-9 ]", "", str(o.get("description") or "").lower()).strip()
                    p_hit = by_nm.get(desc)
                    if not p_hit:
                        continue
                    bp = p_hit.setdefault("book_props", {})
                    slot = bp.setdefault(mkey, {"book": bk_nm})
                    nm_o = str(o.get("name") or "").lower()
                    if o.get("point") is not None:
                        slot["line"] = float(o["point"])
                    if nm_o == "over":
                        slot["over_odds"] = int(round(float(o.get("price", -110))))
                    elif nm_o == "under":
                        slot["under_odds"] = int(round(float(o.get("price", -110))))
    except Exception:
        pass
    return players_list


def build_hoops_payload(free_only=False, pull_props=False):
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
                _raw_hov = json.load(f)
                if isinstance(_raw_hov, dict):
                    # STRICT ZERO-BLEED FIREWALL: Retain ONLY NCAAB overrides (never NFL/NCAA football keys)
                    roster_ov = {"NCAAB": dict(_raw_hov.get("NCAAB") or {})} if isinstance(_raw_hov.get("NCAAB"), dict) else {}
        except Exception:
            roster_ov = {}

    hoops_txn_notes_by_key = {}
    hoops_rw_by_key = {}

    extra_espn_ymds = set()
    for _ent in old_ledger_by_id.values():
        if not isinstance(_ent, dict) or _ent.get("status") == "FINAL":
            continue
        _cdt = _parse_utc_iso(_ent.get("commence_time") or _ent.get("date_label"))
        if _cdt:
            extra_espn_ymds.add(_cdt.strftime("%Y%m%d"))
            extra_espn_ymds.add((_cdt - timedelta(days=1)).strftime("%Y%m%d"))
            extra_espn_ymds.add((_cdt + timedelta(days=1)).strftime("%Y%m%d"))

    t0 = time.time()
    print(f"[1/4] Building live {season_yr} D-I Men's CBB ratings + ESPN schedules ({len(extra_espn_ymds)} backfill dates) + theScore odds...", flush=True)
    with ThreadPoolExecutor(max_workers=3) as boot_pool:
        f_state = boot_pool.submit(ncaab.build_live_ncaab_state, season_yr, None, roster_ov)
        f_espn = boot_pool.submit(fetch_espn_hoops_events, now_utc, 5, 3, extra_espn_ymds)
        f_ts = boot_pool.submit(fetch_thescore_hoops_odds, now_utc, 4, 3)
        ncaab_state = f_state.result()
        espn_lookup, espn_free_odds = f_espn.result()
        ts_lookup, ts_free_odds, ts_stats = f_ts.result()
    print(f"[2/4] Core + ESPN + theScore synced in {time.time() - t0:.1f}s | Fetching basketball_ncaab odds...", flush=True)
    odds_games, key_slot, credits_rem = fetch_live_hoops_odds(ts_free_odds, espn_free_odds, free_only=free_only)
    odds_games = backfill_hoops_moneylines_from_espn(odds_games, espn_free_odds, espn_lookup)
    key_balances = check_hoops_odds_api_balances()

    # v338.1 Post-Slate 4-Source Men's CBB Breaking Wire (manual hoops_roster_overrides.json always wins Priority 1)
    _active_cbb_teams = []
    _seen_act_cbb = set()
    for _og_w in odds_games:
        for _fk_w, _ck_w in (("home_team", "home_code_hint"), ("away_team", "away_code_hint")):
            _tn_w = str(_og_w.get(_fk_w) or "").strip()
            _tc_w = canon_hoops_code(_og_w.get(_ck_w) or "")
            _k_w = canon_hoops_name(_tn_w)
            if _k_w and _k_w not in _seen_act_cbb:
                _seen_act_cbb.add(_k_w)
                _active_cbb_teams.append({"name": _tn_w, "code": _tc_w})
    auto_hoops_txns = fetch_auto_hoops_roster_transactions(now_utc, active_teams=_active_cbb_teams, player_box_map=ncaab_state.get("player_box_map"))
    if auto_hoops_txns:
        merged_ov = dict(roster_ov) if isinstance(roster_ov, dict) else {}
        nc_blk = dict(merged_ov.get("NCAAB") or {}) if isinstance(merged_ov.get("NCAAB"), dict) else {}
        manual_norm_keys = {canon_hoops_name(k) for k in nc_blk}
        for _tk, _tv in auto_hoops_txns.items():
            _cn = canon_hoops_name(_tk)
            hoops_txn_notes_by_key[_cn] = _tv["txn_note"]
            if _tv.get("rotowire_wire"):
                hoops_rw_by_key[_cn] = list(_tv["rotowire_wire"])
            if _tk not in nc_blk and _cn not in manual_norm_keys:
                nc_blk[_tk] = {
                    "out_players": _tv["out_players"],
                    "returning_players": _tv["returning_players"],
                    "cleared_players": _tv["cleared_players"],
                    "star_cleared": _tv["star_cleared"],
                    "star_verified_recent": _tv["star_verified_recent"],
                    "watch_notes": _tv["watch_notes"],
                    "note": _tv["txn_note"],
                }
        merged_ov["NCAAB"] = nc_blk
        roster_ov = merged_ov
        if hasattr(ncaab, "apply_ncaab_overrides_to_state"):
            ncaab.apply_ncaab_overrides_to_state(ncaab_state, roster_ov)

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
        ev_pre = lookup_espn_hoops_event(espn_lookup, og.get("away_code_hint", ""), og.get("home_code_hint", ""), af, hf, date_iso=normalize_utc_iso(og.get("commence_time") or "")[:10])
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
    seen_active_items = []
    steam_matched_cnt = 0

    for og in odds_games:
        home_full = str(og.get("home_team") or "").strip()
        away_full = str(og.get("away_team") or "").strip()
        commence_str = normalize_utc_iso(og.get("commence_time") or "")
        if not home_full or not away_full:
            continue

        # Pre-resolve ESPN event first so we get canonical ESPN codes, display names & exact tip-off timestamp (eliminates 'TBD' & 'Sat, 19 De' cards!)
        pre_home_c = canon_hoops_code(og.get("home_code_hint") or make_fallback_code(home_full))
        pre_away_c = canon_hoops_code(og.get("away_code_hint") or make_fallback_code(away_full))
        espn_ev = lookup_espn_hoops_event(espn_lookup, pre_away_c, pre_home_c, away_full, home_full, date_iso=commence_str[:10])
        if not commence_str and espn_ev and espn_ev.get("commence_time"):
            commence_str = normalize_utc_iso(espn_ev["commence_time"])

        # Limit active board to games within [-8 hours .. +72 hours] so daily hoops stays crisp
        comm_dt = _parse_utc_iso(commence_str)
        if comm_dt:
            if comm_dt > (now_utc + timedelta(hours=72)) or comm_dt < (now_utc - timedelta(hours=8)):
                continue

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

        date_iso = (commence_str[:10] if re.match(r"^\d{4}-\d{2}-\d{2}$", commence_str[:10]) else "") or (espn_ev or {}).get("date_iso") or now_utc.strftime("%Y-%m-%d")
        date_tok = date_iso.replace("-", "")
        game_id = f"NCAAB_{away_code}_{home_code}_{date_tok}"
        espn_eid = (espn_ev or {}).get("event_id")

        is_dup_active = (game_id in seen_gids) or bool(espn_eid and espn_eid in seen_espn_eids)
        if not is_dup_active:
            for sa_c, sh_c, sa_f, sh_f, s_dt in seen_active_items:
                if _hoops_teams_match_unordered(away_code, home_code, eval_away_name, eval_home_name, sa_c, sh_c, sa_f, sh_f) and _hoops_within_window(comm_dt, s_dt, 36):
                    is_dup_active = True
                    break
        if is_dup_active:
            continue
        seen_gids.add(game_id)
        if espn_eid:
            seen_espn_eids.add(espn_eid)
        seen_active_items.append((away_code, home_code, eval_away_name, eval_home_name, comm_dt))

        ts_od = lookup_thescore_hoops_odds(ts_lookup, date_iso, away_code, home_code, away_full, home_full)

        # T-3M PRE-TIP LOCK FIREWALL: Freeze cards 3 min before tip-off (live wall-clock check) so
        # mid-scrape straddles & halftime odds NEVER overwrite pre-tip lines!
        is_started = bool(_is_inside_tip_lock_window(comm_dt, now_utc) or (espn_ev and espn_ev["state"] in ("in", "post")))
        is_closing_backfill = False
        if is_started:
            preserved = old_games_by_id.get(game_id)
            if not preserved:
                for _cand_og in (old_payload.get("games") or []):
                    if not isinstance(_cand_og, dict):
                        continue
                    _c_dt_og = _parse_utc_iso(_cand_og.get("commence_time") or "")
                    if _hoops_teams_match_unordered(
                        away_code, home_code, eval_away_name, eval_home_name,
                        _cand_og.get("away_team", ""), _cand_og.get("home_team", ""),
                        _cand_og.get("away_full_name", ""), _cand_og.get("home_full_name", ""),
                    ) and _hoops_within_window(comm_dt, _c_dt_og, 36):
                        preserved = _cand_og
                        break
            if preserved:
                preserved = dict(preserved)
                preserved["is_card_locked"] = True
                if not preserved.get("locked_at_utc"):
                    _pl_gid, _pl_ent = _find_matching_hoops_entry(
                        old_ledger_by_id, game_id, away_code, home_code, eval_away_name, eval_home_name, comm_dt
                    )
                    preserved["locked_at_utc"] = ((_pl_ent or {}).get("pre_tip_snapshot") or {}).get("locked_at_utc") or now_iso
                games_slate.append(preserved)
                print(f"[PRE-TIP LOCK T-3m] Preserved frozen pre-tip lines for live/imminent {game_id}")
                continue
            # If we already have a frozen pre-tip receipt in historical_ledger, let LIVE CARRY-FORWARD restore it cleanly!
            _ex_lgid, _ex_lent = _find_matching_hoops_entry(
                old_ledger_by_id, game_id, away_code, home_code, eval_away_name, eval_home_name, comm_dt
            )
            if _ex_lent and isinstance(_ex_lent.get("pre_tip_snapshot"), dict) and _ex_lent["pre_tip_snapshot"].get("v250_model"):
                seen_gids.discard(game_id)
                if seen_active_items:
                    seen_active_items.pop()
                print(f"[PRE-TIP LOCK T-3m] Deferring {game_id} to frozen ledger snapshot carry-forward")
                continue
            if not (ts_od and ts_od.get("closing_home_sp") is not None):
                continue
            # Backfill missed-window started game from theScore's frozen closing receipt ONLY
            mkt = extract_consensus_markets([], home_full, away_full, ts_odds=ts_od)
            if not mkt:
                continue
            is_closing_backfill = True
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

        # v338.1 MARKET-SANITY STALE-STAR GUARD: If an unverified auto-wire star OUT dock (<= -2.0 pts)
        # contradicts >= 1.5 pts of sharp Vegas steam TOWARD that team, clear the stale dock!
        _st_home_cbb = float(mkt.get("spread_steam_home", 0.0) or 0.0)
        for _tm_rec_c, _st_tw_c in ((hm_state, -_st_home_cbb), (am_state, _st_home_cbb)):
            if isinstance(_tm_rec_c, dict) and float(_tm_rec_c.get("star_injury_delta", 0.0) or 0.0) <= -2.0 and (not _tm_rec_c.get("star_verified_recent")) and _st_tw_c >= 1.5:
                _tm_rec_c["star_injury_delta"] = 0.0
                _tm_rec_c["star_injury_total_delta"] = 0.0
                _tm_rec_c["star_cleared"] = True
                _tm_rec_c["star_injury_note"] = f"{_tm_rec_c.get('star_injury_note', '')} | MKT-SANITY: stale star dock cleared (Vegas steamed {_st_tw_c:+.1f})".strip(" |")
                print(f"[Hoops Market-Sanity Guard] Cleared stale star dock on {_tm_rec_c.get('display_name', '')} (Vegas moved {_st_tw_c:+.1f} pts toward team)")

        post_regime = (espn_ev or {}).get("postseason_regime") or ncaab.classify_hoops_postseason("", 2, date_iso)[0]
        post_round = (espn_ev or {}).get("tournament_round") or ""
        ev = ncaab.evaluate_ncaab_game(
            ncaab_state, away_code, home_code,
            mkt["home_spread"], mkt["total"],
            env_payload, circ_payload, v_info,
            away_name=eval_away_name, home_name=eval_home_name,
            tipoff_local_hour=tipoff_local_hour,
            postseason_regime=post_regime,
            spread_steam_home=mkt.get("spread_steam_home", 0.0),
            total_steam=mkt.get("total_steam", 0.0),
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
        sp_opp_badge = "DIVERGENCE" if ev.get("divergence_quarantined") else ("PASS" if (ev["sp_tier"] == "SMASH" and ev["conv_tier"] in ("TIER_A_X7", "TIER_B_X10", "TIER_E_X5")) else "TOO_CLOSE")
        open_home_sp = mkt.get("open_home_sp")
        open_tot = mkt.get("open_tot")
        _sp_gm_h = bool(ev.get("sp_is_gold_mine") and ev["pick_home"])
        _sp_ax_h = bool(ev.get("sp_is_apex_stack") and ev["pick_home"])
        _sp_gm_a = bool(ev.get("sp_is_gold_mine") and (not ev["pick_home"]))
        _sp_ax_a = bool(ev.get("sp_is_apex_stack") and (not ev["pick_home"]))
        _tot_gm = bool(ev.get("tot_is_gold_mine"))
        _tot_ax = bool(ev.get("tot_is_apex_stack"))
        props_board = [
            {
                "player": f"{home_code} Spread ({mkt['home_spread']:+.1f})",
                "team": home_code, "market_type": "spread", "is_home_spread": True, "is_away_player": False,
                "base_line": mkt["home_spread"], "open_line": open_home_sp,
                "base_odds_over": mkt["home_spread_odds"], "base_odds_under": mkt["away_spread_odds"],
                "tier_badge": ev["sp_tier"] if ev["pick_home"] else sp_opp_badge,
                "divergence_quarantined": ev["divergence_quarantined"],
                "is_gold_mine": _sp_gm_h, "gold_mine_tier": ev.get("sp_gold_mine_tier", "") if _sp_gm_h else "",
                "gold_mine_label": ev.get("sp_gold_mine_label", "") if _sp_gm_h else "", "gold_mine_meta": ev.get("sp_gold_mine_meta") if _sp_gm_h else None,
                "is_apex_stack": _sp_ax_h, "apex_tier": ev.get("sp_apex_tier", "") if _sp_ax_h else "",
                "apex_label": ev.get("sp_apex_label", "") if _sp_ax_h else "", "apex_meta": ev.get("sp_apex_meta") if _sp_ax_h else None,
                "apex_layers": int(ev.get("sp_apex_layers", 0) or 0) if _sp_ax_h else 0,
                "conv_tier": ev["conv_tier"] if ev["pick_home"] else "",
                "conv_label": ev["conv_label"] if ev["pick_home"] else "",
                "conv_priority": ev["conv_priority"] if ev["pick_home"] else 0.0,
                "hot_streak_veto": ev["hot_streak_veto"] if ev["pick_home"] else False,
                "reverse_steam_veto": ev.get("reverse_steam_veto", False) if ev["pick_home"] else False,
            },
            {
                "player": f"{away_code} Spread ({-mkt['home_spread']:+.1f})",
                "team": away_code, "market_type": "spread", "is_home_spread": False, "is_away_player": True,
                "base_line": -mkt["home_spread"], "open_line": (-open_home_sp if open_home_sp is not None else None),
                "base_odds_over": mkt["away_spread_odds"], "base_odds_under": mkt["home_spread_odds"],
                "tier_badge": ev["sp_tier"] if (not ev["pick_home"]) else sp_opp_badge,
                "divergence_quarantined": ev["divergence_quarantined"],
                "is_gold_mine": _sp_gm_a, "gold_mine_tier": ev.get("sp_gold_mine_tier", "") if _sp_gm_a else "",
                "gold_mine_label": ev.get("sp_gold_mine_label", "") if _sp_gm_a else "", "gold_mine_meta": ev.get("sp_gold_mine_meta") if _sp_gm_a else None,
                "is_apex_stack": _sp_ax_a, "apex_tier": ev.get("sp_apex_tier", "") if _sp_ax_a else "",
                "apex_label": ev.get("sp_apex_label", "") if _sp_ax_a else "", "apex_meta": ev.get("sp_apex_meta") if _sp_ax_a else None,
                "apex_layers": int(ev.get("sp_apex_layers", 0) or 0) if _sp_ax_a else 0,
                "conv_tier": ev["conv_tier"] if (not ev["pick_home"]) else "",
                "conv_label": ev["conv_label"] if (not ev["pick_home"]) else "",
                "conv_priority": ev["conv_priority"] if (not ev["pick_home"]) else 0.0,
                "hot_streak_veto": ev["hot_streak_veto"] if (not ev["pick_home"]) else False,
                "reverse_steam_veto": ev.get("reverse_steam_veto", False) if (not ev["pick_home"]) else False,
            },
            {
                "player": f"{away_code}@{home_code} Total ({ev['tot_dir']} {mkt['total']})",
                "team": home_code, "market_type": "total", "is_away_player": False,
                "base_line": mkt["total"], "open_line": open_tot,
                "base_odds_over": mkt["over_odds"], "base_odds_under": mkt["under_odds"],
                "tier_badge": ev["tot_tier"],
                "divergence_quarantined": ev["tot_divergence_quarantined"],
                "is_gold_mine": _tot_gm, "gold_mine_tier": ev.get("tot_gold_mine_tier", "") if _tot_gm else "",
                "gold_mine_label": ev.get("tot_gold_mine_label", "") if _tot_gm else "", "gold_mine_meta": ev.get("tot_gold_mine_meta") if _tot_gm else None,
                "is_apex_stack": _tot_ax, "apex_tier": ev.get("tot_apex_tier", "") if _tot_ax else "",
                "apex_label": ev.get("tot_apex_label", "") if _tot_ax else "", "apex_meta": ev.get("tot_apex_meta") if _tot_ax else None,
                "apex_layers": int(ev.get("tot_apex_layers", 0) or 0) if _tot_ax else 0,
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
        if pull_props and not free_only and og.get("id"):
            pull_live_hoops_book_props(og.get("id"), (ht.get("davinci_players") or []) + (at.get("davinci_players") or []))
        _active_cbb_ev = str(ev.get("engine_version") or getattr(ncaab, "ENGINE_VERSION_NCAAB", "v338.2_ncaab_centered55_platt_cal"))
        _act_lk_stat, _act_lk_dmin = _classify_hoops_lock_integrity(commence_str, now_iso, True, is_closing_backfill=is_closing_backfill)
        games_slate.append({
            "game_id": game_id,
            "league": "NCAAB",
            "engine_version": _active_cbb_ev,
            "is_card_locked": bool(is_started),
            "is_closing_backfill": bool(is_closing_backfill),
            "lock_integrity": _act_lk_stat,
            "lock_delta_min": _act_lk_dmin,
            "locked_at_utc": now_iso,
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
                    "three_pt_rate": ht.get("three_pt_rate", 36.0),
                    "off_rank": ht.get("off_rank"), "def_rank": ht.get("def_rank"),
                    "pace_rank": ht.get("pace_rank"), "def_pool_size": ht.get("def_pool_size", 364),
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
                    "star_injury_total_delta": ht.get("star_injury_total_delta", 0.0),
                    "star_injury_note": ht.get("star_injury_note", ""),
                    "txn_note": hoops_txn_notes_by_key.get(canon_hoops_name(eval_home_name), ""),
                    "txn_alert": bool(hoops_txn_notes_by_key.get(canon_hoops_name(eval_home_name))),
                    "hc_changed": ht.get("hc_changed", False), "star_out_lock": ht.get("star_out_lock", False),
                    "starting_lineup": list(ht.get("starting_lineup") or []),
                    "forensic_lineup": ht.get("forensic_lineup") or {"source": "sdv_player_box", "starters": [], "bench": []},
                    "davinci_players": [dict(x) for x in (ht.get("davinci_players") or [])],
                    "rotowire_wire": list(hoops_rw_by_key.get(canon_hoops_name(eval_home_name)) or []),
                },
                "away": {
                    "games_played": at.get("games_played", 0),
                    "adj_o": at["adj_o"], "adj_d": at["adj_d"], "net_rtg": at["net_rtg"],
                    "three_pt_rate": at.get("three_pt_rate", 36.0),
                    "off_rank": at.get("off_rank"), "def_rank": at.get("def_rank"),
                    "pace_rank": at.get("pace_rank"), "def_pool_size": at.get("def_pool_size", 364),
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
                    "star_injury_total_delta": at.get("star_injury_total_delta", 0.0),
                    "star_injury_note": at.get("star_injury_note", ""),
                    "txn_note": hoops_txn_notes_by_key.get(canon_hoops_name(eval_away_name), ""),
                    "txn_alert": bool(hoops_txn_notes_by_key.get(canon_hoops_name(eval_away_name))),
                    "hc_changed": at.get("hc_changed", False), "star_out_lock": at.get("star_out_lock", False),
                    "starting_lineup": list(at.get("starting_lineup") or []),
                    "forensic_lineup": at.get("forensic_lineup") or {"source": "sdv_player_box", "starters": [], "bench": []},
                    "davinci_players": [dict(x) for x in (at.get("davinci_players") or [])],
                    "rotowire_wire": list(hoops_rw_by_key.get(canon_hoops_name(eval_away_name)) or []),
                },
            },
            "v250_model": {
                "engine_version": _active_cbb_ev,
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
                "reverse_steam_veto": ev.get("reverse_steam_veto", False), "steam_for_pick": ev.get("steam_for_pick", 0.0),
                "pz_edge_home": ev["pz_edge_home"], "is_mature": ev["is_mature"], "min_gp": ev["min_gp"], "is_conf_play": ev.get("is_conf_play", False),
                "tot_dir": ev["tot_dir"], "tot_win_prob": ev["tot_win_prob"],
                "tot_ev_pct": ev["tot_ev_pct"], "tot_tier": ev["tot_tier"],
                "tot_trigger_label": ev["tot_trigger_label"], "tot_priority": ev["tot_priority"],
                "sp_gap": ev.get("sp_gap"), "tot_gap": ev.get("tot_gap"),
                "sp_win_prob_raw": ev.get("sp_win_prob_raw"), "tot_win_prob_raw": ev.get("tot_win_prob_raw"),
                "sp_platt_lambda": ev.get("sp_platt_lambda", 0.618), "tot_platt_lambda": ev.get("tot_platt_lambda", 0.550),
                "k_ml": ev.get("k_ml", 0.140), "ml_home_prob": ev.get("ml_home_prob"), "ml_away_prob": ev.get("ml_away_prob"),
                "is_gold_mine": bool(ev.get("sp_is_gold_mine")), "is_apex_stack": bool(ev.get("sp_is_apex_stack")),
                "tot_is_gold_mine": bool(ev.get("tot_is_gold_mine")), "tot_is_apex_stack": bool(ev.get("tot_is_apex_stack")),
                "safe_cushion": ev["safe_cushion"],
                "cbb_breakdown": ev.get("cbb_breakdown"),
            },
            "props_board": props_board,
        })

    # LIVE IN-PROGRESS CARRY-FORWARD (v337.6):
    # Keep started / in-progress CBB games on hoops_data.json["games"] (with frozen pre-tip lines)
    # even after theScore/Odds API drops them at tip-off, until ESPN/theScore marks them FINAL!
    carried_live = 0
    old_games_list = [og for og in (old_payload.get("games") or []) if isinstance(og, dict) and og.get("game_id")]

    def _is_already_in_slate(g_id, a_c, h_c, a_f, h_f, c_dt):
        if g_id and g_id in seen_gids:
            return True
        for sa_c, sh_c, sa_f, sh_f, s_dt in seen_active_items:
            if _hoops_teams_match_unordered(a_c, h_c, a_f, h_f, sa_c, sh_c, sa_f, sh_f) and _hoops_within_window(c_dt, s_dt, 36):
                return True
        return False

    def _is_game_finished(a_c, h_c, a_f, h_f, d_iso):
        ev_c = lookup_espn_hoops_event(espn_lookup, a_c, h_c, a_f, h_f, date_iso=d_iso)
        if ev_c and (ev_c.get("state") == "post" or ev_c.get("completed")):
            return True, ev_c
        ts_f = lookup_thescore_hoops_final(ts_lookup, d_iso, a_c, h_c, a_f, h_f)
        if ts_f:
            return True, ts_f
        return False, ev_c

    for og in old_games_list:
        o_gid = og.get("game_id", "")
        o_ac = canon_hoops_code(og.get("away_team", ""))
        o_hc = canon_hoops_code(og.get("home_team", ""))
        o_af = og.get("away_full_name") or o_ac
        o_hf = og.get("home_full_name") or o_hc
        o_comm = normalize_utc_iso(og.get("commence_time") or "")
        o_dt = _parse_utc_iso(o_comm)
        if not o_dt:
            continue
        if _is_already_in_slate(o_gid, o_ac, o_hc, o_af, o_hf, o_dt):
            continue
        hrs_since = (now_utc - o_dt).total_seconds() / 3600.0
        d_iso_o = o_comm[:10]
        is_fin, ev_o = _is_game_finished(o_ac, o_hc, o_af, o_hf, d_iso_o)
        if is_fin:
            continue
        is_live_espn = bool(ev_o and ev_o.get("state") == "in")
        if not (is_live_espn or (-(PRE_TIP_LOCK_LEAD_MINUTES / 60.0) <= hrs_since <= 4.5)):
            continue
        og = dict(og)
        og["is_card_locked"] = True
        games_slate.append(og)
        seen_gids.add(o_gid)
        seen_active_items.append((o_ac, o_hc, o_af, o_hf, o_dt))
        carried_live += 1

    # Self-heal fallback: if a live game was already dropped from old_games on an earlier run
    # (only surviving in historical_ledger.entries with pre_tip_snapshot), restore it to games_slate until FINAL!
    for l_gid, l_ent in (old_ledger_by_id or {}).items():
        if not isinstance(l_ent, dict) or l_ent.get("status") == "FINAL":
            continue
        snap = l_ent.get("pre_tip_snapshot")
        if not isinstance(snap, dict) or not snap.get("v250_model"):
            continue
        l_ac = canon_hoops_code(l_ent.get("away_team", ""))
        l_hc = canon_hoops_code(l_ent.get("home_team", ""))
        l_af = l_ent.get("away_full_name") or l_ac
        l_hf = l_ent.get("home_full_name") or l_hc
        l_comm = normalize_utc_iso(l_ent.get("commence_time") or "")
        l_dt = _parse_utc_iso(l_comm)
        if not l_dt:
            continue
        if _is_already_in_slate(l_gid, l_ac, l_hc, l_af, l_hf, l_dt):
            continue
        hrs_since = (now_utc - l_dt).total_seconds() / 3600.0
        d_iso_l = l_comm[:10]
        is_fin, ev_l = _is_game_finished(l_ac, l_hc, l_af, l_hf, d_iso_l)
        if is_fin:
            continue
        is_live_espn = bool(ev_l and ev_l.get("state") == "in")
        if not (is_live_espn or (-(PRE_TIP_LOCK_LEAD_MINUTES / 60.0) <= hrs_since <= 4.5)):
            continue
        vm_l = dict(snap.get("v250_model") or {})
        v_hsp = float(snap.get("vegas_home_sp") if snap.get("vegas_home_sp") is not None else vm_l.get("vegas_home_sp", 0.0))
        v_tot = float(snap.get("vegas_tot") if snap.get("vegas_tot") is not None else vm_l.get("vegas_tot", 144.5))
        o_hsp = snap.get("open_home_sp")
        o_tot = snap.get("open_tot")
        sr_l = l_ent.get("spread_record") or {}
        tr_l = l_ent.get("total_record") or {}
        mr_l = l_ent.get("ml_record") or {}
        pick_h = bool(vm_l.get("pick_home", sr_l.get("is_home", True)))
        sp_tier = str(sr_l.get("tier_badge") or vm_l.get("sp_tier") or "TOO_CLOSE")
        tot_tier = str(tr_l.get("tier_badge") or vm_l.get("tot_tier") or "TOO_CLOSE")
        sp_opp_b = "DIVERGENCE" if sp_tier == "DIVERGENCE" else "TOO_CLOSE"
        re_props = [
            {
                "player": f"{l_hc} Spread ({v_hsp:+.1f})",
                "team": l_hc, "market_type": "spread", "is_home_spread": True, "is_away_player": False,
                "base_line": v_hsp, "open_line": o_hsp, "base_odds_over": -110, "base_odds_under": -110,
                "tier_badge": sp_tier if pick_h else sp_opp_b,
                "divergence_quarantined": (sp_tier == "DIVERGENCE"),
                "conv_tier": vm_l.get("conv_tier", "") if pick_h else "",
                "conv_label": vm_l.get("conv_label", "") if pick_h else "",
                "conv_priority": vm_l.get("conv_priority", 0.0) if pick_h else 0.0,
            },
            {
                "player": f"{l_ac} Spread ({-v_hsp:+.1f})",
                "team": l_ac, "market_type": "spread", "is_home_spread": False, "is_away_player": True,
                "base_line": -v_hsp, "open_line": (-float(o_hsp) if o_hsp is not None else None), "base_odds_over": -110, "base_odds_under": -110,
                "tier_badge": sp_tier if (not pick_h) else sp_opp_b,
                "divergence_quarantined": (sp_tier == "DIVERGENCE"),
                "conv_tier": vm_l.get("conv_tier", "") if (not pick_h) else "",
                "conv_label": vm_l.get("conv_label", "") if (not pick_h) else "",
                "conv_priority": vm_l.get("conv_priority", 0.0) if (not pick_h) else 0.0,
            },
            {
                "player": f"{l_ac}@{l_hc} Total ({vm_l.get('tot_dir', tr_l.get('direction', 'O'))} {v_tot})",
                "team": l_hc, "market_type": "total", "is_away_player": False,
                "base_line": v_tot, "open_line": o_tot, "base_odds_over": -110, "base_odds_under": -110,
                "tier_badge": tot_tier,
                "divergence_quarantined": (tot_tier == "DIVERGENCE"),
                "conv_tier": "TOT_SMASH" if tot_tier == "SMASH" else "",
                "conv_label": vm_l.get("tot_trigger_label", ""),
                "conv_priority": vm_l.get("tot_priority", 0.0),
            },
        ]
        ml_odds_l = mr_l.get("ml_odds")
        if ml_odds_l is not None:
            ml_tm = canon_hoops_code(mr_l.get("pick_team") or l_hc)
            ml_is_h = (ml_tm == l_hc)
            ml_px = int(round(float(ml_odds_l)))
            re_props.append({
                "player": f"{ml_tm} ML ({ml_px:+d})",
                "team": ml_tm, "market_type": "moneyline", "is_away_player": (not ml_is_h),
                "base_line": 0.0, "base_odds_over": ml_px, "base_odds_under": -110,
                "is_underdog": (ml_px > 0),
                "divergence_quarantined": (sp_tier == "DIVERGENCE"),
                "tier_badge": "DIVERGENCE" if sp_tier == "DIVERGENCE" else "",
            })
        env_l = dict(snap.get("environmental_payload") or {})
        tt_l = dict(snap.get("team_telemetry") or {})
        games_slate.append({
            "game_id": l_gid, "league": "NCAAB",
            "is_card_locked": True,
            "locked_at_utc": snap.get("locked_at_utc") or now_iso,
            "away_team": l_ac, "home_team": l_hc,
            "away_full_name": l_af, "home_full_name": l_hf,
            "unrated_team_alert": False,
            "commence_time": l_comm, "tipoff_local_hour": 19,
            "neutral_site": bool(snap.get("neutral_site", l_ent.get("neutral_site", False))),
            "postseason_regime": l_ent.get("postseason_regime", "REGULAR"),
            "tournament_round": "",
            "odds_source": snap.get("odds_source", "locked_receipt"),
            "open_home_sp": o_hsp, "open_tot": o_tot,
            "spread_steam_home": round(v_hsp - float(o_hsp), 1) if o_hsp is not None else 0.0,
            "total_steam": round(v_tot - float(o_tot), 1) if o_tot is not None else 0.0,
            "venue_name": snap.get("venue_name") or env_l.get("venue_name") or l_ent.get("venue_name", ""),
            "venue_city": env_l.get("venue_city", ""), "venue_state": env_l.get("venue_state", ""),
            "venue_elev_m": snap.get("venue_elev_m", env_l.get("elevation_m", 180)),
            "sightline_type": snap.get("sightline_type", env_l.get("sightline_type", "campus")),
            "is_top25": bool((tt_l.get("home") or {}).get("poll_rank") or (tt_l.get("away") or {}).get("poll_rank")),
            "home_conf": (tt_l.get("home") or {}).get("conference", ""),
            "away_conf": (tt_l.get("away") or {}).get("conference", ""),
            "environmental_payload": env_l,
            "circadian_payload": dict(snap.get("circadian_payload") or {}),
            "team_telemetry": tt_l,
            "v250_model": vm_l,
            "props_board": re_props,
        })
        seen_gids.add(l_gid)
        seen_active_items.append((l_ac, l_hc, l_af, l_hf, l_dt))
        carried_live += 1

    if carried_live:
        print(f"[LIVE CARRY-FORWARD - NCAAB] Kept {carried_live} in-progress Men's CBB game(s) on Picks Board with frozen pre-tip lines.", flush=True)

    # Assign Flagship 6-Pack & Porky's 6-Pack Fades by VERIFIED BLOCK 3 + AUTO POSTSEASON PRIORITY (v337.6 — pre-tip only)
    cands = []
    porkys_by_gid = {}
    for g in games_slate:
        _g_dt = _parse_utc_iso(g.get("commence_time"))
        if (_g_dt and _is_inside_tip_lock_window(_g_dt, now_utc)) or g.get("is_card_locked"):
            continue
        vm = g["v250_model"]
        sp_prio = float(vm.get("conv_priority", 0.0) or 0.0)
        tot_prio = float(vm.get("tot_priority", 0.0) or 0.0)
        if vm["sp_tier"] == "SMASH" and not vm.get("reverse_steam_veto") and sp_prio >= 100.0 and abs(vm["pick_line"]) <= BLOWOUT_SMASH_CAP:
            _sp_gap = abs(float(vm["pick_line"]) - float(vm["pick_fair"]))
            _sp_tier_bkt = int(sp_prio // 50) * 50
            _sp_sweet = 1 if (1.5 <= _sp_gap <= 4.5) else 0
            _sp_out_pen = 0 if _sp_gap <= 5.5 else -1
            _sp_rank_key = (
                1 if vm.get("is_apex_stack") else 0,
                1 if vm.get("is_gold_mine") else 0,
                _sp_tier_bkt,
                _sp_out_pen,
                _sp_sweet,
                round(min(22.0, float(vm.get("sp_ev_pct", 0.0))), 2),
                -round(abs(_sp_gap - 3.0), 2),
            )
            cands.append((_sp_rank_key, g["game_id"], "spread"))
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
            _t_gap = abs(float(vm["fair_tot"]) - float(vm["vegas_tot"]))
            _t_tier_bkt = int(tot_prio // 50) * 50
            _t_sweet = 1 if (2.5 <= _t_gap <= 5.5) else 0
            _t_out_pen = 0 if _t_gap <= 6.5 else -1
            _t_rank_key = (
                1 if vm.get("tot_is_apex_stack") else 0,
                1 if vm.get("tot_is_gold_mine") else 0,
                _t_tier_bkt,
                _t_out_pen,
                _t_sweet,
                round(min(22.0, float(vm.get("tot_ev_pct", 0.0))), 2),
                -round(abs(_t_gap - 3.5), 2),
            )
            cands.append((_t_rank_key, g["game_id"], "total"))

    # Rank top-6 Porky's traps into 3-Pick Core (Day-Shift Trap #1-3) + 3-Pick Flex
    ranked_porkys = sorted(porkys_by_gid.items(), key=lambda kv: float(kv[1].get("trap_ev_pct", 0.0)))
    porkys_by_gid = {}
    for p_idx, (pgid, pval) in enumerate(ranked_porkys[:6], 1):
        pval = dict(pval)
        pval["porkys_slot"] = f"DAY-SHIFT TRAP #{p_idx}" if p_idx <= 3 else f"KEEP IT IN YOUR PANTS #{p_idx}"
        pval["is_core_three"] = (p_idx <= 3)
        porkys_by_gid[pgid] = pval

    cands.sort(key=lambda x: x[0], reverse=True)
    flagship_slots = {}
    used_g, sp_n, tot_n, slot_i = set(), 0, 0, 0
    has_post = any(g.get("postseason_regime", "REGULAR") != "REGULAR" for g in games_slate)
    tot_cap = 3 if has_post else 1
    for prio_v, gid, mk in cands:
        if slot_i >= 6:
            break
        if gid in used_g:
            continue
        if mk == "spread" and sp_n >= 5:
            continue
        if mk == "total" and tot_n >= tot_cap:
            continue
        slot_i += 1
        used_g.add(gid)
        lbl = f"MÉNAGE À TROIS #{slot_i}" if slot_i <= 3 else f"6-PACK FLEX #{slot_i}"
        flagship_slots.setdefault(gid, {})[f"{mk}_slot"] = lbl
        if mk == "spread": sp_n += 1
        else: tot_n += 1

    if HAS_WHY_ENGINE:
        _why_cbb_cnt = why_eng.attach_hoops_why_bullets(games_slate)
        print(f"[WHY Engine - NCAAB] Attached deterministic WHY receipts to {_why_cbb_cnt} Men's CBB game(s) ($0).", flush=True)

    updated_ledger = update_and_grade_hoops_ledger(
        old_payload.get("historical_ledger"), games_slate, espn_lookup, ts_lookup, now_utc, flagship_slots, porkys_by_gid
    )
    updated_dv_cal = old_payload.get("davinci_calibration") if isinstance(old_payload.get("davinci_calibration"), dict) else None
    if HAS_DV_CAL:
        def _resolve_cbb_espn_eid(ent):
            dt_e = ent.get("date_label") or str(ent.get("commence_time") or "")[:10]
            hit = lookup_espn_hoops_event(
                espn_lookup, ent.get("away_team", ""), ent.get("home_team", ""),
                ent.get("away_full_name", ""), ent.get("home_full_name", ""), date_iso=dt_e
            )
            if hit and hit.get("event_id"):
                return str(hit["event_id"]), bool(hit.get("swapped"))
            return "", False
        updated_dv_cal = dv_cal.update_davinci_calibration(
            updated_dv_cal,
            updated_ledger.get("entries") or {},
            sport="ncaab",
            espn_event_id_resolver=_resolve_cbb_espn_eid,
            now_utc=now_utc,
        )
    ncaab.save_venue_cache()

    hoops_payload = {
        "slate_info": {
            "league": "NCAAB",
            "season": season_yr,
            "last_updated": now_iso,
            "telemetry_version": "v338.3_ncaab_versioned_lock_integrity_living_gate_shadow",
            "odds_api_key_slot": key_slot,
            "odds_api_credits_remaining": credits_rem,
            "key_1_credits_remaining": key_balances.get("key_1_remaining"),
            "key_2_credits_remaining": key_balances.get("key_2_remaining"),
            "thescore_events_synced": ts_stats.get("events_with_odds", 0),
            "thescore_open_close_matched": steam_matched_cnt,
            "teams_rated": len(ncaab_state["ranked"]),
            "pbp_games_loaded": ncaab_state.get("pbp_games_loaded", 0),
            "games_active": len(games_slate),
            "ranked_teams": ncaab_state["ranked_names"],
        },
        "games": games_slate,
        "historical_ledger": updated_ledger,
        "davinci_calibration": updated_dv_cal,
    }
    if HAS_LIVING_GATE:
        try:
            _lg_cbb = living_gate.attach_hoops_living_gate(hoops_payload) or {}
            _cbb_sp = len(_lg_cbb.get("top3_spread") or [])
            _cbb_to = len(_lg_cbb.get("top3_total") or [])
            print(f"[Living Meta-Gate v2.0 Shadow - NCAAB] Top-3 (SP:{_cbb_sp}, TO:{_cbb_to}) across {len(games_slate)} active games [read-only].", flush=True)
        except Exception as _lg_h_err:
            print(f"[Living Meta-Gate Shadow Notice - NCAAB] {_lg_h_err}", flush=True)
    return hoops_payload


def write_atomic_json(payload, filepath=HOOPS_DATA_FILE):
    assert os.path.basename(str(filepath)) == "hoops_data.json", f"ISOLATION VIOLATION: hoops_scraper cannot write {filepath}"
    tmp = f"{filepath}.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    os.replace(tmp, filepath)


def main():
    parser = argparse.ArgumentParser(description="DixPix Men's CBB Isolated Live Scraper (v337.5 — theScore + ESPN ML + Free-Odds Mode)")
    parser.add_argument("--once", action="store_true", help="Run a single scrape/grade pass and exit (default for GitHub Actions).")
    parser.add_argument("--free-odds", action="store_true", help="Skip The Odds API ($0 credits) and run on theScore + ESPN Moneylines.")
    parser.add_argument("--props", action="store_true", help="Optional Phase 2: Pull live Odds API player props into davinci_players.book_props (default OFF = $0).")
    parser.add_argument("--daemon", action="store_true", help="Run continuously every 4 hours.")
    args = parser.parse_args()
    free_mode = bool(args.free_odds) or (os.environ.get("DIXPIX_FREE_ODDS_ONLY", "").strip().lower() in ("1", "true", "yes"))
    pull_props_mode = bool(args.props) or (os.environ.get("DIXPIX_PULL_PLAYER_PROPS", "").strip().lower() in ("1", "true", "yes"))

    if args.daemon:
        print("=========================================================")
        print(" DIXPIX MEN'S CBB ENGINE — ISOLATED HOOPS DAEMON (v337.5)")
        print(f" Target Feed: ./{HOOPS_DATA_FILE} | Cadence: {POLL_INTERVAL_SECONDS}s | Free-Odds: {free_mode}")
        print("=========================================================")
        while True:
            try:
                payload = build_hoops_payload(free_only=free_mode, pull_props=pull_props_mode)
                write_atomic_json(payload)
                si = payload["slate_info"]
                print(f"[SUCCESS] Wrote {HOOPS_DATA_FILE}: {si['games_active']} active games | {si['teams_rated']} D-I teams | Key: {si['odds_api_key_slot']} ({si['odds_api_credits_remaining']}) | theScore: {si['thescore_events_synced']}g ({si['thescore_open_close_matched']} w/steam)")
            except Exception as e:
                print(f"[ERROR] Hoops daemon pass failed: {e}")
            time.sleep(POLL_INTERVAL_SECONDS)
    else:
        payload = build_hoops_payload(free_only=free_mode, pull_props=pull_props_mode)
        write_atomic_json(payload)
        si = payload["slate_info"]
        print(f"[SUCCESS] Wrote {HOOPS_DATA_FILE}: {si['games_active']} active games | {si['teams_rated']} D-I teams | Key: {si['odds_api_key_slot']} ({si['odds_api_credits_remaining']}) | theScore: {si['thescore_events_synced']}g ({si['thescore_open_close_matched']} w/steam)")


if __name__ == "__main__":
    main()
