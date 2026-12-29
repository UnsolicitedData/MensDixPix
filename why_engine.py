#!/usr/bin/env python3
"""
DIXPIX — ZERO-WEIGHT "WHY THE PICK" HUMAN EXPLANATION ENGINE (v2.0 — SHARP BETTOR VOICE + STAR GROUNDING)
Deterministic, $0-API-cost, read-only plain-English matchup storyteller for NFL, NCAA FBS, and Men's CBB.

Design Contract:
  - STRICTLY ZERO-WEIGHT: Never modifies fair lines, probabilities, EV%, Kelly, or badges.
  - Consumes only telemetry already fetched by scraper.py and hoops_scraper.py.
  - Deterministic variety via CRC32(game_id, market, slot): every card on a 15-game board reads
    like a sharp analyst broke down THAT specific matchup, while never flickering on refresh.
  - Grounds takeaways in real star players (davinci_players / forensic_lineup / qb_starter),
    exact temperature-aware weather, confirmed OUT vs. WATCH nuance, and honest ML price checks.
"""

import math
import re
import zlib

WHY_ENGINE_VERSION = "v2.0.2_single_source_guardrail_total_parity"

_TWO_WORD_MASCOTS = {
    "crimson tide", "fighting irish", "demon deacons", "red raiders", "golden bears",
    "golden gophers", "golden hurricane", "golden eagles", "golden flashes",
    "blue devils", "blue raiders", "blue hens", "yellow jackets", "tar heels",
    "sun devils", "horned frogs", "nittany lions", "mean green", "ragin cajuns",
    "black knights", "scarlet knights", "fighting illini", "thundering herd",
    "red wolves", "green wave", "wolf pack", "rainbow warriors",
    "ramblin wreck", "red hawks", "redhawks", "running rebels", "runnin rebels",
    "runnin bulldogs", "blue hose", "purple aces", "golden grizzlies", "fighting hawks",
    "fighting camels", "red flash", "red storm", "blue jays", "orange men", "delta devils",
    "big red", "big green", "tar heels",
}

_NFL_SHORT_NAMES = {
    "ARI": "Arizona", "ATL": "Atlanta", "BAL": "Baltimore", "BUF": "Buffalo",
    "CAR": "Carolina", "CHI": "Chicago", "CIN": "Cincinnati", "CLE": "Cleveland",
    "DAL": "Dallas", "DEN": "Denver", "DET": "Detroit", "GB": "Green Bay",
    "HOU": "Houston", "IND": "Indianapolis", "JAX": "Jacksonville", "KC": "Kansas City",
    "LV": "Las Vegas", "LAC": "the Chargers", "LAR": "the Rams", "MIA": "Miami",
    "MIN": "Minnesota", "NE": "New England", "NO": "New Orleans", "NYG": "the Giants",
    "NYJ": "the Jets", "PHI": "Philadelphia", "PIT": "Pittsburgh", "SF": "San Francisco",
    "SEA": "Seattle", "TB": "Tampa Bay", "TEN": "Tennessee", "WAS": "Washington",
}

_PLURAL_LABELS = {"the chargers", "the rams", "the giants", "the jets"}

_UPPER_ACRONYMS = {
    "unlv", "byu", "ucla", "usc", "lsu", "smu", "tcu", "ucf", "uab", "usf",
    "utep", "utsa", "vcu", "unc", "nc", "siu", "niu", "wku", "fiu", "fau",
    "odu", "jmu", "csu", "sdsu", "sjsu", "umbc", "njit", "utrgv", "liu",
    "iupui", "uc", "ut", "u", "vmi", "am", "a&m", "a&t", "uncw", "uncg",
    "unca", "etsu", "uic", "siue", "ipfw", "fdu", "lmu", "csun", "csuf",
    "csub", "ucsb", "ucsd", "uci", "ucr", "osu", "msu", "wsu", "ksu", "isu",
    "wvu", "fsu", "gcu", "uvu", "suu", "nau", "ewu", "nmsu", "unm", "usu",
    "afa", "wmu", "emu", "cmu", "bgsu", "mtsu", "shsu", "txst", "usm", "ulm",
    "ull", "nd", "ou", "uk", "gt", "vt", "bc", "uva",
}

_SPECIAL_CASE_WORDS = {
    "uconn": "UConn", "umass": "UMass", "depaul": "DePaul", "mcneese": "McNeese",
    "duquesne": "Duquesne", "of": "of", "the": "the", "at": "at", "and": "and",
    "st": "St.", "mt": "Mt.", "a&m": "A&M", "a&t": "A&T", "ole": "Ole", "ul": "UL",
}


def _f(val, default=None):
    if val is None or val == "":
        return default
    try:
        n = float(val)
        return n if math.isfinite(n) else default
    except (TypeError, ValueError):
        return default


def _signed(val, dec=1):
    n = _f(val, 0.0)
    return f"{n:+.{dec}f}"


def _cap_first(s):
    s = str(s or "").strip()
    return (s[0].upper() + s[1:]) if s else s


def _is_plural(lbl):
    return str(lbl or "").strip().lower() in _PLURAL_LABELS


def _v(lbl, singular, plural):
    """Conjugates verb cleanly for singular cities vs. plural NFL nicknames ('the Giants sit' vs 'Detroit sits')."""
    return plural if _is_plural(lbl) else singular


def _pick_var(seed_str, options):
    if not options:
        return ""
    h = zlib.crc32(str(seed_str or "").encode("utf-8")) & 0xFFFFFFFF
    return options[h % len(options)]


def _smart_title_school(raw):
    s = str(raw or "").strip()
    if not s:
        return s
    if any(c.isupper() for c in s) and any(c.islower() for c in s):
        return s
    words = s.split()
    out = []
    for idx, w in enumerate(words):
        wl = w.lower()
        clean_l = wl.strip("().,")
        if clean_l in _SPECIAL_CASE_WORDS and not (idx == 0 and clean_l in ("of", "the", "at", "and")):
            rep = _SPECIAL_CASE_WORDS[clean_l]
            out.append(w.lower().replace(clean_l, rep) if clean_l != wl else rep)
        elif clean_l in _UPPER_ACRONYMS and len(clean_l) <= 5:
            out.append(w.upper())
        elif "-" in w:
            out.append("-".join(p.capitalize() for p in w.split("-")))
        else:
            out.append(w.capitalize())
    return " ".join(out)


def _team_label(full_name, code, league="NFL"):
    c_up = str(code or "").strip().upper()
    if str(league or "").upper() == "NFL" and c_up in _NFL_SHORT_NAMES:
        return _NFL_SHORT_NAMES[c_up]
    raw = str(full_name or "").strip()
    if not raw or raw.upper() == c_up:
        return c_up or "This team"
    low = re.sub(r"['’]", "", raw.lower()).strip()
    for m2 in _TWO_WORD_MASCOTS:
        if low.endswith(" " + m2):
            school = raw[: len(raw) - len(m2)].strip()
            if school:
                return _smart_title_school(school)
    parts = raw.split()
    if len(parts) >= 2:
        school = " ".join(parts[:-1]).strip()
        if school:
            return _smart_title_school(school)
    return _smart_title_school(raw)


def _poss(name):
    s = str(name or "").strip()
    if not s:
        return "their"
    return f"{s}'" if s.lower().endswith("s") else f"{s}'s"


def _fmt_qb_human(tel):
    if not isinstance(tel, dict):
        return ""
    nm = str(tel.get("qb_starter") or "").strip()
    if not nm or nm.lower() in ("unknown", "tbd", "none"):
        return ""
    rk = tel.get("qb_rank")
    return f"{nm} (#{int(rk)})" if rk is not None else nm


def _top_star_football(tel):
    """Pulls the top non-QB skill weapon (RB/WR/TE) from davinci_players for real tape flavor."""
    dps = (tel or {}).get("davinci_players") or []
    best = None
    for p in dps:
        if not isinstance(p, dict):
            continue
        role = str(p.get("role") or "").upper()
        if role not in ("RB", "WR", "TE"):
            continue
        nm = str(p.get("name") or "").strip()
        if not nm:
            continue
        tot_y = float(_f(p.get("rush_yds_pg"), 0.0) or 0.0) + float(_f(p.get("rec_yds_pg"), 0.0) or 0.0)
        if tot_y >= 55.0 and (best is None or tot_y > best[0]):
            best = (tot_y, nm, role)
    if best:
        return f"{best[1]} ({best[0]:.0f} ypg)"
    return ""


def _top_star_hoops(tel):
    """Pulls the leading scorer from davinci_players for Men's CBB matchup flavor."""
    dps = (tel or {}).get("davinci_players") or []
    best = None
    for p in dps:
        if not isinstance(p, dict):
            continue
        nm = str(p.get("name") or "").strip()
        ppg = float(_f(p.get("ppg"), 0.0) or 0.0)
        if nm and ppg >= 11.5 and (best is None or ppg > best[0]):
            best = (ppg, nm, float(_f(p.get("rpg"), 0.0) or 0.0), float(_f(p.get("apg"), 0.0) or 0.0))
    if best:
        ppg, nm, rpg, apg = best
        if apg >= 4.5:
            return f"{nm} ({ppg:.1f} ppg, {apg:.1f} apg)"
        if rpg >= 7.0:
            return f"{nm} ({ppg:.1f} ppg, {rpg:.1f} rpg)"
        return f"{nm} ({ppg:.1f} ppg)"
    return ""


