/**
 * DIXPIX NEXT-GENERATION ANALYTICAL SUITE (js/quant_lab.js v2.1 — Canonical Probability Contract + Cross-Module Reconciliation)
 * =============================================================================
 * Win98 Classic Dark 3-Tab Analytical Suite on top of DixPix's three independent
 * sport engines (NFL_CORE_ENGINE, NCAA_CORE_ENGINE, NCAAB_CORE_ENGINE) via
 * js/canonical_probability.js v2.1 — 100% isolated from Tip, Balls Deep, 6-Pack,
 * Porky's, DaVinci Studio & Historical Ledger:
 *
 *   1. PROBABILITY EXPLORER  (data-view="prob_explorer")
 *   2. SCENARIO LAB          (data-view="scenario_lab")
 *   3. DECISION INSPECTOR    (data-view="decision_inspector")
 *
 * v2.1 Phase 2 Upgrades:
 *   - Routes all three tabs through DixPixCanonical (single shared probability contract)
 *   - Separates all 7 probability types & all 5 uncertainty components explicitly
 *   - Adaptive Monte Carlo precision + 6-check Distribution Integrity audit + OT basis disclosure
 *   - Conservative Decision Policy with 1.96 * MC SE guard & 9-metric Cross-Module Reconciliation table
 *   - Preserves 60fps DOM-preserving sliders, interactive draggable CDF, Receipt Audit & ESPN box sync
 */
