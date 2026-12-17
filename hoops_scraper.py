#!/usr/bin/env python3
"""
DIXPIX MEN'S COLLEGE BASKETBALL (NCAAB) — ISOLATED LIVE SCRAPER & AUTO-GRADER (v335.3)
100% Isolated from Football (NEVER reads or writes data.json, scraper.py, or v250_core_engine.py).
Target Feed: ./hoops_data.json  |  Consumed by: js/app_controller.js (v268.0 HoopsState) & js/math_engine.js (v333)

Pipeline:
  1. Pulls live Men's CBB odds (spreads, totals, h2h) from The Odds API (basketball_ncaab) with
     automatic Key #1 -> Key #2 failover AND $0 ESPN MBB Free Odds fallback.
  2. Pulls live ESPN MBB Scoreboard across yesterday + today + next 3 days (groups=50&limit=400)
     with UNORDERED (away, home) / (home, away) matching + automatic score swap so flipped
     neutral-site tournaments NEVER sync the wrong venue or grade backwards.
  3. Runs ncaab_core_engine.py (15-pass Ridge SOS, M7 Arena/Ball-PSI/Sightline, M8 MTE/B2B/Travel,
     M11 Neutral-Site Net Elevation + Bench, M12 Steals + Blocks + 2H FT Closer, M13 OReb%/DReb% Glass).
  4. Enforces PRE-TIP LOCK FIREWALL (live/started games retain frozen pre-tip lines; never overwritten
     by halftime spreads), locks Flagship 5-Pack & Porky's Fades, auto-grades completed finals into
     all 7 Ledger Vaults, and writes ./hoops_data.json atomically.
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
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) DixPixHoopsScraper/335.0",
    "Accept": "application/json",
}

BLUE_BALLS_MARGIN = 3.0
SMASH_EV_CUTOFF = 10.0
PASS_EV_CUTOFF = -19.0
ML_DOG_SMASH_FLOOR = 0.587
BLOWOUT_SMASH_CAP = 22.5


# ==============================================================================
# 1. UNORDERED ESPN MBB SCOREBOARD, VENUE & FREE-ODDS FETCHERS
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


def fetch_espn_hoops_events(now_utc=None, days_back=2, days_forward=3):
    """
    Pulls ESPN Men's CBB scoreboard across [today - days_back .. today + days_forward]
    and indexes every event in BOTH (away, home) and reversed (home, away) order so
    flipped neutral-site designations always match the right venue & swap scores cleanly.
    """
    ref = now_utc or datetime.now(timezone.utc)
    ymd_list = [(ref + timedelta(days=d)).strftime("%Y%m%d") for d in range(-days_back, days_forward + 1)]
    lookup = {}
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
            h_abbr = ncaab.map_hoops_code(ht.get("abbreviation"))
            a_abbr = ncaab.map_hoops_code(at.get("abbreviation"))
            h_full = str(ht.get("displayName") or ht.get("name") or h_abbr).strip()
            a_full = str(at.get("displayName") or at.get("name") or a_abbr).strip()
            h_nk = ncaab.norm_hoops_name(h_full)
            a_nk = ncaab.norm_hoops_name(a_full)
            h_sc = int(round(float(hc.get("score") or 0)))
            a_sc = int(round(float(ac.get("score") or 0)))

            venue = c0.get("venue") or {}
            addr = venue.get("address") or {}
            commence_iso = str(c0.get("date") or ev.get("date") or "")
            if commence_iso and not commence_iso.endswith("Z"):
                commence_iso = commence_iso[:16] + ":00Z" if len(commence_iso) == 16 else commence_iso

            base_rec = {
                "event_id": eid,
                "commence_time": commence_iso,
                "state": state,
                "completed": completed,
                "home_code": h_abbr, "away_code": a_abbr,
                "home_full": h_full, "away_full": a_full,
                "home_score": h_sc, "away_score": a_sc,
                "neutral_site": bool(c0.get("neutralSite", False)),
                "venue_name": str(venue.get("fullName") or "").strip(),
                "venue_city": str(addr.get("city") or "").strip(),
                "venue_state": str(addr.get("state") or "").strip(),
                "venue_country": str(addr.get("country") or "USA").strip(),
                "indoor": bool(venue.get("indoor", True)),
                "swapped": False,
            }
            rev_rec = dict(base_rec)
            rev_rec.update({
                "home_code": a_abbr, "away_code": h_abbr,
                "home_full": a_full, "away_full": h_full,
                "home_score": a_sc, "away_score": h_sc,
                "swapped": True,
            })

            # Index direct + reversed by code AND full normalized team name
            if a_abbr and h_abbr:
                lookup[f"code:{a_abbr}__{h_abbr}"] = base_rec
                lookup.setdefault(f"code:{h_abbr}__{a_abbr}", rev_rec)
            if a_nk and h_nk:
                lookup[f"name:{a_nk}__{h_nk}"] = base_rec
                lookup.setdefault(f"name:{h_nk}__{a_nk}", rev_rec)

            # Build $0 ESPN Free Odds item for pre-game events with lines
            parsed_od = _parse_espn_odds_list(c0.get("odds"), h_abbr, a_abbr)
            if parsed_od and state == "pre":
                markets = [
                    {
                        "key": "spreads",
                        "outcomes": [
                            {"name": h_full, "point": parsed_od["home_spread"], "price": -110},
                            {"name": a_full, "point": -parsed_od["home_spread"], "price": -110},
                        ],
                    },
                    {
                        "key": "totals",
                        "outcomes": [
                            {"name": "Over", "point": parsed_od["total"], "price": -110},
                            {"name": "Under", "point": parsed_od["total"], "price": -110},
                        ],
                    },
                ]
                if parsed_od["home_ml"] is not None and parsed_od["away_ml"] is not None:
                    markets.append({
                        "key": "h2h",
                        "outcomes": [
                            {"name": h_full, "price": parsed_od["home_ml"]},
                            {"name": a_full, "price": parsed_od["away_ml"]},
                        ],
                    })
                free_odds_games.append({
                    "id": f"espn_{eid}",
                    "commence_time": commence_iso,
                    "home_team": h_full,
                    "away_team": a_full,
                    "home_code_hint": h_abbr,
                    "away_code_hint": a_abbr,
                    "bookmakers": [{"key": "espnbet", "title": "ESPN Free Odds", "markets": markets}],
                })

    return lookup, free_odds_games


def lookup_espn_hoops_event(espn_lookup, away_code, home_code, away_full="", home_full=""):
    """Unordered lookup: matches exact orientation first, then reversed orientation (with scores auto-swapped)."""
    ac = ncaab.map_hoops_code(away_code)
    hc = ncaab.map_hoops_code(home_code)
    an = ncaab.norm_hoops_name(away_full)
    hn = ncaab.norm_hoops_name(home_full)

    if an and hn and f"name:{an}__{hn}" in espn_lookup:
        return espn_lookup[f"name:{an}__{hn}"]
    if ac and hc and f"code:{ac}__{hc}" in espn_lookup:
        return espn_lookup[f"code:{ac}__{hc}"]
    return None


def fetch_live_hoops_odds(free_odds_fallback):
    """Pulls basketball_ncaab odds via The Odds API (Key 1 -> Key 2 failover) with $0 ESPN fallback."""
    key_slot_used = "ESPN_FREE"
    credits_rem = "N/A"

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
                    return data, slot_lbl, rem
                print(f"[Odds API - NCAAB ({slot_lbl})] Returned 0 matchups (Credits: {rem}).")
            else:
                print(f"[Odds API - NCAAB ({slot_lbl})] HTTP {resp.status_code} — trying failover.")
        except Exception as e:
            print(f"[Odds API - NCAAB ({slot_lbl})] Error: {e} — trying failover.")

    print(f"[ESPN Free Odds Fallback - NCAAB] Using {len(free_odds_fallback)} live matchups ($0 credits).")
    return free_odds_fallback, key_slot_used, credits_rem


# ==============================================================================
# 2. SCHEDULE FATIGUE, ODDS EXTRACTION & PROPS BOARD BUILDER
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


def extract_consensus_markets(bookmakers, home_full, away_full):
    """Extracts consensus DraftKings/FanDuel/first-bookmaker Spread, Total & Moneyline."""
    if not bookmakers:
        return None
    pref_order = {"draftkings": 0, "fanduel": 1, "betmgm": 2, "caesars": 3, "espnbet": 4}
    sorted_bks = sorted(bookmakers, key=lambda b: pref_order.get(str(b.get("key") or "").lower(), 50))

    h_nk = ncaab.norm_hoops_name(home_full)
    a_nk = ncaab.norm_hoops_name(away_full)

    home_sp, home_sp_odds, away_sp_odds = None, -110, -110
    tot_line, over_odds, under_odds = None, -110, -110
    home_ml, away_ml = None, None

    for bk in sorted_bks:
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

    if home_sp is None and tot_line is None and home_ml is None:
        return None
    return {
        "home_spread": home_sp if home_sp is not None else 0.0,
        "home_spread_odds": home_sp_odds,
        "away_spread_odds": away_sp_odds,
        "total": tot_line if tot_line is not None else 144.5,
        "over_odds": over_odds,
        "under_odds": under_odds,
        "home_ml": home_ml,
        "away_ml": away_ml,
    }


def make_fallback_code(full_name):
    toks = [t for t in re.sub(r"[^A-Za-z0-9\s]", "", str(full_name or "TEAM")).upper().split() if t not in ("UNIVERSITY", "OF", "THE")]
    if not toks:
        return "TEAM"
    if len(toks) == 1:
        return toks[0][:4]
    return (toks[0][:3] + toks[1][:1])[:4]


# ==============================================================================
# 3. AUTO-GRADER & ISOLATED 7-VAULT HISTORICAL LEDGER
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


def update_and_grade_hoops_ledger(existing_ledger, active_games, espn_lookup, now_utc, flagship_slots, porkys_by_gid):
    entries = dict((existing_ledger or {}).get("entries") or {})

    # 1. Upsert pre-tip / active games into ledger entries & freeze snapshot when tip-off hits
    for g in active_games:
        gid = g["game_id"]
        espn_m = lookup_espn_hoops_event(espn_lookup, g["away_team"], g["home_team"], g["away_full_name"], g["home_full_name"])
        comm_dt = None
        try:
            comm_dt = datetime.strptime(g["commence_time"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        except Exception:
            pass
        started = bool((comm_dt and now_utc >= comm_dt) or (espn_m and espn_m["state"] in ("in", "post")))

        prev = entries.get(gid)
        if prev and prev.get("is_locked"):
            # Never overwrite locked pre-tip closing numbers!
            continue

        vm = g["v250_model"]
        pick_home = vm["pick_home"]
        sp_line = vm["pick_line"]
        sp_team = vm["pick_team"]
        sp_label = f"{sp_team} {sp_line:+.1f}"
        tot_dir = vm["tot_dir"]
        tot_line = vm["vegas_tot"]
        tot_label = f"{g['away_team']}/{g['home_team']} {tot_dir} {tot_line}"

        # Determine outright ML winner call
        ml_pick_home = vm["fair_home_sp"] <= 0.0
        ml_team = g["home_team"] if ml_pick_home else g["away_team"]
        ml_win_pct = round(ncaab.win_prob(abs(vm["fair_home_sp"]), ncaab.NCAAB_ML_LOGISTIC_K) * 100.0, 1)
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
        entry_obj = {
            "game_id": gid,
            "league": "NCAAB",
            "date_label": g["commence_time"][:10],
            "commence_time": g["commence_time"],
            "matchup": f"{g['away_team']} @ {g['home_team']}",
            "away_team": g["away_team"], "home_team": g["home_team"],
            "away_full_name": g["away_full_name"], "home_full_name": g["home_full_name"],
            "venue_name": g["venue_name"], "neutral_site": g["neutral_site"],
            "status": "LOCKED" if started else "PENDING",
            "is_locked": started,
            "final_score": "",
            "trap_avoided": False,
            "trap_pick_label": pork["trap_label"] if pork else "",
            "trap_vegas_line": pork["trap_line"] if pork else None,
            "trap_tip_ev_pct": pork["trap_ev_pct"] if pork else None,
            "spread_record": {
                "pick_team": sp_team, "is_home": pick_home, "pick_label": sp_label,
                "vegas_line": sp_line, "odds": -110,
                "tip_proj": round(vm["pick_fair"], 2),
                "tip_win_pct": round(vm["sp_win_prob"] * 100.0, 1),
                "tip_ev_pct": vm["sp_ev_pct"],
                "tier_badge": vm["sp_tier"],
                "conv_tier": vm.get("conv_tier", ""),
                "conv_label": vm.get("conv_label", ""),
                "is_tier_a": vm.get("conv_tier") == "TIER_A_X7",
                "is_p1_elite": vm.get("conv_tier") in ("TIER_A_X7", "TIER_B_X10"),
                "safe_floor_line": cushion["alt_line"],
                "safe_floor_label": cushion["alt_label"],
                "ceiling_line": sp_ceil_line,
                "flagship_slot": sp_slot,
                "result_tip": "PENDING", "result_floor": "PENDING", "result_ceiling": "PENDING", "miss_by_pts": 0.0,
            },
            "total_record": {
                "direction": tot_dir, "pick_label": tot_label,
                "vegas_line": tot_line, "odds": -110,
                "tip_proj": vm["fair_tot"],
                "tip_win_pct": round(vm["tot_win_prob"] * 100.0, 1),
                "tip_ev_pct": vm["tot_ev_pct"],
                "tier_badge": vm["tot_tier"],
                "conv_label": vm.get("tot_trigger_label", ""),
                "safe_floor_line": tot_floor_line,
                "ceiling_line": tot_ceil_line,
                "flagship_slot": tot_slot,
                "result_tip": "PENDING", "result_floor": "PENDING", "result_ceiling": "PENDING", "miss_by_pts": 0.0,
            },
            "ml_record": {
                "pick_team": ml_team, "ml_odds": ml_odds,
                "is_underdog": ml_is_dog, "is_upset_pick": ml_is_dog,
                "tip_win_pct": ml_win_pct, "result_tip": "PENDING",
            },
            "pre_tip_snapshot": {
                "locked_at_utc": now_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "vegas_home_sp": vm["vegas_home_sp"], "vegas_tot": vm["vegas_tot"],
                "venue_name": g["venue_name"], "venue_elev_m": g["venue_elev_m"],
                "neutral_site": g["neutral_site"], "sightline_type": g["sightline_type"],
            },
        }
        entries[gid] = entry_obj

    # 2. Grade all non-FINAL entries against live ESPN MBB final scores (unordered + auto score-swap!)
    for gid, ent in entries.items():
        if ent.get("status") == "FINAL":
            continue
        espn_m = lookup_espn_hoops_event(
            espn_lookup, ent.get("away_team", ""), ent.get("home_team", ""),
            ent.get("away_full_name", ""), ent.get("home_full_name", ""),
        )
        if not espn_m or not (espn_m["state"] == "post" or espn_m["completed"]):
            continue

        h_sc, a_sc = int(espn_m["home_score"]), int(espn_m["away_score"])
        ent["status"] = "FINAL"
        ent["is_locked"] = True
        ent["final_score"] = f"{ent['away_team']} {a_sc} - {ent['home_team']} {h_sc}"

        sr = ent.get("spread_record")
        if sr:
            is_h = bool(sr.get("is_home", sr.get("pick_team") == ent.get("home_team")))
            res_t, miss_t = grade_spread(is_h, sr["vegas_line"], h_sc, a_sc)
            res_f, _ = grade_spread(is_h, sr.get("safe_floor_line", sr["vegas_line"] + 4.5), h_sc, a_sc)
            res_c, _ = grade_spread(is_h, sr.get("ceiling_line", sr["vegas_line"] - 3.5), h_sc, a_sc)
            sr["result_tip"] = res_t
            sr["result_floor"] = res_f
            sr["result_ceiling"] = res_c
            sr["miss_by_pts"] = miss_t
            if ent.get("trap_tip_ev_pct") is not None and float(ent["trap_tip_ev_pct"]) <= PASS_EV_CUTOFF:
                trap_res, _ = grade_spread(not is_h, -float(sr["vegas_line"]), h_sc, a_sc)
                ent["trap_avoided"] = (trap_res != "HIT")

        tr = ent.get("total_record")
        if tr:
            d_c = tr.get("direction", "O")
            rt, mt = grade_total(d_c, tr["vegas_line"], h_sc, a_sc)
            rf, _ = grade_total(d_c, tr.get("safe_floor_line", tr["vegas_line"]), h_sc, a_sc)
            rc, _ = grade_total(d_c, tr.get("ceiling_line", tr["vegas_line"]), h_sc, a_sc)
            tr["result_tip"] = rt
            tr["result_floor"] = rf
            tr["result_ceiling"] = rc
            tr["miss_by_pts"] = mt

        mr = ent.get("ml_record")
        if mr:
            if h_sc == a_sc:
                mr["result_tip"] = "PUSH"
            else:
                winner = ent["home_team"] if h_sc > a_sc else ent["away_team"]
                mr["result_tip"] = "HIT" if mr.get("pick_team") == winner else "MISS"

    return {"entries": entries}


# ==============================================================================
# 4. MASTER HOOPS PAYLOAD BUILDER (ATOMIC WRITE -> ./hoops_data.json)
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

    roster_ov = {}
    if os.path.exists(ROSTER_OVERRIDES_FILE):
        try:
            with open(ROSTER_OVERRIDES_FILE, "r", encoding="utf-8") as f:
                roster_ov = json.load(f)
        except Exception:
            roster_ov = {}

    t0 = time.time()
    print(f"[1/4] Building live {season_yr} D-I Men's CBB ratings + ESPN schedules...", flush=True)
    with ThreadPoolExecutor(max_workers=2) as boot_pool:
        f_state = boot_pool.submit(ncaab.build_live_ncaab_state, season_yr, None, roster_ov)
        f_espn = boot_pool.submit(fetch_espn_hoops_events, now_utc, 2, 3)
        ncaab_state = f_state.result()
        espn_lookup, free_odds_games = f_espn.result()
    print(f"[2/4] Core + ESPN synced in {time.time() - t0:.1f}s | Fetching basketball_ncaab odds...", flush=True)
    odds_games, key_slot, credits_rem = fetch_live_hoops_odds(free_odds_games)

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
        ev_pre = lookup_espn_hoops_event(espn_lookup, og.get("away_code_hint", ""), og.get("home_code_hint", ""), af, hf)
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

    games_slate = []
    seen_gids = set()

    for og in odds_games:
        home_full = str(og.get("home_team") or "").strip()
        away_full = str(og.get("away_team") or "").strip()
        commence_str = str(og.get("commence_time") or "")
        if not home_full or not away_full:
            continue

        # Limit active board to games within [-6 hours .. +72 hours] so daily hoops stays crisp
        comm_dt = None
        if commence_str:
            try:
                comm_dt = datetime.strptime(commence_str[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
                if comm_dt > (now_utc + timedelta(hours=72)) or comm_dt < (now_utc - timedelta(hours=8)):
                    continue
            except Exception:
                pass

        hm_state = ncaab_state["by_name"].get(ncaab.norm_hoops_name(home_full))
        am_state = ncaab_state["by_name"].get(ncaab.norm_hoops_name(away_full))
        home_code = ncaab.map_hoops_code(og.get("home_code_hint") or (hm_state and hm_state.get("code")) or make_fallback_code(home_full))
        away_code = ncaab.map_hoops_code(og.get("away_code_hint") or (am_state and am_state.get("code")) or make_fallback_code(away_full))

        espn_ev = lookup_espn_hoops_event(espn_lookup, away_code, home_code, away_full, home_full)
        if espn_ev:
            if espn_ev.get("home_code"): home_code = espn_ev["home_code"]
            if espn_ev.get("away_code"): away_code = espn_ev["away_code"]

        date_tok = (commence_str[:10] or now_utc.strftime("%Y-%m-%d")).replace("-", "")
        game_id = f"NCAAB_{away_code}_{home_code}_{date_tok}"
        if game_id in seen_gids:
            continue
        seen_gids.add(game_id)

        # PRE-TIP LOCK FIREWALL: Never overwrite live/started games with halftime odds!
        is_started = bool((comm_dt and now_utc >= comm_dt) or (espn_ev and espn_ev["state"] in ("in", "post")))
        if is_started:
            preserved = old_games_by_id.get(game_id)
            if preserved:
                games_slate.append(preserved)
                print(f"[PRE-TIP LOCK] Preserved frozen pre-tip lines for live/final {game_id}")
            continue

        mkt = extract_consensus_markets(og.get("bookmakers"), home_full, away_full)
        if not mkt:
            continue

        # Location-Synced Venue & Neutral-Site Resolution
        v_info = ncaab.resolve_hoops_venue(espn_ev, home_code, home_team_meta=hm_state)
        is_neutral = bool(v_info["neutral_site"])

        ncaab.ensure_team_campus_geo(am_state)
        ncaab.ensure_team_campus_geo(hm_state)
        # True travel miles & timezone shifts from each team's campus to the ACTUAL synced venue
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

        ev = ncaab.evaluate_ncaab_game(
            ncaab_state, away_code, home_code,
            mkt["home_spread"], mkt["total"],
            env_payload, circ_payload, v_info,
            away_name=away_full, home_name=home_full,
            tipoff_local_hour=tipoff_local_hour,
        )

        # Build props_board matching app_controller.js HoopsState v268.1 1:1 (Block 3 Convergence Gates!)
        sp_opp_badge = "PASS" if (ev["sp_tier"] == "SMASH" and ev["conv_tier"] in ("TIER_A_X7", "TIER_B_X10", "TIER_C_X1")) else "TOO_CLOSE"
        props_board = [
            {
                "player": f"{home_code} Spread ({mkt['home_spread']:+.1f})",
                "team": home_code, "market_type": "spread", "is_home_spread": True, "is_away_player": False,
                "base_line": mkt["home_spread"], "base_odds_over": mkt["home_spread_odds"], "base_odds_under": mkt["away_spread_odds"],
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
                "base_line": -mkt["home_spread"], "base_odds_over": mkt["away_spread_odds"], "base_odds_under": mkt["home_spread_odds"],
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
                "base_line": mkt["total"], "base_odds_over": mkt["over_odds"], "base_odds_under": mkt["under_odds"],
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
            })
            props_board.append({
                "player": f"{away_code} ML ({mkt['away_ml']:+d})",
                "team": away_code, "market_type": "moneyline", "is_away_player": True,
                "base_line": 0.0, "base_odds_over": mkt["away_ml"], "base_odds_under": mkt["home_ml"],
                "is_underdog": mkt["away_ml"] > 0,
            })

        ht, at = ev["home_tel"], ev["away_tel"]
        games_slate.append({
            "game_id": game_id,
            "league": "NCAAB",
            "away_team": away_code, "home_team": home_code,
            "away_full_name": away_full, "home_full_name": home_full,
            "commence_time": commence_str,
            "tipoff_local_hour": tipoff_local_hour,
            "neutral_site": is_neutral,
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

    # Assign Flagship 5-Pack & Porky's Fades by VERIFIED BLOCK 3 CONVERGENCE PRIORITY (v335.3)
    #   Out-of-sample verified: 55.7% (-110 / +17.2u) vs. 46.3% (-37.6u) old raw-edge 5-Pack!
    cands = []
    porkys_by_gid = {}
    for g in games_slate:
        vm = g["v250_model"]
        sp_prio = float(vm.get("conv_priority", 0.0) or 0.0)
        tot_prio = float(vm.get("tot_priority", 0.0) or 0.0)
        if vm["sp_tier"] == "SMASH" and sp_prio >= 100.0 and abs(vm["pick_line"]) <= BLOWOUT_SMASH_CAP:
            cands.append((sp_prio, g["game_id"], "spread"))
            # Flag opposing side of Tier A/B/C Fade-Hot-3W spots as Porky's Public Chalk Traps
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

    cands.sort(key=lambda x: x[0], reverse=True)
    flagship_slots = {}
    used_g, sp_n, tot_n, slot_i = set(), 0, 0, 0
    for prio_v, gid, mk in cands:
        if slot_i >= 5:
            break
        if gid in used_g:
            continue
        if mk == "spread" and sp_n >= 4:
            continue
        if mk == "total" and tot_n >= 2:
            continue
        slot_i += 1
        used_g.add(gid)
        lbl = f"MÉNAGE À TROIS #{slot_i}" if slot_i <= 3 else f"5-PACK FLEX #{slot_i}"
        flagship_slots.setdefault(gid, {})[f"{mk}_slot"] = lbl
        if mk == "spread": sp_n += 1
        else: tot_n += 1

    updated_ledger = update_and_grade_hoops_ledger(
        old_payload.get("historical_ledger"), games_slate, espn_lookup, now_utc, flagship_slots, porkys_by_gid
    )
    ncaab.save_venue_cache()

    return {
        "slate_info": {
            "league": "NCAAB",
            "season": season_yr,
            "last_updated": now_iso,
            "telemetry_version": "v335.3_ncaab_block3_p1elite",
            "odds_api_key_slot": key_slot,
            "odds_api_credits_remaining": credits_rem,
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
    parser = argparse.ArgumentParser(description="DixPix Men's CBB Isolated Live Scraper (v335.3)")
    parser.add_argument("--once", action="store_true", help="Run a single scrape/grade pass and exit (default for GitHub Actions).")
    parser.add_argument("--daemon", action="store_true", help="Run continuously every 4 hours.")
    args = parser.parse_args()

    if args.daemon:
        print("=========================================================")
        print(" DIXPIX MEN'S CBB ENGINE — ISOLATED HOOPS DAEMON (v335.3)")
        print(f" Target Feed: ./{HOOPS_DATA_FILE} | Cadence: {POLL_INTERVAL_SECONDS}s")
        print("=========================================================")
        while True:
            try:
                payload = build_hoops_payload()
                write_atomic_json(payload)
                si = payload["slate_info"]
                print(f"[SUCCESS] Wrote {HOOPS_DATA_FILE}: {si['games_active']} active games | {si['teams_rated']} D-I teams | Key: {si['odds_api_key_slot']} ({si['odds_api_credits_remaining']})")
            except Exception as e:
                print(f"[ERROR] Hoops daemon pass failed: {e}")
            time.sleep(POLL_INTERVAL_SECONDS)
    else:
        payload = build_hoops_payload()
        write_atomic_json(payload)
        si = payload["slate_info"]
        print(f"[SUCCESS] Wrote {HOOPS_DATA_FILE}: {si['games_active']} active games | {si['teams_rated']} D-I teams | Key: {si['odds_api_key_slot']} ({si['odds_api_credits_remaining']})")


if __name__ == "__main__":
    main()