def _humanize_portal_note(raw_note, hc, ac, h_lbl, a_lbl, net_shift=0.0):
    s = str(raw_note or "").strip()
    if not s:
        return ""
    team_lbl = ""
    m_pref = re.match(r"^([A-Z0-9&]{2,5})\s*:\s*(.*)$", s)
    if m_pref:
        code_p = m_pref.group(1).upper()
        s = m_pref.group(2).strip()
        team_lbl = h_lbl if code_p == hc else (a_lbl if code_p == ac else code_p)
    s = re.sub(r"^Auto:\s*", "", s, flags=re.I)
    s = re.sub(r"\s*\[[^\]]+\]", "", s)
    s = re.sub(r"\s*\([^)]*BAKED IN[^)]*\)", "", s, flags=re.I)
    s = re.sub(r"\s*\([+-]?\d+(?:\.\d+)?\s*pts?\)", "", s, flags=re.I)
    s = re.sub(r"^WATCH:\s*", "a game-time watch on ", s, flags=re.I)
    s = re.sub(r"\bQB1\b", "starting QB", s)
    s = re.sub(r"\bopt-out/portal\b", "opt-outs/portal exits", s, flags=re.I)
    s = re.sub(r"\bout/portal\b", "out (portal/opt-out)", s, flags=re.I)
    s = re.sub(r"\s*\+\s*", " plus ", s)
    s = re.sub(r"\s+", " ", s).strip(" .;-")
    if team_lbl and not s.lower().startswith(team_lbl.lower()):
        s = f"{team_lbl} {_v(team_lbl, 'has', 'have')} {s}"
    if abs(net_shift or 0.0) >= 0.25:
        return f"{_cap_first(s)} — already baked into our number ({abs(net_shift):.1f}-pt swing)."
    return f"{_cap_first(s)} — already priced in."


def _pick_best_prop(props_board, market_type):
    cands = [p for p in (props_board or []) if isinstance(p, dict) and p.get("market_type") == market_type]
    if not cands:
        return None
    if market_type == "spread":
        cands.sort(
            key=lambda x: (
                1 if _f(x.get("model_win_prob"), 0.5) >= 0.50 else 0,
                _f(x.get("model_win_prob"), 0.5),
                _f(x.get("ev_pct"), -99.0),
            ),
            reverse=True,
        )
    elif market_type == "moneyline":
        cands.sort(key=lambda x: _f(x.get("model_win_prob"), 0.5), reverse=True)
    return cands[0]


def _prop_is_home(prop, home_code, away_code):
    if not isinstance(prop, dict):
        return True
    if "is_home_spread" in prop:
        return bool(prop["is_home_spread"])
    if "is_away_player" in prop and prop.get("market_type") == "moneyline":
        return not bool(prop["is_away_player"])
    tm = str(prop.get("team") or "").upper()
    if tm:
        return tm == str(home_code).upper()
    pl = str(prop.get("player") or "")
    if pl.startswith(f"{home_code} "):
        return True
    if pl.startswith(f"{away_code} "):
        return False
    return True


def _format_football_weather_bullet(game, env, wx_drag, is_total=False):
    if not isinstance(env, dict):
        return None
    gid = str(game.get("game_id") or "")
    is_dome = bool(env.get("is_dome"))
    venue = str(game.get("venue_name") or "").strip()
    elev_m = _f(env.get("elevation_m"), 0.0) or 0.0
    elev_ft = int(round(elev_m * 3.28084))
    wcc = env.get("weather_crosscheck") or {}
    metar_stn = str(wcc.get("metar_station") or "").strip()
    metar_wx = str(wcc.get("metar_wx") or "").strip()

    if is_dome:
        if is_total:
            v_txt = f" inside {venue}" if venue else " under the roof"
            txt = _pick_var(f"{gid}|dome", [
                f"Climate-controlled track{v_txt} (72°F, zero wind) — kickers and deep passers get a spotless runway.",
                f"Playing{v_txt} takes Mother Nature off the board: crisp footing, no breeze, pure execution.",
                f"Fast indoor turf{v_txt} removes wind and wet-ball drag — clean air favors explosive drives.",
            ])
            return {"tag": _pick_var(f"{gid}|dometag", ["Fast track indoors", "Under the roof", "Clean dome track"]), "text": txt, "tone": "cyan"}
        return None

    temp_f = _f(env.get("temperature_f"), 56.0)
    wind_mph = _f(env.get("eff_wind_mph"), _f(env.get("wind_mph"), 0.0)) or 0.0
    gust_mph = _f(env.get("wind_gusts_mph"), 0.0) or 0.0
    precip = _f(env.get("precipitation"), 0.0) or 0.0
    snow = _f(env.get("snowfall"), 0.0) or 0.0
    heavy_storm = bool(env.get("heavy_storm"))
    badges = [str(b).upper() for b in (env.get("weather_badges") or [])]
    obs_note = f" (verified live at {metar_stn})" if (metar_stn and metar_wx and metar_wx != "DRY/CLR") else ""

    if heavy_storm or "SNOW" in badges or snow >= 0.5 or wind_mph >= 15.0:
        conds = [f"{int(round(temp_f))}°F"]
        if wind_mph >= 12.0:
            w_s = f"{wind_mph:.0f} mph sustained wind"
            if gust_mph >= 22.0:
                w_s += f" (gusts to {gust_mph:.0f})"
            conds.append(w_s)
        if snow > 0:
            conds.append("snow falling")
        elif heavy_storm or precip >= 2.0:
            conds.append("soaking rain")
        elif precip >= 0.5:
            conds.append("wet turf")
        drag_s = f", shaving roughly {abs(wx_drag):.1f} pts off expected scoring" if (wx_drag or 0.0) <= -0.4 else ""
        return {
            "tag": _pick_var(f"{gid}|stormtag", ["Nasty kickoff weather", "Wind & storm tax", "Weather-heavy script"]),
            "text": f"Ugly football weather on tap — {', '.join(conds)}{obs_note}. Deep balls sail and long kicks get dicey{drag_s}.",
            "tone": "cyan",
        }

    # Temperature-aware moderate wind / cold check (NEVER call 69°F "Chilly"!)
    if is_total and (wind_mph >= 10.0 or temp_f <= 40.0 or (wx_drag or 0.0) <= -0.6):
        drag_s = f" (~{abs(wx_drag):.1f} pts of drag)" if (wx_drag or 0.0) <= -0.4 else ""
        if temp_f <= 42.0:
            tag = "Cold & dense air"
            txt = f"Brisk {int(round(temp_f))}°F with {wind_mph:.0f} mph wind — heavy cold air trims ball flight and kicking distance{drag_s}."
        elif wind_mph >= 10.0:
            tag = "Breezy crosswind"
            txt = f"Mild {int(round(temp_f))}°F, but a steady {wind_mph:.0f} mph breeze adds just enough resistance on deep shots and long field goals{drag_s}."
        else:
            tag = "Crisp outdoor air"
            txt = f"Cool {int(round(temp_f))}°F kickoff conditions slightly tighten the passing window{drag_s}."
        return {"tag": tag, "text": txt, "tone": "cyan"}

    if elev_ft >= 3800:
        v_txt = f" at {venue}" if venue else ""
        return {
            "tag": "Thin mountain air",
            "text": f"Kickoff at {elev_ft:,} ft{v_txt} gives kickers extra carry early, but thin air usually taxes visiting defensive fronts by the 4th quarter.",
            "tone": "gold",
        }

    if is_total:
        txt = _pick_var(f"{gid}|mildwx", [
            f"Zero weather drama ({int(round(temp_f))}°F, {wind_mph:.0f} mph wind) — purely a scoreboard clash between the play-callers.",
            f"Clean outdoor track ({int(round(temp_f))}°F and light {wind_mph:.0f} mph air), so nobody gets a weather excuse here.",
            f"Comfortable {int(round(temp_f))}°F with barely a breeze ({wind_mph:.0f} mph) — full playbook open for both offenses.",
        ])
        return {"tag": _pick_var(f"{gid}|mildtag", ["No weather excuses", "Clean conditions", "Open playbook weather"]), "text": txt, "tone": "neutral"}
    return None