(function (root) {
  "use strict";

  const STORAGE_SCENARIOS = "dixpix_quant_scenarios_v1";
  const SIM_N = 4000;

  function getCanonical() {
    return (root && root.DixPixCanonical) ? root.DixPixCanonical : null;
  }

  // =========================================================================
  // 1. PURE MATHEMATICAL UTILITIES & CANONICAL CONTRACT DELEGATES
  // =========================================================================
  function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, Number(v || 0)));
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtSigned(v, dec = 1) {
    const n = Number(v);
    if (!Number.isFinite(n)) return "--";
    return (n > 0 ? "+" : "") + n.toFixed(dec);
  }

  function fmtOdds(o) {
    const n = Math.round(Number(o));
    if (!Number.isFinite(n) || n === 0) return "-110";
    return (n > 0 ? "+" : "") + n;
  }

  function fmtPct(p, dec = 2) {
    if (p === null || p === undefined || !Number.isFinite(Number(p))) return "--";
    return (Number(p) * 100.0).toFixed(dec) + "%";
  }

  function americanToDecimal(odds) {
    const C = getCanonical();
    if (C && typeof C.americanToDecimal === "function") return C.americanToDecimal(odds);
    const o = Number(odds);
    if (!Number.isFinite(o) || o === 0) return 1.9090909091;
    return o > 0 ? (o / 100.0) + 1.0 : (100.0 / Math.abs(o)) + 1.0;
  }

  function impliedProb(odds) {
    const C = getCanonical();
    if (C && typeof C.impliedProb === "function") return C.impliedProb(odds);
    const o = Number(odds);
    if (!Number.isFinite(o) || o === 0) return 110.0 / 210.0;
    return o < 0 ? Math.abs(o) / (Math.abs(o) + 100.0) : 100.0 / (o + 100.0);
  }

  function noVigPair(oddsA, oddsB) {
    const C = getCanonical();
    if (C && typeof C.calcNoVigPair === "function") {
      const nv = C.calcNoVigPair(oddsA, oddsB);
      return {
        probA: nv.noVigA,
        probB: nv.noVigB,
        impliedA: nv.impliedA,
        impliedB: nv.impliedB,
        oddsA: nv.oddsA,
        oddsB: nv.oddsB,
        oppEstimated: nv.oppEstimated,
        holdPct: nv.holdPct,
        method: nv.method
      };
    }
    const a = impliedProb(oddsA);
    const b = impliedProb(oddsB !== undefined && oddsB !== null ? oddsB : -110);
    const sum = a + b || 1.0;
    return { probA: a / sum, probB: b / sum, impliedA: a, impliedB: b, holdPct: (sum - 1.0) * 100.0 };
  }

  function calcEvWithPush(winProb, pushProb, americanOdds) {
    const C = getCanonical();
    if (C && typeof C.calcEvFull === "function") {
      return C.calcEvFull(winProb, pushProb, americanOdds, 100.0, 0.0);
    }
    const pW = clamp(winProb, 0, 1);
    const pP = clamp(pushProb, 0, 1 - pW);
    const pL = Math.max(0, 1.0 - pW - pP);
    const b = americanToDecimal(americanOdds) - 1.0;
    const ev = (pW * b) - pL;
    const effDen = Math.max(1e-6, pW + pL);
    const condWin = pW / effDen;
    const beProb = 1.0 / (b + 1.0);
    const fullK = b > 0 ? ((pW * b) - pL) / b : 0.0;
    const qkRaw = fullK > 0 ? fullK * 0.25 * 100.0 : 0.0;
    return {
      evPct: Number((ev * 100.0).toFixed(2)),
      breakEvenPct: Number((beProb * 100.0).toFixed(2)),
      condWinPct: Number((condWin * 100.0).toFixed(2)),
      quarterKellyPct: Number(Math.min(4.0, qkRaw).toFixed(2)),
      isKellyCapped: qkRaw > 4.0
    };
  }

  // =========================================================================
  // 2. PROPRIETARY-SAFE WIN98 HOVER / TAP EXPLAINER REGISTRY
  //    Uses DixPix's native #dixpix-popover (registerTipHTML) — ZERO formula leakage!
  // =========================================================================
  function regTip(key, title, badgeTxt, whatItDoes, howItCorrelates, affectsList) {
    const rows = [];
    if (howItCorrelates) {
      rows.push(`<div class="dp-pop-row"><span class="dp-pop-k">Correlation</span><span class="dp-pop-v" style="color:var(--cyan);">${esc(howItCorrelates)}</span></div>`);
    }
    if (affectsList) {
      rows.push(`<div class="dp-pop-row"><span class="dp-pop-k">Ripples Into</span><span class="dp-pop-v">${esc(affectsList)}</span></div>`);
    }
    const html = `
      <div class="dp-pop-head"><span>${esc(title)}</span><span style="color:var(--gold);">${esc(badgeTxt || "GUIDE")}</span></div>
      <div class="dp-pop-why">${esc(whatItDoes)}</div>
      ${rows.length ? `<div class="dp-pop-rows">${rows.join("")}</div>` : ""}
    `;
    if (typeof root.registerTipHTML === "function") {
      return root.registerTipHTML(key, html);
    }
    return key;
  }

  function tipAttr(key) {
    return `class="has-tip" data-tip-key="${esc(key)}" data-tip-tap="1"`;
  }

  function registerStaticQuantTips() {
    // --- SCENARIO LAB TOGGLES (Proprietary-safe, zero constants/equations) ---
    regTip(
      "ql_tip_phi",
      "HARMONIC SCALING LAYER",
      "MODEL LAYER",
      "Toggles DixPix's proprietary harmonic scaling layer on margin and scoring shifts. Turning it OFF lets you see how raw adjustments behave without geometric scaling.",
      "Amplifies or dampens roster and matchup margin shifts cleanly across both sides of the ball.",
      "Fair Spread, Combined Total, Win %, Spread EV%"
    );
    regTip(
      "ql_tip_fib",
      "NOISE-FILTER BUFFER",
      "EDGE GATE",
      "Toggles our inner noise-filtering cushion that separates genuine playable mispricings from tight sportsbook noise. Turning it OFF lowers the hurdle for marginal leans to classify as BET.",
      "Tighter buffers demand stronger separation between Fair Line and Market before upgrading a verdict.",
      "SCENARIO BET / WATCH / PASS Classification"
    );
    regTip(
      "ql_tip_platt",
      "PROBABILITY CALIBRATION",
      "CALIBRATION",
      "Toggles historical probability calibration. Raw simulation percentages can run overly confident at extreme margins; calibration tempers them so projected win rates track long-term observed outcomes.",
      "Directly tempers Spread Cover % and Total % toward realistic hit rates without changing the projected score.",
      "Cover %, Spread EV%, Total EV%, Verdict"
    );
    regTip(
      "ql_tip_preset_base",
      "CONVENTIONAL BASELINE PRESET",
      "ABLA. PRESET",
      "Switches all three experimental layers (Harmonic Scaling, Noise Buffer, and Probability Calibration) OFF simultaneously so you can benchmark the raw conventional model.",
      "Shows uncalibrated win probabilities and raw spread/total moves for A/B comparison.",
      "All Scenario Table & Verdict Outputs"
    );
    regTip(
      "ql_tip_preset_full",
      "FULL GEOMETRIC PRESET",
      "DIXPIX STACK",
      "Restores the complete DixPix multi-layer modeling stack (Harmonic Scaling, Noise Buffer, and Calibration all ON).",
      "Matches production discipline while remaining 100% isolated inside Scenario Lab.",
      "All Scenario Table & Verdict Outputs"
    );

    // --- SCENARIO LAB SLIDERS ---
    regTip(
      "ql_tip_sc_qb",
      "QB1 / STAR AVAILABILITY SHIFT",
      "ROSTER IMPACT",
      "Simulates a starting quarterback or star player downgrade, injury limitation, or backup replacement relative to the home side (negative hurts Home; positive helps Home).",
      "Moves Fair Spread and Home Win % directly while also shifting the Combined Total because offensive efficiency changes.",
      "Fair Spread, Combined Total, Win %, EV%, Player Props"
    );
    regTip(
      "ql_tip_sc_ol",
      "TRENCH / DEFENSIVE PERSONNEL SHIFT",
      "UNIT DEPTH",
      "Simulates offensive line injuries, front-seven absences, or key rotation/rebounding depth swings for the matchup.",
      "Shifts expected scoring margin and cover probability without artificially inflating game tempo.",
      "Home/Away Score, Fair Spread, Win %, Cover %, Rush/Pass Props"
    );
    regTip(
      "ql_tip_sc_pace",
      "GAME PACE / TEMPO MULTIPLIER",
      "POSSESSIONS",
      "Tests a faster shootout tempo (+%) versus a slower clock-grinding game script (-%) relative to both teams' baseline pace.",
      "Scales total plays or possessions up/down, driving Combined Total and Total EV% while keeping the point spread nearly neutral.",
      "Combined Total, Home & Away Scores, Total EV%, Volume Props"
    );
    regTip(
      "ql_tip_sc_hfa",
      "HOME-FIELD ADVANTAGE (HFA)",
      "VENUE EDGE",
      "Adjusts venue/crowd advantage in points — slide down to 0.00 to simulate a neutral-site game or up for hostile primetime environments.",
      "Shifts Home vs. Away scoring symmetrically: Fair Spread and Win % move while Combined Total stays unchanged.",
      "Fair Spread, Home Win %, Spread Cover %, Spread EV%"
    );
    regTip(
      "ql_tip_sc_wind",
      "KICKOFF WIND & AERODYNAMIC DRAG",
      "WEATHER PHYSICS",
      "Tests sustained outdoor stadium wind speed using DixPix's live weather-drag engine (disabled automatically when Dome is checked).",
      "Higher wind suppresses passing/kicking efficiency, pulling the Combined Total down (favoring Unders) and slightly compressing large favorites.",
      "Combined Total, Total EV%, Passing & Kicking Environment"
    );
    regTip(
      "ql_tip_sc_sightline",
      "ARENA SIGHTLINE BACKDROP",
      "SHOOTING ENV",
      "Tests shooting backdrop changes from familiar campus gyms to neutral arenas, MTE ballrooms, or cavernous NFL domes.",
      "Unfamiliar depth-perception backdrops suppress perimeter shooting efficiency, pulling projected Combined Total lower.",
      "Combined Total, Total EV%, Team Scoring Projections"
    );
    regTip(
      "ql_tip_sc_precip",
      "PRECIPITATION & DOME LOCK",
      "SURFACE / AIR",
      "Tests wet/slick field precipitation (mm/hr) or checks Dome to lock out all outdoor wind and precipitation effects.",
      "Increased precipitation reduces scoring efficiency and drags Combined Total downward; toggling Dome restores clean indoor scoring conditions.",
      "Combined Total, Total EV%, Turnover / Ball-Handling Risk"
    );
    regTip(
      "ql_tip_sc_override",
      "DIRECT SPREAD & TOTAL OVERRIDE",
      "MANUAL SCRIPT",
      "Lets you directly nudge the simulated Spread (left slider) and Total (right slider) on top of the physics controls to test any custom 'what-if' outcome.",
      "Propagates immediately through the joint score simulator, Win %, Cover %, EV%, and correlated player projections without altering official picks.",
      "Projected Scores, Win %, Spread/Total EV%, Player Props"
    );

    // --- SCENARIO LAB OUTPUT PANELS ---
    regTip(
      "ql_tip_sc_compare",
      "BASELINE vs SCENARIO vs MARKET",
      "3-STATE VIEW",
      "Compares three isolated realities side-by-side: Original (DixPix official immutable model), Scenario (your live slider adjustments), and Market (current Vegas consensus).",
      "Official model predictions and historical ledger entries are strictly locked and never overwritten by Scenario Lab edits.",
      "Scores, Spread, Total, Win %, Cover %, EV%, Verdict"
    );
    regTip(
      "ql_tip_sc_tornado",
      "SENSITIVITY ANALYSIS (PERTURBATIONS)",
      "LEVERAGE RANK",
      "Automatically bumps one input at a time from your current scenario to rank which assumption moves Win %, Total, and EV% the most.",
      "Highlights your biggest blind-spot risk (e.g., QB news vs. weather). Measures model sensitivity, not real-world causation.",
      "Ranked Impact on Win %, Total & Spread EV%"
    );
    regTip(
      "ql_tip_sc_props",
      "SCENARIO-ADJUSTED PLAYER PROPS",
      "CORRELATED PROPS",
      "Recalculates key player stat lines dynamically as your scenario shifts scoring margin, pace, and implied team totals.",
      "Higher team totals and faster pace lift passing/scoring volume; wider leads shift football scripts toward rushing.",
      "Projected Stat Lines & Implied Hit %"
    );
    regTip(
      "ql_tip_sc_vault",
      "LOCAL SCENARIO VAULT",
      "ISOLATED SAVE",
      "Snapshots your custom slider setups in local browser storage so you can reload, compare, or export JSON files later.",
      "Saved scenarios live separately from official DixPix picks and never touch the graded ledger.",
      "Save, Reload, Delete & JSON Export"
    );

    // --- PROB EXPLORER TOOLTIPS ---
    regTip(
      "ql_tip_pe_score",
      "EXPECTED SCORE & RANGE",
      "JOINT SIM",
      "Mean simulated Home and Away score across thousands of deterministic seeded game outcomes, plus the P10–P90 plausible total scoring range.",
      "Wider P10–P90 bands reflect higher scoring variance, meaning totals and margins swing more dramatically.",
      "Margin, Total & Scoreline Probabilities"
    );
    regTip(
      "ql_tip_pe_win",
      "COHERENT WIN PROBABILITY",
      "MONEYLINE",
      "Exact percentage of simulated games won outright by each team, derived from the same joint score distribution as Spread and Total.",
      "Sim SE measures Monte Carlo sampling precision only — NOT certainty that the model's premise is guaranteed.",
      "Outright Moneyline Value & Margin Center"
    );
    regTip(
      "ql_tip_pe_margin",
      "SCORING MARGIN DISTRIBUTION",
      "SPREAD RANGE",
      "Median margin plus the interquartile range (middle 50% of outcomes) and P10–P90 tail bounds from the Home team's perspective.",
      "Shows how frequently common key margins occur and how much tail risk surrounds the point spread.",
      "Spread Cover %, Push % & Alternate Lines"
    );
    regTip(
      "ql_tip_pe_fair",
      "FAIR LINE vs VEGAS CONSENSUS",
      "LINE GAP",
      "Side-by-side anchor comparing DixPix's fair projection against the posted sportsbook spread and total.",
      "Larger gaps create higher estimated edge, though extreme outliers can also trigger divergence caution.",
      "Cover %, Over/Under % & Expected Value"
    );
    regTip(
      "ql_tip_pe_sp_exp",
      "INTERACTIVE SPREAD EXPLORER",
      "ALT SPREADS",
      "Slide to any main or alternate spread and enter actual sportsbook odds to evaluate Cover %, Push %, Loss %, No-Vig Edge, and Push-Adjusted EV%.",
      "Every alternate line is queried directly from the same coherent joint simulation (Cover + Push + Loss = 100%).",
      "Cover/Push/Loss %, No-Vig Edge, EV% & 1/4 Kelly"
    );
    regTip(
      "ql_tip_pe_tot_exp",
      "ALTERNATE TOTAL EXPLORER",
      "ALT TOTALS",
      "Flip between Over/Under, slide to any alternate total, and enter actual odds to compute exact push-aware probability and EV%.",
      "Tightly linked to the Combined Total Distribution histogram directly below.",
      "Over/Push/Under %, No-Vig Edge, EV% & 1/4 Kelly"
    );
    regTip(
      "ql_tip_pe_cal",
      "LIVE CALIBRATION & RELIABILITY",
      "ACCURACY AUDIT",
      "Measures whether historical DixPix predictions made at a given probability (e.g., 60%) actually hit near that frequency across finalized ledger receipts.",
      "Calibration accuracy is distinct from profitability: Brier Score, Log Loss & ECE measure forecast honesty, while Flat ROI tracks betting return.",
      "Brier Score, Log Loss, ECE & Reliability Curve"
    );

    // --- DECISION INSPECTOR TOOLTIPS ---
    regTip(
      "ql_tip_di_lock",
      "LOCK INTEGRITY & PROVENANCE",
      "AUDIT STAMP",
      "Verifies whether the prediction snapshot was frozen cleanly before kickoff/tip-off or flagged as a late backfill/post-start stamp.",
      "Protects historical transparency so post-game data can never rewrite a locked pre-game receipt.",
      "Audit Badge & Immutable Ledger Trust"
    );
    regTip(
      "ql_tip_di_mkt",
      "MARKET INTELLIGENCE & PRICE QUALITY",
      "VIG & CLV",
      "Evaluates actual available price, no-vig implied probability, break-even hurdle, Opening-to-Closing line movement (CLV), and expected value.",
      "A high win probability alone does not guarantee positive EV — actual sportsbook price and vig determine value.",
      "No-Vig %, Break-Even %, EV%, CLV & 1/4 Kelly"
    );
    regTip(
      "ql_tip_di_l5",
      "LAYER-5 DECISION & REASON CODES",
      "BET/WATCH/PASS",
      "Separates raw prediction from wagering discipline. Every game receives explicit reason codes and the exact condition that would flip the verdict.",
      "Games with insufficient edge after vig, unresolved risk, or guardrail vetoes are forced to WATCH or PASS.",
      "Final Action Verdict & Flip Conditions"
    );
    regTip(
      "ql_tip_di_wf",
      "ADDITIVE SIGNAL BREAKDOWN WATERFALL",
      "EXPLAINABILITY",
      "Shows every measurable component exported by the sport engine, whether it SUPPORTS or CONTRADICTS the pick, and reconciles the sum back to the exact Fair Line.",
      "Green bars push toward the recommended side; red bars pull against it. Legacy pre-upgrade receipts are honestly tagged as partial.",
      "Exact Point Attribution per Component"
    );
    regTip(
      "ql_tip_di_gate",
      "LIVING META-GATE v2.0 (SHADOW)",
      "READ-ONLY",
      "Non-destructive shadow evaluation layer tracking top-ranked spread and total candidates without altering any official Tip, Balls Deep, or Ledger picks.",
      "Runs passively alongside production so candidate improvements can be audited out-of-sample before promotion.",
      "Read-Only Shadow Top-3 Tracking"
    );
    regTip(
      "ql_tip_sc_snap_actual",
      "SNAP TO ACTUAL FINAL (SELF-AUDIT)",
      "RECEIPT AUDIT",
      "Locks the Scenario Lab directly onto the completed game's actual final score and margin while keeping ORIGINAL frozen at DixPix's pre-game receipt.",
      "Separates game-score prediction error from player-stat elasticity error by comparing Pre-Game Proj -> Actual-Script Proj -> Real Final Box Score.",
      "4th ACTUAL Column, Correlated Player Props & Box-Score Cross-Ref"
    );
    regTip(
      "ql_tip_sc_boxref",
      "FINAL BOX-SCORE CROSS-REFERENCE",
      "ESPN VERIFIED",
      "Pulls the official completed ESPN game summary box score and aligns actual team and player stats directly against your locked pre-game receipt and actual-score scenario.",
      "Shows whether snapping to the real final score tightened player projection deltas, giving a second layer of calibration confidence.",
      "Team Box Stats, Player Stat Deltas & Prop HIT/MISS Audit"
    );
    regTip(
      "ql_tip_canon_probs",
      "7 SEPARATED PROBABILITY TYPES",
      "CONTRACT v2.1",
      "Explicitly isolates Raw Model, Calibrated Sport-Engine, Joint Monte Carlo, Market Implied, Paired 2-Way No-Vig Market, Scenario-Adjusted, and Historical Observed probabilities so distinct concepts are never conflated.",
      "Official sportsbook EV% and BET/WATCH/PASS verdicts always pair the authoritative sport engine's Calibrated Probability with exact joint Monte Carlo Push mass and actual executable odds.",
      "Probability Explorer, Scenario Lab & Decision Inspector"
    );
    regTip(
      "ql_tip_canon_uncert",
      "5 SEPARATED UNCERTAINTY COMPONENTS",
      "RISK AUDIT",
      "Decomposes total forecast uncertainty into: (1) Monte Carlo numerical SE, (2) Model Parameter SE, (3) Calibration SE, (4) Historical Sampling SE, and (5) Data-Quality SE.",
      "Monte Carlo SE shrinks with additional simulation draws and measures numerical precision ONLY. Model, calibration, sampling, and data-quality risk remain even at infinite draws.",
      "Total Forecast Uncertainty & 1.96x MC SE BET Safeguard"
    );
    regTip(
      "ql_tip_canon_integ",
      "DISTRIBUTION INTEGRITY & OT AUDIT",
      "6 INVARIANTS",
      "Automatically verifies exact joint-distribution identities: E[H]+E[A]=E[T], E[H]-E[A]=E[M], Moneyline sum=100%, Spread Cover+Push+Fail=100%, Total Over+Push+Under=100%, and Alternate-Line Monotonicity.",
      "Discloses sport-specific Overtime outcome handling (NFL/NCAA OT-inclusive final-score recentering vs. NCAAB regulation-trained to OT-settlement).",
      "Joint Simulator & Alternate-Line Curves"
    );
    regTip(
      "ql_tip_recon",
      "CROSS-MODULE RECONCILIATION DIAGNOSTIC",
      "TOL <= 0.05pp",
      "Audits 9 core probability, push, EV%, and uncertainty metrics across Probability Explorer, Scenario Lab (Official Baseline), and Decision Inspector against the single canonical contract.",
      "Raises DISCREPANCY_WARNING immediately if any module drifts more than 0.05 pp in probability or 0.05% in EV from the authoritative sport engine.",
      "Prob Explorer, Scenario Lab & Decision Inspector Parity"
    );
  }

  // Deterministic string hash + Mulberry32 PRNG (100% reproducible per gameId & inputs)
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
    const s = String(sportKey || "NFL").toUpperCase();
    if (s === "NCAAB" || s === "CBB") {
      const paceScale = clamp(Number(fairTotal || 144.5) / 144.5, 0.85, 1.20);
      return { sigmaMargin: 10.9 * Math.sqrt(paceScale), sigmaTotal: 12.6 * Math.sqrt(paceScale), allowTies: false, minTeamPts: 36, isFootball: false };
    }
    if (s === "NCAA" || s === "NCAAF") {
      const totScale = clamp(Number(fairTotal || 51.5) / 51.5, 0.80, 1.25);
      return { sigmaMargin: 16.4 * Math.sqrt(totScale), sigmaTotal: 17.2 * Math.sqrt(totScale), allowTies: false, minTeamPts: 0, isFootball: true };
    }
    const nflScale = clamp(Number(fairTotal || 44.5) / 44.5, 0.82, 1.22);
    return { sigmaMargin: 13.4 * Math.sqrt(nflScale), sigmaTotal: 13.8 * Math.sqrt(nflScale), allowTies: true, minTeamPts: 0, isFootball: true };
  }

  function simulateJointGame(opts) {
    const C = getCanonical();
    if (C && typeof C.simulateJointGameAdaptive === "function") {
      return C.simulateJointGameAdaptive(opts);
    }
    const sportKey = String(opts.sport || "NFL").toUpperCase();
    const fairHomeSpread = Number(opts.fairHomeSpread || 0);
    const fairTotal = Number(opts.fairTotal || (sportKey === "NCAAB" ? 144.5 : 44.5));
    const nDraws = Number(opts.nDraws || SIM_N);
    const seedKey = `${opts.seedId || "game"}|${sportKey}|${fairHomeSpread.toFixed(2)}|${fairTotal.toFixed(1)}|${nDraws}`;
    const rng = mulberry32(hashStr(seedKey));
    const prm = sportDistParams(sportKey, fairTotal);

    const muMargin = -fairHomeSpread;
    const muTotal = fairTotal;
    const margins = new Int16Array(nDraws);
    const totals = new Int16Array(nDraws);
    const homes = new Int16Array(nDraws);
    const aways = new Int16Array(nDraws);
    const scoreCounts = new Map();

    let sumH = 0, sumA = 0, sumM = 0, sumT = 0;
    let homeWins = 0, awayWins = 0, ties = 0;

    for (let i = 0; i < nDraws; i++) {
      const u1 = Math.max(1e-12, rng());
      const u2 = rng();
      const u3 = Math.max(1e-12, rng());
      const u4 = rng();
      const zM = Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
      const zT = Math.sqrt(-2.0 * Math.log(u3)) * Math.cos(2.0 * Math.PI * u4);

      let mRaw = muMargin + prm.sigmaMargin * zM;
      let tRaw = Math.max(prm.isFootball ? 6 : 82, muTotal + prm.sigmaTotal * zT);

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
      homes[i] = h;
      aways[i] = a;
      margins[i] = m;
      totals[i] = t;
      sumH += h; sumA += a; sumM += m; sumT += t;
      if (m > 0) homeWins++;
      else if (m < 0) awayWins++;
      else ties++;

      const scKey = prm.isFootball ? `${a}-${h}` : `${Math.round(a / 2) * 2}-${Math.round(h / 2) * 2}`;
      scoreCounts.set(scKey, (scoreCounts.get(scKey) || 0) + 1);
    }

    const sortedM = Array.from(margins).sort((x, y) => x - y);
    const sortedT = Array.from(totals).sort((x, y) => x - y);
    const pctAt = (arr, q) => arr[Math.min(arr.length - 1, Math.max(0, Math.floor(q * (arr.length - 1))))];

    const topScores = Array.from(scoreCounts.entries())
      .sort((x, y) => y[1] - x[1])
      .slice(0, 9)
      .map(([k, cnt]) => {
        const [aS, hS] = k.split("-").map(Number);
        return { awayPts: aS, homePts: hS, probPct: Number(((cnt / nDraws) * 100.0).toFixed(2)), count: cnt };
      });

    const homeWinProb = homeWins / nDraws;
    const awayWinProb = awayWins / nDraws;
    const tieProb = ties / nDraws;
    const simSePct = Number((Math.sqrt((homeWinProb * (1.0 - homeWinProb)) / nDraws) * 100.0).toFixed(2));

    function evalHomeSpread(homeLine) {
      const ln = Number(homeLine);
      let cov = 0, push = 0;
      for (let i = 0; i < nDraws; i++) {
        const d = margins[i] + ln;
        if (d > 0) cov++;
        else if (d === 0) push++;
      }
      const coverProb = cov / nDraws;
      const pushProb = push / nDraws;
      const lossProb = Math.max(0, 1.0 - coverProb - pushProb);
      return {
        homeLine: ln,
        coverProb, pushProb, lossProb,
        coverPct: Number((coverProb * 100.0).toFixed(1)),
        pushPct: Number((pushProb * 100.0).toFixed(1)),
        lossPct: Number((lossProb * 100.0).toFixed(1)),
        simSePct: Number((Math.sqrt((coverProb * (1.0 - coverProb)) / nDraws) * 100.0).toFixed(2))
      };
    }

    function evalTotal(totLine) {
      const ln = Number(totLine);
      let ov = 0, push = 0;
      for (let i = 0; i < nDraws; i++) {
        const d = totals[i] - ln;
        if (d > 0) ov++;
        else if (d === 0) push++;
      }
      const overProb = ov / nDraws;
      const pushProb = push / nDraws;
      const underProb = Math.max(0, 1.0 - overProb - pushProb);
      return {
        totLine: ln,
        overProb, pushProb, underProb,
        overPct: Number((overProb * 100.0).toFixed(1)),
        pushPct: Number((pushProb * 100.0).toFixed(1)),
        underPct: Number((underProb * 100.0).toFixed(1)),
        simSePct: Number((Math.sqrt((overProb * (1.0 - overProb)) / nDraws) * 100.0).toFixed(2))
      };
    }

    return {
      sport: sportKey,
      nDraws,
      meanHome: Number((sumH / nDraws).toFixed(1)),
      meanAway: Number((sumA / nDraws).toFixed(1)),
      meanMargin: Number((sumM / nDraws).toFixed(2)),
      meanTotal: Number((sumT / nDraws).toFixed(1)),
      sigmaMargin: Number(prm.sigmaMargin.toFixed(1)),
      sigmaTotal: Number(prm.sigmaTotal.toFixed(1)),
      homeWinProb, awayWinProb, tieProb,
      homeWinPct: Number((homeWinProb * 100.0).toFixed(1)),
      awayWinPct: Number((awayWinProb * 100.0).toFixed(1)),
      tiePct: Number((tieProb * 100.0).toFixed(1)),
      simSePct,
      marginP10: pctAt(sortedM, 0.10), marginP25: pctAt(sortedM, 0.25), marginP50: pctAt(sortedM, 0.50),
      marginP75: pctAt(sortedM, 0.75), marginP90: pctAt(sortedM, 0.90),
      totalP10: pctAt(sortedT, 0.10), totalP25: pctAt(sortedT, 0.25), totalP50: pctAt(sortedT, 0.50),
      totalP75: pctAt(sortedT, 0.75), totalP90: pctAt(sortedT, 0.90),
      margins, totals,
      topScores,
      evalHomeSpread,
      evalTotal
    };
  }

  // =========================================================================
  // 3. UNIFIED ACTIVE GAME & IMMUTABLE LEDGER COLLECTOR
  // =========================================================================
  const QLState = {
    hydrated: false,
    loading: false,
    lastScreenMetrics: {
      prob_explorer: {},
      scenario_lab: {},
      decision_inspector: {}
    },
    fbJson: null,
    bbJson: null,
    probSource: "ACTIVE",
    sportFilter: "ALL",
    probSearch: "",
    selectedGameKey: null,
    probSpreadLine: null,
    probSpreadSide: "MODEL",       // "MODEL" | "HOME" | "AWAY" (DEF-05A)
    probSpreadOdds: null,          // null = use actual market odds; user override stored in userOddsOverrides (DEF-05B)
    probTotalLine: null,
    probTotalOdds: null,
    probTotalDir: "O",
    probTotalViz: "heatmap2d",     // "heatmap2d" | "strip1d" | "hist_fixed"
    probTotalHmPalette: "thermal", // "thermal" | "ou"
    probTotalHmSpread: true,       // show Vegas/Alt Spread diagonal + 4-quadrant split
    userOddsOverrides: {},         // keyed by `${gameKey}:spread` / `${gameKey}:total` — zero cross-game leakage
    probSimCache: null,
    probGameCache: null,
    calSport: "ALL",
    calMarket: "ALL",
    calCohort: "STRICT_VERIFIED",  // "STRICT_VERIFIED" | "PRE_START_ALL" | "ALL_MIXED" (DEF-04)
    calVersion: "ALL",
    scSource: "ACTIVE",
    scSport: "ALL",
    scSearch: "",
    scGameKey: null,
    sc: null,
    scGameCache: null,
    scOrigEvalCache: null,
    scMktSimCache: null,
    scRafPending: false,
    probRafPending: false,
    savedScenarios: [],
    diSource: "ACTIVE",
    diSport: "ALL",
    diMarket: "spread",
    diSearch: "",
    diSelectedId: null,
    boxCache: {},
    boxPending: {}
  };

  function loadSavedScenarios() {
    try {
      const raw = localStorage.getItem(STORAGE_SCENARIOS);
      if (raw) {
        const arr = JSON.parse(raw);
        if (Array.isArray(arr)) QLState.savedScenarios = arr;
      }
    } catch (_) {}
  }

  function persistSavedScenarios() {
    try {
      localStorage.setItem(STORAGE_SCENARIOS, JSON.stringify(QLState.savedScenarios.slice(0, 30)));
    } catch (_) {}
  }

  async function hydrateData(force = false) {
    if (QLState.loading) return;
    if (QLState.hydrated && !force && (QLState.fbJson || QLState.bbJson)) return;
    QLState.loading = true;
    let fb = (typeof AppState !== "undefined" && AppState.rawPayload) ? AppState.rawPayload : QLState.fbJson;
    let bb = (typeof HoopsState !== "undefined" && HoopsState.rawPayload) ? HoopsState.rawPayload : QLState.bbJson;

    const tasks = [];
    if (!fb || force) {
      tasks.push(fetch(`./data.json?t=${Date.now()}`, { cache: "no-store" }).then(r => r.ok ? r.json() : null).then(d => { if (d) fb = d; }).catch(() => {}));
    }
    if (!bb || force) {
      tasks.push(fetch(`./hoops_data.json?t=${Date.now()}`, { cache: "no-store" }).then(r => r.ok ? r.json() : null).then(d => { if (d) bb = d; }).catch(() => {}));
    }
    await Promise.allSettled(tasks);
    QLState.fbJson = fb;
    QLState.bbJson = bb;
    QLState.hydrated = true;
    QLState.loading = false;
  }

  function cleanCodeSafe(c) {
    if (typeof root.cleanTeamCode === "function") return root.cleanTeamCode(c);
    return String(c || "").trim().toUpperCase();
  }

  function hydrateRawPropsMarketData(rawG, hc, ac) {
    const props = (rawG && Array.isArray(rawG.props_board)) ? rawG.props_board : [];
    const validPx = (v) => {
      if (v === null || v === undefined || v === "") return null;
      const n = Number(v);
      return (Number.isFinite(n) && n !== 0 && (n <= -100 || n >= 100)) ? Math.round(n) : null;
    };
    const spList = props.filter(p => p && p.market_type === "spread");
    const bestRawSp = spList.length > 0
      ? [...spList].sort((a, b) => Number(b.model_win_prob || 0) - Number(a.model_win_prob || 0))[0]
      : null;
    const otherRawSp = bestRawSp ? spList.find(p => p !== bestRawSp) : null;
    const spProp = bestRawSp ? {
      marketType: "spread",
      isHomeSpread: Boolean(bestRawSp.is_home_spread || (String(bestRawSp.team || "").toUpperCase() === hc) || String(bestRawSp.player || "").toUpperCase().startsWith(hc + " ") || bestRawSp.is_away_player === false),
      baseLine: bestRawSp.base_line !== undefined ? Number(bestRawSp.base_line) : null,
      baseOdds: validPx(bestRawSp.base_odds_over),
      oppOdds: validPx(bestRawSp.base_odds_under) || (otherRawSp ? validPx(otherRawSp.base_odds_over) : null),
      rawOddsOver: validPx(bestRawSp.base_odds_over),
      rawOddsUnder: validPx(bestRawSp.base_odds_under),
      tierBadge: bestRawSp.tier_badge || "TOO_CLOSE",
      convLabel: bestRawSp.conv_label || "",
      convTier: bestRawSp.conv_tier || "",
      activeModelProbRaw: bestRawSp.model_win_prob !== undefined ? Number(bestRawSp.model_win_prob) : null
    } : null;

    const rawTot = props.find(p => p && p.market_type === "total") || null;
    const totProp = rawTot ? {
      marketType: "total",
      baseLine: rawTot.base_line !== undefined ? Number(rawTot.base_line) : null,
      baseOdds: validPx(rawTot.base_odds_over),
      oppOdds: validPx(rawTot.base_odds_under),
      rawOddsOver: validPx(rawTot.base_odds_over),
      rawOddsUnder: validPx(rawTot.base_odds_under),
      tierBadge: rawTot.tier_badge || "TOO_CLOSE",
      convLabel: rawTot.conv_label || "",
      convTier: rawTot.conv_tier || "",
      activeModelProbRaw: rawTot.model_win_prob !== undefined ? Number(rawTot.model_win_prob) : null
    } : null;

    const mlList = props.filter(p => p && p.market_type === "moneyline");
    const homeMlRaw = mlList.find(p => String(p.team || "").toUpperCase() === hc || p.is_away_player === false) || null;
    const awayMlRaw = mlList.find(p => String(p.team || "").toUpperCase() === ac || p.is_away_player === true) || null;
    const homeMlOdds = (homeMlRaw ? validPx(homeMlRaw.base_odds_over) : null) || (awayMlRaw ? validPx(awayMlRaw.base_odds_under) : null);
    const awayMlOdds = (awayMlRaw ? validPx(awayMlRaw.base_odds_over) : null) || (homeMlRaw ? validPx(homeMlRaw.base_odds_under) : null);
    const bestMl = mlList.length > 0 ? [...mlList].sort((a, b) => Number(b.model_win_prob || 0) - Number(a.model_win_prob || 0))[0] : null;
    const mlProp = bestMl ? {
      marketType: "moneyline",
      pickTeamCode: bestMl.team || "",
      baseOdds: validPx(bestMl.base_odds_over),
      oppOdds: validPx(bestMl.base_odds_under),
      tierBadge: bestMl.tier_badge || "TOO_CLOSE",
      convLabel: bestMl.conv_label || "",
      activeModelProbRaw: bestMl.model_win_prob !== undefined ? Number(bestMl.model_win_prob) : null
    } : null;

    return { spProp, totProp, mlProp, homeMlOdds, awayMlOdds };
  }

  function buildUnifiedActiveGames() {
    const out = [];
    const seen = new Set();

    const fbList = (typeof AppState !== "undefined" && Array.isArray(AppState.processedGames) && AppState.processedGames.length > 0)
      ? AppState.processedGames : [];

    if (fbList.length > 0) {
      fbList.forEach(g => {
        const key = `LIVE:${g.league}:${g.gameId}`;
        if (seen.has(key)) return;
        seen.add(key);
        const rawG = (QLState.fbJson && Array.isArray(QLState.fbJson.games))
          ? QLState.fbJson.games.find(x => x.game_id === g.gameId) : null;
        const vm = g.v250Model || (rawG && rawG.v250_model) || {};
        const props = (typeof AppState !== "undefined" && Array.isArray(AppState.processedProps))
          ? AppState.processedProps.filter(p => p.gameId === g.gameId) : [];
        const spProp = props.filter(p => p.marketType === "spread").sort((a, b) => (b.tipModelPct || 0) - (a.tipModelPct || 0))[0] || null;
        const totProp = props.find(p => p.marketType === "total") || null;
        const mlProp = props.filter(p => p.marketType === "moneyline").sort((a, b) => (b.activeModelPct || 0) - (a.activeModelPct || 0))[0] || null;
        out.push({
          key, source: "ACTIVE", sport: g.league || "NFL", gameId: g.gameId,
          matchup: g.matchup, homeTeam: g.homeTeam, awayTeam: g.awayTeam,
          homeFullName: g.homeFullName, awayFullName: g.awayFullName,
          commenceTime: g.commenceTime || "", kickoffShort: g.kickoffShort || "",
          fairHomeSpread: Number((g.m9Bd && g.m9Bd.fairHomeSpread !== undefined) ? g.m9Bd.fairHomeSpread : (vm.fair_home_sp || 0)),
          vegasHomeSpread: Number(g.vegasHomeSpread || 0),
          fairTotal: Number(g.baseTelemetryTotal !== undefined ? g.baseTelemetryTotal : (vm.fair_tot || 44.5)),
          vegasTotal: Number(g.vegasTotalLine || 44.5),
          openHomeSpread: rawG && rawG.open_home_spread !== undefined ? rawG.open_home_spread : null,
          openTotal: rawG && rawG.open_total_line !== undefined ? rawG.open_total_line : null,
          spreadSteamHome: rawG && rawG.spread_steam_home !== undefined ? Number(rawG.spread_steam_home) : 0,
          totalSteam: rawG && rawG.total_steam !== undefined ? Number(rawG.total_steam) : 0,
          homeMlOdds: g.mlHomeOdds, awayMlOdds: g.mlAwayOdds,
          envPayload: g.envPayload || {}, circPayload: g.circPayload || {},
          homeTel: g.homeTel || {}, awayTel: g.awayTel || {},
          v250Model: vm, rawGame: rawG, gameRecord: g,
          spProp, totProp, mlProp,
          engineVersion: String((rawG && rawG.engine_version) || vm.engine_version || ""),
          lockIntegrity: (rawG && rawG.lock_integrity) || (g.isCardLocked ? "PRE_START_VERIFIED" : "PRE_START_LIVE"),
          lockDeltaMin: rawG ? rawG.lock_delta_min : null,
          lockedAtUtc: (rawG && rawG.locked_at_utc) || g.lockedAtUtc || "",
          neutralSite: Boolean(g.neutralSite),
          venueName: g.venueName || ""
        });
      });
    }
    if (QLState.fbJson && Array.isArray(QLState.fbJson.games)) {
      QLState.fbJson.games.forEach(rawG => {
        const lg = String(rawG.league || "NFL").toUpperCase();
        const hc = cleanCodeSafe(rawG.home_team);
        const ac = cleanCodeSafe(rawG.away_team);
        const key = `LIVE:${lg}:${rawG.game_id}`;
        if (seen.has(key)) return;
        seen.add(key);
        const vm = rawG.v250_model || {};
        const hyd = hydrateRawPropsMarketData(rawG, hc, ac);
        out.push({
          key, source: "ACTIVE", sport: lg, gameId: rawG.game_id,
          matchup: `${ac} @ ${hc}`, homeTeam: hc, awayTeam: ac,
          homeFullName: rawG.home_full_name || hc, awayFullName: rawG.away_full_name || ac,
          commenceTime: rawG.commence_time || "", kickoffShort: (rawG.commence_time || "").slice(5, 16),
          fairHomeSpread: Number(vm.fair_home_sp !== undefined ? vm.fair_home_sp : 0),
          vegasHomeSpread: Number(vm.vegas_home_sp !== undefined ? vm.vegas_home_sp : 0),
          fairTotal: Number(vm.fair_tot !== undefined ? vm.fair_tot : 44.5),
          vegasTotal: Number(vm.vegas_tot !== undefined ? vm.vegas_tot : 44.5),
          openHomeSpread: rawG.open_home_spread !== undefined ? rawG.open_home_spread : (rawG.opening_home_spread !== undefined ? rawG.opening_home_spread : null),
          openTotal: rawG.open_total_line !== undefined ? rawG.open_total_line : (rawG.opening_total !== undefined ? rawG.opening_total : null),
          spreadSteamHome: Number(rawG.spread_steam_home || 0),
          totalSteam: Number(rawG.total_steam || 0),
          homeMlOdds: hyd.homeMlOdds, awayMlOdds: hyd.awayMlOdds,
          envPayload: rawG.environmental_payload || {}, circPayload: rawG.circadian_payload || {},
          homeTel: (rawG.team_telemetry && rawG.team_telemetry.home) || {},
          awayTel: (rawG.team_telemetry && rawG.team_telemetry.away) || {},
          v250Model: vm, rawGame: rawG, gameRecord: null,
          spProp: hyd.spProp, totProp: hyd.totProp, mlProp: hyd.mlProp,
          engineVersion: String(rawG.engine_version || vm.engine_version || ""),
          lockIntegrity: rawG.lock_integrity || "PRE_START_LIVE",
          lockDeltaMin: rawG.lock_delta_min !== undefined ? rawG.lock_delta_min : null,
          lockedAtUtc: rawG.locked_at_utc || "",
          neutralSite: Boolean(rawG.neutral_site),
          venueName: rawG.venue_name || ""
        });
      });
    }

    const bbRawGames = (QLState.bbJson && Array.isArray(QLState.bbJson.games)) ? QLState.bbJson.games : [];
    const bbProc = (typeof HoopsState !== "undefined" && Array.isArray(HoopsState.processedGames) && HoopsState.processedGames.length > 0)
      ? HoopsState.processedGames : [];

    if (bbProc.length > 0) {
      bbProc.forEach(g => {
        const key = `LIVE:NCAAB:${g.gameId}`;
        if (seen.has(key)) return;
        seen.add(key);
        const rawG = bbRawGames.find(x => x.game_id === g.gameId) || null;
        const vm = g.v250Model || (rawG && rawG.v250_model) || {};
        const props = (typeof HoopsState !== "undefined" && Array.isArray(HoopsState.processedProps))
          ? HoopsState.processedProps.filter(p => p.gameId === g.gameId) : [];
        const spProp = props.filter(p => p.marketType === "spread").sort((a, b) => (b.tipModelPct || 0) - (a.tipModelPct || 0))[0] || null;
        const totProp = props.find(p => p.marketType === "total") || null;
        const mlProp = props.filter(p => p.marketType === "moneyline").sort((a, b) => (b.activeModelPct || 0) - (a.activeModelPct || 0))[0] || null;
        out.push({
          key, source: "ACTIVE", sport: "NCAAB", gameId: g.gameId,
          matchup: g.matchup, homeTeam: g.homeTeam, awayTeam: g.awayTeam,
          homeFullName: g.homeFullName, awayFullName: g.awayFullName,
          commenceTime: g.commenceTime || "", kickoffShort: g.tipoffShort || "",
          fairHomeSpread: Number(vm.fair_home_sp !== undefined ? vm.fair_home_sp : (g.m9Base ? g.m9Base.fairHomeSpread : 0)),
          vegasHomeSpread: Number(g.vegasHomeSpread || vm.vegas_home_sp || 0),
          fairTotal: Number(vm.fair_tot !== undefined ? vm.fair_tot : (g.baseTelemetryTotal || 144.5)),
          vegasTotal: Number(g.vegasTotalLine || vm.vegas_tot || 144.5),
          openHomeSpread: rawG && rawG.open_home_sp !== undefined ? rawG.open_home_sp : null,
          openTotal: rawG && rawG.open_tot !== undefined ? rawG.open_tot : null,
          spreadSteamHome: Number((rawG && rawG.spread_steam_home) || 0),
          totalSteam: Number((rawG && rawG.total_steam) || 0),
          homeMlOdds: g.mlHomeOdds, awayMlOdds: g.mlAwayOdds,
          envPayload: g.envPayload || {}, circPayload: g.circPayload || {},
          homeTel: g.homeTel || {}, awayTel: g.awayTel || {},
          v250Model: vm, rawGame: rawG, gameRecord: g,
          spProp, totProp, mlProp,
          engineVersion: String((rawG && rawG.engine_version) || vm.engine_version || ""),
          lockIntegrity: (rawG && rawG.lock_integrity) || "PRE_START_LIVE",
          lockDeltaMin: rawG ? rawG.lock_delta_min : null,
          lockedAtUtc: (rawG && rawG.locked_at_utc) || "",
          neutralSite: Boolean(g.neutralSite),
          venueName: g.venueName || ""
        });
      });
    } else {
      bbRawGames.forEach(rawG => {
        const key = `LIVE:NCAAB:${rawG.game_id}`;
        if (seen.has(key)) return;
        seen.add(key);
        const vm = rawG.v250_model || {};
        const hcB = cleanCodeSafe(rawG.home_team);
        const acB = cleanCodeSafe(rawG.away_team);
        const hydB = hydrateRawPropsMarketData(rawG, hcB, acB);
        out.push({
          key, source: "ACTIVE", sport: "NCAAB", gameId: rawG.game_id,
          matchup: `${rawG.away_team} @ ${rawG.home_team}`, homeTeam: rawG.home_team, awayTeam: rawG.away_team,
          homeFullName: rawG.home_full_name || rawG.home_team, awayFullName: rawG.away_full_name || rawG.away_team,
          commenceTime: rawG.commence_time || "", kickoffShort: (rawG.commence_time || "").slice(5, 16),
          fairHomeSpread: Number(vm.fair_home_sp || 0),
          vegasHomeSpread: Number(vm.vegas_home_sp || 0),
          fairTotal: Number(vm.fair_tot || 144.5),
          vegasTotal: Number(vm.vegas_tot || 144.5),
          openHomeSpread: rawG.open_home_sp !== undefined ? rawG.open_home_sp : null,
          openTotal: rawG.open_tot !== undefined ? rawG.open_tot : null,
          spreadSteamHome: Number(rawG.spread_steam_home || 0),
          totalSteam: Number(rawG.total_steam || 0),
          homeMlOdds: hydB.homeMlOdds, awayMlOdds: hydB.awayMlOdds,
          envPayload: rawG.environmental_payload || {}, circPayload: rawG.circadian_payload || {},
          homeTel: (rawG.team_telemetry && rawG.team_telemetry.home) || {},
          awayTel: (rawG.team_telemetry && rawG.team_telemetry.away) || {},
          v250Model: vm, rawGame: rawG, gameRecord: null,
          spProp: hydB.spProp, totProp: hydB.totProp, mlProp: hydB.mlProp,
          engineVersion: String(rawG.engine_version || vm.engine_version || ""),
          lockIntegrity: rawG.lock_integrity || "PRE_START_LIVE",
          lockDeltaMin: rawG.lock_delta_min !== undefined ? rawG.lock_delta_min : null,
          lockedAtUtc: rawG.locked_at_utc || "",
          neutralSite: Boolean(rawG.neutral_site),
          venueName: rawG.venue_name || ""
        });
      });
    }

    return out;
  }

  function buildUnifiedLedgerReceipts() {
    const out = [];
    const ingest = (entriesObj, defSport) => {
      if (!entriesObj || typeof entriesObj !== "object") return;
      Object.entries(entriesObj).forEach(([gid, e]) => {
        if (!e || typeof e !== "object") return;
        const sport = String(e.league || defSport || "NFL").toUpperCase();
        const isCbb = (sport === "NCAAB");
        const snap = isCbb ? (e.pre_tip_snapshot || null) : (e.pre_kick_snapshot || null);
        const vm = (snap && snap.v250_model) || {};
        const hc = cleanCodeSafe(e.home_team || "");
        const ac = cleanCodeSafe(e.away_team || "");
        const sr = e.spread_record || null;
        const tr = e.total_record || null;
        const mr = e.ml_record || null;
        let vgHomeSp = (snap && snap.vegas_home_spread !== undefined && snap.vegas_home_spread !== null)
          ? Number(snap.vegas_home_spread)
          : ((snap && snap.vegas_home_sp !== undefined && snap.vegas_home_sp !== null) ? Number(snap.vegas_home_sp) : null);
        if (vgHomeSp === null && sr) {
          const isH = isCbb ? Boolean(sr.is_home || sr.pick_team === hc) : (cleanCodeSafe(sr.pick_team) === hc);
          const ln = Number(sr.vegas_line !== undefined ? sr.vegas_line : (sr.vegas_closing_line || 0));
          vgHomeSp = isH ? ln : -ln;
        }
        let fairHomeSp = (vm.fair_home_sp !== undefined && vm.fair_home_sp !== null) ? Number(vm.fair_home_sp) : null;
        if (fairHomeSp === null && sr && sr.tip_proj !== undefined) {
          const isH = isCbb ? Boolean(sr.is_home || sr.pick_team === hc) : (cleanCodeSafe(sr.pick_team) === hc);
          fairHomeSp = isH ? Number(sr.tip_proj) : -Number(sr.tip_proj);
        }
        const vgTot = Number((snap && (snap.vegas_total_line ?? snap.vegas_tot)) ?? (tr && (tr.vegas_line ?? tr.vegas_closing_line)) ?? (isCbb ? 144.5 : 44.5));
        const fairTot = Number((vm.fair_tot !== undefined && vm.fair_tot !== null) ? vm.fair_tot : ((tr && tr.tip_proj !== undefined) ? tr.tip_proj : vgTot));

        out.push({
          key: `LEDGER:${sport}:${gid}`,
          source: "LEDGER",
          sport,
          gameId: gid,
          matchup: (ac && hc) ? `${ac} @ ${hc}` : String(e.matchup || gid),
          homeTeam: hc, awayTeam: ac,
          homeFullName: e.home_full_name || hc, awayFullName: e.away_full_name || ac,
          commenceTime: e.commence_time || "",
          dateLabel: e.date_label || (e.commence_time || "").slice(0, 10) || e.week_label || "",
          status: String(e.status || "PENDING").toUpperCase(),
          finalScore: e.final_score || "",
          fairHomeSpread: fairHomeSp !== null ? Number(fairHomeSp) : Number(vgHomeSp || 0),
          vegasHomeSpread: Number(vgHomeSp || 0),
          fairTotal: fairTot,
          vegasTotal: vgTot,
          spreadRecord: sr,
          totalRecord: tr,
          mlRecord: mr,
          snapshot: snap,
          v250Model: vm,
          envPayload: (snap && snap.environmental_payload) || {},
          circPayload: (snap && snap.circadian_payload) || {},
          homeTel: (snap && snap.team_telemetry && snap.team_telemetry.home) || {},
          awayTel: (snap && snap.team_telemetry && snap.team_telemetry.away) || {},
          engineVersion: String(e.engine_version || (snap && snap.engine_version) || vm.engine_version || "LEGACY_UNSTAMPED"),
          lockIntegrity: String(e.lock_integrity || (snap && snap.lock_integrity) || (snap ? "TIMESTAMP_UNVERIFIED" : "LEGACY_NO_SNAPSHOT")),
          lockDeltaMin: (e.lock_delta_min !== undefined && e.lock_delta_min !== null) ? Number(e.lock_delta_min) : ((snap && snap.lock_delta_min !== undefined) ? Number(snap.lock_delta_min) : null),
          lockedAtUtc: (snap && snap.locked_at_utc) || "",
          snapshotParity: String(e.snapshot_parity_status || (snap ? "VERIFIED" : "NO_SNAPSHOT")),
          snapshotParityNotes: Array.isArray(e.snapshot_parity_notes) ? e.snapshot_parity_notes : [],
          entry: e
        });
      });
    };

    const fbEntries = Object.assign(
      {},
      (typeof PERMANENT_LEDGER_ARCHIVE !== "undefined" ? PERMANENT_LEDGER_ARCHIVE : {}),
      (QLState.fbJson && QLState.fbJson.historical_ledger && QLState.fbJson.historical_ledger.entries) || {}
    );
    const bbEntries = (QLState.bbJson && QLState.bbJson.historical_ledger && QLState.bbJson.historical_ledger.entries) || {};
    ingest(fbEntries, "NFL");
    ingest(bbEntries, "NCAAB");
    out.sort((a, b) => (Date.parse(b.commenceTime || b.dateLabel || 0) || 0) - (Date.parse(a.commenceTime || a.dateLabel || 0) || 0));
    return out;
  }

  // =========================================================================
  // 3B. RECEIPT SELF-AUDIT: FINAL SCORE PARSER, ESPN BOX-SCORE CROSS-REF & SHIM
  // =========================================================================
  const ESPN_ALIAS_MAP = {
    WSH: "WAS", JAC: "JAX", LA: "LAR", OAK: "LV", SD: "LAC", STL: "LAR",
    "TA&M": "TAMU", MIZ: "MIZZ", SC: "SCAR", KU: "KAN", "M-OH": "MIOH",
    UL: "ULL", BOIS: "BSU", BUFF: "UB", UCONN: "CONN", UMASS: "MASS",
    TLS: "TLSA", OKLA: "OU", BAMA: "ALA", SFLA: "USF", SMISS: "USM",
    LATECH: "LT", IU: "IND", NCSU: "NCST", NU: "NW", WISC: "WIS",
    "K-STATE": "KSU", MOSTATE: "MOST"
  };

  function normAbbr(c) {
    const u = cleanCodeSafe(c).replace(/[^A-Z0-9&]/g, "");
    return ESPN_ALIAS_MAP[u] || u;
  }

  function normPlayerName(n) {
    return String(n || "")
      .toLowerCase()
      .replace(/\b(jr|sr|ii|iii|iv|v)\b/g, "")
      .replace(/[^a-z0-9]/g, "");
  }

  function getEspnSportPath(sport) {
    const s = String(sport || "NFL").toUpperCase();
    if (s === "NCAAB" || s === "CBB") return "basketball/mens-college-basketball";
    if (s === "NCAA" || s === "NCAAF") return "football/college-football";
    return "football/nfl";
  }

  function parseActualFinalScore(item) {
    if (!item) return { hasFinal: false };
    const cachedBox = QLState.boxCache[item.key];
    if (cachedBox && cachedBox.status === "ok" && Number.isFinite(cachedBox.awayPts) && Number.isFinite(cachedBox.homePts)) {
      const a = Number(cachedBox.awayPts), h = Number(cachedBox.homePts);
      return {
        hasFinal: true,
        awayPts: a, homePts: h,
        actualMargin: h - a,
        actualHomeSpread: a - h,
        actualTotal: a + h,
        scoreText: `${item.awayTeam} ${a} - ${item.homeTeam} ${h}`
      };
    }

    const e = item.entry || {};
    const numPair = [
      [e.away_score, e.home_score],
      [e.final_away_score, e.final_home_score],
      [e.actual_away_score, e.actual_home_score],
      [e.away_pts, e.home_pts]
    ].find(pair => pair[0] !== undefined && pair[0] !== null && pair[1] !== undefined && pair[1] !== null && Number.isFinite(Number(pair[0])) && Number.isFinite(Number(pair[1])));

    if (numPair) {
      const a = Number(numPair[0]), h = Number(numPair[1]);
      return {
        hasFinal: true,
        awayPts: a, homePts: h,
        actualMargin: h - a,
        actualHomeSpread: a - h,
        actualTotal: a + h,
        scoreText: `${item.awayTeam} ${a} - ${item.homeTeam} ${h}`
      };
    }

    const fs = String(item.finalScore || (e && e.final_score) || "").trim();
    if (fs && (item.status === "FINAL" || item.source === "LEDGER" || /\d+\s*[-–—,]\s*\d+/.test(fs))) {
      const hc = normAbbr(item.homeTeam);
      const ac = normAbbr(item.awayTeam);
      const tagged = [];
      const reTag = /([A-Za-z0-9&'.]{2,10})\s+(\d{1,3})\b/g;
      let m;
      while ((m = reTag.exec(fs)) !== null) {
        const tok = normAbbr(m[1]);
        if (tok === "FINAL" || tok === "OT" || tok === "Q4" || tok === "H2") continue;
        tagged.push({ code: tok, pts: Number(m[2]) });
      }
      if (tagged.length >= 2) {
        let awayPts = null, homePts = null;
        tagged.forEach(t => {
          if (t.code === ac && awayPts === null) awayPts = t.pts;
          else if (t.code === hc && homePts === null) homePts = t.pts;
        });
        if (awayPts === null || homePts === null) {
          awayPts = tagged[0].pts;
          homePts = tagged[1].pts;
        }
        return {
          hasFinal: true,
          awayPts, homePts,
          actualMargin: homePts - awayPts,
          actualHomeSpread: awayPts - homePts,
          actualTotal: awayPts + homePts,
          scoreText: `${item.awayTeam} ${awayPts} - ${item.homeTeam} ${homePts}`
        };
      }
      const mBare = fs.match(/(\d{1,3})\s*[-–—,]\s*(\d{1,3})/);
      if (mBare) {
        const a = Number(mBare[1]), h = Number(mBare[2]);
        return {
          hasFinal: true,
          awayPts: a, homePts: h,
          actualMargin: h - a,
          actualHomeSpread: a - h,
          actualTotal: a + h,
          scoreText: `${item.awayTeam} ${a} - ${item.homeTeam} ${h}`
        };
      }
    }

    return { hasFinal: false };
  }

  function buildScenarioGameRecord(g) {
    if (!g) return null;
    if (g.gameRecord) return g.gameRecord;
    const snap = g.snapshot || {};
    return {
      gameId: g.gameId,
      league: g.sport,
      matchup: g.matchup,
      homeTeam: g.homeTeam,
      awayTeam: g.awayTeam,
      homeFullName: g.homeFullName || g.homeTeam,
      awayFullName: g.awayFullName || g.awayTeam,
      commenceTime: g.commenceTime || "",
      vegasHomeSpread: g.vegasHomeSpread,
      vegasTotalLine: g.vegasTotal,
      baseTelemetryTotal: g.fairTotal,
      m9Base: { fairHomeSpread: g.fairHomeSpread },
      m9Bd: { fairHomeSpread: g.fairHomeSpread },
      envPayload: g.envPayload || {},
      circPayload: g.circPayload || {},
      homeTel: g.homeTel || {},
      awayTel: g.awayTel || {},
      v250Model: g.v250Model || {},
      playerProps: snap.player_props || snap.props_board || [],
      neutralSite: Boolean(g.neutralSite || snap.neutral_site)
    };
  }

  function parseEspnSummaryPayload(data, item) {
    const isCbb = (item.sport === "NCAAB");
    const hc = normAbbr(item.homeTeam);
    const ac = normAbbr(item.awayTeam);
    const box = (data && data.boxscore) || {};
    const header = (data && data.header) || {};
    const comp = (header.competitions && header.competitions[0]) || {};
    const competitors = Array.isArray(comp.competitors) ? comp.competitors : [];

    let awayPts = null, homePts = null;
    competitors.forEach(c => {
      const sc = Number(c.score);
      if (!Number.isFinite(sc)) return;
      if (c.homeAway === "home") homePts = sc;
      else if (c.homeAway === "away") awayPts = sc;
    });

    const teamStats = { away: {}, home: {} };
    (box.teams || []).forEach(tObj => {
      const ab = normAbbr((tObj.team && tObj.team.abbreviation) || "");
      const side = (tObj.homeAway === "home" || ab === hc) ? "home" : ((tObj.homeAway === "away" || ab === ac) ? "away" : null);
      if (!side) return;
      const statsMap = {};
      (tObj.statistics || []).forEach(st => {
        if (!st || !st.name) return;
        statsMap[st.name] = st.displayValue !== undefined ? String(st.displayValue) : "";
      });
      teamStats[side] = statsMap;
    });

    const playersByNorm = {};
    const playerList = [];
    (box.players || []).forEach(teamBlock => {
      const ab = normAbbr((teamBlock.team && teamBlock.team.abbreviation) || "");
      const side = (ab === hc) ? "home" : ((ab === ac) ? "away" : ab);
      const teamCode = (side === "home") ? item.homeTeam : ((side === "away") ? item.awayTeam : ab);
      (teamBlock.statistics || []).forEach(cat => {
        const catName = String(cat.name || "").toLowerCase();
        const keys = Array.isArray(cat.keys) ? cat.keys : [];
        const labels = Array.isArray(cat.labels) ? cat.labels : [];
        (cat.athletes || []).forEach(athRow => {
          const ath = athRow.athlete || {};
          const fullName = String(ath.displayName || ath.shortName || "").trim();
          if (!fullName) return;
          const nk = normPlayerName(fullName);
          if (!playersByNorm[nk]) {
            playersByNorm[nk] = {
              name: fullName,
              team: teamCode,
              side,
              pos: (ath.position && ath.position.abbreviation) || "",
              stats: {}
            };
            playerList.push(playersByNorm[nk]);
          }
          const rec = playersByNorm[nk].stats;
          const vals = Array.isArray(athRow.stats) ? athRow.stats : [];
          vals.forEach((rawV, idx) => {
            const kName = String(keys[idx] || labels[idx] || idx).toLowerCase();
            const lName = String(labels[idx] || "").toLowerCase();
            const vStr = String(rawV || "");
            if (isCbb) {
              if (lName === "pts" || kName === "points") rec.pts = Number(vStr) || 0;
              else if (lName === "reb" || kName === "rebounds") rec.reb = Number(vStr) || 0;
              else if (lName === "ast" || kName === "assists") rec.ast = Number(vStr) || 0;
              else if (lName === "stl" || kName === "steals") rec.stl = Number(vStr) || 0;
              else if (lName === "blk" || kName === "blocks") rec.blk = Number(vStr) || 0;
              else if (lName === "min" || kName === "minutes") rec.min = Number(vStr) || 0;
              else if (lName === "3pt" || kName.includes("threepoint")) {
                rec.tpStr = vStr;
                const p3 = vStr.split("-");
                if (p3.length >= 1) rec.tpm = Number(p3[0]) || 0;
              } else if (lName === "fg") rec.fgStr = vStr;
              else if (lName === "ft") rec.ftStr = vStr;
            } else {
              if (catName === "passing") {
                if (lName === "c/att" || kName.includes("completions")) {
                  const cp = vStr.split("/");
                  rec.passComp = Number(cp[0]) || 0;
                  rec.passAtt = Number(cp[1]) || 0;
                } else if (lName === "yds" || kName.includes("passingyards")) rec.passYds = Number(vStr) || 0;
                else if (lName === "td" || kName.includes("touchdowns")) rec.passTd = Number(vStr) || 0;
                else if (lName === "int" || kName.includes("interceptions")) rec.passInt = Number(vStr) || 0;
              } else if (catName === "rushing") {
                if (lName === "car" || kName.includes("rushingattempts")) rec.rushCar = Number(vStr) || 0;
                else if (lName === "yds" || kName.includes("rushingyards")) rec.rushYds = Number(vStr) || 0;
                else if (lName === "td" || kName.includes("rushingtouchdowns")) rec.rushTd = Number(vStr) || 0;
              } else if (catName === "receiving") {
                if (lName === "rec" || kName.includes("receptions")) rec.rec = Number(vStr) || 0;
                else if (lName === "yds" || kName.includes("receivingyards")) rec.recYds = Number(vStr) || 0;
                else if (lName === "td" || kName.includes("receivingtouchdowns")) rec.recTd = Number(vStr) || 0;
                else if (lName === "tgts" || kName.includes("targets")) rec.targets = Number(vStr) || 0;
              }
            }
          });
        });
      });
    });

    const leaders = [];
    if (isCbb) {
      playerList.sort((a, b) => ((b.stats.pts || 0) * 1.2 + (b.stats.reb || 0) + (b.stats.ast || 0)) - ((a.stats.pts || 0) * 1.2 + (a.stats.reb || 0) + (a.stats.ast || 0)));
      playerList.slice(0, 8).forEach(p => {
        const s = p.stats;
        leaders.push({
          team: p.team, name: p.name, pos: p.pos || "G/F",
          summary: `${s.pts || 0} pts · ${s.reb || 0} reb · ${s.ast || 0} ast${s.tpm !== undefined ? ` · ${s.tpm} 3PM` : ""}`
        });
      });
    } else {
      const scoreWeight = (s) => (s.passYds || 0) * 0.45 + (s.rushYds || 0) * 1.3 + (s.recYds || 0) * 1.3 + ((s.passTd || 0) + (s.rushTd || 0) + (s.recTd || 0)) * 22;
      playerList.sort((a, b) => scoreWeight(b.stats) - scoreWeight(a.stats));
      playerList.slice(0, 8).forEach(p => {
        const s = p.stats;
        const parts = [];
        if (s.passAtt > 0 || s.passYds > 0) parts.push(`${s.passComp || 0}/${s.passAtt || 0}, ${s.passYds || 0} pass yds, ${s.passTd || 0} TD`);
        if (s.rushCar > 0 || s.rushYds > 0) parts.push(`${s.rushCar || 0} car, ${s.rushYds || 0} rush yds${s.rushTd ? `, ${s.rushTd} TD` : ""}`);
        if (s.rec > 0 || s.recYds > 0) parts.push(`${s.rec || 0} rec, ${s.recYds || 0} rec yds${s.recTd ? `, ${s.recTd} TD` : ""}`);
        if (parts.length) leaders.push({ team: p.team, name: p.name, pos: p.pos || "", summary: parts.join(" · ") });
      });
    }

    return {
      status: "ok",
      awayPts, homePts,
      teamStats,
      playersByNorm,
      playerList,
      leaders,
      fetchedAt: Date.now()
    };
  }

  async function resolveEspnEventId(item) {
    const e = item.entry || {};
    const snap = item.snapshot || {};
    const raw = item.rawGame || {};
    const candidates = [e.espn_event_id, e.espn_id, snap.espn_event_id, raw.espn_event_id, item.gameId];
    for (let i = 0; i < candidates.length; i++) {
      const s = String(candidates[i] || "").replace(/\.0$/, "").trim();
      if (/^\d{6,}$/.test(s)) return s;
    }

    const sportPath = getEspnSportPath(item.sport);
    const dtRaw = item.commenceTime || item.dateLabel || (e && e.commence_time) || "";
    const dt = new Date(dtRaw);
    if (isNaN(dt.getTime())) return null;

    const hc = normAbbr(item.homeTeam);
    const ac = normAbbr(item.awayTeam);
    const fmtYmd = (d) => `${d.getUTCFullYear()}${String(d.getUTCMonth() + 1).padStart(2, "0")}${String(d.getUTCDate()).padStart(2, "0")}`;
    const datesToTry = [fmtYmd(dt), fmtYmd(new Date(dt.getTime() - 86400000)), fmtYmd(new Date(dt.getTime() + 86400000))];

    for (let i = 0; i < datesToTry.length; i++) {
      try {
        const url = `https://site.api.espn.com/apis/site/v2/sports/${sportPath}/scoreboard?dates=${datesToTry[i]}&limit=250`;
        const resp = await fetch(url);
        if (!resp.ok) continue;
        const j = await resp.json();
        const evs = Array.isArray(j && j.events) ? j.events : [];
        for (let k = 0; k < evs.length; k++) {
          const ev = evs[k];
          const comps = (ev.competitions && ev.competitions[0] && ev.competitions[0].competitors) || [];
          const abbrs = comps.map(c => normAbbr((c.team && c.team.abbreviation) || ""));
          if (abbrs.includes(hc) && abbrs.includes(ac)) {
            return String(ev.id);
          }
        }
      } catch (_) {}
    }
    return null;
  }

  async function ensureEspnBoxScore(item, rerenderFn) {
    if (!item) return null;
    const k = item.key;
    if (QLState.boxCache[k]) return QLState.boxCache[k];

    const ssKey = `dixpix_espn_box_v1:${k}`;
    try {
      const saved = sessionStorage.getItem(ssKey);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (parsed && parsed.status === "ok") {
          QLState.boxCache[k] = parsed;
          return parsed;
        }
      }
    } catch (_) {}

    if (QLState.boxPending[k]) return null;
    QLState.boxPending[k] = true;

    try {
      const espnId = await resolveEspnEventId(item);
      if (!espnId) {
        QLState.boxCache[k] = { status: "unavailable", reason: "ESPN event ID not matched for this historical receipt." };
      } else {
        const sportPath = getEspnSportPath(item.sport);
        const resp = await fetch(`https://site.api.espn.com/apis/site/v2/sports/${sportPath}/summary?event=${encodeURIComponent(espnId)}`);
        if (!resp.ok) {
          QLState.boxCache[k] = { status: "unavailable", reason: `ESPN box score unavailable (HTTP ${resp.status}).` };
        } else {
          const payload = await resp.json();
          const parsed = parseEspnSummaryPayload(payload, item);
          parsed.espnId = espnId;
          QLState.boxCache[k] = parsed;
          try { sessionStorage.setItem(ssKey, JSON.stringify(parsed)); } catch (_) {}
        }
      }
    } catch (err) {
      QLState.boxCache[k] = { status: "unavailable", reason: "Network/CORS prevented live ESPN box-score sync." };
    } finally {
      delete QLState.boxPending[k];
      if (typeof rerenderFn === "function") rerenderFn();
    }
    return QLState.boxCache[k];
  }

  function matchPropToActualStat(prop, box, isCbb) {
    if (!prop || !box || box.status !== "ok") return null;
    const targetNorm = normPlayerName(prop.player || "");
    if (!targetNorm) return null;
    let pRec = box.playersByNorm[targetNorm] || null;
    if (!pRec && Array.isArray(box.playerList)) {
      const parts = String(prop.player || "").trim().toLowerCase().split(/\s+/);
      const last = parts[parts.length - 1] || "";
      const tm = normAbbr(prop.team || "");
      pRec = box.playerList.find(p => normAbbr(p.team) === tm && p.name.toLowerCase().includes(last)) || null;
    }
    if (!pRec) return null;

    const lineTxt = String(prop.lineStr || prop.statLabel || "").toLowerCase();
    const s = pRec.stats || {};
    let actualVal = null, unit = "", tol = 10;

    if (isCbb) {
      if (lineTxt.includes("pra")) { actualVal = (s.pts || 0) + (s.reb || 0) + (s.ast || 0); unit = "PRA"; tol = 6; }
      else if (lineTxt.includes("reb")) { actualVal = s.reb || 0; unit = "reb"; tol = 2.5; }
      else if (lineTxt.includes("ast")) { actualVal = s.ast || 0; unit = "ast"; tol = 2.0; }
      else if (lineTxt.includes("3pm") || lineTxt.includes("3pt")) { actualVal = s.tpm || 0; unit = "3PM"; tol = 1.2; }
      else { actualVal = s.pts || 0; unit = "pts"; tol = 4.5; }
    } else {
      if (lineTxt.includes("pass td")) { actualVal = s.passTd || 0; unit = "TD"; tol = 0.8; }
      else if (lineTxt.includes("pass yd")) { actualVal = s.passYds || 0; unit = "yds"; tol = 38; }
      else if (lineTxt.includes("rush yd")) { actualVal = s.rushYds || 0; unit = "yds"; tol = 22; }
      else if (lineTxt.includes("rec yd")) { actualVal = s.recYds || 0; unit = "yds"; tol = 22; }
      else if (lineTxt.includes("rec") || lineTxt.includes("catch")) { actualVal = s.rec || 0; unit = "rec"; tol = 1.8; }
      else if (lineTxt.includes("car") || lineTxt.includes("att")) { actualVal = s.rushCar || s.passAtt || 0; unit = "att"; tol = 4.0; }
      else if (lineTxt.includes("td")) { actualVal = (s.rushTd || 0) + (s.recTd || 0); unit = "TD"; tol = 0.8; }
    }

    if (actualVal === null) return null;

    const mLine = String(prop.lineStr || "").match(/^\s*([OU])\s+(\d+(?:\.\d+)?)/i);
    let propOutcome = null;
    if (mLine) {
      const dir = mLine[1].toUpperCase();
      const ln = Number(mLine[2]);
      if (actualVal === ln) propOutcome = "PUSH";
      else if ((dir === "O" && actualVal > ln) || (dir === "U" && actualVal < ln)) propOutcome = "HIT";
      else propOutcome = "MISS";
    }

    return { actualVal, unit, tol, propOutcome };
  }

  function renderActualBoxScoreSection(g, origEval, userEval, isSnapped) {
    const actual = parseActualFinalScore(g);
    if (!actual.hasFinal) return "";
    const box = QLState.boxCache[g.key];
    const isPending = Boolean(QLState.boxPending[g.key]);
    const isCbb = (g.sport === "NCAAB");

    let innerHTML = "";
    if (!box && isPending) {
      innerHTML = `<div class="mono" style="font-size:11px; color:var(--cyan); padding:8px 0;">Syncing official completed ESPN box score for ${esc(g.matchup)}...</div>`;
    } else if (!box) {
      innerHTML = `<div class="mono" style="font-size:11px; color:var(--text-2); padding:8px 0;">Click "Sync Final Box Score" to pull completed team &amp; player stats from ESPN for self-audit cross-referencing.</div>`;
    } else if (box.status !== "ok") {
      innerHTML = `<div class="mono" style="font-size:11px; color:var(--gold); padding:8px 0;">${esc(box.reason || "Box score unavailable.")} (Score-level receipt audit above remains 100% active.)</div>`;
    } else {
      const tsA = (box.teamStats && box.teamStats.away) || {};
      const tsH = (box.teamStats && box.teamStats.home) || {};
      const pickStats = (ts) => isCbb ? [
        ["FG%", ts.fieldGoalPct || "--"],
        ["3P%", ts.threePointFieldGoalPct || "--"],
        ["FT%", ts.freeThrowPct || "--"],
        ["Reb", ts.totalRebounds || "--"],
        ["Ast", ts.assists || "--"],
        ["TO", ts.turnovers || "--"]
      ] : [
        ["Total Yds", ts.totalYards || "--"],
        ["Pass Yds", ts.netPassingYards || "--"],
        ["Rush Yds", ts.rushingYards || "--"],
        ["1st Downs", ts.firstDowns || "--"],
        ["3rd Down", ts.thirdDownEff || "--"],
        ["Turnovers", ts.turnovers || "--"]
      ];

      const teamGrid = `
        <div class="ql-box-team-grid">
          <div class="ql-box-team-card">
            <div class="ql-box-team-hdr"><span>${esc(g.awayTeam)} (AWAY ACTUAL)</span><span style="color:var(--gold);">${actual.awayPts} pts</span></div>
            <div class="ql-box-stat-grid">
              ${pickStats(tsA).map(([k, v]) => `<div class="ql-box-stat-cell"><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join("")}
            </div>
          </div>
          <div class="ql-box-team-card">
            <div class="ql-box-team-hdr"><span>${esc(g.homeTeam)} (HOME ACTUAL)</span><span style="color:var(--gold);">${actual.homePts} pts</span></div>
            <div class="ql-box-stat-grid">
              ${pickStats(tsH).map(([k, v]) => `<div class="ql-box-stat-cell"><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join("")}
            </div>
          </div>
        </div>
      `;

      const origProps = (origEval && Array.isArray(origEval.topProps)) ? origEval.topProps : [];
      const scenProps = (userEval && Array.isArray(userEval.topProps)) ? userEval.topProps : [];
      const crossRows = [];

      scenProps.forEach((sp, idx) => {
        const op = origProps.find(x => x.player === sp.player && x.lineStr === sp.lineStr) || origProps[idx] || sp;
        const matched = matchPropToActualStat(sp, box, isCbb);
        const origNum = parseFloat(op.projStr);
        const scenNum = parseFloat(sp.projStr);
        if (matched) {
          const dPre = Number.isFinite(origNum) ? (matched.actualVal - origNum) : null;
          const dScen = Number.isFinite(scenNum) ? (matched.actualVal - scenNum) : null;
          const inTol = dScen !== null && Math.abs(dScen) <= matched.tol;
          const tighter = (dPre !== null && dScen !== null && Math.abs(dScen) < Math.abs(dPre));
          crossRows.push(`
            <tr>
              <td><strong>${esc(sp.team)} ${esc(sp.player)}</strong><div style="font-size:9.5px; color:var(--text-3);">${esc(sp.lineStr)}</div></td>
              <td>${esc(op.projStr)}</td>
              <td style="color:var(--gold); font-weight:800;">${esc(sp.projStr)}</td>
              <td style="color:var(--cyan); font-weight:800;">${matched.actualVal} ${esc(matched.unit)}</td>
              <td>
                <span style="color:${inTol ? "var(--emerald)" : "var(--text-2)"};">${dScen !== null ? fmtSigned(dScen, 1) : "--"}</span>
                ${matched.propOutcome ? `<span class="ql-tol-pill ${matched.propOutcome === "HIT" ? "is-hit" : (matched.propOutcome === "PUSH" ? "is-gold" : "is-miss")}">${matched.propOutcome}</span>` : ""}
                <span class="ql-tol-pill ${inTol ? "is-hit" : (tighter ? "is-cyan" : "is-gold")}">${inTol ? "IN TOL" : (tighter ? "CLOSER" : "DRIFT")}</span>
              </td>
            </tr>
          `);
        }
      });

      const playerSection = crossRows.length > 0 ? `
        <div class="ql-table-scroll">
          <table class="pf-table">
            <thead>
              <tr>
                <th>Player &amp; Receipt Line</th>
                <th>Pre-Game Proj</th>
                <th>${isSnapped ? "Actual-Script Proj" : "Scenario Proj"}</th>
                <th>Final Box</th>
                <th>Delta &amp; Audit</th>
              </tr>
            </thead>
            <tbody>${crossRows.join("")}</tbody>
          </table>
        </div>
      ` : (box.leaders && box.leaders.length > 0 ? `
        <div>
          <div class="mono" style="font-size:10px; font-weight:800; color:var(--gold); margin-bottom:5px;">COMPLETED GAME BOX-SCORE LEADERS (ESPN VERIFIED)</div>
          <div class="ql-stat-rows">
            ${box.leaders.map(ld => `<div class="ql-srow"><span><strong>${esc(ld.team)} ${esc(ld.name)}</strong> ${ld.pos ? `(${esc(ld.pos)})` : ""}</span><strong style="color:var(--cyan);">${esc(ld.summary)}</strong></div>`).join("")}
          </div>
        </div>
      ` : "");

      innerHTML = `<div class="ql-box-wrap">${teamGrid}${playerSection}</div>`;
    }

    return `
      <div class="ql-panel" id="ql-sc-boxref-slot">
        <div class="ql-panel-head has-tip" data-tip-key="ql_tip_sc_boxref" data-tip-tap="1">
          <span>FINAL BOX-SCORE &amp; RECEIPT CROSS-REFERENCE <span class="tip-hint">ⓘ</span></span>
          <div class="chip-group">
            ${box && box.espnId ? `<span class="badge b-smash">ESPN #${esc(box.espnId)}</span>` : ""}
            <button type="button" class="chip" style="padding:1px 7px; font-size:10px;" onclick="window.DixPixQuantLab.syncActiveBoxScore('${esc(g.key)}')">${isPending ? "Syncing..." : (box && box.status === "ok" ? "Re-Sync Box" : "Sync Final Box Score")}</button>
          </div>
        </div>
        ${innerHTML}
      </div>
    `;
  }

  // =========================================================================
  // 4. CALIBRATION & RELIABILITY COMPUTATION
  // =========================================================================
  function computeLiveCalibration(receipts, sportFilter = "ALL", marketFilter = "ALL", cohortFilter = "STRICT_VERIFIED", versionFilter = "ALL") {
    const primaryCounts = {
      PRESTART_VERIFIED_CURRENT_VERSION: 0,
      PRESTART_LEGACY_VERSION: 0,
      POSTSTART_FLAGGED: 0,
      MISSING_SNAPSHOT: 0,
      MISSING_OR_INVALID_ODDS: 0,
      OTHER_UNVERIFIED: 0
    };
    const secondaryFlags = {
      missing_snapshot: 0,
      missing_timestamp: 0,
      post_start_timestamp: 0,
      missing_odds: 0,
      legacy_version: 0,
      single_sided_odds_estimated_hold: 0
    };

    const allUniqueGames = new Set();
    const cohortUniqueGames = new Set();
    const pairedUniqueGames = new Set();
    const versionCounts = {};
    let totalObs = 0, decisiveObs = 0, pushObs = 0, pendingObs = 0, excludedObs = 0;

    const bins = [
      { label: "50–55%", lo: 0.50, hi: 0.55, n: 0, sumP: 0, wins: 0, units: 0 },
      { label: "55–60%", lo: 0.55, hi: 0.60, n: 0, sumP: 0, wins: 0, units: 0 },
      { label: "60–65%", lo: 0.60, hi: 0.65, n: 0, sumP: 0, wins: 0, units: 0 },
      { label: "65–70%", lo: 0.65, hi: 0.70, n: 0, sumP: 0, wins: 0, units: 0 },
      { label: "70%+",   lo: 0.70, hi: 1.01, n: 0, sumP: 0, wins: 0, units: 0 }
    ];

    let n = 0, sumBrier = 0, sumLogLoss = 0, totalWins = 0, totalUnits = 0;
    let pairedN = 0, pairedModelBrier = 0, pairedMktBrier = 0, pairedModelLL = 0, pairedMktLL = 0;
    let pairedObserved2WayN = 0, pairedAssumedSym110N = 0, pairedEstimatedHoldN = 0;
    let cumU = 0, peakU = 0, maxDd = 0;
    const clvVals = [];

    const parseTs = (s) => {
      if (!s) return null;
      const ms = Date.parse(String(s));
      return Number.isFinite(ms) ? ms : null;
    };
    const isValidAmericanOdds = (v) => {
      if (v === null || v === undefined || v === "") return false;
      const num = Number(v);
      return Number.isFinite(num) && num !== 0 && (num <= -100 || num >= 100);
    };

    receipts.forEach(r => {
      if (sportFilter !== "ALL" && r.sport !== sportFilter) return;
      allUniqueGames.add(r.key);
      const hasSnap = Boolean(r.snapshot && typeof r.snapshot === "object" && Object.keys(r.snapshot).length > 0);
      const commMs = parseTs(r.commenceTime || (r.snapshot && r.snapshot.commence_time));
      const lockMs = parseTs(r.lockedAtUtc || (r.entry && r.entry.locked_at_utc));
      const deltaMin = (commMs !== null && lockMs !== null) ? ((lockMs - commMs) / 60000.0) : null;
      const engVer = String(r.engineVersion || "LEGACY_UNSTAMPED");
      const isLegacyVer = (engVer === "LEGACY_UNSTAMPED" || /v237|v241|v242|v250|legacy/i.test(engVer));

      const mkList = [];
      if ((marketFilter === "ALL" || marketFilter === "SPREAD") && r.spreadRecord) mkList.push({ mk: "SPREAD", rec: r.spreadRecord, rawOdds: r.spreadRecord.odds, oppOdds: r.spreadRecord.opp_odds });
      if ((marketFilter === "ALL" || marketFilter === "TOTAL") && r.totalRecord) mkList.push({ mk: "TOTAL", rec: r.totalRecord, rawOdds: r.totalRecord.odds, oppOdds: r.totalRecord.opp_odds });
      if ((marketFilter === "ALL" || marketFilter === "ML") && r.mlRecord) mkList.push({ mk: "ML", rec: r.mlRecord, rawOdds: r.mlRecord.ml_odds, oppOdds: r.mlRecord.opp_odds });

      mkList.forEach(({ mk, rec, rawOdds, oppOdds }) => {
        totalObs++;
        versionCounts[engVer] = (versionCounts[engVer] || 0) + 1;
        const hasOdds = isValidAmericanOdds(rawOdds);
        const hasOppOdds = isValidAmericanOdds(oppOdds);

        // Independent secondary flags (may overlap)
        if (!hasSnap) secondaryFlags.missing_snapshot++;
        if (deltaMin === null) secondaryFlags.missing_timestamp++;
        else if (deltaMin > 0) secondaryFlags.post_start_timestamp++;
        if (!hasOdds) secondaryFlags.missing_odds++;
        if (isLegacyVer) secondaryFlags.legacy_version++;
        if (hasOdds && !hasOppOdds && !(mk !== "ML" && Math.abs(Number(rawOdds) + 110) < 1e-6)) {
          secondaryFlags.single_sided_odds_estimated_hold++;
        }

        // Strictly mutually exclusive primary classification (sum === totalObs)
        let primaryClass = "OTHER_UNVERIFIED";
        if (!hasSnap) primaryClass = "MISSING_SNAPSHOT";
        else if (deltaMin === null) primaryClass = "OTHER_UNVERIFIED";
        else if (deltaMin > 0) primaryClass = "POSTSTART_FLAGGED";
        else if (!hasOdds) primaryClass = "MISSING_OR_INVALID_ODDS";
        else if (isLegacyVer) primaryClass = "PRESTART_LEGACY_VERSION";
        else primaryClass = "PRESTART_VERIFIED_CURRENT_VERSION";
        primaryCounts[primaryClass]++;

        const res = String(rec.result_tip || rec.result || "PENDING").toUpperCase();
        if (res === "PUSH") { pushObs++; return; }
        if (res !== "HIT" && res !== "MISS" && res !== "BLUE_BALLS") { pendingObs++; return; }
        decisiveObs++;

        if (versionFilter !== "ALL" && engVer !== versionFilter) { excludedObs++; return; }
        if (cohortFilter === "STRICT_VERIFIED" && primaryClass !== "PRESTART_VERIFIED_CURRENT_VERSION") { excludedObs++; return; }
        if (cohortFilter === "PRE_START_ALL" && !(hasSnap && deltaMin !== null && deltaMin <= 0)) { excludedObs++; return; }

        const pRaw = Number(rec.tip_win_pct);
        if (!Number.isFinite(pRaw) || pRaw < 50.0 || pRaw > 99.5) { excludedObs++; return; }
        const p = clamp(pRaw / 100.0, 0.01, 0.99);
        const y = (res === "HIT") ? 1.0 : 0.0;
        const brier = (p - y) * (p - y);
        const ll = -(y * Math.log(p) + (1.0 - y) * Math.log(1.0 - p));

        cohortUniqueGames.add(r.key);
        n++;
        sumBrier += brier;
        sumLogLoss += ll;
        totalWins += y;

        // Profit & Paired Market Baseline ONLY on observations with real recorded odds (NEVER fabricate -110!)
        if (hasOdds) {
          const oNum = Number(rawOdds);
          const dec = americanToDecimal(oNum);
          const u = (y === 1.0) ? (dec - 1.0) : -1.0;
          totalUnits += u;
          cumU += u;
          if (cumU > peakU) peakU = cumU;
          if (peakU - cumU > maxDd) maxDd = peakU - cumU;

          let qMkt = 0.5;
          if (hasOppOdds) {
            const nv = noVigPair(oNum, Number(oppOdds));
            qMkt = clamp(nv.probA, 0.02, 0.98);
            pairedObserved2WayN++;
          } else if (mk !== "ML" && Math.abs(oNum + 110) < 1e-6) {
            // Single-sided -110 without stored opp_odds: explicitly tracked as ASSUMED_SYMMETRIC_110 (not observed 2-way)
            qMkt = 0.50;
            pairedAssumedSym110N++;
          } else {
            // Single-sided price: explicitly labeled estimated 4.5% hold no-vig
            qMkt = clamp(impliedProb(oNum) / 1.045, 0.02, 0.98);
            pairedEstimatedHoldN++;
          }
          pairedUniqueGames.add(r.key);
          pairedN++;
          pairedModelBrier += brier;
          pairedMktBrier += (qMkt - y) * (qMkt - y);
          pairedModelLL += ll;
          pairedMktLL += -(y * Math.log(qMkt) + (1.0 - y) * Math.log(1.0 - qMkt));

          for (let i = 0; i < bins.length; i++) {
            if (p >= bins[i].lo && p < bins[i].hi) { bins[i].units += u; break; }
          }
        }
        if (rec.clv_pts !== undefined && rec.clv_pts !== null && Number.isFinite(Number(rec.clv_pts))) {
          clvVals.push(Number(rec.clv_pts));
        }

        for (let i = 0; i < bins.length; i++) {
          if (p >= bins[i].lo && p < bins[i].hi) {
            bins[i].n++;
            bins[i].sumP += p;
            bins[i].wins += y;
            break;
          }
        }
      });
    });

    let ece = 0;
    const rows = bins.map(b => {
      const predPct = b.n > 0 ? (b.sumP / b.n) * 100.0 : 0;
      const obsPct = b.n > 0 ? (b.wins / b.n) * 100.0 : 0;
      if (n > 0 && b.n > 0) ece += (b.n / n) * Math.abs((b.sumP / b.n) - (b.wins / b.n));
      return {
        label: b.label, n: b.n, wins: b.wins,
        predPct: Number(predPct.toFixed(1)),
        obsPct: Number(obsPct.toFixed(1)),
        gapPp: Number((obsPct - predPct).toFixed(1)),
        roiPct: b.n > 0 ? Number(((b.units / b.n) * 100.0).toFixed(1)) : 0
      };
    });

    const primarySum = Object.values(primaryCounts).reduce((a, b) => a + b, 0);
    return {
      n,
      uniqueGamesInCohort: cohortUniqueGames.size,
      totalUniqueGames: allUniqueGames.size,
      totalObs,
      decisiveObs,
      pushObs,
      pendingObs,
      excludedObs,
      primaryCounts,
      primarySumReconciled: (primarySum === totalObs),
      secondaryFlags,
      versionCounts,
      availableVersions: Object.keys(versionCounts).sort((a, b) => (versionCounts[b] || 0) - (versionCounts[a] || 0)),
      wins: totalWins,
      hitPct: n > 0 ? Number(((totalWins / n) * 100.0).toFixed(1)) : 0,
      brier: n > 0 ? Number((sumBrier / n).toFixed(4)) : null,
      logLoss: n > 0 ? Number((sumLogLoss / n).toFixed(4)) : null,
      ece: n > 0 ? Number((ece * 100.0).toFixed(2)) : null,
      pairedN,
      pairedUniqueGames: pairedUniqueGames.size,
      pairedModelBrier: pairedN > 0 ? Number((pairedModelBrier / pairedN).toFixed(4)) : null,
      pairedMktBrier: pairedN > 0 ? Number((pairedMktBrier / pairedN).toFixed(4)) : null,
      pairedModelLL: pairedN > 0 ? Number((pairedModelLL / pairedN).toFixed(4)) : null,
      pairedMktLL: pairedN > 0 ? Number((pairedMktLL / pairedN).toFixed(4)) : null,
      pairedObserved2WayN,
      pairedAssumedSym110N,
      pairedEstimatedHoldN,
      flatRoiPct: pairedN > 0 ? Number(((totalUnits / pairedN) * 100.0).toFixed(1)) : null,
      netUnits: Number(totalUnits.toFixed(2)),
      maxDrawdownUnits: Number(maxDd.toFixed(2)),
      avgClv: clvVals.length > 0 ? Number((clvVals.reduce((a, b) => a + b, 0) / clvVals.length).toFixed(2)) : null,
      clvN: clvVals.length,
      insufficientSample: cohortUniqueGames.size < 250,
      rows
    };
  }

  // =========================================================================
  // 5. LAYER-5 EXPLICIT BET / WATCH / PASS CLASSIFIER & SIGNAL EXTRACTOR
  // =========================================================================
  function extractSignalBreakdown(item, marketType) {
    const vm = item.v250Model || {};
    const bd = vm.unit_breakdown || vm.ncaa_breakdown || vm.cbb_breakdown || null;
    const sb = (bd && bd.signal_breakdown) ? bd.signal_breakdown : null;
    const mkKey = (marketType === "total") ? "total" : "spread";

    if (sb && sb[mkKey] && Array.isArray(sb[mkKey].items) && sb[mkKey].items.length > 0) {
      return {
        isNative: true,
        sourceLabel: `NATIVE ENGINE EXPORT`,
        anchorMode: sb[mkKey].anchor_mode || "ENGINE",
        anchorVal: Number(sb[mkKey].anchor_val || 0),
        primaryCore: sb[mkKey].primary_core || "",
        fairVal: Number(mkKey === "total" ? sb[mkKey].fair_tot : sb[mkKey].fair_home_sp),
        vegasVal: Number(mkKey === "total" ? sb[mkKey].vegas_tot : sb[mkKey].vegas_home_sp),
        signNote: sb[mkKey].sign_note || "",
        items: sb[mkKey].items.map(x => ({ id: x.id, label: x.label, pts: Number(x.pts || 0), group: x.group || "base" })),
        extraItems: sb[mkKey].c4_pure_items || sb[mkKey].bd_overlay_items || null,
        extraLabel: sb[mkKey].c4_pure_items ? "Layer-1 Pure Physics Terms" : (sb[mkKey].bd_overlay_items ? "Balls Deep Overlay Terms" : "")
      };
    }

    const items = [];
    if (mkKey === "spread") {
      if (bd && bd.wr_te_rb_vs_sec_pts !== undefined) items.push({ id: "sec", label: "WR/TE/RB vs Secondary", pts: Number(bd.wr_te_rb_vs_sec_pts), group: "matchup" });
      if (bd && bd.run_trench_fit_pts !== undefined) items.push({ id: "run", label: "Run Trench Fit", pts: Number(bd.run_trench_fit_pts), group: "matchup" });
      if (bd && bd.pass_trench_linear_pts !== undefined) items.push({ id: "pass", label: "Pass Trench Linear", pts: Number(bd.pass_trench_linear_pts), group: "matchup" });
      if (bd && bd.qb_home_edge !== undefined && Math.abs(Number(bd.qb_home_edge)) >= 0.05) items.push({ id: "qb", label: "QB Edge", pts: Number(bd.qb_home_edge), group: "roster" });
      if (bd && bd.trench_st_home_pts !== undefined) items.push({ id: "trst", label: "Trench + Special Teams", pts: Number(bd.trench_st_home_pts), group: "matchup" });
      if (bd && bd.talent_prior_home_pts !== undefined) items.push({ id: "tal", label: "Talent Composite Prior", pts: Number(bd.talent_prior_home_pts), group: "base" });
      if (bd && bd.verified_roster_home_pts !== undefined && Math.abs(Number(bd.verified_roster_home_pts)) >= 0.05) items.push({ id: "ros", label: "Verified Roster / Opt-Out", pts: Number(bd.verified_roster_home_pts), group: "roster" });
      if (items.length === 0) {
        items.push({ id: "legacy_net", label: "Recorded Net Model Edge (Legacy Snapshot)", pts: Number((item.vegasHomeSpread - item.fairHomeSpread).toFixed(2)), group: "base" });
      }
      return {
        isNative: false,
        sourceLabel: "LEGACY SNAPSHOT RECONSTRUCTION (PARTIAL FIELDS)",
        anchorMode: "LEGACY_RECONSTRUCTED",
        anchorVal: Number(item.vegasHomeSpread || 0),
        primaryCore: "LEGACY",
        fairVal: Number(item.fairHomeSpread || 0),
        vegasVal: Number(item.vegasHomeSpread || 0),
        signNote: "Positive pts favor HOME; full additive reconciliation appears on current-era scrapes.",
        items, extraItems: null, extraLabel: ""
      };
    }

    if (vm.smooth_wind_drag !== undefined && Math.abs(Number(vm.smooth_wind_drag)) >= 0.05) {
      items.push({ id: "wx", label: "Kickoff Weather / Dome Drag", pts: Number(vm.smooth_wind_drag), group: "weather" });
    }
    if (bd && bd.tot_pa_dyn_res !== undefined) items.push({ id: "pa", label: "Scoring Allowed Regression", pts: Number(bd.tot_pa_dyn_res), group: "base" });
    if (bd && bd.tot_div_res !== undefined && Math.abs(Number(bd.tot_div_res)) >= 0.05) items.push({ id: "div", label: "Divisional Grind Damper", pts: Number(bd.tot_div_res), group: "context" });
    if (bd && bd.kicker_tot_delta !== undefined && Math.abs(Number(bd.kicker_tot_delta)) >= 0.05) items.push({ id: "k", label: "Kicker Total Shift", pts: Number(bd.kicker_tot_delta), group: "roster" });
    if (items.length === 0) {
      items.push({ id: "legacy_tot", label: "Recorded Total Edge vs Vegas (Legacy)", pts: Number((item.fairTotal - item.vegasTotal).toFixed(1)), group: "base" });
    }
    return {
      isNative: false,
      sourceLabel: "LEGACY SNAPSHOT RECONSTRUCTION (PARTIAL FIELDS)",
      anchorMode: "LEGACY_RECONSTRUCTED",
      anchorVal: Number(item.vegasTotal || 0),
      primaryCore: "LEGACY",
      fairVal: Number(item.fairTotal || 0),
      vegasVal: Number(item.vegasTotal || 0),
      signNote: "Positive pts push fair total OVER; full additive reconciliation appears on current-era scrapes.",
      items, extraItems: null, extraLabel: ""
    };
  }

  function evaluateLayer5Decision(ctx) {
    const evPct = Number(ctx.evPct || 0);
    const modelProb = Number(ctx.modelProb || 0.5);
    const breakEvenProb = Number(ctx.breakEvenProb || 0.5238);
    const edgePp = Number(((modelProb - breakEvenProb) * 100.0).toFixed(1));
    const isDiv = Boolean(ctx.isDivergence);
    const isGuardVeto = Boolean(ctx.isGuardVeto);
    const hasRevSteam = Boolean(ctx.hasReverseSteam);
    const isSmash = Boolean(ctx.isSmash);
    const hasMissingOdds = Boolean(ctx.hasMissingOdds);
    const isStaleLock = Boolean(ctx.isPostStartLock);

    const reasons = [];
    const flipConditions = [];
    let verdict = "PASS";

    if (isDiv) {
      verdict = "WATCH";
      reasons.push({ ok: false, code: "DIVERGENCE_QUARANTINE", text: "Model diverges sharply past market outlier cap — quarantined as potential blind spot." });
      flipConditions.push("Verify active QB/star injury wire; if no unpriced injury exists and line moves within cap, re-evaluate.");
    } else if (isGuardVeto) {
      verdict = "PASS";
      reasons.push({ ok: false, code: "GUARDRAIL_VETO", text: ctx.guardLabel || "Blocked by sport-specific historical guardrail." });
      flipConditions.push("Hard structural veto — does not flip to BET on price alone.");
    } else if (hasRevSteam) {
      verdict = "WATCH";
      reasons.push({ ok: false, code: "REVERSE_STEAM_CONFLICT", text: `Sharp market moved against pick (${fmtSigned(ctx.steamPts, 1)} pts) without a verified priced injury.` });
      flipConditions.push("Confirm no unreported late scratch; require price improvement after steam settles.");
    } else if (hasMissingOdds) {
      verdict = "PASS";
      reasons.push({ ok: false, code: "PRICE_UNAVAILABLE_VETO", text: "Executable sportsbook odds are missing — BET blocked under conservative policy." });
      flipConditions.push("Requires verified executable sportsbook price before BET eligibility.");
    } else if (evPct >= 3.0 && modelProb > breakEvenProb + 0.015 && (isSmash || evPct >= 5.0)) {
      const mcSe = Number(ctx.mcSe || 0);
      const mcMargin = 1.96 * mcSe;
      if (mcSe > 0 && (modelProb - breakEvenProb) <= mcMargin) {
        verdict = "WATCH";
        reasons.push({ ok: false, code: "MC_UNCERTAINTY_GUARD", text: `Edge (+${edgePp.toFixed(2)} pp) does not exceed 1.96 x MC SE (±${(mcMargin * 100).toFixed(2)} pp) — downgraded to WATCH.` });
        flipConditions.push("Requires stronger line/price edge or additional simulation draws to clear numerical error bound.");
      } else {
        verdict = "BET";
        reasons.push({ ok: true, code: "POSITIVE_EV_AFTER_VIG", text: `Positive EV (+${evPct.toFixed(2)}%) using actual odds (${fmtOdds(ctx.odds)}) with +${edgePp.toFixed(2)} pp over break-even.` });
        if (isSmash) reasons.push({ ok: true, code: "ENGINE_CONVERGENCE_PASS", text: "Cleared sport-specific convergence and calibration gates." });
        if (!isStaleLock) reasons.push({ ok: true, code: "PROVENANCE_CLEAN", text: "Pre-start pricing verified with zero guardrail conflicts." });
        flipConditions.push(`Downgrades to WATCH/PASS if price worsens past ${(breakEvenProb * 100 + 1.5).toFixed(1)}% break-even or sharp steam moves against.`);
      }
    } else if (evPct > -1.0 && modelProb >= breakEvenProb - 0.005) {
      verdict = "WATCH";
      reasons.push({ ok: true, code: "MARGINAL_EDGE", text: `Directional lean (${(modelProb * 100).toFixed(1)}% vs ${(breakEvenProb * 100).toFixed(1)}% BE; EV ${fmtSigned(evPct, 1)}%), below standalone BET hurdle.` });
      flipConditions.push("Upgrades to BET if line improves or reduced-vig price lifts expected value above threshold.");
    } else {
      verdict = "PASS";
      reasons.push({ ok: false, code: "INSUFFICIENT_EDGE", text: `Negative expected value (${fmtSigned(evPct, 1)}% EV; ${fmtSigned(edgePp, 1)} pp vs break-even) after vig.` });
      flipConditions.push(`Requires a >= ${(Math.max(1.5, Math.abs(edgePp) * 0.25)).toFixed(1)}-pt market move or confirmed opponent starter scratch to become playable.`);
    }

    if (hasMissingOdds) {
      reasons.push({ ok: false, code: "PRICE_UNAVAILABLE", text: "Live sportsbook price missing in feed — evaluated at -110 reference only." });
    }
    if (isStaleLock) {
      reasons.push({ ok: false, code: "POST_START_LOCK_FLAG", text: "Receipt snapshot was stamped after scheduled start — flagged in historical audit." });
    }

    return { verdict, reasons, flipConditions };
  }

  // =========================================================================
  // 6. SVG CHART BUILDERS (NATIVE WIN98 DARK MATTE, ZERO DEPENDENCIES)
  // =========================================================================
  function buildHistogramSvg(values, vegasVal, fairVal, titleLeft, titleRight, isMargin, actualVal = null) {
    const W = 520, H = 165, padL = 36, padR = 14, padT = 18, padB = 26;
    const hasAct = (actualVal !== null && actualVal !== undefined && Number.isFinite(Number(actualVal)));
    const minV = isMargin ? Math.min(-36, hasAct ? Math.floor(Number(actualVal) - 4) : -36) : Math.floor(Math.min(vegasVal, fairVal, hasAct ? Number(actualVal) : vegasVal) - 24);
    const maxV = isMargin ? Math.max(36, hasAct ? Math.ceil(Number(actualVal) + 4) : 36) : Math.ceil(Math.max(vegasVal, fairVal, hasAct ? Number(actualVal) : vegasVal) + 24);
    const nBins = 24;
    const step = (maxV - minV) / nBins;
    const counts = new Array(nBins).fill(0);
    for (let i = 0; i < values.length; i++) {
      const idx = Math.floor((values[i] - minV) / step);
      if (idx >= 0 && idx < nBins) counts[idx]++;
    }
    const maxC = Math.max(1, ...counts);
    const xOf = (v) => padL + clamp((v - minV) / (maxV - minV), 0, 1) * (W - padL - padR);
    const barW = Math.max(4, ((W - padL - padR) / nBins) - 2);

    const bars = counts.map((c, idx) => {
      const bCenter = minV + (idx + 0.5) * step;
      const h = (c / maxC) * (H - padT - padB);
      const x = padL + idx * ((W - padL - padR) / nBins) + 1;
      const y = H - padB - h;
      const onFavSide = isMargin ? (bCenter >= -vegasVal) : (bCenter >= vegasVal);
      const fill = onFavSide ? "#2e6b44" : "#3a4558";
      const stroke = onFavSide ? "#52c47a" : "#5a6882";
      return `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${barW.toFixed(1)}" height="${h.toFixed(1)}" fill="${fill}" stroke="${stroke}" stroke-width="0.7" />`;
    }).join("");

    const vMarkerVal = isMargin ? -vegasVal : vegasVal;
    const fMarkerVal = isMargin ? -fairVal : fairVal;
    const xV = xOf(vMarkerVal);
    const xF = xOf(fMarkerVal);

    const ticks = [0, 0.25, 0.5, 0.75, 1].map(f => {
      const tv = Math.round(minV + f * (maxV - minV));
      const x = padL + f * (W - padL - padR);
      return `<text x="${x.toFixed(1)}" y="${H - 8}" fill="#949494" font-size="9" font-family="Consolas, monospace" text-anchor="middle">${isMargin && tv > 0 ? "+" + tv : tv}</text>`;
    }).join("");

    return `
      <div class="ql-chart-head"><span>${esc(titleLeft)}</span><span style="color:var(--text-2);">${esc(titleRight)}</span></div>
      <svg viewBox="0 0 ${W} ${H}" width="100%" height="165" style="display:block;">
        <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="#444" stroke-width="1" />
        ${bars}
        <line x1="${xV.toFixed(1)}" y1="${padT}" x2="${xV.toFixed(1)}" y2="${H - padB}" stroke="#d6b45a" stroke-width="1.6" stroke-dasharray="3 2" />
        <text x="${Math.min(W - 46, Math.max(padL + 26, xV)).toFixed(1)}" y="12" fill="#d6b45a" font-size="8.5" font-family="Consolas, monospace" text-anchor="middle">Vegas</text>
        <line x1="${xF.toFixed(1)}" y1="${padT}" x2="${xF.toFixed(1)}" y2="${H - padB}" stroke="#5fb8c4" stroke-width="1.8" />
        <text x="${Math.min(W - 46, Math.max(padL + 26, xF)).toFixed(1)}" y="${(padT + 10)}" fill="#5fb8c4" font-size="8.5" font-family="Consolas, monospace" text-anchor="middle">DixPix</text>
        ${hasAct ? `<line x1="${xOf(Number(actualVal)).toFixed(1)}" y1="${padT}" x2="${xOf(Number(actualVal)).toFixed(1)}" y2="${H - padB}" stroke="#ef4444" stroke-width="2.2" />
        <text x="${Math.min(W - 46, Math.max(padL + 28, xOf(Number(actualVal)))).toFixed(1)}" y="${(padT + 20)}" fill="#ef4444" font-size="8.5" font-weight="bold" font-family="Consolas, monospace" text-anchor="middle">ACTUAL ${isMargin ? fmtSigned(Number(actualVal), 0) : Math.round(Number(actualVal))}</text>` : ""}
        ${ticks}
      </svg>
    `;
  }

  function ensureTotalHeatmapStyles() {
    if (typeof document === "undefined" || document.getElementById("ql-tot-hm-css")) return;
    const st = document.createElement("style");
    st.id = "ql-tot-hm-css";
    st.textContent = `
      .ql-hm-head-row { display:flex; align-items:center; justify-content:space-between; gap:6px; flex-wrap:wrap; margin-bottom:5px; }
      .ql-hm-tabs { display:inline-flex; gap:3px; flex-wrap:wrap; align-items:center; }
      .ql-hm-tab {
        font-family:Consolas, monospace; font-size:9.5px; font-weight:700;
        padding:1px 6px; cursor:pointer; background:#1b1f28; color:#9fb0c8;
        border:1px solid #353d4f; line-height:1.45;
      }
      .ql-hm-tab:hover { background:#242b38; color:#e6edf7; }
      .ql-hm-tab.is-active { background:#18333a; color:#5fb8c4; border-color:#5fb8c4; }
      .ql-hm-tab.is-gold { background:#2e2614; color:#d6b45a; border-color:#d6b45a; }
      .ql-hm-tab.is-purple { background:#271d36; color:#b388ff; border-color:#b388ff; }
      .ql-hm-stage { position:relative; width:100%; }
      .ql-hm-svg { display:block; width:100%; height:auto; user-select:none; }
      .ql-hm-cell { cursor:crosshair; }
      .ql-hm-cell:hover { stroke:#f0f0f0 !important; stroke-width:1.4px !important; }
      .ql-hm-tip {
        position:absolute; pointer-events:none; z-index:25; display:none;
        background:#0d1016; border:1px solid #5fb8c4; padding:6px 8px;
        min-width:176px; max-width:240px; box-shadow:2px 2px 0 #000;
        font-family:Consolas, monospace; font-size:10px; color:#e6edf7; line-height:1.35;
      }
      .ql-hm-tip-hdr {
        display:flex; justify-content:space-between; gap:8px; font-weight:800;
        color:#d6b45a; border-bottom:1px solid #2a3140; padding-bottom:3px; margin-bottom:4px;
      }
      .ql-hm-tip-row { display:flex; justify-content:space-between; gap:8px; }
      .ql-hm-tip-k { color:#94a0b8; }
      .ql-hm-quads {
        display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:4px;
        margin-top:6px;
      }
      @media (max-width: 640px) { .ql-hm-quads { grid-template-columns:repeat(2, minmax(0, 1fr)); } }
      .ql-hm-quad {
        background:#11151d; border:1px solid #283040; padding:4px 6px;
        font-family:Consolas, monospace; font-size:9.5px; line-height:1.25;
      }
      .ql-hm-quad-k { color:#94a0b8; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
      .ql-hm-quad-v { font-size:11px; font-weight:800; margin-top:1px; }
      .ql-hm-legend {
        display:flex; align-items:center; justify-content:space-between; gap:8px;
        flex-wrap:wrap; margin-top:5px; font-family:Consolas, monospace; font-size:9px; color:#94a0b8;
      }
      .ql-hm-grad {
        display:inline-block; width:86px; height:7px; vertical-align:middle; margin:0 4px;
        border:1px solid #353d4f;
      }
    `;
    document.head.appendChild(st);
  }

  function hmLerpRgb(stops, t) {
    const u = clamp(t, 0, 1);
    if (u <= stops[0][0]) return `rgb(${stops[0][1]},${stops[0][2]},${stops[0][3]})`;
    for (let i = 1; i < stops.length; i++) {
      if (u <= stops[i][0]) {
        const a = stops[i - 1], b = stops[i];
        const f = (u - a[0]) / Math.max(1e-6, b[0] - a[0]);
        const r = Math.round(a[1] + (b[1] - a[1]) * f);
        const g = Math.round(a[2] + (b[2] - a[2]) * f);
        const bl = Math.round(a[3] + (b[3] - a[3]) * f);
        return `rgb(${r},${g},${bl})`;
      }
    }
    const last = stops[stops.length - 1];
    return `rgb(${last[1]},${last[2]},${last[3]})`;
  }

  const HM_STOPS_THERMAL = [
    [0.00, 16, 20, 28],
    [0.14, 24, 38, 56],
    [0.34, 29, 78, 94],
    [0.60, 44, 134, 96],
    [0.84, 128, 174, 72],
    [1.00, 214, 180, 90]
  ];
  const HM_STOPS_OVER = [
    [0.00, 15, 22, 19],
    [0.25, 25, 62, 42],
    [0.65, 48, 138, 84],
    [1.00, 96, 218, 138]
  ];
  const HM_STOPS_UNDER = [
    [0.00, 16, 20, 29],
    [0.25, 34, 48, 72],
    [0.65, 62, 102, 146],
    [1.00, 95, 184, 196]
  ];

  function hmClipLineRect(x0, y0, x1, y1, xmin, ymin, xmax, ymax) {
    let t0 = 0, t1 = 1;
    const dx = x1 - x0, dy = y1 - y0;
    const p = [-dx, dx, -dy, dy];
    const q = [x0 - xmin, xmax - x0, y0 - ymin, ymax - y0];
    for (let i = 0; i < 4; i++) {
      if (Math.abs(p[i]) < 1e-9) {
        if (q[i] < 0) return null;
      } else {
        const r = q[i] / p[i];
        if (p[i] < 0) {
          if (r > t1) return null;
          if (r > t0) t0 = r;
        } else {
          if (r < t0) return null;
          if (r < t1) t1 = r;
        }
      }
    }
    return [x0 + t0 * dx, y0 + t0 * dy, x0 + t1 * dx, y0 + t1 * dy];
  }

  function buildCombinedTotalVizHTML(sim, g, fairTotal, selTot, selSpread, actualObj = null) {
    ensureTotalHeatmapStyles();
    const mode = QLState.probTotalViz || "heatmap2d";
    const pal = QLState.probTotalHmPalette || "thermal";
    const showSp = QLState.probTotalHmSpread !== false;
    const isCbb = String(g.sport || "").toUpperCase() === "NCAAB";
    const hasAct = Boolean(actualObj && actualObj.hasFinal && Number.isFinite(Number(actualObj.actualTotal)));
    const isAltTot = Math.abs(Number(selTot) - Number(g.vegasTotal)) > 0.04;
    const totTag = isAltTot ? `Alt ${Number(selTot).toFixed(1)}` : `Vegas ${Number(g.vegasTotal).toFixed(1)}`;
    const totRes = sim.evalTotal(selTot);

    const nDraws = sim.totals ? sim.totals.length : Number(sim.nDraws || 1);
    const hasHA = Boolean(sim.homes && sim.aways && sim.homes.length === nDraws && sim.aways.length === nDraws);
    const getH = (i) => hasHA ? sim.homes[i] : Math.round((sim.totals[i] + sim.margins[i]) / 2);
    const getA = (i) => hasHA ? sim.aways[i] : Math.round((sim.totals[i] - sim.margins[i]) / 2);

    const headerControls = `
      <div class="ql-hm-head-row">
        <div class="ql-chart-head" style="margin:0; gap:8px;">
          <span>COMBINED TOTAL DISTRIBUTION</span>
          <span style="color:var(--emerald); font-size:10px;">O ${totRes.overPct}% · U ${totRes.underPct}%${totRes.pushPct > 0 ? ` · P ${totRes.pushPct}%` : ""} (${esc(totTag)})</span>
        </div>
        <div class="ql-hm-tabs">
          <button type="button" class="ql-hm-tab ${mode === "heatmap2d" ? "is-active" : ""}" onclick="window.DixPixQuantLab.setProbTotalViz('heatmap2d')">2D Heatmap</button>
          <button type="button" class="ql-hm-tab ${mode === "strip1d" ? "is-active" : ""}" onclick="window.DixPixQuantLab.setProbTotalViz('strip1d')">1D Strip</button>
          <button type="button" class="ql-hm-tab ${mode === "hist_fixed" ? "is-active" : ""}" onclick="window.DixPixQuantLab.setProbTotalViz('hist_fixed')">Histogram</button>
          ${mode === "heatmap2d" ? `
            <button type="button" class="ql-hm-tab ${pal === "ou" ? "is-gold" : ""}" onclick="window.DixPixQuantLab.setProbTotalHmPalette('${pal === "thermal" ? "ou" : "thermal"}')">${pal === "thermal" ? "Thermal" : "O/U Split"}</button>
            <button type="button" class="ql-hm-tab ${showSp ? "is-purple" : ""}" onclick="window.DixPixQuantLab.toggleProbTotalHmSpread()">Spread ${showSp ? "ON" : "OFF"}</button>
          ` : ""}
        </div>
      </div>
    `;

    let bodyHTML = "";

    if (mode === "heatmap2d") {
      const step = isCbb ? 5 : 3;
      const halfSpan = isCbb ? 30 : 21;
      const hMinBase = Math.max(0, Math.floor((sim.meanHome - halfSpan) / step) * step);
      const aMinBase = Math.max(0, Math.floor((sim.meanAway - halfSpan) / step) * step);
      const hMaxBase = Math.ceil((sim.meanHome + halfSpan) / step) * step;
      const aMaxBase = Math.ceil((sim.meanAway + halfSpan) / step) * step;

      const hMin = hasAct ? Math.min(hMinBase, Math.max(0, Math.floor((actualObj.homePts - step) / step) * step)) : hMinBase;
      const aMin = hasAct ? Math.min(aMinBase, Math.max(0, Math.floor((actualObj.awayPts - step) / step) * step)) : aMinBase;
      const hMax = Math.max(hMin + step * 8, hasAct ? Math.max(hMaxBase, Math.ceil((actualObj.homePts + step) / step) * step) : hMaxBase);
      const aMax = Math.max(aMin + step * 8, hasAct ? Math.max(aMaxBase, Math.ceil((actualObj.awayPts + step) / step) * step) : aMaxBase);

      const nCols = Math.max(8, Math.min(18, Math.round((hMax - hMin) / step)));
      const nRows = Math.max(8, Math.min(16, Math.round((aMax - aMin) / step)));
      const hTop = hMin + nCols * step;
      const aTop = aMin + nRows * step;

      const grid = new Int32Array(nRows * nCols);
      let qHO = 0, qHU = 0, qAO = 0, qAU = 0;
      const refSp = Number.isFinite(Number(selSpread)) ? Number(selSpread) : Number(g.vegasHomeSpread);

      for (let i = 0; i < nDraws; i++) {
        const h = getH(i);
        const a = getA(i);
        const t = h + a;
        const m = h - a;
        const ci = Math.floor((h - hMin) / step);
        const ri = Math.floor((a - aMin) / step);
        if (ci >= 0 && ci < nCols && ri >= 0 && ri < nRows) {
          grid[ri * nCols + ci]++;
        }
        const homeCov = (m + refSp) > 0;
        const isOv = t > selTot;
        const isUn = t < selTot;
        if (homeCov && isOv) qHO++;
        else if (homeCov && isUn) qHU++;
        else if (!homeCov && (m + refSp) < 0 && isOv) qAO++;
        else if (!homeCov && (m + refSp) < 0 && isUn) qAU++;
      }

      let maxCell = 1;
      for (let k = 0; k < grid.length; k++) if (grid[k] > maxCell) maxCell = grid[k];

      const W = 520, H = 228, padL = 42, padR = 14, padT = 18, padB = 30;
      const plotW = W - padL - padR;
      const plotH = H - padT - padB;
      const cw = plotW / nCols;
      const ch = plotH / nRows;

      const xOfH = (hv) => padL + ((hv - hMin) / (hTop - hMin)) * plotW;
      const yOfA = (av) => padT + (1.0 - (av - aMin) / (aTop - aMin)) * plotH;

      const cells = [];
      for (let ri = 0; ri < nRows; ri++) {
        const aLo = aMin + ri * step;
        const aHi = aLo + step - 1;
        const aMid = aLo + step * 0.5;
        const y = padT + (nRows - 1 - ri) * ch;
        for (let ci = 0; ci < nCols; ci++) {
          const cnt = grid[ri * nCols + ci];
          const hLo = hMin + ci * step;
          const hHi = hLo + step - 1;
          const hMid = hLo + step * 0.5;
          const x = padL + ci * cw;
          const pct = (cnt / nDraws) * 100.0;
          const norm = cnt > 0 ? Math.pow(cnt / maxCell, 0.72) : 0;
          const totMid = hMid + aMid;
          const mMid = hMid - aMid;
          const isOverCell = totMid > selTot;
          let fill = "#10141c";
          if (cnt > 0) {
            fill = pal === "ou"
              ? hmLerpRgb(isOverCell ? HM_STOPS_OVER : HM_STOPS_UNDER, 0.14 + 0.86 * norm)
              : hmLerpRgb(HM_STOPS_THERMAL, norm);
          }
          const lblTxt = (pct >= 1.8 && cw >= 24 && ch >= 14)
            ? `<text x="${(x + cw / 2).toFixed(1)}" y="${(y + ch / 2 + 3).toFixed(1)}" fill="${norm > 0.78 ? "#0b0e13" : "#e6edf7"}" font-size="8" font-weight="bold" font-family="Consolas, monospace" text-anchor="middle" pointer-events="none">${pct.toFixed(1)}</text>`
            : "";
          cells.push(
            `<rect class="ql-hm-cell" x="${(x + 0.5).toFixed(1)}" y="${(y + 0.5).toFixed(1)}" width="${Math.max(1, cw - 1).toFixed(1)}" height="${Math.max(1, ch - 1).toFixed(1)}" fill="${fill}" stroke="#1c2230" stroke-width="0.6"` +
            ` data-hm-title="${esc(g.awayTeam)} ${aLo}-${aHi} · ${esc(g.homeTeam)} ${hLo}-${hHi}"` +
            ` data-hm-tot="${aLo + hLo}–${aHi + hHi} (avg ${totMid.toFixed(0)})"` +
            ` data-hm-mar="${esc(g.homeTeam)} ${fmtSigned(mMid, 0)}"` +
            ` data-hm-prob="${pct.toFixed(2)}% (${cnt}/${nDraws})"` +
            ` data-hm-ou="${isOverCell ? "OVER" : "UNDER"} ${Number(selTot).toFixed(1)}"` +
            ` data-hm-sp="${(mMid + refSp) >= 0 ? esc(g.homeTeam) + " COV" : esc(g.awayTeam) + " COV"}" />${lblTxt}`
          );
        }
      }

      // Clipped diagonal lines: h + a = selTot (Vegas/Alt), h + a = fairTotal (DixPix), h - a = -refSp (Spread)
      const diagTotV = hmClipLineRect(hMin, selTot - hMin, hTop, selTot - hTop, hMin, aMin, hTop, aTop);
      const diagTotF = hmClipLineRect(hMin, fairTotal - hMin, hTop, fairTotal - hTop, hMin, aMin, hTop, aTop);
      const diagSp = showSp ? hmClipLineRect(hMin, hMin + refSp, hTop, hTop + refSp, hMin, aMin, hTop, aTop) : null;

      const lineSvg = (seg, stroke, width, dash) => seg
        ? `<line x1="${xOfH(seg[0]).toFixed(1)}" y1="${yOfA(seg[1]).toFixed(1)}" x2="${xOfH(seg[2]).toFixed(1)}" y2="${yOfA(seg[3]).toFixed(1)}" stroke="${stroke}" stroke-width="${width}" ${dash ? `stroke-dasharray="${dash}"` : ""} pointer-events="none" />`
        : "";

      const xTicks = [];
      const xStride = nCols > 12 ? 2 : 1;
      for (let ci = 0; ci < nCols; ci += xStride) {
        const hv = hMin + ci * step + Math.floor(step / 2);
        xTicks.push(`<text x="${(padL + (ci + 0.5) * cw).toFixed(1)}" y="${H - 15}" fill="#949494" font-size="8.2" font-family="Consolas, monospace" text-anchor="middle">${hv}</text>`);
      }
      const yTicks = [];
      const yStride = nRows > 10 ? 2 : 1;
      for (let ri = 0; ri < nRows; ri += yStride) {
        const av = aMin + ri * step + Math.floor(step / 2);
        const cy = padT + (nRows - 1 - ri + 0.5) * ch + 3;
        yTicks.push(`<text x="${padL - 5}" y="${cy.toFixed(1)}" fill="#949494" font-size="8.2" font-family="Consolas, monospace" text-anchor="end">${av}</text>`);
      }

      const cxMean = xOfH(sim.meanHome), cyMean = yOfA(sim.meanAway);
      const meanMarker = (sim.meanHome >= hMin && sim.meanHome <= hTop && sim.meanAway >= aMin && sim.meanAway <= aTop)
        ? `<g pointer-events="none">
             <circle cx="${cxMean.toFixed(1)}" cy="${cyMean.toFixed(1)}" r="4.5" fill="none" stroke="#ffffff" stroke-width="1.3" />
             <line x1="${(cxMean - 6).toFixed(1)}" y1="${cyMean.toFixed(1)}" x2="${(cxMean + 6).toFixed(1)}" y2="${cyMean.toFixed(1)}" stroke="#ffffff" stroke-width="1" />
             <line x1="${cxMean.toFixed(1)}" y1="${(cyMean - 6).toFixed(1)}" x2="${cxMean.toFixed(1)}" y2="${(cyMean + 6).toFixed(1)}" stroke="#ffffff" stroke-width="1" />
           </g>` : "";

      const actMarker = hasAct
        ? `<g pointer-events="none">
             <rect x="${(xOfH(actualObj.homePts) - 4.5).toFixed(1)}" y="${(yOfA(actualObj.awayPts) - 4.5).toFixed(1)}" width="9" height="9" fill="#ef4444" stroke="#fff" stroke-width="1.2" />
             <text x="${Math.min(W - 44, Math.max(padL + 30, xOfH(actualObj.homePts))).toFixed(1)}" y="${Math.max(padT + 9, yOfA(actualObj.awayPts) - 7).toFixed(1)}" fill="#ef4444" font-size="8.2" font-weight="bold" font-family="Consolas, monospace" text-anchor="middle">ACTUAL ${actualObj.awayPts}-${actualObj.homePts}</text>
           </g>` : "";

      const gradStyle = pal === "ou"
        ? "background:linear-gradient(90deg, #3e6692 0%, #5fb8c4 48%, #2e6b44 52%, #60da8a 100%);"
        : "background:linear-gradient(90deg, #10141c 0%, #1d4e5e 34%, #2c8660 62%, #d6b45a 100%);";

      bodyHTML = `
        <div class="ql-hm-stage">
          <svg class="ql-hm-svg" viewBox="0 0 ${W} ${H}">
            <rect x="${padL}" y="${padT}" width="${plotW}" height="${plotH}" fill="#0d1016" stroke="#30384a" stroke-width="0.8" />
            ${cells.join("")}
            ${lineSvg(diagTotF, "#5fb8c4", 1.7, null)}
            ${lineSvg(diagTotV, "#d6b45a", 1.8, "4 2")}
            ${lineSvg(diagSp, "#b388ff", 1.3, "3 3")}
            ${meanMarker}
            ${actMarker}
            ${xTicks.join("")}
            ${yTicks.join("")}
            <text x="${(padL + plotW / 2).toFixed(1)}" y="${H - 3}" fill="#9fb0c8" font-size="8.5" font-weight="bold" font-family="Consolas, monospace" text-anchor="middle">${esc(g.homeTeam)} SCORE (HOME, ${step}-PT BANDS)</text>
            <text x="11" y="${(padT + plotH / 2).toFixed(1)}" fill="#9fb0c8" font-size="8.5" font-weight="bold" font-family="Consolas, monospace" text-anchor="middle" transform="rotate(-90 11 ${(padT + plotH / 2).toFixed(1)})">${esc(g.awayTeam)} (AWAY)</text>
            <text x="${padL + 4}" y="11" fill="#d6b45a" font-size="8.2" font-family="Consolas, monospace">-- ${esc(totTag)}</text>
            <text x="${padL + 114}" y="11" fill="#5fb8c4" font-size="8.2" font-family="Consolas, monospace">— DixPix ${Number(fairTotal).toFixed(1)}</text>
            ${showSp ? `<text x="${padL + 220}" y="11" fill="#b388ff" font-size="8.2" font-family="Consolas, monospace">-- Sp ${esc(g.homeTeam)} ${fmtSigned(refSp, 1)}</text>` : ""}
            <text x="${W - padR}" y="11" fill="#c7d2e4" font-size="8.2" font-family="Consolas, monospace" text-anchor="end">&oplus; E[${sim.meanAway}-${sim.meanHome}]</text>
          </svg>
          <div class="ql-hm-tip" id="ql-hm-tip"></div>
        </div>
        <div class="ql-hm-legend">
          <span>Density: Low <span class="ql-hm-grad" style="${gradStyle}"></span> High (Hover cell for exact odds &amp; script)</span>
          <span>Above-right of gold diagonal = <strong style="color:var(--emerald);">OVER</strong></span>
        </div>
        ${showSp ? `
          <div class="ql-hm-quads">
            <div class="ql-hm-quad"><div class="ql-hm-quad-k">${esc(g.homeTeam)} ${fmtSigned(refSp, 1)} + O</div><div class="ql-hm-quad-v" style="color:var(--emerald);">${((qHO / nDraws) * 100).toFixed(1)}%</div></div>
            <div class="ql-hm-quad"><div class="ql-hm-quad-k">${esc(g.homeTeam)} ${fmtSigned(refSp, 1)} + U</div><div class="ql-hm-quad-v" style="color:var(--cyan);">${((qHU / nDraws) * 100).toFixed(1)}%</div></div>
            <div class="ql-hm-quad"><div class="ql-hm-quad-k">${esc(g.awayTeam)} ${fmtSigned(-refSp, 1)} + O</div><div class="ql-hm-quad-v" style="color:var(--gold);">${((qAO / nDraws) * 100).toFixed(1)}%</div></div>
            <div class="ql-hm-quad"><div class="ql-hm-quad-k">${esc(g.awayTeam)} ${fmtSigned(-refSp, 1)} + U</div><div class="ql-hm-quad-v" style="color:#9fb0c8;">${((qAU / nDraws) * 100).toFixed(1)}%</div></div>
          </div>
        ` : ""}
      `;
    } else if (mode === "strip1d") {
      const span = isCbb ? 36 : 26;
      const tMin = Math.max(0, Math.floor(Math.min(selTot, fairTotal, hasAct ? actualObj.actualTotal : selTot) - span));
      const tMax = Math.ceil(Math.max(selTot, fairTotal, hasAct ? actualObj.actualTotal : selTot) + span);
      const nInt = Math.max(10, tMax - tMin + 1);
      const counts = new Int32Array(nInt);
      for (let i = 0; i < nDraws; i++) {
        const idx = sim.totals[i] - tMin;
        if (idx >= 0 && idx < nInt) counts[idx]++;
      }
      let maxC = 1;
      for (let i = 0; i < nInt; i++) if (counts[i] > maxC) maxC = counts[i];

      const W = 520, H = 165, padL = 28, padR = 14, padT = 22, stripY = 66, stripH = 54, padB = 34;
      const plotW = W - padL - padR;
      const cw = plotW / nInt;
      const xOf = (v) => padL + clamp((v - tMin) / Math.max(1, tMax - tMin), 0, 1) * plotW;

      const cols = [];
      const sparkPts = [];
      for (let i = 0; i < nInt; i++) {
        const tv = tMin + i;
        const c = counts[i];
        const pct = (c / nDraws) * 100.0;
        const norm = c > 0 ? Math.pow(c / maxC, 0.78) : 0;
        const isOv = tv > selTot;
        const fill = c > 0 ? hmLerpRgb(isOv ? HM_STOPS_OVER : HM_STOPS_UNDER, 0.14 + 0.86 * norm) : "#10141c";
        const x = padL + i * cw;
        const sy = stripY - 6 - (c / maxC) * (stripY - padT - 10);
        sparkPts.push(`${(x + cw / 2).toFixed(1)},${sy.toFixed(1)}`);
        cols.push(
          `<rect class="ql-hm-cell" x="${x.toFixed(1)}" y="${stripY}" width="${Math.max(1, cw - 0.4).toFixed(1)}" height="${stripH}" fill="${fill}" stroke="#161b24" stroke-width="0.35"` +
          ` data-hm-title="Exact Total = ${tv} pts"` +
          ` data-hm-tot="${tv} combined pts"` +
          ` data-hm-mar="P10..P90: ${sim.totalP10}–${sim.totalP90}"` +
          ` data-hm-prob="${pct.toFixed(2)}% (${c}/${nDraws})"` +
          ` data-hm-ou="${tv > selTot ? "OVER" : (tv < selTot ? "UNDER" : "PUSH")} ${Number(selTot).toFixed(1)}"` +
          ` data-hm-sp="Median ${sim.totalP50}" />`
        );
      }

      const xV = xOf(selTot), xF = xOf(fairTotal);
      const pctTicks = [
        ["P10", sim.totalP10], ["P25", sim.totalP25], ["P50", sim.totalP50], ["P75", sim.totalP75], ["P90", sim.totalP90]
      ].map(([lbl, v]) => {
        const xv = xOf(v);
        return `<line x1="${xv.toFixed(1)}" y1="${stripY + stripH}" x2="${xv.toFixed(1)}" y2="${stripY + stripH + 6}" stroke="#6c7890" stroke-width="1" />` +
               `<text x="${xv.toFixed(1)}" y="${stripY + stripH + 17}" fill="#9fb0c8" font-size="8" font-family="Consolas, monospace" text-anchor="middle">${lbl}:${v}</text>`;
      }).join("");

      bodyHTML = `
        <div class="ql-hm-stage">
          <svg class="ql-hm-svg" viewBox="0 0 ${W} ${H}">
            <polyline points="${sparkPts.join(" ")}" fill="none" stroke="#5fb8c4" stroke-width="1.5" opacity="0.9" pointer-events="none" />
            ${cols.join("")}
            <line x1="${xF.toFixed(1)}" y1="${padT}" x2="${xF.toFixed(1)}" y2="${stripY + stripH + 2}" stroke="#5fb8c4" stroke-width="1.8" pointer-events="none" />
            <text x="${Math.min(W - 44, Math.max(padL + 26, xF)).toFixed(1)}" y="14" fill="#5fb8c4" font-size="8.4" font-family="Consolas, monospace" text-anchor="middle">DixPix ${Number(fairTotal).toFixed(1)}</text>
            <line x1="${xV.toFixed(1)}" y1="${padT}" x2="${xV.toFixed(1)}" y2="${stripY + stripH + 2}" stroke="#d6b45a" stroke-width="1.8" stroke-dasharray="3 2" pointer-events="none" />
            <text x="${Math.min(W - 44, Math.max(padL + 26, xV)).toFixed(1)}" y="${H - 4}" fill="#d6b45a" font-size="8.4" font-family="Consolas, monospace" text-anchor="middle">${esc(totTag)}</text>
            ${hasAct ? `<line x1="${xOf(actualObj.actualTotal).toFixed(1)}" y1="${padT}" x2="${xOf(actualObj.actualTotal).toFixed(1)}" y2="${stripY + stripH + 2}" stroke="#ef4444" stroke-width="2" pointer-events="none" />` : ""}
            ${pctTicks}
          </svg>
          <div class="ql-hm-tip" id="ql-hm-tip"></div>
        </div>
        <div class="ql-hm-legend">
          <span>Exact 1-pt integer density (Zero bin-width distortion)</span>
          <span>Teal = Under · Emerald = Over</span>
        </div>
      `;
    } else {
      // Integer-aligned 2-pt histogram (fixes fractional bin spike artifact!)
      const binW = isCbb ? 4 : 2;
      const span = isCbb ? 36 : 24;
      const minV = Math.max(0, Math.floor((Math.min(selTot, fairTotal, hasAct ? actualObj.actualTotal : selTot) - span) / binW) * binW);
      const maxV = Math.ceil((Math.max(selTot, fairTotal, hasAct ? actualObj.actualTotal : selTot) + span) / binW) * binW;
      const nBins = Math.max(8, Math.round((maxV - minV) / binW));
      const counts = new Int32Array(nBins);
      for (let i = 0; i < nDraws; i++) {
        const idx = Math.floor((sim.totals[i] - minV) / binW);
        if (idx >= 0 && idx < nBins) counts[idx]++;
      }
      let maxC = 1;
      for (let i = 0; i < nBins; i++) if (counts[i] > maxC) maxC = counts[i];

      const W = 520, H = 165, padL = 36, padR = 14, padT = 18, padB = 26;
      const plotW = W - padL - padR;
      const plotH = H - padT - padB;
      const xOf = (v) => padL + clamp((v - minV) / Math.max(1, maxV - minV), 0, 1) * plotW;
      const bw = Math.max(3, (plotW / nBins) - 2);

      const bars = [];
      for (let idx = 0; idx < nBins; idx++) {
        const c = counts[idx];
        const bLo = minV + idx * binW;
        const bHi = bLo + binW - 1;
        const bMid = bLo + binW * 0.5;
        const h = (c / maxC) * plotH;
        const x = padL + idx * (plotW / nBins) + 1;
        const y = H - padB - h;
        const onOver = bMid >= selTot;
        const pct = (c / nDraws) * 100.0;
        bars.push(
          `<rect class="ql-hm-cell" x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${bw.toFixed(1)}" height="${h.toFixed(1)}" fill="${onOver ? "#2e6b44" : "#3a4558"}" stroke="${onOver ? "#52c47a" : "#5a6882"}" stroke-width="0.7"` +
          ` data-hm-title="Total Band: ${bLo}–${bHi} pts"` +
          ` data-hm-tot="${bLo}–${bHi} (${binW}-pt aligned)"` +
          ` data-hm-mar="P10..P90: ${sim.totalP10}–${sim.totalP90}"` +
          ` data-hm-prob="${pct.toFixed(2)}% (${c}/${nDraws})"` +
          ` data-hm-ou="${onOver ? "OVER" : "UNDER"} ${Number(selTot).toFixed(1)}"` +
          ` data-hm-sp="Zero spike bias" />`
        );
      }

      const xV = xOf(selTot), xF = xOf(fairTotal);
      const ticks = [0, 0.25, 0.5, 0.75, 1].map(f => {
        const tv = Math.round(minV + f * (maxV - minV));
        const x = padL + f * plotW;
        return `<text x="${x.toFixed(1)}" y="${H - 8}" fill="#949494" font-size="9" font-family="Consolas, monospace" text-anchor="middle">${tv}</text>`;
      }).join("");

      bodyHTML = `
        <div class="ql-hm-stage">
          <svg class="ql-hm-svg" viewBox="0 0 ${W} ${H}">
            <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="#444" stroke-width="1" />
            ${bars.join("")}
            <line x1="${xV.toFixed(1)}" y1="${padT}" x2="${xV.toFixed(1)}" y2="${H - padB}" stroke="#d6b45a" stroke-width="1.6" stroke-dasharray="3 2" pointer-events="none" />
            <text x="${Math.min(W - 46, Math.max(padL + 26, xV)).toFixed(1)}" y="12" fill="#d6b45a" font-size="8.5" font-family="Consolas, monospace" text-anchor="middle">${isAltTot ? "Alt" : "Vegas"}</text>
            <line x1="${xF.toFixed(1)}" y1="${padT}" x2="${xF.toFixed(1)}" y2="${H - padB}" stroke="#5fb8c4" stroke-width="1.8" pointer-events="none" />
            <text x="${Math.min(W - 46, Math.max(padL + 26, xF)).toFixed(1)}" y="${padT + 10}" fill="#5fb8c4" font-size="8.5" font-family="Consolas, monospace" text-anchor="middle">DixPix</text>
            ${hasAct ? `<line x1="${xOf(actualObj.actualTotal).toFixed(1)}" y1="${padT}" x2="${xOf(actualObj.actualTotal).toFixed(1)}" y2="${H - padB}" stroke="#ef4444" stroke-width="2.2" pointer-events="none" />` : ""}
            ${ticks}
          </svg>
          <div class="ql-hm-tip" id="ql-hm-tip"></div>
        </div>
      `;
    }

    return `${headerControls}${bodyHTML}`;
  }

  function bindTotalHeatmapTooltip() {
    const well = document.getElementById("ql-prob-tot-well");
    if (!well) return;
    const stage = well.querySelector(".ql-hm-stage");
    const tip = well.querySelector("#ql-hm-tip");
    if (!stage || !tip || stage._qlHmBound) return;
    stage._qlHmBound = true;

    const showTip = (e) => {
      const cell = e.target && e.target.closest ? e.target.closest(".ql-hm-cell") : null;
      if (!cell) { tip.style.display = "none"; return; }
      const title = cell.getAttribute("data-hm-title") || "";
      const tot = cell.getAttribute("data-hm-tot") || "";
      const mar = cell.getAttribute("data-hm-mar") || "";
      const prob = cell.getAttribute("data-hm-prob") || "";
      const ou = cell.getAttribute("data-hm-ou") || "";
      const sp = cell.getAttribute("data-hm-sp") || "";
      const ouCol = ou.startsWith("OVER") ? "#52c47a" : "#5fb8c4";
      tip.innerHTML = `
        <div class="ql-hm-tip-hdr"><span>${esc(title)}</span><span style="color:${ouCol};">${esc(ou)}</span></div>
        <div class="ql-hm-tip-row"><span class="ql-hm-tip-k">Sim Prob</span><strong style="color:#f0f0f0;">${esc(prob)}</strong></div>
        <div class="ql-hm-tip-row"><span class="ql-hm-tip-k">Combined</span><span>${esc(tot)}</span></div>
        <div class="ql-hm-tip-row"><span class="ql-hm-tip-k">Margin / Split</span><span>${esc(mar)} · ${esc(sp)}</span></div>
      `;
      tip.style.display = "block";
      const rect = stage.getBoundingClientRect();
      const tw = tip.offsetWidth || 190;
      const th = tip.offsetHeight || 74;
      let lx = e.clientX - rect.left + 12;
      let ly = e.clientY - rect.top - th - 10;
      if (lx + tw > rect.width - 4) lx = e.clientX - rect.left - tw - 12;
      if (lx < 4) lx = 4;
      if (ly < 4) ly = e.clientY - rect.top + 14;
      tip.style.left = lx.toFixed(0) + "px";
      tip.style.top = ly.toFixed(0) + "px";
    };

    stage.addEventListener("pointermove", showTip);
    stage.addEventListener("pointerdown", showTip);
    stage.addEventListener("pointerleave", () => { tip.style.display = "none"; });
  }

  function computeCdfGeom(vegasHomeSpread) {
    const W = 520, H = 155, padL = 38, padR = 14, padT = 16, padB = 26;
    const minL = Math.round(vegasHomeSpread - 12);
    const maxL = Math.round(vegasHomeSpread + 12);
    const xOf = (ln) => padL + clamp((ln - minL) / Math.max(1, maxL - minL), 0, 1) * (W - padL - padR);
    const yOf = (p) => padT + (1.0 - clamp(p / 100.0, 0, 1)) * (H - padT - padB);
    return { W, H, padL, padR, padT, padB, minL, maxL, xOf, yOf };
  }

  function computeCdfPillCoords(xSel, ySel, W, padL, padR, padT) {
    const pillW = 86, pillH = 16;
    let px = xSel + 8;
    if (px + pillW > W - padR) px = xSel - pillW - 8;
    px = Math.max(padL + 2, Math.min(W - padR - pillW, px));
    let py = ySel - pillH - 6;
    if (py < padT) py = ySel + 8;
    return { px, py, pillW, pillH };
  }

  function buildCoverCdfSvg(sim, vegasHomeSpread, selectedHomeLine, homeCode, actualHomeSpread = null) {
    const { W, H, padL, padR, padT, padB, minL, maxL, xOf, yOf } = computeCdfGeom(vegasHomeSpread);
    const pts = [];
    for (let ln = minL; ln <= maxL + 0.001; ln += 0.5) {
      const r = sim.evalHomeSpread(ln);
      pts.push({ ln, p: r.coverPct });
    }
    const poly = pts.map(d => `${xOf(d.ln).toFixed(1)},${yOf(d.p).toFixed(1)}`).join(" ");
    const xSel = xOf(selectedHomeLine);
    const selCov = sim.evalHomeSpread(selectedHomeLine).coverPct;
    const ySel = yOf(selCov);
    const { px, py, pillW, pillH } = computeCdfPillCoords(xSel, ySel, W, padL, padR, padT);

    const grid = [25, 50, 75].map(p => {
      const y = yOf(p);
      return `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="#242424" stroke-width="1" />
              <text x="${padL - 5}" y="${(y + 3).toFixed(1)}" fill="#949494" font-size="8.5" font-family="Consolas, monospace" text-anchor="end">${p}%</text>`;
    }).join("");

    const xTicks = [minL, Math.round((minL + maxL) / 2), maxL].map(ln => `
      <text x="${xOf(ln).toFixed(1)}" y="${H - 8}" fill="#949494" font-size="8.5" font-family="Consolas, monospace" text-anchor="middle">${homeCode} ${fmtSigned(ln, 0)}</text>
    `).join("");

    return `
      <div class="ql-chart-head">
        <span>CUMULATIVE SPREAD COVER CDF (${esc(homeCode)})<span class="ql-cdf-hint">· Click or drag curve</span></span>
        <span id="ql-cdf-readout" style="color:var(--cyan);">At ${fmtSigned(selectedHomeLine, 1)}: ${selCov.toFixed(1)}%</span>
      </div>
      <svg id="ql-cdf-svg" class="ql-cdf-svg" tabindex="0" role="slider" aria-label="Interactive Spread Cover CDF" aria-valuemin="${minL}" aria-valuemax="${maxL}" aria-valuenow="${selectedHomeLine}" viewBox="0 0 ${W} ${H}" width="100%" height="155" style="display:block;" data-min-l="${minL}" data-max-l="${maxL}" data-pad-l="${padL}" data-pad-r="${padR}" data-w="${W}" data-vegas="${vegasHomeSpread}">
        <rect x="${padL}" y="${padT}" width="${W - padL - padR}" height="${H - padT - padB}" fill="transparent" />
        ${grid}
        <polyline points="${poly}" fill="none" stroke="#5fb8c4" stroke-width="2" />
        <line id="ql-cdf-hguide" x1="${padL}" y1="${ySel.toFixed(1)}" x2="${xSel.toFixed(1)}" y2="${ySel.toFixed(1)}" stroke="#52c47a" stroke-opacity="0.45" stroke-width="1" stroke-dasharray="2 2" />
        <line id="ql-cdf-vguide" x1="${xSel.toFixed(1)}" y1="${padT}" x2="${xSel.toFixed(1)}" y2="${H - padB}" stroke="#d6b45a" stroke-width="1.3" stroke-dasharray="3 2" />
        ${(actualHomeSpread !== null && actualHomeSpread !== undefined && Number.isFinite(Number(actualHomeSpread))) ? `<line x1="${xOf(Number(actualHomeSpread)).toFixed(1)}" y1="${padT}" x2="${xOf(Number(actualHomeSpread)).toFixed(1)}" y2="${H - padB}" stroke="#ef4444" stroke-width="1.8" />
        <text x="${Math.min(W - 44, Math.max(padL + 28, xOf(Number(actualHomeSpread)))).toFixed(1)}" y="${padT + 9}" fill="#ef4444" font-size="8.2" font-weight="bold" font-family="Consolas, monospace" text-anchor="middle">ACTUAL</text>` : ""}
        <rect id="ql-cdf-halo" x="${(xSel - 8).toFixed(1)}" y="${(ySel - 8).toFixed(1)}" width="16" height="16" fill="rgba(82,196,122,0.14)" stroke="#52c47a" stroke-opacity="0.55" stroke-width="1" />
        <rect id="ql-cdf-dot" x="${(xSel - 4.5).toFixed(1)}" y="${(ySel - 4.5).toFixed(1)}" width="9" height="9" fill="#52c47a" stroke="#000" stroke-width="1.2" />
        <rect id="ql-cdf-pill-bg" x="${px.toFixed(1)}" y="${py.toFixed(1)}" width="${pillW}" height="${pillH}" fill="#0c0c0c" stroke="#5fb8c4" stroke-width="0.9" />
        <text id="ql-cdf-pill-txt" x="${(px + pillW / 2).toFixed(1)}" y="${(py + 11).toFixed(1)}" fill="#f0f0f0" font-size="8.5" font-weight="bold" font-family="Consolas, monospace" text-anchor="middle">${fmtSigned(selectedHomeLine, 1)} · ${selCov.toFixed(1)}%</text>
        ${xTicks}
      </svg>
    `;
  }

  function updateCoverCdfInPlace(sim, vegasHomeSpread, selectedHomeLine) {
    const svg = document.getElementById("ql-cdf-svg");
    const vGuide = document.getElementById("ql-cdf-vguide");
    const hGuide = document.getElementById("ql-cdf-hguide");
    const halo = document.getElementById("ql-cdf-halo");
    const dot = document.getElementById("ql-cdf-dot");
    const pillBg = document.getElementById("ql-cdf-pill-bg");
    const pillTxt = document.getElementById("ql-cdf-pill-txt");
    const readout = document.getElementById("ql-cdf-readout");
    if (!svg || !vGuide || !dot) return false;

    const { W, padL, padR, padT, xOf, yOf } = computeCdfGeom(vegasHomeSpread);
    const xSel = xOf(selectedHomeLine);
    const selCov = sim.evalHomeSpread(selectedHomeLine).coverPct;
    const ySel = yOf(selCov);
    const { px, py, pillW } = computeCdfPillCoords(xSel, ySel, W, padL, padR, padT);

    vGuide.setAttribute("x1", xSel.toFixed(1));
    vGuide.setAttribute("x2", xSel.toFixed(1));
    if (hGuide) {
      hGuide.setAttribute("y1", ySel.toFixed(1));
      hGuide.setAttribute("y2", ySel.toFixed(1));
      hGuide.setAttribute("x2", xSel.toFixed(1));
    }
    if (halo) {
      halo.setAttribute("x", (xSel - 8).toFixed(1));
      halo.setAttribute("y", (ySel - 8).toFixed(1));
    }
    dot.setAttribute("x", (xSel - 4.5).toFixed(1));
    dot.setAttribute("y", (ySel - 4.5).toFixed(1));
    if (pillBg) {
      pillBg.setAttribute("x", px.toFixed(1));
      pillBg.setAttribute("y", py.toFixed(1));
    }
    if (pillTxt) {
      pillTxt.setAttribute("x", (px + pillW / 2).toFixed(1));
      pillTxt.setAttribute("y", (py + 11).toFixed(1));
      pillTxt.textContent = `${fmtSigned(selectedHomeLine, 1)} · ${selCov.toFixed(1)}%`;
    }
    if (readout) readout.textContent = `At ${fmtSigned(selectedHomeLine, 1)}: ${selCov.toFixed(1)}%`;
    svg.setAttribute("aria-valuenow", String(selectedHomeLine));
    return true;
  }

  function bindInteractiveCdf() {
    const svg = document.getElementById("ql-cdf-svg");
    if (!svg || svg._qlBound) return;
    svg._qlBound = true;

    const clientXToSpreadLine = (clientX, clientY) => {
      const minL = Number(svg.getAttribute("data-min-l"));
      const maxL = Number(svg.getAttribute("data-max-l"));
      const padL = Number(svg.getAttribute("data-pad-l"));
      const padR = Number(svg.getAttribute("data-pad-r"));
      const W = Number(svg.getAttribute("data-w"));

      let svgX = null;
      try {
        const ctm = svg.getScreenCTM();
        if (ctm && typeof svg.createSVGPoint === "function") {
          const pt = svg.createSVGPoint();
          pt.x = clientX;
          pt.y = clientY || 0;
          svgX = pt.matrixTransform(ctm.inverse()).x;
        }
      } catch (_) {}
      if (!Number.isFinite(svgX)) {
        const rect = svg.getBoundingClientRect();
        svgX = rect.width > 0 ? ((clientX - rect.left) / rect.width) * W : padL;
      }

      const frac = clamp((svgX - padL) / Math.max(1, W - padL - padR), 0, 1);
      const rawLine = minL + frac * (maxL - minL);
      return clamp(Math.round(rawLine * 2.0) / 2.0, minL, maxL);
    };

    const applyPointer = (e) => {
      const nextLine = clientXToSpreadLine(e.clientX, e.clientY);
      if (QLState.probSpreadLine !== nextLine) {
        QLState.probSpreadLine = nextLine;
        scheduleProbPatch();
      }
    };

    svg.addEventListener("pointerdown", (e) => {
      if (e.button !== undefined && e.button !== 0 && e.pointerType === "mouse") return;
      e.preventDefault();
      svg._qlDragging = true;
      svg.classList.add("is-dragging");
      try { svg.setPointerCapture(e.pointerId); } catch (_) {}
      applyPointer(e);
    });

    svg.addEventListener("pointermove", (e) => {
      if (!svg._qlDragging) return;
      e.preventDefault();
      applyPointer(e);
    });

    const endDrag = (e) => {
      if (!svg._qlDragging) return;
      svg._qlDragging = false;
      svg.classList.remove("is-dragging");
      try { if (e && e.pointerId !== undefined) svg.releasePointerCapture(e.pointerId); } catch (_) {}
    };

    svg.addEventListener("pointerup", endDrag);
    svg.addEventListener("pointercancel", endDrag);

    svg.addEventListener("dblclick", () => {
      const vg = Number(svg.getAttribute("data-vegas"));
      if (Number.isFinite(vg)) {
        QLState.probSpreadLine = vg;
        scheduleProbPatch();
      }
    });

    svg.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      e.preventDefault();
      const minL = Number(svg.getAttribute("data-min-l"));
      const maxL = Number(svg.getAttribute("data-max-l"));
      const cur = Number.isFinite(Number(QLState.probSpreadLine)) ? Number(QLState.probSpreadLine) : Number(svg.getAttribute("data-vegas") || 0);
      const step = (e.key === "ArrowRight") ? 0.5 : -0.5;
      QLState.probSpreadLine = clamp(Math.round((cur + step) * 2.0) / 2.0, minL, maxL);
      scheduleProbPatch();
    });
  }

  function buildCalibrationSvg(cal) {
    const W = 440, H = 165, padL = 42, padR = 16, padT = 14, padB = 26;
    const xOf = (p) => padL + clamp((p - 45) / 35, 0, 1) * (W - padL - padR);
    const yOf = (p) => padT + (1.0 - clamp((p - 30) / 55, 0, 1)) * (H - padT - padB);
    const activePts = cal.rows.filter(r => r.n >= 3);
    const poly = activePts.map(r => `${xOf(r.predPct).toFixed(1)},${yOf(r.obsPct).toFixed(1)}`).join(" ");
    const dots = activePts.map(r => {
      const cx = xOf(r.predPct), cy = yOf(r.obsPct);
      const col = Math.abs(r.gapPp) <= 4 ? "#52c47a" : (r.gapPp < 0 ? "#d97373" : "#5fb8c4");
      return `<rect x="${(cx - 4).toFixed(1)}" y="${(cy - 4).toFixed(1)}" width="8" height="8" fill="${col}" stroke="#000" stroke-width="1"><title>${r.label}: Pred ${r.predPct}% vs Obs ${r.obsPct}% (n=${r.n})</title></rect>`;
    }).join("");

    return `
      <svg viewBox="0 0 ${W} ${H}" width="100%" height="165" style="display:block;">
        <line x1="${xOf(45).toFixed(1)}" y1="${yOf(45).toFixed(1)}" x2="${xOf(80).toFixed(1)}" y2="${yOf(80).toFixed(1)}" stroke="#666" stroke-width="1.2" stroke-dasharray="4 3" />
        ${[40, 50, 60, 70, 80].map(v => `
          <line x1="${padL}" y1="${yOf(v).toFixed(1)}" x2="${W - padR}" y2="${yOf(v).toFixed(1)}" stroke="#202020" stroke-width="1" />
          <text x="${padL - 5}" y="${(yOf(v) + 3).toFixed(1)}" fill="#949494" font-size="8.5" font-family="Consolas, monospace" text-anchor="end">${v}%</text>
        `).join("")}
        ${[50, 60, 70, 80].map(v => `<text x="${xOf(v).toFixed(1)}" y="${H - 7}" fill="#949494" font-size="8.5" font-family="Consolas, monospace" text-anchor="middle">${v}%</text>`).join("")}
        ${activePts.length >= 2 ? `<polyline points="${poly}" fill="none" stroke="#5fb8c4" stroke-width="2" />` : ""}
        ${dots}
      </svg>
    `;
  }

  // =========================================================================
  // 6B. CANONICAL CONTRACT UI BUILDERS (SHARED ACROSS ALL 3 TABS)
  // =========================================================================
  function captureScreenSnapshot(screenKey, gameId, canonSp, canonTot, canonMl) {
    if (!gameId || !canonSp || !canonTot || !canonMl) return;
    QLState.lastScreenMetrics[screenKey][gameId] = {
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
  }

  function renderCanonicalContractCard(canon, opts = {}) {
    if (!canon) return "";
    const p = canon.probabilities;
    const u = canon.uncertainty;
    const sim = canon.sim;
    const integ = canon.integrity;
    const compact = Boolean(opts.compact);
    const histStr = (p.historicalObserved !== null && p.historicalObserved !== undefined) ? fmtPct(p.historicalObserved, 1) : "See Cal Audit";
    const scenStr = (p.scenarioAdjusted !== null && p.scenarioAdjusted !== undefined) ? fmtPct(p.scenarioAdjusted, 2) : "Official (N/A)";
    const otDisclosure = sim.otRecentered
      ? `OT-Inclusive (${sim.otRuleRegime || "RULE_BASED"} · OT ${sim.otRatePct}%, 2OT+ ${sim.multiOtRatePct || 0}%, cond +${sim.condOtAddedPts || 0} pts, total resid ${fmtSigned(sim.totalResidualVsFairPts !== undefined ? sim.totalResidualVsFairPts : sim.otMeanLiftPts, 2)} pts · ${sim.otValidationStatus || "UNVALIDATED_EMPIRICALLY"})`
      : `Reg-Engine -> OT Settlement (${sim.otRuleRegime || "5MIN_BOTH_TEAMS"} · OT ${sim.otRatePct}%, 2OT+ ${sim.multiOtRatePct || 0}%, cond +${sim.condOtAddedPts || 0} pts, lift ${fmtSigned(sim.otMeanLiftPts, 2)} pts · ${sim.otValidationStatus || "UNVALIDATED_EMPIRICALLY"})`;

    return `
      <div class="ql-canon-bar">
        <div class="ql-canon-meta">
          <span class="badge b-cyan">AUTHORITY: ${esc(canon.authorityEngine)}</span>
          <span class="mono" style="font-size:10px; color:var(--text-2);">${esc(canon.authorityFile)} · ${esc(canon.modelVersion)}</span>
          <span class="badge ${canon.parityAudit.status === "VERIFIED_1_TO_1" ? "b-smash" : "b-gold"}">${esc(canon.parityAudit.status)}</span>
          <span class="badge ${integ.allPass ? "b-smash" : "b-pass"} has-tip" data-tip-key="ql_tip_canon_integ" data-tip-tap="1">INTEGRITY ${integ.passed}/${integ.total} <span class="tip-hint">ⓘ</span></span>
        </div>
        <div class="mono" style="font-size:10px; color:var(--text-3);">
          Adaptive MC: N=${sim.nDraws.toLocaleString()} (${sim.converged ? "CONVERGED" : "MAX_N"} · ${esc(sim.stopReason)} · max SE &plusmn;${sim.maxSePct}%) · ${esc(otDisclosure)}
        </div>
        ${canon.parityAudit.notes.length ? `<div class="ql-parity-note">${canon.parityAudit.notes.map(n => esc(n)).join(" | ")}</div>` : ""}
      </div>

      <div class="ql-grid-2" style="margin-bottom:8px;">
        <div class="ql-panel">
          <div class="ql-panel-head has-tip" data-tip-key="ql_tip_canon_probs" data-tip-tap="1">
            <span>7 SEPARATED PROBABILITY TYPES (${esc(canon.sideLabel)}) <span class="tip-hint">ⓘ</span></span>
            <span class="mono" style="font-size:9.5px; color:var(--cyan);">${esc(canon.calculationMethod)}</span>
          </div>
          <div class="ql-prob7-grid">
            <div class="ql-prob7-cell"><span>1. Raw Model (Uncond / Cond)</span><strong>${fmtPct(p.rawModel, 2)} / ${fmtPct(p.rawModelCond, 2)}</strong></div>
            <div class="ql-prob7-cell is-primary"><span>2. Calibrated (Uncond / Cond)</span><strong>${fmtPct(p.calibratedModel, 2)} / ${fmtPct(p.calibratedModelCond, 2)}</strong></div>
            <div class="ql-prob7-cell"><span>3. Monte Carlo (Uncond / Cond)</span><strong>${fmtPct(p.monteCarlo, 2)} / ${fmtPct(p.monteCarloCond, 2)}</strong></div>
            <div class="ql-prob7-cell"><span>4. Market Implied (${canon.marketPrice.hasSelectedPrice ? fmtOdds(canon.marketPrice.selectedOdds) : "UNAVAIL"})</span><strong>${p.marketImplied !== null ? fmtPct(p.marketImplied, 2) : "Unavailable"}</strong></div>
            <div class="ql-prob7-cell"><span>5. No-Vig (${canon.marketPrice.hasTwoWayObserved ? "Observed 2-Way" : (canon.marketPrice.hasSelectedPrice ? "Est. 4.5% Hold" : "Unavail.")})</span><strong>${p.noVigMarket !== null ? fmtPct(p.noVigMarket, 2) : "Unavailable"}</strong></div>
            <div class="ql-prob7-cell"><span>6. Scenario-Adjusted</span><strong>${esc(scenStr)}</strong></div>
            <div class="ql-prob7-cell"><span>7. Historical Observed</span><strong>${esc(histStr)}</strong></div>
            <div class="ql-prob7-cell"><span>Push / Loss Mass</span><strong>${fmtPct(p.push, 2)} / ${fmtPct(p.loss, 2)}</strong></div>
          </div>
        </div>

        <div class="ql-panel">
          <div class="ql-panel-head has-tip" data-tip-key="ql_tip_canon_uncert" data-tip-tap="1">
            <span>5 SEPARATED UNCERTAINTY COMPONENTS <span class="tip-hint">ⓘ</span></span>
            <span class="mono" style="font-size:10px; color:var(--gold);">Combined Forecast SE &plusmn;${fmtPct(u.combinedSe, 2)}</span>
          </div>
          <div class="ql-uncert-grid">
            <div class="ql-uncert-pill"><span>1. Monte Carlo SE (Numerical Only)</span><strong>&plusmn;${fmtPct(u.monteCarloSe, 2)}</strong></div>
            <div class="ql-uncert-pill"><span>2. Model Parameter SE</span><strong>&plusmn;${fmtPct(u.modelParameterSe, 2)}</strong></div>
            <div class="ql-uncert-pill"><span>3. Calibration SE</span><strong>&plusmn;${fmtPct(u.calibrationSe, 2)}</strong></div>
            <div class="ql-uncert-pill"><span>4. Historical Sampling SE</span><strong>&plusmn;${fmtPct(u.historicalSamplingSe, 2)}</strong></div>
            <div class="ql-uncert-pill"><span>5. Data-Quality SE</span><strong style="color:${u.dataQualitySe > 0 ? "var(--gold)" : "var(--emerald)"};">&plusmn;${fmtPct(u.dataQualitySe, 2)}</strong></div>
            <div class="ql-uncert-pill is-total"><span>Total Forecast Uncertainty (RSS)</span><strong>&plusmn;${fmtPct(u.combinedSe, 2)}</strong></div>
          </div>
          <div class="mono" style="font-size:9.5px; color:var(--text-3); margin-top:6px;">${esc(u.reliabilityNote)}</div>
          ${!compact ? `
            <div class="ql-integ-list">
              ${integ.checks.map(ch => `<span class="ql-integ-chip ${ch.pass ? "is-pass" : "is-fail"}" title="${esc(ch.detail)}">${ch.pass ? "PASS" : "FAIL"}: ${esc(ch.id)}</span>`).join("")}
            </div>
          ` : ""}
        </div>
      </div>
    `;
  }

  function renderReconciliationTableHTML(recon) {
    if (!recon || !Array.isArray(recon.rows)) return "";
    const fmtVal = (v, isEv) => (v === null || v === undefined) ? "Unavail." : (isEv ? `${fmtSigned(v, 2)}%` : `${(Number(v) * 100.0).toFixed(2)}%`);
    const fmtDiff = (d, isEv) => isEv ? `${Number(d).toFixed(3)}%` : `${(Number(d) * 100.0).toFixed(3)} pp`;
    return `
      <div class="ql-panel" style="margin-top:8px;">
        <div class="ql-panel-head has-tip" data-tip-key="ql_tip_recon" data-tip-tap="1">
          <span>CROSS-MODULE MATHEMATICAL RECONCILIATION DIAGNOSTIC (${esc(recon.authorityEngine)} · ${esc(recon.modelVersion)}) <span class="tip-hint">ⓘ</span></span>
          <span class="badge ${recon.allReconciled ? "b-smash" : "b-pass"}">${recon.allReconciled ? "ALL 9 METRICS RECONCILED (<= 0.05pp)" : `${recon.warningCount} DISCREPANCY WARNING(S)`}</span>
        </div>
        <div class="table-box ql-table-scroll">
          <table class="pf-table">
            <thead>
              <tr>
                <th>Metric</th>
                <th>Canonical Expected</th>
                <th>Prob Explorer</th>
                <th>Scenario Lab (Base)</th>
                <th>Decision Inspector</th>
                <th>Max Diff</th>
                <th>Source Calculation</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              ${recon.rows.map(r => `
                <tr>
                  <td><strong>${esc(r.metric)}</strong></td>
                  <td class="mono" style="color:var(--cyan); font-weight:700;">${fmtVal(r.expected, r.isEv)}</td>
                  <td class="mono">${fmtVal(r.byScreen.prob_explorer.displayed, r.isEv)}</td>
                  <td class="mono">${fmtVal(r.byScreen.scenario_lab.displayed, r.isEv)}</td>
                  <td class="mono">${fmtVal(r.byScreen.decision_inspector.displayed, r.isEv)}</td>
                  <td class="mono" style="color:${r.status === "RECONCILED" ? "var(--emerald)" : "var(--red)"};">${fmtDiff(r.maxDiff, r.isEv)}</td>
                  <td class="mono" style="font-size:9.5px; color:var(--text-3);">${esc(r.sourceCalculation)}</td>
                  <td><span class="badge ${r.status === "RECONCILED" ? "b-smash" : "b-pass"}">${r.status === "RECONCILED" ? "RECONCILED" : "WARNING"}</span></td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
  }

  // =========================================================================
  // 7. VIEW A: PROBABILITY DISTRIBUTION EXPLORER (DOM-PRESERVING SLIDERS!)
  // =========================================================================
  function getPoolForView(source, sportFilter, searchQuery = "") {
    const q = String(searchQuery || "").trim().toLowerCase();
    const raw = (source === "LEDGER") ? buildUnifiedLedgerReceipts() : buildUnifiedActiveGames();
    return raw.filter(x => {
      if (sportFilter !== "ALL" && x.sport !== sportFilter) return false;
      if (q && !`${x.matchup} ${x.homeFullName} ${x.awayFullName} ${x.gameId} ${x.dateLabel || ""}`.toLowerCase().includes(q)) return false;
      return true;
    });
  }

  function getSelectablePoolForExplorer() {
    return getPoolForView(QLState.probSource, QLState.sportFilter, QLState.probSearch);
  }

  function getSelectablePoolForScenario() {
    return getPoolForView(QLState.scSource, QLState.scSport, QLState.scSearch);
  }

  function calcEmpiricalPctile(arr, val) {
    if (!arr || !arr.length || !Number.isFinite(Number(val))) return null;
    let le = 0;
    for (let i = 0; i < arr.length; i++) if (arr[i] <= val) le++;
    return Math.round((le / arr.length) * 100);
  }

  function resolveProbSpreadSide(g) {
    const C = getCanonical();
    const auth = (C && g) ? C.resolveAuthoritativeSportOutput(g) : null;
    const fsp = auth ? auth.fairHomeSpread : Number(g ? g.fairHomeSpread : 0);
    const vsp = auth ? auth.vegasHomeSpread : Number(g ? g.vegasHomeSpread : 0);
    const modelSide = (vsp - fsp) >= 0 ? "HOME" : "AWAY";
    if (QLState.probSpreadSide === "HOME" || QLState.probSpreadSide === "AWAY") return QLState.probSpreadSide;
    return modelSide;
  }

  function getProbMarketOddsState(g, marketType) {
    const ovKey = `${g.key}:${marketType}`;
    const userOvr = QLState.userOddsOverrides[ovKey];
    const hasUserOvr = (userOvr !== undefined && userOvr !== null && Number.isFinite(Number(userOvr)) && Math.abs(Number(userOvr)) >= 100);
    const C = getCanonical();
    let livePx = null;
    if (C && typeof C.resolveActualMarketOdds === "function") {
      const sideFlag = (marketType === "total") ? (QLState.probTotalDir === "U") : (resolveProbSpreadSide(g) === "HOME");
      const info = C.resolveActualMarketOdds(g, marketType, sideFlag, {});
      livePx = info.liveSelectedOdds;
    }
    return {
      odds: hasUserOvr ? Number(userOvr) : livePx,
      liveOdds: livePx,
      isHypothetical: hasUserOvr
    };
  }

  function buildProbSpreadStatsHTML(sim, selSpread, spOddsState, g = null) {
    const spRes = sim.evalHomeSpread(selSpread);
    const C = getCanonical();
    const spOdds = (spOddsState && typeof spOddsState === "object") ? spOddsState.odds : spOddsState;
    const isHypo = Boolean(spOddsState && typeof spOddsState === "object" && spOddsState.isHypothetical);
    const activeSide = resolveProbSpreadSide(g);
    const isHome = (activeSide === "HOME");
    if (C && g) {
      const rec = C.buildCanonicalProbability(g, "spread", {
        sim,
        selectedLine: selSpread,
        selectedOdds: spOdds,
        isHypotheticalOdds: isHypo,
        forceSide: activeSide,
        isScenario: false
      });
      const p = rec.probabilities;
      const ev = rec.ev;
      const mp = rec.marketPrice;
      const mcSideCov = isHome ? spRes.coverPct : spRes.lossPct;
      const mcSideFail = isHome ? spRes.lossPct : spRes.coverPct;
      const pxTag = mp.hasSelectedPrice ? `${fmtOdds(mp.selectedOdds)}${mp.isHypotheticalOdds ? " HYPOTH." : ""}` : "UNAVAILABLE";
      return `
        <div class="ql-srow"><span>Selected Side (${esc(rec.sideLabel)}) MC Win / Push / Loss</span><strong>${mcSideCov}% / ${spRes.pushPct}% / ${mcSideFail}% (&plusmn;${(1.96 * spRes.simSePct).toFixed(2)}%)</strong></div>
        <div class="ql-srow"><span>Calibrated vs Raw (Uncond / Cond)</span><strong style="color:var(--cyan);">${fmtPct(p.calibratedModel, 2)} (${fmtPct(p.calibratedModelCond, 2)} c.) · ${fmtPct(p.rawModel, 2)} Raw</strong></div>
        <div class="ql-srow"><span>Market Implied / No-Vig (${esc(pxTag)})</span><strong>${p.marketImplied !== null ? `${fmtPct(p.marketImplied, 2)} Imp · ${fmtPct(p.noVigMarket, 2)} No-Vig (BE ${ev.breakEvenPct}%)` : `Price Unavailable (${esc(mp.missingPriceReason || "MISSING")})`}</strong></div>
        <div class="ql-srow"><span>Cond. Edge vs No-Vig (Cal / MC)</span><strong style="color:${rec.edgeVsNoVigPp === null ? "var(--text-3)" : (rec.edgeVsNoVigPp >= 0 ? "var(--emerald)" : "var(--red)")};">${rec.edgeVsNoVigPp !== null ? `${fmtSigned(rec.edgeVsNoVigPp, 2)} pp Cal · ${fmtSigned(rec.mcEdgeVsNoVigPp, 2)} pp MC` : "Unavailable (No Live Price)"}</strong></div>
        <div class="ql-srow"><span>Push-Aware EV% · Quarter-Kelly · Verdict</span><strong style="color:${!ev.available ? "var(--gold)" : (ev.evPct >= 0 ? "var(--emerald)" : "var(--red)")};">${ev.available ? `${fmtSigned(ev.evPct, 2)}% EV · ${ev.quarterKellyPct}% f*` : "EV Suppressed"} · ${rec.decision.verdict}</strong></div>
      `;
    }
    const spEv = calcEvWithPush(spRes.coverProb, spRes.pushProb, spOdds);
    const spNoVig = noVigPair(spOdds, -110);
    const spEdgePp = Number(((spRes.coverProb - spNoVig.probA) * 100.0).toFixed(1));
    return `
      <div class="ql-srow"><span>Model Cover / Push / Loss</span><strong>${spRes.coverPct}% / ${spRes.pushPct}% / ${spRes.lossPct}%</strong></div>
      <div class="ql-srow"><span>Market No-Vig Implied (${fmtOdds(spOdds)})</span><strong>${(spNoVig.probA * 100).toFixed(1)}% (BE ${spEv.breakEvenPct}%)</strong></div>
      <div class="ql-srow"><span>Estimated Probability Edge</span><strong style="color:${spEdgePp >= 0 ? "var(--emerald)" : "var(--red)"};">${fmtSigned(spEdgePp, 1)} pp</strong></div>
      <div class="ql-srow"><span>Actual-Price EV% · Quarter-Kelly</span><strong style="color:${spEv.evPct >= 0 ? "var(--emerald)" : "var(--red)"};">${fmtSigned(spEv.evPct, 2)}% EV · ${spEv.quarterKellyPct}% f*</strong></div>
    `;
  }

  function buildProbTotalStatsHTML(sim, selTot, totOddsState, isUnder, g = null) {
    const totRes = sim.evalTotal(selTot);
    const C = getCanonical();
    const totOdds = (totOddsState && typeof totOddsState === "object") ? totOddsState.odds : totOddsState;
    const isHypo = Boolean(totOddsState && typeof totOddsState === "object" && totOddsState.isHypothetical);
    if (C && g) {
      const rec = C.buildCanonicalProbability(g, "total", {
        sim,
        selectedLine: selTot,
        selectedOdds: totOdds,
        isHypotheticalOdds: isHypo,
        totalDir: isUnder ? "U" : "O",
        isScenario: false
      });
      const p = rec.probabilities;
      const ev = rec.ev;
      const mp = rec.marketPrice;
      const pxTag = mp.hasSelectedPrice ? `${fmtOdds(mp.selectedOdds)}${mp.isHypotheticalOdds ? " HYPOTH." : ""}` : "UNAVAILABLE";
      return `
        <div class="ql-srow"><span>Joint MC Over / Push / Under (95% CI)</span><strong>${totRes.overPct}% / ${totRes.pushPct}% / ${totRes.underPct}% (&plusmn;${(1.96 * totRes.simSePct).toFixed(2)}%)</strong></div>
        <div class="ql-srow"><span>Calibrated vs Raw (${isUnder ? "Under" : "Over"} Uncond / Cond)</span><strong style="color:var(--cyan);">${fmtPct(p.calibratedModel, 2)} (${fmtPct(p.calibratedModelCond, 2)} c.) · ${fmtPct(p.rawModel, 2)} Raw</strong></div>
        <div class="ql-srow"><span>Market Implied / No-Vig (${esc(pxTag)})</span><strong>${p.marketImplied !== null ? `${fmtPct(p.marketImplied, 2)} Imp · ${fmtPct(p.noVigMarket, 2)} No-Vig (BE ${ev.breakEvenPct}%)` : `Price Unavailable (${esc(mp.missingPriceReason || "MISSING")})`}</strong></div>
        <div class="ql-srow"><span>${isUnder ? "Under" : "Over"} Cond. Edge vs No-Vig (Cal / MC)</span><strong style="color:${rec.edgeVsNoVigPp === null ? "var(--text-3)" : (rec.edgeVsNoVigPp >= 0 ? "var(--emerald)" : "var(--red)")};">${rec.edgeVsNoVigPp !== null ? `${fmtSigned(rec.edgeVsNoVigPp, 2)} pp Cal · ${fmtSigned(rec.mcEdgeVsNoVigPp, 2)} pp MC` : "Unavailable (No Live Price)"}</strong></div>
        <div class="ql-srow"><span>Push-Aware EV% · Quarter-Kelly · Verdict</span><strong style="color:${!ev.available ? "var(--gold)" : (ev.evPct >= 0 ? "var(--emerald)" : "var(--red)")};">${ev.available ? `${fmtSigned(ev.evPct, 2)}% EV · ${ev.quarterKellyPct}% f*` : "EV Suppressed"} · ${rec.decision.verdict}</strong></div>
      `;
    }
    const totModelProb = isUnder ? totRes.underProb : totRes.overProb;
    const totEv = calcEvWithPush(totModelProb, totRes.pushProb, totOdds);
    const totNoVig = noVigPair(totOdds, -110);
    const totEdgePp = Number(((totModelProb - totNoVig.probA) * 100.0).toFixed(1));
    return `
      <div class="ql-srow"><span>Model Over / Push / Under</span><strong>${totRes.overPct}% / ${totRes.pushPct}% / ${totRes.underPct}%</strong></div>
      <div class="ql-srow"><span>Market No-Vig Implied (${fmtOdds(totOdds)})</span><strong>${(totNoVig.probA * 100).toFixed(1)}% (BE ${totEv.breakEvenPct}%)</strong></div>
      <div class="ql-srow"><span>${isUnder ? "Under" : "Over"} Edge vs No-Vig</span><strong style="color:${totEdgePp >= 0 ? "var(--emerald)" : "var(--red)"};">${fmtSigned(totEdgePp, 1)} pp</strong></div>
      <div class="ql-srow"><span>Actual-Price EV% · Quarter-Kelly</span><strong style="color:${totEv.evPct >= 0 ? "var(--emerald)" : "var(--red)"};">${fmtSigned(totEv.evPct, 2)}% EV · ${totEv.quarterKellyPct}% f*</strong></div>
    `;
  }

  function patchProbExplorerLive() {
    const g = QLState.probGameCache;
    const sim = QLState.probSimCache;
    if (!g || !sim) return;
    const selSpread = (QLState.probSpreadLine !== null && Number.isFinite(Number(QLState.probSpreadLine))) ? Number(QLState.probSpreadLine) : g.vegasHomeSpread;
    const selTot = (QLState.probTotalLine !== null && Number.isFinite(Number(QLState.probTotalLine))) ? Number(QLState.probTotalLine) : g.vegasTotal;
    const spOddsState = getProbMarketOddsState(g, "spread");
    const totOddsState = getProbMarketOddsState(g, "total");
    const isUnder = (QLState.probTotalDir === "U");
    const activeSide = resolveProbSpreadSide(g);
    const dispSideLine = (activeSide === "HOME") ? selSpread : -selSpread;
    const dispTeam = (activeSide === "HOME") ? g.homeTeam : g.awayTeam;

    const spValEl = document.getElementById("ql-prob-sp-val");
    const spRangeEl = document.getElementById("ql-prob-sp-range");
    const spStatsEl = document.getElementById("ql-prob-sp-stats");
    const totValEl = document.getElementById("ql-prob-tot-val");
    const totStatsEl = document.getElementById("ql-prob-tot-stats");
    const cdfEl = document.getElementById("ql-prob-cdf-well");

    if (spValEl) spValEl.textContent = `${dispTeam} ${fmtSigned(dispSideLine, 1)}`;
    if (spRangeEl && Number(spRangeEl.value) !== selSpread) spRangeEl.value = String(selSpread);
    if (spStatsEl) spStatsEl.innerHTML = buildProbSpreadStatsHTML(sim, selSpread, spOddsState, g);
    if (totValEl) totValEl.textContent = `${isUnder ? "Under" : "Over"} ${selTot.toFixed(1)}`;
    if (totStatsEl) totStatsEl.innerHTML = buildProbTotalStatsHTML(sim, selTot, totOddsState, isUnder, g);
    if (!updateCoverCdfInPlace(sim, g.vegasHomeSpread, selSpread) && cdfEl) {
      const actObj = parseActualFinalScore(g);
      cdfEl.innerHTML = buildCoverCdfSvg(sim, g.vegasHomeSpread, selSpread, g.homeTeam, actObj.hasFinal ? actObj.actualHomeSpread : null);
      bindInteractiveCdf();
    }
    const totWellEl = document.getElementById("ql-prob-tot-well");
    if (totWellEl) {
      const C = getCanonical();
      const auth = C ? C.resolveAuthoritativeSportOutput(g) : null;
      const effFairTot = auth ? auth.fairTotal : g.fairTotal;
      const actObj = parseActualFinalScore(g);
      totWellEl.innerHTML = buildCombinedTotalVizHTML(sim, g, effFairTot, selTot, selSpread, actObj);
      bindTotalHeatmapTooltip();
    }
  }

  function renderProbExplorer() {
    registerStaticQuantTips();
    const host = document.getElementById("ql-prob-root");
    if (!host) return;
    let pool = getSelectablePoolForExplorer();
    if (pool.length === 0 && QLState.probSource === "ACTIVE" && !QLState.probSearch) {
      const fallbackLedger = getPoolForView("LEDGER", QLState.sportFilter, "");
      if (fallbackLedger.length > 0) {
        QLState.probSource = "LEDGER";
        pool = fallbackLedger;
      }
    }
    const isLedger = (QLState.probSource === "LEDGER");
    const receipts = buildUnifiedLedgerReceipts();
    let g = pool.find(x => x.key === QLState.selectedGameKey) || pool[0] || null;
    if (g && QLState.selectedGameKey !== g.key) {
      QLState.selectedGameKey = g.key;
      QLState.probSpreadLine = g.vegasHomeSpread;
      QLState.probTotalLine = g.vegasTotal;
      QLState.probTotalDir = (g.fairTotal < g.vegasTotal) ? "U" : "O";
    }

    const spChips = ["ALL", "NFL", "NCAA", "NCAAB"].map(s =>
      `<button type="button" class="chip ${QLState.sportFilter === s ? "active" : ""}" onclick="window.DixPixQuantLab.setProbSport('${s}')">${s === "NCAA" ? "NCAAF" : s}</button>`
    ).join("");

    const cal = computeLiveCalibration(receipts, QLState.calSport, QLState.calMarket, QLState.calCohort, QLState.calVersion);

    if (!g) {
      host.innerHTML = `
        <div class="ql-win">
          <div class="ql-titlebar"><span>PROBABILITY DISTRIBUTION EXPLORER</span></div>
          <div class="ql-body">
            <div class="ql-toolbar">
              <div class="chip-group">
                <button type="button" class="chip ${!isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setProbSource('ACTIVE')">Active Slate</button>
                <button type="button" class="chip ${isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setProbSource('LEDGER')">Immutable Ledger</button>
              </div>
              <div class="chip-group">${spChips}</div>
              <input type="text" class="search-input" placeholder="Search team / ID..." value="${esc(QLState.probSearch)}" oninput="window.DixPixQuantLab.setProbSearch(this.value)" />
            </div>
            <div class="empty-state">No games match this filter. Try switching between Active Slate and Immutable Ledger.</div>
          </div>
        </div>`;
      return;
    }

    const C = getCanonical();
    const resolvedAuth = C ? C.resolveAuthoritativeSportOutput(g) : null;
    const effFairSpread = resolvedAuth ? resolvedAuth.fairHomeSpread : g.fairHomeSpread;
    const effFairTotal = resolvedAuth ? resolvedAuth.fairTotal : g.fairTotal;
    const selSpread = (QLState.probSpreadLine !== null && Number.isFinite(Number(QLState.probSpreadLine))) ? Number(QLState.probSpreadLine) : g.vegasHomeSpread;
    const selTot = (QLState.probTotalLine !== null && Number.isFinite(Number(QLState.probTotalLine))) ? Number(QLState.probTotalLine) : g.vegasTotal;
    const spOddsState = getProbMarketOddsState(g, "spread");
    const totOddsState = getProbMarketOddsState(g, "total");
    const activeSpSide = resolveProbSpreadSide(g);
    const dispSpLine = (activeSpSide === "HOME") ? selSpread : -selSpread;
    const dispSpTeam = (activeSpSide === "HOME") ? g.homeTeam : g.awayTeam;
    const isUnder = (QLState.probTotalDir === "U");

    const canonSp = C ? C.buildCanonicalProbability(g, "spread", { isScenario: false }) : null;
    const sim = canonSp ? canonSp.sim : simulateJointGame({
      seedId: g.gameId,
      sport: g.sport,
      fairHomeSpread: effFairSpread,
      fairTotal: effFairTotal,
      refHomeSpread: g.vegasHomeSpread,
      refTotal: g.vegasTotal
    });
    const canonTot = C ? C.buildCanonicalProbability(g, "total", { isScenario: false, sim }) : null;
    const canonMl = C ? C.buildCanonicalProbability(g, "moneyline", { isScenario: false, sim }) : null;
    if (canonSp && canonTot && canonMl) {
      captureScreenSnapshot("prob_explorer", g.gameId, canonSp, canonTot, canonMl);
    }
    QLState.probGameCache = g;
    QLState.probSimCache = sim;

    const actual = parseActualFinalScore(g);
    const actMarginPctile = actual.hasFinal ? calcEmpiricalPctile(sim.margins, actual.actualMargin) : null;
    const actTotalPctile = actual.hasFinal ? calcEmpiricalPctile(sim.totals, actual.actualTotal) : null;
    const inMarginEnv = actual.hasFinal && actual.actualMargin >= sim.marginP10 && actual.actualMargin <= sim.marginP90;
    const inTotalEnv = actual.hasFinal && actual.actualTotal >= sim.totalP10 && actual.actualTotal <= sim.totalP90;
    const spGrade = (g.spreadRecord && g.spreadRecord.result_tip) ? String(g.spreadRecord.result_tip).toUpperCase() : null;
    const totGrade = (g.totalRecord && g.totalRecord.result_tip) ? String(g.totalRecord.result_tip).toUpperCase() : null;

    const actualAuditBannerHTML = actual.hasFinal ? `
      <div class="ql-actual-strip">
        <div class="ql-actual-metrics">
          <span class="badge b-gold">FINAL RECEIPT AUDIT</span>
          <span class="ql-actual-pill">Final: <strong>${esc(actual.scoreText)}</strong></span>
          <span class="ql-actual-pill">Margin: <strong>${fmtSigned(actual.actualMargin, 0)}</strong> (${actMarginPctile}th %ile · <span style="color:${inMarginEnv ? "var(--emerald)" : "var(--gold)"};">${inMarginEnv ? "IN P10-P90" : "TAIL"}</span>)</span>
          <span class="ql-actual-pill">Total: <strong>${actual.actualTotal}</strong> (${actTotalPctile}th %ile · <span style="color:${inTotalEnv ? "var(--emerald)" : "var(--gold)"};">${inTotalEnv ? "IN P10-P90" : "TAIL"}</span>)</span>
          ${spGrade ? `<span class="badge ${spGrade === "HIT" ? "b-smash" : (spGrade === "BLUE_BALLS" ? "b-blue" : "b-pass")}">SP: ${esc(spGrade)}</span>` : ""}
          ${totGrade ? `<span class="badge ${totGrade === "HIT" ? "b-smash" : (totGrade === "BLUE_BALLS" ? "b-blue" : "b-pass")}">TOT: ${esc(totGrade)}</span>` : ""}
        </div>
        <button type="button" class="chip active-gold" style="padding:2px 9px; font-size:10.5px;" onclick="window.DixPixQuantLab.openGameIn('scenario_lab', '${esc(g.key)}', 'spread', '${g.source}', true)">Snap to Final in Scenario Lab &rarr;</button>
      </div>
    ` : "";

    const optsHTML = pool.slice(0, 150).map(x =>
      `<option value="${esc(x.key)}" ${x.key === g.key ? "selected" : ""}>[${x.sport}] ${esc(x.matchup)} (${x.source === "ACTIVE" ? (x.kickoffShort || "Active") : `${x.dateLabel || "Archived"} · ${x.status || "FINAL"}`})</option>`
    ).join("");

    host.innerHTML = `
      <div class="ql-win">
        <div class="ql-titlebar">
          <span>PROBABILITY DISTRIBUTION EXPLORER // ${esc(canonSp ? canonSp.authorityEngine : g.sport)} ADAPTIVE JOINT MODEL (N=${sim.nDraws.toLocaleString()})</span>
          <div class="chip-group">
            <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixQuantLab.openGameIn('scenario_lab', '${esc(g.key)}', 'spread', '${g.source}', ${actual.hasFinal ? "true" : "false"})">${actual.hasFinal ? "Snap Final in Scenario Lab" : "Open in Scenario Lab"} &rarr;</button>
            <button type="button" class="chip active-gold" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixQuantLab.openGameIn('decision_inspector', '${esc(g.key)}', 'spread', '${g.source}')">Decision Inspector &rarr;</button>
          </div>
        </div>
        <div class="ql-body">
          <div class="ql-toolbar">
            <div class="chip-group">
              <button type="button" class="chip ${!isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setProbSource('ACTIVE')">Active Slate</button>
              <button type="button" class="chip ${isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setProbSource('LEDGER')">Immutable Ledger</button>
            </div>
            <div class="chip-group">${spChips}</div>
            <input type="text" class="search-input" placeholder="Search team..." value="${esc(QLState.probSearch)}" oninput="window.DixPixQuantLab.setProbSearch(this.value)" />
            <select class="search-select ql-game-select" onchange="window.DixPixQuantLab.selectProbGame(this.value)">${optsHTML}</select>
            <span class="badge b-cyan">${g.source === "ACTIVE" ? "LIVE SLATE" : "LOCKED RECEIPT"} · ${esc(g.engineVersion || g.sport)}</span>
          </div>
          ${actualAuditBannerHTML}

          ${canonSp ? renderCanonicalContractCard(canonSp) : ""}

          <div class="ql-kpi-strip">
            <div class="ql-kpi has-tip" data-tip-key="ql_tip_pe_score" data-tip-tap="1"><div class="ql-kpi-k">EXPECTED SCORE <span class="tip-hint">ⓘ</span></div><div class="ql-kpi-v">${esc(g.awayTeam)} ${sim.meanAway} &ndash; ${esc(g.homeTeam)} ${sim.meanHome}</div><div class="ql-kpi-sub">E[H]+E[A]=${sim.meanTotal} (P10–P90: ${sim.totalP10}–${sim.totalP90})</div></div>
            <div class="ql-kpi has-tip" data-tip-key="ql_tip_pe_win" data-tip-tap="1"><div class="ql-kpi-k">COHERENT WIN % (ENGINE / MC) <span class="tip-hint">ⓘ</span></div><div class="ql-kpi-v" style="color:var(--emerald);">${esc(g.homeTeam)} ${canonMl ? ((canonMl.pickHome ? canonMl.probabilities.calibratedModel : (1.0 - canonMl.probabilities.calibratedModel - canonMl.probabilities.push)) * 100).toFixed(1) : sim.homeWinPct}% / MC ${sim.homeWinPct}%</div><div class="ql-kpi-sub">${sim.tiePct > 0 ? `Tie ${sim.tiePct}% · ` : ""}MC SE &plusmn;${sim.simSePct}% (N=${sim.nDraws.toLocaleString()})</div></div>
            <div class="ql-kpi has-tip" data-tip-key="ql_tip_pe_margin" data-tip-tap="1"><div class="ql-kpi-k">MARGIN RANGE (HOME) <span class="tip-hint">ⓘ</span></div><div class="ql-kpi-v" style="color:var(--cyan);">Med ${fmtSigned(sim.marginP50, 0)} (IQR ${fmtSigned(sim.marginP25, 0)}..${fmtSigned(sim.marginP75, 0)})</div><div class="ql-kpi-sub">&sigma;_margin ${sim.sigmaMargin} pts · P10..P90 ${fmtSigned(sim.marginP10, 0)}..${fmtSigned(sim.marginP90, 0)}</div></div>
            <div class="ql-kpi has-tip" data-tip-key="ql_tip_pe_fair" data-tip-tap="1"><div class="ql-kpi-k">AUTHORITATIVE FAIR vs VEGAS <span class="tip-hint">ⓘ</span></div><div class="ql-kpi-v">${esc(g.homeTeam)} ${fmtSigned(effFairSpread, 1)} vs ${fmtSigned(g.vegasHomeSpread, 1)}</div><div class="ql-kpi-sub">Total ${effFairTotal.toFixed(1)} vs O/U ${g.vegasTotal.toFixed(1)}</div></div>
          </div>

          <div class="ql-grid-2">
            <div class="ql-panel">
              <div class="ql-panel-head has-tip" data-tip-key="ql_tip_pe_sp_exp" data-tip-tap="1">
                <span>SPREAD PROBABILITY EXPLORER (${esc(dispSpTeam)} ${activeSpSide}) <span class="tip-hint">ⓘ</span></span>
                <div class="chip-group">
                  <button type="button" class="chip ${activeSpSide === "HOME" ? "active" : ""}" style="padding:1px 6px; font-size:10px;" onclick="window.DixPixQuantLab.setProbSpreadSide('HOME')">${esc(g.homeTeam)} (H)</button>
                  <button type="button" class="chip ${activeSpSide === "AWAY" ? "active" : ""}" style="padding:1px 6px; font-size:10px;" onclick="window.DixPixQuantLab.setProbSpreadSide('AWAY')">${esc(g.awayTeam)} (A)</button>
                  ${spOddsState.isHypothetical ? `<button type="button" class="chip active-gold" style="padding:1px 6px; font-size:9.5px;" onclick="window.DixPixQuantLab.restoreProbOdds('spread')">Restore Market</button>` : ""}
                </div>
              </div>
              <div class="ql-control-row">
                <label class="mono" style="font-size:11px;">Line: <strong id="ql-prob-sp-val">${esc(dispSpTeam)} ${fmtSigned(dispSpLine, 1)}</strong></label>
                <input type="range" id="ql-prob-sp-range" class="dv-range" min="${Math.round(g.vegasHomeSpread - 12)}" max="${Math.round(g.vegasHomeSpread + 12)}" step="0.5" value="${selSpread}" oninput="window.DixPixQuantLab.setProbSpread(this.value)" />
                <label class="mono" style="font-size:10.5px;">${spOddsState.isHypothetical ? "Hypoth." : "Odds"} <input type="number" id="ql-prob-sp-odds" class="ql-odds-in" placeholder="N/A" value="${spOddsState.odds !== null ? spOddsState.odds : ""}" step="5" oninput="window.DixPixQuantLab.setProbSpreadOdds(this.value)" /></label>
              </div>
              <div class="ql-stat-rows" id="ql-prob-sp-stats">
                ${buildProbSpreadStatsHTML(sim, selSpread, spOddsState, g)}
              </div>
            </div>

            <div class="ql-panel">
              <div class="ql-panel-head has-tip" data-tip-key="ql_tip_pe_tot_exp" data-tip-tap="1">
                <span>ALTERNATE TOTAL PROBABILITY EXPLORER <span class="tip-hint">ⓘ</span></span>
                <div class="chip-group">
                  <button type="button" class="chip ${!isUnder ? "active" : ""}" style="padding:1px 7px; font-size:10px;" onclick="window.DixPixQuantLab.setProbTotalDir('O')">Over</button>
                  <button type="button" class="chip ${isUnder ? "active" : ""}" style="padding:1px 7px; font-size:10px;" onclick="window.DixPixQuantLab.setProbTotalDir('U')">Under</button>
                  ${totOddsState.isHypothetical ? `<button type="button" class="chip active-gold" style="padding:1px 6px; font-size:9.5px;" onclick="window.DixPixQuantLab.restoreProbOdds('total')">Restore Market</button>` : ""}
                </div>
              </div>
              <div class="ql-control-row">
                <label class="mono" style="font-size:11px;"><strong id="ql-prob-tot-val">${isUnder ? "Under" : "Over"} ${selTot.toFixed(1)}</strong></label>
                <input type="range" class="dv-range" min="${Math.round(g.vegasTotal - 14)}" max="${Math.round(g.vegasTotal + 14)}" step="0.5" value="${selTot}" oninput="window.DixPixQuantLab.setProbTotal(this.value)" />
                <label class="mono" style="font-size:10.5px;">${totOddsState.isHypothetical ? "Hypoth." : "Odds"} <input type="number" id="ql-prob-tot-odds" class="ql-odds-in" placeholder="N/A" value="${totOddsState.odds !== null ? totOddsState.odds : ""}" step="5" oninput="window.DixPixQuantLab.setProbTotalOdds(this.value)" /></label>
              </div>
              <div class="ql-stat-rows" id="ql-prob-tot-stats">
                ${buildProbTotalStatsHTML(sim, selTot, totOddsState, isUnder, g)}
              </div>
            </div>
          </div>

          <div class="ql-grid-2">
            <div class="ql-chart-well">${buildHistogramSvg(sim.margins, g.vegasHomeSpread, effFairSpread, `SCORING MARGIN HISTOGRAM (${g.homeTeam} - ${g.awayTeam})`, `Green = ${g.homeTeam} Covers ${fmtSigned(g.vegasHomeSpread, 1)}`, true, actual.hasFinal ? actual.actualMargin : null)}</div>
            <div class="ql-chart-well" id="ql-prob-tot-well">${buildCombinedTotalVizHTML(sim, g, effFairTotal, selTot, selSpread, actual)}</div>
            <div class="ql-chart-well" id="ql-prob-cdf-well">${buildCoverCdfSvg(sim, g.vegasHomeSpread, selSpread, g.homeTeam, actual.hasFinal ? actual.actualHomeSpread : null)}</div>
            <div class="ql-chart-well">
              <div class="ql-chart-head"><span>TOP SIMULATED SCORELINE MATRIX</span><span style="color:var(--text-3);">${g.sport === "NCAAB" ? "2-pt Score Bands" : "Exact Scorelines"}</span></div>
              <div class="ql-score-matrix">
                ${sim.topScores.map(sc => `
                  <div class="ql-sc-cell">
                    <div class="mono" style="font-size:11.5px; font-weight:800; color:var(--text-1);">${esc(g.awayTeam)} ${sc.awayPts} &ndash; ${esc(g.homeTeam)} ${sc.homePts}</div>
                    <div class="mono" style="font-size:10px; color:var(--cyan);">${sc.probPct.toFixed(2)}%</div>
                  </div>
                `).join("")}
              </div>
              <div class="mono" style="font-size:9.5px; color:var(--text-3); margin-top:7px;">Note: Simulation SE (&plusmn;${sim.simSePct}%) measures Monte Carlo precision only — NOT model certainty.</div>
            </div>
          </div>
        </div>
      </div>

      <div class="ql-win">
        <div class="ql-titlebar has-tip" data-tip-key="ql_tip_pe_cal" data-tip-tap="1">
          <span>CALIBRATION &amp; PROVENANCE AUDIT (${cal.uniqueGamesInCohort} UNIQUE GAMES · ${cal.n} MARKET OBS) <span class="tip-hint">ⓘ</span></span>
          <span class="mono" style="font-size:10.5px; color:#d2dcf0;">Unique Games &ne; Market Obs · Calibration &ne; Profitability</span>
        </div>
        <div class="ql-body">
          <div class="ql-toolbar">
            <div class="chip-group">
              ${[
                ["STRICT_VERIFIED", "Strict Verified (Current Ver + Pre-Start)"],
                ["PRE_START_ALL", "Pre-Start All Versions"],
                ["ALL_MIXED", "All-Time Mixed [Unfiltered]"]
              ].map(([k, lbl]) => `<button type="button" class="chip ${QLState.calCohort === k ? "active-gold" : ""}" onclick="window.DixPixQuantLab.setCalFilter('cohort','${k}')">${lbl}</button>`).join("")}
            </div>
            <div class="chip-group">
              ${["ALL", "NFL", "NCAA", "NCAAB"].map(s => `<button type="button" class="chip ${QLState.calSport === s ? "active" : ""}" onclick="window.DixPixQuantLab.setCalFilter('sport','${s}')">${s === "NCAA" ? "NCAAF" : s}</button>`).join("")}
            </div>
            <div class="chip-group">
              ${["ALL", "SPREAD", "TOTAL", "ML"].map(m => `<button type="button" class="chip ${QLState.calMarket === m ? "active" : ""}" onclick="window.DixPixQuantLab.setCalFilter('market','${m}')">${m}</button>`).join("")}
            </div>
            <select class="search-select" onchange="window.DixPixQuantLab.setCalFilter('version', this.value)">
              <option value="ALL" ${QLState.calVersion === "ALL" ? "selected" : ""}>Model Version: ALL (${cal.availableVersions.length})</option>
              ${cal.availableVersions.map(v => `<option value="${esc(v)}" ${QLState.calVersion === v ? "selected" : ""}>${esc(v)} (${cal.versionCounts[v]} obs)</option>`).join("")}
            </select>
          </div>

          ${QLState.calCohort === "ALL_MIXED" ? `<div class="ql-parity-note">WARNING: Mixed-Model Unfiltered View combines legacy unstamped engines, post-start locks, and missing snapshots. Switch to "Strict Verified" for clean provenance.</div>` : ""}
          ${cal.insufficientSample ? `<div class="ql-parity-note">RESEARCH-MODE DISCLOSURE: Cohort contains ${cal.uniqueGamesInCohort} unique games (${cal.n} market obs) — insufficient sample size to claim predictive superiority or long-term profitability.</div>` : ""}

          <div class="ql-prov-strip">
            <div class="mono" style="font-size:10px; color:var(--text-2); margin-bottom:5px;">
              <strong>MUTUALLY EXCLUSIVE PRIMARY CLASSIFICATION</strong> (Total ${cal.totalObs} market obs across ${cal.totalUniqueGames} unique games · Decisive: ${cal.decisiveObs} · Push: ${cal.pushObs} · Pending: ${cal.pendingObs} · Excluded by filter: ${cal.excludedObs} · Sum Reconciled: ${cal.primarySumReconciled ? "EXACT" : "CHECK"}):
            </div>
            <div class="ql-prov-grid">
              <div class="ql-prov-pill is-ok"><span>1. Pre-Start Verified (Current)</span><strong>${cal.primaryCounts.PRESTART_VERIFIED_CURRENT_VERSION}</strong></div>
              <div class="ql-prov-pill"><span>2. Pre-Start Legacy Ver</span><strong>${cal.primaryCounts.PRESTART_LEGACY_VERSION}</strong></div>
              <div class="ql-prov-pill is-warn"><span>3. Post-Start Flagged</span><strong>${cal.primaryCounts.POSTSTART_FLAGGED}</strong></div>
              <div class="ql-prov-pill is-warn"><span>4. Missing Snapshot</span><strong>${cal.primaryCounts.MISSING_SNAPSHOT}</strong></div>
              <div class="ql-prov-pill is-warn"><span>5. Missing/Invalid Odds</span><strong>${cal.primaryCounts.MISSING_OR_INVALID_ODDS}</strong></div>
              <div class="ql-prov-pill"><span>6. Other Unverified</span><strong>${cal.primaryCounts.OTHER_UNVERIFIED}</strong></div>
            </div>
            <div class="mono" style="font-size:9.5px; color:var(--text-3); margin-top:4px;">
              Overlapping Secondary Flags: LegacyVer=${cal.secondaryFlags.legacy_version} · PostStartTS=${cal.secondaryFlags.post_start_timestamp} · MissingSnap=${cal.secondaryFlags.missing_snapshot} · MissingTS=${cal.secondaryFlags.missing_timestamp} · MissingOdds=${cal.secondaryFlags.missing_odds} · SingleSidedEstHold=${cal.secondaryFlags.single_sided_odds_estimated_hold}
            </div>
          </div>

          <div class="ql-kpi-strip">
            <div class="ql-kpi"><div class="ql-kpi-k">MODEL vs MARKET BRIER (PAIRED N=${cal.pairedN})</div><div class="ql-kpi-v" style="color:var(--cyan);">${cal.pairedModelBrier !== null ? cal.pairedModelBrier.toFixed(4) : "--"} vs ${cal.pairedMktBrier !== null ? cal.pairedMktBrier.toFixed(4) : "--"}</div><div class="ql-kpi-sub">${cal.pairedN} obs (${cal.pairedUniqueGames} games) · 2-Way Obs: ${cal.pairedObserved2WayN}, Assumed -110: ${cal.pairedAssumedSym110N}, EstHold: ${cal.pairedEstimatedHoldN}</div></div>
            <div class="ql-kpi"><div class="ql-kpi-k">MODEL vs MARKET LOG LOSS (PAIRED)</div><div class="ql-kpi-v" style="color:var(--cyan);">${cal.pairedModelLL !== null ? cal.pairedModelLL.toFixed(4) : "--"} vs ${cal.pairedMktLL !== null ? cal.pairedMktLL.toFixed(4) : "--"}</div><div class="ql-kpi-sub">Lower is better (identical odds-verified sample)</div></div>
            <div class="ql-kpi"><div class="ql-kpi-k">EXPECTED CAL ERROR (ECE)</div><div class="ql-kpi-v" style="color:${cal.ece !== null && cal.ece <= 4 ? "var(--emerald)" : "var(--gold)"};">${cal.ece !== null ? cal.ece.toFixed(2) + "%" : "--"}</div><div class="ql-kpi-sub">Avg |Predicted - Observed| across ${cal.n} obs</div></div>
            <div class="ql-kpi"><div class="ql-kpi-k">SEPARATED PROFITABILITY (ODDS-VERIFIED)</div><div class="ql-kpi-v" style="color:${cal.flatRoiPct === null ? "var(--text-3)" : (cal.flatRoiPct >= 0 ? "var(--emerald)" : "var(--red)")};">${cal.hitPct}% · ${cal.flatRoiPct !== null ? fmtSigned(cal.flatRoiPct, 1) + "% ROI" : "N/A"}</div><div class="ql-kpi-sub">${cal.wins}/${cal.n} (${fmtSigned(cal.netUnits, 2)}u · MaxDD ${cal.maxDrawdownUnits}u · CLV ${cal.avgClv !== null ? fmtSigned(cal.avgClv, 2) : "N/A"})</div></div>
          </div>
          <div class="ql-grid-2">
            <div class="ql-chart-well">
              <div class="ql-chart-head"><span>RELIABILITY DIAGRAM (PREDICTED vs OBSERVED)</span><span style="color:var(--text-3);">Dashed = Perfect Calibration</span></div>
              ${buildCalibrationSvg(cal)}
            </div>
            <div class="table-box">
              <table class="pf-table">
                <thead><tr><th>Prob Bucket</th><th>Obs N</th><th>Pred Avg</th><th>Observed</th><th>Cal Gap</th><th>Odds-Ver ROI</th></tr></thead>
                <tbody>
                  ${cal.rows.map(r => `
                    <tr>
                      <td><strong>${r.label}</strong></td>
                      <td>${r.n}</td>
                      <td>${r.n ? r.predPct.toFixed(1) + "%" : "--"}</td>
                      <td style="color:${r.n && r.obsPct >= 52.4 ? "var(--emerald)" : "var(--text-2)"}; font-weight:700;">${r.n ? r.obsPct.toFixed(1) + "%" : "--"}</td>
                      <td style="color:${!r.n ? "var(--text-3)" : (Math.abs(r.gapPp) <= 4 ? "var(--emerald)" : "var(--gold)")};">${r.n ? fmtSigned(r.gapPp, 1) + " pp" : "--"}</td>
                      <td style="color:${!r.n ? "var(--text-3)" : (r.roiPct >= 0 ? "var(--emerald)" : "var(--red)")};">${r.n ? fmtSigned(r.roiPct, 1) + "%" : "--"}</td>
                    </tr>
                  `).join("")}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    `;
    bindInteractiveCdf();
    bindTotalHeatmapTooltip();
  }

  // =========================================================================
  // 8. VIEW B: SCENARIO & SENSITIVITY LABORATORY (60FPS DOM-PRESERVING SLIDERS!)
  // =========================================================================
  function defaultScenarioForGame(g) {
    const env = g.envPayload || {};
    const isCbb = (g.sport === "NCAAB");
    return {
      qbDeltaHome: 0.0,
      olDefDeltaHome: 0.0,
      pacePct: 0.0,
      passTiltPct: 0.0,
      windMph: env.is_dome ? 0 : Math.round(Number(env.wind_mph || 5)),
      tempF: env.is_dome ? 72 : Math.round(Number(env.temperature_f !== undefined ? env.temperature_f : 58)),
      precipMm: env.is_dome ? 0 : Number(env.precipitation || 0),
      isDome: Boolean(env.is_dome),
      sightline: String(env.sightline_type || (g.neutralSite ? "neutral_arena" : "campus")),
      hfaPts: g.neutralSite ? 0.0 : (isCbb ? 3.0 : (g.sport === "NCAA" ? 2.6 : 1.75)),
      spreadOverride: 0.0,
      totalOverride: 0.0,
      expPhiOn: true,
      expFibOn: true,
      expPlattOn: true,
      snappedActual: false
    };
  }

  function isUntouchedBaselineScenario(g, sc) {
    if (!sc || sc.snappedActual) return false;
    const base = defaultScenarioForGame(g);
    return Math.abs(Number(sc.qbDeltaHome || 0)) < 1e-6
      && Math.abs(Number(sc.olDefDeltaHome || 0)) < 1e-6
      && Math.abs(Number(sc.pacePct || 0)) < 1e-6
      && Math.abs(Number(sc.hfaPts) - Number(base.hfaPts)) < 1e-6
      && Math.abs(Number(sc.spreadOverride || 0)) < 1e-6
      && Math.abs(Number(sc.totalOverride || 0)) < 1e-6
      && Boolean(sc.isDome) === Boolean(base.isDome)
      && Math.abs(Number(sc.windMph) - Number(base.windMph)) < 1e-6
      && Math.abs(Number(sc.tempF) - Number(base.tempF)) < 1e-6
      && Math.abs(Number(sc.precipMm) - Number(base.precipMm)) < 1e-6
      && String(sc.sightline || "") === String(base.sightline || "")
      && Boolean(sc.expPhiOn) === true
      && Boolean(sc.expFibOn) === true
      && Boolean(sc.expPlattOn) === true;
  }

  function evaluateScenarioState(g, sc, opts = {}) {
    const C = getCanonical();
    const resolvedAuth = C ? C.resolveAuthoritativeSportOutput(g) : null;
    const baseFairSp = resolvedAuth ? resolvedAuth.fairHomeSpread : g.fairHomeSpread;
    const baseFairTot = resolvedAuth ? resolvedAuth.fairTotal : g.fairTotal;
    const isCbb = (g.sport === "NCAAB");
    const envOrig = g.envPayload || {};
    const baseHfa = g.neutralSite ? 0.0 : (isCbb ? 3.0 : (g.sport === "NCAA" ? 2.6 : 1.75));
    const hfaDiff = Number(sc.hfaPts) - baseHfa;

    let wxTotDelta = 0.0;
    let wxSpDelta = 0.0;
    if (isCbb) {
      const sightMap = { campus: 0.0, neutral_arena: -0.8, ballroom: -2.4, dome: -2.8 };
      const origSight = sightMap[String(envOrig.sightline_type || (g.neutralSite ? "neutral_arena" : "campus"))] || 0.0;
      const newSight = sightMap[String(sc.sightline || "campus")] || 0.0;
      wxTotDelta = Number(((newSight - origSight) * 1.45).toFixed(2));
    } else if (typeof root.calcM7WeatherTotalDrag === "function") {
      const origDrag = root.calcM7WeatherTotalDrag(envOrig, g.sport, 0, false);
      const newEnv = Object.assign({}, envOrig, {
        is_dome: Boolean(sc.isDome),
        wind_mph: Number(sc.windMph),
        wind_gusts_mph: Number(sc.windMph),
        eff_wind_mph: null,
        temperature_f: Number(sc.tempF),
        precipitation: Number(sc.precipMm),
        rain: 0.0,
        snowfall: 0.0,
        weather_code: 0,
        shelter_mult: sc.isDome ? 0.0 : 1.0,
        smooth_wind_drag: null
      });
      const newDrag = root.calcM7WeatherTotalDrag(newEnv, g.sport, 0, false);
      wxTotDelta = Number((newDrag - origDrag).toFixed(2));
      if (!sc.isDome && Number(sc.windMph) >= 18 && Math.abs(g.vegasHomeSpread) >= 6.5) {
        wxSpDelta = (g.vegasHomeSpread < 0 ? 0.45 : -0.45);
      }
    }

    const isBase = Boolean(opts.forceOfficialBaseline) || isUntouchedBaselineScenario(g, sc);
    const paceTotDelta = isBase ? 0.0 : Number(((Number(sc.pacePct) / 100.0) * baseFairTot * (isCbb ? 0.85 : 0.45)).toFixed(2));
    const qbTotDelta = isBase ? 0.0 : Number((0.515 * Number(sc.qbDeltaHome) * (sc.expPhiOn ? 1.0 : 0.85)).toFixed(2));
    const phiMult = sc.expPhiOn ? 1.0 : 0.92;

    const rawHomeMarginShift = isBase ? 0.0 : ((Number(sc.qbDeltaHome) + Number(sc.olDefDeltaHome)) * phiMult + hfaDiff - wxSpDelta - Number(sc.spreadOverride));
    const spLim = sc.snappedActual ? 70 : 42;
    const totLo = sc.snappedActual ? (isCbb ? 60 : 0) : (isCbb ? 96 : 18);
    const totHi = sc.snappedActual ? (isCbb ? 260 : 140) : (isCbb ? 210 : 94);
    const scenHomeSpread = isBase ? baseFairSp : Number(clamp(baseFairSp - rawHomeMarginShift, -spLim, spLim).toFixed(2));
    const scenTotal = isBase ? baseFairTot : Number(clamp(baseFairTot + wxTotDelta + paceTotDelta + qbTotDelta + Number(sc.totalOverride), totLo, totHi).toFixed(1));

    let canonSp = null, canonTot = null, canonMl = null, sim = null;
    if (C) {
      if (isBase) {
        canonSp = C.buildCanonicalProbability(g, "spread", { isScenario: false });
        sim = canonSp.sim;
        canonTot = C.buildCanonicalProbability(g, "total", { isScenario: false, sim });
        canonMl = C.buildCanonicalProbability(g, "moneyline", { isScenario: false, sim });
      } else {
        sim = C.simulateJointGameAdaptive({
          seedId: `${g.gameId}|scen|${scenHomeSpread}|${scenTotal}`,
          sport: g.sport,
          fairHomeSpread: scenHomeSpread,
          fairTotal: scenTotal,
          refHomeSpread: g.vegasHomeSpread,
          refTotal: g.vegasTotal,
          exactN: opts.fastTornado ? 2000 : null
        });
        canonSp = C.buildCanonicalProbability(g, "spread", {
          isScenario: true,
          fairHomeSpread: scenHomeSpread,
          fairTotal: scenTotal,
          expPlattOn: Boolean(sc.expPlattOn),
          expFibOn: Boolean(sc.expFibOn),
          expPhiOn: Boolean(sc.expPhiOn),
          sim
        });
        canonTot = C.buildCanonicalProbability(g, "total", {
          isScenario: true,
          fairHomeSpread: scenHomeSpread,
          fairTotal: scenTotal,
          expPlattOn: Boolean(sc.expPlattOn),
          expFibOn: Boolean(sc.expFibOn),
          expPhiOn: Boolean(sc.expPhiOn),
          sim
        });
        canonMl = C.buildCanonicalProbability(g, "moneyline", {
          isScenario: true,
          fairHomeSpread: scenHomeSpread,
          fairTotal: scenTotal,
          sim
        });
      }
    } else {
      sim = simulateJointGame({
        seedId: `${g.gameId}|scen`,
        sport: g.sport,
        fairHomeSpread: scenHomeSpread,
        fairTotal: scenTotal,
        nDraws: 2500
      });
    }

    const spRes = sim.evalHomeSpread(g.vegasHomeSpread);
    const totRes = sim.evalTotal(g.vegasTotal);
    const rawGapSp = g.vegasHomeSpread - scenHomeSpread;
    const pickHome = canonSp ? canonSp.pickHome : (rawGapSp >= 0);
    const pickSpProbCal = canonSp ? canonSp.probabilities.calibratedModel : (pickHome ? spRes.coverProb : spRes.lossProb);
    const spEv = canonSp ? canonSp.ev : calcEvWithPush(pickSpProbCal, spRes.pushProb, -110);
    const isUnder = canonTot ? canonTot.isUnder : (scenTotal < g.vegasTotal);
    const totProbCal = canonTot ? canonTot.probabilities.calibratedModel : (isUnder ? totRes.underProb : totRes.overProb);
    const totEv = canonTot ? canonTot.ev : calcEvWithPush(totProbCal, totRes.pushProb, -110);

    const fibMinGap = sc.expFibOn ? (g.sport === "NFL" ? 1.25 : 1.50) : 0.50;
    const decSp = canonSp ? canonSp.decision : evaluateLayer5Decision({
      evPct: spEv.evPct,
      modelProb: pickSpProbCal,
      breakEvenProb: spEv.breakEvenPct / 100.0,
      odds: -110,
      mcSe: spRes.se || 0,
      isSmash: Math.abs(rawGapSp) >= fibMinGap && spEv.evPct >= 3.0,
      isDivergence: Math.abs(rawGapSp) > (isCbb ? 8.5 : 7.0)
    });

    let topProps = [];
    if (!opts.fastTornado && typeof root.DixPixDaVinciEngine !== "undefined") {
      try {
        const gRec = buildScenarioGameRecord(g);
        const fn = isCbb ? root.DixPixDaVinciEngine.buildHoopsGameScript : root.DixPixDaVinciEngine.buildFootballGameScript;
        if (gRec && typeof fn === "function") {
          const script = fn(gRec, scenHomeSpread, scenTotal, "SCENARIO", null);
          if (script && Array.isArray(script.props)) topProps = script.props.slice(0, 6);
        }
      } catch (_) {}
    }

    return {
      isBase,
      scenHomeSpread, scenTotal, sim, spRes, totRes,
      canonSp, canonTot, canonMl,
      pickHome, pickSpProbCal, spEv, isUnder, totProbCal, totEv,
      verdict: decSp.verdict, decision: decSp, topProps,
      wxTotDelta, paceTotDelta
    };
  }

  function runSensitivityTornado(g, baseSc) {
    const baseEval = evaluateScenarioState(g, baseSc);
    const isCbb = (g.sport === "NCAAB");
    const tests = [
      { label: isCbb ? "Star Out (-3.0 pts)" : "QB1 Out (-3.5 pts)", patch: { qbDeltaHome: baseSc.qbDeltaHome - (isCbb ? 3.0 : 3.5) } },
      { label: isCbb ? "Frontcourt/Bench (-1.5)" : "OL/Def Cliff (-1.5 pts)", patch: { olDefDeltaHome: baseSc.olDefDeltaHome - 1.5 } },
      { label: "Pace Surge (+6%)", patch: { pacePct: baseSc.pacePct + 6.0 } },
      isCbb
        ? { label: "Dome Sightline Shift", patch: { sightline: "dome" } }
        : { label: "Wind Gust (+15 mph)", patch: { isDome: false, windMph: Math.min(35, Number(baseSc.windMph) + 15) } },
      { label: "Neutral Site (HFA -> 0)", patch: { hfaPts: 0.0 } },
      { label: "Calibration Toggle", patch: { expPlattOn: !baseSc.expPlattOn } }
    ];
    return tests.map(t => {
      const alt = evaluateScenarioState(g, Object.assign({}, baseSc, t.patch), { fastTornado: true });
      const dMargin = Number((-(alt.scenHomeSpread - baseEval.scenHomeSpread)).toFixed(2));
      const dTot = Number((alt.scenTotal - baseEval.scenTotal).toFixed(1));
      const dWin = Number((alt.sim.homeWinPct - baseEval.sim.homeWinPct).toFixed(1));
      const dEv = Number((alt.spEv.evPct - baseEval.spEv.evPct).toFixed(1));
      return {
        label: t.label, dMargin, dTot, dWin, dEv,
        impactScore: Math.abs(dMargin) * 2.0 + Math.abs(dTot) + Math.abs(dWin) * 0.4
      };
    }).sort((a, b) => b.impactScore - a.impactScore);
  }

  function buildScenarioCompareHTML(g, origEval, userEval, mktSim) {
    const actual = parseActualFinalScore(g);
    const hasAct = actual.hasFinal;
    const isSnapped = Boolean(QLState.sc && QLState.sc.snappedActual);
    const actHomeCover = hasAct ? (actual.actualMargin + g.vegasHomeSpread) : 0;
    const actAtsStr = !hasAct ? "" : (actHomeCover > 0 ? `${g.homeTeam} COV` : (actHomeCover < 0 ? `${g.awayTeam} COV` : "PUSH"));
    const actTotStr = !hasAct ? "" : (actual.actualTotal > g.vegasTotal ? `OVER (${actual.actualTotal})` : (actual.actualTotal < g.vegasTotal ? `UNDER (${actual.actualTotal})` : "PUSH"));
    const spRecRes = (g.spreadRecord && g.spreadRecord.result_tip) ? String(g.spreadRecord.result_tip).toUpperCase() : "";
    const totRecRes = (g.totalRecord && g.totalRecord.result_tip) ? String(g.totalRecord.result_tip).toUpperCase() : "";

    return `
      <div class="ql-panel-head has-tip" data-tip-key="ql_tip_sc_compare" data-tip-tap="1">
        <span>BASELINE vs SCENARIO vs MARKET${hasAct ? " vs ACTUAL" : ""} <span class="tip-hint">ⓘ</span></span>
        <div class="chip-group">
          ${isSnapped ? `<span class="badge b-smash">SNAPPED TO FINAL</span>` : ""}
          <span class="badge ${userEval.verdict === "BET" ? "b-smash" : (userEval.verdict === "WATCH" ? "b-gold" : "b-pass")}">SCENARIO: ${userEval.verdict}</span>
        </div>
      </div>
      <div class="table-box ql-table-scroll">
        <table class="pf-table">
          <thead><tr><th>Measurement</th><th>Official Engine</th><th>Scenario (Hypoth.)</th><th>Market</th>${hasAct ? `<th style="color:var(--emerald);">Actual</th>` : ""}</tr></thead>
          <tbody>
            <tr><td>${esc(g.homeTeam)} Score</td><td>${origEval.sim.meanHome}</td><td style="color:var(--gold); font-weight:800;">${isSnapped && hasAct ? actual.homePts : userEval.sim.meanHome}</td><td>${mktSim.meanHome}</td>${hasAct ? `<td style="color:var(--emerald); font-weight:800;">${actual.homePts}</td>` : ""}</tr>
            <tr><td>${esc(g.awayTeam)} Score</td><td>${origEval.sim.meanAway}</td><td style="color:var(--gold); font-weight:800;">${isSnapped && hasAct ? actual.awayPts : userEval.sim.meanAway}</td><td>${mktSim.meanAway}</td>${hasAct ? `<td style="color:var(--emerald); font-weight:800;">${actual.awayPts}</td>` : ""}</tr>
            <tr><td>Combined Total</td><td>${origEval.scenTotal.toFixed(1)}</td><td style="color:var(--cyan); font-weight:800;">${userEval.scenTotal.toFixed(1)}</td><td>${g.vegasTotal.toFixed(1)}</td>${hasAct ? `<td style="color:var(--emerald); font-weight:800;">${actual.actualTotal}</td>` : ""}</tr>
            <tr><td>${esc(g.homeTeam)} Spread / Margin</td><td>${fmtSigned(origEval.scenHomeSpread, 1)}</td><td style="color:var(--gold); font-weight:800;">${fmtSigned(userEval.scenHomeSpread, 1)}</td><td>${fmtSigned(g.vegasHomeSpread, 1)}</td>${hasAct ? `<td style="color:var(--emerald); font-weight:800;">${fmtSigned(actual.actualHomeSpread, 0)} (${fmtSigned(actual.actualMargin, 0)}m)</td>` : ""}</tr>
            <tr><td>${esc(g.homeTeam)} Win % (Cal / MC)</td><td>${origEval.canonMl ? ((origEval.canonMl.pickHome ? origEval.canonMl.probabilities.calibratedModel : (1 - origEval.canonMl.probabilities.calibratedModel - origEval.canonMl.probabilities.push)) * 100).toFixed(2) : origEval.sim.homeWinPct}%</td><td style="font-weight:800;">${userEval.canonMl ? ((userEval.canonMl.pickHome ? userEval.canonMl.probabilities.calibratedModel : (1 - userEval.canonMl.probabilities.calibratedModel - userEval.canonMl.probabilities.push)) * 100).toFixed(2) : userEval.sim.homeWinPct}% (MC ${userEval.sim.homeWinPct}%)</td><td>${mktSim.homeWinPct}%</td>${hasAct ? `<td>${actual.actualMargin > 0 ? "100% (W)" : (actual.actualMargin < 0 ? "0% (L)" : "TIE")}</td>` : ""}</tr>
            <tr><td>Spread Calibrated Cover % (Push ${origEval.spRes.pushPct}%)</td><td>${(origEval.pickSpProbCal * 100).toFixed(2)}%</td><td style="color:var(--emerald); font-weight:800;">${(userEval.pickSpProbCal * 100).toFixed(2)}%</td><td>${origEval.canonSp ? (origEval.canonSp.probabilities.noVigMarket * 100).toFixed(2) : "50.00"}%</td>${hasAct ? `<td style="color:var(--cyan); font-weight:700;">${esc(actAtsStr)}</td>` : ""}</tr>
            <tr><td>Spread Push-Aware EV% (${origEval.canonSp && origEval.canonSp.marketPrice.hasSelectedPrice ? fmtOdds(origEval.canonSp.marketPrice.selectedOdds) : "N/A"})</td><td>${origEval.spEv.available === false ? "Unavail." : fmtSigned(origEval.spEv.evPct, 2) + "%"}</td><td style="color:${userEval.spEv.available === false ? "var(--gold)" : (userEval.spEv.evPct >= 0 ? "var(--emerald)" : "var(--red)")}; font-weight:800;">${userEval.spEv.available === false ? "Unavail." : fmtSigned(userEval.spEv.evPct, 2) + "%"}</td><td>-4.55%</td>${hasAct ? `<td style="color:${spRecRes === "HIT" ? "var(--emerald)" : (spRecRes === "BLUE_BALLS" ? "var(--blue)" : "var(--red)")}; font-weight:800;">${esc(spRecRes || "--")}</td>` : ""}</tr>
            <tr><td>Total Push-Aware EV% (${userEval.isUnder ? "U" : "O"} ${g.vegasTotal} @ ${origEval.canonTot && origEval.canonTot.marketPrice.hasSelectedPrice ? fmtOdds(origEval.canonTot.marketPrice.selectedOdds) : "N/A"})</td><td>${origEval.totEv.available === false ? "Unavail." : fmtSigned(origEval.totEv.evPct, 2) + "%"}</td><td style="color:${userEval.totEv.available === false ? "var(--gold)" : (userEval.totEv.evPct >= 0 ? "var(--emerald)" : "var(--red)")}; font-weight:800;">${userEval.totEv.available === false ? "Unavail." : fmtSigned(userEval.totEv.evPct, 2) + "%"}</td><td>-4.55%</td>${hasAct ? `<td style="color:${totRecRes === "HIT" ? "var(--emerald)" : (totRecRes === "BLUE_BALLS" ? "var(--blue)" : "var(--red)")}; font-weight:800;">${esc(totRecRes || actTotStr)}</td>` : ""}</tr>
          </tbody>
        </table>
      </div>
      ${userEval.topProps.length > 0 ? `
        <div style="margin-top:8px;">
          <div class="mono has-tip" data-tip-key="ql_tip_sc_props" data-tip-tap="1" style="font-size:10px; font-weight:800; color:var(--cyan); margin-bottom:4px; display:inline-block;">SCENARIO-ADJUSTED PLAYER PROJECTIONS <span class="tip-hint">ⓘ</span></div>
          <div class="ql-stat-rows">
            ${userEval.topProps.slice(0, 4).map(pr => `<div class="ql-srow"><span><strong>${esc(pr.team)} ${esc(pr.player)}</strong> (${esc(pr.lineStr)})</span><strong style="color:var(--gold);">Proj ${esc(pr.projStr)} · ${pr.hitPct}%</strong></div>`).join("")}
          </div>
        </div>
      ` : ""}
    `;
  }

  function buildScenarioTornadoHTML(tornado) {
    return tornado.map(t => {
      const pct = clamp(Math.max(Math.abs(t.dWin) * 3.5, Math.abs(t.dTot) * 14), 4, 100);
      const col = (t.dWin > 0 || (t.dWin === 0 && t.dTot >= 0)) ? "var(--emerald)" : "var(--red)";
      return `
        <div class="ql-torn-row">
          <span class="ql-torn-lbl">${esc(t.label)}</span>
          <div class="bar-track"><div class="bar-fill" style="width:${pct.toFixed(0)}%; background:${col};"></div></div>
          <span class="mono" style="font-size:10px; text-align:right; color:${col};">Win ${fmtSigned(t.dWin, 1)}% · Tot ${fmtSigned(t.dTot, 1)} · EV ${fmtSigned(t.dEv, 1)}%</span>
        </div>
      `;
    }).join("");
  }

  // DOM-preserving live updater — NEVER destroys the <input type="range"> nodes while dragging!
  function patchScenarioLabLive() {
    const g = QLState.scGameCache;
    const sc = QLState.sc;
    const origEval = QLState.scOrigEvalCache;
    const mktSim = QLState.scMktSimCache;
    if (!g || !sc || !origEval || !mktSim) return;

    const userEval = evaluateScenarioState(g, sc);
    const tornado = runSensitivityTornado(g, sc);
    const isCbb = (g.sport === "NCAAB");

    const setText = (id, txt) => { const el = document.getElementById(id); if (el) el.textContent = txt; };
    setText("ql-sc-val-qb", `${fmtSigned(sc.qbDeltaHome, 1)} pts`);
    setText("ql-sc-val-ol", `${fmtSigned(sc.olDefDeltaHome, 1)} pts`);
    setText("ql-sc-val-pace", `${fmtSigned(sc.pacePct, 0)}% (${fmtSigned(userEval.paceTotDelta, 1)} tot)`);
    setText("ql-sc-val-hfa", `${Number(sc.hfaPts).toFixed(2)} pts`);
    setText("ql-sc-val-ovr", `${fmtSigned(sc.spreadOverride, 1)} sp / ${fmtSigned(sc.totalOverride, 1)} tot`);

    if (isCbb) {
      setText("ql-sc-val-sight", `${sc.sightline.toUpperCase()} (${fmtSigned(userEval.wxTotDelta, 1)} tot)`);
    } else {
      setText("ql-sc-val-wxdrag", `(${fmtSigned(userEval.wxTotDelta, 1)} tot)`);
      setText("ql-sc-val-wind", sc.isDome ? "DOME" : `${sc.windMph} mph`);
      setText("ql-sc-val-precip", sc.isDome ? "72F / 0mm" : `${sc.tempF}F / ${sc.precipMm}mm`);
      const windIn = document.getElementById("ql-sc-in-wind");
      const precIn = document.getElementById("ql-sc-in-precip");
      if (windIn) windIn.disabled = Boolean(sc.isDome);
      if (precIn) precIn.disabled = Boolean(sc.isDome);
    }

    const cmpSlot = document.getElementById("ql-sc-compare-slot");
    if (cmpSlot) cmpSlot.innerHTML = buildScenarioCompareHTML(g, origEval, userEval, mktSim);

    const tornSlot = document.getElementById("ql-sc-tornado-slot");
    if (tornSlot) tornSlot.innerHTML = buildScenarioTornadoHTML(tornado);

    const boxWrap = document.getElementById("ql-sc-boxref-host");
    if (boxWrap) boxWrap.innerHTML = renderActualBoxScoreSection(g, origEval, userEval, Boolean(sc.snappedActual));
  }

  function renderScenarioLab() {
    registerStaticQuantTips();
    const host = document.getElementById("ql-scenario-root");
    if (!host) return;
    let pool = getSelectablePoolForScenario();
    if (pool.length === 0 && QLState.scSource === "ACTIVE" && !QLState.scSearch) {
      const fbLed = getPoolForView("LEDGER", QLState.scSport, "");
      if (fbLed.length > 0) {
        QLState.scSource = "LEDGER";
        pool = fbLed;
      }
    }
    const isLedger = (QLState.scSource === "LEDGER");
    const scSportChips = ["ALL", "NFL", "NCAA", "NCAAB"].map(s =>
      `<button type="button" class="chip ${QLState.scSport === s ? "active" : ""}" onclick="window.DixPixQuantLab.setScSport('${s}')">${s === "NCAA" ? "NCAAF" : s}</button>`
    ).join("");

    let g = pool.find(x => x.key === (QLState.scGameKey || QLState.selectedGameKey)) || pool[0] || null;
    if (!g) {
      host.innerHTML = `
        <div class="ql-win">
          <div class="ql-titlebar amber"><span>SCENARIO &amp; SENSITIVITY LABORATORY</span></div>
          <div class="ql-body">
            <div class="ql-toolbar">
              <div class="chip-group">
                <button type="button" class="chip ${!isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setScSource('ACTIVE')">Active Slate</button>
                <button type="button" class="chip ${isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setScSource('LEDGER')">Immutable Ledger</button>
              </div>
              <div class="chip-group">${scSportChips}</div>
              <input type="text" class="search-input" placeholder="Search team / ID..." value="${esc(QLState.scSearch)}" oninput="window.DixPixQuantLab.setScSearch(this.value)" />
            </div>
            <div class="empty-state">No games match this filter. Try switching between Active Slate and Immutable Ledger.</div>
          </div>
        </div>`;
      return;
    }
    if (QLState.scGameKey !== g.key || !QLState.sc) {
      QLState.scGameKey = g.key;
      QLState.sc = defaultScenarioForGame(g);
    }

    const actual = parseActualFinalScore(g);
    if (actual.hasFinal && !QLState.boxCache[g.key] && !QLState.boxPending[g.key]) {
      ensureEspnBoxScore(g, () => {
        if (QLState.scGameKey === g.key) renderScenarioLab();
      });
    }

    const baseSc = defaultScenarioForGame(g);
    const origEval = evaluateScenarioState(g, baseSc, { forceOfficialBaseline: true });
    if (origEval.canonSp && origEval.canonTot && origEval.canonMl) {
      captureScreenSnapshot("scenario_lab", g.gameId, origEval.canonSp, origEval.canonTot, origEval.canonMl);
    }
    const userEval = evaluateScenarioState(g, QLState.sc);
    const mktSim = simulateJointGame({ seedId: `${g.gameId}|mkt`, sport: g.sport, fairHomeSpread: g.vegasHomeSpread, fairTotal: g.vegasTotal, exactN: 2500 });
    const tornado = runSensitivityTornado(g, QLState.sc);

    QLState.scGameCache = g;
    QLState.scOrigEvalCache = origEval;
    QLState.scMktSimCache = mktSim;

    const isCbb = (g.sport === "NCAAB");
    const sc = QLState.sc;
    const gameSaved = QLState.savedScenarios.filter(x => x.gameKey === g.key);
    const spMaxRange = Math.max(15, Math.ceil(Math.abs(Number(sc.spreadOverride || 0)) + 4));
    const totMaxRange = Math.max(15, Math.ceil(Math.abs(Number(sc.totalOverride || 0)) + 4));

    const optsHTML = pool.slice(0, 150).map(x =>
      `<option value="${esc(x.key)}" ${x.key === g.key ? "selected" : ""}>[${x.sport}] ${esc(x.matchup)} (${x.source === "ACTIVE" ? (x.kickoffShort || "Active") : `${x.dateLabel || "Archived"} · ${x.status || "FINAL"}`})</option>`
    ).join("");

    const actualStripHTML = actual.hasFinal ? `
      <div class="ql-actual-strip ${sc.snappedActual ? "is-snapped" : ""}">
        <div class="ql-actual-metrics">
          <span class="badge ${sc.snappedActual ? "b-smash" : "b-gold"}">${sc.snappedActual ? "SCENARIO LOCKED TO ACTUAL FINAL" : "COMPLETED RECEIPT AVAILABLE"}</span>
          <span class="ql-actual-pill">Final: <strong>${esc(actual.scoreText)}</strong></span>
          <span class="ql-actual-pill">Actual Margin: <strong>${fmtSigned(actual.actualMargin, 0)}</strong> (Sp ${fmtSigned(actual.actualHomeSpread, 0)})</span>
          <span class="ql-actual-pill">Actual Total: <strong>${actual.actualTotal}</strong></span>
        </div>
        <div class="chip-group">
          <button type="button" class="chip has-tip ${sc.snappedActual ? "active-smash" : "active-gold"}" data-tip-key="ql_tip_sc_snap_actual" style="padding:2px 9px; font-size:10.5px;" onclick="window.DixPixQuantLab.snapScenarioToActual()">${sc.snappedActual ? "Snapped to Actual Final" : "Snap to Actual Final"} <span class="tip-hint">ⓘ</span></button>
          <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixQuantLab.openGameIn('decision_inspector', '${esc(g.key)}', 'spread', '${g.source}')">Decision Inspector &rarr;</button>
        </div>
      </div>
    ` : "";

    host.innerHTML = `
      <div class="ql-win">
        <div class="ql-titlebar amber">
          <span>SCENARIO &amp; SENSITIVITY LABORATORY // ISOLATED REAL-PHYSICS SIMULATOR (ZERO EFFECT ON OFFICIAL PICKS)</span>
          <div class="chip-group">
            ${actual.hasFinal ? `<button type="button" class="chip ${sc.snappedActual ? "active-smash" : "active-gold"}" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixQuantLab.snapScenarioToActual()">Snap to Actual Final</button>` : ""}
            <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixQuantLab.resetScenario()">Restore Baseline</button>
            <button type="button" class="chip active-gold" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixQuantLab.saveCurrentScenario()">Save Scenario</button>
            <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixQuantLab.exportScenarioJson()">Export JSON</button>
          </div>
        </div>
        <div class="ql-body">
          <div class="ql-toolbar">
            <div class="chip-group">
              <button type="button" class="chip ${!isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setScSource('ACTIVE')">Active Slate</button>
              <button type="button" class="chip ${isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setScSource('LEDGER')">Immutable Ledger</button>
            </div>
            <div class="chip-group">${scSportChips}</div>
            <input type="text" class="search-input" placeholder="Search team..." value="${esc(QLState.scSearch)}" oninput="window.DixPixQuantLab.setScSearch(this.value)" />
            <select class="search-select ql-game-select" onchange="window.DixPixQuantLab.selectScenarioGame(this.value)">${optsHTML}</select>
            <div class="chip-group">
              <button type="button" class="chip has-tip ${sc.expPhiOn ? "active-weather" : ""}" data-tip-key="ql_tip_phi" onclick="window.DixPixQuantLab.toggleExpFlag('expPhiOn')">PHI/PI: ${sc.expPhiOn ? "ON" : "OFF"} <span class="tip-hint">ⓘ</span></button>
              <button type="button" class="chip has-tip ${sc.expFibOn ? "active-weather" : ""}" data-tip-key="ql_tip_fib" onclick="window.DixPixQuantLab.toggleExpFlag('expFibOn')">FIB BUFFER: ${sc.expFibOn ? "ON" : "OFF"} <span class="tip-hint">ⓘ</span></button>
              <button type="button" class="chip has-tip ${sc.expPlattOn ? "active-weather" : ""}" data-tip-key="ql_tip_platt" onclick="window.DixPixQuantLab.toggleExpFlag('expPlattOn')">PLATT CAL: ${sc.expPlattOn ? "ON" : "OFF"} <span class="tip-hint">ⓘ</span></button>
              <button type="button" class="chip has-tip" data-tip-key="ql_tip_preset_base" onclick="window.DixPixQuantLab.applyExpPreset('baseline')">Conv. Baseline <span class="tip-hint">ⓘ</span></button>
              <button type="button" class="chip has-tip active-gold" data-tip-key="ql_tip_preset_full" onclick="window.DixPixQuantLab.applyExpPreset('full')">Full Geometric <span class="tip-hint">ⓘ</span></button>
            </div>
          </div>
          ${actualStripHTML}

          <div class="ql-grid-2">
            <!-- LEFT: DOM-PRESERVED REAL-PHYSICS SCENARIO CONTROLS -->
            <div class="ql-panel">
              <div class="ql-panel-head"><span>SCENARIO CONTROLS (HOVER ANY CONTROL FOR GUIDE)</span><span class="mono" style="color:var(--gold);">${esc(g.matchup)}</span></div>
              <div class="ql-sliders">
                <div class="ql-sl-row">
                  <span ${tipAttr("ql_tip_sc_qb")}>${isCbb ? "Star Availability Shift" : "QB1 / Replacement Shift"} (${esc(g.homeTeam)}) <span class="tip-hint">ⓘ</span></span>
                  <strong id="ql-sc-val-qb">${fmtSigned(sc.qbDeltaHome, 1)} pts</strong>
                  <input type="range" class="dv-range" min="-7" max="3" step="0.5" value="${sc.qbDeltaHome}" oninput="window.DixPixQuantLab.updateSc('qbDeltaHome', this.value)" />
                </div>
                <div class="ql-sl-row">
                  <span ${tipAttr("ql_tip_sc_ol")}>${isCbb ? "Rotation / Glass Shift" : "OL / Trench & Def Personnel"} (${esc(g.homeTeam)}) <span class="tip-hint">ⓘ</span></span>
                  <strong id="ql-sc-val-ol">${fmtSigned(sc.olDefDeltaHome, 1)} pts</strong>
                  <input type="range" class="dv-range" min="-3" max="3" step="0.5" value="${sc.olDefDeltaHome}" oninput="window.DixPixQuantLab.updateSc('olDefDeltaHome', this.value)" />
                </div>
                <div class="ql-sl-row">
                  <span ${tipAttr("ql_tip_sc_pace")}>Game Pace / Tempo Multiplier <span class="tip-hint">ⓘ</span></span>
                  <strong id="ql-sc-val-pace">${fmtSigned(sc.pacePct, 0)}% (${fmtSigned(userEval.paceTotDelta, 1)} tot)</strong>
                  <input type="range" class="dv-range" min="-12" max="12" step="1" value="${sc.pacePct}" oninput="window.DixPixQuantLab.updateSc('pacePct', this.value)" />
                </div>
                <div class="ql-sl-row">
                  <span ${tipAttr("ql_tip_sc_hfa")}>Home-Field Advantage (HFA) <span class="tip-hint">ⓘ</span></span>
                  <strong id="ql-sc-val-hfa">${Number(sc.hfaPts).toFixed(2)} pts</strong>
                  <input type="range" class="dv-range" min="0" max="4" step="0.25" value="${sc.hfaPts}" oninput="window.DixPixQuantLab.updateSc('hfaPts', this.value)" />
                </div>
                ${isCbb ? `
                  <div class="ql-sl-row">
                    <span ${tipAttr("ql_tip_sc_sightline")}>Arena Sightline Backdrop <span class="tip-hint">ⓘ</span></span>
                    <strong id="ql-sc-val-sight">${esc(sc.sightline.toUpperCase())} (${fmtSigned(userEval.wxTotDelta, 1)} tot)</strong>
                    <select class="search-select" onchange="window.DixPixQuantLab.updateSc('sightline', this.value)">
                      <option value="campus" ${sc.sightline === "campus" ? "selected" : ""}>Campus</option>
                      <option value="neutral_arena" ${sc.sightline === "neutral_arena" ? "selected" : ""}>Neutral Arena</option>
                      <option value="ballroom" ${sc.sightline === "ballroom" ? "selected" : ""}>MTE Ballroom</option>
                      <option value="dome" ${sc.sightline === "dome" ? "selected" : ""}>NFL Dome</option>
                    </select>
                  </div>
                ` : `
                  <div class="ql-sl-row">
                    <span ${tipAttr("ql_tip_sc_wind")}>Kickoff Wind <span id="ql-sc-val-wxdrag">(${fmtSigned(userEval.wxTotDelta, 1)} tot)</span> <span class="tip-hint">ⓘ</span></span>
                    <strong id="ql-sc-val-wind">${sc.isDome ? "DOME" : sc.windMph + " mph"}</strong>
                    <input type="range" id="ql-sc-in-wind" class="dv-range" min="0" max="35" step="1" value="${sc.windMph}" ${sc.isDome ? "disabled" : ""} oninput="window.DixPixQuantLab.updateSc('windMph', this.value)" />
                  </div>
                  <div class="ql-sl-row">
                    <span ${tipAttr("ql_tip_sc_precip")}>Kickoff Temp &amp; Precip · <label><input type="checkbox" ${sc.isDome ? "checked" : ""} onchange="window.DixPixQuantLab.updateSc('isDome', this.checked)" /> Dome</label> <span class="tip-hint">ⓘ</span></span>
                    <strong id="ql-sc-val-precip">${sc.isDome ? "72F / 0mm" : `${sc.tempF}F / ${sc.precipMm}mm`}</strong>
                    <input type="range" id="ql-sc-in-precip" class="dv-range" min="0" max="8" step="0.5" value="${sc.precipMm}" ${sc.isDome ? "disabled" : ""} oninput="window.DixPixQuantLab.updateSc('precipMm', this.value)" />
                  </div>
                `}
                <div class="ql-sl-row">
                  <span ${tipAttr("ql_tip_sc_override")}>Direct Spread / Total Override <span class="tip-hint">ⓘ</span></span>
                  <strong id="ql-sc-val-ovr">${fmtSigned(sc.spreadOverride, 1)} sp / ${fmtSigned(sc.totalOverride, 1)} tot</strong>
                  <div style="display:flex; gap:6px;">
                    <input type="range" class="dv-range" min="${-spMaxRange}" max="${spMaxRange}" step="0.5" value="${sc.spreadOverride}" oninput="window.DixPixQuantLab.updateSc('spreadOverride', this.value)" />
                    <input type="range" class="dv-range" min="${-totMaxRange}" max="${totMaxRange}" step="0.5" value="${sc.totalOverride}" oninput="window.DixPixQuantLab.updateSc('totalOverride', this.value)" />
                  </div>
                </div>
              </div>
            </div>

            <!-- RIGHT: 3-COLUMN COMPARISON (PATCHED IN PLACE AT 60FPS) -->
            <div class="ql-panel" id="ql-sc-compare-slot">
              ${buildScenarioCompareHTML(g, origEval, userEval, mktSim)}
            </div>
          </div>

          <div class="ql-grid-2">
            <div class="ql-panel">
              <div class="ql-panel-head has-tip" data-tip-key="ql_tip_sc_tornado" data-tip-tap="1"><span>SENSITIVITY ANALYSIS (CONTROLLED PERTURBATIONS) <span class="tip-hint">ⓘ</span></span><span class="mono" style="font-size:9.5px; color:var(--text-3);">Model Sensitivity &ne; Causal Proof</span></div>
              <div class="ql-tornado" id="ql-sc-tornado-slot">
                ${buildScenarioTornadoHTML(tornado)}
              </div>
            </div>

            <div class="ql-panel">
              <div class="ql-panel-head has-tip" data-tip-key="ql_tip_sc_vault" data-tip-tap="1"><span>SAVED SCENARIOS (${gameSaved.length} FOR THIS GAME) <span class="tip-hint">ⓘ</span></span><span class="mono" style="font-size:9.5px; color:var(--text-3);">Stored Locally (Never Overwrites Official)</span></div>
              ${gameSaved.length === 0 ? `<div class="mono" style="font-size:11px; color:var(--text-3); padding:10px 0;">Click "Save Scenario" above to snapshot and compare alternative game scripts.</div>` : `
                <div class="ql-stat-rows">
                  ${gameSaved.map(sv => `
                    <div class="ql-srow">
                      <span><strong>${esc(sv.name)}</strong> · ${esc(g.homeTeam)} ${fmtSigned(sv.summary.scenHomeSpread, 1)} / O/U ${sv.summary.scenTotal} (${sv.summary.verdict})</span>
                      <span class="chip-group">
                        <button type="button" class="chip" style="padding:1px 6px; font-size:10px;" onclick="window.DixPixQuantLab.loadScenario('${esc(sv.id)}')">Load</button>
                        <button type="button" class="chip" style="padding:1px 6px; font-size:10px;" onclick="window.DixPixQuantLab.deleteScenario('${esc(sv.id)}')">X</button>
                      </span>
                    </div>
                  `).join("")}
                </div>
              `}
            </div>
          </div>
          <div id="ql-sc-boxref-host">${renderActualBoxScoreSection(g, origEval, userEval, Boolean(sc.snappedActual))}</div>
        </div>
      </div>
    `;
  }

  // =========================================================================
  // 9. VIEW C: FORENSIC DECISION INSPECTOR
  // =========================================================================
  function renderLockIntegrityPill(status, deltaMin) {
    const st = String(status || "LEGACY_NO_SNAPSHOT");
    const dTxt = (deltaMin !== null && deltaMin !== undefined && Number.isFinite(Number(deltaMin)))
      ? ` (${deltaMin <= 0 ? Math.abs(deltaMin).toFixed(0) + "m pre" : "+" + deltaMin.toFixed(0) + "m post"})` : "";
    const cls = (st === "PRE_START_VERIFIED" || st === "PRE_START_LIVE") ? "b-smash" : (st === "MISSED_WINDOW_CLOSING_BACKFILL" ? "b-gold" : (st === "POST_START_LOCK_FLAG" ? "b-pass" : "b-muted"));
    const lbl = st === "MISSED_WINDOW_CLOSING_BACKFILL" ? "CLOSING BACKFILL" : (st === "POST_START_LOCK_FLAG" ? "POST-START LOCK FLAG" : st);
    return `<span class="badge ${cls} has-tip" data-tip-key="ql_tip_di_lock" data-tip-tap="1">${esc(lbl)}${esc(dTxt)}</span>`;
  }

  function renderLivingMetaGateShadowCard() {
    const fbLg = (QLState.fbJson && QLState.fbJson.living_meta_gate) || null;
    const bbLg = (QLState.bbJson && QLState.bbJson.living_meta_gate) || null;
    if (!fbLg && !bbLg) {
      return `
        <div class="ql-panel">
          <div class="ql-panel-head has-tip" data-tip-key="ql_tip_di_gate" data-tip-tap="1"><span>LIVING META-GATE v2.0 (READ-ONLY SHADOW LAYER) <span class="tip-hint">ⓘ</span></span><span class="badge b-muted">AWAITING NEXT SCRAPE</span></div>
          <div class="mono" style="font-size:11px; color:var(--text-2);">Shadow evaluations populate automatically on the next scrape. Official Tip, Balls Deep &amp; Ledger outputs remain untouched.</div>
        </div>
      `;
    }
    const fmtSide = (title, obj) => {
      if (!obj) return "";
      const sp3 = (obj.top3_spread || []).map(x => `${x.matchup || x.game_id}: ${x.pick || x.side || ""} (Score ${Number(x.gate_score || x.score || 0).toFixed(2)})`).join(" | ") || "None qualified";
      const to3 = (obj.top3_total || []).map(x => `${x.matchup || x.game_id}: ${x.pick || x.side || ""} (Score ${Number(x.gate_score || x.score || 0).toFixed(2)})`).join(" | ") || "None qualified";
      return `
        <div class="ql-srow"><span><strong>${esc(title)} Top-3 Spread (Shadow)</strong></span><span style="color:var(--cyan); text-align:right;">${esc(sp3)}</span></div>
        <div class="ql-srow"><span><strong>${esc(title)} Top-3 Total (Shadow)</strong></span><span style="color:var(--gold); text-align:right;">${esc(to3)}</span></div>
      `;
    };
    return `
      <div class="ql-panel" style="border-left:3px solid var(--purple);">
        <div class="ql-panel-head has-tip" data-tip-key="ql_tip_di_gate" data-tip-tap="1"><span>LIVING META-GATE v2.0 (READ-ONLY SHADOW) <span class="tip-hint">ⓘ</span></span><span class="badge b-purple">NON-DESTRUCTIVE SHADOW</span></div>
        <div class="ql-stat-rows">
          ${fmtSide("Football", fbLg)}
          ${fmtSide("Men's CBB", bbLg)}
        </div>
      </div>
    `;
  }

  function renderSignalWaterfallHTML(wf, pickHome, isUnder, marketType) {
    const items = wf.items || [];
    const maxAbs = Math.max(1.5, ...items.map(x => Math.abs(Number(x.pts || 0))));
    const sumPts = items.reduce((a, b) => a + Number(b.pts || 0), 0);

    let reconVal = wf.fairVal;
    if (marketType === "total") reconVal = Number((wf.anchorVal + sumPts).toFixed(2));
    else if (wf.anchorMode === "PURE_RIDGE_PLAYOFFS" || wf.anchorMode === "PURE_L1_C4" || wf.anchorMode === "PURE_L1_RIDGE") reconVal = Number((-sumPts).toFixed(2));
    else reconVal = Number((wf.anchorVal - sumPts).toFixed(2));
    const reconDiff = Math.abs(reconVal - wf.fairVal);
    const reconOk = wf.isNative && reconDiff <= 0.05;

    const rowsHTML = items.map(it => {
      const pts = Number(it.pts || 0);
      const pct = clamp((Math.abs(pts) / maxAbs) * 100.0, 2, 100);
      const supports = (marketType === "total")
        ? (isUnder ? pts < 0 : pts > 0)
        : (pickHome ? pts > 0 : pts < 0);
      const isNeutral = Math.abs(pts) < 0.02;
      const tone = isNeutral ? "var(--text-3)" : (supports ? "var(--emerald)" : "var(--red)");
      const tag = isNeutral ? "NEUTRAL" : (supports ? "SUPPORTS" : "CONTRADICTS");
      return `
        <div class="ql-wf-row">
          <div class="ql-wf-lbl"><span>${esc(it.label)}</span><span class="ql-wf-grp">${esc(it.group || "signal")}</span></div>
          <div class="bar-track"><div class="bar-fill" style="width:${pct.toFixed(0)}%; background:${tone};"></div></div>
          <div class="mono ql-wf-val" style="color:${tone};">${fmtSigned(pts, 2)} pts <small>[${tag}]</small></div>
        </div>
      `;
    }).join("");

    return `
      <div class="ql-panel">
        <div class="ql-panel-head has-tip" data-tip-key="ql_tip_di_wf" data-tip-tap="1">
          <span>ADDITIVE SIGNAL BREAKDOWN WATERFALL (${marketType.toUpperCase()}) <span class="tip-hint">ⓘ</span></span>
          <span class="badge ${reconOk ? "b-smash" : "b-gold"}">${reconOk ? `RECONCILED (${reconVal} == ${wf.fairVal})` : esc(wf.sourceLabel)}</span>
        </div>
        <div class="mono" style="font-size:10.5px; color:var(--text-2); margin-bottom:7px;">
          Anchor: <strong>${esc(wf.anchorMode)}</strong> (${marketType === "total" ? wf.anchorVal.toFixed(1) : fmtSigned(wf.anchorVal, 2)}) &rarr; Fair: <strong style="color:var(--cyan);">${marketType === "total" ? wf.fairVal.toFixed(1) : fmtSigned(wf.fairVal, 2)}</strong> vs Vegas <strong>${marketType === "total" ? wf.vegasVal.toFixed(1) : fmtSigned(wf.vegasVal, 2)}</strong>
        </div>
        <div class="ql-wf-list">${rowsHTML}</div>
        <div class="mono" style="font-size:9.5px; color:var(--text-3); margin-top:7px;">${esc(wf.signNote)}</div>
      </div>
    `;
  }

  function renderDecisionInspector() {
    registerStaticQuantTips();
    const host = document.getElementById("ql-decision-root");
    if (!host) return;
    const isLedger = (QLState.diSource === "LEDGER");
    const rawPool = isLedger ? buildUnifiedLedgerReceipts() : buildUnifiedActiveGames();
    const q = String(QLState.diSearch || "").trim().toLowerCase();
    const filtered = rawPool.filter(x => {
      if (QLState.diSport !== "ALL" && x.sport !== QLState.diSport) return false;
      if (q && !`${x.matchup} ${x.homeFullName} ${x.awayFullName} ${x.gameId} ${x.dateLabel || ""}`.toLowerCase().includes(q)) return false;
      return true;
    });

    let item = filtered.find(x => x.key === QLState.diSelectedId) || filtered[0] || null;
    if (item) QLState.diSelectedId = item.key;

    const optsHTML = filtered.slice(0, 120).map(x =>
      `<option value="${esc(x.key)}" ${item && x.key === item.key ? "selected" : ""}>[${x.sport}] ${esc(x.matchup)} ${x.source === "LEDGER" ? `(${x.dateLabel} · ${x.status})` : `(${x.kickoffShort || "Active"})`}</option>`
    ).join("");

    if (!item) {
      host.innerHTML = `
        <div class="ql-win">
          <div class="ql-titlebar"><span>FORENSIC DECISION INSPECTOR</span></div>
          <div class="ql-body">
            <div class="ql-toolbar">
              <button type="button" class="chip ${!isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setDiSource('ACTIVE')">Active Slate</button>
              <button type="button" class="chip ${isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setDiSource('LEDGER')">Immutable Ledger Receipts</button>
            </div>
            <div class="empty-state">No games match this filter. Try switching between Active Slate and Immutable Ledger Receipts.</div>
            ${renderLivingMetaGateShadowCard()}
          </div>
        </div>
      `;
      return;
    }

    const mk = QLState.diMarket;
    const C = getCanonical();
    const sr = item.spreadRecord || null;
    const tr = item.totalRecord || null;
    const mr = item.mlRecord || null;

    const canonSp = C ? C.buildCanonicalProbability(item, "spread", { isScenario: false }) : null;
    const sharedSim = canonSp ? canonSp.sim : null;
    const canonTot = C ? C.buildCanonicalProbability(item, "total", { isScenario: false, sim: sharedSim }) : null;
    const canonMl = C ? C.buildCanonicalProbability(item, "moneyline", { isScenario: false, sim: sharedSim }) : null;
    const canon = (mk === "spread") ? canonSp : (mk === "total" ? canonTot : canonMl);

    if (canonSp && canonTot && canonMl) {
      captureScreenSnapshot("decision_inspector", item.gameId, canonSp, canonTot, canonMl);
    }

    const recon = C ? C.reconcileModules(item, {
      prob_explorer: QLState.lastScreenMetrics.prob_explorer[item.gameId],
      scenario_lab: QLState.lastScreenMetrics.scenario_lab[item.gameId],
      decision_inspector: QLState.lastScreenMetrics.decision_inspector[item.gameId]
    }) : null;

    const pickHome = canon ? canon.pickHome : ((item.vegasHomeSpread - item.fairHomeSpread) >= 0);
    const isUnder = canon ? canon.isUnder : (item.fairTotal < item.vegasTotal);
    const pickLabel = canon ? canon.sideLabel : item.matchup;
    const openLine = canon ? canon.movement.openLine : null;
    const postedLine = canon ? canon.movement.postedLine : null;
    const closeLine = canon ? canon.movement.closeLine : null;
    const clvPts = canon ? canon.movement.clvPts : null;
    const odds = canon ? canon.marketPrice.selectedOdds : -110;
    const hasOdds = canon ? canon.marketPrice.hasExecutableOdds : true;
    const rawProb = canon ? canon.probabilities.rawModel : null;
    const calProb = canon ? canon.probabilities.calibratedModel : 0.5;
    const ebProb = canon ? canon.probabilities.ebMean : null;
    const pushProb = canon ? canon.probabilities.push : 0.0;
    const badgeTier = canon ? canon.context.tierBadge : "TOO_CLOSE";
    const isDiv = canon ? canon.context.isDiv : false;
    const isGuard = canon ? canon.context.isGuard : false;
    const evObj = canon ? canon.ev : calcEvWithPush(calProb, pushProb, odds);
    const nv = canon ? { probA: canon.probabilities.noVigMarket, holdPct: canon.marketPrice.holdPct, oddsB: canon.marketPrice.oppositeOdds } : noVigPair(odds, -110);
    const edgePp = canon ? canon.edgeVsNoVigPp : Number(((calProb - nv.probA) * 100.0).toFixed(2));
    const decision = canon ? canon.decision : evaluateLayer5Decision({
      evPct: evObj.evPct,
      modelProb: calProb,
      breakEvenProb: evObj.breakEvenPct / 100.0,
      odds,
      isSmash: badgeTier === "SMASH",
      isDivergence: isDiv,
      isGuardVeto: isGuard,
      hasMissingOdds: !hasOdds,
      isPostStartLock: item.lockIntegrity === "POST_START_LOCK_FLAG"
    });

    const wf = extractSignalBreakdown(item, mk === "total" ? "total" : "spread");

    let forensicHTML = "";
    if (item.source === "LEDGER" && item.status === "FINAL") {
      const rec = (mk === "spread") ? sr : (mk === "total" ? tr : mr);
      const resStr = String((rec && rec.result_tip) || "PENDING").toUpperCase();
      const goodProcess = (decision.verdict === "BET" || (evObj.evPct >= 2.0 && !isDiv && !isGuard));
      const favorableResult = (resStr === "HIT");
      const quadLabel = favorableResult
        ? (goodProcess ? "GOOD DECISION · FAVORABLE RESULT" : "MARGINAL/BAD DECISION · FAVORABLE RESULT (LUCK)")
        : (goodProcess ? "GOOD DECISION · UNFAVORABLE RESULT (VARIANCE)" : "BAD/PASS DECISION · UNFAVORABLE RESULT");
      const quadCol = favorableResult ? (goodProcess ? "var(--emerald)" : "var(--gold)") : (goodProcess ? "var(--cyan)" : "var(--red)");
      const clvRead = (clvPts !== null && clvPts !== undefined)
        ? (Number(clvPts) > 0.05 ? `Market moved TOWARD DixPix (${fmtSigned(clvPts, 1)} CLV)` : (Number(clvPts) < -0.05 ? `Market moved AWAY from DixPix (${fmtSigned(clvPts, 1)} CLV)` : "Market closed flat (0.0 CLV)"))
        : "Closing line unavailable in feed";

      if (!QLState.boxCache[item.key] && !QLState.boxPending[item.key]) {
        ensureEspnBoxScore(item, () => {
          if (QLState.diSelectedId === item.key) renderDecisionInspector();
        });
      }
      const diBox = renderActualBoxScoreSection(item, null, null, false);
      forensicHTML = `
        <div class="ql-panel" style="border-left:3px solid ${quadCol};">
          <div class="ql-panel-head">
            <span>FORENSIC OUTCOME REVIEW (IMMUTABLE RECONSTRUCTION)</span>
            <div class="chip-group">
              <span class="badge ${resStr === "HIT" ? "b-smash" : (resStr === "BLUE_BALLS" ? "b-blue" : "b-pass")}">${esc(item.finalScore || "FINAL")} · ${esc(resStr)}</span>
              <button type="button" class="chip active-gold" style="padding:1px 7px; font-size:10px;" onclick="window.DixPixQuantLab.openGameIn('scenario_lab', '${esc(item.key)}', '${esc(mk)}', 'LEDGER', true)">Snap to Final in Scenario Lab &rarr;</button>
            </div>
          </div>
          <div class="ql-stat-rows">
            <div class="ql-srow"><span>Process vs. Outcome Classification</span><strong style="color:${quadCol};">${quadLabel}</strong></div>
            <div class="ql-srow"><span>Closing Line Movement (CLV)</span><strong>${esc(clvRead)}</strong></div>
            <div class="ql-srow"><span>Snapshot Parity Check</span><strong style="color:${item.snapshotParity === "VERIFIED" ? "var(--emerald)" : "var(--gold)"};">${esc(item.snapshotParity)}${item.snapshotParityNotes.length ? " — " + esc(item.snapshotParityNotes.join("; ")) : ""}</strong></div>
          </div>
          <div class="mono" style="font-size:10px; color:var(--text-3); margin-top:6px;">Historical receipts are immutable — current stats never rewrite locked pre-start snapshots.</div>
        </div>
        ${diBox}
      `;
    }

    host.innerHTML = `
      <div class="ql-win">
        <div class="ql-titlebar">
          <span>FORENSIC DECISION INSPECTOR // AUDITABLE EVIDENCE &amp; PROVENANCE</span>
          <div class="chip-group">
            <button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixQuantLab.openGameIn('prob_explorer', '${esc(item.key)}', '${esc(mk)}', '${item.source}')">Prob Explorer &rarr;</button>
            <button type="button" class="chip active-gold" style="padding:2px 8px; font-size:10.5px;" onclick="window.DixPixQuantLab.openGameIn('scenario_lab', '${esc(item.key)}', '${esc(mk)}', '${item.source}', ${item.status === "FINAL" ? "true" : "false"})">${item.status === "FINAL" ? "Snap Final in Scenario Lab" : "Scenario Lab"} &rarr;</button>
          </div>
        </div>
        <div class="ql-body">
          <div class="ql-toolbar">
            <div class="chip-group">
              <button type="button" class="chip ${!isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setDiSource('ACTIVE')">Active Slate</button>
              <button type="button" class="chip ${isLedger ? "active" : ""}" onclick="window.DixPixQuantLab.setDiSource('LEDGER')">Immutable Ledger</button>
            </div>
            <div class="chip-group">
              ${["ALL", "NFL", "NCAA", "NCAAB"].map(s => `<button type="button" class="chip ${QLState.diSport === s ? "active" : ""}" onclick="window.DixPixQuantLab.setDiSport('${s}')">${s === "NCAA" ? "NCAAF" : s}</button>`).join("")}
            </div>
            <div class="chip-group">
              ${["spread", "total", "moneyline"].map(m => `<button type="button" class="chip ${mk === m ? "active-weather" : ""}" onclick="window.DixPixQuantLab.setDiMarket('${m}')">${m.toUpperCase()}</button>`).join("")}
            </div>
            <input type="text" class="search-input" placeholder="Search team / ID..." value="${esc(QLState.diSearch)}" oninput="window.DixPixQuantLab.setDiSearch(this.value)" />
            <select class="search-select ql-game-select" onchange="window.DixPixQuantLab.selectDiItem(this.value)">${optsHTML}</select>
          </div>

          <div class="ql-audit-banner">
            <div>
              <div style="font-size:15px; font-weight:800;">${esc(item.matchup)} &mdash; <span style="color:var(--cyan);">${esc(pickLabel)}</span></div>
              <div class="mono" style="font-size:10.5px; color:var(--text-2); margin-top:3px;">
                ID: ${esc(item.gameId)} · Authority: <strong>${esc(canon ? canon.authorityEngine : item.sport)}</strong> (${esc(canon ? canon.modelVersion : (item.engineVersion || "UNSTAMPED"))}) · Freshness: ${esc(canon ? canon.dataFreshnessStatus : "LIVE")} · Snapshot: ${esc(canon ? canon.inputSnapshotId : (item.lockedAtUtc || item.commenceTime || "N/A"))}
              </div>
            </div>
            <div class="chip-group">
              ${renderLockIntegrityPill(item.lockIntegrity, item.lockDeltaMin)}
              <span class="badge ${decision.verdict === "BET" ? "b-smash" : (decision.verdict === "WATCH" ? "b-gold" : "b-pass")} has-tip" data-tip-key="ql_tip_di_l5" data-tip-tap="1">DECISION: ${decision.verdict}${decision.ruleApplied ? " · " + esc(decision.ruleApplied) : ""}</span>
            </div>
          </div>

          ${canon ? renderCanonicalContractCard(canon, { compact: true }) : ""}

          <div class="ql-grid-2">
            <div class="ql-panel">
              <div class="ql-panel-head has-tip" data-tip-key="ql_tip_di_mkt" data-tip-tap="1"><span>MARKET INTELLIGENCE &amp; PUSH-AWARE PRICING <span class="tip-hint">ⓘ</span></span><span class="mono" style="color:var(--gold);">${esc(badgeTier)}</span></div>
              <div class="ql-stat-rows">
                <div class="ql-srow"><span>Opening &rarr; Posted &rarr; Closing</span><strong>${openLine !== null ? (mk === "total" ? Number(openLine).toFixed(1) : fmtSigned(openLine, 1)) : "N/A"} &rarr; ${postedLine !== null ? (mk === "total" ? Number(postedLine).toFixed(1) : fmtSigned(postedLine, 1)) : "N/A"} &rarr; ${closeLine !== null ? (mk === "total" ? Number(closeLine).toFixed(1) : fmtSigned(closeLine, 1)) : "Pending"}</strong></div>
                <div class="ql-srow"><span>Closing Line Value (CLV)</span><strong style="color:${clvPts > 0 ? "var(--emerald)" : (clvPts < 0 ? "var(--red)" : "var(--text-2)")};">${clvPts !== null && clvPts !== undefined ? fmtSigned(clvPts, 1) + " pts" : "Pending / N/A"}</strong></div>
                <div class="ql-srow"><span>Price &amp; Paired 2-Way No-Vig</span><strong>${hasOdds && canon && canon.marketPrice.hasSelectedPrice ? `${fmtOdds(odds)} vs ${nv.oddsB !== null ? fmtOdds(nv.oddsB) : "N/A"} (${canon.marketPrice.hasTwoWayObserved ? "Observed 2-Way" : "Est. 4.5% Hold"}) · ${(nv.probA * 100).toFixed(2)}% No-Vig (BE ${evObj.breakEvenPct}%)` : `Unavailable (${esc(canon && canon.marketPrice.missingPriceReason || "NO_LIVE_PRICE")} — BET Blocked)`}</strong></div>
                <div class="ql-srow"><span>Prob (Raw / Calibrated / Push / EB — Uncond.)</span><strong style="color:var(--cyan);">${rawProb !== null ? (Number(rawProb) * 100).toFixed(2) + "%" : "--"} / ${(calProb * 100).toFixed(2)}% / ${(pushProb * 100).toFixed(2)}% / ${ebProb ? (Number(ebProb) * 100).toFixed(1) + "%" : "--"}</strong></div>
                <div class="ql-srow"><span>Cond. Edge vs No-Vig · Push-Aware EV%</span><strong style="color:${evObj.available === false ? "var(--gold)" : (evObj.evPct >= 0 ? "var(--emerald)" : "var(--red)")};">${evObj.available === false ? "EV Suppressed (Missing Price)" : `${fmtSigned(edgePp, 2)} pp · ${fmtSigned(evObj.evPct, 2)}% EV (${evObj.quarterKellyPct}% f*)`}</strong></div>
                ${(decision.activeRestrictions && decision.activeRestrictions.length > 0) ? `<div class="ql-srow"><span>Active Independent Guardrails</span><strong style="color:var(--gold);">${decision.activeRestrictions.map(x => esc(x)).join(" + ")}</strong></div>` : ""}
              </div>
            </div>

            <div class="ql-panel">
              <div class="ql-panel-head has-tip" data-tip-key="ql_tip_di_l5" data-tip-tap="1"><span>CONSERVATIVE DECISION POLICY &amp; EVIDENCE <span class="tip-hint">ⓘ</span></span><span class="badge ${decision.verdict === "BET" ? "b-smash" : (decision.verdict === "WATCH" ? "b-gold" : "b-pass")}">${decision.verdict}</span></div>
              <div class="ql-reason-list">
                ${decision.reasons.map(r => `
                  <div class="ql-reason-item ${r.ok ? "is-ok" : "is-warn"}">
                    <span class="mono" style="font-weight:800;">[${esc(r.code)}]</span> ${esc(r.text)}
                  </div>
                `).join("")}
              </div>
              ${(decision.supporting || decision.contradicting || decision.unresolved) ? `
                <div class="ql-evidence-grid">
                  <div class="ql-ev-col"><strong>Supporting</strong>${(decision.supporting && decision.supporting.length) ? decision.supporting.map(s => `<div>+ ${esc(s)}</div>`).join("") : `<div style="color:var(--text-3);">None</div>`}</div>
                  <div class="ql-ev-col"><strong>Contradicting</strong>${(decision.contradicting && decision.contradicting.length) ? decision.contradicting.map(s => `<div>- ${esc(s)}</div>`).join("") : `<div style="color:var(--text-3);">None</div>`}</div>
                  <div class="ql-ev-col"><strong>Unresolved / Uncert.</strong>${(decision.unresolved && decision.unresolved.length) ? decision.unresolved.map(s => `<div>? ${esc(s)}</div>`).join("") : `<div style="color:var(--text-3);">Clean</div>`}</div>
                </div>
              ` : ""}
              <div class="mono" style="font-size:10px; color:var(--gold); margin-top:7px; padding-top:6px; border-top:1px solid #2b2b2b;">
                <strong>What Would Change This Decision:</strong> ${esc(decision.flipConditions.join(" "))}
              </div>
            </div>
          </div>

          ${recon ? renderReconciliationTableHTML(recon) : ""}
          ${renderSignalWaterfallHTML(wf, pickHome, isUnder, mk === "total" ? "total" : "spread")}
          ${forensicHTML}
          ${renderLivingMetaGateShadowCard()}
        </div>
      </div>
    `;
  }

  // =========================================================================
  // 10. DOM MOUNTING & APP INTEGRATION
  // =========================================================================
  function mountViews() {
    const mainWrap = document.querySelector("main.main-wrap");
    if (!mainWrap) return;
    const footer = mainWrap.querySelector("footer.app-footer");

    const sections = [
      { id: "view-prob_explorer", rootId: "ql-prob-root" },
      { id: "view-scenario_lab", rootId: "ql-scenario-root" },
      { id: "view-decision_inspector", rootId: "ql-decision-root" }
    ];
    sections.forEach(s => {
      if (document.getElementById(s.id)) return;
      const sec = document.createElement("section");
      sec.className = "view-section";
      sec.id = s.id;
      sec.innerHTML = `<div id="${s.rootId}" class="ql-shell"><div class="empty-state">Loading DixPix Quantitative Suite...</div></div>`;
      if (footer) mainWrap.insertBefore(sec, footer);
      else mainWrap.appendChild(sec);
    });
  }

  function syncMobileQuantNav(viewName) {
    document.querySelectorAll("#mobile-quant-bar .mob-ql-btn").forEach(btn => {
      btn.classList.toggle("active", btn.getAttribute("data-view") === viewName);
    });
  }

  function injectDossierReceiptAuditBar() {
    const drawer = document.getElementById("dossier-drawer");
    const foot = document.getElementById("dossier-drawer-foot");
    const titleEl = document.getElementById("dossier-drawer-title");
    if (!drawer || !foot || !drawer.classList.contains("open")) return;
    const titleTxt = String((titleEl && titleEl.textContent) || "");
    const mMatchup = titleTxt.match(/([A-Z0-9&'.]{2,8})\s*@\s*([A-Z0-9&'.]{2,8})/i);
    if (!mMatchup) return;
    const ac = normAbbr(mMatchup[1]);
    const hc = normAbbr(mMatchup[2]);
    const sig = `${ac}@${hc}`;
    const existing = document.getElementById("ql-dossier-audit-bar");
    if (existing && existing.getAttribute("data-sig") === sig) return;
    if (existing) existing.remove();

    const ledgerPool = buildUnifiedLedgerReceipts();
    const activePool = buildUnifiedActiveGames();
    const hitLed = ledgerPool.find(x => normAbbr(x.awayTeam) === ac && normAbbr(x.homeTeam) === hc);
    const hitAct = activePool.find(x => normAbbr(x.awayTeam) === ac && normAbbr(x.homeTeam) === hc);
    const hit = hitLed || hitAct;
    if (!hit) return;

    const act = parseActualFinalScore(hit);
    const bar = document.createElement("div");
    bar.id = "ql-dossier-audit-bar";
    bar.className = "ql-dossier-audit-bar";
    bar.setAttribute("data-sig", sig);
    bar.innerHTML = `
      <span class="mono" style="font-size:10px; font-weight:800; color:var(--gold);">${act.hasFinal ? "RECEIPT SELF-AUDIT:" : "QUANT LAB:"}</span>
      <div class="chip-group">
        <button type="button" class="chip" style="padding:2px 7px; font-size:10px;" onclick="window.DixPixQuantLab.openGameIn('prob_explorer', '${esc(hit.key)}', 'spread', '${hit.source}')">Prob</button>
        <button type="button" class="chip active-gold" style="padding:2px 7px; font-size:10px;" onclick="window.DixPixQuantLab.openGameIn('scenario_lab', '${esc(hit.key)}', 'spread', '${hit.source}', ${act.hasFinal ? "true" : "false"})">${act.hasFinal ? "Scenario (Snap Final)" : "Scenario"}</button>
        <button type="button" class="chip" style="padding:2px 7px; font-size:10px;" onclick="window.DixPixQuantLab.openGameIn('decision_inspector', '${esc(hit.key)}', 'spread', '${hit.source}')">Inspector</button>
      </div>
    `;
    foot.insertBefore(bar, foot.firstChild);
  }

  function observeDossierDrawer() {
    const drawer = document.getElementById("dossier-drawer");
    if (!drawer || drawer._qlObserved) return;
    drawer._qlObserved = true;
    const mo = new MutationObserver(() => {
      if (drawer.classList.contains("open")) {
        hydrateData(false).then(injectDossierReceiptAuditBar);
      }
    });
    mo.observe(drawer, { attributes: true, attributeFilter: ["class"], childList: true, subtree: true });
  }

  function wrapNavigation() {
    if (typeof root.setAppView === "function" && !root._qlWrappedView) {
      root._qlWrappedView = true;
      const origSetView = root.setAppView;
      root.setAppView = function (viewName) {
        origSetView.apply(this, arguments);
        syncMobileQuantNav(viewName);
        const isQl = (viewName === "prob_explorer" || viewName === "scenario_lab" || viewName === "decision_inspector");
        if (isQl) {
          const pBar = document.getElementById("picks-filter-bar");
          const hBar = document.getElementById("hoops-filter-bar");
          if (pBar) pBar.style.display = "none";
          if (hBar) hBar.style.display = "none";
          if (typeof window !== "undefined" && window.innerWidth <= 768) {
            try { window.scrollTo({ top: 0, behavior: "auto" }); } catch (_) {}
          }
          hydrateData(false).then(() => {
            if (viewName === "prob_explorer") renderProbExplorer();
            else if (viewName === "scenario_lab") renderScenarioLab();
            else if (viewName === "decision_inspector") renderDecisionInspector();
          });
        }
      };
    }
  }

  // =========================================================================
  // 11. PUBLIC CONTROLLER API (rAF-THROTTLED LIVE SLIDER PATCHING!)
  // =========================================================================
  function scheduleProbPatch() {
    if (QLState.probRafPending) return;
    QLState.probRafPending = true;
    requestAnimationFrame(() => {
      QLState.probRafPending = false;
      patchProbExplorerLive();
    });
  }

  function scheduleScenarioPatch() {
    if (QLState.scRafPending) return;
    QLState.scRafPending = true;
    requestAnimationFrame(() => {
      QLState.scRafPending = false;
      patchScenarioLabLive();
    });
  }

  root.DixPixQuantLab = {
    version: "v2.2_phase3_1_remediated",
    simulateJointGame,
    computeLiveCalibration,
    evaluateLayer5Decision,
    openGameIn(viewName, keyOrId, marketHint = "spread", sourceHint = "ACTIVE", autoSnapFinal = false) {
      hydrateData(false).then(() => {
        let resolvedKey = keyOrId;
        if (keyOrId && !String(keyOrId).includes(":")) {
          const pool = (sourceHint === "LEDGER") ? buildUnifiedLedgerReceipts() : buildUnifiedActiveGames();
          const hit = pool.find(x => x.gameId === keyOrId);
          if (hit) resolvedKey = hit.key;
        }
        const isLed = (sourceHint === "LEDGER" || String(resolvedKey || "").startsWith("LEDGER:"));
        const src = isLed ? "LEDGER" : "ACTIVE";
        QLState.probSource = src;
        QLState.scSource = src;
        QLState.diSource = src;
        QLState.sportFilter = "ALL";
        QLState.scSport = "ALL";
        QLState.diSport = "ALL";
        QLState.probSearch = "";
        QLState.scSearch = "";
        QLState.diSearch = "";

        if (resolvedKey) {
          QLState.selectedGameKey = resolvedKey;
          QLState.scGameKey = resolvedKey;
          QLState.sc = null;
          QLState.probSpreadLine = null;
          QLState.probTotalLine = null;
          QLState.probSpreadSide = "MODEL";
          QLState.diSelectedId = resolvedKey;
        }
        if (marketHint) QLState.diMarket = marketHint;
        if (typeof root.closeAllOverlays === "function") root.closeAllOverlays();
        if (typeof root.setAppView === "function") root.setAppView(viewName);
        if (autoSnapFinal && viewName === "scenario_lab") {
          setTimeout(() => { root.DixPixQuantLab.snapScenarioToActual(); }, 40);
        }
      });
    },
    setProbSource(src) { QLState.probSource = src; QLState.selectedGameKey = null; QLState.probSpreadLine = null; QLState.probTotalLine = null; QLState.probSpreadSide = "MODEL"; renderProbExplorer(); },
    setProbSport(s) { QLState.sportFilter = s; QLState.selectedGameKey = null; QLState.probSpreadLine = null; QLState.probTotalLine = null; QLState.probSpreadSide = "MODEL"; renderProbExplorer(); },
    setProbSearch(v) { QLState.probSearch = String(v || ""); QLState.selectedGameKey = null; QLState.probSpreadSide = "MODEL"; renderProbExplorer(); },
    selectProbGame(k) { QLState.selectedGameKey = k; QLState.probSpreadLine = null; QLState.probTotalLine = null; QLState.probSpreadSide = "MODEL"; renderProbExplorer(); },
    setProbSpreadSide(side) { QLState.probSpreadSide = (side === "HOME" || side === "AWAY") ? side : "MODEL"; renderProbExplorer(); },
    setProbSpread(v) { QLState.probSpreadLine = parseFloat(v); scheduleProbPatch(); },
    setProbSpreadOdds(v) {
      const g = QLState.probGameCache;
      if (!g) return;
      const n = parseInt(v, 10);
      const ovKey = `${g.key}:spread`;
      if (Number.isFinite(n) && Math.abs(n) >= 100) QLState.userOddsOverrides[ovKey] = n;
      else delete QLState.userOddsOverrides[ovKey];
      scheduleProbPatch();
    },
    setProbTotal(v) { QLState.probTotalLine = parseFloat(v); scheduleProbPatch(); },
    setProbTotalOdds(v) {
      const g = QLState.probGameCache;
      if (!g) return;
      const n = parseInt(v, 10);
      const ovKey = `${g.key}:total`;
      if (Number.isFinite(n) && Math.abs(n) >= 100) QLState.userOddsOverrides[ovKey] = n;
      else delete QLState.userOddsOverrides[ovKey];
      scheduleProbPatch();
    },
    restoreProbOdds(mkt) {
      const g = QLState.probGameCache;
      if (!g) return;
      delete QLState.userOddsOverrides[`${g.key}:${mkt}`];
      renderProbExplorer();
    },
    setProbTotalDir(d) { QLState.probTotalDir = (d === "U") ? "U" : "O"; renderProbExplorer(); },
    setProbTotalViz(mode) { QLState.probTotalViz = (mode === "strip1d" || mode === "hist_fixed") ? mode : "heatmap2d"; patchProbExplorerLive(); },
    setProbTotalHmPalette(pal) { QLState.probTotalHmPalette = (pal === "ou") ? "ou" : "thermal"; patchProbExplorerLive(); },
    toggleProbTotalHmSpread() { QLState.probTotalHmSpread = !QLState.probTotalHmSpread; patchProbExplorerLive(); },
    setCalFilter(kind, val) {
      if (kind === "sport") QLState.calSport = val;
      else if (kind === "market") QLState.calMarket = val;
      else if (kind === "cohort") QLState.calCohort = val;
      else if (kind === "version") QLState.calVersion = val;
      renderProbExplorer();
    },

    setScSource(src) { QLState.scSource = src; QLState.scGameKey = null; QLState.sc = null; renderScenarioLab(); },
    setScSport(s) { QLState.scSport = s; QLState.scGameKey = null; QLState.sc = null; renderScenarioLab(); },
    setScSearch(v) { QLState.scSearch = String(v || ""); QLState.scGameKey = null; QLState.sc = null; renderScenarioLab(); },
    selectScenarioGame(k) { QLState.scGameKey = k; QLState.sc = null; renderScenarioLab(); },
    snapScenarioToActual() {
      const pool = getSelectablePoolForScenario();
      const g = pool.find(x => x.key === QLState.scGameKey) || QLState.scGameCache;
      if (!g) return;
      const actual = parseActualFinalScore(g);
      if (!actual.hasFinal) return;
      const baseSc = defaultScenarioForGame(g);
      const C = getCanonical();
      const auth = C ? C.resolveAuthoritativeSportOutput(g) : null;
      const baseFairSp = auth ? auth.fairHomeSpread : g.fairHomeSpread;
      const baseFairTot = auth ? auth.fairTotal : g.fairTotal;
      baseSc.spreadOverride = Number((actual.actualHomeSpread - baseFairSp).toFixed(2));
      baseSc.totalOverride = Number((actual.actualTotal - baseFairTot).toFixed(1));
      baseSc.snappedActual = true;
      QLState.sc = baseSc;
      if (!QLState.boxCache[g.key] && !QLState.boxPending[g.key]) {
        ensureEspnBoxScore(g, () => {
          if (QLState.scGameKey === g.key) renderScenarioLab();
        });
      }
      renderScenarioLab();
    },
    syncActiveBoxScore(explicitKey) {
      const allItems = buildUnifiedLedgerReceipts().concat(buildUnifiedActiveGames());
      const g = (explicitKey && allItems.find(x => x.key === explicitKey))
        || QLState.scGameCache
        || allItems.find(x => x.key === QLState.diSelectedId);
      if (!g) return;
      delete QLState.boxCache[g.key];
      try { sessionStorage.removeItem(`dixpix_espn_box_v1:${g.key}`); } catch (_) {}
      ensureEspnBoxScore(g, () => {
        if (QLState.scGameKey === g.key) renderScenarioLab();
        if (QLState.diSelectedId === g.key) renderDecisionInspector();
      });
      if (QLState.scGameKey === g.key) renderScenarioLab();
      if (QLState.diSelectedId === g.key) renderDecisionInspector();
    },
    updateSc(field, val) {
      if (!QLState.sc) return;
      QLState.sc.snappedActual = false;
      if (field === "isDome") QLState.sc.isDome = Boolean(val);
      else if (field === "sightline") QLState.sc.sightline = String(val);
      else QLState.sc[field] = parseFloat(val) || 0;
      scheduleScenarioPatch();
    },
    toggleExpFlag(flag) { if (!QLState.sc) return; QLState.sc[flag] = !QLState.sc[flag]; renderScenarioLab(); },
    applyExpPreset(mode) {
      if (!QLState.sc) return;
      const on = (mode === "full");
      QLState.sc.expPhiOn = on; QLState.sc.expFibOn = on; QLState.sc.expPlattOn = on;
      renderScenarioLab();
    },
    resetScenario() { QLState.sc = null; renderScenarioLab(); },
    saveCurrentScenario() {
      const pool = getSelectablePoolForScenario();
      const g = pool.find(x => x.key === QLState.scGameKey);
      if (!g || !QLState.sc) return;
      const name = prompt("Name this scenario:", `${g.matchup} Scenario #${QLState.savedScenarios.length + 1}`);
      if (!name) return;
      const ev = evaluateScenarioState(g, QLState.sc);
      QLState.savedScenarios.unshift({
        id: `sc_${Date.now()}`,
        name: String(name).trim().slice(0, 48),
        gameKey: g.key,
        savedAt: new Date().toISOString(),
        params: Object.assign({}, QLState.sc),
        summary: { scenHomeSpread: ev.scenHomeSpread, scenTotal: ev.scenTotal, verdict: ev.verdict }
      });
      persistSavedScenarios();
      renderScenarioLab();
    },
    loadScenario(id) {
      const sv = QLState.savedScenarios.find(x => x.id === id);
      if (!sv) return;
      QLState.scGameKey = sv.gameKey;
      QLState.sc = Object.assign({}, sv.params);
      renderScenarioLab();
    },
    deleteScenario(id) {
      QLState.savedScenarios = QLState.savedScenarios.filter(x => x.id !== id);
      persistSavedScenarios();
      renderScenarioLab();
    },
    exportScenarioJson() {
      const pool = getSelectablePoolForScenario();
      const g = pool.find(x => x.key === QLState.scGameKey);
      if (!g || !QLState.sc) return;
      const ev = evaluateScenarioState(g, QLState.sc);
      const blob = new Blob([JSON.stringify({ game: g.matchup, sport: g.sport, scenario_params: QLState.sc, result: { spread: ev.scenHomeSpread, total: ev.scenTotal, home_win_pct: ev.sim.homeWinPct, spread_ev_pct: ev.spEv.evPct, total_ev_pct: ev.totEv.evPct, verdict: ev.verdict } }, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = `dixpix_scenario_${g.gameId}.json`;
      a.click();
    },

    setDiSource(src) { QLState.diSource = src; QLState.diSelectedId = null; renderDecisionInspector(); },
    setDiSport(s) { QLState.diSport = s; QLState.diSelectedId = null; renderDecisionInspector(); },
    setDiMarket(m) { QLState.diMarket = m; renderDecisionInspector(); },
    setDiSearch(v) { QLState.diSearch = String(v || ""); renderDecisionInspector(); },
    selectDiItem(k) { QLState.diSelectedId = k; renderDecisionInspector(); }
  };

  function boot() {
    loadSavedScenarios();
    registerStaticQuantTips();
    mountViews();
    wrapNavigation();
    observeDossierDrawer();
    hydrateData(false);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})(typeof window !== "undefined" ? window : globalThis);
