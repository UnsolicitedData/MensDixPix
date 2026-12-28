/**
 * DIXPIX DAVINCI GAME-SCRIPT & CORRELATED PROP ENGINE (v1.2 — 4-STAGE FIB5 AUTO-TUNED · 100% ISOLATED FROM TIP & BALLS DEEP)
 * =================================================================================================
 * Strictly pure, stateless computation module invoked ONLY when AppState.activeMode === "davinci".
 * Zero mutations to AppState.flagshipFivePack, AppState.porkysFivePack, HoopsState packs, or Ledger.
 *
 * Capabilities:
 *  - Dual-Baseline Side-by-Side Comparison: Generates complete Game Script, Realistic Final Score,
 *    and Top Correlated Player Props for BOTH the DixPix Fair Line AND the Vegas Posted Line.
 *  - Live Custom Slider Script: Regenerates final score, narrative, and correlated prop bets at 60fps
 *    whenever the user drags Margin (±30 pts) or Total (±20 pts) off either anchor.
 *  - Up-to-Date Active Roster Enforcement: Consumes live numeric `davinci_players` (already filtered
 *    for OUT/IR/PORTAL + CLEARED overrides & vacated-share redistribution), with automatic day-1
 *    parsing fallback from `forensic_lineup` so every game works immediately on existing JSON feeds.
 *  - Phase 2 Live Book Prop Hook: Automatically prefers real DraftKings/FanDuel lines inside
 *    `player.book_props` when `--props` / `DIXPIX_PULL_PLAYER_PROPS=1` is flipped on; falls back
 *    seamlessly to $0 live-stat baseline prop lines otherwise.
 */
