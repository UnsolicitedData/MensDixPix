/**
 * DIXPIX CANONICAL PROBABILITY CONTRACT & MATHEMATICAL RECONCILIATION LAYER (js/canonical_probability.js v2.1)
 * ============================================================================================================
 * Standardized output and calculation contract used by all three independent sport engines:
 *   - NFL:       NFL_CORE_ENGINE   (nfl_core_engine.py   — validated current NFL engine)
 *   - NCAA FBS:  NCAA_CORE_ENGINE  (ncaa_core_engine.py  — validated current NCAA engine)
 *   - Men's CBB: NCAAB_CORE_ENGINE (ncaab_core_engine.py — validated current NCAAB engine)
 *
 * IMPORTANT ARCHITECTURAL CONTRACT:
 *   - This layer NEVER makes legacy v250 the universal engine. Each sport engine produces its
 *     own authoritative fair lines and probabilities; this layer normalizes, identifies, preserves,
 *     and distributes them identically across Probability Explorer, Scenario Lab, and Decision Inspector.
 *   - Explicitly separates all 7 probability types AND all 5 uncertainty components (Monte Carlo SE,
 *     Model Parameter SE, Calibration SE, Historical Sampling SE, Data-Quality SE).
 *   - Audits OT outcome definitions per sport (NFL/NCAA final-score OT-inclusive recentering vs.
 *     NCAAB regulation-trained to OT-settlement disclosure) while preserving exact score identities.
 *   - Enforces paired two-way no-vig, push-aware Expected Value, MC-error BET safeguards, and
 *     cross-module reconciliation diagnostics (warning > 0.05 pp / 0.05% EV).
 */
