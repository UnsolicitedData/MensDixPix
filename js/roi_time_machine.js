/**
 * DIXPIX — CROSS-SPORT ROI TIME MACHINE & REPLAY SLIP (v1.4 · ZERO-EMOJI WIN98 MATTE PALETTE + NFL/NCAAF/CBB TOP-BAR SYNC + UNIFIED 6-PACK + WIN97 TERMINAL EDITION + LOW-CPU OBSERVER)
 * Zero-dependency drop-in module:
 *  - Zero modifications to math_engine.js, app_controller.js, or scrapers
 *  - Auto-hydrates ./data.json (NFL/NCAAF) + ./hoops_data.json (NCAAB)
 *  - Dedicated "ROI Time Machine" tab + Cross-Sport Replay Slip Drawer
 *  - Auto-injects [+ Replay] buttons onto graded Football & Men's CBB Ledger rows
 *  - Zero emojis + optional safe post-render Win97 emoji scrubber for existing views
 */
(function () {
  "use strict";

  // Flip to false if you want emojis left untouched on the existing Football/CBB tabs
  const CLEAN_WIN97_STRIP_SITE_EMOJIS = true;

  const STORAGE_KEY_SLIP = "dixpix_roi_replay_slip_v1";
  const PROD_FB_MIN_WEEK = 14;
  const BLUE_BALLS_CAP = 3.0;

  // =========================================================================
  // 1. PURE FINANCIAL & COMBINATORICS ENGINE (window.DixPixRoiEngine)
  // =========================================================================
  function americanToDecimal(odds) {
    const o = Number(odds);
    if (!Number.isFinite(o) || o === 0) return 1.9090909091;
    return o > 0 ? 1 + o / 100 : 1 + 100 / Math.abs(o);
  }

  // Guardrail #1: True Push = 1.0x refund/leg-drop; BLUE_BALLS = $0.00 real loss
  function settleLegDecimal(outcome, americanOdds) {
    const out = String(outcome || "").toUpperCase();
    if (out === "HIT" || out === "WIN") return americanToDecimal(americanOdds);
    if (out === "PUSH" || out === "VOID") return 1.0;
    return 0.0; // MISS and BLUE_BALLS settle at $0.00
  }

  function combinations(arr, k) {
    const res = [];
    function go(start, path) {
      if (path.length === k) {
        res.push(path.slice());
        return;
      }
      for (let i = start; i <= arr.length - (k - path.length); i++) {
        path.push(arr[i]);
        go(i + 1, path);
        path.pop();
      }
    }
    go(0, []);
    return res;
  }

  function getFullCoverMeta(n) {
    if (n <= 1) return { name: "Single", sizes: [1] };
    if (n === 2) return { name: "2-Leg Double", sizes: [2] };
    if (n === 3) return { name: "Trixie (4 Bets)", sizes: [2, 3] };
    if (n === 4) return { name: "Yankee (11 Bets)", sizes: [2, 3, 4] };
    if (n === 5) return { name: "Super Yankee (26 Bets)", sizes: [2, 3, 4, 5] };
    if (n === 6) return { name: "Heinz 57 (57 Bets)", sizes: [2, 3, 4, 5, 6] };
    return { name: "2s & 3s Round Robin", sizes: [2, 3] };
  }

  function applyBoost(stake, rawReturn, boostPct) {
    const b = Number(boostPct || 0);
    if (b <= 0 || rawReturn <= stake) return rawReturn;
    const profit = rawReturn - stake;
    return stake + profit * (1 + b / 100);
  }

  function gradeSingleWindowSlip(legs, totalStake, betType, boostPct) {
    const stake = Math.max(0, Number(totalStake || 0));
    const n = legs.length;
    if (n === 0 || stake <= 0) {
      return {
        betType, label: "Empty", stake: 0, returned: 0, net: 0, roiPct: 0,
        combosTotal: 0, combosWon: 0, combosPushed: 0, legResults: []
      };
    }

    const mults = legs.map(l => settleLegDecimal(l.outcome, l.odds));

    if (betType === "straight" || (n === 1 && betType !== "parlay")) {
      const perLeg = stake / n;
      let totalRet = 0;
      let won = 0, pushed = 0;
      mults.forEach(m => {
        const ret = applyBoost(perLeg, perLeg * m, boostPct);
        totalRet += ret;
        if (m > 1.0001) won++;
        else if (Math.abs(m - 1.0) < 0.0001) pushed++;
      });
      const net = totalRet - stake;
      return {
        betType: "straight",
        label: n === 1 ? "Single" : `Straight (${n} Bets)`,
        stake, returned: totalRet, net,
        roiPct: stake > 0 ? (net / stake) * 100 : 0,
        combosTotal: n, combosWon: won, combosPushed: pushed
      };
    }

    if (betType === "parlay" || n === 1) {
      let prod = 1.0;
      let anyLoss = false;
      let activeNonPush = 0;
      mults.forEach(m => {
        if (m === 0) anyLoss = true;
        else {
          prod *= m;
          if (m > 1.0001) activeNonPush++;
        }
      });
      const rawRet = anyLoss ? 0 : stake * prod;
      const totalRet = anyLoss ? 0 : applyBoost(stake, rawRet, boostPct);
      const net = totalRet - stake;
      const pushCount = legs.filter(l => l.outcome === "PUSH").length;
      const parlayLabel = pushCount > 0 && !anyLoss && activeNonPush > 0
        ? `${n}-Leg Parlay (${activeNonPush}L after ${pushCount}P)`
        : `${n}-Leg Parlay`;
      return {
        betType: "parlay",
        label: parlayLabel,
        stake, returned: totalRet, net,
        roiPct: stake > 0 ? (net / stake) * 100 : 0,
        combosTotal: 1,
        combosWon: (!anyLoss && prod > 1.0001) ? 1 : 0,
        combosPushed: (!anyLoss && Math.abs(prod - 1.0) < 0.0001) ? 1 : 0
      };
    }

    // Full-Cover Round Robin (caps cleanly at 12 legs for instant browser math)
    const rrLegs = legs.slice(0, 12);
    const meta = getFullCoverMeta(rrLegs.length);
    const allCombos = [];
    meta.sizes.forEach(sz => {
      combinations(rrLegs, sz).forEach(c => allCombos.push(c));
    });

    const perCombo = stake / allCombos.length;
    let totalRet = 0, won = 0, pushed = 0;
    allCombos.forEach(combo => {
      let prod = 1.0;
      let lost = false;
      for (let i = 0; i < combo.length; i++) {
        const m = settleLegDecimal(combo[i].outcome, combo[i].odds);
        if (m === 0) { lost = true; break; }
        prod *= m;
      }
      if (!lost) {
        const ret = applyBoost(perCombo, perCombo * prod, boostPct);
        totalRet += ret;
        if (prod > 1.0001) won++;
        else if (Math.abs(prod - 1.0) < 0.0001) pushed++;
      }
    });

    const net = totalRet - stake;
    return {
      betType: "round_robin",
      label: meta.name,
      stake, returned: totalRet, net,
      roiPct: stake > 0 ? (net / stake) * 100 : 0,
      combosTotal: allCombos.length,
      combosWon: won,
      combosPushed: pushed
    };
  }

  function gradeHistoricalSlip(legs, totalStake, betType, boostPct, chainChronologically) {
    const stake = Math.max(0, Number(totalStake || 0));
    if (!Array.isArray(legs) || legs.length === 0) {
      return gradeSingleWindowSlip([], stake, betType, boostPct);
    }

    if (!chainChronologically) {
      return gradeSingleWindowSlip(legs, stake, betType, boostPct);
    }

    // Group chronologically by slate date and roll payouts window-by-window
    const byDate = new Map();
    const sorted = legs.slice().sort((a, b) => (a.commenceMs || 0) - (b.commenceMs || 0));
    sorted.forEach(l => {
      const d = l.dateIso || "Unknown";
      if (!byDate.has(d)) byDate.set(d, []);
      byDate.get(d).push(l);
    });

    const dates = Array.from(byDate.keys()).sort();
    if (dates.length <= 1) {
      return gradeSingleWindowSlip(sorted, stake, betType, boostPct);
    }

    let bankroll = stake;
    let totalCombos = 0, totalWon = 0, totalPushed = 0;
    let busted = false, bustDate = "";
    const windows = [];

    for (let i = 0; i < dates.length; i++) {
      const d = dates[i];
      if (bankroll <= 0.005) {
        busted = true;
        if (!bustDate) bustDate = d;
        windows.push({ date: d, stake: 0, returned: 0, endBalance: 0, legs: byDate.get(d).length });
        continue;
      }
      const res = gradeSingleWindowSlip(byDate.get(d), bankroll, betType, boostPct);
      totalCombos += res.combosTotal;
      totalWon += res.combosWon;
      totalPushed += res.combosPushed;
      bankroll = res.returned;
      if (bankroll <= 0.005) {
        bankroll = 0;
        busted = true;
        bustDate = d;
      }
      windows.push({ date: d, stake: res.stake, returned: res.returned, endBalance: bankroll, legs: byDate.get(d).length });
    }

    const net = bankroll - stake;
    return {
      betType,
      label: `${dates.length}-Day Chained ${betType === "round_robin" ? "RR" : (betType === "parlay" ? "Parlay" : "Straights")}`,
      stake, returned: bankroll, net,
      roiPct: stake > 0 ? (net / stake) * 100 : 0,
      combosTotal: totalCombos, combosWon: totalWon, combosPushed: totalPushed,
      chained: true, busted, bustDate, windows
    };
  }

  function runTimeMachineBacktest(picks, config) {
    const startBal = Math.max(1, Number(config.startingStake || 50));
    const betType = config.betType || "round_robin"; // "straight" | "parlay" | "round_robin"
    const stakingMode = config.stakingMode || "compounding"; // "compounding" | "flat_slate" | "flat_pick"
    const riskPct = Math.max(1, Math.min(100, Number(config.riskPct || 25)));
    const boostPct = config.profitBoost ? 30 : 0;

    const byDate = new Map();
    const sorted = (picks || []).slice().sort((a, b) => (a.commenceMs || 0) - (b.commenceMs || 0));
    sorted.forEach(p => {
      const d = p.dateIso || "Unknown";
      if (!byDate.has(d)) byDate.set(d, []);
      byDate.get(d).push(p);
    });

    const dates = Array.from(byDate.keys()).sort();
    let balance = startBal;
    let peak = startBal;
    let maxDrawdownPct = 0;
    let totalRisked = 0;
    let busted = false;
    let bustDate = "";

    let hits = 0, misses = 0, pushes = 0, blueBalls = 0;
    const curve = [{
      label: "Start", date: "Start", balance: startBal,
      slateProfit: 0, risked: 0, picksCount: 0, hits: 0, misses: 0, pushes: 0, bb: 0
    }];

    for (let i = 0; i < dates.length; i++) {
      const d = dates[i];
      const dayPicks = byDate.get(d);
      let dh = 0, dm = 0, dp = 0, dbb = 0;
      dayPicks.forEach(p => {
        if (p.outcome === "HIT") { hits++; dh++; }
        else if (p.outcome === "PUSH") { pushes++; dp++; }
        else if (p.outcome === "BLUE_BALLS") { blueBalls++; dbb++; }
        else { misses++; dm++; }
      });

      if (stakingMode === "compounding" && busted) {
        curve.push({ label: d.slice(5), date: d, balance: 0, slateProfit: 0, risked: 0, picksCount: dayPicks.length, hits: dh, misses: dm, pushes: dp, bb: dbb, busted: true });
        continue;
      }

      let dayStake = 0;
      if (stakingMode === "compounding") {
        dayStake = balance * (riskPct / 100);
      } else if (stakingMode === "flat_pick") {
        dayStake = betType === "straight" ? startBal * dayPicks.length : startBal;
      } else {
        dayStake = startBal;
      }

      const ticketPicks = (betType === "round_robin" || betType === "parlay") ? dayPicks.slice(0, 6) : dayPicks;
      const res = gradeSingleWindowSlip(ticketPicks, dayStake, betType, boostPct);
      totalRisked += res.stake;
      const dayNet = res.returned - res.stake;

      if (stakingMode === "compounding") {
        balance = Math.max(0, balance + dayNet);
        if (balance <= 0.01) {
          balance = 0;
          busted = true;
          bustDate = d;
        }
      } else {
        balance = balance + dayNet;
      }

      if (balance > peak) peak = balance;
      if (peak > 0) {
        const dd = ((peak - Math.max(0, balance)) / peak) * 100;
        if (dd > maxDrawdownPct) maxDrawdownPct = dd;
      }

      curve.push({
        label: d.slice(5),
        date: d,
        balance: Number(balance.toFixed(2)),
        slateProfit: Number(dayNet.toFixed(2)),
        risked: Number(res.stake.toFixed(2)),
        picksCount: ticketPicks.length,
        hits: dh, misses: dm, pushes: dp, bb: dbb,
        busted: busted && bustDate === d
      });
    }

    const netProfit = balance - startBal;
    const roiPct = startBal > 0 ? (netProfit / startBal) * 100 : 0;
    const yieldPct = totalRisked > 0 ? (netProfit / totalRisked) * 100 : 0;

    return {
      startingBalance: startBal,
      endingBalance: Number(balance.toFixed(2)),
      netProfit: Number(netProfit.toFixed(2)),
      roiPct: Number(roiPct.toFixed(1)),
      totalRisked: Number(totalRisked.toFixed(2)),
      yieldPct: Number(yieldPct.toFixed(1)),
      peakBalance: Number(peak.toFixed(2)),
      maxDrawdownPct: Number(maxDrawdownPct.toFixed(1)),
      record: { hits, misses, pushes, blueBalls, total: hits + misses + pushes + blueBalls },
      busted, bustDate,
      slateCount: dates.length,
      curve
    };
  }

  // =========================================================================
  // 2. UNIFIED CROSS-SPORT LEDGER NORMALIZER (data.json + hoops_data.json)
  // =========================================================================
  function toEstDateIso(tsStr, fallback) {
    if (!tsStr) return fallback || "2026-12-15";
    const ms = Date.parse(tsStr);
    if (isNaN(ms)) return String(tsStr).slice(0, 10) || fallback || "2026-12-15";
    const est = new Date(ms - 5 * 60 * 60 * 1000);
    return est.toISOString().slice(0, 10);
  }

  function parseScorePair(scoreStr) {
    if (typeof scoreStr !== "string") return null;
    const m = scoreStr.match(/\s(\d+(?:\.\d+)?)\s*[-–]\s*[A-Za-z0-9.&'()]+\s+(\d+(?:\.\d+)?)/);
    if (!m) return null;
    return { away: Number(m[1]), home: Number(m[2]) };
  }

  function parseWeekNumber(entry) {
    if (!entry) return 0;
    if (entry.week && !isNaN(Number(entry.week))) return Number(entry.week);
    const lbl = String(entry.week_label || "");
    const m = lbl.match(/(\d+)/);
    if (m) return parseInt(m[1], 10);
    if (entry.commence_time) {
      const ms = Date.parse(entry.commence_time);
      if (!isNaN(ms)) {
        const w1 = Date.parse("2026-09-02T00:00:00Z");
        return Math.max(1, Math.min(22, Math.floor((ms - w1) / (7 * 86400000)) + 1));
      }
    }
    return 0;
  }

  function cleanCode(raw) {
    if (typeof window.cleanTeamCode === "function") return window.cleanTeamCode(raw);
    return String(raw || "").trim().toUpperCase();
  }

  function cleanText(raw) {
    let s = typeof window.cleanLabelCodes === "function" ? window.cleanLabelCodes(raw) : String(raw || "");
    return stripEmojisStr(s).trim();
  }

  function exactGradeFromScore(market, pickLabel, pickTeam, homeTeam, line, isUnder, scores, fallbackRes, missBy) {
    const fb = String(fallbackRes || "").toUpperCase();
    if (scores && !isNaN(scores.home) && !isNaN(scores.away)) {
      if (market === "spread" || market === "alt_spread") {
        const pt = cleanCode(pickTeam || "");
        const ht = cleanCode(homeTeam || "");
        const isHome = (pt && ht && pt === ht) || String(pickLabel || "").toUpperCase().startsWith(ht + " ");
        const teamMargin = isHome ? (scores.home - scores.away) : (scores.away - scores.home);
        const diff = Number((teamMargin + Number(line || 0)).toFixed(2));
        if (diff > 0) return { outcome: "HIT", missBy: 0 };
        if (diff === 0) return { outcome: "PUSH", missBy: 0 };
        const absDiff = Math.abs(diff);
        return { outcome: absDiff <= BLUE_BALLS_CAP ? "BLUE_BALLS" : "MISS", missBy: absDiff };
      }
      if (market === "total" || market === "alt_total") {
        const tot = scores.home + scores.away;
        const diff = Number((isUnder ? (Number(line) - tot) : (tot - Number(line))).toFixed(2));
        if (diff > 0) return { outcome: "HIT", missBy: 0 };
        if (diff === 0) return { outcome: "PUSH", missBy: 0 };
        const absDiff = Math.abs(diff);
        return { outcome: absDiff <= BLUE_BALLS_CAP ? "BLUE_BALLS" : "MISS", missBy: absDiff };
      }
      if (market === "moneyline") {
        if (scores.home === scores.away) return { outcome: "PUSH", missBy: 0 };
        const pt = cleanCode(pickTeam || "");
        const ht = cleanCode(homeTeam || "");
        const isHome = (pt && ht && pt === ht);
        const won = isHome ? (scores.home > scores.away) : (scores.away > scores.home);
        return { outcome: won ? "HIT" : "MISS", missBy: 0 };
      }
    }
    if (["HIT", "MISS", "BLUE_BALLS", "PUSH"].includes(fb)) {
      return { outcome: fb, missBy: Number(missBy || 0) };
    }
    return null;
  }

  function normalizeDixPixJson(fbJson, bbJson) {
    const picks = [];
    const seen = new Set();

    function ingestLedger(rawEntries, defaultSport) {
      if (!rawEntries || typeof rawEntries !== "object") return;
      const list = Array.isArray(rawEntries) ? rawEntries.map((e, i) => [e.game_id || `idx_${i}`, e]) : Object.entries(rawEntries);

      list.forEach(([archId, entry]) => {
        if (!entry || typeof entry !== "object") return;
        const rawLg = String(entry.league || defaultSport || "NFL").toUpperCase();
        const sport = rawLg === "NCAA" ? "NCAAF" : (rawLg === "CBB" ? "NCAAB" : rawLg);
        const isCbb = sport === "NCAAB";

        const rawParts = String(entry.matchup || "").split("@").map(s => s.trim());
        const awayCode = cleanCode(entry.away_team || rawParts[0] || "");
        const homeCode = cleanCode(entry.home_team || rawParts[1] || "");
        const matchup = (awayCode && homeCode) ? `${awayCode} @ ${homeCode}` : cleanText(entry.matchup || archId);
        const weekNum = isCbb ? 0 : parseWeekNumber(entry);
        const weekLabel = isCbb ? (entry.date_label || toEstDateIso(entry.commence_time)) : (entry.week_label || (weekNum ? `Week ${weekNum}` : "Archive"));
        const isLegacyBeta = !isCbb && weekNum > 0 && weekNum < PROD_FB_MIN_WEEK;
        const dateIso = entry.date_label || toEstDateIso(entry.commence_time, weekNum ? `2026-11-${String(Math.min(28, 1 + weekNum)).padStart(2, "0")}` : "2026-12-15");
        const commenceMs = Date.parse(entry.commence_time || `${dateIso}T18:00:00Z`) || 0;
        const scores = parseScorePair(entry.final_score);
        const isFinal = entry.status === "FINAL" || Boolean(scores);

        function pushPick(p) {
          const dedupKey = `${p.sport}|${p.dateIso}|${p.matchup}|${p.market}|${p.pickLabel}`;
          if (seen.has(dedupKey)) return;
          seen.add(dedupKey);
          picks.push(p);
        }

        // 1. SPREAD (+ 2-Key / Safe Cushion Alt)
        if (entry.spread_record) {
          const sr = entry.spread_record;
          const vLine = Number(sr.vegas_line !== undefined ? sr.vegas_line : (sr.vegas_closing_line || 0));
          const odds = Number(sr.odds || -110);
          const pickLabel = cleanText(sr.pick_label || sr.player || `${matchup} ${vLine > 0 ? "+" : ""}${vLine}`);
          const tier = String(sr.tier_badge || sr.tip_badge || "").toUpperCase() || (Number(sr.tip_ev_pct || 0) >= 10 ? "SMASH" : "TOO_CLOSE");
          const isDiv = Boolean(sr.divergence_quarantined || tier === "DIVERGENCE");
          const isTease = tier === "TOO_CLOSE" || tier === "TEASE";
          const convTier = String(sr.conv_tier || "").toUpperCase();
          const grade = exactGradeFromScore("spread", pickLabel, sr.pick_team, homeCode, vLine, false, scores, sr.result_tip, sr.miss_by_pts);

          if ((isFinal || grade) && grade) {
            pushPick({
              id: `${sport}_${archId}_spread`,
              archId, sport, matchup, awayCode, homeCode,
              dateIso, commenceMs, weekNum, weekLabel, isLegacyBeta,
              finalScore: entry.final_score || "FINAL",
              market: "spread",
              pickLabel,
              line: vLine,
              odds,
              evPct: Number(sr.tip_ev_pct || 0),
              winPct: Number(sr.tip_win_pct || 50),
              tier,
              convTier,
              convPriority: Number(sr.conv_priority || 0),
              flagshipSlot: String(sr.flagship_slot || ""),
              ironCitySlot: Number(sr.iron_city_slot || entry.iron_city_slot || 0),
              isSmash: tier === "SMASH" && !isDiv,
              isP1Elite: isCbb && (convTier === "TIER_A_X7" || convTier === "TIER_B_X10"),
              isTease, isDivergence: isDiv, isRawDog: false, isAltCushion: false,
              outcome: grade.outcome,
              missBy: grade.missBy
            });
          }

          // Alt / 2-Key / Safe Cushion entry
          const altLine = sr.key_alt_line !== undefined ? Number(sr.key_alt_line)
            : (sr.safe_floor_line !== undefined ? Number(sr.safe_floor_line) : null);
          const altLabel = cleanText(sr.safe_floor_label || sr.key_alt_label || (altLine !== null ? `Alt ${altLine > 0 ? "+" : ""}${altLine}` : ""));
          const altOdds = Number(sr.key_alt_odds || sr.safe_floor_odds || -185);
          const altGrade = (altLine !== null)
            ? exactGradeFromScore("alt_spread", pickLabel, sr.pick_team, homeCode, altLine, false, scores, sr.result_key_alt || sr.result_floor, 0)
            : (["HIT", "MISS", "BLUE_BALLS", "PUSH"].includes(String(sr.result_key_alt || sr.result_floor || "").toUpperCase())
                ? { outcome: String(sr.result_key_alt || sr.result_floor).toUpperCase(), missBy: 0 }
                : null);

          if ((isFinal || altGrade) && altGrade && altLabel && !isTease && !isDiv) {
            pushPick({
              id: `${sport}_${archId}_alt_spread`,
              archId, sport, matchup, awayCode, homeCode,
              dateIso, commenceMs, weekNum, weekLabel, isLegacyBeta,
              finalScore: entry.final_score || "FINAL",
              market: "alt_cushion",
              pickLabel: `${cleanCode(sr.pick_team || awayCode)} ${altLabel}`,
              line: altLine !== null ? altLine : vLine,
              odds: altOdds,
              evPct: Number(sr.key_alt_ev_pct || sr.tip_ev_pct || 0),
              winPct: Number(sr.safe_floor_win_pct || 72),
              tier: "ALT",
              convTier, convPriority: 0, flagshipSlot: "", ironCitySlot: 0,
              isSmash: false, isP1Elite: false, isTease: false, isDivergence: false, isRawDog: false, isAltCushion: true,
              outcome: altGrade.outcome,
              missBy: altGrade.missBy
            });
          }
        }

        // 2. TOTAL (+ Safe Total Alt)
        if (entry.total_record) {
          const tr = entry.total_record;
          const vLine = Number(tr.vegas_line !== undefined ? tr.vegas_line : (tr.vegas_closing_line || 0));
          const odds = Number(tr.odds || -110);
          const tipProj = Number(tr.tip_proj !== undefined ? tr.tip_proj : vLine);
          const pickLabel = cleanText(tr.pick_label || tr.player || `${matchup} Total`);
          const isUnder = /\(\s*U\b|\bU\s+\d|UNDER/i.test(pickLabel) || (tipProj < vLine);
          const tier = String(tr.tier_badge || tr.tip_badge || "").toUpperCase() || (Number(tr.tip_ev_pct || 0) >= 10 ? "SMASH" : "TOO_CLOSE");
          const isDiv = Boolean(tr.divergence_quarantined || tier === "DIVERGENCE");
          const isTease = tier === "TOO_CLOSE" || tier === "TEASE";
          const grade = exactGradeFromScore("total", pickLabel, "", homeCode, vLine, isUnder, scores, tr.result_tip, tr.miss_by_pts);

          if ((isFinal || grade) && grade) {
            pushPick({
              id: `${sport}_${archId}_total`,
              archId, sport, matchup, awayCode, homeCode,
              dateIso, commenceMs, weekNum, weekLabel, isLegacyBeta,
              finalScore: entry.final_score || "FINAL",
              market: "total",
              pickLabel,
              line: vLine,
              odds,
              evPct: Number(tr.tip_ev_pct || 0),
              winPct: Number(tr.tip_win_pct || 50),
              tier,
              convTier: String(tr.conv_tier || "").toUpperCase(),
              convPriority: Number(tr.conv_priority || 0),
              flagshipSlot: String(tr.flagship_slot || ""),
              ironCitySlot: Number(tr.iron_city_slot || 0),
              isSmash: tier === "SMASH" && !isDiv,
              isP1Elite: false, isTease, isDivergence: isDiv, isRawDog: false, isAltCushion: false,
              outcome: grade.outcome,
              missBy: grade.missBy
            });
          }

          const safeTotLine = tr.safe_total_line !== undefined ? Number(tr.safe_total_line) : null;
          const safeTotLbl = cleanText(tr.safe_total_label || tr.safe_floor_label || "");
          const safeTotOdds = Number(tr.safe_total_odds || -175);
          const safeGrade = (safeTotLine !== null)
            ? exactGradeFromScore("alt_total", pickLabel, "", homeCode, safeTotLine, isUnder, scores, tr.result_safe_total || tr.result_floor, 0)
            : (["HIT", "MISS", "BLUE_BALLS", "PUSH"].includes(String(tr.result_safe_total || tr.result_floor || "").toUpperCase())
                ? { outcome: String(tr.result_safe_total || tr.result_floor).toUpperCase(), missBy: 0 }
                : null);

          if ((isFinal || safeGrade) && safeGrade && safeTotLbl && !isTease && !isDiv) {
            pushPick({
              id: `${sport}_${archId}_alt_total`,
              archId, sport, matchup, awayCode, homeCode,
              dateIso, commenceMs, weekNum, weekLabel, isLegacyBeta,
              finalScore: entry.final_score || "FINAL",
              market: "alt_cushion",
              pickLabel: `${matchup} ${safeTotLbl}`,
              line: safeTotLine !== null ? safeTotLine : vLine,
              odds: safeTotOdds,
              evPct: Number(tr.tip_ev_pct || 0),
              winPct: Number(tr.safe_total_win_pct || 74),
              tier: "ALT",
              convTier: "", convPriority: 0, flagshipSlot: "", ironCitySlot: 0,
              isSmash: false, isP1Elite: false, isTease: false, isDivergence: false, isRawDog: false, isAltCushion: true,
              outcome: safeGrade.outcome,
              missBy: safeGrade.missBy
            });
          }
        }

        // 3. MONEYLINE (+ Raw Dogs)
        if (entry.ml_record) {
          const mr = entry.ml_record;
          const mlTeam = cleanCode(mr.pick_team || "");
          const mlOdds = (mr.ml_odds !== null && mr.ml_odds !== undefined && !isNaN(Number(mr.ml_odds)))
            ? Number(mr.ml_odds)
            : (mr.is_underdog ? 135 : -155);
          const isRawDog = Boolean(mr.is_underdog || mr.is_upset_pick || mlOdds > 0);
          const pickLabel = cleanText(mr.pick_label || `${mlTeam} ML (${mlOdds > 0 ? "+" : ""}${mlOdds})`);
          const grade = exactGradeFromScore("moneyline", pickLabel, mlTeam, homeCode, 0, false, scores, mr.result_tip, 0);

          if ((isFinal || grade) && grade && mlTeam) {
            pushPick({
              id: `${sport}_${archId}_ml`,
              archId, sport, matchup, awayCode, homeCode,
              dateIso, commenceMs, weekNum, weekLabel, isLegacyBeta,
              finalScore: entry.final_score || "FINAL",
              market: "moneyline",
              pickLabel,
              line: 0,
              odds: mlOdds,
              evPct: Number(mr.tip_ev_pct || 0),
              winPct: Number(mr.tip_win_pct || 50),
              tier: isRawDog ? "RAW_DOG" : "ML",
              convTier: "", convPriority: 0, flagshipSlot: "", ironCitySlot: 0,
              isSmash: false, isP1Elite: false, isTease: false, isDivergence: false,
              isRawDog, isAltCushion: false,
              outcome: grade.outcome,
              missBy: 0
            });
          }
        }
      });
    }

    // Merge permanent Football archive if defined in app_controller.js
    const fbEntries = Object.assign(
      {},
      (typeof PERMANENT_LEDGER_ARCHIVE !== "undefined" ? PERMANENT_LEDGER_ARCHIVE : {}),
      (fbJson && fbJson.historical_ledger && fbJson.historical_ledger.entries) || {}
    );
    const bbEntries = (bbJson && bbJson.historical_ledger && bbJson.historical_ledger.entries) || {};

    ingestLedger(fbEntries, "NFL");
    ingestLedger(bbEntries, "NCAAB");

    // Stamp Iron City 6-Pack per calendar date (cross-board best 6 non-tease Spread/Total plays, 1 per game)
    const byDate = new Map();
    picks.forEach(p => {
      if (p.market !== "spread" && p.market !== "total") return;
      if (p.isTease || p.isDivergence) return;
      if (!byDate.has(p.dateIso)) byDate.set(p.dateIso, []);
      byDate.get(p.dateIso).push(p);
    });

    byDate.forEach(dayList => {
      // Score each candidate for deterministic Iron City 6-Pack selection
      const ranked = dayList.slice().sort((a, b) => {
        const score = (x) => {
          if (x.ironCitySlot >= 1 && x.ironCitySlot <= 6) return 10000 - x.ironCitySlot * 100;
          let s = 0;
          if (x.flagshipSlot && x.flagshipSlot.includes("MÉNAGE")) s += 900;
          else if (x.flagshipSlot) s += 700;
          if (x.convTier === "TIER_A_X7") s += 850;
          else if (x.convTier === "TIER_B_X10") s += 750;
          if (x.isSmash) s += 500;
          return s + (x.evPct || 0);
        };
        return score(b) - score(a);
      });

      const usedGames = new Set();
      let slot = 1;
      for (let i = 0; i < ranked.length && slot <= 6; i++) {
        const cand = ranked[i];
        const gKey = `${cand.sport}|${cand.matchup}`;
        if (usedGames.has(gKey)) continue;
        usedGames.add(gKey);
        cand.isIronCity = true;
        if (!cand.ironCitySlot) cand.ironCitySlot = slot;
        slot++;
      }
    });

    picks.sort((a, b) => (a.commenceMs || 0) - (b.commenceMs || 0));
    return picks;
  }

  // =========================================================================
  // 3. STATE & PERSISTENCE
  // =========================================================================
  const RoiState = {
    hydrated: false,
    loading: false,
    fbCount: 0,
    bbCount: 0,
    pool: [],
    // Mode A controls
    startingStake: 50,
    betType: "round_robin",       // "straight" | "parlay" | "round_robin"
    stakingMode: "compounding",   // "compounding" | "flat_slate" | "flat_pick"
    riskPct: 25,
    profitBoost: false,
    includeLegacyBeta: false,
    startIdx: 0,
    endIdx: 0,
    dates: [],
    sportFilter: "ALL",           // "ALL" | "NFL" | "NCAAF" | "NCAAB"
    bucketFilter: "IRON_CITY",    // "ALL_ACTION" | "IRON_CITY" | "SMASH" | "P1_ELITE" | "ALT_CUSHION" | "RAW_DOGS"
    marketFilter: "ALL",          // "ALL" | "spread" | "total" | "moneyline" | "alt_cushion"
    searchQuery: "",
    // Mode B Replay Slip
    replayIds: new Set(),
    replayStake: 50,
    replayBoost: false,
    replayChain: false
  };

  function loadSavedSlip() {
    try {
      const raw = sessionStorage.getItem(STORAGE_KEY_SLIP);
      if (raw) {
        const arr = JSON.parse(raw);
        if (Array.isArray(arr)) RoiState.replayIds = new Set(arr);
      }
    } catch (_) {}
  }

  function saveSlip() {
    try {
      sessionStorage.setItem(STORAGE_KEY_SLIP, JSON.stringify(Array.from(RoiState.replayIds)));
    } catch (_) {}
  }

  // =========================================================================
  // 4. SAFE WIN97 EMOJI SCRUBBER (ZERO EFFECT ON LOGIC OR TOOLTIPS)
  // =========================================================================
  const EMOJI_RE = /[\u{1F000}-\u{1FAFF}\u{2300}-\u{23FF}\u{2600}-\u{26FF}\u{2700}-\u{2712}\u{2714}\u{2716}-\u{27BF}\u{2B00}-\u{2BFF}\u{1F1E6}-\u{1F1FF}][\u{FE0E}\u{FE0F}\u{200D}\u{1F3FB}-\u{1F3FF}]*/gu;
  const MOB_ICO_MAP = { picks: "PK", fivepack: "6P", weather: "WX", ledger: "LG", roi: "ROI", slip: "SL" };

  function stripEmojisStr(str) {
    if (!str) return "";
    let out = String(str);
    out = out.replace(/\u{1F512}\s*/gu, "LOCKED ");
    out = out.replace(/LOCKED\s+LOCKED/g, "LOCKED");
    out = out.replace(EMOJI_RE, "");
    out = out.replace(/\uFE0F/g, "");
    out = out.replace(/[ \t]{2,}/g, " ");
    return out;
  }

  let _scrubPending = false;
  let _scrubTimer = null;
  function scrubDomEmojis() {
    if (!CLEAN_WIN97_STRIP_SITE_EMOJIS) return;
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
    let node;
    while ((node = walker.nextNode())) {
      const parent = node.parentElement;
      if (!parent) continue;
      const tag = parent.tagName;
      if (tag === "SCRIPT" || tag === "STYLE" || tag === "TEXTAREA" || tag === "INPUT" || tag === "CODE") continue;
      if (parent.classList && parent.classList.contains("ico")) continue;
      const val = node.nodeValue;
      if (!val) continue;
      if (EMOJI_RE.test(val) || val.includes("\uFE0F")) {
        EMOJI_RE.lastIndex = 0;
        const cleaned = stripEmojisStr(val);
        if (cleaned !== val) node.nodeValue = cleaned;
      }
    }
    // Replace mobile bottom tab emojis with clean mono Win97 labels
    document.querySelectorAll(".mobile-tabbar .mob-tab").forEach(btn => {
      const ico = btn.querySelector(".ico");
      if (!ico) return;
      const v = btn.dataset.view || "slip";
      const code = MOB_ICO_MAP[v] || "TAB";
      if (ico.textContent !== code) {
        ico.textContent = code;
        ico.style.fontFamily = "var(--font-mono)";
        ico.style.fontSize = "10px";
        ico.style.fontWeight = "800";
        ico.style.letterSpacing = "0.04em";
      }
    });
  }

  function scheduleScrub() {
    if (!CLEAN_WIN97_STRIP_SITE_EMOJIS || _scrubPending) return;
    clearTimeout(_scrubTimer);
    _scrubTimer = setTimeout(() => {
      _scrubPending = true;
      requestAnimationFrame(() => {
        _scrubPending = false;
        scrubDomEmojis();
      });
    }, 120);
  }

  // =========================================================================
  // 5. WIN97-NATIVE SCOPED CSS INJECTION
  // =========================================================================
  function injectStyles() {
    if (document.getElementById("roi-tm-styles")) return;
    const css = `
      .roi-shell { display: flex; flex-direction: column; gap: 12px; }
      .roi-win {
        background: var(--bg-surface, #222222);
        border: 1px solid var(--w97-lo, #000000);
        box-shadow: var(--bevel-out, inset 1px 1px 0 #6e6e6e, inset -1px -1px 0 #000000);
        padding: 2px;
      }
      .roi-titlebar {
        display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
        padding: 7px 11px;
        background: var(--w97-title-grad, linear-gradient(90deg, #000080 0%, #0e3f96 100%));
        border-bottom: 1px solid var(--w97-lo, #050608);
        color: #f4f6fb;
        font-size: 12px; font-weight: 700; letter-spacing: 0.02em;
      }
      .roi-titlebar.amber {
        background: linear-gradient(90deg, #3b2d0c 0%, #5e4714 100%);
      }
      .roi-body { padding: 12px; display: flex; flex-direction: column; gap: 11px; }

      .roi-sentence {
        display: flex; align-items: center; flex-wrap: wrap; gap: 8px;
        background: var(--w97-well, #0c0c0c);
        border: 1px solid var(--w97-lo, #000000);
        box-shadow: var(--bevel-well, inset 1px 1px 0 #000000, inset -1px -1px 0 #5a5a5a);
        padding: 10px 12px;
        font-size: 12.5px; color: var(--text-2, #9ba3b8);
      }
      .roi-input-num {
        width: 82px; background: var(--w97-well, #0c0c0c); color: var(--emerald, #52c47a);
        border: 1px solid var(--w97-hi, #6e6e6e); padding: 4px 7px;
        font-family: var(--font-mono); font-size: 13px; font-weight: 800;
      }
      .roi-select {
        background: var(--w97-well, #0c0c0c); color: var(--text-1, #f0f0f0);
        border: 1px solid var(--w97-hi, #6e6e6e); padding: 4px 8px;
        font-family: var(--font-sans); font-size: 12px; font-weight: 700;
      }
      .roi-check {
        display: inline-flex; align-items: center; gap: 5px;
        font-family: var(--font-mono); font-size: 11px; font-weight: 700;
        color: var(--text-1, #f4f6fb); cursor: pointer; user-select: none;
      }

      /* Dual-Thumb Win97 Date Trackbar */
      .roi-slider-box {
        background: var(--w97-face, #242424);
        border: 1px solid var(--w97-lo, #000000);
        box-shadow: var(--bevel-etch, inset 1px 1px 0 #4a4a4a);
        padding: 10px 12px;
        display: flex; flex-direction: column; gap: 8px;
      }
      .roi-slider-top {
        display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
        font-family: var(--font-mono); font-size: 11.5px;
      }
      .roi-dual-wrap {
        position: relative; height: 28px; display: flex; align-items: center;
      }
      .roi-track-bg {
        position: absolute; left: 0; right: 0; height: 8px;
        background: var(--w97-well, #0c0c0c);
        border: 1px solid var(--w97-lo, #000000);
        box-shadow: var(--bevel-well, inset 1px 1px 0 #030406);
      }
      .roi-track-fill {
        position: absolute; height: 6px; top: 11px;
        background: linear-gradient(90deg, #0e3f96, #52c47a);
        pointer-events: none;
      }
      .roi-dual-range {
        position: absolute; left: 0; width: 100%; height: 28px;
        -webkit-appearance: none; appearance: none;
        background: transparent; pointer-events: none; margin: 0;
      }
      .roi-dual-range::-webkit-slider-thumb {
        -webkit-appearance: none; pointer-events: auto; cursor: ew-resize;
        width: 13px; height: 22px; border-radius: 0;
        background: var(--w97-face-hover, #383838);
        border: 1px solid #000000;
        box-shadow: inset 1px 1px 0 #6e6e6e, inset -1px -1px 0 #000000;
      }
      .roi-dual-range::-moz-range-thumb {
        pointer-events: auto; cursor: ew-resize;
        width: 13px; height: 22px; border-radius: 0;
        background: var(--w97-face-hover, #383838);
        border: 1px solid #000000;
      }

      /* Filter Rows */
      .roi-filters { display: flex; flex-direction: column; gap: 7px; }
      .roi-filter-row {
        display: flex; align-items: center; gap: 6px; flex-wrap: wrap;
      }
      .roi-filter-lbl {
        width: 68px; font-family: var(--font-mono); font-size: 10.5px;
        font-weight: 800; color: var(--text-3, #646d85); text-transform: uppercase;
      }

      /* Output Hero + SVG Equity Curve */
      .roi-output-grid {
        display: grid; grid-template-columns: minmax(290px, 0.92fr) minmax(0, 1.38fr);
        gap: 12px; align-items: stretch;
      }
      .roi-hero-card, .roi-chart-card {
        background: var(--w97-well, #0c0c0c);
        border: 1px solid var(--w97-lo, #000000);
        box-shadow: var(--bevel-well, inset 1px 1px 0 #000000, inset -1px -1px 0 #5a5a5a);
        padding: 13px;
        display: flex; flex-direction: column; justify-content: space-between; gap: 10px;
      }
      .roi-big-balance {
        font-family: var(--font-mono); font-size: 24px; font-weight: 800;
        display: flex; align-items: baseline; gap: 8px; flex-wrap: wrap;
      }
      .roi-kpi-grid {
        display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 7px;
      }
      .roi-kpi {
        background: var(--w97-face, #242424);
        border: 1px solid var(--w97-lo, #000000);
        box-shadow: var(--bevel-etch, inset 1px 1px 0 #4a4a4a);
        padding: 7px 9px;
      }
      .roi-kpi-k { font-family: var(--font-mono); font-size: 9.5px; color: var(--text-3); text-transform: uppercase; }
      .roi-kpi-v { font-family: var(--font-mono); font-size: 13.5px; font-weight: 800; margin-top: 2px; }

      .roi-svg-wrap { position: relative; width: 100%; min-height: 215px; }
      .roi-svg-tip {
        position: absolute; display: none; pointer-events: none; z-index: 20;
        background: var(--w97-face, #242424); border: 1px solid #000000;
        box-shadow: 3px 3px 0 #000; padding: 6px 9px;
        font-family: var(--font-mono); font-size: 10.5px; color: #f4f6fb;
        white-space: nowrap;
      }

      .roi-warn-banner {
        padding: 8px 10px;
        background: var(--gold-bg, rgba(245, 158, 11, 0.13));
        border: 1px solid var(--gold-bd, rgba(245, 158, 11, 0.4));
        color: var(--gold, #d6b45a);
        font-family: var(--font-mono); font-size: 11px; font-weight: 700;
        display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
      }
      .roi-warn-banner.bust {
        background: var(--red-bg, rgba(239, 68, 68, 0.13));
        border-color: var(--red-bd, rgba(239, 68, 68, 0.38));
        color: #fca5a5;
      }

      /* Ledger + Replay Button */
      .roi-ledger-btn {
        margin-left: 6px; padding: 2px 7px;
        font-family: var(--font-mono); font-size: 10px; font-weight: 800;
        background: var(--w97-face-alt, #2d2d2d);
        color: var(--gold, #d6b45a);
        border: 1px solid var(--gold-bd, rgba(245, 158, 11, 0.45));
        box-shadow: var(--bevel-btn, inset 1px 1px 0 #394056, inset -1px -1px 0 #050608);
        cursor: pointer; white-space: nowrap;
      }
      .roi-ledger-btn:hover { background: #262115; }
      .roi-ledger-btn.active {
        background: var(--gold, #d6b45a); color: #0e0b03;
        box-shadow: var(--bevel-in, inset 1px 1px 0 #050608);
      }

      /* Topbar Replay Trigger */
      .roi-replay-trigger {
        display: inline-flex; align-items: center; gap: 6px;
        padding: 5px 10px; font-size: 11.5px; font-weight: 700;
        background: var(--w97-face-alt, #2d2d2d);
        color: var(--text-2, #9ba3b8);
        border: 1px solid var(--w97-lo, #000000);
        box-shadow: var(--bevel-btn, inset 1px 1px 0 #394056, inset -1px -1px 0 #050608);
      }
      .roi-replay-trigger.has-legs {
        background: var(--gold-bg, rgba(245, 158, 11, 0.13));
        color: var(--gold, #d6b45a);
        border-color: var(--gold-bd, rgba(245, 158, 11, 0.4));
      }
      .roi-replay-count {
        font-family: var(--font-mono); font-size: 10.5px; font-weight: 800;
        padding: 1px 5px; background: var(--w97-well, #0c0c0c); color: var(--text-1);
      }
      .roi-replay-trigger.has-legs .roi-replay-count { background: var(--gold, #d6b45a); color: #0e0b03; }

      /* Replay Drawer Comparisons */
      .roi-compare-card {
        background: var(--w97-well, #0c0c0c);
        border: 1px solid var(--w97-lo, #000000);
        box-shadow: var(--bevel-well, inset 1px 1px 0 #030406);
        padding: 9px 11px;
        display: flex; flex-direction: column; gap: 4px;
      }
      .roi-compare-card.best { border-color: var(--emerald-bd, rgba(16, 185, 129, 0.45)); }

      @media (max-width: 960px) {
        .roi-output-grid { grid-template-columns: 1fr; }
      }
      @media (max-width: 768px) {
        .roi-replay-trigger .roi-rtxt { display: none; }
        .mobile-tabbar.has-roi { grid-template-columns: repeat(6, 1fr); }
      }
    `;
    const style = document.createElement("style");
    style.id = "roi-tm-styles";
    style.textContent = css;
    document.head.appendChild(style);
  }

  // =========================================================================
  // 6. DOM MOUNTING & SAFE APP HOOKS
  // =========================================================================
  function mountChrome() {
    // 1. Desktop Nav Pill right after Ledger
    const nav = document.getElementById("desktop-nav");
    if (nav && !document.getElementById("nav-roi-btn")) {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "nav-btn";
      btn.id = "nav-roi-btn";
      btn.dataset.view = "roi";
      btn.textContent = "ROI Time Machine";
      btn.onclick = () => window.setAppView("roi");
      const ledgerBtn = nav.querySelector('[data-view="ledger"]');
      if (ledgerBtn && ledgerBtn.nextSibling) nav.insertBefore(btn, ledgerBtn.nextSibling);
      else nav.appendChild(btn);
    }

    // 2. Mobile Taskbar Button right after Ledger
    const mobBar = document.querySelector(".mobile-tabbar");
    if (mobBar && !document.getElementById("mob-roi-btn")) {
      mobBar.classList.add("has-roi");
      const mBtn = document.createElement("button");
      mBtn.type = "button";
      mBtn.className = "mob-tab";
      mBtn.id = "mob-roi-btn";
      mBtn.dataset.view = "roi";
      mBtn.innerHTML = `<span class="ico">ROI</span>ROI`;
      mBtn.onclick = () => window.setAppView("roi");
      const mobLedger = mobBar.querySelector('[data-view="ledger"]');
      if (mobLedger && mobLedger.nextSibling) mobBar.insertBefore(mBtn, mobLedger.nextSibling);
      else mobBar.appendChild(mBtn);
    }

    // 3. Topbar Replay Slip Trigger next to Slip
    const topRight = document.querySelector(".top-right");
    const slipTrigger = document.getElementById("slip-trigger-btn");
    if (topRight && !document.getElementById("roi-replay-trigger")) {
      const rBtn = document.createElement("button");
      rBtn.type = "button";
      rBtn.id = "roi-replay-trigger";
      rBtn.className = "roi-replay-trigger";
      rBtn.title = "Open Cross-Sport Historical Replay Slip";
      rBtn.innerHTML = `<span class="roi-rtxt">Replay</span><span class="roi-replay-count" id="roi-replay-count">0</span>`;
      rBtn.onclick = () => window.DixPixRoi.toggleReplayDrawer(true);
      if (slipTrigger) topRight.insertBefore(rBtn, slipTrigger);
      else topRight.appendChild(rBtn);
    }

    // 4. Dedicated <section id="view-roi"> inside main.main-wrap
    const mainWrap = document.querySelector("main.main-wrap");
    if (mainWrap && !document.getElementById("view-roi")) {
      const sec = document.createElement("section");
      sec.className = "view-section";
      sec.id = "view-roi";
      sec.innerHTML = `<div id="roi-timemachine-root" class="roi-shell"><div class="empty-state">Loading unified Football &amp; Men's CBB receipts...</div></div>`;
      const footer = mainWrap.querySelector("footer.app-footer");
      if (footer) mainWrap.insertBefore(sec, footer);
      else mainWrap.appendChild(sec);
    }

    // 5. Cross-Sport Replay Slip Drawer
    if (!document.getElementById("roi-replay-drawer")) {
      const aside = document.createElement("aside");
      aside.id = "roi-replay-drawer";
      aside.className = "slip-drawer";
      aside.setAttribute("aria-label", "Historical Replay Slip");
      aside.innerHTML = `
        <div class="drawer-head" style="background:linear-gradient(90deg,#3b2d0c 0%,#5e4714 100%);">
          <div>
            <div style="font-weight:800; font-size:14.5px; color:#f4f6fb;">TIME MACHINE REPLAY SLIP</div>
            <div class="mono" style="font-size:10.5px; color:#fde68a;">CROSS-SPORT HISTORICAL BACKTEST (NFL / NCAAF / NCAAB)</div>
          </div>
          <button type="button" class="chip" onclick="window.DixPixRoi.toggleReplayDrawer(false)">X</button>
        </div>
        <div class="drawer-body" id="roi-replay-body"></div>
        <div class="drawer-foot" id="roi-replay-foot"></div>
      `;
      document.body.appendChild(aside);
    }
  }

  function wrapAppFunctions() {
    // Wrap setAppView so ROI tab hides both sport filter bars and hydrates live data
    if (typeof window.setAppView === "function" && !window._roiWrappedSetAppView) {
      window._roiWrappedSetAppView = true;
      const origSetView = window.setAppView;
      window.setAppView = function (viewName) {
        origSetView.apply(this, arguments);
        const hBar = document.getElementById("hoops-filter-bar");
        const pBar = document.getElementById("picks-filter-bar");
        if (viewName === "roi") {
          if (hBar) hBar.style.display = "none";
          if (pBar) pBar.style.display = "none";
          hydrateUnifiedPool(false).then(() => renderRoiView());
        }
        scheduleScrub();
      };
    }

    // Wrap closeAllOverlays so backdrop clicks close Replay Drawer too
    if (typeof window.closeAllOverlays === "function" && !window._roiWrappedCloseAll) {
      window._roiWrappedCloseAll = true;
      const origClose = window.closeAllOverlays;
      window.closeAllOverlays = function () {
        origClose.apply(this, arguments);
        const rd = document.getElementById("roi-replay-drawer");
        if (rd) rd.classList.remove("open");
      };
    }

    // Wrap setActiveSport so clicking NFL / NCAAF / Men's CBB in the top bar while on ROI syncs the ROI Sport filter cleanly
    if (typeof window.setActiveSport === "function" && !window._roiWrappedSetSport) {
      window._roiWrappedSetSport = true;
      const origSport = window.setActiveSport;
      window.setActiveSport = function (sportName) {
        const wasOnRoi = (typeof AppState !== "undefined" && AppState.activeView === "roi");
        origSport.apply(this, arguments);
        if (wasOnRoi) {
          const hBar = document.getElementById("hoops-filter-bar");
          const pBar = document.getElementById("picks-filter-bar");
          if (hBar) hBar.style.display = "none";
          if (pBar) pBar.style.display = "none";
          const raw = String(sportName || "").toLowerCase();
          if (raw === "nfl") RoiState.sportFilter = "NFL";
          else if (raw === "ncaaf" || raw === "ncaa") RoiState.sportFilter = "NCAAF";
          else if (raw === "ncaab") RoiState.sportFilter = "NCAAB";
          else if (raw === "all_fb" || raw === "all") RoiState.sportFilter = "ALL";
          renderRoiView();
        }
        scheduleScrub();
      };
    }
  }

  // =========================================================================
  // 7. DATA HYDRATION (LIVE ./data.json + ./hoops_data.json)
  // =========================================================================
  async function hydrateUnifiedPool(forceRefresh) {
    if (RoiState.loading) return;
    if (RoiState.hydrated && !forceRefresh && RoiState.pool.length > 0) return;
    RoiState.loading = true;

    let fbJson = (typeof AppState !== "undefined" && AppState.rawPayload) ? AppState.rawPayload : null;
    let bbJson = (typeof HoopsState !== "undefined" && HoopsState.rawPayload) ? HoopsState.rawPayload : null;

    const tasks = [];
    if (!fbJson || forceRefresh) {
      tasks.push(
        fetch(`./data.json?t=${Date.now()}`, { cache: "no-store" })
          .then(r => (r.ok ? r.json() : null))
          .then(d => { if (d) fbJson = d; })
          .catch(() => {})
      );
    }
    if (!bbJson || forceRefresh) {
      tasks.push(
        fetch(`./hoops_data.json?t=${Date.now()}`, { cache: "no-store" })
          .then(r => (r.ok ? r.json() : null))
          .then(d => { if (d) bbJson = d; })
          .catch(() => {})
      );
    }
    await Promise.allSettled(tasks);

    RoiState.pool = normalizeDixPixJson(fbJson, bbJson);
    RoiState.fbCount = RoiState.pool.filter(p => p.sport !== "NCAAB").length;
    RoiState.bbCount = RoiState.pool.filter(p => p.sport === "NCAAB").length;
    RoiState.hydrated = true;
    RoiState.loading = false;

    syncDateAxis(true);
    updateReplayBadge();
    injectLedgerReplayButtons();
  }

  function getEraPool() {
    return RoiState.pool.filter(p => RoiState.includeLegacyBeta || !p.isLegacyBeta);
  }

  function syncDateAxis(resetRange) {
    const eraPool = getEraPool();
    const dates = Array.from(new Set(eraPool.map(p => p.dateIso))).sort();
    RoiState.dates = dates;
    if (dates.length === 0) {
      RoiState.startIdx = 0;
      RoiState.endIdx = 0;
    } else if (resetRange || RoiState.endIdx >= dates.length || RoiState.startIdx > RoiState.endIdx) {
      RoiState.startIdx = 0;
      RoiState.endIdx = dates.length - 1;
    }
  }

  function getFilteredTimeMachinePicks() {
    const eraPool = getEraPool();
    const startDate = RoiState.dates[RoiState.startIdx] || "0000-00-00";
    const endDate = RoiState.dates[RoiState.endIdx] || "9999-99-99";
    const q = String(RoiState.searchQuery || "").trim().toLowerCase();

    return eraPool.filter(p => {
      if (p.dateIso < startDate || p.dateIso > endDate) return false;
      if (RoiState.sportFilter !== "ALL" && p.sport !== RoiState.sportFilter) return false;
      if (RoiState.marketFilter !== "ALL" && p.market !== RoiState.marketFilter) return false;

      if (RoiState.bucketFilter === "IRON_CITY" && !p.isIronCity) return false;
      if (RoiState.bucketFilter === "SMASH" && !p.isSmash) return false;
      if (RoiState.bucketFilter === "P1_ELITE" && !p.isP1Elite) return false;
      if (RoiState.bucketFilter === "ALT_CUSHION" && !p.isAltCushion) return false;
      if (RoiState.bucketFilter === "RAW_DOGS" && !p.isRawDog) return false;
      if (RoiState.bucketFilter === "ALL_ACTION" && (p.isTease || p.isDivergence || p.isAltCushion)) return false;

      if (q) {
        const hay = `${p.sport} ${p.matchup} ${p.pickLabel} ${p.dateIso} ${p.weekLabel}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }

  // =========================================================================
  // 8. RENDER DEDICATED ROI TIME MACHINE TAB
  // =========================================================================
  function fmtUsd(val) {
    const n = Number(val || 0);
    const sign = n < 0 ? "-" : "";
    return `${sign}$${Math.abs(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  }

  function fmtSignedUsd(val) {
    const n = Number(val || 0);
    return `${n > 0 ? "+" : (n < 0 ? "-" : "")}$${Math.abs(n).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  }

  function renderOutcomePill(p) {
    if (p.outcome === "HIT") return `<span class="badge b-smash">HIT</span>`;
    if (p.outcome === "PUSH") return `<span class="badge b-muted">PUSH (1.0x)</span>`;
    if (p.outcome === "BLUE_BALLS") return `<span class="badge b-blue">BB${p.missBy ? ` (-${p.missBy})` : ""} ($0)</span>`;
    return `<span class="badge b-pass">MISS</span>`;
  }

  function buildEquitySvgHTML(bt) {
    const pts = bt.curve || [];
    if (pts.length <= 1) {
      return `<div class="empty-state" style="border:none; padding:48px 12px;">No graded receipts in the selected window and filter combination.</div>`;
    }
    const W = 640, H = 205, padL = 58, padR = 18, padT = 16, padB = 28;
    const vals = pts.map(p => p.balance).concat([bt.startingBalance]);
    let minV = Math.min(...vals);
    let maxV = Math.max(...vals);
    if (minV > 0) minV = Math.min(minV * 0.9, bt.startingBalance * 0.85);
    if (maxV <= minV) maxV = minV + 10;
    const rangeV = maxV - minV;

    const xOf = (idx) => padL + (idx / Math.max(1, pts.length - 1)) * (W - padL - padR);
    const yOf = (v) => padT + (1 - (v - minV) / rangeV) * (H - padT - padB);

    const baseY = yOf(bt.startingBalance);
    const lineCol = bt.netProfit >= 0 ? "#52c47a" : "#d97373";
    const fillCol = bt.netProfit >= 0 ? "rgba(82, 196, 122, 0.12)" : "rgba(217, 115, 115, 0.12)";

    const polyCoords = pts.map((p, i) => `${xOf(i).toFixed(1)},${yOf(p.balance).toFixed(1)}`).join(" ");
    const areaPath = `M ${xOf(0).toFixed(1)},${(H - padB).toFixed(1)} L ${pts.map((p, i) => `${xOf(i).toFixed(1)},${yOf(p.balance).toFixed(1)}`).join(" L ")} L ${xOf(pts.length - 1).toFixed(1)},${(H - padB).toFixed(1)} Z`;

    const gridLines = [0, 0.25, 0.5, 0.75, 1].map(f => {
      const v = minV + f * rangeV;
      const y = yOf(v);
      return `
        <line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="#222222" stroke-width="1" />
        <text x="${padL - 7}" y="${(y + 3).toFixed(1)}" fill="#949494" font-size="9.5" font-family="JetBrains Mono, monospace" text-anchor="end">${fmtUsd(v)}</text>
      `;
    }).join("");

    const labelStep = Math.max(1, Math.ceil((pts.length - 1) / 5));
    const xLabels = pts.map((p, i) => {
      if (i !== 0 && i !== pts.length - 1 && i % labelStep !== 0) return "";
      return `<text x="${xOf(i).toFixed(1)}" y="${H - 8}" fill="#949494" font-size="9.5" font-family="JetBrains Mono, monospace" text-anchor="middle">${p.label}</text>`;
    }).join("");

    const nodes = pts.map((p, i) => {
      const cx = xOf(i).toFixed(1);
      const cy = yOf(p.balance).toFixed(1);
      const nodeCol = p.busted ? "#d97373" : (p.slateProfit >= 0 ? "#52c47a" : "#d97373");
      return `
        <rect x="${(cx - 4).toFixed(1)}" y="${(cy - 4).toFixed(1)}" width="8" height="8"
          fill="${i === 0 ? "#d6b45a" : nodeCol}" stroke="#0c0c0c" stroke-width="1.5"
          style="cursor:pointer;"
          onmouseenter="window.DixPixRoi.showChartTip(event, ${i})"
          onmouseleave="window.DixPixRoi.hideChartTip()" />
      `;
    }).join("");

    return `
      <svg viewBox="0 0 ${W} ${H}" width="100%" height="215" style="display:block; overflow:visible;">
        ${gridLines}
        <line x1="${padL}" y1="${baseY.toFixed(1)}" x2="${W - padR}" y2="${baseY.toFixed(1)}" stroke="#d6b45a" stroke-width="1" stroke-dasharray="4 3" />
        <path d="${areaPath}" fill="${fillCol}" />
        <polyline points="${polyCoords}" fill="none" stroke="${lineCol}" stroke-width="2" />
        ${xLabels}
        ${nodes}
      </svg>
      <div class="roi-svg-tip" id="roi-svg-tip"></div>
    `;
  }

  let _lastBacktest = null;

  function renderRoiView() {
    const root = document.getElementById("roi-timemachine-root");
    if (!root) return;

    const dates = RoiState.dates;
    const maxIdx = Math.max(0, dates.length - 1);
    const startDate = dates[RoiState.startIdx] || "--";
    const endDate = dates[RoiState.endIdx] || "--";
    const filtered = getFilteredTimeMachinePicks();
    const bt = runTimeMachineBacktest(filtered, {
      startingStake: RoiState.startingStake,
      betType: RoiState.betType,
      stakingMode: RoiState.stakingMode,
      riskPct: RoiState.riskPct,
      profitBoost: RoiState.profitBoost
    });
    _lastBacktest = bt;

    const pctLeft = maxIdx > 0 ? (RoiState.startIdx / maxIdx) * 100 : 0;
    const pctRight = maxIdx > 0 ? (RoiState.endIdx / maxIdx) * 100 : 100;
    const netCol = bt.netProfit >= 0 ? "var(--emerald)" : "var(--red)";
    const yieldCol = bt.yieldPct >= 0 ? "var(--emerald)" : "var(--red)";

    const isAllInWarn = (RoiState.stakingMode === "compounding" && Number(RoiState.riskPct) === 100);
    const modeChip = (val, cur, lbl, fn) =>
      `<button type="button" class="chip ${val === cur ? "active" : ""}" onclick="window.DixPixRoi.${fn}('${val}')">${lbl}</button>`;

    const tableRows = filtered.slice().reverse().map(p => {
      const inSlip = RoiState.replayIds.has(p.id);
      const oddsStr = `${p.odds > 0 ? "+" : ""}${p.odds}`;
      const bucketTag = p.isIronCity
        ? `<span class="badge b-gold">IC 6-PACK #${p.ironCitySlot}</span>`
        : (p.isP1Elite ? `<span class="badge b-purple">P1 ELITE</span>`
          : (p.isSmash ? `<span class="badge b-smash">SMASH</span>`
            : (p.isRawDog ? `<span class="badge b-gold">RAW DOG</span>`
              : (p.isAltCushion ? `<span class="badge b-cyan">ALT/CUSHION</span>` : `<span class="badge b-muted">${p.tier}</span>`))));
      return `
        <tr>
          <td><span class="mono" style="color:var(--gold); font-size:10.5px;">${p.dateIso}</span>${p.isLegacyBeta ? `<span class="beta-tag">BETA</span>` : ""}<br><strong>${p.matchup}</strong><br><small style="color:var(--text-3);">${p.finalScore}</small></td>
          <td><span class="badge ${p.sport === "NCAAB" ? "b-cbb" : "b-muted"}">${p.sport}</span><br><small style="color:var(--text-3);">${p.market.toUpperCase()}</small></td>
          <td><strong>${p.pickLabel}</strong><br>${bucketTag}</td>
          <td class="mono">${oddsStr}</td>
          <td>${renderOutcomePill(p)}</td>
          <td style="text-align:right;">
            <button type="button" class="roi-ledger-btn ${inSlip ? "active" : ""}" onclick="window.DixPixRoi.toggleReplayPick('${p.id}', event)">
              ${inSlip ? "In Replay" : "+ Replay"}
            </button>
          </td>
        </tr>
      `;
    }).join("");

    root.innerHTML = `
      <!-- MODE A: TIME MACHINE WINDOW -->
      <div class="roi-win">
        <div class="roi-titlebar">
          <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
            <span>DIXPIX ROI TIME MACHINE // LIVE CROSS-SPORT BACKTEST</span>
            <span class="badge b-smash">LIVE DATA: ${RoiState.fbCount} FB / ${RoiState.bbCount} CBB RECEIPTS</span>
            <span class="badge b-cyan">${filtered.length} PICKS IN WINDOW</span>
          </div>
          <div style="display:flex; align-items:center; gap:6px;">
            <button type="button" class="chip" style="padding:3px 9px; font-size:10.5px;" onclick="window.DixPixRoi.refreshFeed()">Refresh JSON</button>
            <button type="button" class="chip active-gold" style="padding:3px 9px; font-size:10.5px;" onclick="window.DixPixRoi.loadWindowIntoReplay()">Load Window into Replay Slip</button>
          </div>
        </div>

        <div class="roi-body">
          <!-- Plain-English Inflation-Calculator Sentence -->
          <div class="roi-sentence">
            <span>If I started with</span>
            <span>$<input type="number" class="roi-input-num" min="1" step="5" value="${RoiState.startingStake}" onchange="window.DixPixRoi.setStartingStake(this.value)" /></span>
            <span>and played the filtered picks as</span>
            <select class="roi-select" onchange="window.DixPixRoi.setBetType(this.value)">
              <option value="round_robin" ${RoiState.betType === "round_robin" ? "selected" : ""}>Full-Cover Round Robin (Trixie / Yankee / Heinz 57)</option>
              <option value="straight" ${RoiState.betType === "straight" ? "selected" : ""}>Straight Bets</option>
              <option value="parlay" ${RoiState.betType === "parlay" ? "selected" : ""}>Daily Parlays</option>
            </select>
            <span>using</span>
            <select class="roi-select" onchange="window.DixPixRoi.setStakingMode(this.value)">
              <option value="compounding" ${RoiState.stakingMode === "compounding" ? "selected" : ""}>Compounding Bankroll</option>
              <option value="flat_slate" ${RoiState.stakingMode === "flat_slate" ? "selected" : ""}>Flat Stake / Slate</option>
              <option value="flat_pick" ${RoiState.stakingMode === "flat_pick" ? "selected" : ""}>Flat Stake / Pick</option>
            </select>
            ${RoiState.stakingMode === "compounding" ? `
              <span>risking</span>
              <select class="roi-select" onchange="window.DixPixRoi.setRiskPct(this.value)">
                <option value="10" ${RoiState.riskPct === 10 ? "selected" : ""}>10% Conservative</option>
                <option value="25" ${RoiState.riskPct === 25 ? "selected" : ""}>25% Standard</option>
                <option value="50" ${RoiState.riskPct === 50 ? "selected" : ""}>50% Rollover</option>
                <option value="100" ${RoiState.riskPct === 100 ? "selected" : ""}>100% All-In (High Risk)</option>
              </select>
              <span>per slate</span>
            ` : ""}
            <label class="roi-check" style="margin-left:auto;">
              <input type="checkbox" ${RoiState.profitBoost ? "checked" : ""} onchange="window.DixPixRoi.toggleProfitBoost(this.checked)" />
              +30% Profit Boost
            </label>
          </div>

          ${isAllInWarn ? `
            <div class="roi-warn-banner">
              <span>[HIGH BUST RISK] 100% All-In compounding risks your entire bankroll on every slate. One losing slate wipes the balance to $0.00.</span>
              <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixRoi.setRiskPct(25)">Reset to 25% Standard</button>
            </div>
          ` : ""}

          ${bt.busted ? `
            <div class="roi-warn-banner bust">
              <span>[BANKROLL BUSTED ON ${bt.bustDate}] Balance hit $0.00 under ${RoiState.betType.toUpperCase()} (${RoiState.riskPct}% risk).</span>
              <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixRoi.compareVsRoundRobin()">Compare vs. Full-Cover Round Robin (25%)</button>
            </div>
          ` : ""}

          <!-- Dual-Thumb Date Range Slider -->
          <div class="roi-slider-box">
            <div class="roi-slider-top">
              <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                <span style="color:var(--text-3); font-weight:800;">DATE WINDOW</span>
                <span class="badge b-cyan">${startDate}</span>
                <span style="color:var(--text-3);">to</span>
                <span class="badge b-cyan">${endDate}</span>
                <span style="color:var(--text-3);">(${bt.slateCount} active slate day${bt.slateCount === 1 ? "" : "s"})</span>
              </div>
              <div class="chip-group">
                <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixRoi.snapDates('7d')">Last 7 Days</button>
                <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixRoi.snapDates('prod')">Prod Era (W14+ / v335+)</button>
                <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixRoi.snapDates('all')">Full Archive</button>
                <label class="roi-check" style="margin-left:4px;">
                  <input type="checkbox" ${RoiState.includeLegacyBeta ? "checked" : ""} onchange="window.DixPixRoi.toggleLegacyBeta(this.checked)" />
                  Include Legacy Beta (W10-W13)
                </label>
              </div>
            </div>
            <div class="roi-dual-wrap">
              <div class="roi-track-bg"></div>
              <div class="roi-track-fill" style="left:${pctLeft}%; width:${Math.max(0, pctRight - pctLeft)}%;"></div>
              <input type="range" class="roi-dual-range" min="0" max="${maxIdx}" value="${RoiState.startIdx}" oninput="window.DixPixRoi.setDateThumb('start', this.value)" />
              <input type="range" class="roi-dual-range" min="0" max="${maxIdx}" value="${RoiState.endIdx}" oninput="window.DixPixRoi.setDateThumb('end', this.value)" />
            </div>
          </div>

          <!-- Multi-Dimensional Filter Chips -->
          <div class="roi-filters">
            <div class="roi-filter-row">
              <span class="roi-filter-lbl">Sport</span>
              ${modeChip("ALL", RoiState.sportFilter, "ALL", "setSport")}
              ${modeChip("NFL", RoiState.sportFilter, "NFL", "setSport")}
              ${modeChip("NCAAF", RoiState.sportFilter, "NCAAF", "setSport")}
              ${modeChip("NCAAB", RoiState.sportFilter, "NCAAB", "setSport")}
            </div>
            <div class="roi-filter-row">
              <span class="roi-filter-lbl">Bucket</span>
              ${modeChip("IRON_CITY", RoiState.bucketFilter, "Iron City 6-Pack", "setBucket")}
              ${modeChip("ALL_ACTION", RoiState.bucketFilter, "All Action (Teases Omitted)", "setBucket")}
              ${modeChip("SMASH", RoiState.bucketFilter, "Official SMASH", "setBucket")}
              ${modeChip("P1_ELITE", RoiState.bucketFilter, "CBB P1 Elite / Tier A", "setBucket")}
              ${modeChip("ALT_CUSHION", RoiState.bucketFilter, "2-Key & Safe Cushion", "setBucket")}
              ${modeChip("RAW_DOGS", RoiState.bucketFilter, "Raw Dogs", "setBucket")}
            </div>
            <div class="roi-filter-row">
              <span class="roi-filter-lbl">Market</span>
              ${modeChip("ALL", RoiState.marketFilter, "ALL", "setMarket")}
              ${modeChip("spread", RoiState.marketFilter, "Spread", "setMarket")}
              ${modeChip("total", RoiState.marketFilter, "Total", "setMarket")}
              ${modeChip("moneyline", RoiState.marketFilter, "Moneyline", "setMarket")}
              ${modeChip("alt_cushion", RoiState.marketFilter, "Alt / Cushion", "setMarket")}
              <input type="text" class="search-input" style="margin-left:auto;" placeholder="Filter team or date..." value="${RoiState.searchQuery}" oninput="window.DixPixRoi.setSearch(this.value)" />
            </div>
          </div>

          <!-- Hero Output + Equity Curve -->
          <div class="roi-output-grid">
            <div class="roi-hero-card">
              <div>
                <div class="mono" style="font-size:10px; color:var(--text-3); letter-spacing:0.06em;">SIMULATED BANKROLL OUTCOME</div>
                <div class="roi-big-balance" style="margin-top:4px;">
                  <span style="color:var(--text-2); font-size:15px;">${fmtUsd(bt.startingBalance)} &rarr;</span>
                  <span style="color:${netCol};">${fmtUsd(bt.endingBalance)}</span>
                </div>
              </div>
              <div class="roi-kpi-grid">
                <div class="roi-kpi">
                  <div class="roi-kpi-k">Net Profit</div>
                  <div class="roi-kpi-v" style="color:${netCol};">${fmtSignedUsd(bt.netProfit)}</div>
                </div>
                <div class="roi-kpi">
                  <div class="roi-kpi-k">Bankroll ROI %</div>
                  <div class="roi-kpi-v" style="color:${netCol};">${bt.roiPct >= 0 ? "+" : ""}${bt.roiPct}%</div>
                </div>
                <div class="roi-kpi">
                  <div class="roi-kpi-k">Total Risked / Yield</div>
                  <div class="roi-kpi-v" style="color:${yieldCol};">${fmtUsd(bt.totalRisked)} (${bt.yieldPct >= 0 ? "+" : ""}${bt.yieldPct}%)</div>
                </div>
                <div class="roi-kpi">
                  <div class="roi-kpi-k">Max Drawdown</div>
                  <div class="roi-kpi-v" style="color:var(--red);">-${bt.maxDrawdownPct}%</div>
                </div>
                <div class="roi-kpi" style="grid-column:1/-1;">
                  <div class="roi-kpi-k">Graded Record (True Push = 1.0x | BB = $0.00 Loss)</div>
                  <div class="roi-kpi-v">
                    ${bt.record.hits}W - ${bt.record.misses}L - ${bt.record.pushes}P
                    <span style="color:var(--blue); margin-left:6px;">(${bt.record.blueBalls} BB)</span>
                  </div>
                </div>
              </div>
              <div class="mono" style="font-size:10px; color:var(--text-3); line-height:1.4;">
                Hypothetical backtest using locked closing lines; informational analytics only.
              </div>
            </div>

            <div class="roi-chart-card">
              <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
                <span class="mono" style="font-size:11px; font-weight:800; color:var(--text-1);">EQUITY CURVE (CHRONOLOGICAL BY SLATE DATE)</span>
                <span class="mono" style="font-size:10.5px; color:var(--text-3);">Baseline: ${fmtUsd(bt.startingBalance)} | Peak: ${fmtUsd(bt.peakBalance)}</span>
              </div>
              <div class="roi-svg-wrap" id="roi-svg-wrap">
                ${buildEquitySvgHTML(bt)}
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- MODE B: FILTERED RECEIPTS TABLE WITH + REPLAY BUTTONS -->
      <div class="roi-win">
        <div class="roi-titlebar">
          <span>GRADED RECEIPTS IN WINDOW // CLICK [+ REPLAY] TO BUILD A CROSS-SPORT SLIP</span>
          <span class="mono" style="font-size:10.5px; color:#d2dcf0;">${RoiState.replayIds.size} LEG${RoiState.replayIds.size === 1 ? "" : "S"} IN REPLAY SLIP</span>
        </div>
        <div class="table-box" style="border:none;">
          <table class="pf-table">
            <thead>
              <tr>
                <th>Date &amp; Final</th>
                <th>Sport / Mkt</th>
                <th>Pick &amp; Tier</th>
                <th>Closing Odds</th>
                <th>Settled Grade</th>
                <th style="text-align:right;">Replay Slip</th>
              </tr>
            </thead>
            <tbody>
              ${tableRows || `<tr><td colspan="6" style="text-align:center; padding:22px; color:var(--text-2);">No graded receipts match the active filters. Try switching Bucket to "All Action" or widening the date range.</td></tr>`}
            </tbody>
          </table>
        </div>
      </div>
    `;
  }

  // =========================================================================
  // 9. CROSS-SPORT HISTORICAL REPLAY SLIP DRAWER
  // =========================================================================
  function updateReplayBadge() {
    const cnt = RoiState.replayIds.size;
    const badge = document.getElementById("roi-replay-count");
    const trig = document.getElementById("roi-replay-trigger");
    if (badge) badge.textContent = String(cnt);
    if (trig) trig.classList.toggle("has-legs", cnt > 0);
  }

  function renderReplayDrawer() {
    const body = document.getElementById("roi-replay-body");
    const foot = document.getElementById("roi-replay-foot");
    if (!body || !foot) return;

    const byId = new Map(RoiState.pool.map(p => [p.id, p]));
    const legs = Array.from(RoiState.replayIds).map(id => byId.get(id)).filter(Boolean);

    if (legs.length === 0) {
      body.innerHTML = `<div class="empty-state" style="padding:28px 14px;">Click <strong>+ Replay</strong> on any graded Football or Men's CBB Ledger row (or use "Load Window into Replay Slip") to backtest custom Straights, Parlays, and Full-Cover Round Robins.</div>`;
      foot.innerHTML = `<button type="button" class="primary-btn" onclick="window.DixPixRoi.toggleReplayDrawer(false)">Close</button>`;
      return;
    }

    const boostPct = RoiState.replayBoost ? 30 : 0;
    const straightRes = gradeHistoricalSlip(legs, RoiState.replayStake, "straight", boostPct, RoiState.replayChain);
    const parlayRes = gradeHistoricalSlip(legs, RoiState.replayStake, "parlay", boostPct, RoiState.replayChain);
    const rrRes = gradeHistoricalSlip(legs, RoiState.replayStake, "round_robin", boostPct, RoiState.replayChain);
    const bestRet = Math.max(straightRes.returned, parlayRes.returned, rrRes.returned);

    const compareCard = (title, res) => {
      const col = res.net >= 0 ? "var(--emerald)" : "var(--red)";
      const isBest = res.returned === bestRet && bestRet > 0;
      return `
        <div class="roi-compare-card ${isBest ? "best" : ""}">
          <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
            <span class="mono" style="font-size:11px; font-weight:800; color:${isBest ? "var(--emerald)" : "var(--text-1)"};">${title}</span>
            <span class="mono" style="font-size:13px; font-weight:800; color:${col};">${fmtUsd(res.returned)}</span>
          </div>
          <div class="mono" style="display:flex; justify-content:space-between; font-size:10.5px; color:var(--text-2);">
            <span>${res.label} (${res.combosWon}/${res.combosTotal} won${res.combosPushed ? `, ${res.combosPushed} push` : ""})</span>
            <span style="color:${col};">${fmtSignedUsd(res.net)} (${res.roiPct >= 0 ? "+" : ""}${res.roiPct.toFixed(1)}%)</span>
          </div>
        </div>
      `;
    };

    const distinctDates = new Set(legs.map(l => l.dateIso)).size;
    const legsHTML = legs.map(l => `
      <div class="slip-leg-item">
        <div style="min-width:0;">
          <div class="mono" style="font-size:10px; color:var(--text-3);">${l.sport} | ${l.dateIso} | ${l.matchup}</div>
          <div style="font-weight:700; font-size:12.5px; margin-top:2px;">${l.pickLabel} (${l.odds > 0 ? "+" : ""}${l.odds})</div>
          <div style="margin-top:4px;">${renderOutcomePill(l)} <span class="mono" style="font-size:10px; color:var(--text-3); margin-left:4px;">${l.finalScore}</span></div>
        </div>
        <button type="button" class="chip" style="padding:2px 7px;" onclick="window.DixPixRoi.toggleReplayPick('${l.id}', event)">X</button>
      </div>
    `).join("");

    body.innerHTML = `
      <div class="roi-sentence" style="padding:8px 10px;">
        <span>Stake $</span>
        <input type="number" class="roi-input-num" style="width:74px;" min="1" step="5" value="${RoiState.replayStake}" onchange="window.DixPixRoi.setReplayStake(this.value)" />
        <label class="roi-check">
          <input type="checkbox" ${RoiState.replayBoost ? "checked" : ""} onchange="window.DixPixRoi.setReplayBoost(this.checked)" />
          +30% Boost
        </label>
        ${distinctDates > 1 ? `
          <label class="roi-check" title="Group multi-day legs by slate date and roll settled payouts forward chronologically">
            <input type="checkbox" ${RoiState.replayChain ? "checked" : ""} onchange="window.DixPixRoi.setReplayChain(this.checked)" />
            Chain by Date (${distinctDates}d)
          </label>
        ` : ""}
      </div>
      ${compareCard("STRAIGHT BETS (SPLIT EVENLY)", straightRes)}
      ${compareCard("STRAIGHT PARLAY", parlayRes)}
      ${compareCard("FULL-COVER ROUND ROBIN", rrRes)}
      <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--gold); margin-top:4px;">SELECTED HISTORICAL LEGS (${legs.length})</div>
      ${legsHTML}
    `;

    foot.innerHTML = `
      <div style="display:flex; gap:8px;">
        <button type="button" class="chip" style="flex:1; justify-content:center;" onclick="window.DixPixRoi.clearReplaySlip()">Clear (${legs.length})</button>
        <button type="button" class="primary-btn gold" style="flex:2;" onclick="window.DixPixRoi.toggleReplayDrawer(false)">Done</button>
      </div>
    `;
  }

  // =========================================================================
  // 10. AUTO-INJECT [+ REPLAY] BUTTONS INTO FOOTBALL & CBB LEDGER VAULTS
  // =========================================================================
  function findPoolMatchForLedgerRow(tr) {
    if (!RoiState.pool.length) return null;
    const tds = tr.querySelectorAll("td");
    if (tds.length < 5) return null;

    const onclickAttr = tr.getAttribute("onclick") || "";
    const idMatch = onclickAttr.match(/openModuleDossier\(\s*['"](ledger|hoops_ledger)['"]\s*,\s*['"]([^'"]+)['"]/);
    const col0 = (tds[0].textContent || "").toUpperCase();
    const col1 = (tds[1].textContent || "").toUpperCase();
    const col2 = (tds[2].textContent || "").toUpperCase();

    let desiredMarket = "spread";
    const vaultHead = tr.closest(".vault-drawer")?.querySelector(".vault-drawer-head")?.textContent?.toUpperCase() || "";
    if (vaultHead.includes("2-KEY") || vaultHead.includes("CUSHION") || vaultHead.includes("FLOORS")) {
      desiredMarket = "alt_cushion";
    } else if (vaultHead.includes("ML WINNERS") || col2.includes(" ML")) {
      desiredMarket = "moneyline";
    } else if (col1.includes("TOTAL") || col2.includes("TOTAL") || /\b[OU]\s+\d/.test(col2)) {
      desiredMarket = "total";
    }

    if (idMatch) {
      const archId = idMatch[2];
      const exact = RoiState.pool.find(p => p.archId === archId && p.market === desiredMarket);
      if (exact) return exact;
      const anyArch = RoiState.pool.find(p => p.archId === archId);
      if (anyArch) return anyArch;
    }

    // Fallback: match by matchup text + market
    const mMatch = col0.match(/([A-Z0-9&]{2,6})\s*@\s*([A-Z0-9&]{2,6})/);
    if (!mMatch) return null;
    const matchupStr = `${mMatch[1]} @ ${mMatch[2]}`;
    const byMatchup = RoiState.pool.find(p => p.matchup === matchupStr && p.market === desiredMarket);
    return byMatchup || RoiState.pool.find(p => p.matchup === matchupStr) || null;
  }

  function injectLedgerReplayButtons() {
    const ledgerEl = document.getElementById("ledger-container");
    if (!ledgerEl || !RoiState.pool.length) return;

    const rows = ledgerEl.querySelectorAll(".vault-drawer tbody tr");
    rows.forEach(tr => {
      if (tr.querySelector("td[colspan]")) return;
      const existing = tr.querySelector(".roi-ledger-btn");
      if (existing) {
        const pid = existing.getAttribute("data-pick-id");
        const inSlip = RoiState.replayIds.has(pid);
        existing.classList.toggle("active", inSlip);
        existing.textContent = inSlip ? "In Replay" : "+ Replay";
        return;
      }
      const pick = findPoolMatchForLedgerRow(tr);
      if (!pick) return;
      const lastTd = tr.querySelector("td:last-child");
      if (!lastTd) return;
      const btn = document.createElement("button");
      btn.type = "button";
      const inSlip = RoiState.replayIds.has(pick.id);
      btn.className = `roi-ledger-btn ${inSlip ? "active" : ""}`;
      btn.setAttribute("data-pick-id", pick.id);
      btn.textContent = inSlip ? "In Replay" : "+ Replay";
      btn.title = "Add/remove this graded pick in the Cross-Sport Replay Slip";
      btn.onclick = (ev) => window.DixPixRoi.toggleReplayPick(pick.id, ev);
      lastTd.appendChild(btn);
    });
  }

  function observeDomChanges() {
    let ledgerTimer = null;
    const observer = new MutationObserver((mutations) => {
      let touchedLedger = false;
      let nonPopoverMutation = false;
      for (let i = 0; i < mutations.length; i++) {
        const t = mutations[i].target;
        if (!t || !t.closest) continue;
        if (t.closest("#dp-badge-popover, #dixpix-popover, #roi-svg-tip")) continue;
        nonPopoverMutation = true;
        if (t.closest("#ledger-container")) touchedLedger = true;
      }
      if (touchedLedger) {
        clearTimeout(ledgerTimer);
        ledgerTimer = setTimeout(() => {
          if (!RoiState.hydrated) hydrateUnifiedPool(false);
          else injectLedgerReplayButtons();
        }, 40);
      }
      if (nonPopoverMutation) scheduleScrub();
    });
    observer.observe(document.body, { childList: true, subtree: true });
  }

  // =========================================================================
  // 11. PUBLIC CONTROLLER API (window.DixPixRoi & window.DixPixRoiEngine)
  // =========================================================================
  window.DixPixRoiEngine = {
    americanToDecimal,
    settleLegDecimal,
    gradeHistoricalSlip,
    runTimeMachineBacktest,
    normalizeDixPixJson
  };

  window.DixPixRoi = {
    refreshFeed() {
      hydrateUnifiedPool(true).then(() => {
        renderRoiView();
        renderReplayDrawer();
      });
    },
    setStartingStake(val) {
      RoiState.startingStake = Math.max(1, Number(val) || 50);
      renderRoiView();
    },
    setBetType(val) {
      RoiState.betType = val || "round_robin";
      renderRoiView();
    },
    setStakingMode(val) {
      RoiState.stakingMode = val || "compounding";
      renderRoiView();
    },
    setRiskPct(val) {
      RoiState.riskPct = Math.max(1, Math.min(100, Number(val) || 25));
      renderRoiView();
    },
    toggleProfitBoost(checked) {
      RoiState.profitBoost = Boolean(checked);
      renderRoiView();
    },
    toggleLegacyBeta(checked) {
      RoiState.includeLegacyBeta = Boolean(checked);
      syncDateAxis(true);
      renderRoiView();
    },
    setDateThumb(which, rawVal) {
      const idx = parseInt(rawVal, 10) || 0;
      if (which === "start") {
        RoiState.startIdx = Math.min(idx, RoiState.endIdx);
      } else {
        RoiState.endIdx = Math.max(idx, RoiState.startIdx);
      }
      renderRoiView();
    },
    snapDates(preset) {
      if (preset === "all") {
        RoiState.includeLegacyBeta = true;
        syncDateAxis(true);
      } else if (preset === "prod") {
        RoiState.includeLegacyBeta = false;
        syncDateAxis(true);
      } else if (preset === "7d") {
        RoiState.includeLegacyBeta = false;
        syncDateAxis(true);
        const maxIdx = Math.max(0, RoiState.dates.length - 1);
        RoiState.startIdx = Math.max(0, maxIdx - 6);
        RoiState.endIdx = maxIdx;
      }
      renderRoiView();
    },
    setSport(val) { RoiState.sportFilter = val; renderRoiView(); },
    setBucket(val) { RoiState.bucketFilter = val; renderRoiView(); },
    setMarket(val) { RoiState.marketFilter = val; renderRoiView(); },
    setSearch(val) { RoiState.searchQuery = String(val || ""); renderRoiView(); },
    compareVsRoundRobin() {
      RoiState.betType = "round_robin";
      RoiState.stakingMode = "compounding";
      RoiState.riskPct = 25;
      renderRoiView();
    },
    loadWindowIntoReplay() {
      const filtered = getFilteredTimeMachinePicks().slice(0, 12);
      RoiState.replayIds.clear();
      filtered.forEach(p => RoiState.replayIds.add(p.id));
      saveSlip();
      updateReplayBadge();
      renderRoiView();
      injectLedgerReplayButtons();
      this.toggleReplayDrawer(true);
    },
    toggleReplayPick(pickId, ev) {
      if (ev) { ev.preventDefault(); ev.stopPropagation(); }
      if (RoiState.replayIds.has(pickId)) RoiState.replayIds.delete(pickId);
      else RoiState.replayIds.add(pickId);
      saveSlip();
      updateReplayBadge();
      injectLedgerReplayButtons();
      if (typeof AppState !== "undefined" && AppState.activeView === "roi") renderRoiView();
      const rd = document.getElementById("roi-replay-drawer");
      if (rd && rd.classList.contains("open")) renderReplayDrawer();
    },
    toggleReplayDrawer(open) {
      const rd = document.getElementById("roi-replay-drawer");
      const bd = document.getElementById("drawer-backdrop");
      const slip = document.getElementById("slip-drawer");
      const doss = document.getElementById("dossier-drawer");
      if (open) {
        if (slip) slip.classList.remove("open");
        if (doss) doss.classList.remove("open");
        hydrateUnifiedPool(false).then(() => {
          renderReplayDrawer();
          if (rd) rd.classList.add("open");
          if (bd) bd.classList.add("open");
        });
      } else {
        if (rd) rd.classList.remove("open");
        if (bd && (!slip || !slip.classList.contains("open")) && (!doss || !doss.classList.contains("open"))) {
          bd.classList.remove("open");
        }
      }
    },
    setReplayStake(val) { RoiState.replayStake = Math.max(1, Number(val) || 50); renderReplayDrawer(); },
    setReplayBoost(c) { RoiState.replayBoost = Boolean(c); renderReplayDrawer(); },
    setReplayChain(c) { RoiState.replayChain = Boolean(c); renderReplayDrawer(); },
    clearReplaySlip() {
      RoiState.replayIds.clear();
      saveSlip();
      updateReplayBadge();
      renderReplayDrawer();
      injectLedgerReplayButtons();
      if (typeof AppState !== "undefined" && AppState.activeView === "roi") renderRoiView();
    },
    showChartTip(ev, idx) {
      const tip = document.getElementById("roi-svg-tip");
      const wrap = document.getElementById("roi-svg-wrap");
      if (!tip || !wrap || !_lastBacktest || !_lastBacktest.curve[idx]) return;
      const pt = _lastBacktest.curve[idx];
      tip.innerHTML = idx === 0
        ? `<strong>Start</strong>: ${fmtUsd(pt.balance)}`
        : `<strong>${pt.date}</strong> | Bal: <strong>${fmtUsd(pt.balance)}</strong><br>Day P/L: ${fmtSignedUsd(pt.slateProfit)} (Risked ${fmtUsd(pt.risked)})<br>Record: ${pt.hits}W-${pt.misses}L-${pt.pushes}P (${pt.bb} BB)`;
      const rect = wrap.getBoundingClientRect();
      const left = Math.min(rect.width - 210, Math.max(8, ev.clientX - rect.left + 12));
      const top = Math.max(6, ev.clientY - rect.top - 58);
      tip.style.left = `${left}px`;
      tip.style.top = `${top}px`;
      tip.style.display = "block";
    },
    hideChartTip() {
      const tip = document.getElementById("roi-svg-tip");
      if (tip) tip.style.display = "none";
    }
  };

  // =========================================================================
  // 12. BOOTSTRAP
  // =========================================================================
  function boot() {
    loadSavedSlip();
    injectStyles();
    mountChrome();
    wrapAppFunctions();
    observeDomChanges();
    scheduleScrub();
    hydrateUnifiedPool(false);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