(function (root) {
    "use strict";

    function clamp(v, lo, hi) {
        return Math.max(lo, Math.min(hi, Number(v || 0)));
    }

    function roundHalf(v, minVal = 0.5) {
        const n = Math.max(minVal, Number(v || 0));
        return Math.max(minVal, Math.floor(n) + 0.5);
    }

    function fmtSigned(v, dec = 1) {
        const n = Number(v || 0);
        const s = n.toFixed(dec);
        return n > 0 ? `+${s}` : s;
    }

    function normKey(s) {
        return String(s || "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
    }

    // Standard normal CDF approximation (Abramowitz & Stegun) for Gamma/Poisson fallback
    function normCdf(z) {
        const x = clamp(z, -6, 6);
        const t = 1.0 / (1.0 + 0.2316419 * Math.abs(x));
        const d = 0.3989422804 * Math.exp(-0.5 * x * x);
        const p = d * t * (0.31938153 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429))));
        return x >= 0 ? (1.0 - p) : p;
    }

    function gammaOverProb(mu, sigma2, line) {
        if (typeof root.calcGammaSurvivalProb === "function") {
            const res = root.calcGammaSurvivalProb(Math.max(0.5, mu), Math.max(1.0, sigma2), Math.max(0.5, line));
            if (res && isFinite(res.trueOverProb)) return clamp(res.trueOverProb, 0.04, 0.96);
        }
        const sd = Math.sqrt(Math.max(1.0, sigma2));
        return clamp(1.0 - normCdf((line - mu) / sd), 0.04, 0.96);
    }

    function poissonAtLeast(lambda, kMin) {
        const lam = Math.max(0.05, Number(lambda || 0.05));
        const k = Math.max(1, Math.ceil(Number(kMin || 1)));
        if (k === 1) return clamp(1.0 - Math.exp(-lam), 0.04, 0.96);
        let cdf = 0.0;
        let term = Math.exp(-lam);
        for (let i = 0; i < k; i++) {
            cdf += term;
            term *= lam / (i + 1);
        }
        return clamp(1.0 - cdf, 0.04, 0.96);
    }

    function probToFairOdds(prob) {
        const p = clamp(prob, 0.05, 0.95);
        if (p >= 0.5) return Math.round(-100 * p / (1.0 - p));
        return Math.round(100 * (1.0 - p) / p);
    }

    // =========================================================================
    // 1. REALISTIC FINAL SCORE SNAPPERS (FOOTBALL & MEN'S CBB)
    // =========================================================================
    const LEGAL_FB_SCORES = [0, 3, 6, 7, 9, 10, 12, 13, 14, 16, 17, 19, 20, 21, 23, 24, 26, 27, 28, 30, 31, 33, 34, 35, 37, 38, 40, 41, 42, 44, 45, 48, 49, 51, 52, 55, 56, 59, 62, 63];
    const COMMON_FB_SCORES = new Set([3, 7, 10, 13, 14, 17, 20, 21, 23, 24, 27, 28, 30, 31, 34, 35, 38, 41, 42, 45, 48, 52]);

    function snapFootballFinalScore(homeSpread, total) {
        const sp = clamp(homeSpread, -42, 42);
        const tot = clamp(total, 17, 96);
        const rawH = Math.max(3.0, (tot - sp) / 2.0);
        const rawA = Math.max(3.0, (tot + sp) / 2.0);
        const targetMarginH = -sp; // positive = home wins

        let bestH = Math.max(3, Math.round(rawH));
        let bestA = Math.max(3, Math.round(rawA));
        let bestLoss = Infinity;

        for (let i = 0; i < LEGAL_FB_SCORES.length; i++) {
            const h = LEGAL_FB_SCORES[i];
            if (Math.abs(h - rawH) > 7.5) continue;
            for (let j = 0; j < LEGAL_FB_SCORES.length; j++) {
                const a = LEGAL_FB_SCORES[j];
                if (Math.abs(a - rawA) > 7.5) continue;
                // Avoid ties unless spread is practically pick'em and still prefer decisive winner
                const tiePen = (h === a) ? 1.8 : 0.0;
                const marginErr = Math.abs((h - a) - targetMarginH);
                const totErr = Math.abs((h + a) - tot);
                const rarePen = (COMMON_FB_SCORES.has(h) ? 0 : 0.35) + (COMMON_FB_SCORES.has(a) ? 0 : 0.35);
                const loss = (marginErr * 1.45) + (totErr * 0.90) + tiePen + rarePen;
                if (loss < bestLoss) {
                    bestLoss = loss;
                    bestH = h;
                    bestA = a;
                }
            }
        }
        return {
            homePts: bestH,
            awayPts: bestA,
            rawHomePts: Number(rawH.toFixed(1)),
            rawAwayPts: Number(rawA.toFixed(1)),
            snappedTotal: bestH + bestA,
            snappedMarginHome: bestH - bestA
        };
    }

    function snapHoopsFinalScore(homeSpread, total) {
        const sp = clamp(homeSpread, -40, 40);
        const tot = clamp(total, 96, 210);
        const rawH = Math.max(42.0, (tot - sp) / 2.0);
        const rawA = Math.max(42.0, (tot + sp) / 2.0);
        let h = Math.round(rawH);
        let a = Math.round(rawA);
        if (h === a) {
            if (sp <= 0) h += 1;
            else a += 1;
        }
        return {
            homePts: h,
            awayPts: a,
            rawHomePts: Number(rawH.toFixed(1)),
            rawAwayPts: Number(rawA.toFixed(1)),
            snappedTotal: h + a,
            snappedMarginHome: h - a
        };
    }

    // =========================================================================
    // 2. ACTIVE PLAYER EXTRACTION (WITH DAY-1 FORENSIC_LINEUP FALLBACK)
    // =========================================================================
    function buildOutNameSet(tel) {
        const out = new Set();
        const arr = (tel && Array.isArray(tel.injuries_summary)) ? tel.injuries_summary : [];
        arr.forEach(s => {
            const str = String(s || "");
            if (/\b(OUT|IR|INJURED RESERVE|SUSPENDED|OPT-OUT|PORTAL)\b/i.test(str)) {
                const nm = normKey(str.replace(/\s*\([^)]*\)\s*$/, ""));
                if (nm) out.add(nm);
            }
        });
        return out;
    }

    function extractFootballTeamPlayers(teamCode, tel, isNcaa) {
        const t = tel || {};
        const outSet = buildOutNameSet(t);
        const fl = (t.forensic_lineup && Array.isArray(t.forensic_lineup.off)) ? t.forensic_lineup.off : [];
        const offPpg = Number(t.adj_off_ppg || (isNcaa ? 27.0 : 22.5));
        const qb100 = Number(t.qb_100 || 55.0);
        const qbSlotFl = fl.find(x => x && String(x.pos || "").toUpperCase().startsWith("QB"));
        const activeQbName = (t.qb_starter && t.qb_starter !== "Unknown")
            ? String(t.qb_starter).trim()
            : ((qbSlotFl && qbSlotFl.name) ? String(qbSlotFl.name).trim() : "");

        if (Array.isArray(t.davinci_players) && t.davinci_players.length > 0) {
            // Day-1 1:1 Roster Parity Guard: keep DaVinci locked to Balls Deep's active QB1 & OUT wire
            // even on cached data.json snapshots before the next backend scrape runs!
            const synced = [];
            let hasQb = false;
            t.davinci_players.forEach(rawP => {
                if (!rawP || !rawP.name) return;
                const p = Object.assign({}, rawP);
                const role = String(p.role || "").toUpperCase();
                const pKey = normKey(p.name);
                if (role === "QB") {
                    hasQb = true;
                    const aqKey = normKey(activeQbName);
                    if (aqKey && aqKey !== pKey && !outSet.has(aqKey)) {
                        p.name = activeQbName;
                        const curPy = Number(p.pass_yds_pg || 0);
                        const curGp = Number(p.gp || 0);
                        // If cached QB was a low-sample spot-start backup (e.g., Quinn Ewers 80.5 ypg),
                        // replace with realistic starter passing volume derived from team offense & rating!
                        if (curPy < 160.0 || curGp <= 2) {
                            const effQ100 = (curPy < 130.0 && qb100 < 40.0) ? Math.max(55.0, qb100) : qb100;
                            const estPassYds = clamp(185 + (effQ100 - 40) * 1.35 + (offPpg - 21.5) * 3.4, 195, 295);
                            p.pass_yds_pg = Number(estPassYds.toFixed(1));
                            p.pass_att_pg = isNcaa ? 31.5 : 33.0;
                            p.comp_pg = isNcaa ? 20.0 : 21.2;
                            p.pass_td_pg = Number(clamp(offPpg * 0.068, 1.0, 2.6).toFixed(2));
                            p.var_yds = Math.round(Math.pow(estPassYds * 0.30, 2));
                            p.l3_yds = Number(estPassYds.toFixed(1));
                            p.fib5_yds = Number(estPassYds.toFixed(1));
                            p.fib5_form_ratio = 1.0;
                            p.l5_yds = [];
                            p.book_props = {};
                        }
                        p.qb_synced_from_active = true;
                    } else if (outSet.has(pKey)) {
                        return;
                    }
                    synced.push(p);
                    return;
                }
                if (outSet.has(pKey)) return;
                synced.push(p);
            });
            if (!hasQb && activeQbName && !outSet.has(normKey(activeQbName))) {
                const estPassYds = clamp(185 + (qb100 - 40) * 1.35 + (offPpg - 21.5) * 3.4, 185, 305);
                synced.unshift({
                    pos: "QB1", role: "QB", name: activeQbName, gp: 8,
                    pass_yds_pg: Number(estPassYds.toFixed(1)),
                    pass_att_pg: isNcaa ? 31.5 : 33.0,
                    comp_pg: isNcaa ? 20.0 : 21.2,
                    pass_td_pg: Number(clamp(offPpg * 0.068, 1.0, 2.6).toFixed(2)),
                    int_pg: 0.72, car_pg: isNcaa ? 5.5 : 3.8,
                    rush_yds_pg: isNcaa ? 22.0 : 17.0, td_pg: isNcaa ? 0.25 : 0.16,
                    var_yds: Math.round(Math.pow(estPassYds * 0.30, 2)),
                    l3_yds: Number(estPassYds.toFixed(1)), fib5_yds: Number(estPassYds.toFixed(1)),
                    fib5_form_ratio: 1.0, l5_yds: [], share: 1.0, book_props: {}
                });
            }
            if (synced.length > 0) return synced;
        }

        // Day-1 seamless fallback from forensic_lineup + team telemetry (so DaVinci works immediately before next scrape)
        const qbName = activeQbName;
        const players = [];
        const seen = new Set();

        const pushUnique = (obj) => {
            const k = normKey(obj.name);
            if (!k || seen.has(k) || outSet.has(k)) return;
            seen.add(k);
            players.push(obj);
        };

        // Active QB1
        const qbSlot = fl.find(x => x && String(x.pos || "").toUpperCase().startsWith("QB"));
        const resolvedQb = qbName || (qbSlot && qbSlot.name) || `${teamCode} QB1`;
        const basePassYds = clamp(180 + (qb100 - 40) * 1.45 + (offPpg - 22) * 3.2, 165, 315);
        pushUnique({
            pos: "QB1", role: "QB", name: resolvedQb, gp: 8,
            pass_yds_pg: Number(basePassYds.toFixed(1)),
            pass_att_pg: isNcaa ? 31.5 : 33.5,
            comp_pg: isNcaa ? 20.0 : 21.5,
            pass_td_pg: Number(clamp(offPpg * 0.068, 0.9, 2.8).toFixed(2)),
            int_pg: 0.72,
            car_pg: isNcaa ? 5.5 : 3.8,
            rush_yds_pg: isNcaa ? 22.0 : 17.0,
            td_pg: isNcaa ? 0.25 : 0.16,
            var_yds: Math.round(Math.pow(basePassYds * 0.30, 2)),
            l3_yds: Number(basePassYds.toFixed(1)),
            share: 1.0,
            book_props: {}
        });

        let rbIdx = 0, wrIdx = 0, teIdx = 0;
        fl.forEach(item => {
            if (!item || !item.name) return;
            const posU = String(item.pos || "").toUpperCase();
            if (posU.startsWith("QB")) return;
            const mYpg = String(item.meta || "").match(/(\d+(?:\.\d+)?)\s*ypg/i);
            const ypg = mYpg ? parseFloat(mYpg[1]) : 0;

            if (posU.startsWith("RB") && rbIdx < 2) {
                rbIdx += 1;
                const ry = ypg > 0 ? ypg * 0.80 : (rbIdx === 1 ? 66.0 : 28.0);
                const recY = ypg > 0 ? ypg * 0.20 : (rbIdx === 1 ? 18.0 : 12.0);
                const car = Math.max(4.5, ry / 4.4);
                pushUnique({
                    pos: `RB${rbIdx}`, role: "RB", name: item.name, gp: 8,
                    car_pg: Number(car.toFixed(1)),
                    rush_yds_pg: Number(ry.toFixed(1)),
                    tgts_pg: Number((recY / 6.8).toFixed(1)),
                    rec_pg: Number((recY / 8.5).toFixed(1)),
                    rec_yds_pg: Number(recY.toFixed(1)),
                    td_pg: Number(clamp((ry + recY) / 115.0, 0.18, 1.15).toFixed(2)),
                    carry_share: rbIdx === 1 ? 0.56 : 0.26,
                    target_share: rbIdx === 1 ? 0.11 : 0.06,
                    var_yds: Math.round(Math.max(240, Math.pow(ry * 0.42, 2))),
                    l3_yds: Number(ry.toFixed(1)),
                    book_props: {}
                });
            } else if (posU.startsWith("TE") && teIdx < 1) {
                teIdx += 1;
                const recY = ypg > 0 ? ypg : 42.0;
                const rec = Math.max(2.0, recY / 10.6);
                pushUnique({
                    pos: "TE1", role: "TE", name: item.name, gp: 8,
                    car_pg: 0, rush_yds_pg: 0,
                    tgts_pg: Number((rec * 1.38).toFixed(1)),
                    rec_pg: Number(rec.toFixed(1)),
                    rec_yds_pg: Number(recY.toFixed(1)),
                    td_pg: Number(clamp(recY / 118.0, 0.18, 0.75).toFixed(2)),
                    carry_share: 0, target_share: 0.17,
                    var_yds: Math.round(Math.max(220, Math.pow(recY * 0.44, 2))),
                    l3_yds: Number(recY.toFixed(1)),
                    book_props: {}
                });
            } else if (posU.startsWith("WR") && wrIdx < 3) {
                wrIdx += 1;
                const recY = ypg > 0 ? ypg : (wrIdx === 1 ? 72.0 : (wrIdx === 2 ? 48.0 : 32.0));
                const rec = Math.max(2.0, recY / 12.8);
                pushUnique({
                    pos: `WR${wrIdx}`, role: "WR", name: item.name, gp: 8,
                    car_pg: 0, rush_yds_pg: 0,
                    tgts_pg: Number((rec * 1.50).toFixed(1)),
                    rec_pg: Number(rec.toFixed(1)),
                    rec_yds_pg: Number(recY.toFixed(1)),
                    td_pg: Number(clamp(recY / 132.0, 0.18, 0.85).toFixed(2)),
                    carry_share: 0, target_share: wrIdx === 1 ? 0.25 : (wrIdx === 2 ? 0.17 : 0.11),
                    var_yds: Math.round(Math.max(260, Math.pow(recY * 0.46, 2))),
                    l3_yds: Number(recY.toFixed(1)),
                    book_props: {}
                });
            }
        });

        // Guarantee at least RB1 & WR1 placeholders if roster box was completely sparse
        if (rbIdx === 0) {
            pushUnique({ pos: "RB1", role: "RB", name: `${teamCode} Lead RB`, gp: 0, car_pg: 14.5, rush_yds_pg: 64.0, tgts_pg: 3.0, rec_pg: 2.3, rec_yds_pg: 18.0, td_pg: 0.55, carry_share: 0.55, target_share: 0.10, var_yds: 680, l3_yds: 64.0, book_props: {} });
        }
        if (wrIdx === 0) {
            pushUnique({ pos: "WR1", role: "WR", name: `${teamCode} WR1`, gp: 0, car_pg: 0, rush_yds_pg: 0, tgts_pg: 7.5, rec_pg: 5.0, rec_yds_pg: 68.0, td_pg: 0.48, carry_share: 0, target_share: 0.24, var_yds: 820, l3_yds: 68.0, book_props: {} });
        }
        return players;
    }

    function extractHoopsTeamPlayers(teamCode, tel) {
        const t = tel || {};
        const outSet = buildOutNameSet(t);
        if (Array.isArray(t.davinci_players) && t.davinci_players.length > 0) {
            const filtered = t.davinci_players
                .filter(p => p && p.name && !outSet.has(normKey(p.name)))
                .map(p => Object.assign({}, p));
            if (filtered.length > 0) return filtered;
        }

        // Day-1 seamless fallback parsing forensic_lineup "18.2p/4.1r/3.5a · 32m" strings
        const fl = t.forensic_lineup || {};
        const rawList = [
            ...(Array.isArray(fl.starters) ? fl.starters.map((x, i) => ({ x, starter: true, idx: i })) : []),
            ...(Array.isArray(fl.bench) ? fl.bench.slice(0, 3).map((x, i) => ({ x, starter: false, idx: i + 5 })) : [])
        ];
        const parsed = [];
        rawList.forEach(({ x, starter, idx }) => {
            if (!x || !x.name) return;
            const ms = String(x.meta || "");
            const m = ms.match(/(\d+(?:\.\d+)?)p\/(\d+(?:\.\d+)?)r\/(\d+(?:\.\d+)?)a\s*·\s*(\d+(?:\.\d+)?)m/i);
            const ppg = m ? parseFloat(m[1]) : (starter ? 11.5 : 6.0);
            const rpg = m ? parseFloat(m[2]) : (starter ? 4.5 : 2.8);
            const apg = m ? parseFloat(m[3]) : (starter ? 2.4 : 1.1);
            const mpg = m ? parseFloat(m[4]) : (starter ? 29.0 : 16.0);
            const posU = String(x.pos || "G").toUpperCase();
            const isGuard = posU.includes("G") || apg >= 2.6;
            const tpm = Number(clamp(isGuard ? (ppg * 0.13) : (ppg * 0.06), 0.2, 3.6).toFixed(1));
            parsed.push({
                pos: x.pos || (starter ? "G/F" : `${idx + 1}M`),
                slot: starter ? (x.pos || "G/F") : `${idx + 1}M`,
                starter,
                name: x.name,
                gp: 12,
                mpg, ppg, rpg, apg,
                tpm_pg: tpm,
                l3_ppg: ppg,
                var_pts: Math.round(Math.max(16, Math.pow(ppg * 0.34, 2))),
                pts_share: 0.14,
                book_props: {}
            });
        });

        const totP = parsed.reduce((s, p) => s + p.ppg, 0) || 72.0;
        parsed.forEach(p => { p.pts_share = Number((p.ppg / totP).toFixed(3)); });
        return parsed;
    }

    // =========================================================================
    // 2B. CLOSED-LOOP AUTO-TUNED CALIBRATION & ACTUAL-BOX TOLERANCE ENGINE (v1.2)
    // =========================================================================
    function getLearnedMult(calibration, league, statKey, regime) {
        if (!calibration || !calibration.leagues) return 1.0;
        const lgBlk = calibration.leagues[String(league || "").toUpperCase()];
        if (!lgBlk || !lgBlk.stats || !lgBlk.stats[statKey]) return 1.0;
        const st = lgBlk.stats[statKey];
        const regB = st[regime];
        const glbB = st.global;
        if (regB && Number(regB.n || 0) >= 8 && regB.learned_mult !== undefined) {
            return clamp(Number(regB.learned_mult), 0.84, 1.18);
        }
        if (regB && Number(regB.n || 0) >= 2 && glbB && glbB.learned_mult !== undefined) {
            const wReg = Number(regB.n) / 8.0;
            const blended = (wReg * Number(regB.learned_mult || 1.0)) + ((1.0 - wReg) * Number(glbB.learned_mult || 1.0));
            return clamp(blended, 0.84, 1.18);
        }
        if (glbB && Number(glbB.n || 0) >= 1 && glbB.learned_mult !== undefined) {
            return clamp(Number(glbB.learned_mult), 0.84, 1.18);
        }
        return 1.0;
    }

    function getLearnedSlope(calibration, league, slopeKey, fallback, lo, hi) {
        if (!calibration || !calibration.leagues) return fallback;
        const lgBlk = calibration.leagues[String(league || "").toUpperCase()];
        if (!lgBlk || !lgBlk.slopes || lgBlk.slopes[slopeKey] === undefined || lgBlk.slopes[slopeKey] === null) {
            return fallback;
        }
        return clamp(Number(lgBlk.slopes[slopeKey]), lo, hi);
    }

    function getActiveCalibrationSummary(sport, league, calibration) {
        const lgU = String(sport === "ncaab" ? "NCAAB" : (league || "NFL")).toUpperCase();
        const lgBlk = (calibration && calibration.leagues && calibration.leagues[lgU]) || null;
        if (!lgBlk || !Number(lgBlk.games || 0)) {
            return {
                active: false, league: lgU, gamesLearned: 0, obsLearned: 0, withinTolPct: 0,
                pillText: "Auto-Tune: Baseline Physics (0 finalized receipts learned yet)"
            };
        }
        const gN = Number(lgBlk.games || 0);
        const oN = Number(lgBlk.obs || 0);
        const tolPct = Number(lgBlk.within_tol_pct || 0);
        const st = lgBlk.stats || {};
        const fmtM = (k, lbl) => {
            const m = st[k] && st[k].global && st[k].global.learned_mult !== undefined ? Number(st[k].global.learned_mult) : 1.0;
            return `${lbl} ${m.toFixed(2)}x`;
        };
        const multSummary = (sport === "ncaab")
            ? [fmtM("cbb_pts", "Pts"), fmtM("cbb_reb", "Reb"), fmtM("cbb_ast", "Ast")].join(" · ")
            : [fmtM("qb_pass_yds", "Pass"), fmtM("rb_rush_yds", "Rush"), fmtM("wr_rec_yds", "Rec")].join(" · ");
        return {
            active: true, league: lgU, gamesLearned: gN, obsLearned: oN, withinTolPct: tolPct,
            pillText: `Auto-Tuned (${gN}g · ${tolPct.toFixed(0)}% in tol): ${multSummary}`
        };
    }

    function _findActualPlayerBox(playerName, sideMap) {
        if (!playerName || !sideMap || typeof sideMap !== "object") return null;
        if (sideMap[playerName]) return sideMap[playerName];
        const nk = normKey(playerName);
        const keys = Object.keys(sideMap);
        for (let i = 0; i < keys.length; i++) {
            if (normKey(keys[i]) === nk) return sideMap[keys[i]];
        }
        const toks = nk.split(" ");
        if (toks.length >= 2 && toks[toks.length - 1].length >= 4) {
            const last = toks[toks.length - 1];
            const fInit = toks[0][0];
            for (let i = 0; i < keys.length; i++) {
                const kt = normKey(keys[i]).split(" ");
                if (kt.length >= 2 && kt[kt.length - 1] === last && kt[0][0] === fInit) return sideMap[keys[i]];
            }
        }
        return null;
    }

    function gradeScriptAgainstActualBox(scriptObj, actualBox) {
        if (!scriptObj || !actualBox || typeof actualBox !== "object") return null;
        const rows = [];
        const isHoops = (scriptObj.sport === "ncaab");
        const fieldMap = isHoops
            ? {
                player_points:   { key: "pts", lbl: "Pts", tolAbs: 4.5, tolPct: 0.28 },
                player_rebounds: { key: "reb", lbl: "Reb", tolAbs: 2.5, tolPct: 0.32 },
                player_assists:  { key: "ast", lbl: "Ast", tolAbs: 2.0, tolPct: 0.34 },
                player_threes:   { key: "tpm", lbl: "3PM", tolAbs: 1.2, tolPct: 0.40 }
            }
            : {
                player_pass_yds:      { key: "pass_yds", lbl: "Pass Yds", tolAbs: 45.0, tolPct: 0.22 },
                player_rush_yds:      { key: "rush_yds", lbl: "Rush Yds", tolAbs: 22.0, tolPct: 0.30 },
                player_reception_yds: { key: "rec_yds",  lbl: "Rec Yds",  tolAbs: 22.0, tolPct: 0.32 },
                player_receptions:    { key: "rec",      lbl: "Rec",      tolAbs: 2.0,  tolPct: 0.32 }
            };

        const srcProps = Array.isArray(scriptObj.allAuditProps) && scriptObj.allAuditProps.length > 0
            ? scriptObj.allAuditProps
            : (scriptObj.props || []);

        const seen = new Set();
        srcProps.forEach(pr => {
            const spec = fieldMap[pr.marketKey];
            if (!spec) return;
            const side = (pr.team === scriptObj.homeTeam) ? "home" : "away";
            const dedupK = `${side}:${normKey(pr.player)}:${pr.marketKey}`;
            if (seen.has(dedupK)) return;
            const actP = _findActualPlayerBox(pr.player, actualBox[side]);
            if (!actP || actP[spec.key] === undefined || actP[spec.key] === null) return;
            seen.add(dedupK);
            const projV = Number(pr.projNum || 0);
            const actV = Number(actP[spec.key]);
            const diffV = Number((actV - projV).toFixed(1));
            const absErr = Math.abs(diffV);
            const tolBand = Math.max(spec.tolAbs, projV * spec.tolPct);
            const inTol = (absErr <= tolBand);
            rows.push({
                team: pr.team,
                pos: pr.pos || "",
                player: pr.player,
                statLabel: spec.lbl,
                projVal: Number(projV.toFixed(1)),
                actualVal: Number(actV.toFixed(1)),
                diffVal: diffV,
                inTol,
                status: inTol ? "IN TOL" : (diffV > 0 ? "HIGH" : "LOW")
            });
        });
        if (rows.length === 0) return null;
        const tolN = rows.filter(r => r.inTol).length;
        const avgErr = rows.reduce((s, r) => s + Math.abs(r.diffVal), 0) / rows.length;
        return {
            rows: rows.slice(0, 10),
            matchedCount: rows.length,
            withinTolCount: tolN,
            withinTolPct: Number(((tolN / rows.length) * 100).toFixed(1)),
            avgAbsErr: Number(avgErr.toFixed(1))
        };
    }

    // =========================================================================
    // 3. FOOTBALL GAME-SCRIPT & CORRELATED PROP ENGINE (NFL & NCAAF)
    // =========================================================================
    function buildFootballGameScript(g, targetHomeSpread, targetTotal, anchorLabel = "DIXPIX", calibration = null) {
        const homeCode = g.homeTeam || "HOME";
        const awayCode = g.awayTeam || "AWAY";
        const isNcaa = (String(g.league || "NFL").toUpperCase() === "NCAA");
        const homeTel = g.homeTel || {};
        const awayTel = g.awayTel || {};
        const env = g.envPayload || {};
        const vm = g.v250Model || {};
        const ub = vm.unit_breakdown || {};
        const elev = g.elevActive || g.elevMatrix || { zoneNumber: 1, direction: "ASCENT" };

        const score = snapFootballFinalScore(targetHomeSpread, targetTotal);
        const homePts = score.rawHomePts;
        const awayPts = score.rawAwayPts;
        const homeMargin = homePts - awayPts; // >0 = Home winning
        const awayMargin = -homeMargin;

        const isDome = Boolean(env.is_dome);
        const effWind = isDome ? 0 : Number(env.eff_wind_mph !== undefined ? env.eff_wind_mph : (g.windMph || 0));
        const heavyStorm = Boolean((!isDome) && (env.heavy_storm || Number(env.precipitation || 0) >= 2.3));
        const windPassTrim = (!isDome && (effWind >= 14 || heavyStorm))
            ? clamp(1.0 - (Math.max(0, effWind - 12) * 0.013) - (heavyStorm ? 0.07 : 0.0), 0.76, 1.0)
            : 1.0;
        const windRushBoost = windPassTrim < 1.0 ? (1.0 + (1.0 - windPassTrim) * 0.55) : 1.0;
        const zone7RoadDrag = (elev.zoneNumber >= 7 && elev.direction !== "DESCENT") ? 0.95 : 1.0;
        const leagueKey = isNcaa ? "NCAA" : "NFL";
        const absMargPre = Math.abs(homeMargin);
        const fbRegime = (effWind >= 14 || heavyStorm || targetTotal <= (isNcaa ? 45 : 40))
            ? "grind"
            : (targetTotal >= (isNcaa ? 58 : 50) ? "shootout" : (absMargPre >= 11 ? "blowout" : "close"));
        const calMarginSlope = getLearnedSlope(calibration, leagueKey, "margin_pass_slope", 0.0085, 0.0055, 0.0125);
        const calQbPass = getLearnedMult(calibration, leagueKey, "qb_pass_yds", fbRegime);
        const calRbRush = getLearnedMult(calibration, leagueKey, "rb_rush_yds", fbRegime);
        const calWrRecY = getLearnedMult(calibration, leagueKey, "wr_rec_yds", fbRegime);
        const calWrRec  = getLearnedMult(calibration, leagueKey, "wr_rec", fbRegime);
        const calSumFb  = getActiveCalibrationSummary("football", leagueKey, calibration);

        // Helper: format signed % delta cleanly
        const fmtPctDelta = (mult) => {
            const p = Math.round((Number(mult || 1.0) - 1.0) * 100);
            return `${p >= 0 ? "+" : ""}${p}%`;
        };
        const inferRank = (explicitRk, poolN, val, lgMean, lowerIsBetter) => {
            if (explicitRk !== undefined && explicitRk !== null && Number(explicitRk) >= 1) {
                return Math.round(Number(explicitRk));
            }
            const dev = lowerIsBetter ? (val - lgMean) : (lgMean - val);
            const pct = clamp(0.50 + dev / (isNcaa ? 16.0 : 10.0), 0.03, 0.97);
            return Math.max(1, Math.min(poolN, Math.round(pct * poolN)));
        };

        // 4-STAGE PER-PLAYER CASCADE (with team-volume conservation & real Run/Pass elasticity):
        //   Stage 1 (F_fib5_opp): Player Fib-5 [13,8,5,3,2] recent form vs immediate opponent def rank & avg
        //   Stage 2 (F_p_vs_d)  : Player vs positional defense (WR->d_wrout, Slot/TE->d_midte, RB->d_rush/d_stf/d_rbchk, QB->d_pres+passD)
        //   Stage 3 (F_o_vs_d)  : Team Offense (adj_off_ppg, o_sr, off_rank) vs Opponent Defense (adj_def_ppg, d_sr, def_rank)
        //   Stage 4 (F_script_RP): Team actual Run/Pass ratio bent dynamically by Margin & Total sliders + M7 wind + M11 hypoxia
        function projectTeam(teamCode, oppCode, tel, oppTel, impliedPts, teamMargin, isAway) {
            const roster = extractFootballTeamPlayers(teamCode, tel, isNcaa);
            const lgAvg = isNcaa ? 26.5 : 22.5;
            const poolN = Number(oppTel.def_pool_size || (isNcaa ? 136 : 32));
            const baseOffPpg = clamp(Number(tel.adj_off_ppg || lgAvg), 12.0, 46.0);
            const oppDefPpg = clamp(Number(oppTel.adj_def_ppg || lgAvg), 12.0, 44.0);
            const oppDefRank = inferRank(oppTel.def_rank, poolN, oppDefPpg, lgAvg, true);
            const oppPassRank = inferRank(oppTel.def_pass_rank, poolN, oppDefPpg + Number(oppTel.d_wrout || oppTel.def_pass_epa || 0) * 18.0, lgAvg, true);
            const oppRushRank = inferRank(oppTel.def_rush_rank, poolN, oppDefPpg + Number(oppTel.d_rush || oppTel.def_rush_epa || 0) * 20.0, lgAvg, true);
            // Normalized opponent softness: >0 = weak defense (#25-#32 NFL / #100-#136 NCAA), <0 = elite defense (#1-#8)
            const oppDefSoft = clamp(((oppDefRank - (poolN / 2.0)) / (poolN / 2.0)), -1.0, 1.0);
            const oppPassSoft = clamp(((oppPassRank - (poolN / 2.0)) / (poolN / 2.0)), -1.0, 1.0);
            const oppRushSoft = clamp(((oppRushRank - (poolN / 2.0)) / (poolN / 2.0)), -1.0, 1.0);

            // Stage 3: Team Offense vs Opponent Defense macro multiplier
            const offRatio = clamp(baseOffPpg / lgAvg, 0.78, 1.28);
            const defRatio = clamp(oppDefPpg / lgAvg, 0.80, 1.24);
            const srEdge = (Number(tel.o_sr || 0) + Number(oppTel.d_sr || 0)) * 0.55;
            const fOffVsDef = clamp(Math.pow(offRatio * defRatio, 0.34) * (1.0 + clamp(srEdge, -0.06, 0.06)), 0.86, 1.18);

            // Stage 4: Actual Team Run/Pass Ratio + Slider Script Elasticity
            const basePassRate = clamp(Number(tel.pass_rate !== undefined ? tel.pass_rate : (isNcaa ? 0.48 : 0.56)), 0.16, 0.74);
            const baseRushRate = 1.0 - basePassRate;
            const volFactor = clamp(impliedPts / baseOffPpg, 0.64, 1.48);
            const sackTrauma = Boolean(tel.lt_or_rb_pass_pro_out);
            const hypoxiaMult = isAway ? zone7RoadDrag : 1.0;
            const secEdge = Number(ub.wr_te_rb_vs_sec_pts || 0) * (isAway ? -1 : 1);
            const secBoost = clamp(1.0 + secEdge * 0.022, 0.91, 1.11);
            const topStarvation = (teamMargin <= -10.0);

            // Margin bends actual Run/Pass rate around the team's true baseline identity (not a flat 54/46!)
            const passRateShift = clamp((-teamMargin * calMarginSlope) - (1.0 - windPassTrim) * 0.32, -0.18, 0.18);
            const effPassRate = clamp(basePassRate + passRateShift, 0.18, 0.78);
            const effRushRate = 1.0 - effPassRate;
            const passAttTilt = clamp((effPassRate / Math.max(0.16, basePassRate)) * Math.pow(volFactor, 0.20) * windPassTrim, 0.68, 1.44);
            const rushAttTilt = clamp((effRushRate / Math.max(0.22, baseRushRate)) * Math.pow(volFactor, 0.22) * windRushBoost, 0.64, 1.42);
            const passSharePct = Math.round(effPassRate * 100);
            const rushSharePct = 100 - passSharePct;

            // Positional defense unit modifiers (Stage 2)
            const oppDWrout = Number(oppTel.d_wrout || oppTel.def_pass_epa || 0);
            const oppDMidte = Number(oppTel.d_midte || oppTel.def_pass_epa || 0);
            const oppDRbchk = Number(oppTel.d_rbchk || 0);
            const oppDRush = Number(oppTel.d_rush || oppTel.def_rush_epa || 0);
            const oppDStf = Number(oppTel.d_stf || 0);
            const oppDPresZ = Number(oppTel.d_pres_z || 0);
            const oppHavoc = Number(oppTel.havoc_ratio || 1.0);

            // Helper: Stage 1 Fib-5 recent form vs opponent rank & average
            const calcStage1Fib5 = (p, seasonBase, isRushRole) => {
                const rawRat = Number(p.fib5_form_ratio !== undefined
                    ? p.fib5_form_ratio
                    : ((p.fib5_yds && seasonBase > 2) ? (p.fib5_yds / seasonBase) : ((p.l3_yds && seasonBase > 2) ? (p.l3_yds / seasonBase) : 1.0)));
                const fibForm = clamp(1.0 + (rawRat - 1.0) * 0.55, 0.84, 1.18);
                const oppSoft = isRushRole ? (0.55 * oppRushSoft + 0.45 * oppDefSoft) : (0.55 * oppPassSoft + 0.45 * oppDefSoft);
                const oppRankMult = clamp(1.0 + oppSoft * 0.075, 0.92, 1.09);
                return {
                    mult: clamp(fibForm * oppRankMult, 0.82, 1.24),
                    fibForm,
                    oppRankMult,
                    oppRk: isRushRole ? oppRushRank : oppPassRank
                };
            };

            let qbProj = null;
            const skillProjs = [];

            roster.forEach(p => {
                const role = String(p.role || "").toUpperCase();
                const posLbl = String(p.pos || role).toUpperCase();
                if (role === "QB") {
                    const st1 = calcStage1Fib5(p, p.pass_yds_pg || 225, false);
                    const presDrag = clamp(1.0 - (oppDPresZ * 0.025) - ((oppHavoc - 1.0) * 0.08), 0.90, 1.08);
                    const passDefMod = clamp(1.0 + (oppDWrout * 0.35 + oppDMidte * 0.25) + (oppPassSoft * 0.055), 0.88, 1.14);
                    const fPvsD = clamp(passDefMod * presDrag * secBoost * (sackTrauma ? 0.93 : 1.0), 0.84, 1.16);
                    const fScript = clamp((0.50 * volFactor + 0.50 * passAttTilt) * hypoxiaMult, 0.66, 1.42);
                    const totalMult = clamp(st1.mult * fPvsD * Math.pow(fOffVsDef, 0.55) * fScript, 0.62, 1.48);

                    const projPassYds = Number(clamp((p.pass_yds_pg || 225) * totalMult * calQbPass, 115, 435).toFixed(1));
                    const projPassAtt = Number(clamp((p.pass_att_pg || 32) * passAttTilt * Math.pow(volFactor, 0.22), 18, 55).toFixed(1));
                    const projPassTd = Number(clamp((p.pass_td_pg || 1.4) * Math.pow(volFactor, 1.04) * Math.pow(fPvsD * fOffVsDef, 0.65) * windPassTrim, 0.35, 4.5).toFixed(2));
                    const projRushYds = Number(clamp((p.rush_yds_pg || 16) * (0.65 + 0.35 * volFactor) * (sackTrauma ? 1.15 : 1.0), 0, 118).toFixed(1));
                    const stageSummary = `Fib5 ${fmtPctDelta(st1.fibForm)} · vs #${oppPassRank} PassD ${fmtPctDelta(fPvsD)} · O/D ${fmtPctDelta(fOffVsDef)} · ${passSharePct}% Pass`;
                    qbProj = {
                        team: teamCode, opp: oppCode, player: p,
                        projPassYds, projPassAtt, projPassTd, projRushYds,
                        topStarvation, sackTrauma, volFactor, passAttTilt, rushAttTilt,
                        stageSummary, oppDefRank, oppPassRank, oppRushRank
                    };
                } else if (role === "RB") {
                    const st1 = calcStage1Fib5(p, p.rush_yds_pg || 55, true);
                    const rushDefMod = clamp(1.0 + (oppDRush * 0.45) - (oppDStf * 0.35) + (oppRushSoft * 0.065), 0.85, 1.17);
                    const chkDefMod = clamp(1.0 + (oppDRbchk * 0.40) + (oppPassSoft * 0.04), 0.90, 1.12);
                    const carMult = clamp(rushAttTilt * Math.pow(volFactor, 0.38) * (topStarvation ? 0.78 : 1.0), 0.55, 1.48);
                    const ypcMult = clamp(st1.mult * rushDefMod * Math.pow(fOffVsDef, 0.50) * hypoxiaMult, 0.78, 1.30);
                    const projCar = Number(clamp((p.car_pg || 12) * carMult, 3.0, 30.0).toFixed(1));
                    const projRushYds = Number(clamp((p.rush_yds_pg || 55) * carMult * Math.pow(ypcMult, 0.82) * calRbRush, 12.0, 200.0).toFixed(1));
                    const checkdownBoost = (teamMargin < -4 ? 1.16 : 1.0) * (sackTrauma ? 1.15 : 1.0) * chkDefMod;
                    const projRec = Number(clamp((p.rec_pg || 2.0) * passAttTilt * checkdownBoost, 0.4, 9.5).toFixed(1));
                    const projRecYds = Number(clamp((p.rec_yds_pg || 15) * passAttTilt * checkdownBoost, 2.0, 92.0).toFixed(1));
                    const tdLam = clamp((p.td_pg || 0.45) * Math.pow(volFactor, 1.08) * Math.pow(rushDefMod * fOffVsDef, 0.55) * (teamMargin >= 5 ? 1.14 : (topStarvation ? 0.76 : 1.0)), 0.08, 2.5);
                    const stageSummary = `Fib5 ${fmtPctDelta(st1.fibForm)} · vs #${oppRushRank} RushD ${fmtPctDelta(rushDefMod)} · O/D ${fmtPctDelta(fOffVsDef)} · ${rushSharePct}% Run`;
                    skillProjs.push({
                        team: teamCode, opp: oppCode, role, player: p,
                        projCar, projRushYds, projRec, projRecYds, tdLam,
                        topStarvation, sackTrauma, volFactor, rushAttTilt, passAttTilt, stageSummary
                    });
                } else if (role === "WR" || role === "TE") {
                    const st1 = calcStage1Fib5(p, p.rec_yds_pg || 48, false);
                    const isMidOrTe = (role === "TE" || posLbl === "WR3");
                    const posDefEpa = isMidOrTe ? oppDMidte : oppDWrout;
                    const posDefMod = clamp(1.0 + (posDefEpa * 0.45) + (oppPassSoft * 0.06) + (secEdge * 0.018), 0.85, 1.17);
                    const teUnderneath = (role === "TE" && (sackTrauma || windPassTrim < 0.94)) ? 1.12 : 1.0;
                    const recVolMult = clamp(st1.mult * posDefMod * Math.pow(fOffVsDef, 0.48) * passAttTilt * Math.pow(volFactor, 0.34) * teUnderneath * hypoxiaMult, 0.60, 1.54);
                    const projRec = Number(clamp((p.rec_pg || 3.5) * Math.pow(recVolMult, 0.82) * calWrRec, 1.0, 14.0).toFixed(1));
                    const projRecYds = Number(clamp((p.rec_yds_pg || 48) * recVolMult * (role === "WR" ? windPassTrim : 1.0) * calWrRecY, 10.0, 195.0).toFixed(1));
                    const tdLam = clamp((p.td_pg || 0.35) * Math.pow(volFactor, 1.06) * Math.pow(posDefMod * fOffVsDef, 0.55) * (teamMargin < -6 ? 1.12 : 1.0), 0.08, 1.95);
                    const defZoneLbl = isMidOrTe ? "Mid/TE D" : "PassD";
                    const stageSummary = `Fib5 ${fmtPctDelta(st1.fibForm)} · vs #${oppPassRank} ${defZoneLbl} ${fmtPctDelta(posDefMod)} · O/D ${fmtPctDelta(fOffVsDef)} · ${passSharePct}% Pass`;
                    skillProjs.push({
                        team: teamCode, opp: oppCode, role, player: p,
                        projCar: 0, projRushYds: 0, projRec, projRecYds, tdLam,
                        topStarvation: false, sackTrauma, volFactor, rushAttTilt, passAttTilt, stageSummary
                    });
                }
            });

            // Conservation check: gently reconcile total skill receiving yards toward QB passing yards
            if (qbProj && skillProjs.length > 0) {
                const sumRecY = skillProjs.reduce((s, x) => s + x.projRecYds, 0);
                if (sumRecY > 40) {
                    const targetRecPool = qbProj.projPassYds * 0.88; // ~12% goes to depth WR4/TE2/FB
                    const ratio = clamp(targetRecPool / sumRecY, 0.84, 1.18);
                    skillProjs.forEach(x => {
                        x.projRecYds = Number((x.projRecYds * ratio).toFixed(1));
                    });
                }
            }

            return {
                teamCode, oppCode, impliedPts, teamMargin,
                passSharePct, rushSharePct, topStarvation, sackTrauma,
                qbProj, skillProjs,
                leadRb: skillProjs.find(x => x.role === "RB") || null,
                wr1: skillProjs.find(x => x.role === "WR") || null,
                wr2: skillProjs.filter(x => x.role === "WR")[1] || null,
                te1: skillProjs.find(x => x.role === "TE") || null
            };
        }

        const homeSc = projectTeam(homeCode, awayCode, homeTel, awayTel, homePts, homeMargin, false);
        const awaySc = projectTeam(awayCode, homeCode, awayTel, homeTel, awayPts, awayMargin, true);

        const winner = score.homePts >= score.awayPts ? homeSc : awaySc;
        const loser = score.homePts >= score.awayPts ? awaySc : homeSc;
        const absMargin = Math.abs(score.homePts - score.awayPts);
        const isShootout = score.snappedTotal >= (isNcaa ? 58 : 49);
        const isGrind = score.snappedTotal <= (isNcaa ? 45 : 40);

        // Archetype label
        let archetype = "Balanced Back-and-Forth";
        if (heavyStorm || effWind >= 16) archetype = "Weather Trench Grind";
        else if (absMargin >= 13 && isShootout) archetype = `${winner.teamCode} Track-Meet Blowout`;
        else if (absMargin >= 13) archetype = `${winner.teamCode} Wire-to-Wire Control`;
        else if (isShootout) archetype = "High-Tempo Shootout";
        else if (isGrind) archetype = "Low-Scoring Defensive Grind";
        else if (absMargin >= 6) archetype = `${winner.teamCode} Ground-Control Script`;
        else archetype = "One-Score 4Q Closer";

        // Build crisp 3-bullet game script naming ACTUAL players
        const bullets = [];
        const winQb = winner.qbProj ? winner.qbProj.player.name : `${winner.teamCode} QB`;
        const winRb = winner.leadRb ? winner.leadRb.player.name : `${winner.teamCode} backfield`;
        const winWr = winner.wr1 ? winner.wr1.player.name : `${winner.teamCode} WR1`;
        const losQb = loser.qbProj ? loser.qbProj.player.name : `${loser.teamCode} QB`;
        const losRb = loser.leadRb ? loser.leadRb.player.name : `${loser.teamCode} RB1`;
        const losWr = loser.wr1 ? loser.wr1.player.name : `${loser.teamCode} WR1`;

        if (absMargin >= 10) {
            bullets.push(`${winner.teamCode} builds separation behind ${winQb} (${winner.qbProj ? Math.round(winner.qbProj.projPassYds) : 230} pass yds), letting ${winRb} salt away Q3/Q4 clock (${winner.leadRb ? Math.round(winner.leadRb.projRushYds) : 78} rush yds · ${winner.rushSharePct}% rush).`);
            bullets.push(`Playing from behind flips ${loser.teamCode} pass-heavy (${loser.passSharePct}% pass): ${losQb} pushes volume toward ${losWr} (${loser.wr1 ? loser.wr1.projRec.toFixed(1) : "5.5"} rec), while M4 TOP Starvation squeezes ${losRb} carries.`);
        } else if (isShootout) {
            bullets.push(`Fast tempo pushes both offenses into scoring range: ${winQb} (${winner.qbProj ? Math.round(winner.qbProj.projPassYds) : 265} yds) connects with ${winWr} while ${losQb} answers back through ${losWr}.`);
            bullets.push(`Red-zone TD volume stays elevated (${score.awayPts}–${score.homePts} script), favoring passing yardage, receptions, and Anytime TD overs across both lead skill rooms.`);
        } else if (isGrind || heavyStorm || effWind >= 15) {
            bullets.push(`${heavyStorm || effWind >= 15 ? `Outdoor conditions (${Math.round(effWind)} mph wind${heavyStorm ? " / storm" : ""}) compress deep air yards` : "Tight defensive trench play slows tempo"} — leaning on ${winRb} (${winner.leadRb ? Math.round(winner.leadRb.projRushYds) : 72} rush yds) and underneath checkdowns.`);
            bullets.push(`Expect lower passing efficiency for ${losQb} (${loser.qbProj ? Math.round(loser.qbProj.projPassYds) : 195} yds) and high-leverage field-position possessions deciding a ${score.awayPts}–${score.homePts} finish.`);
        } else {
            bullets.push(`Tight ${winner.teamCode} edge (${score.awayPts}–${score.homePts}): ${winQb} (${winner.qbProj ? Math.round(winner.qbProj.projPassYds) : 235} yds) & ${winRb} (${winner.leadRb ? Math.round(winner.leadRb.projRushYds) : 70} rush yds) stay balanced (${winner.passSharePct}/${winner.rushSharePct}).`);
            bullets.push(`${loser.teamCode} keeps pace through ${losQb} and ${losWr} (${loser.wr1 ? Math.round(loser.wr1.projRecYds) : 66} rec yds), keeping both passing trees live into the final 4 minutes.`);
        }

        const envNoteBits = [];
        if (heavyStorm || effWind >= 14) envNoteBits.push(`M7 Wind/Storm (${Math.round(effWind)} mph) trims deep WR/QB yards`);
        if (elev.zoneNumber >= 7 && elev.direction !== "DESCENT") envNoteBits.push(`M11 Z${elev.zoneNumber} Hypoxia drags ${awayCode} 4Q efficiency`);
        if (homeSc.sackTrauma) envNoteBits.push(`M5 OL injury shifts ${homeCode} toward TE/RB checkdowns`);
        if (awaySc.sackTrauma) envNoteBits.push(`M5 OL injury shifts ${awayCode} toward TE/RB checkdowns`);
        if (envNoteBits.length > 0) {
            bullets.push(envNoteBits.slice(0, 2).join(" · ") + ".");
        } else {
            const vacNote = [...homeSc.skillProjs, ...awaySc.skillProjs].find(x => x.player && x.player.vacated_boost);
            if (vacNote) {
                bullets.push(`Active injury wire boosts ${vacNote.player.name} (${vacNote.team}) with redistributed vacated targets/carries.`);
            } else {
                bullets.push(`Clean active depth charts — top correlated props lock directly to ${winner.teamCode}'s ${winner.rushSharePct >= 48 ? "ground-control" : "balanced"} script & ${loser.teamCode}'s ${loser.passSharePct}% pass rate.`);
            }
        }

        // Generate & score correlated player props (prefers book_props when present, else $0 live-stat baseline)
        const propCandidates = [];
        const addProp = (team, playerObj, marketKey, marketLabel, baseMean, projMean, sigma2, reasonTag, isCount = false, isTd = false, stageSummary = "") => {
            const bp = (playerObj.book_props && playerObj.book_props[marketKey]) || null;
            const hasBook = Boolean(bp && bp.line !== undefined && bp.line !== null);
            const line = hasBook ? Number(bp.line) : (isTd ? 0.5 : roundHalf(baseMean, isCount ? 1.5 : 14.5));
            let overProb;
            if (isTd) {
                overProb = poissonAtLeast(projMean, 1);
            } else if (isCount) {
                overProb = poissonAtLeast(projMean, Math.ceil(line));
            } else {
                overProb = gammaOverProb(projMean, sigma2, line);
            }
            const dir = isTd ? "YES" : (projMean >= line ? "O" : "U");
            const hitProb = (dir === "U") ? (1.0 - overProb) : overProb;
            const odds = hasBook
                ? (dir === "U" ? Number(bp.under_odds || -110) : Number(bp.over_odds || (isTd ? probToFairOdds(overProb) : -110)))
                : (isTd ? probToFairOdds(clamp(overProb * 0.94, 0.12, 0.72)) : -110);
            const edgeRatio = isTd ? (overProb - 0.42) : Math.abs(projMean - line) / Math.max(2.0, line);
            const convictionScore = (hitProb * 100) + (edgeRatio * 28) + (hasBook ? 6 : 0) + (playerObj.vacated_boost ? 3.5 : 0);

            propCandidates.push({
                id: `${g.gameId}_${anchorLabel}_${team}_${normKey(playerObj.name)}_${marketKey}_${dir}`.replace(/\s+/g, "_"),
                team,
                pos: playerObj.pos || playerObj.role || "",
                player: playerObj.name,
                marketKey,
                marketLabel,
                direction: dir,
                line,
                lineStr: isTd ? "Anytime TD" : `${dir} ${line.toFixed(1)} ${marketLabel}`,
                projStr: isTd ? `${(overProb * 100).toFixed(0)}% TD` : `${Number(projMean).toFixed(1)}`,
                projNum: Number(projMean),
                hitPct: Number((hitProb * 100).toFixed(1)),
                odds,
                hasBookLine: hasBook,
                bookName: hasBook ? bp.book : "Live Stat Base",
                reasonTag,
                stageSummary,
                convictionScore
            });
        };

        [homeSc, awaySc].forEach(ts => {
            if (ts.qbProj) {
                const q = ts.qbProj;
                const qTag = q.projPassYds >= (q.player.pass_yds_pg || 225)
                    ? (ts.teamMargin <= -4 ? "Catch-Up Pass Vol" : (isShootout ? "Shootout Pace" : "Efficiency Edge"))
                    : (effWind >= 14 || heavyStorm ? "M7 Wind/Storm Trim" : (ts.teamMargin >= 8 ? "Clock-Kill Lead" : "Trench Pressure"));
                addProp(ts.teamCode, q.player, "player_pass_yds", "Pass Yds", q.player.pass_yds_pg || 225, q.projPassYds, q.player.var_yds || 2600, qTag, false, false, q.stageSummary);
                if (q.projPassTd >= 1.65 || q.projPassTd <= 1.05) {
                    addProp(ts.teamCode, q.player, "player_pass_tds", "Pass TDs", 1.5, q.projPassTd, 1.2, q.projPassTd >= 1.65 ? "Red-Zone Volume" : "Low-Total Script", true, false, q.stageSummary);
                }
            }
            ts.skillProjs.forEach(sp => {
                if (sp.role === "RB") {
                    const rTag = sp.topStarvation
                        ? "M4 TOP Starvation"
                        : (ts.teamMargin >= 6 ? "Clock-Kill Lead" : (sp.player.vacated_boost ? "Vacated Carries" : (sp.projRushYds >= (sp.player.rush_yds_pg || 55) ? "Ground Script" : "Trailing Split")));
                    if ((sp.player.rush_yds_pg || 0) >= 24) {
                        addProp(ts.teamCode, sp.player, "player_rush_yds", "Rush Yds", sp.player.rush_yds_pg, sp.projRushYds, sp.player.var_yds || 520, rTag, false, false, sp.stageSummary);
                    }
                    if (sp.tdLam >= 0.62) {
                        addProp(ts.teamCode, sp.player, "player_anytime_td", "ATD", 0.5, sp.tdLam, 0.5, ts.teamMargin >= 4 ? "Goal-Line Closer" : "High TD Share", false, true, sp.stageSummary);
                    }
                } else {
                    const wTag = sp.player.vacated_boost
                        ? "WR Vacated Share"
                        : (ts.teamMargin <= -5 ? "Trailing Catch-Up" : (sp.role === "TE" && ts.sackTrauma ? "M5 Checkdown Outlet" : (isShootout ? "Shootout Target" : (effWind >= 15 ? "M7 Wind Cap" : "Core Target Share"))));
                    if ((sp.player.rec_yds_pg || 0) >= 26) {
                        addProp(ts.teamCode, sp.player, "player_reception_yds", "Rec Yds", sp.player.rec_yds_pg, sp.projRecYds, sp.player.var_yds || 480, wTag, false, false, sp.stageSummary);
                    }
                    if ((sp.player.rec_pg || 0) >= 3.0) {
                        addProp(ts.teamCode, sp.player, "player_receptions", "Rec", sp.player.rec_pg, sp.projRec, Math.max(2.5, sp.player.rec_pg), wTag, true, false, sp.stageSummary);
                    }
                    if (sp.tdLam >= 0.52) {
                        addProp(ts.teamCode, sp.player, "player_anytime_td", "ATD", 0.5, sp.tdLam, 0.5, "Red-Zone Target", false, true, sp.stageSummary);
                    }
                }
            });
        });

        // Pick Top 6 correlated props balanced across both teams (max 1 prop per player so card stays diverse & clean!)
        propCandidates.sort((a, b) => b.convictionScore - a.convictionScore);
        const picked = [];
        const usedPlayer = new Set();
        const teamCnt = { [homeCode]: 0, [awayCode]: 0 };
        for (let i = 0; i < propCandidates.length && picked.length < 6; i++) {
            const c = propCandidates[i];
            const pk = `${c.team}:${normKey(c.player)}`;
            if (usedPlayer.has(pk)) continue;
            if ((teamCnt[c.team] || 0) >= 4) continue;
            usedPlayer.add(pk);
            teamCnt[c.team] = (teamCnt[c.team] || 0) + 1;
            picked.push(c);
        }

        const lgE = (typeof root.getLeagueEngine === "function") ? root.getLeagueEngine(g.league) : null;
        const mlFn = (gap) => (lgE && typeof lgE.mlWinProb === "function") ? lgE.mlWinProb(gap) : (typeof root.calcPointGapWinProb === "function" ? root.calcPointGapWinProb(gap) : normCdf(gap / 10.5));
        const homeMlPct = Number((mlFn(-targetHomeSpread) * 100).toFixed(1));

        return {
            sport: "football",
            league: g.league || "NFL",
            anchorLabel,
            homeTeam: homeCode,
            awayTeam: awayCode,
            targetHomeSpread: Number(Number(targetHomeSpread).toFixed(1)),
            targetTotal: Number(Number(targetTotal).toFixed(1)),
            score,
            winnerTeam: score.homePts >= score.awayPts ? homeCode : awayCode,
            homeMlPct,
            awayMlPct: Number((100 - homeMlPct).toFixed(1)),
            archetype,
            splitLine: `${awayCode} ${awaySc.passSharePct}% Pass / ${homeCode} ${homeSc.passSharePct}% Pass`,
            bullets: bullets.slice(0, 3),
            props: picked,
            allAuditProps: propCandidates,
            regime: fbRegime,
            calSummary: calSumFb
        };
    }

    // =========================================================================
    // 4. MEN'S CBB GAME-SCRIPT & CORRELATED PROP ENGINE (NCAAB)
    // =========================================================================
    function buildHoopsGameScript(g, targetHomeSpread, targetTotal, anchorLabel = "DIXPIX", calibration = null) {
        const homeCode = g.homeTeam || "HOME";
        const awayCode = g.awayTeam || "AWAY";
        const homeTel = g.homeTel || {};
        const awayTel = g.awayTel || {};
        const m7 = g.m7 || {};
        const m12 = g.m12 || {};
        const m13 = g.m13Details || {};

        const score = snapHoopsFinalScore(targetHomeSpread, targetTotal);
        const homePts = score.rawHomePts;
        const awayPts = score.rawAwayPts;
        const absMargin = Math.abs(score.homePts - score.awayPts);
        const isBlowout = (absMargin >= 16);
        const isTightCloser = (absMargin <= 5);
        const isUpTempo = (score.snappedTotal >= 152);
        const isGrind = (score.snappedTotal <= 134);
        const sightDrag = (m7.sightlineType === "dome") ? 0.90 : (m7.sightlineType === "ballroom" ? 0.92 : 1.0);
        const bbRegime = isBlowout ? "blowout" : (isUpTempo ? "uptempo" : (isGrind ? "grind" : "close"));
        const calBlowStarter = getLearnedSlope(calibration, "NCAAB", "blowout_starter_mult", 0.90, 0.78, 0.98);
        const calBlowBench   = getLearnedSlope(calibration, "NCAAB", "blowout_bench_mult", 1.22, 1.08, 1.38);
        const calCbbPts = getLearnedMult(calibration, "NCAAB", "cbb_pts", bbRegime);
        const calCbbReb = getLearnedMult(calibration, "NCAAB", "cbb_reb", bbRegime);
        const calCbbAst = getLearnedMult(calibration, "NCAAB", "cbb_ast", bbRegime);
        const calCbbTpm = getLearnedMult(calibration, "NCAAB", "cbb_tpm", bbRegime);
        const calSumBb  = getActiveCalibrationSummary("ncaab", "NCAAB", calibration);

        const fmtPctDeltaH = (mult) => {
            const p = Math.round((Number(mult || 1.0) - 1.0) * 100);
            return `${p >= 0 ? "+" : ""}${p}%`;
        };

        function projectHoopsTeam(teamCode, oppCode, tel, oppTel, impliedPts, teamMargin, isHome) {
            const roster = extractHoopsTeamPlayers(teamCode, tel);
            const poolN = Number(oppTel.def_pool_size || 364);
            const sumRosterPpg = roster.reduce((s, p) => s + Number(p.ppg || 0), 0);
            const baseTeamPts = clamp(sumRosterPpg > 40 ? sumRosterPpg : Number(tel.adj_o || 105) * 0.68, 56, 96);
            const scoringFactor = clamp(impliedPts / baseTeamPts, 0.72, 1.36);

            // Stage 3: Team Offense vs Opponent Defense macro multiplier
            const adjO = Number(tel.adj_o || 105.5);
            const oppAdjD = Number(oppTel.adj_d || 105.5);
            const oppDefRank = (oppTel.def_rank !== undefined && oppTel.def_rank !== null)
                ? Math.round(Number(oppTel.def_rank))
                : Math.max(1, Math.min(poolN, Math.round(clamp(0.50 + (oppAdjD - 105.5) / 18.0, 0.03, 0.97) * poolN)));
            const oppDefSoft = clamp((oppDefRank - (poolN / 2.0)) / (poolN / 2.0), -1.0, 1.0);
            const fOffVsDef = clamp(Math.pow((adjO / 105.5) * (oppAdjD / 105.5), 0.36), 0.88, 1.15);

            // Stage 2: Opponent Defensive Scheme & Positional Matchup
            const oppDreb = Number(oppTel.dreb_pct || 71.0);
            const oppBlk = Number(oppTel.blk_pct || 9.0);
            const oppStl = Number(oppTel.stl_pct || 9.2);
            const oppPress = Boolean(oppTel.is_pressure_def || oppTel.def_style === "PRESSURE");
            const oppZone = Boolean(oppTel.is_zone_def || oppTel.def_style === "ZONE_SHELL");
            const vsPress = Number(tel.vs_press || 0);
            const vsZone = Number(tel.vs_zone || 0);
            const rebMult = clamp(1.0 + ((71.0 - oppDreb) * 0.015) + ((impliedPts - baseTeamPts) * 0.004), 0.85, 1.20);
            const astMult = clamp(scoringFactor * (oppZone ? 1.09 : (oppPress ? 0.93 : 1.0)), 0.78, 1.28);
            const cftPct = Number(isHome ? (m12.homeClutchFtPct || tel.ft_pct || 72) : (m12.awayClutchFtPct || tel.ft_pct || 72));
            const closerFtBoost = (isTightCloser && cftPct >= 75) ? 1.06 : 1.0;
            const threeRatePct = Math.round(Number(tel.three_pt_rate || 36.0));
            const defSchemeTag = oppZone ? "Zone" : (oppPress ? "Press" : "Man");

            const projected = roster.map((p, idx) => {
                const isStarter = p.starter !== undefined ? Boolean(p.starter) : (idx < 5);
                const posU = String(p.pos || "G/F").toUpperCase();
                const isGuard = posU.includes("G") || Number(p.apg || 0) >= 2.8;
                const isBig = posU.includes("C") || posU === "F" || Number(p.rpg || 0) >= 6.2;

                // Stage 1: Fib-5 [13,8,5,3,2] recent form vs opponent def rank
                const rawF5 = Number(p.fib5_form_ratio !== undefined
                    ? p.fib5_form_ratio
                    : ((p.fib5_ppg && p.ppg > 2) ? (p.fib5_ppg / p.ppg) : ((p.l3_ppg && p.ppg > 2) ? (p.l3_ppg / p.ppg) : 1.0)));
                const fibForm = clamp(1.0 + (rawF5 - 1.0) * 0.52, 0.85, 1.18);
                const fStage1 = clamp(fibForm * clamp(1.0 + oppDefSoft * 0.065, 0.93, 1.08), 0.83, 1.22);

                // Stage 2: Player role vs Defensive scheme (Guards vs Press/Zone; Bigs vs Rim Blk%/Glass)
                let fPvsD = 1.0;
                if (isGuard) {
                    if (oppPress) fPvsD *= clamp(0.95 + (vsPress * 0.012) - ((oppStl - 9.2) * 0.012), 0.88, 1.08);
                    else if (oppZone) fPvsD *= clamp(1.03 + (vsZone * 0.012), 0.94, 1.12);
                } else if (isBig) {
                    fPvsD *= clamp(1.0 - ((oppBlk - 9.0) * 0.014) + ((71.0 - oppDreb) * 0.010), 0.88, 1.12);
                }
                fPvsD = clamp(fPvsD, 0.88, 1.14);

                // Stage 4: Slider Margin/Pace Script Elasticity (blowout starter trim vs tight closer 35+m)
                const minMult = isBlowout
                    ? (isStarter ? calBlowStarter : calBlowBench)
                    : (isTightCloser ? (isStarter ? 1.06 : 0.88) : 1.0);
                const ptsMult = clamp(fStage1 * fPvsD * Math.pow(fOffVsDef, 0.45) * scoringFactor * minMult * (idx === 0 ? closerFtBoost : 1.0), 0.65, 1.48);

                const projPts = Number(clamp((p.ppg || 10) * ptsMult * calCbbPts, 2.5, 38.0).toFixed(1));
                const projReb = Number(clamp((p.rpg || 4) * rebMult * Math.pow(fStage1, 0.35) * minMult * calCbbReb, 0.8, 18.0).toFixed(1));
                const projAst = Number(clamp((p.apg || 2) * astMult * Math.pow(fPvsD, 0.55) * minMult * calCbbAst, 0.5, 13.5).toFixed(1));
                const tpmBase = Number(p.tpm_pg || 1.2);
                const proj3pm = Number(clamp(tpmBase * Math.pow(ptsMult, 0.85) * sightDrag * (oppZone ? 1.10 : 1.0) * calCbbTpm, 0.2, 7.0).toFixed(1));
                const stageSummary = `Fib5 ${fmtPctDeltaH(fibForm)} · vs #${oppDefRank} ${defSchemeTag}D ${fmtPctDeltaH(fPvsD)} · O/D ${fmtPctDeltaH(fOffVsDef)} · ${threeRatePct}% 3PA`;
                return {
                    team: teamCode, opp: oppCode, isStarter, idx, player: p,
                    projPts, projReb, projAst, proj3pm,
                    projPra: Number((projPts + projReb + projAst).toFixed(1)),
                    minMult, scoringFactor, oppZone, oppPress, stageSummary
                };
            });

            // Conservation check: gently reconcile Top-8 scoring sum toward team's implied score
            const sumProjPts = projected.reduce((s, x) => s + x.projPts, 0);
            if (sumProjPts > 30) {
                const targetPool = impliedPts * 0.94;
                const cRatio = clamp(targetPool / sumProjPts, 0.86, 1.15);
                projected.forEach(x => {
                    x.projPts = Number((x.projPts * cRatio).toFixed(1));
                    x.projPra = Number((x.projPts + x.projReb + x.projAst).toFixed(1));
                });
            }

            return {
                teamCode, oppCode, impliedPts, teamMargin, scoringFactor,
                cftPct, oppZone, oppPress,
                star: projected[0] || null,
                second: projected[1] || null,
                sixthMan: projected.find(x => !x.isStarter) || null,
                topReb: [...projected].sort((a, b) => b.projReb - a.projReb)[0] || null,
                topAst: [...projected].sort((a, b) => b.projAst - a.projAst)[0] || null,
                projected
            };
        }

        const homeSc = projectHoopsTeam(homeCode, awayCode, homeTel, awayTel, homePts, score.homePts - score.awayPts, true);
        const awaySc = projectHoopsTeam(awayCode, homeCode, awayTel, homeTel, awayPts, score.awayPts - score.homePts, false);
        const winner = score.homePts >= score.awayPts ? homeSc : awaySc;
        const loser = score.homePts >= score.awayPts ? awaySc : homeSc;

        let archetype = "Balanced Conference Clash";
        if (isBlowout) archetype = `${winner.teamCode} Blowout · Bench Run`;
        else if (isTightCloser) archetype = "Tight 2H Free-Throw Closer";
        else if (isUpTempo) archetype = "Up-Tempo Transition Track Meet";
        else if (isGrind || m7.sightlineType === "dome") archetype = "Half-Court Defensive Grind";
        else archetype = `${winner.teamCode} Controlled Margin`;

        const wStar = winner.star ? winner.star.player.name : `${winner.teamCode} lead scorer`;
        const lStar = loser.star ? loser.star.player.name : `${loser.teamCode} lead scorer`;
        const wReb = winner.topReb ? winner.topReb.player.name : `${winner.teamCode} frontcourt`;
        const bullets = [];

        if (isBlowout) {
            bullets.push(`${winner.teamCode} opens a double-digit cushion behind ${wStar} (${winner.star ? winner.star.projPts.toFixed(1) : "17.5"} pts) before trimming starter minutes late — opening extra 2H run for ${winner.sixthMan ? winner.sixthMan.player.name : "the bench rotation"}.`);
            bullets.push(`Trailing by ${absMargin} pulls ${loser.teamCode} into faster desperation possessions, suppressing efficiency for ${lStar} (${loser.star ? loser.star.projPts.toFixed(1) : "14.5"} pts) while garbage-time bench minutes climb.`);
        } else if (isTightCloser) {
            bullets.push(`One-to-two possession battle (${score.awayPts}–${score.homePts}) extends starters to 35+ minutes: ${wStar} (${winner.star ? winner.star.projPts.toFixed(1) : "18.0"} pts) and ${lStar} (${loser.star ? loser.star.projPts.toFixed(1) : "16.5"} pts) carry heavy late usage.`);
            bullets.push(`Clutch FT execution decides the final 2 minutes (${winner.teamCode} ${winner.cftPct.toFixed(0)}% vs. ${loser.teamCode} ${loser.cftPct.toFixed(0)}% Clutch FT), boosting primary ball-handler PTS & PRA overs.`);
        } else if (isUpTempo) {
            bullets.push(`High-possession script (${score.snappedTotal} pts) fuels transition looks for ${wStar} (${winner.star ? winner.star.projPts.toFixed(1) : "19.0"} pts) and ${winner.topAst ? winner.topAst.player.name : `${winner.teamCode} PG`} (${winner.topAst ? winner.topAst.projAst.toFixed(1) : "5.2"} ast).`);
            bullets.push(`${loser.teamCode} keeps up the pace via ${lStar} (${loser.star ? loser.star.projPts.toFixed(1) : "16.5"} pts), creating clean PTS + 3PM + AST over volume on both benches.`);
        } else {
            bullets.push(`${winner.teamCode} dictates tempo (${score.awayPts}–${score.homePts}) with ${wStar} (${winner.star ? winner.star.projPts.toFixed(1) : "16.5"} pts) and ${wReb} (${winner.topReb ? winner.topReb.projReb.toFixed(1) : "7.5"} reb) controlling second-chance glass.`);
            bullets.push(`${loser.teamCode} leans on ${lStar} (${loser.star ? loser.star.projPts.toFixed(1) : "14.5"} pts) against ${winner.teamCode}'s ${String((winner === homeSc ? homeTel.def_style : awayTel.def_style) || "BALANCED")} defensive shell.`);
        }

        const extraBits = [];
        if (m7.sightlineType === "dome" || m7.sightlineType === "ballroom") extraBits.push(`M7 ${m7.sightlineType.toUpperCase()} sightlines trim perimeter 3PM`);
        if (Math.abs(Number(m13.netGlassHomePts || 0)) >= 0.4) extraBits.push(`M13 Glass favors ${Number(m13.netGlassHomePts) >= 0 ? homeCode : awayCode} rebounding overs`);
        if (homeSc.oppZone || awaySc.oppZone) extraBits.push("Zone-shell matchup boosts perimeter 3PM & assist volume");
        bullets.push(extraBits.length ? `${extraBits.slice(0, 2).join(" · ")}.` : `Active Top-8 rotation verified — correlated player props align directly with the ${score.awayPts}–${score.homePts} hardwood script.`);

        // Correlated CBB player props
        const propCandidates = [];
        const addCbbProp = (team, playerObj, marketKey, marketLabel, baseMean, projMean, sigma2, reasonTag, isCount = false, stageSummary = "") => {
            const bp = (playerObj.book_props && playerObj.book_props[marketKey]) || null;
            const hasBook = Boolean(bp && bp.line !== undefined && bp.line !== null);
            const line = hasBook ? Number(bp.line) : roundHalf(baseMean, isCount ? 1.5 : 5.5);
            const overProb = isCount
                ? poissonAtLeast(projMean, Math.ceil(line))
                : gammaOverProb(projMean, sigma2, line);
            const dir = projMean >= line ? "O" : "U";
            const hitProb = dir === "U" ? (1.0 - overProb) : overProb;
            const odds = hasBook
                ? (dir === "U" ? Number(bp.under_odds || -110) : Number(bp.over_odds || -110))
                : -110;
            const edgeRatio = Math.abs(projMean - line) / Math.max(1.8, line);
            const scoreVal = (hitProb * 100) + (edgeRatio * 26) + (hasBook ? 6 : 0) + (playerObj.vacated_boost ? 3.5 : 0);

            propCandidates.push({
                id: `${g.gameId}_${anchorLabel}_${team}_${normKey(playerObj.name)}_${marketKey}_${dir}`.replace(/\s+/g, "_"),
                team,
                pos: playerObj.slot || playerObj.pos || "G/F",
                player: playerObj.name,
                marketKey,
                marketLabel,
                direction: dir,
                line,
                lineStr: `${dir} ${line.toFixed(1)} ${marketLabel}`,
                projStr: `${Number(projMean).toFixed(1)}`,
                projNum: Number(projMean),
                hitPct: Number((hitProb * 100).toFixed(1)),
                odds,
                hasBookLine: hasBook,
                bookName: hasBook ? bp.book : "Live Stat Base",
                reasonTag,
                stageSummary,
                convictionScore: scoreVal
            });
        };

        [homeSc, awaySc].forEach(ts => {
            ts.projected.slice(0, 6).forEach((sp, i) => {
                const p = sp.player;
                const pTag = isBlowout && !sp.isStarter
                    ? "Blowout Bench Boost"
                    : (isBlowout && sp.isStarter && sp.projPts < p.ppg
                        ? "Blowout Min Trim"
                        : (isTightCloser && i < 2 ? "Tight Clutch Mins" : (p.vacated_boost ? "Vacated Usage" : (isUpTempo ? "Up-Tempo Pace" : (isGrind ? "Slow-Grind Script" : "Core Scoring Role")))));
                if ((p.ppg || 0) >= 8.0 || (!sp.isStarter && isBlowout && (p.ppg || 0) >= 5.5)) {
                    addCbbProp(ts.teamCode, p, "player_points", "Pts", p.ppg, sp.projPts, p.var_pts || 24, pTag, false, sp.stageSummary);
                }
                if ((p.rpg || 0) >= 5.2 && i < 5) {
                    addCbbProp(ts.teamCode, p, "player_rebounds", "Reb", p.rpg, sp.projReb, Math.max(4.5, p.rpg * 1.1), "M13 Glass Control", true, sp.stageSummary);
                }
                if ((p.apg || 0) >= 3.4 && i < 4) {
                    addCbbProp(ts.teamCode, p, "player_assists", "Ast", p.apg, sp.projAst, Math.max(3.5, p.apg * 1.05), ts.oppZone ? "Zone-Buster Playmaking" : "Primary Facilitator", true, sp.stageSummary);
                }
                if ((p.tpm_pg || 0) >= 1.8 && i < 4) {
                    addCbbProp(ts.teamCode, p, "player_threes", "3PM", p.tpm_pg, sp.proj3pm, Math.max(2.0, p.tpm_pg), sightDrag < 1 ? "M7 Dome/Ballroom Cap" : (ts.oppZone ? "Zone Perimeter Look" : "3PT Volume"), true, sp.stageSummary);
                }
            });
        });

        propCandidates.sort((a, b) => b.convictionScore - a.convictionScore);
        const picked = [];
        const usedP = new Set();
        const teamCnt = { [homeCode]: 0, [awayCode]: 0 };
        for (let i = 0; i < propCandidates.length && picked.length < 6; i++) {
            const c = propCandidates[i];
            const pk = `${c.team}:${normKey(c.player)}`;
            if (usedP.has(pk)) continue;
            if ((teamCnt[c.team] || 0) >= 4) continue;
            usedP.add(pk);
            teamCnt[c.team] = (teamCnt[c.team] || 0) + 1;
            picked.push(c);
        }

        const mlProb = 1.0 / (1.0 + Math.exp(0.140 * targetHomeSpread));
        const homeMlPct = Number((clamp(mlProb, 0.01, 0.99) * 100).toFixed(1));

        return {
            sport: "ncaab",
            league: "NCAAB",
            anchorLabel,
            homeTeam: homeCode,
            awayTeam: awayCode,
            targetHomeSpread: Number(Number(targetHomeSpread).toFixed(1)),
            targetTotal: Number(Number(targetTotal).toFixed(1)),
            score,
            winnerTeam: score.homePts >= score.awayPts ? homeCode : awayCode,
            homeMlPct,
            awayMlPct: Number((100 - homeMlPct).toFixed(1)),
            archetype,
            splitLine: `${isBlowout ? "Bench-Heavy 2H" : (isTightCloser ? "35+ Min Starters" : "Standard Rotation")} · ${score.snappedTotal} Proj Pts`,
            bullets: bullets.slice(0, 3),
            props: picked,
            allAuditProps: propCandidates,
            regime: bbRegime,
            calSummary: calSumBb
        };
    }

    // =========================================================================
    // 5. UNIFIED SIDE-BY-SIDE COMPARISON BUNDLE (DIXPIX vs VEGAS + CUSTOM)
    // =========================================================================
    function buildComparisonBundle(gameRecord, sport, customState, calibration = null) {
        const isHoops = (sport === "ncaab");
        const st = customState || { anchor: "dixpix", spreadDelta: 0.0, totalDelta: 0.0 };
        const anchor = (st.anchor === "vegas") ? "vegas" : "dixpix";
        const spDelta = Number(st.spreadDelta || 0.0);
        const totDelta = Number(st.totalDelta || 0.0);
        const isCustom = (Math.abs(spDelta) >= 0.05 || Math.abs(totDelta) >= 0.05);

        const dpHomeSp = Number((gameRecord.m9Bd && gameRecord.m9Bd.fairHomeSpread !== undefined)
            ? gameRecord.m9Bd.fairHomeSpread
            : (gameRecord.m9Base ? gameRecord.m9Base.fairHomeSpread : 0));
        const dpTotal = Number(gameRecord.baseTelemetryTotal !== undefined ? gameRecord.baseTelemetryTotal : (isHoops ? 144.5 : 44.5));
        const vgHomeSp = Number(gameRecord.vegasHomeSpread !== undefined ? gameRecord.vegasHomeSpread : dpHomeSp);
        const vgTotal = Number(gameRecord.vegasTotalLine !== undefined ? gameRecord.vegasTotalLine : dpTotal);

        const fn = isHoops ? buildHoopsGameScript : buildFootballGameScript;
        const dixpix = fn(gameRecord, dpHomeSp, dpTotal, "DIXPIX", calibration);
        const vegas = fn(gameRecord, vgHomeSp, vgTotal, "VEGAS", calibration);

        const baseSp = (anchor === "vegas") ? vgHomeSp : dpHomeSp;
        const baseTot = (anchor === "vegas") ? vgTotal : dpTotal;
        const simHomeSp = clamp(baseSp + spDelta, -40, 40);
        const simTotal = clamp(baseTot + totDelta, isHoops ? 98 : 18, isHoops ? 210 : 95);
        const custom = isCustom ? fn(gameRecord, simHomeSp, simTotal, "CUSTOM", calibration) : null;

        return {
            sport: isHoops ? "ncaab" : "football",
            gameId: gameRecord.gameId,
            anchor,
            spreadDelta: spDelta,
            totalDelta: totDelta,
            isCustom,
            dixpix,
            vegas,
            custom,
            active: custom || (anchor === "vegas" ? vegas : dixpix)
        };
    }

    root.DixPixDaVinciEngine = {
        version: "v1.2_4stage_fib5_autotuned_davinci",
        snapFootballFinalScore,
        snapHoopsFinalScore,
        buildFootballGameScript,
        buildHoopsGameScript,
        buildComparisonBundle,
        getActiveCalibrationSummary,
        gradeScriptAgainstActualBox
    };
})(typeof window !== "undefined" ? window : globalThis);
