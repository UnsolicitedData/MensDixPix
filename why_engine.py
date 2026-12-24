#!/usr/bin/env python3
"""
DIXPIX — ZERO-WEIGHT "WHY THE PICK" HUMAN EXPLANATION ENGINE (v1.1)
Deterministic, $0-API-cost, read-only plain-English explainer for NFL, NCAA FBS, and Men's CBB.

Design Contract:
  - STRICTLY ZERO-WEIGHT: Never modifies fair lines, probabilities, EV%, Kelly, or badges.
  - Consumes only telemetry already fetched by scraper.py and hoops_scraper.py.
  - Speaks in natural, personal, plain English ("human terms") — no spreadsheet jargon or
    internal model codewords — while staying 100% grounded in the real matchup numbers.
"""

import math
import re


_TWO_WORD_MASCOTS = {
    "crimson tide", "fighting irish", "demon deacons", "red raiders", "golden bears",
    "golden gophers", "golden hurricane", "golden eagles", "golden flashes",
    "blue devils", "blue raiders", "blue hens", "yellow jackets", "tar heels",
    "sun devils", "horned frogs", "nittany lions", "mean green", "ragin cajuns",
    "black knights", "scarlet knights", "fighting illini", "thundering herd",
    "red wolves", "green wave", "wolf pack", "rainbow warriors",
    "ramblin wreck", "red hawks", "redhawks", "running rebels", "runnin rebels",
    "blue hose", "purple aces", "golden grizzlies", "fighting hawks",
    "fighting camels", "red flash", "red storm", "blue jays", "orange men",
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

_UPPER_ACRONYMS = {
    "unlv", "byu", "ucla", "usc", "lsu", "smu", "tcu", "ucf", "uab", "usf",
    "utep", "utsa", "vcu", "unc", "nc", "siu", "niu", "wku", "fiu", "fau",
    "odu", "jmu", "csu", "sdsu", "sjsu", "umbc", "njit", "utrgv", "liu",
    "iupui", "uc", "ut", "u", "vmi", "am", "a&m", "a&t", "umbc", "uncw",
    "uncg", "unca", "etsu", "utah", "uab", "uic", "siue", "ipfw", "fdu",
    "lmu", "umb", "csun", "csuf", "csub", "ucsb", "ucsd", "uci", "ucr",
    "osu", "msu", "wsu", "ksu", "isu", "wvu", "fsu", "gcu", "uvu", "suu",
    "nau", "ewu", "nmsu", "unm", "usu", "afa", "wmu", "emu", "cmu", "bgsu",
    "mtsu", "shsu", "txst", "usm", "ulm", "ull", "nd", "ou", "uk", "gt",
    "vt", "bc", "uva", "troy", "rice", "duke", "army", "navy", "iowa", "ohio",
}

_SPECIAL_CASE_WORDS = {
    "uconn": "UConn", "umass": "UMass", "depaul": "DePaul", "mcneese": "McNeese",
    "duquesne": "Duquesne", "of": "of", "the": "the", "at": "at", "and": "and",
    "st": "St.", "mt": "Mt.", "a&m": "A&M", "a&t": "A&T", "ole": "Ole",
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
    if not s:
        return s
    return s[0].upper() + s[1:]


def _smart_title_school(raw):
    s = str(raw or "").strip()
    if not s:
        return s
    # If already has mixed casing (e.g., "Ohio State", "UConn", "McNeese"), preserve it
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
        elif clean_l in _UPPER_ACRONYMS and len(clean_l) <= 5 and clean_l not in ("utah", "troy", "rice", "duke", "army", "navy", "iowa", "ohio"):
            out.append(w.upper())
        elif "-" in w:
            out.append("-".join(p.capitalize() for p in w.split("-")))
        else:
            out.append(w.capitalize())
    return " ".join(out)


def _team_label(full_name, code, league="NFL"):
    """Turns 'Green Bay Packers' -> 'Green Bay', 'idaho' -> 'Idaho', 'Marshall Thundering Herd' -> 'Marshall'."""
    c_up = str(code or "").strip().upper()
    if str(league or "").upper() == "NFL" and c_up in _NFL_SHORT_NAMES:
        return _NFL_SHORT_NAMES[c_up]
    raw = str(full_name or "").strip()
    if not raw or raw.upper() == c_up:
        return c_up or "This team"
    low = re.sub(r"['’]", "", raw.lower()).strip()
    # Strip known 2-word and 1-word mascots cleanly across NCAA & Men's CBB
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


def _possessive(name):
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
    if rk is not None:
        return f"{nm} (#{int(rk)})"
    return nm


def _humanize_portal_note(raw_note, hc, ac, h_lbl, a_lbl, net_shift=0.0):
    """Converts 'WYO: Auto: QB1 Tyler Hughes out/portal + 5 opt-out/portal (LB/RB/S/WR) [Covers] (-8.3 pts · BAKED IN)'
    into clean human English."""
    s = str(raw_note or "").strip()
    if not s:
        return ""
    team_lbl = ""
    m_pref = re.match(r"^([A-Z0-9&]{2,5})\s*:\s*(.*)$", s)
    if m_pref:
        code_p = m_pref.group(1).upper()
        s = m_pref.group(2).strip()
        if code_p == hc:
            team_lbl = h_lbl
        elif code_p == ac:
            team_lbl = a_lbl
        else:
            team_lbl = code_p
    s = re.sub(r"^Auto:\s*", "", s, flags=re.I)
    s = re.sub(r"\s*\[[^\]]+\]", "", s)
    s = re.sub(r"\s*\([^)]*BAKED IN[^)]*\)", "", s, flags=re.I)
    s = re.sub(r"\s*\([+-]?\d+(?:\.\d+)?\s*pts?\)", "", s, flags=re.I)
    s = re.sub(r"\bQB1\b", "starting QB", s)
    s = re.sub(r"\bopt-out/portal\b", "opt-outs/portal exits", s, flags=re.I)
    s = re.sub(r"\bout/portal\b", "out (portal/opt-out)", s, flags=re.I)
    s = re.sub(r"\s*\+\s*", " plus ", s)
    s = re.sub(r"\s+", " ", s).strip(" .;-")
    if team_lbl and not s.lower().startswith(team_lbl.lower()):
        s = f"{team_lbl} is dealing with {s}"
    if abs(net_shift or 0.0) >= 0.2:
        return f"{_cap_first(s)} — we've already baked that into our line (a {abs(net_shift):.1f}-point adjustment)."
    return f"{_cap_first(s)} — already factored into our number."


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
    is_dome = bool(env.get("is_dome"))
    venue = str(game.get("venue_name") or "").strip()
    elev_m = _f(env.get("elevation_m"), 0.0) or 0.0
    elev_ft = int(round(elev_m * 3.28084))
    wcc = env.get("weather_crosscheck") or {}
    metar_stn = str(wcc.get("metar_station") or "").strip()
    metar_wx = str(wcc.get("metar_wx") or "").strip()

    if is_dome:
        if is_total:
            v_txt = f" inside {venue}" if venue else " indoors"
            return {
                "tag": "Fast track indoors",
                "text": f"Playing{v_txt} at 72°F means zero wind and clean footing — ideal conditions for quarterbacks and kickers.",
                "tone": "cyan",
            }
        return None

    temp_f = _f(env.get("temperature_f"), 56.0)
    wind_mph = _f(env.get("eff_wind_mph"), _f(env.get("wind_mph"), 0.0)) or 0.0
    gust_mph = _f(env.get("wind_gusts_mph"), 0.0) or 0.0
    precip = _f(env.get("precipitation"), 0.0) or 0.0
    snow = _f(env.get("snowfall"), 0.0) or 0.0
    heavy_storm = bool(env.get("heavy_storm"))
    badges = [str(b).upper() for b in (env.get("weather_badges") or [])]

    obs_note = f" (confirmed live at {metar_stn})" if (metar_stn and metar_wx and metar_wx != "DRY/CLR") else ""

    if heavy_storm or "SNOW" in badges or snow >= 0.5 or wind_mph >= 15.0:
        conds = [f"{int(round(temp_f))}°F"]
        if wind_mph >= 12.0:
            w_s = f"{wind_mph:.0f} mph winds"
            if gust_mph >= 20.0:
                w_s += f" (gusting to {gust_mph:.0f})"
            conds.append(w_s)
        if snow > 0:
            conds.append("snow in the forecast")
        elif heavy_storm or precip >= 2.0:
            conds.append("heavy rain moving through")
        elif precip >= 0.5:
            conds.append("wet conditions")
        drag_s = f", knocking roughly {abs(wx_drag):.1f} points off the scoring" if (wx_drag or 0.0) <= -0.4 else ""
        return {
            "tag": "Rough weather at kickoff",
            "text": f"Expect messy football outside — {', '.join(conds)}{obs_note}. That kind of weather kills deep passes and long field goals{drag_s}.",
            "tone": "cyan",
        }

    if is_total and (wind_mph >= 10.0 or temp_f <= 40.0 or (wx_drag or 0.0) <= -0.6):
        drag_s = f" (about {abs(wx_drag):.1f} points of weather drag)" if (wx_drag or 0.0) <= -0.4 else ""
        return {
            "tag": "Chilly & breezy outside",
            "text": f"At {int(round(temp_f))}°F with {wind_mph:.0f} mph wind, the heavier air slows down deep throws and trims kicking range{drag_s}.",
            "tone": "cyan",
        }

    if elev_ft >= 4500:
        v_txt = f" at {venue}" if venue else ""
        return {
            "tag": "Thin mountain air",
            "text": f"Playing up at {elev_ft:,} ft{v_txt} gives kickers extra carry, but the altitude usually wears down visiting legs by the 4th quarter.",
            "tone": "gold",
        }

    if is_total:
        return {
            "tag": "Clean weather",
            "text": f"Mild weather at kickoff ({int(round(temp_f))}°F, {wind_mph:.0f} mph wind), so the teams — not the elements — will decide this total.",
            "tone": "neutral",
        }
    return None


def _build_nfl_why_bullets(game):
    hc = str(game.get("home_team") or "HOME")
    ac = str(game.get("away_team") or "AWAY")
    h_lbl = _team_label(game.get("home_full_name"), hc, "NFL")
    a_lbl = _team_label(game.get("away_full_name"), ac, "NFL")
    ht = (game.get("team_telemetry") or {}).get("home") or {}
    at = (game.get("team_telemetry") or {}).get("away") or {}
    env = game.get("environmental_payload") or {}
    circ = game.get("circadian_payload") or {}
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
    h_hav, a_hav = _f(ht.get("havoc_ratio")), _f(at.get("havoc_ratio"))
    rest_diff = int(round(_f(circ.get("rest_differential_days"), 0) or 0))

    # --- 1. SPREAD ---
    sp_bullets = []
    sp_headline = f"Our read on {a_lbl} at {h_lbl}"
    sp_mode = "pick"
    if sp_prop:
        is_home = _prop_is_home(sp_prop, hc, ac)
        pick_lbl = h_lbl if is_home else a_lbl
        opp_lbl = a_lbl if is_home else h_lbl
        pick_tel = ht if is_home else at
        opp_tel = at if is_home else ht
        v_line = _f(sp_prop.get("base_line"), 0.0) or 0.0
        proj = _f(sp_prop.get("projected_mean_mu"), v_line) or v_line
        gap = abs(v_line - proj)
        tier = str(sp_prop.get("tier_badge") or "TOO_CLOSE").upper()
        sign_mult = 1.0 if is_home else -1.0

        if tier == "DIVERGENCE":
            sp_mode = "warn"
            sp_headline = f"Hold off on {pick_lbl} {_signed(v_line, 1)} for now"
            sp_bullets.append({
                "tag": "Check the news first",
                "text": f"We have this closer to {pick_lbl} {_signed(proj, 1)}, which is {gap:.1f} points off Vegas ({_signed(v_line, 1)}). When we disagree with the market that much, double-check late QB and injury reports before betting.",
                "tone": "gold",
            })
        elif tier == "PASS":
            sp_mode = "pass"
            sp_headline = f"Why we're passing on {pick_lbl} {_signed(v_line, 1)}"
            sp_bullets.append({
                "tag": "Bad number",
                "text": f"You're paying a rough price at {_signed(v_line, 1)} when our fair line sits at {_signed(proj, 1)} — there's no value chasing this side.",
                "tone": "red",
            })
        elif tier == "SMASH":
            sp_headline = f"Why we like {pick_lbl} {_signed(v_line, 1)}"
        else:
            sp_headline = f"Slight lean to {pick_lbl} {_signed(v_line, 1)}"

        drivers = []
        unit_candidates = [
            ("wr_te_rb_vs_sec_pts", "Mismatch through the air", f"{_cap_first(_possessive(pick_lbl))} pass-catchers have a clear edge against {_possessive(opp_lbl)} secondary"),
            ("run_trench_fit_pts", "Winning the ground game", f"{_cap_first(pick_lbl)} has the stronger run-blocking matchup up front against {opp_lbl}"),
            ("pass_trench_linear_pts", "Protection up front", f"{_cap_first(_possessive(pick_lbl))} offensive line should keep the pocket clean against {_possessive(opp_lbl)} pass rush"),
            ("dome_cold_edge_pts", "Dome team in the cold", f"{_cap_first(opp_lbl)} plays indoors and has to travel outside into cold, windy football"),
            ("td_conv_fade_pts", "Luck due to cool off", f"{_cap_first(opp_lbl)} has been riding an unsustainable 3rd-down hot streak that usually snaps back"),
            ("flip_1sc_havoc_pts", "Fluky bounces fading", f"{_cap_first(_possessive(opp_lbl))} recent record is propped up by late-game turnovers that rarely repeat"),
            ("qb_home_edge", "Advantage at quarterback", f"{_cap_first(pick_lbl)} brings the steadier quarterback play into this spot"),
            ("ol_trench_home_edge", "Banged-up offensive line", f"Injuries along {_possessive(opp_lbl)} offensive line give {pick_lbl} a real advantage in the trenches"),
            ("ret_vs_cov_pts", "Hidden field position", f"{_cap_first(pick_lbl)} holds a quiet special-teams edge in the return and coverage game"),
            ("rest_home_pts", "Fresher legs", f"{_cap_first(pick_lbl)} comes in with the better rest advantage"),
            ("kicker_home_edge", "Kicking edge", f"{_cap_first(pick_lbl)} has the more reliable kicking situation if this comes down to a late field goal"),
        ]
        for key, tag_lbl, sentence in unit_candidates:
            raw_v = _f(ub.get(key))
            if raw_v is not None:
                aligned = raw_v * sign_mult
                if aligned >= 0.35:
                    drivers.append((aligned, tag_lbl, f"{sentence} — worth about +{aligned:.1f} points on the spread."))
        drivers.sort(key=lambda x: x[0], reverse=True)
        for _, d_tag, d_txt in drivers[:1]:
            sp_bullets.append({"tag": d_tag, "text": d_txt, "tone": "emerald"})

        if h_op is not None and h_dp is not None and a_op is not None and a_dp is not None:
            p_op, p_dp = (h_op, h_dp) if is_home else (a_op, a_dp)
            o_op, o_dp = (a_op, a_dp) if is_home else (h_op, h_dp)
            p_margin = p_op - p_dp
            o_margin = o_op - o_dp
            if v_line > 0 and p_margin < o_margin:
                stk_txt = f"{_cap_first(opp_lbl)} has the better season numbers ({o_op:.1f} scored / {o_dp:.1f} allowed), just not by {v_line:.1f} points — {pick_lbl} ({p_op:.1f} for / {p_dp:.1f} allowed) stays right inside this number."
            else:
                stk_txt = f"Adjusted for who they've played, {pick_lbl} scores {p_op:.1f} a game and gives up {p_dp:.1f}, while {opp_lbl} sits at {o_op:.1f} scored and {o_dp:.1f} allowed."
            sp_bullets.append({"tag": "How they stack up", "text": stk_txt, "tone": "cyan"})

        qb_p = _fmt_qb_human(pick_tel)
        qb_o = _fmt_qb_human(opp_tel)
        extras = []
        if ub.get("has_roster_cliff"):
            extras.append("recent lineup injuries are already priced in")
        if bool(ht.get("backup_kicker_alert")) or bool(at.get("backup_kicker_alert")):
            k_lbl = h_lbl if ht.get("backup_kicker_alert") else a_lbl
            extras.append(f"{k_lbl} is rolling with a backup kicker")
        if abs(rest_diff) >= 2:
            r_lbl = h_lbl if rest_diff > 0 else a_lbl
            extras.append(f"{r_lbl} has +{abs(rest_diff)} extra days of rest")
        if vm.get("w17_18_rest_guard"):
            extras.append("keep an eye on late-season starter rest")

        if qb_p and qb_o:
            tail = f" — plus {', '.join(extras)}." if extras else "."
            sp_bullets.append({
                "tag": "Under center",
                "text": f"You're backing {qb_p} against {qb_o}{tail}",
                "tone": "gold" if extras else "neutral",
            })
        elif extras:
            sp_bullets.append({"tag": "Spot to know", "text": _cap_first("; ".join(extras)) + ".", "tone": "gold"})
        else:
            wb = _format_football_weather_bullet(game, env, wx_drag, is_total=False)
            if wb:
                sp_bullets.append(wb)

    # --- 2. TOTAL ---
    tot_bullets = []
    tot_headline = f"Our read on the {a_lbl}–{h_lbl} total"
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
            tot_headline = f"Hold off on the {dir_word} {v_tot:.1f} for now"
            tot_bullets.append({
                "tag": "Big gap to verify",
                "text": f"We have this game landing around {f_tot:.1f} — {gap:.1f} points off the posted {v_tot:.1f}. Double-check weather and late QB news before jumping in.",
                "tone": "gold",
            })
        elif t_tier == "PASS":
            tot_mode = "pass"
            tot_headline = f"Why we're skipping the {dir_word} {v_tot:.1f}"
        elif t_tier == "SMASH":
            tot_headline = f"Why we like the {dir_word} {v_tot:.1f}"
        else:
            tot_headline = f"Slight lean to the {dir_word} {v_tot:.1f}"

        wb = _format_football_weather_bullet(game, env, wx_drag, is_total=True)
        wx_is_headline = bool(is_u and wb and wb.get("tag") == "Rough weather at kickoff")
        if wx_is_headline:
            tot_bullets.append(wb)

        if h_op is not None and h_dp is not None and a_op is not None and a_dp is not None:
            pace_s = ""
            if h_pace is not None and a_pace is not None:
                avg_p = (h_pace + a_pace) / 2.0
                feel = "slower" if avg_p <= 60.5 else ("up-tempo" if avg_p >= 65.0 else "steady")
                pace_s = f" at a {feel} pace (~{avg_p:.0f} plays each)"
            tot_bullets.append({
                "tag": "How this game scores",
                "text": f"We see this finishing closer to {f_tot:.1f} than the {v_tot:.1f} on the board. {a_lbl} ({a_op:.1f} PPG) and {h_lbl} ({h_op:.1f} PPG) face defenses allowing {a_dp:.1f} and {h_dp:.1f}{pace_s}.",
                "tone": "emerald" if t_tier == "SMASH" else "cyan",
            })

        if wb and not wx_is_headline:
            tot_bullets.append(wb)

        if h_osr is not None and a_osr is not None and len(tot_bullets) < 3:
            both_low = (h_osr < 0 and a_osr < 0)
            both_high = (h_osr > 0 and a_osr > 0)
            if is_u and both_high:
                ch_txt = f"The one catch: both offenses move the chains well ({a_lbl} {_signed(a_osr * 100.0, 1)}%, {h_lbl} {_signed(h_osr * 100.0, 1)}% vs. league avg), so we're leaning on the weather and scoring ceiling to keep this Under."
            elif (not is_u) and both_low:
                ch_txt = f"Watch out for stalled drives — both offenses have been below average moving the chains ({a_lbl} {_signed(a_osr * 100.0, 1)}%, {h_lbl} {_signed(h_osr * 100.0, 1)}%)."
            elif both_low:
                ch_txt = f"Neither offense has been great at staying ahead of the chains ({a_lbl} {_signed(a_osr * 100.0, 1)}%, {h_lbl} {_signed(h_osr * 100.0, 1)}% vs. league avg), pointing to more punts and stalled drives."
            elif both_high:
                ch_txt = f"Both offenses consistently move the chains ({a_lbl} {_signed(a_osr * 100.0, 1)}%, {h_lbl} {_signed(h_osr * 100.0, 1)}% vs. league avg), which keeps drives alive for points."
            else:
                ch_txt = f"Chain-moving consistency splits here ({a_lbl} {_signed(a_osr * 100.0, 1)}%, {h_lbl} {_signed(h_osr * 100.0, 1)}% vs. league avg), shaping how often drives finish in the end zone."
            tot_bullets.append({"tag": "Moving the chains", "text": ch_txt, "tone": "neutral"})
        elif h_hav is not None and a_hav is not None and len(tot_bullets) < 3:
            tot_bullets.append({
                "tag": "Pressure & big stops",
                "text": f"Defensive disruption sits at {a_lbl} {a_hav:.2f}x and {h_lbl} {h_hav:.2f}x league average — the more sacks and tackles for loss, the harder it is to sustain long drives.",
                "tone": "neutral",
            })

    # --- 3. MONEYLINE ---
    ml_bullets = []
    ml_headline = f"Who wins outright: {a_lbl} at {h_lbl}"
    ml_mode = "pick"
    if ml_prop:
        is_home_ml = _prop_is_home(ml_prop, hc, ac)
        ml_lbl = h_lbl if is_home_ml else a_lbl
        opp_lbl = a_lbl if is_home_ml else h_lbl
        ml_odds = int(round(_f(ml_prop.get("base_odds_over"), -110) or -110))
        ml_prob = (_f(ml_prop.get("model_win_prob"), 0.50) or 0.50) * 100.0
        imp = (abs(ml_odds) / (abs(ml_odds) + 100.0) * 100.0) if ml_odds < 0 else (100.0 / (ml_odds + 100.0) * 100.0)
        fair_m = _f(ml_prop.get("projected_mean_mu"), 0.0) or 0.0
        ml_tier = str(ml_prop.get("tier_badge") or "TOO_CLOSE").upper()
        is_dog = ml_odds > 0

        if ml_tier == "DIVERGENCE":
            ml_mode = "warn"
            ml_headline = f"Hold off on {ml_lbl} ML for now"
        elif ml_prop.get("is_upset_pick"):
            ml_headline = f"Why we like {ml_lbl} to pull the upset ({ml_odds:+d})"
        elif ml_prop.get("is_fav_anchor"):
            ml_headline = f"Why {ml_lbl} ({ml_odds:+d}) works as a parlay anchor"
        else:
            ml_headline = f"Who we think wins outright: {ml_lbl} ({ml_odds:+d})"

        edge_phrase = "giving you real value on the ticket" if (ml_prob > imp + 2.5) else "right around where the books have it priced"
        ml_bullets.append({
            "tag": "The price vs. our odds",
            "text": f"We give {ml_lbl} about a {ml_prob:.0f}% shot to win outright (winning by roughly {abs(fair_m):.1f} pts), compared to the {imp:.0f}% break-even you're paying at {ml_odds:+d} — {edge_phrase}.",
            "tone": "emerald" if (ml_prob > imp + 2.5) else "cyan",
        })
        if sp_bullets:
            ml_bullets.append(sp_bullets[0])
        if is_dog and ml_prob > 50.0:
            ml_bullets.append({
                "tag": "Live underdog",
                "text": f"We actually have {ml_lbl} winning this game straight up against {opp_lbl}, so getting plus-money ({ml_odds:+d}) is a sweet bonus.",
                "tone": "gold",
            })
        elif ml_prop.get("is_fav_anchor"):
            ml_bullets.append({
                "tag": "Steady ticket builder",
                "text": "Strong, reliable favorite profile — built to anchor Round Robins, Patents, or multi-leg parlays without taking on crazy chalk.",
                "tone": "cyan",
            })

    return {
        "spread": {"headline": sp_headline, "mode": sp_mode, "bullets": sp_bullets[:3]},
        "total": {"headline": tot_headline, "mode": tot_mode, "bullets": tot_bullets[:3]},
        "moneyline": {"headline": ml_headline, "mode": ml_mode, "bullets": ml_bullets[:3]},
    }


def _build_ncaa_why_bullets(game):
    hc = str(game.get("home_team") or "HOME")
    ac = str(game.get("away_team") or "AWAY")
    h_lbl = _team_label(game.get("home_full_name"), hc, "NCAA")
    a_lbl = _team_label(game.get("away_full_name"), ac, "NCAA")
    ht = (game.get("team_telemetry") or {}).get("home") or {}
    at = (game.get("team_telemetry") or {}).get("away") or {}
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
    h_hav, a_hav = _f(ht.get("havoc_ratio")), _f(at.get("havoc_ratio"))
    h_stk = int(round(_f(ht.get("active_win_streak"), 0) or 0))
    a_stk = int(round(_f(at.get("active_win_streak"), 0) or 0))

    portal_blob = " ".join(portal_notes).lower()

    # --- 1. SPREAD ---
    sp_bullets = []
    sp_headline = f"Our read on {a_lbl} vs. {h_lbl}"
    sp_mode = "pick"
    if sp_prop:
        is_home = _prop_is_home(sp_prop, hc, ac)
        pick_lbl = h_lbl if is_home else a_lbl
        opp_lbl = a_lbl if is_home else h_lbl
        opp_code = ac if is_home else hc
        pick_tel = ht if is_home else at
        opp_tel = at if is_home else ht
        v_line = _f(sp_prop.get("base_line"), 0.0) or 0.0
        proj = _f(sp_prop.get("projected_mean_mu"), v_line) or v_line
        gap = abs(v_line - proj)
        tier = str(sp_prop.get("tier_badge") or "TOO_CLOSE").upper()
        conv_t = str(sp_prop.get("conv_tier") or "").upper()
        sign_mult = 1.0 if is_home else -1.0

        if conv_t in ("BOWL_DOG_GUARD", "NY6_CFP_GUARD"):
            sp_mode = "warn"
            sp_headline = f"Why we're sitting out {pick_lbl} {_signed(v_line, 1)}"
            g_txt = (
                "Major Playoff and NY6 spreads are razor-sharp and full of month-long prep surprises, so we keep them off the official SMASH card."
                if conv_t == "NY6_CFP_GUARD"
                else "Non-playoff bowl underdogs missing coaches, quarterbacks, or portal starters get blown out way too often — we're staying off this side."
            )
            sp_bullets.append({"tag": "Why we pumped the brakes", "text": g_txt, "tone": "red"})
        elif tier == "DIVERGENCE":
            sp_mode = "warn"
            sp_headline = f"Hold off on {pick_lbl} {_signed(v_line, 1)} for now"
            sp_bullets.append({
                "tag": "Check the roster first",
                "text": f"We make this {pick_lbl} {_signed(proj, 1)}, which is {gap:.1f} points off Vegas ({_signed(v_line, 1)}). That big of a gap usually means opt-out or QB news — double-check who's suiting up before betting.",
                "tone": "gold",
            })
        elif tier == "PASS":
            sp_mode = "pass"
            sp_headline = f"Why we're passing on {pick_lbl} {_signed(v_line, 1)}"
        elif tier == "SMASH":
            sp_headline = f"Why we like {pick_lbl} {_signed(v_line, 1)}"
        else:
            sp_headline = f"Slight lean to {pick_lbl} {_signed(v_line, 1)}"

        # Lead with Bowl Roster / Opt-Out news if it's a major driver (>= 2.0 pts shift)
        net_shift = _f(bov.get("optout_net_home_spread_shift"), 0.0) or 0.0
        big_portal = bool(portal_notes and abs(net_shift) >= 2.0)
        if big_portal:
            sp_bullets.append({
                "tag": "Big bowl roster swing",
                "text": _humanize_portal_note(portal_notes[0], hc, ac, h_lbl, a_lbl, net_shift=net_shift),
                "tone": "gold",
            })

        if h_op is not None and h_dp is not None and a_op is not None and a_dp is not None:
            p_op, p_dp = (h_op, h_dp) if is_home else (a_op, a_dp)
            o_op, o_dp = (a_op, a_dp) if is_home else (h_op, h_dp)
            p_rk = f" (#{int(h_rk)} in FBS)" if (is_home and h_rk) else (f" (#{int(a_rk)} in FBS)" if ((not is_home) and a_rk) else "")
            o_rk = f" (#{int(a_rk)})" if (is_home and a_rk) else (f" (#{int(h_rk)})" if ((not is_home) and h_rk) else "")
            if v_line > 0 and (p_op - p_dp) < (o_op - o_dp) and not big_portal:
                stk_txt = f"{_cap_first(opp_lbl)}{o_rk} had the stronger full-season profile ({o_op:.1f} scored / {o_dp:.1f} allowed), just not by {v_line:.1f} points — {pick_lbl}{p_rk} ({p_op:.1f} for / {p_dp:.1f} allowed) matches up closely enough to cover."
            else:
                stk_txt = f"Over the full season, {pick_lbl}{p_rk} averaged {p_op:.1f} points scored and {p_dp:.1f} allowed against their schedule, vs. {opp_lbl}{o_rk} at {o_op:.1f} for and {o_dp:.1f} allowed."
            sp_bullets.append({"tag": "How they stack up", "text": stk_txt, "tone": "emerald" if tier == "SMASH" else "cyan"})

        trench_pts = (_f(nb.get("trench_st_home_pts"), 0.0) or 0.0) * sign_mult
        qbh_pts = (_f(nb.get("qb_havoc_home_pts"), 0.0) or 0.0) * sign_mult
        to_pts = (_f(nb.get("m12_turnover_home_pts"), 0.0) or 0.0) * sign_mult
        p_stk = h_stk if is_home else a_stk
        o_stk = a_stk if is_home else h_stk
        qb_p = _fmt_qb_human(pick_tel)
        qb_o = _fmt_qb_human(opp_tel)
        opp_qb_out = bool(
            _f(opp_tel.get("qb_replacement_delta"), 0.0) <= -1.5
            or (opp_code.lower() in portal_blob and "qb1" in portal_blob)
        )

        if len(sp_bullets) < 3:
            if trench_pts >= 0.45:
                sp_bullets.append({
                    "tag": "Stronger in the trenches",
                    "text": f"{_cap_first(pick_lbl)} wins the physical battle at the line of scrimmage and on special teams — worth about +{trench_pts:.1f} points here.",
                    "tone": "emerald",
                })
            elif opp_qb_out and not big_portal:
                sp_bullets.append({
                    "tag": "Quarterback edge",
                    "text": f"{_cap_first(opp_lbl)} is down their starting quarterback, giving {pick_lbl} ({qb_p or 'their starter'}) a huge edge under center.",
                    "tone": "gold",
                })
            elif (qbh_pts >= 0.35 or (qb_p and qb_o)) and not opp_qb_out:
                hav_note = ""
                if h_hav is not None and a_hav is not None:
                    p_hav = h_hav if is_home else a_hav
                    o_hav = a_hav if is_home else h_hav
                    if p_hav > o_hav + 0.12:
                        hav_note = f", and {_possessive(pick_lbl)} defense creates more chaos in the backfield"
                sp_bullets.append({
                    "tag": "Quarterback matchup",
                    "text": f"Under center, {pick_lbl} rolls with {qb_p or 'their starter'} opposite {_possessive(opp_lbl)} {qb_o or 'starter'}{hav_note}.",
                    "tone": "cyan",
                })
            elif abs(to_pts) >= 0.35:
                verb = "protects the football better" if to_pts > 0 else "has been looser with the ball lately"
                sp_bullets.append({
                    "tag": "Taking care of the ball",
                    "text": f"{_cap_first(pick_lbl)} {verb} — roughly a {abs(to_pts):.1f}-point swing here.",
                    "tone": "cyan",
                })
            elif (p_stk - o_stk) >= 2:
                sp_bullets.append({
                    "tag": "Coming in hot",
                    "text": f"{_cap_first(pick_lbl)} arrives riding a {p_stk}-game win streak while {opp_lbl} hasn't built the same momentum.",
                    "tone": "cyan",
                })

        if len(sp_bullets) < 3:
            if portal_notes and not big_portal:
                sp_bullets.append({
                    "tag": "Bowl roster watch",
                    "text": _humanize_portal_note(portal_notes[0], hc, ac, h_lbl, a_lbl, net_shift=net_shift),
                    "tone": "gold",
                })
            elif is_neutral:
                v_str = f" at {venue}" if venue else ""
                sp_bullets.append({
                    "tag": "Neutral field",
                    "text": f"With this game on a neutral field{v_str}, neither side gets a true home-crowd boost.",
                    "tone": "neutral",
                })
            else:
                wb = _format_football_weather_bullet(game, env, wx_drag, is_total=False)
                if wb:
                    sp_bullets.append(wb)

    # --- 2. TOTAL ---
    tot_bullets = []
    tot_headline = f"Our read on the {a_lbl}–{h_lbl} total"
    tot_mode = "pick"
    if tot_prop:
        v_tot = _f(tot_prop.get("base_line"), 51.5) or 51.5
        f_tot = _f(tot_prop.get("projected_mean_mu"), v_tot) or v_tot
        is_u = f_tot < v_tot
        dir_word = "Under" if is_u else "Over"
        gap = abs(f_tot - v_tot)
        t_tier = str(tot_prop.get("tier_badge") or "TOO_CLOSE").upper()

        if t_tier == "DIVERGENCE":
            tot_mode = "warn"
            tot_headline = f"Hold off on the {dir_word} {v_tot:.1f} for now"
            tot_bullets.append({
                "tag": "Check news & weather",
                "text": f"We have this closer to {f_tot:.1f} — {gap:.1f} points off Vegas ({v_tot:.1f}). Check opt-outs and kickoff weather before playing it.",
                "tone": "gold",
            })
        elif t_tier == "SMASH":
            tot_headline = f"Why we like the {dir_word} {v_tot:.1f}"
        else:
            tot_headline = f"Slight lean to the {dir_word} {v_tot:.1f}"

        if h_op is not None and h_dp is not None and a_op is not None and a_dp is not None:
            pace_bit = ""
            if h_pace is not None and a_pace is not None:
                avg_p = (h_pace + a_pace) / 2.0
                feel = "slow, methodical" if avg_p <= 64.5 else ("fast-paced" if avg_p >= 73.0 else "balanced")
                pace_bit = f" at a {feel} pace (~{avg_p:.0f} plays/gm)"
            tot_bullets.append({
                "tag": "How this game scores",
                "text": f"We project around {f_tot:.1f} total points vs. the posted {v_tot:.1f}. {a_lbl} averages {a_op:.1f} pts ({a_dp:.1f} allowed) and {h_lbl} averages {h_op:.1f} ({h_dp:.1f} allowed){pace_bit}.",
                "tone": "emerald" if t_tier == "SMASH" else "cyan",
            })

        if hc in ("ARMY", "NAVY", "AFA") or ac in ("ARMY", "NAVY", "AFA"):
            both = hc in ("ARMY", "NAVY", "AFA") and ac in ("ARMY", "NAVY", "AFA")
            tot_bullets.append({
                "tag": "Clock-chewing offense",
                "text": "Both teams run service-academy ground attacks that eat massive chunks of clock and shrink the game." if both else "A service-academy triple-option offense bleeds the clock, leaving far fewer possessions for both sides.",
                "tone": "gold",
            })
        else:
            wb = _format_football_weather_bullet(game, env, wx_drag, is_total=True)
            if wb:
                tot_bullets.append(wb)

        opt_tot = _f(bov.get("optout_tot_drag"), 0.0) or 0.0
        if abs(opt_tot) >= 0.3 and len(tot_bullets) < 3:
            tot_bullets.append({
                "tag": "Missing playmakers",
                "text": f"Confirmed bowl opt-outs and portal exits take roughly {abs(opt_tot):.1f} points out of the offenses here.",
                "tone": "gold",
            })

    # --- 3. MONEYLINE ---
    ml_bullets = []
    ml_headline = f"Who wins outright: {a_lbl} vs. {h_lbl}"
    ml_mode = "pick"
    if ml_prop:
        is_home_ml = _prop_is_home(ml_prop, hc, ac)
        ml_lbl = h_lbl if is_home_ml else a_lbl
        ml_odds = int(round(_f(ml_prop.get("base_odds_over"), -110) or -110))
        ml_prob = (_f(ml_prop.get("model_win_prob"), 0.50) or 0.50) * 100.0
        imp = (abs(ml_odds) / (abs(ml_odds) + 100.0) * 100.0) if ml_odds < 0 else (100.0 / (ml_odds + 100.0) * 100.0)
        fair_m = _f(ml_prop.get("projected_mean_mu"), 0.0) or 0.0

        if ml_prop.get("is_upset_pick"):
            ml_headline = f"Why we like {ml_lbl} to pull the upset ({ml_odds:+d})"
        elif ml_prop.get("is_fav_anchor"):
            ml_headline = f"Why {ml_lbl} ({ml_odds:+d}) is a solid parlay anchor"
        else:
            ml_headline = f"Who we think wins outright: {ml_lbl} ({ml_odds:+d})"

        edge_txt = "giving you a real edge on the price" if (ml_prob > imp + 2.5) else "right in line with the sportsbook price"
        ml_bullets.append({
            "tag": "The price vs. our odds",
            "text": f"We give {ml_lbl} about a {ml_prob:.0f}% chance to win straight up (by roughly {abs(fair_m):.1f} pts) vs. the {imp:.0f}% break-even at {ml_odds:+d} — {edge_txt}.",
            "tone": "emerald" if (ml_prob > imp + 2.5) else "cyan",
        })
        if sp_bullets:
            ml_bullets.append(sp_bullets[0])
        if portal_notes and len(ml_bullets) < 3 and not any("roster" in b["tag"].lower() for b in ml_bullets):
            ml_bullets.append({
                "tag": "Bowl roster watch",
                "text": _humanize_portal_note(portal_notes[0], hc, ac, h_lbl, a_lbl),
                "tone": "gold",
            })

    return {
        "spread": {"headline": sp_headline, "mode": sp_mode, "bullets": sp_bullets[:3]},
        "total": {"headline": tot_headline, "mode": tot_mode, "bullets": tot_bullets[:3]},
        "moneyline": {"headline": ml_headline, "mode": ml_mode, "bullets": ml_bullets[:3]},
    }


def build_football_why_bullets(game):
    """Builds zero-weight plain-English WHY bullets for a single NFL or NCAA game dict."""
    if not isinstance(game, dict):
        return {}
    lg = str(game.get("league") or "NFL").upper()
    if lg == "NCAA":
        return _build_ncaa_why_bullets(game)
    return _build_nfl_why_bullets(game)


def build_hoops_why_bullets(game):
    """Builds zero-weight plain-English WHY bullets for a single Men's CBB (NCAAB) game dict."""
    if not isinstance(game, dict):
        return {}
    hc = str(game.get("home_team") or "HOME")
    ac = str(game.get("away_team") or "AWAY")
    h_lbl = _team_label(game.get("home_full_name"), hc, "NCAAB")
    a_lbl = _team_label(game.get("away_full_name"), ac, "NCAAB")
    ht = (game.get("team_telemetry") or {}).get("home") or {}
    at = (game.get("team_telemetry") or {}).get("away") or {}
    env = game.get("environmental_payload") or {}
    circ = game.get("circadian_payload") or {}
    vm = game.get("v250_model") or {}

    pick_home = bool(vm.get("pick_home", True))
    pick_lbl = h_lbl if pick_home else a_lbl
    opp_lbl = a_lbl if pick_home else h_lbl
    p_tel = ht if pick_home else at
    o_tel = at if pick_home else ht

    v_line = _f(vm.get("pick_line"), 0.0) or 0.0
    p_fair = _f(vm.get("pick_fair"), v_line) or v_line
    sp_gap = abs(v_line - p_fair)
    sp_tier = str(vm.get("sp_tier") or "TOO_CLOSE").upper()
    unrated = bool(game.get("unrated_team_alert"))

    p_adjo, p_adjd, p_net = _f(p_tel.get("adj_o")), _f(p_tel.get("adj_d")), _f(p_tel.get("net_rtg"))
    o_adjo, o_adjd, o_net = _f(o_tel.get("adj_o")), _f(o_tel.get("adj_d")), _f(o_tel.get("net_rtg"))
    p_rk, o_rk = p_tel.get("power_rank"), o_tel.get("power_rank")
    p_cft, o_cft = _f(p_tel.get("clutch_ft_pct"), _f(p_tel.get("ft_pct"))), _f(o_tel.get("clutch_ft_pct"), _f(o_tel.get("ft_pct")))
    p_oreb, o_oreb = _f(p_tel.get("oreb_pct")), _f(o_tel.get("oreb_pct"))
    p_stk = int(round(_f(p_tel.get("active_win_streak"), 0) or 0))
    o_stk = int(round(_f(o_tel.get("active_win_streak"), 0) or 0))
    elev_ft = int(round((_f(env.get("elevation_m"), 180.0) or 180.0) * 3.28084))
    sight = str(env.get("sightline_type") or game.get("sightline_type") or "campus").lower()

    # --- 1. SPREAD ---
    sp_bullets = []
    sp_mode = "pick"
    if unrated:
        sp_mode = "warn"
        sp_headline = f"Sitting out {a_lbl} at {h_lbl}"
        sp_bullets.append({
            "tag": "Not enough tape yet",
            "text": "One of these teams doesn't have enough Division I games on the books yet for a trustworthy number, so we're passing across the board.",
            "tone": "red",
        })
    elif vm.get("hot_streak_veto"):
        sp_mode = "warn"
        sp_headline = f"Why we're not chasing {pick_lbl} {_signed(v_line, 1)}"
        sp_bullets.append({
            "tag": "Overpriced hot streak",
            "text": f"{_cap_first(pick_lbl)} is a favorite riding a {p_stk}-game win streak, and sportsbooks love taxing hot favorites that the public piles onto.",
            "tone": "red",
        })
    elif vm.get("reverse_steam_veto"):
        sp_mode = "warn"
        sp_headline = f"Hold off on {pick_lbl} {_signed(v_line, 1)}"
        sp_bullets.append({
            "tag": "Sharp money went the other way",
            "text": "The line moved at least 2 points against this side with no injury reported yet — we step aside in case a starter is sitting.",
            "tone": "gold",
        })
    elif sp_tier == "DIVERGENCE":
        sp_mode = "warn"
        sp_headline = f"Hold off on {pick_lbl} {_signed(v_line, 1)} for now"
        sp_bullets.append({
            "tag": "Check the lineup first",
            "text": f"Our fair line has {pick_lbl} at {_signed(p_fair, 1)}, which is {sp_gap:.1f} points off Vegas ({_signed(v_line, 1)}). Check late injury news before touching it.",
            "tone": "gold",
        })
    elif sp_tier == "SMASH":
        sp_headline = f"Why we like {pick_lbl} {_signed(v_line, 1)}"
    else:
        sp_headline = f"Slight lean to {pick_lbl} {_signed(v_line, 1)}"

    if p_adjo is not None and p_adjd is not None and o_adjo is not None and o_adjd is not None:
        pr_s = f" (#{int(p_rk)} nationally)" if p_rk else ""
        or_s = f" (#{int(o_rk)})" if o_rk else ""
        if v_line > 0 and (p_net or 0.0) < (o_net or 0.0):
            stk_txt = f"{_cap_first(opp_lbl)}{or_s} is the stronger team on paper, just not by {v_line:.1f} points — {pick_lbl}{pr_s} plays well enough on both ends ({_signed(p_net, 1)} vs. {_signed(o_net, 1)} per 100 trips) to stay inside this number."
        else:
            stk_txt = f"{_cap_first(pick_lbl)}{pr_s} has been the better two-way team — outscoring opponents by {_signed(p_net, 1)} per 100 trips ({p_adjo:.0f} offense / {p_adjd:.0f} defense) vs. {opp_lbl}{or_s} at {_signed(o_net, 1)}."
        sp_bullets.append({"tag": "How they stack up", "text": stk_txt, "tone": "emerald" if sp_tier == "SMASH" else "cyan"})

    pz_aligned = (_f(vm.get("pz_edge_home"), 0.0) or 0.0) * (1.0 if pick_home else -1.0)
    if o_stk >= 3 and p_cft is not None and o_cft is not None and (p_cft - o_cft) >= 2.5:
        sp_bullets.append({
            "tag": "Cooling off a hot streak",
            "text": f"The market is overpaying for {_possessive(opp_lbl)} {o_stk}-game win streak, and if this gets close late, {pick_lbl} shoots {p_cft:.0f}% at the free-throw line vs. {o_cft:.0f}%.",
            "tone": "emerald",
        })
    elif pz_aligned >= 0.30:
        o_st = str(o_tel.get("def_style") or "BALANCED").lower()
        style_txt = "full-court pressure" if "press" in o_st else ("zone defense" if "zone" in o_st else "defensive scheme")
        sp_bullets.append({
            "tag": "Style mismatch",
            "text": f"{_cap_first(pick_lbl)} matches up really well against {_possessive(opp_lbl)} {style_txt}, which should lead to cleaner shots and fewer turnovers.",
            "tone": "cyan",
        })
    elif p_oreb is not None and o_oreb is not None and abs(p_oreb - o_oreb) >= 3.0:
        if p_oreb > o_oreb:
            g_txt = f"{_cap_first(pick_lbl)} crashes the offensive glass hard ({p_oreb:.0f}% vs. {opp_lbl} at {o_oreb:.0f}%), creating extra second-chance points."
        else:
            g_txt = f"Watch the glass — {opp_lbl} grabs {o_oreb:.0f}% of offensive rebounds vs. {pick_lbl} at {p_oreb:.0f}%, so boxing out will matter."
        sp_bullets.append({"tag": "Second-chance points", "text": g_txt, "tone": "cyan" if p_oreb > o_oreb else "neutral"})
    elif p_cft is not None and o_cft is not None:
        sp_bullets.append({
            "tag": "Free throws down the stretch",
            "text": f"In a tight finish, {pick_lbl} hits {p_cft:.0f}% at the stripe compared to {o_cft:.0f}% for {opp_lbl}.",
            "tone": "neutral",
        })

    spot_bits = []
    if abs(_f(at.get("star_injury_delta"), 0.0) or 0.0) >= 0.25:
        spot_bits.append(f"{a_lbl} injury note ({at.get('star_injury_note') or _signed(at.get('star_injury_delta'), 1) + ' pts'})")
    if abs(_f(ht.get("star_injury_delta"), 0.0) or 0.0) >= 0.25:
        spot_bits.append(f"{h_lbl} injury note ({ht.get('star_injury_note') or _signed(ht.get('star_injury_delta'), 1) + ' pts'})")
    if circ.get("away_is_b2b") or circ.get("home_is_b2b"):
        b_lbl = a_lbl if circ.get("away_is_b2b") else h_lbl
        spot_bits.append(f"{b_lbl} is playing on zero days' rest (back-to-back)")
    if elev_ft >= 4500:
        spot_bits.append(f"playing up at {elev_ft:,} ft elevation")
    if game.get("neutral_site"):
        spot_bits.append("neutral floor (no true home crowd)")
    if spot_bits and len(sp_bullets) < 3:
        sp_bullets.append({"tag": "Spot to know", "text": _cap_first("; ".join(spot_bits[:2])) + ".", "tone": "gold"})

    # --- 2. TOTAL ---
    v_tot = _f(vm.get("vegas_tot"), 144.5) or 144.5
    f_tot = _f(vm.get("fair_tot"), v_tot) or v_tot
    is_u = f_tot < v_tot
    dir_word = "Under" if is_u else "Over"
    t_gap = abs(f_tot - v_tot)
    t_tier = str(vm.get("tot_tier") or "TOO_CLOSE").upper()
    tot_mode = "warn" if (t_tier == "DIVERGENCE" or unrated) else "pick"
    if tot_mode == "warn":
        tot_headline = f"Hold off on the {dir_word} {v_tot:.1f} for now"
    elif t_tier == "SMASH":
        tot_headline = f"Why we like the {dir_word} {v_tot:.1f}"
    else:
        tot_headline = f"Slight lean to the {dir_word} {v_tot:.1f}"

    tot_bullets = []
    proj_poss = _f(vm.get("proj_poss"), 68.0) or 68.0
    h_pace = _f(ht.get("pace_poss"), 68.0) or 68.0
    a_pace = _f(at.get("pace_poss"), 68.0) or 68.0
    tempo_feel = "deliberate, half-court" if proj_poss <= 66.0 else ("fast, up-and-down" if proj_poss >= 71.5 else "moderate")
    tot_bullets.append({
        "tag": "Pace of play",
        "text": f"We see this finishing closer to {f_tot:.1f} than the {v_tot:.1f} on the board ({t_gap:.1f} pts {'lower' if is_u else 'higher'}). Expect a {tempo_feel} game (~{proj_poss:.0f} possessions, with {a_lbl} at {a_pace:.0f} and {h_lbl} at {h_pace:.0f}).",
        "tone": "emerald" if t_tier == "SMASH" else "cyan",
    })

    h_ftr, a_ftr = _f(ht.get("ftr")), _f(at.get("ftr"))
    if h_ftr is not None and a_ftr is not None:
        avg_ftr = (h_ftr + a_ftr) / 2.0
        whistle = "don't get to the foul line much" if avg_ftr <= 31.0 else ("live at the free-throw line" if avg_ftr >= 36.5 else "draw an average number of fouls")
        tot_bullets.append({
            "tag": "Whistles & defense",
            "text": f"These teams {whistle} ({avg_ftr:.0f}% free-throw rate), while allowing {_f(at.get('adj_d'), 104.0):.0f} ({a_lbl}) and {_f(ht.get('adj_d'), 104.0):.0f} ({h_lbl}) per 100 trips.",
            "tone": "neutral",
        })

    if "dome" in sight or "nfl" in sight or "ballroom" in sight:
        tot_bullets.append({
            "tag": "Tough gym to shoot in",
            "text": "Playing in a huge stadium or ballroom backdrop throws off shooters' depth perception — three-point percentages usually dip here, helping the Under.",
            "tone": "gold",
        })
    elif elev_ft >= 4500:
        tot_bullets.append({
            "tag": "Heavy legs at altitude",
            "text": f"Playing up at {elev_ft:,} ft wears down legs in the second half, and tired jumpers tend to come up short.",
            "tone": "gold",
        })
    elif circ.get("away_is_b2b") or circ.get("home_is_b2b"):
        tot_bullets.append({
            "tag": "Tired legs",
            "text": "Playing on a back-to-back turnaround usually slows transition offense and flattens outside shooting.",
            "tone": "cyan",
        })

    # --- 3. MONEYLINE ---
    fair_home_sp = _f(vm.get("fair_home_sp"), 0.0) or 0.0
    ml_lbl = h_lbl if fair_home_sp <= 0.0 else a_lbl
    ml_code = hc if fair_home_sp <= 0.0 else ac
    ml_props = [p for p in (game.get("props_board") or []) if p.get("market_type") == "moneyline"]
    ml_p = next((p for p in ml_props if str(p.get("team") or "").upper() == ml_code), None)
    ml_odds = int(round(_f(ml_p.get("base_odds_over"), -110) or -110)) if ml_p else None
    ml_headline = f"Who we think wins outright: {ml_lbl}{f' ({ml_odds:+d})' if ml_odds is not None else ''}"
    ml_bullets = []
    if ml_odds is not None:
        imp = (abs(ml_odds) / (abs(ml_odds) + 100.0) * 100.0) if ml_odds < 0 else (100.0 / (ml_odds + 100.0) * 100.0)
        ml_bullets.append({
            "tag": "Straight-up call",
            "text": f"We have {ml_lbl} winning this outright by roughly {abs(fair_home_sp):.1f} points, while the books have them priced at {ml_odds:+d} ({imp:.0f}% break-even).",
            "tone": "gold" if ml_odds > 0 else "cyan",
        })
    else:
        ml_bullets.append({
            "tag": "Straight-up call",
            "text": f"We project {ml_lbl} to win this game outright by roughly {abs(fair_home_sp):.1f} points.",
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
    """Attaches game['why_bullets'] in place to every NFL/NCAA game dict (fail-safe)."""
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
    """Attaches game['why_bullets'] in place to every Men's CBB game dict (fail-safe)."""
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