def _build_nfl_why_bullets(game):
    gid = str(game.get("game_id") or "")
    hc, ac = str(game.get("home_team") or "HOME"), str(game.get("away_team") or "AWAY")
    h_lbl, a_lbl = _team_label(game.get("home_full_name"), hc, "NFL"), _team_label(game.get("away_full_name"), ac, "NFL")
    ht, at = (game.get("team_telemetry") or {}).get("home") or {}, (game.get("team_telemetry") or {}).get("away") or {}
    env, circ = game.get("environmental_payload") or {}, game.get("circadian_payload") or {}
    vm = game.get("v250_model") or {}
    ub = vm.get("unit_breakdown") or {}
    props = game.get("props_board") or []

    sp_prop = _pick_best_prop(props, "spread")
    tot_prop = _pick_best_prop(props, "total")
    ml_prop = _pick_best_prop(props, "moneyline")

    wx_drag = _f(ht.get("weather_total_drag"), _f(vm.get("smooth_wind_drag"), 0.0)) or 0.0
    h_op, h_dp = _f(ht.get("adj_off_ppg")), _f(ht.get("adj_def_ppg"))
    a_op, a_dp = _f(at.get("adj_off_ppg")), _f(at.get("adj_def_ppg"))
    h_pace, a_pace = _f(ht.get("pace_pg")), _f(at.get("pace_pg"))
    h_osr, a_osr = _f(ht.get("o_sr")), _f(at.get("o_sr"))
    rest_diff = int(round(_f(circ.get("rest_differential_days"), 0) or 0))

    # --- 1. SPREAD ---
    sp_bullets = []
    sp_headline = f"The read on {a_lbl} at {h_lbl}"
    sp_mode = "pick"
    if sp_prop:
        is_home = _prop_is_home(sp_prop, hc, ac)
        pick_lbl, opp_lbl = (h_lbl, a_lbl) if is_home else (a_lbl, h_lbl)
        pick_tel, opp_tel = (ht, at) if is_home else (at, ht)
        v_line = _f(sp_prop.get("base_line"), 0.0) or 0.0
        proj = _f(sp_prop.get("projected_mean_mu"), v_line) or v_line
        gap = abs(v_line - proj)
        tier = str(sp_prop.get("tier_badge") or "TOO_CLOSE").upper()
        sign_mult = 1.0 if is_home else -1.0

        if tier == "DIVERGENCE":
            sp_mode = "warn"
            sp_headline = f"Red flag on {pick_lbl} {_signed(v_line, 1)} — verify the wire"
            sp_bullets.append({
                "tag": "Market blind spot",
                "text": f"Our fair line sits at {pick_lbl} {_signed(proj, 1)} — a full {gap:.1f} pts away from Vegas ({_signed(v_line, 1)}). Huge gaps usually mean late QB or inactive news; check the wire before firing.",
                "tone": "gold",
            })
        elif tier == "PASS":
            sp_mode = "pass"
            sp_headline = f"Hard pass on {pick_lbl} {_signed(v_line, 1)}"
            sp_bullets.append({
                "tag": "Wrong side of the tax",
                "text": f"Vegas is asking {_signed(v_line, 1)} when we price this at {_signed(proj, 1)} — zero margin for error chasing this number.",
                "tone": "red",
            })
        elif tier == "SMASH":
            sp_headline = _pick_var(f"{gid}|nfl_sp_smash", [
                f"Green light on {pick_lbl} {_signed(v_line, 1)}",
                f"Why {pick_lbl} {_signed(v_line, 1)} pops on the board",
                f"The case for firing on {pick_lbl} {_signed(v_line, 1)}",
            ])
        elif gap < 0.75:
            sp_headline = _pick_var(f"{gid}|nfl_sp_tight", [
                f"Razor-thin lean to {pick_lbl} {_signed(v_line, 1)} (priced tight)",
                f"Vegas nailed this one — tiny nod to {pick_lbl} {_signed(v_line, 1)}",
            ])
        else:
            sp_headline = _pick_var(f"{gid}|nfl_sp_lean", [
                f"Lean to {pick_lbl} {_signed(v_line, 1)} — just short of a smash",
                f"{_cap_first(pick_lbl)} {_signed(v_line, 1)} gets the nod, not the hammer",
                f"Soft edge toward {pick_lbl} {_signed(v_line, 1)}",
            ])

        drivers = []
        unit_candidates = [
            ("wr_te_rb_vs_sec_pts", "Air-game mismatch", f"{_cap_first(_poss(pick_lbl))} pass-catchers have the clear upper hand on {_poss(opp_lbl)} secondary"),
            ("run_trench_fit_pts", "Winning the ground battle", f"{_cap_first(pick_lbl)} {_v(pick_lbl, 'owns', 'own')} the push at the point of attack against {_poss(opp_lbl)} run front"),
            ("pass_trench_linear_pts", "Clean pocket edge", f"{_cap_first(_poss(pick_lbl))} offensive line should neutralize {_poss(opp_lbl)} pass rush"),
            ("dome_cold_edge_pts", "Dome squad in the cold", f"{_cap_first(opp_lbl)} {_v(opp_lbl, 'leaves', 'leave')} indoor turf to step straight into cold, windy football"),
            ("ol_cluster_cliff_pts", "Banged-up offensive line", f"Multiple starters down along {_poss(opp_lbl)} offensive line hand {pick_lbl} a trench mismatch"),
            ("lb_cluster_cliff_pts", "Thinned-out linebacker corps", f"Injuries across {_poss(opp_lbl)} linebacker room open up the middle of the field for {pick_lbl}"),
            ("wr1_scaled_edge", "Missing alpha receiver", f"Without their WR1, {_poss(opp_lbl)} passing attack loses its primary chain-mover"),
            ("qb_home_edge", "Quarterback separation", f"{_cap_first(pick_lbl)} {_v(pick_lbl, 'brings', 'bring')} the steadier arm into this matchup"),
            ("st_home_edge", "Hidden special-teams yardage", f"{_cap_first(pick_lbl)} {_v(pick_lbl, 'holds', 'hold')} a quiet field-position advantage on special teams"),
            ("rest_home_pts", "Fresher legs", f"{_cap_first(pick_lbl)} {_v(pick_lbl, 'enters', 'enter')} on the right side of the rest split"),
        ]
        for key, tag_lbl, sentence in unit_candidates:
            raw_v = _f(ub.get(key))
            if raw_v is not None and (raw_v * sign_mult) >= 0.40:
                aligned = raw_v * sign_mult
                drivers.append((aligned, tag_lbl, f"{sentence} (+{aligned:.1f} pts on our card)."))
        drivers.sort(key=lambda x: x[0], reverse=True)
        for _, d_tag, d_txt in drivers[:1]:
            sp_bullets.append({"tag": d_tag, "text": d_txt, "tone": "emerald"})

        if h_op is not None and h_dp is not None and a_op is not None and a_dp is not None:
            p_op, p_dp = (h_op, h_dp) if is_home else (a_op, a_dp)
            o_op, o_dp = (a_op, a_dp) if is_home else (h_op, h_dp)
            star_p = _top_star_football(pick_tel)
            star_bit = f" — powered by {star_p}" if star_p else ""
            if v_line > 0 and (p_op - p_dp) < (o_op - o_dp):
                stk_txt = f"{_cap_first(opp_lbl)} {_v(opp_lbl, 'carries', 'carry')} the heavier resume ({o_op:.1f} for / {o_dp:.1f} allowed), just not by {v_line:.1f} pts; {pick_lbl} ({p_op:.1f} / {p_dp:.1f}){star_bit} can hang inside this number."
                stk_tag = _pick_var(f"{gid}|nfl_dogtag", ["Why the dog hangs", "Too many points", "Backdoor & front-door live"])
            else:
                stk_txt = f"Schedule-adjusted, {pick_lbl} {_v(pick_lbl, 'puts', 'put')} up {p_op:.1f} PPG while allowing {p_dp:.1f}{star_bit}, compared to {opp_lbl} at {o_op:.1f} scored and {o_dp:.1f} allowed."
                stk_tag = _pick_var(f"{gid}|nfl_favtag", ["Tale of the tape", "Resume check", "Scoreboard profile"])
            sp_bullets.append({"tag": stk_tag, "text": stk_txt, "tone": "cyan"})

        qb_p, qb_o = _fmt_qb_human(pick_tel), _fmt_qb_human(opp_tel)
        extras = []
        if ub.get("has_roster_cliff"):
            extras.append("active lineup injuries are already priced in")
        if bool(ht.get("backup_kicker_alert")) or bool(at.get("backup_kicker_alert")):
            k_lbl = h_lbl if ht.get("backup_kicker_alert") else a_lbl
            extras.append(f"{k_lbl} {_v(k_lbl, 'is', 'are')} rolling with a backup kicker")
        if abs(rest_diff) >= 2:
            r_lbl = h_lbl if rest_diff > 0 else a_lbl
            extras.append(f"{r_lbl} {_v(r_lbl, 'gets', 'get')} +{abs(rest_diff)} extra days of rest")
        if vm.get("w17_18_rest_guard"):
            extras.append("late-season starter rest risk is live")

        if qb_p and qb_o:
            tail = f" — and {', '.join(extras)}." if extras else "."
            sp_bullets.append({
                "tag": _pick_var(f"{gid}|qbtag", ["Quarterback duel", "Under center", "Signal-caller split"]),
                "text": f"Backing {qb_p} opposite {qb_o}{tail}",
                "tone": "gold" if extras else "neutral",
            })
        elif extras:
            sp_bullets.append({"tag": "Situational angle", "text": _cap_first("; ".join(extras)) + ".", "tone": "gold"})

    # --- 2. TOTAL ---
    tot_bullets = []
    tot_headline = f"Scoreboard read: {a_lbl} at {h_lbl}"
    tot_mode = "pick"
    if tot_prop:
        v_tot = _f(tot_prop.get("base_line"), 44.5) or 44.5
        f_tot = _f(tot_prop.get("projected_mean_mu"), v_tot) or v_tot
        is_u = f_tot < v_tot
        dir_word = "Under" if is_u else "Over"
        gap = abs(f_tot - v_tot)
        t_tier = str(tot_prop.get("tier_badge") or "TOO_CLOSE").upper()

        if t_tier == "DIVERGENCE":
            tot_mode = "warn"
            tot_headline = f"Pause on the {dir_word} {v_tot:.1f} — big gap to check"
            tot_bullets.append({
                "tag": "Check the weather & QBs",
                "text": f"Our projection lands at {f_tot:.1f} — {gap:.1f} pts off Vegas ({v_tot:.1f}). Verify late forecast shifts and QB availability first.",
                "tone": "gold",
            })
        elif t_tier == "SMASH":
            tot_headline = _pick_var(f"{gid}|nfl_tot_sm", [
                f"Fire on the {dir_word} {v_tot:.1f}",
                f"Why the {dir_word} {v_tot:.1f} is a live play",
            ])
        elif gap < 0.35:
            tot_headline = f"Dead-on the {v_tot:.1f} total — zero daylight"
        else:
            tot_headline = _pick_var(f"{gid}|nfl_tot_ln", [
                f"Mild lean to the {dir_word} {v_tot:.1f}",
                f"Nudge toward {dir_word} {v_tot:.1f} — no need to force it",
            ])

        wb = _format_football_weather_bullet(game, env, wx_drag, is_total=True)
        wx_first = bool(is_u and wb and wb.get("tone") == "cyan" and ("storm" in wb["tag"].lower() or "weather" in wb["tag"].lower() or "wind" in wb["tag"].lower()))
        if wx_first:
            tot_bullets.append(wb)

        if h_op is not None and h_dp is not None and a_op is not None and a_dp is not None:
            pace_s = ""
            if h_pace is not None and a_pace is not None:
                avg_p = (h_pace + a_pace) / 2.0
                feel = "grind-it-out" if avg_p <= 60.5 else ("fast-paced" if avg_p >= 65.0 else "balanced")
                pace_s = f" at a {feel} clip (~{avg_p:.0f} plays each)"
            if gap < 0.35:
                sc_lead = f"Our projection ({f_tot:.1f}) sits dead-on the posted {v_tot:.1f}."
            else:
                sc_lead = f"We peg this around {f_tot:.1f} vs. {v_tot:.1f} on the board ({gap:.1f} pts {'below' if is_u else 'above'})."
            tot_bullets.append({
                "tag": _pick_var(f"{gid}|nfl_tottag", ["Scoring script", "Points on the board", "Pace & firepower"]),
                "text": f"{sc_lead} {_cap_first(a_lbl)} ({a_op:.1f} PPG) and {h_lbl} ({h_op:.1f} PPG) meet defenses yielding {a_dp:.1f} and {h_dp:.1f}{pace_s}.",
                "tone": "emerald" if t_tier == "SMASH" else "cyan",
            })

        if wb and not wx_first:
            tot_bullets.append(wb)

        if h_osr is not None and a_osr is not None and len(tot_bullets) < 3:
            if h_osr < 0 and a_osr < 0:
                ch_txt = f"Both offenses struggle to stay ahead of the sticks ({_cap_first(a_lbl)} {_signed(a_osr * 100.0, 1)}%, {h_lbl} {_signed(h_osr * 100.0, 1)}% vs. league avg) — recipe for punts and stalled drives."
            elif h_osr > 0 and a_osr > 0:
                ch_txt = f"Both attacks move the chains cleanly ({_cap_first(a_lbl)} {_signed(a_osr * 100.0, 1)}%, {h_lbl} {_signed(h_osr * 100.0, 1)}% vs. avg), keeping long touchdown drives alive."
            else:
                hi_l, hi_v = (h_lbl, h_osr) if h_osr >= a_osr else (a_lbl, a_osr)
                lo_l, lo_v = (a_lbl, a_osr) if h_osr >= a_osr else (h_lbl, h_osr)
                ch_txt = f"Contrasting efficiency: {_cap_first(hi_l)} {_v(hi_l, 'stays', 'stay')} on schedule ({_signed(hi_v * 100.0, 1)}% vs. avg) while {lo_l} {_v(lo_l, 'runs', 'run')} colder ({_signed(lo_v * 100.0, 1)}%)."
            tot_bullets.append({"tag": "Chain-moving pulse", "text": ch_txt, "tone": "neutral"})

    # --- 3. MONEYLINE ---
    ml_bullets = []
    ml_headline = f"Outright call: {a_lbl} at {h_lbl}"
    ml_mode = "pick"
    if ml_prop:
        is_home_ml = _prop_is_home(ml_prop, hc, ac)
        ml_lbl, opp_lbl = (h_lbl, a_lbl) if is_home_ml else (a_lbl, h_lbl)
        ml_odds = int(round(_f(ml_prop.get("base_odds_over"), -110) or -110))
        ml_prob = (_f(ml_prop.get("model_win_prob"), 0.50) or 0.50) * 100.0
        imp = (abs(ml_odds) / (abs(ml_odds) + 100.0) * 100.0) if ml_odds < 0 else (100.0 / (ml_odds + 100.0) * 100.0)
        fair_m = _f(ml_prop.get("projected_mean_mu"), 0.0) or 0.0
        ml_tier = str(ml_prop.get("tier_badge") or "TOO_CLOSE").upper()
        is_dog = ml_odds > 0

        if ml_tier == "DIVERGENCE":
            ml_mode = "warn"
            ml_headline = f"Hold off on {ml_lbl} ML — check late inactives"
        elif ml_prop.get("is_upset_pick"):
            ml_headline = f"Upset alert: {ml_lbl} outright ({ml_odds:+d})"
        elif ml_prop.get("is_fav_anchor"):
            ml_headline = f"Parlay anchor: {ml_lbl} ({ml_odds:+d})"
        else:
            ml_headline = f"Straight-up winner: {_cap_first(ml_lbl)} ({ml_odds:+d})"

        diff_p = ml_prob - imp
        if diff_p >= 2.5:
            edge_phrase = "real plus-EV value on the ticket"
            tone_ml = "emerald"
        elif diff_p <= -3.5:
            edge_phrase = f"too steep a tax at {ml_odds:+d} — we'd skip paying that vig"
            tone_ml = "gold"
        else:
            edge_phrase = "right in the sportsbook's pocket"
            tone_ml = "cyan"

        ml_bullets.append({
            "tag": "Price vs. true odds",
            "text": f"We give {ml_lbl} a {ml_prob:.0f}% shot outright (by ~{abs(fair_m):.1f} pts) against a {imp:.0f}% break-even at {ml_odds:+d} — {edge_phrase}.",
            "tone": tone_ml,
        })
        if sp_bullets:
            ml_bullets.append(sp_bullets[0])
        if is_dog and ml_prob > 50.0:
            ml_bullets.append({
                "tag": "Live dog barking",
                "text": f"Our core makes {ml_lbl} the outright winner over {opp_lbl}, turning {ml_odds:+d} into juicy plus-money upside.",
                "tone": "gold",
            })

    return {
        "spread": {"headline": sp_headline, "mode": sp_mode, "bullets": sp_bullets[:3]},
        "total": {"headline": tot_headline, "mode": tot_mode, "bullets": tot_bullets[:3]},
        "moneyline": {"headline": ml_headline, "mode": ml_mode, "bullets": ml_bullets[:3]},
    }