(function (root) {
  "use strict";

  const CONTRACT_VERSION = "v2.1_sport_authority_contract";
  const DEFAULT_INIT_N = 4000;
  const DEFAULT_BATCH_N = 4000;
  const DEFAULT_MAX_N = 32000;
  const DEFAULT_TARGET_SE = 0.0035;   // 0.35 pp Monte Carlo precision target
  const DEFAULT_STAB_TOL = 0.0015;    // 0.15 pp batch-to-batch stability target
  const RECON_PROB_TOL = 0.0005;      // 0.05 pp cross-module reconciliation tolerance
  const RECON_EV_TOL = 0.05;          // 0.05% EV cross-module reconciliation tolerance

  const SPORT_AUTHORITIES = {
    NFL: {
      authorityEngine: "NFL_CORE_ENGINE",
      authorityFile: "nfl_core_engine.py",
      outcomeBasis: "FINAL_SCORE_INCL_OT",
      recenterForOt: true,
      kSp: 0.12875903, lamSp: 0.592, kTot: 0.12875903, lamTot: 0.532, kMl: 0.140,
      modelParameterSe: 0.022, calibrationSe: 0.016, defaultHistSamplingSe: 0.028,
      allowTies: true, minPts: 0, isFootball: true
    },
    NCAA: {
      authorityEngine: "NCAA_CORE_ENGINE",
      authorityFile: "ncaa_core_engine.py",
      outcomeBasis: "FINAL_SCORE_INCL_OT",
      recenterForOt: true,
      kSp: 0.079577, lamSp: 0.540, kTot: 0.101205, lamTot: 0.560, kMl: 0.105,
      modelParameterSe: 0.028, calibrationSe: 0.020, defaultHistSamplingSe: 0.025,
      allowTies: false, minPts: 0, isFootball: true
    },
    NCAAB: {
      authorityEngine: "NCAAB_CORE_ENGINE",
      authorityFile: "ncaab_core_engine.py",
      outcomeBasis: "REGULATION_ENGINE_TO_OT_SETTLEMENT",
      recenterForOt: false,
      kSp: 0.088, lamSp: 0.618, kTot: 0.082, lamTot: 0.550, kMl: 0.140,
      modelParameterSe: 0.025, calibrationSe: 0.018, defaultHistSamplingSe: 0.019,
      allowTies: false, minPts: 36, isFootball: false
    }
  };

  function clamp(v, lo, hi) {
    const n = Number(v);
    if (!Number.isFinite(n)) return lo;
    return Math.max(lo, Math.min(hi, n));
  }

  function normSport(sport) {
    const s = String(sport || "NFL").toUpperCase();
    if (s === "NCAAF" || s === "CFB") return "NCAA";
    if (s === "CBB" || s === "MBB") return "NCAAB";
    return SPORT_AUTHORITIES[s] ? s : "NFL";
  }

  function getSportAuthority(sport) {
    const sk = normSport(sport);
    const base = SPORT_AUTHORITIES[sk];
    const lgE = (typeof root.getLeagueEngine === "function") ? root.getLeagueEngine(sk) : null;
    return Object.assign({}, base, {
      sport: sk,
      kSp: (lgE && Number.isFinite(Number(lgE.logisticK))) ? Number(lgE.logisticK) : base.kSp,
      lamSp: (lgE && Number.isFinite(Number(lgE.plattLambdaSp))) ? Number(lgE.plattLambdaSp) : base.lamSp,
      kTot: (lgE && Number.isFinite(Number(lgE.totalLogisticK))) ? Number(lgE.totalLogisticK) : base.kTot,
      lamTot: (lgE && Number.isFinite(Number(lgE.plattLambdaTot))) ? Number(lgE.plattLambdaTot) : base.lamTot,
      kMl: (lgE && Number.isFinite(Number(lgE.mlLogisticK))) ? Number(lgE.mlLogisticK) : base.kMl
    });
  }

  function logisticProb(gap, k, lam = 1.0) {
    const z = clamp(-Number(k) * Number(lam) * Number(gap), -35.0, 35.0);
    return clamp(1.0 / (1.0 + Math.exp(z)), 0.005, 0.995);
  }

  // =========================================================================
  // 1. SPORT-SPECIFIC AUTHORITATIVE PAYLOAD NORMALIZER & PARITY AUDITOR
  // =========================================================================
  /**
   * Resolves the authoritative sport-engine fair lines & guardrails from raw payload containers
   * (legacy JSON container key `v250_model` + `props_board` + `team_telemetry`) without ever
   * overwriting an authoritative sport-engine line with a stale fallback.
   * For NCAA active games on pre-patch data.json feeds, detects total split-brain via
   * ncaa_core_engine.py invariants (low_tot_comp_mult, tot_win_prob, tot_conv_tier) and
   * preserves the verified NCAA core total while logging the raw feed discrepancy transparently.
   */
  function resolveAuthoritativeSportOutput(game) {
    const sport = normSport(game.sport || game.league || "NFL");
    const auth = getSportAuthority(sport);
    const engPayload = game.v250Model || (game.rawGame && game.rawGame.v250_model) || {};
    const rawProps = (game.rawGame && Array.isArray(game.rawGame.props_board)) ? game.rawGame.props_board : [];
    const rawTotProp = rawProps.find(p => p && p.market_type === "total") || null;
    const rawSpProps = rawProps.filter(p => p && p.market_type === "spread");
    const homeTel = game.homeTel || (game.rawGame && game.rawGame.team_telemetry && game.rawGame.team_telemetry.home) || {};
    const parityNotes = [];

    const vegasHomeSpread = Number(game.vegasHomeSpread !== undefined ? game.vegasHomeSpread : (engPayload.vegas_home_sp || 0));
    const vegasTotal = Number(game.vegasTotal !== undefined ? game.vegasTotal : (engPayload.vegas_tot || (sport === "NCAAB" ? 144.5 : 44.5)));

    // Authoritative fair spread from dedicated sport engine
    const fairHomeSpread = Number(
      engPayload.fair_home_sp !== undefined && engPayload.fair_home_sp !== null
        ? engPayload.fair_home_sp
        : (game.fairHomeSpread !== undefined ? game.fairHomeSpread : vegasHomeSpread)
    );

    // Authoritative fair total: verify against sport-engine invariants if raw payload disagrees
    const vmTotRaw = (engPayload.fair_tot !== undefined && engPayload.fair_tot !== null) ? Number(engPayload.fair_tot) : null;
    const propTotRaw = (rawTotProp && rawTotProp.projected_mean_mu !== undefined && rawTotProp.projected_mean_mu !== null)
      ? Number(rawTotProp.projected_mean_mu)
      : ((homeTel.v250_fair_total !== undefined && homeTel.v250_fair_total !== null) ? Number(homeTel.v250_fair_total) : null);

    let fairTotal = (vmTotRaw !== null) ? vmTotRaw : (propTotRaw !== null ? propTotRaw : Number(game.fairTotal || vegasTotal));
    let totalParityFixed = false;

    if (game.source !== "LEDGER" && vmTotRaw !== null && propTotRaw !== null && Math.abs(vmTotRaw - propTotRaw) >= 0.05) {
      let scoreVm = 0, scoreProp = 0;
      const totLam = Number(engPayload.tot_platt_lambda || auth.lamTot);
      if (engPayload.tot_win_prob !== undefined && engPayload.tot_win_prob !== null) {
        const obsWp = Number(engPayload.tot_win_prob);
        const wpVm = Math.max(0.50, logisticProb(Math.abs(vmTotRaw - vegasTotal), auth.kTot, totLam));
        const wpPr = Math.max(0.50, logisticProb(Math.abs(propTotRaw - vegasTotal), auth.kTot, totLam));
        if (Math.abs(wpPr - obsWp) + 1e-4 < Math.abs(wpVm - obsWp)) scoreProp += 2;
        else if (Math.abs(wpVm - obsWp) + 1e-4 < Math.abs(wpPr - obsWp)) scoreVm += 2;
      }
      if (sport === "NCAA") {
        const nbd = engPayload.ncaa_breakdown || {};
        const ltc = nbd.low_tot_comp_mult;
        const lgT = Number(engPayload.lg_tot || 52.0);
        if (ltc !== undefined && ltc !== null && lgT > 38.0) {
          const ltcVm = vmTotRaw < lgT ? Number(clamp(vmTotRaw / lgT, 0.82, 1.0).toFixed(4)) : 1.0;
          const ltcPr = propTotRaw < lgT ? Number(clamp(propTotRaw / lgT, 0.82, 1.0).toFixed(4)) : 1.0;
          if (Math.abs(ltcPr - Number(ltc)) + 1e-4 < Math.abs(ltcVm - Number(ltc))) scoreProp += 3;
          else if (Math.abs(ltcVm - Number(ltc)) + 1e-4 < Math.abs(ltcPr - Number(ltc))) scoreVm += 3;
        }
        const convT = String(nbd.tot_conv_tier || engPayload.tot_conv_tier || "").toUpperCase();
        if (convT.includes("UNDER")) {
          if (propTotRaw < vegasTotal) scoreProp += 2;
          if (vmTotRaw < vegasTotal) scoreVm += 2;
        }
      }
      if (scoreProp > scoreVm) {
        fairTotal = propTotRaw;
        totalParityFixed = true;
        parityNotes.push(`NCAA_TOTAL_PARITY_RESOLVED: raw payload container fair_tot (${vmTotRaw.toFixed(1)}) contradicted authoritative ${auth.authorityEngine} total (${propTotRaw.toFixed(1)}, matching low_tot_comp_mult & tot_win_prob); locked to ${propTotRaw.toFixed(1)}.`);
      } else {
        parityNotes.push(`TOTAL_PROP_DRIFT_RESOLVED: props_board total (${propTotRaw.toFixed(1)}) differed from authoritative ${auth.authorityEngine} total (${vmTotRaw.toFixed(1)}); locked to ${vmTotRaw.toFixed(1)}.`);
      }
    }

    // Check spread guardrail split-brain between raw props_board and engine container (e.g. ECU @ SCAR BOWL_DOG_GUARD)
    let spreadGuardActive = Boolean(engPayload.ny6_cfp_guard || engPayload.bowl_dog_guard || engPayload.w17_18_rest_guard || /GUARD|VETO/i.test(String(engPayload.sp_conv_tier || engPayload.conv_tier || "")));
    let spreadGuardLabel = String(engPayload.sp_conv_label || engPayload.conv_label || "");
    let effectiveSpTier = String(engPayload.sp_tier || "TOO_CLOSE");

    if (game.source !== "LEDGER" && rawSpProps.length > 0) {
      const bestRawSp = [...rawSpProps].sort((a, b) => Number(b.model_win_prob || 0) - Number(a.model_win_prob || 0))[0];
      if (bestRawSp && /GUARD|VETO/i.test(String(bestRawSp.conv_tier || ""))) {
        if (!spreadGuardActive || effectiveSpTier === "SMASH") {
          parityNotes.push(`SPREAD_GUARDRAIL_SYNCED: ${bestRawSp.conv_tier} active on props_board (${bestRawSp.tier_badge}) synchronized over container sp_tier (${effectiveSpTier}).`);
        }
        spreadGuardActive = true;
        spreadGuardLabel = String(bestRawSp.conv_label || bestRawSp.conv_tier || spreadGuardLabel);
        effectiveSpTier = "TOO_CLOSE";
      }
    }

    return {
      sport,
      authorityEngine: auth.authorityEngine,
      authorityFile: auth.authorityFile,
      engineVersion: String(game.engineVersion || engPayload.engine_version || `${sport}_UNSTAMPED`),
      fairHomeSpread,
      fairTotal,
      vegasHomeSpread,
      vegasTotal,
      totalDir: fairTotal < vegasTotal ? "U" : "O",
      spreadGuardActive,
      spreadGuardLabel,
      effectiveSpTier,
      totalParityFixed,
      parityStatus: parityNotes.length > 0 ? "RECONCILED_FROM_FEED_DRIFT" : "VERIFIED_1_TO_1",
      parityNotes
    };
  }

  // =========================================================================
  // 2. EXACT ODDS, PAIRED TWO-WAY NO-VIG & PUSH-AWARE EXPECTED VALUE (STEP 3)
  // =========================================================================
  function americanToDecimal(odds) {
    const o = Number(odds);
    if (!Number.isFinite(o) || o === 0) return 1.9090909091;
    return o > 0 ? (o / 100.0) + 1.0 : (100.0 / Math.abs(o)) + 1.0;
  }

  function impliedProb(odds) {
    const o = Number(odds);
    if (!Number.isFinite(o) || o === 0) return 110.0 / 210.0;
    return o < 0 ? Math.abs(o) / (Math.abs(o) + 100.0) : 100.0 / (o + 100.0);
  }

  function calcNoVigPair(oddsA, oddsB) {
    const hasA = Number.isFinite(Number(oddsA)) && Number(oddsA) !== 0;
    const hasB = Number.isFinite(Number(oddsB)) && Number(oddsB) !== 0;
    const effA = hasA ? Number(oddsA) : -110;
    let effB = hasB ? Number(oddsB) : -110;
    const oppEstimated = !hasB;
    if (!hasB && (effA >= 100 || effA <= -130)) {
      const impA = impliedProb(effA);
      const impB = clamp(1.045 - impA, 0.02, 0.98);
      effB = impB >= 0.5 ? Math.round(-100 * impB / (1.0 - impB)) : Math.round(100 * (1.0 - impB) / impB);
    }
    const impA = impliedProb(effA);
    const impB = impliedProb(effB);
    const sum = impA + impB || 1.0;
    return {
      oddsA: effA,
      oddsB: effB,
      oppEstimated,
      impliedA: impA,
      impliedB: impB,
      noVigA: impA / sum,
      noVigB: impB / sum,
      holdPct: Number(((sum - 1.0) * 100.0).toFixed(2)),
      method: "PROPORTIONAL_MULTIPLICATIVE_2WAY"
    };
  }

  function calcEvFull(winProb, pushProb, americanOdds, stake = 100.0, executionCostPct = 0.0) {
    const pW = clamp(winProb, 0, 1);
    const pP = clamp(pushProb || 0, 0, Math.max(0, 1.0 - pW));
    const pL = Math.max(0, 1.0 - pW - pP);
    const dec = americanToDecimal(americanOdds);
    const b = dec - 1.0;
    const st = Math.max(1e-6, Number(stake || 100.0));
    const netPayout = b * st;
    const costDollars = (Math.max(0, Number(executionCostPct || 0)) / 100.0) * st;
    const evDollars = (pW * netPayout) - (pL * st) - costDollars;
    const evFrac = evDollars / st;
    const nonPushMass = Math.max(1e-9, pW + pL);
    const condWinProb = pW / nonPushMass;
    const breakEvenProb = 1.0 / dec;
    const fullKelly = b > 0 ? Math.max(0, ((pW * b) - pL) / b) : 0.0;
    const rawQkPct = fullKelly * 0.25 * 100.0;
    return {
      winProb: pW,
      pushProb: pP,
      lossProb: pL,
      decimalOdds: Number(dec.toFixed(4)),
      stake: st,
      netPayout: Number(netPayout.toFixed(2)),
      evDollars: Number(evDollars.toFixed(2)),
      evPct: Number((evFrac * 100.0).toFixed(2)),
      condWinProb: Number(condWinProb.toFixed(6)),
      condWinPct: Number((condWinProb * 100.0).toFixed(2)),
      breakEvenProb: Number(breakEvenProb.toFixed(6)),
      breakEvenPct: Number((breakEvenProb * 100.0).toFixed(2)),
      edgeOverBePp: Number(((condWinProb - breakEvenProb) * 100.0).toFixed(2)),
      quarterKellyPct: Number(Math.min(4.0, rawQkPct).toFixed(2)),
      rawQuarterKellyPct: Number(rawQkPct.toFixed(2)),
      isKellyCapped: rawQkPct > 4.0
    };
  }

  // =========================================================================
  // 3. ADAPTIVE CONVERGENT JOINT SIMULATOR WITH OT OUTCOME BASIS AUDIT (STEP 4)
  // =========================================================================
  function hashStr(str) {
    let h = 2166136261 >>> 0;
    const s = String(str || "dixpix");
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619) >>> 0;
    }
    return h >>> 0;
  }

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6D2B79F5) >>> 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296.0;
    };
  }

  function sportDistParams(sportKey, fairTotal) {
    const sk = normSport(sportKey);
    if (sk === "NCAAB") {
      const paceScale = clamp(Number(fairTotal || 144.5) / 144.5, 0.85, 1.20);
      return { sigmaMargin: 10.9 * Math.sqrt(paceScale), sigmaTotal: 12.6 * Math.sqrt(paceScale), allowTies: false, minTeamPts: 36, isFootball: false, expOtPts: 3.1 };
    }
    if (sk === "NCAA") {
      const totScale = clamp(Number(fairTotal || 51.5) / 51.5, 0.80, 1.25);
      return { sigmaMargin: 16.4 * Math.sqrt(totScale), sigmaTotal: 17.2 * Math.sqrt(totScale), allowTies: false, minTeamPts: 0, isFootball: true, expOtPts: 4.26 };
    }
    const nflScale = clamp(Number(fairTotal || 44.5) / 44.5, 0.82, 1.22);
    return { sigmaMargin: 13.4 * Math.sqrt(nflScale), sigmaTotal: 13.8 * Math.sqrt(nflScale), allowTies: true, minTeamPts: 0, isFootball: true, expOtPts: 4.09 };
  }

  function calcMcSe(p, n) {
    if (!n || n <= 0) return 0.5;
    const pc = clamp(p, 0, 1);
    return Math.sqrt((pc * (1.0 - pc)) / n);
  }

  const SIM_CACHE = new Map();

  function simulateJointGameAdaptive(opts) {
    const sportKey = normSport(opts.sport || "NFL");
    const auth = getSportAuthority(sportKey);
    const fairHomeSpread = Number(opts.fairHomeSpread || 0);
    const fairTotal = Number(opts.fairTotal || (sportKey === "NCAAB" ? 144.5 : 44.5));
    const refHomeSpread = Number(opts.refHomeSpread !== undefined ? opts.refHomeSpread : fairHomeSpread);
    const refTotal = Number(opts.refTotal !== undefined ? opts.refTotal : fairTotal);
    const initN = Math.max(1000, Number(opts.initN || DEFAULT_INIT_N));
    const batchN = Math.max(1000, Number(opts.batchN || DEFAULT_BATCH_N));
    const maxN = Math.max(initN, Number(opts.maxN || DEFAULT_MAX_N));
    const targetSe = Math.max(0.001, Number(opts.targetSe || DEFAULT_TARGET_SE));
    const stabTol = Math.max(0.0002, Number(opts.stabTol || DEFAULT_STAB_TOL));
    const forceExactN = opts.exactN ? Math.max(500, Number(opts.exactN)) : null;

    const seedBase = `${opts.seedId || "game"}|${sportKey}|${fairHomeSpread.toFixed(2)}|${fairTotal.toFixed(2)}`;
    const cacheKey = `${seedBase}|${refHomeSpread.toFixed(1)}|${refTotal.toFixed(1)}|${forceExactN || `ADAPT:${initN}:${maxN}:${targetSe}`}`;
    if (!opts.bypassCache && SIM_CACHE.has(cacheKey)) return SIM_CACHE.get(cacheKey);

    const prm = sportDistParams(sportKey, fairTotal);
    const muMargin = -fairHomeSpread;

    // OT Outcome Definition Alignment (Requirement 4):
    // NFL & NCAA fair totals are trained on FINAL scores INCLUDING OT -> subtract expected OT lift from
    // regulation mean so post-OT final-score expectation matches fairTotal without double-counting OT!
    // NCAAB fair totals are trained on OT-FILTERED REGULATION -> do NOT subtract; OT tie-breaking
    // naturally lifts simulated final-score mean to settlement basis and is explicitly reported.
    const approxRegTieProb = (1.0 / (Math.sqrt(2.0 * Math.PI) * prm.sigmaMargin)) * Math.exp(-0.5 * Math.pow(muMargin / prm.sigmaMargin, 2)) * 1.15;
    const otPreCenterOffset = auth.recenterForOt ? Number((approxRegTieProb * prm.expOtPts).toFixed(3)) : 0.0;
    const muTotalPreOt = fairTotal - otPreCenterOffset;

    const rng = mulberry32(hashStr(seedBase));
    const capN = forceExactN || maxN;
    const homesAll = new Int16Array(capN);
    const awaysAll = new Int16Array(capN);
    const marginsAll = new Int16Array(capN);
    const totalsAll = new Int16Array(capN);
    const scoreCounts = new Map();

    let n = 0;
    let sumH = 0, sumA = 0, sumM = 0, sumT = 0;
    let homeWins = 0, awayWins = 0, ties = 0, otCount = 0;
    let refSpCov = 0, refSpPush = 0, refTotOver = 0, refTotPush = 0;
    let prevHomeWin = null, prevSpCov = null, prevTotOver = null;
    let converged = false;
    let stopReason = "MAX_SIM_LIMIT";
    const convergenceTrace = [];

    const drawBatch = (count) => {
      for (let k = 0; k < count && n < capN; k++) {
        const u1 = Math.max(1e-12, rng());
        const u2 = rng();
        const u3 = Math.max(1e-12, rng());
        const u4 = rng();
        const zM = Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
        const zT = Math.sqrt(-2.0 * Math.log(u3)) * Math.cos(2.0 * Math.PI * u4);

        let mRaw = muMargin + prm.sigmaMargin * zM;
        let tRaw = Math.max(prm.isFootball ? 6 : 82, muTotalPreOt + prm.sigmaTotal * zT);

        if (prm.isFootball) {
          const absM = Math.abs(mRaw);
          if (Math.abs(absM - 3.0) < 0.34) mRaw = Math.sign(mRaw || 1) * 3.0;
          else if (Math.abs(absM - 7.0) < 0.28) mRaw = Math.sign(mRaw || 1) * 7.0;
        }

        let h = Math.max(prm.minTeamPts, Math.round((tRaw + mRaw) / 2.0));
        let a = Math.max(prm.minTeamPts, Math.round((tRaw - mRaw) / 2.0));
        if (prm.isFootball) {
          if (h === 1) h = 0;
          if (a === 1) a = 0;
        }

        if (h === a) {
          otCount++;
          const otBias = 1.0 / (1.0 + Math.exp(-0.08 * muMargin));
          const rOt = rng();
          if (!prm.allowTies || rOt > 0.04) {
            const otPts = prm.isFootball ? (rng() < 0.58 ? 3 : 6) : (rng() < 0.60 ? 2 : (rng() < 0.85 ? 4 : 6));
            if (rng() < otBias) h += otPts;
            else a += otPts;
          }
        }

        const m = h - a;
        const t = h + a;
        homesAll[n] = h; awaysAll[n] = a; marginsAll[n] = m; totalsAll[n] = t;
        sumH += h; sumA += a; sumM += m; sumT += t;

        if (m > 0) homeWins++;
        else if (m < 0) awayWins++;
        else ties++;

        const dSp = m + refHomeSpread;
        if (dSp > 0) refSpCov++;
        else if (dSp === 0) refSpPush++;

        const dTot = t - refTotal;
        if (dTot > 0) refTotOver++;
        else if (dTot === 0) refTotPush++;

        const scKey = prm.isFootball ? `${a}-${h}` : `${Math.round(a / 2) * 2}-${Math.round(h / 2) * 2}`;
        scoreCounts.set(scKey, (scoreCounts.get(scKey) || 0) + 1);
        n++;
      }
    };

    if (forceExactN) {
      drawBatch(forceExactN);
      const pH = homeWins / n, pS = refSpCov / n, pT = refTotOver / n;
      const maxSeNow = Math.max(calcMcSe(pH, n), calcMcSe(pS, n), calcMcSe(pT, n));
      converged = maxSeNow <= targetSe;
      stopReason = converged ? "FIXED_N_MEETS_SE" : "FIXED_N_SPECIFIED";
      convergenceTrace.push({ n, pHome: pH, pSpread: pS, pOver: pT, maxSe: maxSeNow, maxDelta: null });
    } else {
      let stepCount = initN;
      while (n < maxN) {
        drawBatch(Math.min(stepCount, maxN - n));
        const pH = homeWins / n, pS = refSpCov / n, pT = refTotOver / n;
        const maxSeNow = Math.max(calcMcSe(pH, n), calcMcSe(pS, n), calcMcSe(pT, n));
        const maxDelta = (prevHomeWin === null)
          ? Infinity
          : Math.max(Math.abs(pH - prevHomeWin), Math.abs(pS - prevSpCov), Math.abs(pT - prevTotOver));
        convergenceTrace.push({
          n,
          pHome: Number(pH.toFixed(5)),
          pSpread: Number(pS.toFixed(5)),
          pOver: Number(pT.toFixed(5)),
          maxSe: Number(maxSeNow.toFixed(5)),
          maxDelta: Number.isFinite(maxDelta) ? Number(maxDelta.toFixed(5)) : null
        });
        if (prevHomeWin !== null && maxSeNow <= targetSe && maxDelta <= stabTol) {
          converged = true;
          stopReason = "CONVERGED_SE_AND_STABILITY";
          break;
        }
        prevHomeWin = pH; prevSpCov = pS; prevTotOver = pT;
        stepCount = batchN;
      }
    }

    const homes = homesAll.subarray(0, n);
    const aways = awaysAll.subarray(0, n);
    const margins = marginsAll.subarray(0, n);
    const totals = totalsAll.subarray(0, n);

    const sortedM = Array.from(margins).sort((x, y) => x - y);
    const sortedT = Array.from(totals).sort((x, y) => x - y);
    const pctAt = (arr, q) => arr[Math.min(arr.length - 1, Math.max(0, Math.floor(q * (arr.length - 1))))];

    const meanHomeExact = sumH / n;
    const meanAwayExact = sumA / n;
    const meanTotalExact = sumT / n;
    const meanMarginExact = sumM / n;

    const homeWinProb = homeWins / n;
    const awayWinProb = awayWins / n;
    const tieProb = ties / n;
    const mlSe = calcMcSe(homeWinProb, n);
    const refSpSe = calcMcSe(refSpCov / n, n);
    const refTotSe = calcMcSe(refTotOver / n, n);
    const maxSe = Math.max(mlSe, refSpSe, refTotSe);

    const topScores = Array.from(scoreCounts.entries())
      .sort((x, y) => y[1] - x[1])
      .slice(0, 9)
      .map(([k, cnt]) => {
        const [aS, hS] = k.split("-").map(Number);
        return { awayPts: aS, homePts: hS, prob: cnt / n, probPct: Number(((cnt / n) * 100.0).toFixed(2)), count: cnt };
      });

    function evalHomeSpread(homeLine) {
      const ln = Number(homeLine);
      let cov = 0, push = 0;
      for (let i = 0; i < n; i++) {
        const d = margins[i] + ln;
        if (d > 0) cov++;
        else if (d === 0) push++;
      }
      const coverProb = cov / n;
      const pushProb = push / n;
      const lossProb = (n - cov - push) / n;
      const se = calcMcSe(coverProb, n);
      return {
        homeLine: ln,
        coverProb, pushProb, lossProb,
        coverPct: Number((coverProb * 100.0).toFixed(2)),
        pushPct: Number((pushProb * 100.0).toFixed(2)),
        lossPct: Number((lossProb * 100.0).toFixed(2)),
        se, simSePct: Number((se * 100.0).toFixed(2)),
        ci95Lo: clamp(coverProb - 1.96 * se, 0, 1),
        ci95Hi: clamp(coverProb + 1.96 * se, 0, 1)
      };
    }

    function evalTotal(totLine) {
      const ln = Number(totLine);
      let ov = 0, push = 0;
      for (let i = 0; i < n; i++) {
        const d = totals[i] - ln;
        if (d > 0) ov++;
        else if (d === 0) push++;
      }
      const overProb = ov / n;
      const pushProb = push / n;
      const underProb = (n - ov - push) / n;
      const se = calcMcSe(overProb, n);
      return {
        totLine: ln,
        overProb, pushProb, underProb,
        overPct: Number((overProb * 100.0).toFixed(2)),
        pushPct: Number((pushProb * 100.0).toFixed(2)),
        underPct: Number((underProb * 100.0).toFixed(2)),
        se, simSePct: Number((se * 100.0).toFixed(2)),
        ci95Lo: clamp(overProb - 1.96 * se, 0, 1),
        ci95Hi: clamp(overProb + 1.96 * se, 0, 1)
      };
    }

    const result = {
      sport: sportKey,
      outcomeBasis: auth.outcomeBasis,
      otRecentered: auth.recenterForOt,
      otPreCenterOffset,
      otRatePct: Number(((otCount / n) * 100.0).toFixed(2)),
      otMeanLiftPts: Number((meanTotalExact - fairTotal).toFixed(2)),
      nDraws: n,
      maxDraws: capN,
      seedId: seedBase,
      seedHash: hashStr(seedBase),
      method: forceExactN ? "SEEDED_CORRELATED_JOINT_MC_FIXED" : "SEEDED_CORRELATED_JOINT_MC_ADAPTIVE",
      converged,
      stopReason,
      targetSe,
      maxSe,
      maxSePct: Number((maxSe * 100.0).toFixed(2)),
      convergenceTrace,
      meanHomeExact, meanAwayExact, meanTotalExact, meanMarginExact,
      meanHome: Number(meanHomeExact.toFixed(2)),
      meanAway: Number(meanAwayExact.toFixed(2)),
      meanTotal: Number(meanTotalExact.toFixed(2)),
      meanMargin: Number(meanMarginExact.toFixed(2)),
      sigmaMargin: Number(prm.sigmaMargin.toFixed(2)),
      sigmaTotal: Number(prm.sigmaTotal.toFixed(2)),
      homeWinProb, awayWinProb, tieProb,
      homeWinPct: Number((homeWinProb * 100.0).toFixed(2)),
      awayWinPct: Number((awayWinProb * 100.0).toFixed(2)),
      tiePct: Number((tieProb * 100.0).toFixed(2)),
      mlSe, simSePct: Number((mlSe * 100.0).toFixed(2)),
      mlCi95Lo: clamp(homeWinProb - 1.96 * mlSe, 0, 1),
      mlCi95Hi: clamp(homeWinProb + 1.96 * mlSe, 0, 1),
      marginP10: pctAt(sortedM, 0.10), marginP25: pctAt(sortedM, 0.25), marginP50: pctAt(sortedM, 0.50),
      marginP75: pctAt(sortedM, 0.75), marginP90: pctAt(sortedM, 0.90),
      totalP10: pctAt(sortedT, 0.10), totalP25: pctAt(sortedT, 0.25), totalP50: pctAt(sortedT, 0.50),
      totalP75: pctAt(sortedT, 0.75), totalP90: pctAt(sortedT, 0.90),
      homes, aways, margins, totals, topScores,
      evalHomeSpread, evalTotal
    };

    if (SIM_CACHE.size > 120) SIM_CACHE.delete(SIM_CACHE.keys().next().value);
    SIM_CACHE.set(cacheKey, result);
    return result;
  }

  // =========================================================================
  // 4. AUTOMATED DISTRIBUTION & MATHEMATICAL INTEGRITY VERIFIER
  // =========================================================================
  function verifyDistributionIntegrity(sim, vegasHomeSpread, vegasTotal) {
    const checks = [];
    const tol = 1e-6;
    const totDiff = Math.abs((sim.meanHomeExact + sim.meanAwayExact) - sim.meanTotalExact);
    const marDiff = Math.abs((sim.meanHomeExact - sim.meanAwayExact) - sim.meanMarginExact);
    checks.push({
      id: "SCORE_TOTAL_IDENTITY",
      pass: totDiff < tol,
      detail: `E[H] (${sim.meanHomeExact.toFixed(3)}) + E[A] (${sim.meanAwayExact.toFixed(3)}) = ${(sim.meanHomeExact + sim.meanAwayExact).toFixed(3)} == E[T] (${sim.meanTotalExact.toFixed(3)})`
    });
    checks.push({
      id: "SCORE_MARGIN_IDENTITY",
      pass: marDiff < tol,
      detail: `E[H] - E[A] = ${(sim.meanHomeExact - sim.meanAwayExact).toFixed(3)} == E[M] (${sim.meanMarginExact.toFixed(3)})`
    });
    const mlSum = sim.homeWinProb + sim.awayWinProb + sim.tieProb;
    checks.push({
      id: "MONEYLINE_NORMALIZATION",
      pass: Math.abs(mlSum - 1.0) < tol && sim.homeWinProb >= 0 && sim.awayWinProb >= 0 && sim.tieProb >= 0 && (sim.sport === "NFL" || sim.tieProb === 0),
      detail: `P(H) ${(sim.homeWinProb * 100).toFixed(2)}% + P(A) ${(sim.awayWinProb * 100).toFixed(2)}%${sim.sport === "NFL" ? ` + P(T) ${(sim.tieProb * 100).toFixed(2)}%` : ""} = ${(mlSum * 100).toFixed(4)}%`
    });
    const sp = sim.evalHomeSpread(vegasHomeSpread);
    const spSum = sp.coverProb + sp.pushProb + sp.lossProb;
    const spHalfOk = (Math.abs(vegasHomeSpread * 2) % 2 === 1) ? (sp.pushProb === 0) : true;
    checks.push({
      id: "SPREAD_NORMALIZATION",
      pass: Math.abs(spSum - 1.0) < tol && sp.coverProb >= 0 && sp.pushProb >= 0 && sp.lossProb >= 0 && spHalfOk,
      detail: `Spread ${vegasHomeSpread}: Cover ${(sp.coverProb * 100).toFixed(2)}% + Push ${(sp.pushProb * 100).toFixed(2)}% + Fail ${(sp.lossProb * 100).toFixed(2)}% = ${(spSum * 100).toFixed(4)}%`
    });
    const tot = sim.evalTotal(vegasTotal);
    const totSum = tot.overProb + tot.pushProb + tot.underProb;
    const totHalfOk = (Math.abs(vegasTotal * 2) % 2 === 1) ? (tot.pushProb === 0) : true;
    checks.push({
      id: "TOTAL_NORMALIZATION",
      pass: Math.abs(totSum - 1.0) < tol && tot.overProb >= 0 && tot.pushProb >= 0 && tot.underProb >= 0 && totHalfOk,
      detail: `Total ${vegasTotal}: Over ${(tot.overProb * 100).toFixed(2)}% + Push ${(tot.pushProb * 100).toFixed(2)}% + Under ${(tot.underProb * 100).toFixed(2)}% = ${(totSum * 100).toFixed(4)}%`
    });
    const spLo = sim.evalHomeSpread(vegasHomeSpread - 3.0);
    const spHi = sim.evalHomeSpread(vegasHomeSpread + 3.0);
    const totLo = sim.evalTotal(vegasTotal - 3.0);
    const totHi = sim.evalTotal(vegasTotal + 3.0);
    checks.push({
      id: "ALT_LINE_MONOTONICITY",
      pass: (spLo.coverProb <= sp.coverProb + 1e-12) && (sp.coverProb <= spHi.coverProb + 1e-12) && (totLo.overProb >= tot.overProb - 1e-12) && (tot.overProb >= totHi.overProb - 1e-12),
      detail: `Alt lines monotonic from identical joint distribution (N=${sim.nDraws.toLocaleString()})`
    });
    return { allPass: checks.every(c => c.pass), passed: checks.filter(c => c.pass).length, total: checks.length, checks };
  }

  // =========================================================================
  // 5. CANONICAL PROBABILITY CONTRACT BUILDER (SINGLE SHARED OUTPUT RECORD)
  // =========================================================================
  function buildCanonicalProbability(game, marketType, opts = {}) {
    const mk = String(marketType || "spread").toLowerCase();
    const resolved = resolveAuthoritativeSportOutput(game);
    const sport = resolved.sport;
    const auth = getSportAuthority(sport);
    const engPayload = game.v250Model || (game.rawGame && game.rawGame.v250_model) || {};
    const bd = engPayload.unit_breakdown || engPayload.ncaa_breakdown || engPayload.cbb_breakdown || {};
    const isScenario = Boolean(opts.isScenario);
    const isHistorical = (game.source === "LEDGER");
    const usePlatt = opts.expPlattOn !== undefined ? Boolean(opts.expPlattOn) : true;

    const fairHomeSpread = Number(opts.fairHomeSpread !== undefined ? opts.fairHomeSpread : resolved.fairHomeSpread);
    const fairTotal = Number(opts.fairTotal !== undefined ? opts.fairTotal : resolved.fairTotal);
    const vegasHomeSpread = Number(opts.vegasHomeSpread !== undefined ? opts.vegasHomeSpread : resolved.vegasHomeSpread);
    const vegasTotal = Number(opts.vegasTotal !== undefined ? opts.vegasTotal : resolved.vegasTotal);

    const evalLine = (mk === "spread")
      ? Number(opts.selectedLine !== undefined && opts.selectedLine !== null ? opts.selectedLine : vegasHomeSpread)
      : (mk === "total"
        ? Number(opts.selectedLine !== undefined && opts.selectedLine !== null ? opts.selectedLine : vegasTotal)
        : 0.0);
    const isAltLine = (mk === "spread" && Math.abs(evalLine - vegasHomeSpread) > 1e-6)
                   || (mk === "total" && Math.abs(evalLine - vegasTotal) > 1e-6);

    const sim = opts.sim || simulateJointGameAdaptive({
      seedId: game.gameId || game.key || "game",
      sport,
      fairHomeSpread,
      fairTotal,
      refHomeSpread: vegasHomeSpread,
      refTotal: vegasTotal,
      initN: opts.initN || DEFAULT_INIT_N,
      batchN: opts.batchN || DEFAULT_BATCH_N,
      maxN: opts.maxN || DEFAULT_MAX_N,
      targetSe: opts.targetSe || DEFAULT_TARGET_SE,
      exactN: opts.exactN || null
    });

    const spSim = sim.evalHomeSpread(mk === "spread" ? evalLine : vegasHomeSpread);
    const totSim = sim.evalTotal(mk === "total" ? evalLine : vegasTotal);
    const integrity = verifyDistributionIntegrity(sim, vegasHomeSpread, vegasTotal);

    const sr = game.spreadRecord || null;
    const tr = game.totalRecord || null;
    const mr = game.mlRecord || null;
    const spLam = Number(engPayload.sp_platt_lambda || auth.lamSp);
    const totLam = Number(engPayload.tot_platt_lambda || auth.lamTot);

    let sideLabel = "", pickHome = true, isUnder = false;
    let rawProb = 0.5, calibratedProb = 0.5, mcProb = 0.5, pushProb = 0.0, lossProb = 0.5;
    let mcSe = sim.mlSe, ebProb = null;
    let sideOdds = -110, oppOdds = -110, hasLiveOdds = true;
    let openLine = null, postedLine = null, closeLine = null, clvPts = null;
    let calcMethod = "";
    let tierBadge = "TOO_CLOSE", convLabel = "", isDiv = false, isGuard = false, revSteam = false, steamPts = 0;

    if (mk === "spread") {
      const modelPickHome = (vegasHomeSpread - fairHomeSpread) >= 0;
      pickHome = opts.forceSide ? (opts.forceSide === "HOME") : modelPickHome;
      const sideLine = pickHome ? evalLine : -evalLine;
      const sideFair = pickHome ? fairHomeSpread : -fairHomeSpread;
      const signedGap = sideLine - sideFair;
      const pickTeam = pickHome ? game.homeTeam : game.awayTeam;
      sideLabel = `${pickTeam} ${sideLine > 0 ? "+" : ""}${sideLine.toFixed(1)}`;

      mcProb = pickHome ? spSim.coverProb : spSim.lossProb;
      pushProb = spSim.pushProb;
      mcSe = spSim.se;

      rawProb = logisticProb(signedGap, auth.kSp, 1.0);
      const plattProb = usePlatt ? logisticProb(signedGap, auth.kSp, spLam) : rawProb;

      if (!isScenario && !isAltLine && pickHome === modelPickHome) {
        if (isHistorical && sr && sr.tip_win_pct !== undefined && sr.tip_win_pct !== null) {
          calibratedProb = clamp(Number(sr.tip_win_pct) / 100.0, 0.01, 0.99);
          calcMethod = `IMMUTABLE_LEDGER_RECEIPT (${auth.authorityEngine})`;
        } else if (engPayload.sp_win_prob !== undefined && engPayload.sp_win_prob !== null) {
          calibratedProb = clamp(Number(engPayload.sp_win_prob), 0.01, 0.99);
          calcMethod = `${auth.authorityEngine}_PLATT_EB (k=${auth.kSp}, lam=${spLam})`;
        } else {
          calibratedProb = plattProb;
          calcMethod = `${auth.authorityEngine}_PLATT (k=${auth.kSp}, lam=${spLam})`;
        }
        if (bd.sp_win_prob_raw || engPayload.sp_win_prob_raw) {
          rawProb = clamp(Number(bd.sp_win_prob_raw || engPayload.sp_win_prob_raw), 0.01, 0.99);
        }
        ebProb = (engPayload.sp_eb_mean || bd.sp_eb_mean) ? Number(engPayload.sp_eb_mean || bd.sp_eb_mean) : null;
      } else {
        calibratedProb = plattProb;
        calcMethod = isScenario
          ? `SCENARIO_${auth.authorityEngine}_PLATT (k=${auth.kSp}, lam=${usePlatt ? spLam : 1.0})`
          : `ALT_LINE_${auth.authorityEngine}_PLATT (k=${auth.kSp}, lam=${spLam})`;
      }

      const effWinProb = calibratedProb * (1.0 - pushProb);
      lossProb = Math.max(0, 1.0 - effWinProb - pushProb);
      calibratedProb = effWinProb;

      const p = game.spProp;
      const defaultSideOdds = (sr && sr.odds) || (p && p.baseOdds) || -110;
      const defaultOppOdds = (p && p.oppOdds) || -110;
      sideOdds = opts.selectedOdds !== undefined && opts.selectedOdds !== null ? Number(opts.selectedOdds) : Number(defaultSideOdds);
      oppOdds = opts.oppOdds !== undefined && opts.oppOdds !== null ? Number(opts.oppOdds) : Number(defaultOppOdds);

      const rawOpenH = game.openHomeSpread;
      openLine = (sr && sr.open_line !== undefined && sr.open_line !== null) ? Number(sr.open_line)
        : (rawOpenH !== null && rawOpenH !== undefined ? (pickHome ? Number(rawOpenH) : -Number(rawOpenH)) : null);
      postedLine = (sr && sr.posted_line !== undefined && sr.posted_line !== null) ? Number(sr.posted_line) : sideLine;
      closeLine = (sr && sr.closing_line !== undefined && sr.closing_line !== null) ? Number(sr.closing_line) : null;
      clvPts = (sr && sr.clv_pts !== undefined && sr.clv_pts !== null) ? Number(sr.clv_pts) : null;

      tierBadge = (sr && sr.tier_badge) || resolved.effectiveSpTier || (p && p.tierBadge) || "TOO_CLOSE";
      convLabel = (sr && sr.conv_label) || resolved.spreadGuardLabel || (p && p.convLabel) || "";
      isDiv = Boolean(tierBadge === "DIVERGENCE" || engPayload.divergence_quarantined);
      isGuard = resolved.spreadGuardActive;
      revSteam = Boolean(engPayload.reverse_steam_veto);
      steamPts = Number(engPayload.steam_for_pick !== undefined ? engPayload.steam_for_pick : (game.spreadSteamHome || 0));
    } else if (mk === "total") {
      const modelUnder = fairTotal < vegasTotal;
      isUnder = opts.totalDir ? (opts.totalDir === "U") : modelUnder;
      const dir = isUnder ? "U" : "O";
      const signedGap = isUnder ? (evalLine - fairTotal) : (fairTotal - evalLine);
      sideLabel = `${game.matchup} ${dir} ${evalLine.toFixed(1)}`;

      mcProb = isUnder ? totSim.underProb : totSim.overProb;
      pushProb = totSim.pushProb;
      mcSe = totSim.se;

      rawProb = logisticProb(signedGap, auth.kTot, 1.0);
      const plattProb = usePlatt ? logisticProb(signedGap, auth.kTot, totLam) : rawProb;

      if (!isScenario && !isAltLine && isUnder === modelUnder) {
        if (isHistorical && tr && tr.tip_win_pct !== undefined && tr.tip_win_pct !== null) {
          calibratedProb = clamp(Number(tr.tip_win_pct) / 100.0, 0.01, 0.99);
          calcMethod = `IMMUTABLE_LEDGER_RECEIPT (${auth.authorityEngine})`;
        } else if (engPayload.tot_win_prob !== undefined && engPayload.tot_win_prob !== null) {
          calibratedProb = clamp(Number(engPayload.tot_win_prob), 0.01, 0.99);
          calcMethod = `${auth.authorityEngine}_PLATT_EB (k=${auth.kTot}, lam=${totLam})`;
        } else {
          calibratedProb = plattProb;
          calcMethod = `${auth.authorityEngine}_PLATT (k=${auth.kTot}, lam=${totLam})`;
        }
        if (bd.tot_win_prob_raw || engPayload.tot_win_prob_raw) {
          rawProb = clamp(Number(bd.tot_win_prob_raw || engPayload.tot_win_prob_raw), 0.01, 0.99);
        }
        ebProb = (engPayload.tot_eb_mean || bd.tot_eb_mean) ? Number(engPayload.tot_eb_mean || bd.tot_eb_mean) : null;
      } else {
        calibratedProb = plattProb;
        calcMethod = isScenario
          ? `SCENARIO_${auth.authorityEngine}_PLATT (k=${auth.kTot}, lam=${usePlatt ? totLam : 1.0})`
          : `ALT_LINE_${auth.authorityEngine}_PLATT (k=${auth.kTot}, lam=${totLam})`;
      }

      const effWinProb = calibratedProb * (1.0 - pushProb);
      lossProb = Math.max(0, 1.0 - effWinProb - pushProb);
      calibratedProb = effWinProb;

      const p = game.totProp;
      const defaultSideOdds = (tr && tr.odds) || (p && p.baseOdds) || -110;
      const defaultOppOdds = (p && p.oppOdds) || -110;
      sideOdds = opts.selectedOdds !== undefined && opts.selectedOdds !== null ? Number(opts.selectedOdds) : Number(defaultSideOdds);
      oppOdds = opts.oppOdds !== undefined && opts.oppOdds !== null ? Number(opts.oppOdds) : Number(defaultOppOdds);

      openLine = (tr && tr.open_line !== undefined && tr.open_line !== null) ? Number(tr.open_line) : (game.openTotal !== null && game.openTotal !== undefined ? Number(game.openTotal) : null);
      postedLine = (tr && tr.posted_line !== undefined && tr.posted_line !== null) ? Number(tr.posted_line) : evalLine;
      closeLine = (tr && tr.closing_line !== undefined && tr.closing_line !== null) ? Number(tr.closing_line) : null;
      clvPts = (tr && tr.clv_pts !== undefined && tr.clv_pts !== null) ? Number(tr.clv_pts) : null;

      tierBadge = (tr && tr.tier_badge) || (p && p.tierBadge) || engPayload.tot_tier || "TOO_CLOSE";
      convLabel = (tr && tr.conv_label) || (p && p.convLabel) || engPayload.tot_conv_label || engPayload.tot_trigger_label || "";
      isDiv = Boolean(tierBadge === "DIVERGENCE" || engPayload.tot_divergence_quarantined);
      revSteam = Boolean(engPayload.tot_reverse_steam_veto);
      steamPts = Number(game.totalSteam || 0);
    } else {
      const modelPickHome = fairHomeSpread <= 0;
      pickHome = opts.forceSide ? (opts.forceSide === "HOME") : modelPickHome;
      const winTeam = pickHome ? game.homeTeam : game.awayTeam;
      const kMl = Number(engPayload.k_ml || auth.kMl);
      const signedMlGap = pickHome ? -fairHomeSpread : fairHomeSpread;

      rawProb = logisticProb(signedMlGap, kMl, 1.0);
      mcProb = pickHome ? sim.homeWinProb : sim.awayWinProb;
      pushProb = sim.tieProb;
      mcSe = sim.mlSe;

      if (!isScenario) {
        if (isHistorical && mr && mr.tip_win_pct !== undefined && mr.tip_win_pct !== null && (!opts.forceSide || mr.pick_team === winTeam)) {
          calibratedProb = clamp(Number(mr.tip_win_pct) / 100.0, 0.005, 0.995);
          calcMethod = `IMMUTABLE_LEDGER_ML (${auth.authorityEngine})`;
        } else if (pickHome && engPayload.ml_home_prob !== undefined && engPayload.ml_home_prob !== null) {
          calibratedProb = clamp(Number(engPayload.ml_home_prob), 0.005, 0.995);
          calcMethod = `${auth.authorityEngine}_ML (k_ML=${kMl})`;
        } else if (!pickHome && engPayload.ml_away_prob !== undefined && engPayload.ml_away_prob !== null) {
          calibratedProb = clamp(Number(engPayload.ml_away_prob), 0.005, 0.995);
          calcMethod = `${auth.authorityEngine}_ML (k_ML=${kMl})`;
        } else {
          calibratedProb = rawProb;
          calcMethod = `${auth.authorityEngine}_ML_LOGISTIC (k_ML=${kMl})`;
        }
      } else {
        calibratedProb = rawProb;
        calcMethod = `SCENARIO_${auth.authorityEngine}_ML (k_ML=${kMl})`;
      }

      const effWinProb = calibratedProb * (1.0 - pushProb);
      lossProb = Math.max(0, 1.0 - effWinProb - pushProb);
      calibratedProb = effWinProb;

      const hPxRaw = (game.homeMlOdds !== null && game.homeMlOdds !== undefined && Number.isFinite(Number(game.homeMlOdds))) ? Number(game.homeMlOdds) : null;
      const aPxRaw = (game.awayMlOdds !== null && game.awayMlOdds !== undefined && Number.isFinite(Number(game.awayMlOdds))) ? Number(game.awayMlOdds) : null;
      const recPx = (mr && mr.ml_odds !== null && mr.ml_odds !== undefined && Number.isFinite(Number(mr.ml_odds))) ? Number(mr.ml_odds) : null;

      let chosenPx = opts.selectedOdds !== undefined && opts.selectedOdds !== null ? Number(opts.selectedOdds) : (pickHome ? hPxRaw : aPxRaw);
      let otherPx = opts.oppOdds !== undefined && opts.oppOdds !== null ? Number(opts.oppOdds) : (pickHome ? aPxRaw : hPxRaw);
      if (chosenPx === null && recPx !== null) chosenPx = recPx;

      hasLiveOdds = chosenPx !== null && Number.isFinite(chosenPx) && chosenPx !== 0;
      sideOdds = hasLiveOdds ? chosenPx : -110;
      oppOdds = (otherPx !== null && Number.isFinite(otherPx) && otherPx !== 0) ? otherPx : null;
      sideLabel = `${winTeam} ML (${hasLiveOdds ? (sideOdds > 0 ? "+" + sideOdds : sideOdds) : "No Live Price"})`;

      const p = game.mlProp;
      tierBadge = (mr && mr.tier_badge) || (p && p.tierBadge) || "TOO_CLOSE";
      convLabel = (p && p.convLabel) || "";
      isDiv = Boolean(engPayload.divergence_quarantined);
      isGuard = Boolean(engPayload.ny6_cfp_guard || engPayload.bowl_dog_guard);
    }

    const noVig = calcNoVigPair(sideOdds, oppOdds);
    const ev = calcEvFull(calibratedProb, pushProb, sideOdds, opts.stake || 100.0, opts.executionCostPct || 0.0);
    const mcEv = calcEvFull(mcProb, pushProb, sideOdds, opts.stake || 100.0, opts.executionCostPct || 0.0);

    // ALL FIVE UNCERTAINTY COMPONENTS EXPLICITLY SEPARATED (Requirement 4):
    // 1. Monte Carlo numerical error (mcSe)
    // 2. Model parameter uncertainty (auth.modelParameterSe)
    // 3. Calibration uncertainty (auth.calibrationSe)
    // 4. Historical sampling uncertainty (opts.historicalSamplingSe || auth.defaultHistSamplingSe)
    // 5. Data-quality uncertainty (missing odds, post-start lock, divergence, feed drift)
    const histSamplingSe = Number(opts.historicalSamplingSe !== undefined ? opts.historicalSamplingSe : auth.defaultHistSamplingSe);
    const dataQualitySe = (!hasLiveOdds ? 0.015 : 0.0)
      + (game.lockIntegrity === "POST_START_LOCK_FLAG" ? 0.025 : 0.0)
      + (isDiv ? 0.030 : 0.0)
      + (resolved.parityNotes.length > 0 ? 0.010 : 0.0);
    const combinedSe = Math.sqrt(
      mcSe * mcSe +
      auth.modelParameterSe * auth.modelParameterSe +
      auth.calibrationSe * auth.calibrationSe +
      histSamplingSe * histSamplingSe +
      dataQualitySe * dataQualitySe
    );

    let freshnessStatus = "LIVE_VERIFIED";
    if (isHistorical) freshnessStatus = game.lockIntegrity || "LOCKED_HISTORICAL";
    else if (!hasLiveOdds) freshnessStatus = "MISSING_EXECUTABLE_ODDS";
    else if (game.lockedAtUtc) {
      const ageMin = (Date.now() - Date.parse(game.lockedAtUtc)) / 60000;
      if (Number.isFinite(ageMin) && ageMin > 240) freshnessStatus = `STALE_${Math.round(ageMin / 60)}H`;
    }

    const movement = {
      spreadMovePts: (game.openHomeSpread !== null && game.openHomeSpread !== undefined)
        ? Number((vegasHomeSpread - Number(game.openHomeSpread)).toFixed(2)) : null,
      totalMovePts: (game.openTotal !== null && game.openTotal !== undefined)
        ? Number((vegasTotal - Number(game.openTotal)).toFixed(2)) : null,
      moneylineMove: null,
      priceMove: null,
      openLine, postedLine, closeLine, clvPts
    };

    const record = {
      contractVersion: CONTRACT_VERSION,
      authorityEngine: auth.authorityEngine,
      authorityFile: auth.authorityFile,
      eventId: game.gameId || game.key,
      sport,
      market: mk,
      sideLabel,
      pickHome,
      isUnder,
      evalLine,
      isAltLine,
      modelVersion: resolved.engineVersion,
      predictionTimestamp: game.lockedAtUtc || game.commenceTime || new Date().toISOString(),
      inputSnapshotId: `${game.gameId || "evt"}@${game.lockedAtUtc || game.commenceTime || "live"}`,
      modelConfiguration: `${auth.authorityEngine}|${mk}|platt=${usePlatt ? 1 : 0}|alt=${isAltLine ? evalLine : "MAIN"}|scen=${isScenario ? 1 : 0}`,
      calculationMethod: calcMethod,
      dataFreshnessStatus: freshnessStatus,
      parityAudit: {
        status: resolved.parityStatus,
        notes: resolved.parityNotes
      },
      isOfficial: !isScenario,
      isScenario,

      probabilities: {
        rawModel: Number(rawProb.toFixed(6)),
        calibratedModel: Number(calibratedProb.toFixed(6)),
        monteCarlo: Number(mcProb.toFixed(6)),
        marketImplied: Number(noVig.impliedA.toFixed(6)),
        noVigMarket: Number(noVig.noVigA.toFixed(6)),
        scenarioAdjusted: isScenario ? Number(calibratedProb.toFixed(6)) : null,
        historicalObserved: opts.historicalObserved !== undefined ? opts.historicalObserved : null,
        push: Number(pushProb.toFixed(6)),
        loss: Number(lossProb.toFixed(6)),
        ebMean: ebProb
      },

      uncertainty: {
        monteCarloSe: Number(mcSe.toFixed(6)),
        monteCarloCi95: [Number(clamp(mcProb - 1.96 * mcSe, 0, 1).toFixed(4)), Number(clamp(mcProb + 1.96 * mcSe, 0, 1).toFixed(4))],
        modelParameterSe: auth.modelParameterSe,
        calibrationSe: auth.calibrationSe,
        historicalSamplingSe: Number(histSamplingSe.toFixed(4)),
        dataQualitySe: Number(dataQualitySe.toFixed(4)),
        combinedSe: Number(combinedSe.toFixed(4)),
        reliabilityNote: `Monte Carlo SE (±${(mcSe * 100).toFixed(2)}%) measures numerical precision ONLY — total forecast uncertainty is ±${(combinedSe * 100).toFixed(2)}% across model, calibration, sampling, and data-quality risk.`
      },

      marketPrice: {
        selectedOdds: sideOdds,
        oppositeOdds: noVig.oddsB,
        oppOddsEstimated: noVig.oppEstimated,
        hasExecutableOdds: hasLiveOdds,
        holdPct: noVig.holdPct,
        noVigMethod: noVig.method
      },
      ev,
      mcEv,
      edgeVsNoVigPp: Number(((ev.condWinProb - noVig.noVigA) * 100.0).toFixed(2)),
      mcEdgeVsNoVigPp: Number((((mcProb / Math.max(1e-9, 1.0 - pushProb)) - noVig.noVigA) * 100.0).toFixed(2)),
      movement,
      sim,
      integrity,
      context: {
        tierBadge, convLabel, isDiv, isGuard, revSteam, steamPts,
        fairHomeSpread, fairTotal, vegasHomeSpread, vegasTotal,
        isPostStartLock: game.lockIntegrity === "POST_START_LOCK_FLAG",
        hasMissingOdds: !hasLiveOdds
      }
    };

    record.decision = evaluateDecisionWithSafeguards(record, opts);
    return record;
  }

  // =========================================================================
  // 6. CONSERVATIVE DECISION POLICY & UNCERTAINTY SAFEGUARDS
  // =========================================================================
  const DECISION_POLICY = {
    version: "v2.1_conservative_safeguards",
    betMinEvPct: 3.0,
    betStandaloneEvPct: 5.0,
    betMinEdgeOverBePp: 1.5,
    watchMinEvPct: -1.0,
    mcZMultiplier: 1.96,
    description: "BET requires: (1) executable sportsbook odds present, (2) zero Divergence/Guardrail/Reverse-Steam vetoes, (3) push-adjusted EV >= +3.0% (with engine SMASH) or >= +5.0% standalone, (4) conditional edge over break-even >= +1.5 pp, AND (5) edge strictly exceeds 1.96 * Monte Carlo SE."
  };

  function evaluateDecisionWithSafeguards(canonRec, opts = {}) {
    const evPct = canonRec.ev.evPct;
    const condWin = canonRec.ev.condWinProb;
    const beProb = canonRec.ev.breakEvenProb;
    const edgeOverBe = condWin - beProb;
    const edgeOverBePp = Number((edgeOverBe * 100.0).toFixed(2));
    const mcSe = canonRec.uncertainty.monteCarloSe;
    const mcMargin = DECISION_POLICY.mcZMultiplier * mcSe;
    const ctx = canonRec.context;
    const isSmash = opts.isSmash !== undefined ? Boolean(opts.isSmash) : (ctx.tierBadge === "SMASH");

    const reasons = [], supporting = [], contradicting = [], unresolved = [], flipConditions = [];
    let verdict = "PASS", ruleApplied = "INSUFFICIENT_EDGE_PASS";

    if (ctx.hasMissingOdds) {
      unresolved.push("Executable sportsbook odds unavailable (evaluated at -110 reference only).");
      reasons.push({ ok: false, code: "PRICE_UNAVAILABLE", text: "No live executable price; BET blocked until live sportsbook odds populate." });
    }
    if (ctx.isPostStartLock) {
      unresolved.push("Snapshot stamped after scheduled start (POST_START_LOCK_FLAG).");
      reasons.push({ ok: false, code: "POST_START_LOCK_FLAG", text: "Post-start snapshot timestamp — flagged in provenance audit." });
    }
    if (!canonRec.sim.converged) {
      unresolved.push(`Simulation reached N_max=${canonRec.sim.nDraws.toLocaleString()} (SE ±${(mcSe * 100).toFixed(2)}%).`);
    }

    if (ctx.isDiv) {
      verdict = "WATCH";
      ruleApplied = "DIVERGENCE_QUARANTINE_WATCH";
      contradicting.push("Model fair line diverges beyond market outlier quarantine cap.");
      reasons.push({ ok: false, code: "DIVERGENCE_QUARANTINE", text: "Model diverges past outlier cap — quarantined as potential unpriced blind spot." });
      flipConditions.push("Verify active QB/star injury wire; re-evaluate only if zero unpriced news exists and line moves inside cap.");
    } else if (ctx.isGuard) {
      verdict = "PASS";
      ruleApplied = "STRUCTURAL_GUARDRAIL_VETO";
      contradicting.push(ctx.convLabel || "Blocked by sport-specific historical guardrail.");
      reasons.push({ ok: false, code: "GUARDRAIL_VETO", text: ctx.convLabel || "Blocked by sport-specific historical guardrail." });
      flipConditions.push("Hard structural veto — cannot flip to BET on price movement alone.");
    } else if (ctx.revSteam) {
      verdict = "WATCH";
      ruleApplied = "REVERSE_STEAM_WATCH";
      contradicting.push(`Sharp reverse steam moved against pick (${ctx.steamPts > 0 ? "+" : ""}${Number(ctx.steamPts).toFixed(1)} pts) without a priced injury.`);
      reasons.push({ ok: false, code: "REVERSE_STEAM_CONFLICT", text: "Sharp reverse steam contradicts model side without verified injury coverage." });
      flipConditions.push("Confirm zero unreported scratches and wait for steam stabilization.");
    } else if (ctx.hasMissingOdds) {
      verdict = (evPct >= DECISION_POLICY.betMinEvPct) ? "WATCH" : "PASS";
      ruleApplied = "MISSING_EXECUTABLE_ODDS_GUARD";
      flipConditions.push("Requires verified executable sportsbook price before BET eligibility.");
    } else if (evPct >= DECISION_POLICY.betMinEvPct && edgeOverBePp >= DECISION_POLICY.betMinEdgeOverBePp && (isSmash || evPct >= DECISION_POLICY.betStandaloneEvPct)) {
      if (edgeOverBe <= mcMargin) {
        verdict = "WATCH";
        ruleApplied = "MC_UNCERTAINTY_SAFEGUARD_WATCH";
        supporting.push(`Point-estimate push-adjusted EV is +${evPct.toFixed(2)}% (+${edgeOverBePp.toFixed(2)} pp vs break-even).`);
        contradicting.push(`Modeled edge (+${edgeOverBePp.toFixed(2)} pp) <= 95% MC numerical error bound (±${(mcMargin * 100).toFixed(2)} pp).`);
        reasons.push({ ok: false, code: "MC_UNCERTAINTY_EXCEEDS_EDGE", text: `Downgraded BET -> WATCH: edge (+${edgeOverBePp.toFixed(2)} pp) <= 1.96*MC SE (±${(mcMargin * 100).toFixed(2)} pp).` });
        flipConditions.push("Requires stronger line edge clearly exceeding 1.96 * Monte Carlo SE.");
      } else {
        verdict = "BET";
        ruleApplied = isSmash ? "OFFICIAL_SMASH_POSITIVE_EV_BET" : "STANDALONE_POSITIVE_EV_BET";
        supporting.push(`Push-adjusted EV +${evPct.toFixed(2)}% at actual odds (${canonRec.marketPrice.selectedOdds}); +${edgeOverBePp.toFixed(2)} pp over break-even.`);
        supporting.push(`Clears 95% simulation uncertainty bound (+${edgeOverBePp.toFixed(2)} pp > ±${(mcMargin * 100).toFixed(2)} pp).`);
        reasons.push({ ok: true, code: "POSITIVE_EV_AFTER_VIG", text: `Push-adjusted EV +${evPct.toFixed(2)}% at ${canonRec.marketPrice.selectedOdds} (+${edgeOverBePp.toFixed(2)} pp over break-even).` });
        if (isSmash) {
          supporting.push(`Cleared ${canonRec.authorityEngine} convergence & calibration gates (SMASH).`);
          reasons.push({ ok: true, code: "ENGINE_CONVERGENCE_PASS", text: `Cleared ${canonRec.authorityEngine} convergence & calibration gates.` });
        }
        if (!ctx.isPostStartLock) reasons.push({ ok: true, code: "PROVENANCE_CLEAN", text: "Pre-start pricing verified with zero guardrail conflicts." });
        flipConditions.push(`Downgrades to WATCH/PASS if price worsens past ${(beProb * 100 + DECISION_POLICY.betMinEdgeOverBePp).toFixed(1)}% break-even or reverse steam fires.`);
      }
    } else if (evPct >= DECISION_POLICY.watchMinEvPct && edgeOverBePp >= -0.5) {
      verdict = "WATCH";
      ruleApplied = "MARGINAL_EDGE_WATCH";
      supporting.push(`Directional lean (${(condWin * 100).toFixed(2)}% cond. win vs ${(beProb * 100).toFixed(2)}% BE).`);
      contradicting.push(`EV (${evPct >= 0 ? "+" : ""}${evPct.toFixed(2)}%) below standalone BET hurdle (+${DECISION_POLICY.betStandaloneEvPct.toFixed(1)}%).`);
      reasons.push({ ok: true, code: "MARGINAL_EDGE", text: `Directional lean (${(condWin * 100).toFixed(1)}% vs ${(beProb * 100).toFixed(1)}% BE; EV ${evPct >= 0 ? "+" : ""}${evPct.toFixed(2)}%), below BET hurdle.` });
      flipConditions.push(`Upgrades to BET if price/line lifts EV >= +${DECISION_POLICY.betStandaloneEvPct.toFixed(1)}% (or >= +${DECISION_POLICY.betMinEvPct.toFixed(1)}% with SMASH).`);
    } else {
      verdict = "PASS";
      ruleApplied = "NEGATIVE_EV_PASS";
      contradicting.push(`Negative push-adjusted EV (${evPct.toFixed(2)}%; ${edgeOverBePp.toFixed(2)} pp vs break-even) after vig.`);
      reasons.push({ ok: false, code: "INSUFFICIENT_EDGE", text: `Negative push-adjusted EV (${evPct.toFixed(2)}% EV; ${edgeOverBePp.toFixed(2)} pp vs break-even) after vig.` });
      flipConditions.push(`Requires >= ${Math.max(1.5, Math.abs(edgeOverBePp) * 0.25).toFixed(1)}-pt favorable line move or confirmed opponent starter scratch.`);
    }

    return {
      verdict, ruleApplied,
      policyVersion: DECISION_POLICY.version,
      policySummary: DECISION_POLICY.description,
      thresholds: {
        betMinEvPct: DECISION_POLICY.betMinEvPct,
        betStandaloneEvPct: DECISION_POLICY.betStandaloneEvPct,
        betMinEdgeOverBePp: DECISION_POLICY.betMinEdgeOverBePp,
        mcUncertaintyBoundPp: Number((mcMargin * 100.0).toFixed(2))
      },
      reasons, supporting, contradicting, unresolved, flipConditions
    };
  }

  // =========================================================================
  // 7. CROSS-MODULE RECONCILIATION DIAGNOSTIC
  // =========================================================================
  function reconcileModules(game, screenValues = {}) {
    const canonSp = buildCanonicalProbability(game, "spread", { isScenario: false });
    const canonTot = buildCanonicalProbability(game, "total", { isScenario: false });
    const canonMl = buildCanonicalProbability(game, "moneyline", { isScenario: false });

    const expected = {
      mlHomeProb: canonMl.pickHome ? canonMl.probabilities.calibratedModel : (1.0 - canonMl.probabilities.calibratedModel - canonMl.probabilities.push),
      spreadCalProb: canonSp.probabilities.calibratedModel,
      spreadPushProb: canonSp.probabilities.push,
      totalOverMcProb: canonTot.sim.evalTotal(canonTot.context.vegasTotal).overProb,
      totalUnderMcProb: canonTot.sim.evalTotal(canonTot.context.vegasTotal).underProb,
      totalCalProb: canonTot.probabilities.calibratedModel,
      spreadEvPct: canonSp.ev.evPct,
      totalEvPct: canonTot.ev.evPct,
      modelUncertaintySe: canonSp.uncertainty.combinedSe
    };

    const screens = ["prob_explorer", "scenario_lab", "decision_inspector"];
    const metricDefs = [
      { key: "mlHomeProb",         label: "Moneyline Home Prob",    isEv: false, src: canonMl.calculationMethod },
      { key: "spreadCalProb",      label: "Spread Calibrated Prob", isEv: false, src: canonSp.calculationMethod },
      { key: "spreadPushProb",     label: "Spread Push Prob",       isEv: false, src: canonSp.sim.method },
      { key: "totalOverMcProb",    label: "Total Over MC Prob",     isEv: false, src: canonTot.sim.method },
      { key: "totalUnderMcProb",   label: "Total Under MC Prob",    isEv: false, src: canonTot.sim.method },
      { key: "totalCalProb",       label: "Total Calibrated Prob",  isEv: false, src: canonTot.calculationMethod },
      { key: "spreadEvPct",        label: "Spread Expected Value%", isEv: true,  src: "calcEvFull(calibrated, push, actualOdds)" },
      { key: "totalEvPct",         label: "Total Expected Value%",  isEv: true,  src: "calcEvFull(calibrated, push, actualOdds)" },
      { key: "modelUncertaintySe", label: "Total Forecast Uncert.", isEv: false, src: "quadrature(MC, Model, Cal, Hist, DataQ)" }
    ];

    const rows = metricDefs.map(md => {
      const expVal = expected[md.key];
      const tol = md.isEv ? RECON_EV_TOL : RECON_PROB_TOL;
      const byScreen = {};
      let maxDiff = 0, anyMismatch = false;
      screens.forEach(sc => {
        const sObj = screenValues[sc] || expected;
        const disp = sObj[md.key] !== undefined ? Number(sObj[md.key]) : expVal;
        const diff = Math.abs(disp - expVal);
        if (diff > maxDiff) maxDiff = diff;
        if (diff > tol) anyMismatch = true;
        byScreen[sc] = { displayed: disp, diff, ok: diff <= tol };
      });
      return {
        metric: md.label, key: md.key, isEv: md.isEv, expected: expVal,
        byScreen, maxDiff, sourceCalculation: md.src,
        authorityEngine: canonSp.authorityEngine,
        modelVersion: canonSp.modelVersion,
        status: anyMismatch ? "DISCREPANCY_WARNING" : "RECONCILED"
      };
    });

    const warnings = rows.filter(r => r.status !== "RECONCILED");
    return {
      eventId: canonSp.eventId,
      authorityEngine: canonSp.authorityEngine,
      modelVersion: canonSp.modelVersion,
      snapshotId: canonSp.inputSnapshotId,
      allReconciled: warnings.length === 0,
      warningCount: warnings.length,
      canonSp, canonTot, canonMl, expected, rows
    };
  }

  root.DixPixCanonical = {
    version: CONTRACT_VERSION,
    DECISION_POLICY,
    SPORT_AUTHORITIES,
    getSportAuthority,
    resolveAuthoritativeSportOutput,
    americanToDecimal,
    impliedProb,
    calcNoVigPair,
    calcEvFull,
    calcMcSe,
    simulateJointGameAdaptive,
    verifyDistributionIntegrity,
    buildCanonicalProbability,
    evaluateDecisionWithSafeguards,
    reconcileModules
  };
})(typeof window !== "undefined" ? window : globalThis);