def _build_ncaa_why_bullets(game):
    gid = str(game.get("game_id") or "")
    hc, ac = str(game.get("home_team") or "HOME"), str(game.get("away_team") or "AWAY")
    h_lbl, a_lbl = _team_label(game.get("home_full_name"), hc, "NCAA"), _team_label(game.get("away_full_name"), ac, "NCAA")
    ht, at = (game.get("team_telemetry") or {}).get("home") or {}, (game.get("team_telemetry") or {}).get("away") or {}
    env = game.get("environmental_payload") or {}
    vm = game.get("v250_model") or {}
    nb = vm.get("ncaa_breakdown") or {}
    bov = vm.get("bowl_overrides") or {}
    props = game.get("props_board") or []
    portal_notes = [str(x) for x in (game.get("portal_optout_summary") or []) if x]
    is_neutral = bool(game.get("neutral_site"))
    venue = str(game.get("venue_name") or "").strip()

    sp_prop = _pick_best_prop(props, "spread")
    tot_prop = _pick_best_prop(props, "total")
    ml_prop = _pick_best_prop(props, "moneyline")

    wx_drag = _f(ht.get("weather_total_drag"), _f(vm.get("smooth_wind_drag"), 0.0)) or 0.0
    h_op, h_dp = _f(ht.get("adj_off_ppg")), _f(ht.get("adj_def_ppg"))
    a_op, a_dp = _f(at.get("adj_off_ppg")), _f(at.get("adj_def_ppg"))
    h_pace, a_pace = _f(ht.get("pace_pg")), _f(at.get("pace_pg"))
    h_rk, a_rk = ht.get("epa_rank"), at.get("epa_rank")
    h_stk = int(round(_f(ht.get("active_win_streak"), 0) or 0))
    a_stk = int(round(_f(at.get("active_win_streak"), 0) or 0))

    # --- 1. SPREAD ---
    sp_bullets = []
    sp_headline = f"The read on {a_lbl} vs. {h_lbl}"
    sp_mode = "pick"
    if sp_prop:
        is_home = _prop_is_home(sp_prop, hc, ac)
        pick_lbl, opp_lbl = (h_lbl, a_lbl) if is_home else (a_lbl, h_lbl)
        pick_tel, opp_tel = (ht, at) if is_home else (at, ht)
        v_line = _f(sp_prop.get("base_line"), 0.0) or 0.0
        proj = _f(sp_prop.get("projected_mean_mu"), v_line) or v_line
        gap = abs(v_line - proj)
        tier = str(sp_prop.get("tier_badge") or "TOO_CLOSE").upper()
        conv_t = str(sp_prop.get("conv_tier") or "").upper()
        if not conv_t:
            if vm.get("ny6_cfp_guard"):
                conv_t = "NY6_CFP_GUARD"
            elif vm.get("bowl_dog_guard") and v_line > 0.0:
                conv_t = "BOWL_DOG_GUARD"
        sign_mult = 1.0 if is_home else -1.0

        if conv_t in ("BOWL_DOG_GUARD", "NY6_CFP_GUARD"):
            sp_mode = "warn"
            sp_headline = f"Hands off {pick_lbl} {_signed(v_line, 1)} — guardrail active"
            g_txt = (
                "NY6 and Playoff lines are Vegas's sharpest board of the year with a month of secret game-planning — we sit these spreads out."
                if conv_t == "NY6_CFP_GUARD"
                else "Non-playoff bowl underdogs bleeding coaches or portal starters get buried in the 2nd half — staying strictly off this dog."
            )
            sp_bullets.append({"tag": "Guardrail tripped", "text": g_txt, "tone": "red"})
        elif tier == "DIVERGENCE":
            sp_mode = "warn"
            sp_headline = f"Pause on {pick_lbl} {_signed(v_line, 1)} — huge market split"
            sp_bullets.append({
                "tag": "Portal / QB check first",
                "text": f"We make this {pick_lbl} {_signed(proj, 1)}, a massive {gap:.1f} pts off Vegas ({_signed(v_line, 1)}). In bowl season, double-check late opt-outs and who's taking QB1 snaps.",
                "tone": "gold",
            })
        elif tier == "SMASH":
            sp_headline = _pick_var(f"{gid}|ncaa_sp_sm", [
                f"Fire away on {pick_lbl} {_signed(v_line, 1)}",
                f"Why {pick_lbl} {_signed(v_line, 1)} jumps off the card",
            ])
        elif gap < 0.75:
            sp_headline = _pick_var(f"{gid}|ncaa_sp_dead", [
                f"Dead-heat pricing — whisper lean to {pick_lbl} {_signed(v_line, 1)}",
                f"Books nailed {pick_lbl} {_signed(v_line, 1)} — coin-flip territory",
            ])
        else:
            sp_headline = _pick_var(f"{gid}|ncaa_sp_ln", [
                f"Soft lean to {pick_lbl} {_signed(v_line, 1)}",
                f"{pick_lbl} {_signed(v_line, 1)} gets the slight edge — hold the hammer",
                f"Lean {pick_lbl} {_signed(v_line, 1)}, not quite SMASH territory",
            ])

        net_shift = _f(bov.get("optout_net_home_spread_shift"), 0.0) or 0.0
        big_portal = bool(portal_notes and abs(net_shift) >= 2.0)
        if big_portal:
            sp_bullets.append({
                "tag": _pick_var(f"{gid}|porttag", ["Portal & opt-out swing", "Bowl roster shakeup", "Who's actually suiting up"]),
                "text": _humanize_portal_note(portal_notes[0], hc, ac, h_lbl, a_lbl, net_shift=net_shift),
                "tone": "gold",
            })

        if h_op is not None and h_dp is not None and a_op is not None and a_dp is not None:
            p_op, p_dp = (h_op, h_dp) if is_home else (a_op, a_dp)
            o_op, o_dp = (a_op, a_dp) if is_home else (h_op, h_dp)
            p_rk = f" (#{int(h_rk)} FBS)" if (is_home and h_rk) else (f" (#{int(a_rk)} FBS)" if ((not is_home) and a_rk) else "")
            o_rk = f" (#{int(a_rk)})" if (is_home and a_rk) else (f" (#{int(h_rk)})" if ((not is_home) and h_rk) else "")
            star_p = _top_star_football(pick_tel)
            star_bit = f" behind {star_p}" if star_p else ""
            if v_line > 0 and (p_op - p_dp) < (o_op - o_dp) and not big_portal:
                stk_txt = f"{opp_lbl}{o_rk} brings the stronger season resume ({o_op:.1f} for / {o_dp:.1f} allowed), just not by {v_line:.1f} pts — {pick_lbl}{p_rk} ({p_op:.1f} / {p_dp:.1f}){star_bit} stays live inside the number."
                stk_tag = _pick_var(f"{gid}|ncaa_dogt", ["Live inside the number", "Too much chalk", "Why the dog hangs"])
            else:
                stk_txt = f"Adjusted for schedule, {pick_lbl}{p_rk} puts up {p_op:.1f} PPG and allows {p_dp:.1f}{star_bit}, vs. {opp_lbl}{o_rk} at {o_op:.1f} scored and {o_dp:.1f} allowed."
                stk_tag = _pick_var(f"{gid}|ncaa_favt", ["Full-season tape", "Power profile", "Scoreboard mismatch"])
            sp_bullets.append({"tag": stk_tag, "text": stk_txt, "tone": "emerald" if tier == "SMASH" else "cyan"})

        trench_pts = (_f(nb.get("trench_st_home_pts"), 0.0) or 0.0) * sign_mult
        qb_p, qb_o = _fmt_qb_human(pick_tel), _fmt_qb_human(opp_tel)
        # Strict check: ONLY say opponent is "down their starting QB" if qb_replacement_delta <= -1.5 (NOT on WATCH!)
        opp_qb_confirmed_out = bool((_f(opp_tel.get("qb_replacement_delta"), 0.0) or 0.0) <= -1.5)
        pick_qb_confirmed_out = bool((_f(pick_tel.get("qb_replacement_delta"), 0.0) or 0.0) <= -1.5)
        opp_qb_watch = bool(not opp_qb_confirmed_out and (opp_tel.get("portal_watch_notes") or []))
        p_stk, o_stk = (h_stk, a_stk) if is_home else (a_stk, h_stk)

        if len(sp_bullets) < 3:
            if opp_qb_confirmed_out and pick_qb_confirmed_out:
                sp_bullets.append({
                    "tag": "Dual backup QBs",
                    "text": f"Both {pick_lbl} and {opp_lbl} are starting backup quarterbacks — expect simplified game plans, heavy run scripts, and defense deciding the margin.",
                    "tone": "gold",
                })
            elif opp_qb_confirmed_out and not big_portal:
                sp_bullets.append({
                    "tag": "Backup QB alert",
                    "text": f"{opp_lbl} is confirmed without their starting quarterback — handing {pick_lbl} ({qb_p or 'their starter'}) a massive edge under center.",
                    "tone": "gold",
                })
            elif opp_qb_watch:
                sp_bullets.append({
                    "tag": "QB1 status watch",
                    "text": f"Keep an eye on pregame warmups — {_poss(opp_lbl)} QB1 ({qb_o or 'starter'}) is still listed as a game-time watch against {qb_p or pick_lbl}.",
                    "tone": "gold",
                })
            elif trench_pts >= 0.45:
                sp_bullets.append({
                    "tag": _pick_var(f"{gid}|trtag", ["Trench warfare", "Line-of-scrimmage edge", "Physical edge"]),
                    "text": f"{pick_lbl} wins the bully-ball battle up front and on special teams — worth roughly +{trench_pts:.1f} pts here.",
                    "tone": "emerald",
                })
            elif qb_p and qb_o:
                sp_bullets.append({
                    "tag": "Under center",
                    "text": f"Quarterback duel pits {qb_p} ({pick_lbl}) against {qb_o} ({opp_lbl}).",
                    "tone": "cyan",
                })
            elif (p_stk - o_stk) >= 2:
                sp_bullets.append({
                    "tag": "Riding momentum",
                    "text": f"{pick_lbl} walks in hot on a {p_stk}-game heater while {opp_lbl} hasn't strung wins together.",
                    "tone": "cyan",
                })

        if len(sp_bullets) < 3 and portal_notes and not big_portal:
            sp_bullets.append({
                "tag": "Bowl roster pulse",
                "text": _humanize_portal_note(portal_notes[0], hc, ac, h_lbl, a_lbl, net_shift=net_shift),
                "tone": "gold",
            })
        elif len(sp_bullets) < 3 and is_neutral:
            sp_bullets.append({
                "tag": "Neutral turf",
                "text": f"Neutral stage{f' at {venue}' if venue else ''} wipes out home-field advantage — pure matchup physics.",
                "tone": "neutral",
            })

    # --- 2. TOTAL ---
    tot_bullets = []
    tot_headline = f"Scoreboard read: {a_lbl} vs. {h_lbl}"
    tot_mode = "pick"
    if tot_prop:
        v_tot = _f(tot_prop.get("base_line"), _f(vm.get("vegas_tot"), 51.5)) or 51.5
        f_tot = _f(tot_prop.get("projected_mean_mu"), _f(vm.get("fair_tot"), v_tot)) or v_tot
        is_u = f_tot < v_tot
        dir_word = "Under" if is_u else "Over"
        gap = abs(f_tot - v_tot)
        t_tier = str(tot_prop.get("tier_badge") or "TOO_CLOSE").upper()

        if t_tier == "DIVERGENCE":
            tot_mode = "warn"
            tot_headline = f"Hold off on the {dir_word} {v_tot:.1f} — verify opt-outs"
            tot_bullets.append({
                "tag": "Large total split",
                "text": f"Our projection lands at {f_tot:.1f} vs. Vegas {v_tot:.1f} ({gap:.1f} pts apart). Double-check late bowl opt-outs and kickoff weather.",
                "tone": "gold",
            })
        elif t_tier == "SMASH":
            tot_headline = _pick_var(f"{gid}|ncaa_tot_sm", [
                f"Hammer watch: {dir_word} {v_tot:.1f}",
                f"Why the {dir_word} {v_tot:.1f} stands out",
            ])
        elif gap < 0.4:
            tot_headline = f"Tightly priced at {v_tot:.1f} — razor-thin {dir_word} lean"
        else:
            tot_headline = _pick_var(f"{gid}|ncaa_tot_ln", [
                f"Lean {dir_word} {v_tot:.1f} — short of official SMASH",
                f"Points lean {dir_word} {v_tot:.1f} ({f_tot:.1f} fair)",
            ])

        wb = _format_football_weather_bullet(game, env, wx_drag, is_total=True)
        wx_hero = bool(is_u and wb and ("Nasty" in wb["tag"] or "storm" in wb["tag"].lower() or "Wind" in wb["tag"]))
        if wx_hero:
            tot_bullets.append(wb)

        if h_op is not None and h_dp is not None and a_op is not None and a_dp is not None:
            pace_bit = ""
            if h_pace is not None and a_pace is not None:
                avg_p = (h_pace + a_pace) / 2.0
                feel = "slow, clock-chewing" if avg_p <= 64.5 else ("track-meet" if avg_p >= 73.0 else "steady")
                pace_bit = f" at a {feel} pace (~{avg_p:.0f} plays/gm)"
            tot_bullets.append({
                "tag": _pick_var(f"{gid}|ncaa_sc_tag", ["Scoreboard math", "Tempo & firepower", "Expected script"]),
                "text": f"Our fair total sits at {f_tot:.1f} against {v_tot:.1f}. {a_lbl} ({a_op:.1f} for / {a_dp:.1f} allowed) meets {h_lbl} ({h_op:.1f} / {h_dp:.1f}){pace_bit}.",
                "tone": "emerald" if t_tier == "SMASH" else "cyan",
            })

        if hc in ("ARMY", "NAVY", "AFA") or ac in ("ARMY", "NAVY", "AFA"):
            both = hc in ("ARMY", "NAVY", "AFA") and ac in ("ARMY", "NAVY", "AFA")
            tot_bullets.append({
                "tag": "Clock-bleeder",
                "text": "Dual service-academy ground attacks chew the game clock down to the bone — fewest possessions on the board." if both else "Service-academy triple-option football bleeds possessions and shrinks the clock for both sidelines.",
                "tone": "gold",
            })
        elif wb and not wx_hero:
            tot_bullets.append(wb)

        opt_tot = _f(bov.get("optout_tot_drag"), 0.0) or 0.0
        if abs(opt_tot) >= 0.4 and len(tot_bullets) < 3:
            if opt_tot > 0:
                ot_txt = f"Defensive portal opt-outs actually tilt this game slightly higher (+{opt_tot:.1f} pts of scoring lift)."
            else:
                ot_txt = f"Missing offensive playmakers from the portal trim roughly {abs(opt_tot):.1f} pts off expected scoring."
            tot_bullets.append({"tag": "Opt-out scoring impact", "text": ot_txt, "tone": "gold"})

    # --- 3. MONEYLINE ---
    ml_bullets = []
    ml_headline = f"Outright call: {a_lbl} vs. {h_lbl}"
    ml_mode = "pick"
    if ml_prop:
        is_home_ml = _prop_is_home(ml_prop, hc, ac)
        ml_lbl = h_lbl if is_home_ml else a_lbl
        ml_odds = int(round(_f(ml_prop.get("base_odds_over"), -110) or -110))
        ml_prob = (_f(ml_prop.get("model_win_prob"), 0.50) or 0.50) * 100.0
        imp = (abs(ml_odds) / (abs(ml_odds) + 100.0) * 100.0) if ml_odds < 0 else (100.0 / (ml_odds + 100.0) * 100.0)
        fair_m = _f(ml_prop.get("projected_mean_mu"), 0.0) or 0.0

        if ml_prop.get("is_upset_pick"):
            ml_headline = f"Live upset shot: {ml_lbl} ({ml_odds:+d})"
        elif ml_prop.get("is_fav_anchor"):
            ml_headline = f"Anchor favorite: {ml_lbl} ({ml_odds:+d})"
        else:
            ml_headline = f"Outright winner: {ml_lbl} ({ml_odds:+d})"

        diff_p = ml_prob - imp
        if diff_p >= 2.5:
            edge_txt, tone_m = "real plus-EV value at this price", "emerald"
        elif diff_p <= -3.5:
            edge_txt, tone_m = f"way too steep a vig tax at {ml_odds:+d} — skip the ML", "gold"
        else:
            edge_txt, tone_m = "fairly priced by the books", "cyan"

        ml_bullets.append({
            "tag": "Price vs. win odds",
            "text": f"We give {ml_lbl} a {ml_prob:.0f}% shot straight up (~{abs(fair_m):.1f} pts better) vs. the {imp:.0f}% break-even at {ml_odds:+d} — {edge_txt}.",
            "tone": tone_m,
        })
        if sp_bullets:
            ml_bullets.append(sp_bullets[0])

    return {
        "spread": {"headline": sp_headline, "mode": sp_mode, "bullets": sp_bullets[:3]},
        "total": {"headline": tot_headline, "mode": tot_mode, "bullets": tot_bullets[:3]},
        "moneyline": {"headline": ml_headline, "mode": ml_mode, "bullets": ml_bullets[:3]},
    }


def build_football_why_bullets(game):
    if not isinstance(game, dict):
        return {}
    lg = str(game.get("league") or "NFL").upper()
    return _build_ncaa_why_bullets(game) if lg == "NCAA" else _build_nfl_why_bullets(game)


def build_hoops_why_bullets(game):
    """High-pizzazz, star-grounded, deterministic plain-English WHY bullets for Men's CBB."""
    if not isinstance(game, dict):
        return {}
    gid = str(game.get("game_id") or "")
    hc, ac = str(game.get("home_team") or "HOME"), str(game.get("away_team") or "AWAY")
    h_lbl, a_lbl = _team_label(game.get("home_full_name"), hc, "NCAAB"), _team_label(game.get("away_full_name"), ac, "NCAAB")
    ht, at = (game.get("team_telemetry") or {}).get("home") or {}, (game.get("team_telemetry") or {}).get("away") or {}
    env, circ = game.get("environmental_payload") or {}, game.get("circadian_payload") or {}
    vm = game.get("v250_model") or {}

    pick_home = bool(vm.get("pick_home", True))
    pick_lbl, opp_lbl = (h_lbl, a_lbl) if pick_home else (a_lbl, h_lbl)
    p_tel, o_tel = (ht, at) if pick_home else (at, ht)

    v_line = _f(vm.get("pick_line"), 0.0) or 0.0
    p_fair = _f(vm.get("pick_fair"), v_line) or v_line
    sp_gap = abs(v_line - p_fair)
    sp_tier = str(vm.get("sp_tier") or "TOO_CLOSE").upper()
    conv_t = str(vm.get("conv_tier") or "").upper()
    unrated = bool(game.get("unrated_team_alert"))

    p_adjo, p_adjd, p_net = _f(p_tel.get("adj_o")), _f(p_tel.get("adj_d")), _f(p_tel.get("net_rtg"))
    o_adjo, o_adjd, o_net = _f(o_tel.get("adj_o")), _f(o_tel.get("adj_d")), _f(o_tel.get("net_rtg"))
    p_rk, o_rk = p_tel.get("power_rank"), o_tel.get("power_rank")
    p_cft = _f(p_tel.get("clutch_ft_pct"), _f(p_tel.get("ft_pct")))
    o_cft = _f(o_tel.get("clutch_ft_pct"), _f(o_tel.get("ft_pct")))
    p_oreb, o_oreb = _f(p_tel.get("oreb_pct")), _f(o_tel.get("oreb_pct"))
    p_stk = int(round(_f(p_tel.get("active_win_streak"), 0) or 0))
    o_stk = int(round(_f(o_tel.get("active_win_streak"), 0) or 0))
    elev_ft = int(round((_f(env.get("elevation_m"), 180.0) or 180.0) * 3.28084))
    sight = str(env.get("sightline_type") or game.get("sightline_type") or "campus").lower()
    star_p = _top_star_hoops(p_tel)
    star_o = _top_star_hoops(o_tel)

    # --- 1. SPREAD ---
    sp_bullets = []
    sp_mode = "pick"
    if unrated:
        sp_mode = "warn"
        sp_headline = f"Skipping {a_lbl} at {h_lbl} — thin tape"
        sp_bullets.append({
            "tag": "Too early on tape",
            "text": "One side doesn't have enough Division I games logged yet for a reliable rating — sitting completely out.",
            "tone": "red",
        })
    elif vm.get("hot_streak_veto"):
        sp_mode = "warn"
        sp_headline = f"Don't pay the hot-streak tax on {pick_lbl} {_signed(v_line, 1)}"
        sp_bullets.append({
            "tag": "Public heater tax",
            "text": f"{pick_lbl} walks in riding a {p_stk}-game win streak, and books love inflating favorites once casual money piles onto a streak.",
            "tone": "red",
        })
    elif vm.get("reverse_steam_veto"):
        sp_mode = "warn"
        sp_headline = f"Step aside on {pick_lbl} {_signed(v_line, 1)} — sharp pushback"
        sp_bullets.append({
            "tag": "Market pushed back",
            "text": "The spread steamed at least 2 points against our side with no injury listed yet — we respect the sharp money and pass.",
            "tone": "gold",
        })
    elif sp_tier == "DIVERGENCE":
        sp_mode = "warn"
        sp_headline = f"Blind-spot alert on {pick_lbl} {_signed(v_line, 1)}"
        sp_bullets.append({
            "tag": "Check warmups first",
            "text": f"We project {pick_lbl} {_signed(p_fair, 1)}, sitting {sp_gap:.1f} pts away from Vegas ({_signed(v_line, 1)}). Quarantine stays on until late lineup news clears.",
            "tone": "gold",
        })
    elif conv_t == "BLOWOUT_CAP":
        sp_headline = f"Buy-game blowout watch — raw lean {pick_lbl} {_signed(v_line, 1)}"
    elif sp_tier == "SMASH":
        sp_headline = _pick_var(f"{gid}|cbb_sp_sm", [
            f"Green light on {pick_lbl} {_signed(v_line, 1)}",
            f"Why {pick_lbl} {_signed(v_line, 1)} hits our SMASH radar",
        ])
    elif sp_gap < 0.8:
        sp_headline = _pick_var(f"{gid}|cbb_sp_dead", [
            f"Vegas nailed this number — whisper lean {pick_lbl} {_signed(v_line, 1)}",
            f"Paper-thin edge on {pick_lbl} {_signed(v_line, 1)} (coin flip)",
        ])
    else:
        sp_headline = _pick_var(f"{gid}|cbb_sp_ln", [
            f"Lean {pick_lbl} {_signed(v_line, 1)} — keep it in TEASE",
            f"Math tilts to {pick_lbl} {_signed(v_line, 1)} ({_signed(p_fair, 1)} fair)",
            f"Slight value on {pick_lbl} {_signed(v_line, 1)}, short of SMASH",
        ])

    if p_adjo is not None and p_adjd is not None and o_adjo is not None and o_adjd is not None:
        pr_s = f" (#{int(p_rk)})" if p_rk else ""
        or_s = f" (#{int(o_rk)})" if o_rk else ""
        star_mid = f", led by {star_p}," if star_p else ""
        star_end = f" (led by {star_p})" if star_p else ""
        if v_line >= 20.0 and (p_net or 0.0) < (o_net or 0.0):
            stk_txt = _pick_var(f"{gid}|cbb_buytxt", [
                f"{opp_lbl}{or_s} owns the talent gap ({_signed(o_net, 1)} vs. {_signed(p_net, 1)} per 100), but laying {v_line:.1f} is a mountain — {pick_lbl}{pr_s}{star_mid} just has to keep the bench minutes respectable.",
                f"Huge talent mismatch favoring {opp_lbl}{or_s} ({_signed(o_net, 1)} net rating), yet {v_line:.1f} pts leaves massive backdoor room for {pick_lbl}{pr_s}{star_mid} once starters rest.",
                f"Nobody doubts {opp_lbl}{or_s} wins comfortably ({_signed(o_net, 1)} vs. {_signed(p_net, 1)}), but covering {v_line:.1f} requires 40 full minutes of foot-on-the-gas basketball against {pick_lbl}{pr_s}{star_end}.",
            ])
            stk_tag = _pick_var(f"{gid}|cbb_buyt", ["Massive chalk tax", "Buy-game math", "Giant spread cushion", "Backdoor territory"])
        elif v_line > 0 and (p_net or 0.0) < (o_net or 0.0):
            stk_txt = _pick_var(f"{gid}|cbb_dogtxt", [
                f"{opp_lbl}{or_s} brings the stronger profile ({_signed(o_net, 1)} net rating), just not by {v_line:.1f} pts — {pick_lbl}{pr_s} ({_signed(p_net, 1)}){star_mid} has enough scoring punch to hang inside the number.",
                f"Yes, {opp_lbl}{or_s} is the better roster ({_signed(o_net, 1)} vs. {_signed(p_net, 1)}), but catching {v_line:.1f} with {pick_lbl}{pr_s}{star_mid} gives you real cushion in a competitive game.",
            ])
            stk_tag = _pick_var(f"{gid}|cbb_dogt", ["Live dog math", "Too many points", "Why the dog hangs"])
        else:
            stk_txt = f"{pick_lbl}{pr_s} brings the cleaner two-way profile ({_signed(p_net, 1)} per 100: {p_adjo:.0f} off / {p_adjd:.0f} def){star_mid} against {opp_lbl}{or_s} ({_signed(o_net, 1)})."
            stk_tag = _pick_var(f"{gid}|cbb_favt", ["Two-way efficiency", "Court-level edge", "Efficiency gap"])
        sp_bullets.append({"tag": stk_tag, "text": stk_txt, "tone": "emerald" if sp_tier == "SMASH" else "cyan"})

    pz_aligned = (_f(vm.get("pz_edge_home"), 0.0) or 0.0) * (1.0 if pick_home else -1.0)
    if o_stk >= 3 and p_cft is not None and o_cft is not None and (p_cft - o_cft) >= 2.5:
        sp_bullets.append({
            "tag": "Fading the heater",
            "text": f"Books are taxing {_poss(opp_lbl)} {o_stk}-game win streak, and in a tight final five minutes {pick_lbl} drains {p_cft:.0f}% at the stripe vs. {o_cft:.0f}%.",
            "tone": "emerald",
        })
    elif pz_aligned >= 0.30:
        o_st = str(o_tel.get("def_style") or "BALANCED").lower()
        style_txt = "full-court pressure" if "press" in o_st else ("zone shell" if "zone" in o_st else "defensive look")
        sp_bullets.append({
            "tag": "Scheme edge",
            "text": f"{pick_lbl} grades cleanly against {_poss(opp_lbl)} {style_txt} — cleaner half-court looks and fewer live-ball turnovers.",
            "tone": "cyan",
        })
    elif p_oreb is not None and o_oreb is not None and abs(p_oreb - o_oreb) >= 3.0:
        if p_oreb > o_oreb:
            g_txt = f"{pick_lbl} punishes the offensive glass ({p_oreb:.0f}% vs. {opp_lbl} at {o_oreb:.0f}%), piling up extra putbacks."
            g_tag = "Crashing the glass"
        else:
            g_txt = f"Box-out warning: {opp_lbl} grabs {o_oreb:.0f}% of misses on the offensive glass vs. {pick_lbl} at {p_oreb:.0f}%."
            g_tag = "Rebounding battle"
        sp_bullets.append({"tag": g_tag, "text": g_txt, "tone": "cyan" if p_oreb > o_oreb else "neutral"})
    elif p_cft is not None and o_cft is not None:
        if p_cft >= o_cft + 4.0:
            ft_txt = f"Clutch-time closer edge: {pick_lbl} buries {p_cft:.0f}% at the foul line late vs. {opp_lbl} at {o_cft:.0f}%."
        elif o_cft >= p_cft + 4.0:
            ft_txt = f"Late-game foul watch: {opp_lbl} shoots {o_cft:.0f}% in clutch trips vs. {pick_lbl} at {p_cft:.0f}%."
        else:
            ft_txt = f"Even at the charity stripe late ({pick_lbl} {p_cft:.0f}% vs. {opp_lbl} {o_cft:.0f}%)."
        sp_bullets.append({"tag": "Late-game free throws", "text": ft_txt, "tone": "neutral"})

    spot_bits = []
    if abs(_f(at.get("star_injury_delta"), 0.0) or 0.0) >= 0.25:
        spot_bits.append(f"{a_lbl} lineup hit ({at.get('star_injury_note') or _signed(at.get('star_injury_delta'), 1) + ' pts'})")
    if abs(_f(ht.get("star_injury_delta"), 0.0) or 0.0) >= 0.25:
        spot_bits.append(f"{h_lbl} lineup hit ({ht.get('star_injury_note') or _signed(ht.get('star_injury_delta'), 1) + ' pts'})")
    if circ.get("away_is_b2b") or circ.get("home_is_b2b"):
        b_lbl = a_lbl if circ.get("away_is_b2b") else h_lbl
        spot_bits.append(f"{b_lbl} on zero days' rest (B2B)")
    if elev_ft >= 4500:
        spot_bits.append(f"thin mountain air at {elev_ft:,} ft")
    if game.get("neutral_site"):
        spot_bits.append("neutral floor (no student section)")
    if spot_bits and len(sp_bullets) < 3:
        sp_bullets.append({"tag": "Spot to note", "text": _cap_first("; ".join(spot_bits[:2])) + ".", "tone": "gold"})

    # --- 2. TOTAL ---
    v_tot = _f(vm.get("vegas_tot"), 144.5) or 144.5
    f_tot = _f(vm.get("fair_tot"), v_tot) or v_tot
    is_u = f_tot < v_tot
    dir_word = "Under" if is_u else "Over"
    t_gap = abs(f_tot - v_tot)
    t_tier = str(vm.get("tot_tier") or "TOO_CLOSE").upper()
    tot_mode = "warn" if (t_tier == "DIVERGENCE" or unrated) else "pick"

    if tot_mode == "warn":
        tot_headline = f"Quarantined {dir_word} {v_tot:.1f} — check injuries"
    elif t_tier == "SMASH":
        tot_headline = f"Fire on the {dir_word} {v_tot:.1f}"
    elif t_gap < 0.6:
        tot_headline = f"Pinned right on {v_tot:.1f} — coin-flip {dir_word}"
    else:
        tot_headline = _pick_var(f"{gid}|cbb_tot_ln", [
            f"Pace leans {dir_word} {v_tot:.1f} ({f_tot:.1f} fair)",
            f"Slight {dir_word} {v_tot:.1f} tilt — staying in TEASE",
            f"Clock points {dir_word} {v_tot:.1f} ({t_gap:.1f} pts of room)",
        ])

    tot_bullets = []
    proj_poss = _f(vm.get("proj_poss"), 68.0) or 68.0
    h_pace = _f(ht.get("pace_poss"), 68.0) or 68.0
    a_pace = _f(at.get("pace_poss"), 68.0) or 68.0
    tempo_feel = "half-court rock fight" if proj_poss <= 65.5 else ("up-and-down track meet" if proj_poss >= 71.5 else "controlled tempo")
    tot_bullets.append({
        "tag": _pick_var(f"{gid}|cbb_pacetag", ["Tempo script", "Possession math", "Clock & rhythm"]),
        "text": f"Fair total lands at {f_tot:.1f} vs. {v_tot:.1f} posted ({t_gap:.1f} pts {'below' if is_u else 'above'}). Expect a {tempo_feel} (~{proj_poss:.0f} trips: {a_lbl} {a_pace:.0f}, {h_lbl} {h_pace:.0f}).",
        "tone": "emerald" if t_tier == "SMASH" else "cyan",
    })

    h_ftr, a_ftr = _f(ht.get("ftr")), _f(at.get("ftr"))
    if h_ftr is not None and a_ftr is not None:
        avg_ftr = (h_ftr + a_ftr) / 2.0
        if avg_ftr <= 30.5:
            wh_txt = f"Quiet whistles ({avg_ftr:.0f}% FT rate) keep the clock moving; defenses yield {_f(at.get('adj_d'), 104.0):.0f} ({a_lbl}) and {_f(ht.get('adj_d'), 104.0):.0f} ({h_lbl}) per 100."
        elif avg_ftr >= 37.0:
            wh_txt = f"Parade to the stripe ({avg_ftr:.0f}% combined FT rate) — watch out for late foul-fests inflating points (defenses at {_f(at.get('adj_d'), 104.0):.0f} / {_f(ht.get('adj_d'), 104.0):.0f})."
        else:
            wh_txt = f"Normal foul volume ({avg_ftr:.0f}% FT rate) against defenses allowing {_f(at.get('adj_d'), 104.0):.0f} ({a_lbl}) and {_f(ht.get('adj_d'), 104.0):.0f} ({h_lbl}) per 100."
        tot_bullets.append({"tag": _pick_var(f"{gid}|cbb_fttag", ["Whistle & stop profile", "Free throws & defense"]), "text": wh_txt, "tone": "neutral"})

    if "dome" in sight or "nfl" in sight or "ballroom" in sight:
        tot_bullets.append({
            "tag": "Sightline shooter tax",
            "text": "Deep stadium/ballroom backdrops notoriously distort three-point depth perception — strong tailwind for the Under.",
            "tone": "gold",
        })
    elif elev_ft >= 4500:
        tot_bullets.append({
            "tag": "Altitude dead legs",
            "text": f"Playing at {elev_ft:,} ft saps legs after halftime, flattening jump shots down the stretch.",
            "tone": "gold",
        })

    # --- 3. MONEYLINE ---
    fair_home_sp = _f(vm.get("fair_home_sp"), 0.0) or 0.0
    ml_lbl = h_lbl if fair_home_sp <= 0.0 else a_lbl
    ml_code = hc if fair_home_sp <= 0.0 else ac
    ml_star = _top_star_hoops(ht if fair_home_sp <= 0.0 else at)
    ml_props = [p for p in (game.get("props_board") or []) if p.get("market_type") == "moneyline"]
    ml_p = next((p for p in ml_props if str(p.get("team") or "").upper() == ml_code), None)
    ml_odds = int(round(_f(ml_p.get("base_odds_over"), -110) or -110)) if ml_p else None
    ml_headline = f"Outright call: {ml_lbl}{f' ({ml_odds:+d})' if ml_odds is not None else ''}"
    ml_bullets = []
    if ml_odds is not None:
        imp = (abs(ml_odds) / (abs(ml_odds) + 100.0) * 100.0) if ml_odds < 0 else (100.0 / (ml_odds + 100.0) * 100.0)
        star_s = f" behind {ml_star}" if ml_star else ""
        ml_bullets.append({
            "tag": "Straight-up read",
            "text": f"We have {ml_lbl} winning outright by ~{abs(fair_home_sp):.1f} pts{star_s}, against {ml_odds:+d} ({imp:.0f}% break-even) at the window.",
            "tone": "gold" if ml_odds > 0 else "cyan",
        })
    else:
        star_s = f" behind {ml_star}" if ml_star else ""
        ml_bullets.append({
            "tag": "Straight-up read",
            "text": f"Our core projects {ml_lbl} to take this outright by roughly {abs(fair_home_sp):.1f} pts{star_s}.",
            "tone": "cyan",
        })
    if sp_bullets:
        ml_bullets.append(sp_bullets[0])

    return {
        "spread": {"headline": sp_headline, "mode": sp_mode, "bullets": sp_bullets[:3]},
        "total": {"headline": tot_headline, "mode": tot_mode, "bullets": tot_bullets[:3]},
        "moneyline": {"headline": ml_headline, "mode": "warn" if unrated else "pick", "bullets": ml_bullets[:3]},
    }


def attach_football_why_bullets(games_list):
    attached = 0
    for g in (games_list or []):
        if not isinstance(g, dict):
            continue
        try:
            g["why_bullets"] = build_football_why_bullets(g)
            attached += 1
        except Exception:
            pass
    return attached


def attach_hoops_why_bullets(games_list):
    attached = 0
    for g in (games_list or []):
        if not isinstance(g, dict):
            continue
        try:
            g["why_bullets"] = build_hoops_why_bullets(g)
            attached += 1
        except Exception:
            pass
    return attached
