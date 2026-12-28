/**
 * DIXPIX — UNIVERSAL CARD & BADGE EXPLAINER POPOVERS (v4.3 — ZERO-EMOJI WIN98 MATTE + CBB v338 TOOLTIPS + WHY LOCKED IN BALLS DEEP + TRI-ENGINE v253.5/v1.2.0/v338.0 VERIFIED STATS + WHY THE PICK RECEIPT BRIDGE + LIVE DIAMOND/STORM/WIDE-GAP PROOF + NON-CFP BOWL GUARD FIX + DESKTOP CLICK-TO-EXPLAIN + BACKTEST % + AUTO-COMPUTED LIVE SEASON % ACROSS NFL v253.2 / NCAA v1.1 LCD 61-71% / CBB v337.2 + ZERO-EMOJI WIN97 + COMBINATORIC ANCHOR RR/PATENT/YANKEE/L15/L31/HEINZ + ZERO-EMOJI WIN97 SKIN LOCK + ROSTER TXN TOOLTIPS + UNIFIED 6-PACK + KICKER P3 & ST TOOLTIPS + SHARED DATA STORE + TEAM_TELEMETRY FIX + v337 CBB BADGES)
 * Drop-in companion module for NFL, NCAA FBS, and Men's CBB (NCAAB).
 *  - Adds CBB-style "WHY [PICK]?" Win97 hover popups to Football market cells & pick rows.
 *  - Explains WHY every badge & weather/venue pill fired across Football + CBB with live metrics.
 *  - Respects native [data-tip-key] elements and never stacks two popups at once.
 */
(function () {
  "use strict";

  const FB_CACHE = { games: [], fetchedAt: 0 };
  const HOOPS_CACHE = { games: [], fetchedAt: 0 };
  let popEl = null;
  let activeEl = null;

  // =========================================================================
  // 1. INJECT COMPACT STYLES (REUSES WIN97 .dp-popover CHROME)
  // =========================================================================
  function injectStyles() {
    if (document.getElementById("dp-badge-tip-style")) return;
    const st = document.createElement("style");
    st.id = "dp-badge-tip-style";
    st.textContent = `
      .badge, .weather-pill { cursor: help; }
      #dp-badge-popover {
        position: fixed;
        z-index: 99999;
        width: min(355px, calc(100vw - 24px));
        padding: 11px 13px;
        pointer-events: none;
        display: none;
        line-height: 1.45;
      }
      #dp-badge-popover.show { display: block; }
      #dp-badge-popover .dp-pop-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        font-family: var(--font-mono, monospace);
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.03em;
        text-transform: uppercase;
      }
      #dp-badge-popover .dp-pop-why {
        font-size: 11.5px;
        color: var(--text-2, #9ba3b8);
        margin: 0 0 8px 0;
        line-height: 1.45;
      }
      #dp-badge-popover .dp-pop-rows {
        border-top: 1px solid var(--border, #232734);
        padding-top: 7px;
        display: flex;
        flex-direction: column;
        gap: 5px;
      }
      #dp-badge-popover .dp-pop-row {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        gap: 10px;
        font-family: var(--font-mono, monospace);
        font-size: 11px;
      }
      #dp-badge-popover .dp-pop-row span {
        color: var(--text-3, #646d85);
        flex-shrink: 0;
      }
      #dp-badge-popover .dp-pop-row strong {
        color: var(--text-1, #f4f6fb);
        text-align: right;
        font-weight: 700;
      }
      /* Prevent double-popup overlap when hovering a badge inside a native [data-tip-key] card */
      body.dp-badge-tip-open .dp-popover:not(#dp-badge-popover) {
        display: none !important;
      }
    `;
    document.head.appendChild(st);
  }

  function ensurePopover() {
    if (popEl) return popEl;
    popEl = document.createElement("div");
    popEl.id = "dp-badge-popover";
    popEl.className = "dp-popover";
    document.body.appendChild(popEl);
    return popEl;
  }

  // =========================================================================
  // 2. LIVE DATA BRIDGE (AppState + CACHED data.json & hoops_data.json)
  // =========================================================================
  function refreshCaches() {
    try {
      if (typeof AppState !== "undefined" && AppState.rawPayload && Array.isArray(AppState.rawPayload.games)) {
        FB_CACHE.games = AppState.rawPayload.games;
        FB_CACHE.fetchedAt = Date.now();
      }
      if (typeof HoopsState !== "undefined" && HoopsState.rawPayload && Array.isArray(HoopsState.rawPayload.games)) {
        HOOPS_CACHE.games = HoopsState.rawPayload.games;
        HOOPS_CACHE.fetchedAt = Date.now();
      }
    } catch (e) {}
  }

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmtSigned(n, dec) {
    const v = Number(n);
    if (!isFinite(v)) return "--";
    return (v > 0 ? "+" : "") + v.toFixed(dec == null ? 1 : dec);
  }

  function row(label, val, color) {
    if (val === undefined || val === null || val === "") return "";
    const style = color ? ` style="color:${color};"` : "";
    return `<div class="dp-pop-row"><span>${esc(label)}</span><strong${style}>${esc(val)}</strong></div>`;
  }

  function cleanCode(s) {
    return String(s || "")
      .replace(/#\d+\s*/g, "")
      .trim()
      .toUpperCase();
  }

  function getActiveMode() {
    try {
      if (typeof AppState !== "undefined" && AppState.activeMode) return AppState.activeMode;
    } catch (e) {}
    if (document.querySelector(".mode-btn.active-dv")) return "davinci";
    if (document.querySelector(".mode-btn.active-bd")) return "balls_deep";
    return "tip";
  }


  // =========================================================================
  // 2B. VERIFIED BACKTEST % REGISTRY & AUTO-COMPUTED LIVE SEASON % ENGINE
  // =========================================================================
  const BADGE_BACKTEST_STATS = {
    // --- NFL (v253.0 / v253.2 Snap Era 2015-2026 & 20-Yr OOS) ---
    "NFL:BLUE_MOON_DOG":      { bt: "64.8% Raw (58.3% EB) · 79.8% +6 Alt", alt: "Holdout 23-26: 74.1% (10/12 yrs)" },
    "NFL:DIAMOND_SPREAD":     { bt: "62.0% Raw (58.7% EB) · 78.6% +6 Alt", alt: "116-71 Snap Era (+18.4% ROI)" },
    "NFL:SNIPESHOT_SPREAD":   { bt: "60.8% Raw (58.8% EB) · 78.0% +6 Alt", alt: "191-123 Snap / 55.6% 20-Yr" },
    "NFL:DIAMOND_TOTAL":      { bt: "59.2% Raw (57.3% EB) · 72.2% +4 Safe", alt: "Holdout 23-26: 63.9%" },
    "NFL:WIND_UNDER":         { bt: "65.0% Raw (57.1% EB) · 73.5% Safe", alt: "39-21 Snap Era (+24.1% ROI)" },
    "NFL:SNIPESHOT_TOTAL":    { bt: "57.9% Raw (56.9% EB) · 69.6% +4 Safe", alt: "256-186 Snap / 56.4% 20-Yr" },
    "NFL:RAW_DOG_ML":         { bt: "65.4% High-Conf (+49.9% ROI) · 55.0% R4", alt: "Clean Portfolio: 58.3% (+12.9% ROI)" },
    "NFL:ANCHOR":             { bt: "74.9% Snap (149-50) · 74.2% 20-Yr", alt: "Avg -255 (+4.8% ROI · Parlay Anchor)" },
    "NFL:SMASH":              { bt: "57.2% Full · 57.0% Snap · 55.3% HO", alt: "v253.5 Pruned (+125.7u Full / +13.6u HO)" },
    "NFL:MENAGE":             { bt: "Top-3 Weekly EV Core (Thu Lock)", alt: "Spread 60.8% / Total 57.9% Pool" },
    "NFL:FLEX":               { bt: "6-Pack Flex #4-#6 (Thu Lock)", alt: "Balanced Spread + Total Pool" },
    "NFL:TEASE":              { bt: "Coin-Flip Buffer (~50-52% Raw)", alt: "Skipped (Below -110 52.4% BE)" },
    "NFL:LEAN":               { bt: "Directional Lean (1.0+ pt NFL)", alt: "Below SMASH Gate (Watch/Teaser)" },
    "NFL:PASS":               { bt: "<= -19.0% EV Public Trap", alt: "Fade Pool / Grenades Dodged" },
    "NFL:DIVERGENCE":         { bt: "Quarantined (>6.5 pt NFL Cap)", alt: "Excluded from SMASH & 6-Pack" },

    // --- NCAA FBS (v1.1 23-Year Zero-Leakage LCD Discovery: 17,795 Spreads) ---
    "NCAA:DIAMOND_HOT_DOG":          { bt: "69.4% Raw (64.5% EB) · 79.2% +6 Alt", alt: "Post-NIL 71.0% (Short <=7: 70.4%/72.9%)" },
    "NCAA:DIAMOND_EARLY_BIG_DOG":    { bt: "69.2% Raw (63.5% EB) · 77.1% +6 Alt", alt: "108-48 (Pre 69.9% / Post 66.7%)" },
    "NCAA:DIAMOND_UNRK_ROAD_DOG":    { bt: "63.5% Raw (61.1% EB) · 75.2% +6 Alt", alt: "186-107 · C8>=2/C4>=4: 65.7% (81.4% Post Alt)" },
    "NCAA:DIAMOND_CORE_SHORT_DOG":   { bt: "64.7% Raw (60.5% EB) · 76.1% +6 Alt", alt: "99-54 (Pre 62.5% / Post 70.7%)" },
    "NCAA:DIAMOND_TRENCH_SHORT_DOG": { bt: "63.5% Raw (60.2% EB) · 76.0% +6 Alt", alt: "120-69 (Pre 63.2% / Post 64.1%)" },
    "NCAA:SNIPESHOT_TRENCH_DOG":     { bt: "61.4% Raw (60.2% EB) · 75.6% +6 Alt", alt: "316-199 (Pre 60.3% / Post 64.0%)" },
    "NCAA:SNIPESHOT_4PILLAR_DOG":    { bt: "62.4% Raw (60.0% EB) · 74.0% +6 Alt", alt: "161-97 (20/22 Prof Yrs · 62.5% Post)" },
    "NCAA:SNIPESHOT_UNRK_SHORT_DOG": { bt: "61.2% Raw (59.8% EB) · 77.8% +6 Alt", alt: "262-166 (18/22 Prof Yrs)" },
    "NCAA:ROAD_RAW_DOG_ML":          { bt: "66.7% SU (30-15 · +41.5% est ROI)", alt: "Pre 70.8% / Post 61.9% SU" },
    "NCAA:SHORT_RAW_DOG_ML":         { bt: "60.5% SU (133-87 · +29.4% est ROI)", alt: "Conf Flip: 61.8% SU (66.7% Post-NIL)" },
    "NCAA:EARLY_W1_4_TOTAL":         { bt: "60.1% Raw (+14.7% ROI) · 72.5% +4 Safe", alt: "140-93 (60.0% Excl-55.5)" },
    "NCAA:WIDE_GAP_TOTAL":           { bt: "55.1% Raw (+5.2% ROI) · 65.7% +4 Safe", alt: "320-264 Excl-55.5" },
    "NCAA:SNIPESHOT_TOTAL":          { bt: "54.1% Over / 54.0% Z7+ Under", alt: "64.4% +4.0 Safe Settlement" },
    "NCAA:ANCHOR":                   { bt: "Non-NY6 Calibrated Fav (-350..-181)", alt: "k_ML=0.105 · Parlay Anchor Leg" },
    "NCAA:SMASH":                    { bt: "58.4% Full · 59.5% Post-NIL · 59.4% HO", alt: "v1.2.0 Pruned (65.0% Spread / 57.4% Tot)" },
    "NCAA:NY6_CFP_GUARD":            { bt: "40.9% Historical Trap (-22.0% ROI)", alt: "38-55 Reason for Quarantine" },
    "NCAA:BOWL_DOG_GUARD":           { bt: "37.9% SU Trap (33-54 Non-CFP)", alt: "Portal / HC / QB1 Attrition Guard" },
    "NCAA:TEASE":                    { bt: "Non-LCD Spot (Below 61% Gate)", alt: "Skipped from Core SMASH" },
    "NCAA:LEAN":                     { bt: "Directional Lean (1.75+ pt NCAA)", alt: "Below 61%+ LCD SMASH Gate" },
    "NCAA:PASS":                     { bt: "<= -19.0% EV Public Trap", alt: "Fade Pool / Grenades Dodged" },
    "NCAA:DIVERGENCE":               { bt: "Quarantined (>6.0 T25 / >8.5 Unrk)", alt: "Excluded from SMASH & 6-Pack" },

    // --- MEN'S CBB (v335.2-v337.2: 2,419 Reg + 1,763 5-Yr Postseason Games) ---
    "NCAAB:TIER_A_X7":        { bt: "63.0% Reg · 73.3% March · 74.8%/86.7% Alt", alt: "58-34 Reg (+18.7u) / 11-2-2BB March" },
    "NCAAB:TIER_B_X10":       { bt: "56.0% Reg · 62.5% March · 67.9% Alt", alt: "P1 Elite (A+B): 61.4% Reg / 67.7% March" },
    "NCAAB:P1_ELITE":         { bt: "61.4% Reg (124-78) · 67.7% March", alt: "71.4% Reg / 77.4% March +4.5 Alt" },
    "NCAAB:TIER_C_X1":        { bt: "53.9% Conf · 62.5% March · 75.0% March Alt", alt: "Off in Conf Tourneys" },
    "NCAAB:TIER_D_X2":        { bt: "53.0% Reg (123-109) · 63.8% Alt", alt: "Off in Postseason" },
    "NCAAB:TIER_E_X5":        { bt: "51.9% Str · 69.4% +4.5 Alt (+7.0% ROI)", alt: "Off in Postseason" },
    "NCAAB:DOME_UNDER":       { bt: "80.0% March (8-2) · 90.0% Safe Alt", alt: "+52.7% Straight / +41.4% Alt ROI" },
    "NCAAB:ZONE7_UNDER":      { bt: "57.5% Reg (23-17) · 67.5% Safe Alt", alt: "+9.8% Straight / +6.1% Alt ROI" },
    "NCAAB:SLOW_GRIND_UNDER": { bt: "55.3% Reg · 65.6% March · 61.4% ConfT", alt: "70.0% Postseason / 81.2% March Safe" },
    "NCAAB:MENAGE":           { bt: "56.0% Reg · 57.0% March · 70.1% Alt", alt: "Top-3 Daily Convergence Core" },
    "NCAAB:FLEX":             { bt: "57.6% 6-Pack Reg · 56.0% March", alt: "67.8% Reg / 68.1% March Cushion" },
    "NCAAB:RAW_DOG_ML":       { bt: "Calibrated k_ML=0.140 (>=58.7% SMASH)", alt: "70.3% ML Winners (2,420g OOS)" },
    "NCAAB:SMASH":            { bt: "57.5% Full · 58.7% Conf Mature (3/3m)", alt: "v338.0 Pruned (65.4% X7 / 60.0% Totals)" },
    "NCAAB:HOT_STREAK_VETO":  { bt: "48.8% Reg / 46.8% March (Blocked)", alt: "Hard Anti-Chalk Protection" },
    "NCAAB:REVERSE_STEAM":    { bt: "Blind-Spot Guard (>=-2.0pt Move)", alt: "Protects Unreported Scratches" },
    "NCAAB:TEASE":            { bt: "52.5% Coin-Flip Buffer (Skipped)", alt: "Below Block 3 SMASH Gates" },
    "NCAAB:PASS":             { bt: "<= -19.0% EV / Vetoed Trap", alt: "Avoid / Grenades Dodged" },
    "NCAAB:DIVERGENCE":       { bt: "Quarantined (>6.5 T25 / >8.5 Unrk)", alt: "Unrated & Buy-Game Guard" }
  };

  function parseLedgerWkNum(entry) {
    const raw = (entry && (entry.week || entry.week_label)) || "";
    const s = String(raw).toLowerCase();
    if (s.includes("wild")) return 19;
    if (s.includes("div")) return 20;
    if (s.includes("conf")) return 21;
    if (s.includes("super")) return 22;
    const m = s.match(/(\d+)/);
    return m ? parseInt(m[1], 10) : 14;
  }

  function computeLiveBadgeRecord(sport, league, badgeKey) {
    try {
      const isHoops = (sport === "ncaab" || league === "NCAAB");
      const rawEntries = isHoops
        ? (typeof HoopsState !== "undefined" && HoopsState.rawPayload && HoopsState.rawPayload.historical_ledger && HoopsState.rawPayload.historical_ledger.entries)
        : (typeof AppState !== "undefined" && AppState.rawPayload && AppState.rawPayload.historical_ledger && AppState.rawPayload.historical_ledger.entries);
      if (!rawEntries || typeof rawEntries !== "object") return null;

      let w = 0, l = 0, bb = 0, altW = 0, altN = 0;
      const tallyRes = (res, altRes) => {
        if (res === "HIT" || res === "WIN") w++;
        else if (res === "BLUE_BALLS") bb++;
        else if (res === "MISS" || res === "LOSS") l++;
        else return;
        if (altRes === "HIT" || altRes === "WIN") { altW++; altN++; }
        else if (altRes === "MISS" || altRes === "BLUE_BALLS" || altRes === "LOSS") { altN++; }
      };

      const targetLg = isHoops ? "NCAAB" : (league === "NCAA" ? "NCAA" : "NFL");
      Object.values(rawEntries).forEach((e) => {
        if (!e) return;
        if (!isHoops) {
          const eLg = String(e.league || "NFL").toUpperCase();
          if (eLg !== targetLg) return;
          if (parseLedgerWkNum(e) < 14) return;
        }
        const sr = e.spread_record || null;
        const tr = e.total_record || null;
        const mr = e.ml_record || null;

        const checkRec = (rec, mkt) => {
          if (!rec) return;
          const res = rec.result_tip || rec.result || "";
          if (!["HIT", "MISS", "BLUE_BALLS", "WIN", "LOSS"].includes(res)) return;
          const altRes = rec.result_key_alt || rec.result_safe_total || rec.result_floor || "";
          const ct = String(rec.conv_tier || "").toUpperCase();
          const cl = String(rec.conv_label || "").toUpperCase();
          const tb = String(rec.tier_badge || rec.tip_badge || "").toUpperCase();
          const slot = String(rec.flagship_slot || "").toUpperCase();
          const isDia = Boolean(rec.is_diamond);

          let hit = false;
          if (badgeKey === "SMASH") hit = (tb === "SMASH" && mkt !== "ML");
          else if (badgeKey === "TEASE" || badgeKey === "LEAN") hit = (tb === "TOO_CLOSE" && mkt !== "ML");
          else if (badgeKey === "PASS") hit = (tb === "PASS" && mkt !== "ML");
          else if (badgeKey === "DIVERGENCE") hit = (tb === "DIVERGENCE" || Boolean(rec.divergence_quarantined));
          else if (badgeKey === "MENAGE") hit = slot.includes("MÉNAGE") || slot.includes("MENAGE");
          else if (badgeKey === "FLEX") hit = Boolean(slot);
          else if (badgeKey === "ANCHOR") hit = (mkt === "ML" && Boolean(rec.is_fav_anchor || rec.is_rr_anchor));
          else if (badgeKey === "RAW_DOG_ML" || badgeKey === "SHORT_RAW_DOG_ML" || badgeKey === "ROAD_RAW_DOG_ML") {
            hit = (mkt === "ML" && Boolean(rec.is_upset_pick || (rec.is_underdog && Number(rec.tip_win_pct || 0) > 50)));
          }
          else if (badgeKey === "BLUE_MOON_DOG") hit = (mkt === "SPREAD" && (ct.includes("BLUE_MOON") || cl.includes("BLUE MOON")));
          else if (badgeKey === "DIAMOND_SPREAD") hit = (mkt === "SPREAD" && (isDia || cl.includes("DIAMOND")));
          else if (badgeKey === "SNIPESHOT_SPREAD") hit = (mkt === "SPREAD" && tb === "SMASH");
          else if (badgeKey === "DIAMOND_TOTAL") hit = (mkt === "TOTAL" && (isDia || cl.includes("DIAMOND")));
          else if (badgeKey === "WIND_UNDER") hit = (mkt === "TOTAL" && (ct.includes("WIND") || cl.includes("WIND")));
          else if (badgeKey === "SNIPESHOT_TOTAL" || badgeKey === "EARLY_W1_4_TOTAL" || badgeKey === "WIDE_GAP_TOTAL") {
            hit = (mkt === "TOTAL" && tb === "SMASH" && (badgeKey === "SNIPESHOT_TOTAL" || ct.includes(badgeKey.split("_")[0]) || cl.includes(badgeKey === "EARLY_W1_4_TOTAL" ? "W1-4" : "WIDE")));
          }
          else if (badgeKey.startsWith("DIAMOND_") || badgeKey.startsWith("SNIPESHOT_")) {
            hit = (mkt === "SPREAD" && (ct === badgeKey || cl.includes(badgeKey.replace("DIAMOND_", "").replace("SNIPESHOT_", "").replace(/_/g, " "))));
          }
          else if (badgeKey === "TIER_A_X7") hit = (ct === "TIER_A_X7" || cl.includes("X7"));
          else if (badgeKey === "TIER_B_X10") hit = (ct === "TIER_B_X10" || cl.includes("X10"));
          else if (badgeKey === "P1_ELITE") hit = (ct === "TIER_A_X7" || ct === "TIER_B_X10" || cl.includes("X7") || cl.includes("X10"));
          else if (badgeKey === "TIER_C_X1") hit = (ct === "TIER_C_X1" || cl.includes("X1 "));
          else if (badgeKey === "TIER_D_X2") hit = (ct === "TIER_D_X2" || cl.includes("X2 "));
          else if (badgeKey === "TIER_E_X5") hit = (ct === "TIER_E_X5" || cl.includes("X5"));
          else if (badgeKey === "DOME_UNDER") hit = (mkt === "TOTAL" && cl.includes("DOME"));
          else if (badgeKey === "ZONE7_UNDER") hit = (mkt === "TOTAL" && cl.includes("ZONE"));
          else if (badgeKey === "SLOW_GRIND_UNDER") hit = (mkt === "TOTAL" && (cl.includes("SLOW") || cl.includes("GRIND")));
          else if (badgeKey === "HOT_STREAK_VETO") hit = (ct === "HOT_STREAK_VETO" || cl.includes("HOT-STREAK"));
          else if (badgeKey === "REVERSE_STEAM") hit = (ct === "REVERSE_STEAM_VETO" || cl.includes("REVERSE STEAM"));

          if (hit) tallyRes(res, altRes);
        };

        checkRec(sr, "SPREAD");
        checkRec(tr, "TOTAL");
        checkRec(mr, "ML");
      });

      const tot = w + l + bb;
      const scopeLbl = isHoops ? "Live 26-27" : `Live ${targetLg} W14+`;
      if (tot === 0) {
        return { label: scopeLbl, text: "0-0 (Pending 1st Final)", color: "var(--text-2)" };
      }
      const pct = ((w / tot) * 100).toFixed(1);
      const recStr = `${w}W-${l}L${bb > 0 ? `-${bb}BB` : ""} (${pct}%)`;
      const altStr = (altN >= 2 && badgeKey !== "RAW_DOG_ML" && badgeKey !== "ANCHOR")
        ? ` · Alt ${((altW / altN) * 100).toFixed(0)}%`
        : "";
      const col = Number(pct) >= 55.0 ? "var(--emerald)" : (Number(pct) >= 52.4 ? "var(--cyan)" : "var(--gold)");
      return { label: scopeLbl, text: `${recStr}${altStr}`, color: col };
    } catch (e) {
      return null;
    }
  }

  function appendStatsRows(rows, sport, league, badgeKey) {
    if (!badgeKey) return;
    const prefix = (sport === "ncaab" || league === "NCAAB") ? "NCAAB" : (league === "NCAA" ? "NCAA" : "NFL");
    const btObj = BADGE_BACKTEST_STATS[`${prefix}:${badgeKey}`];
    if (btObj) {
      rows.push(row("Backtest % (OOS)", btObj.bt, "var(--emerald)"));
      if (btObj.alt) rows.push(row("Backtest Detail", btObj.alt, "var(--cyan)"));
    }
    const liveObj = computeLiveBadgeRecord(sport, prefix, badgeKey);
    if (liveObj) {
      rows.push(row(liveObj.label, liveObj.text, liveObj.color));
    }
  }

  function matchSideProp(props, marketType, lineText) {
    const sameMkt = props.filter((p) => (p.marketType || p.market_type) === marketType);
    if (!sameMkt.length) return null;
    const upperLine = String(lineText || "").trim().toUpperCase();
    if (upperLine && (marketType === "spread" || marketType === "moneyline")) {
      const tok = upperLine.split(/\s+/)[0];
      const byTeam = sameMkt.find((p) => {
        const tc = cleanCode(p.pickTeamCode || p.pick_team || "");
        const st = String(p.shortTitle || p.player || "").toUpperCase();
        return (tok && tc === tok) || (tok && st.startsWith(tok + " "));
      });
      if (byTeam) return byTeam;
    }
    return [...sameMkt].sort((a, b) => Number(b.evPct ?? b.tipEvPct ?? -999) - Number(a.evPct ?? a.tipEvPct ?? -999))[0];
  }

  function findFootballContext(away, home, marketHint, lineText) {
    let g = null;
    let raw = null;
    let props = [];
    let prop = null;

    try {
      if (typeof AppState !== "undefined" && Array.isArray(AppState.processedGames)) {
        g = AppState.processedGames.find(
          (x) => cleanCode(x.awayTeam || x.away_team) === away && cleanCode(x.homeTeam || x.home_team) === home
        );
        if (g && Array.isArray(AppState.processedProps)) {
          props = AppState.processedProps.filter((p) => p.gameId === g.gameId);
        }
        if (AppState.rawPayload && Array.isArray(AppState.rawPayload.games)) {
          raw = AppState.rawPayload.games.find(
            (x) => cleanCode(x.away_team || x.awayTeam) === away && cleanCode(x.home_team || x.homeTeam) === home
          );
        }
      }
    } catch (e) {}

    if (!raw && FB_CACHE.games.length) {
      raw = FB_CACHE.games.find(
        (x) => cleanCode(x.away_team || x.awayTeam) === away && cleanCode(x.home_team || x.homeTeam) === home
      );
    }

    const mk = String(marketHint || "").toLowerCase();
    if (props.length) {
      if (mk.includes("spread")) prop = matchSideProp(props, "spread", lineText);
      else if (mk.includes("total") || mk.includes("o/u")) prop = matchSideProp(props, "total", lineText);
      else if (mk.includes("money") || mk === "ml") prop = matchSideProp(props, "moneyline", lineText);
      else prop = [...props].sort((a, b) => Number(b.tipEvPct ?? -999) - Number(a.tipEvPct ?? -999))[0];
    }

    if (!g && !raw) return null;
    return { sport: "football", game: g, raw: raw, prop: prop, props: props };
  }

  function findHoopsContext(away, home, marketHint) {
    refreshCaches();
    if (!HOOPS_CACHE.games.length) return null;
    const g = HOOPS_CACHE.games.find((x) => {
      const a = cleanCode(x.away_team || x.awayTeam);
      const h = cleanCode(x.home_team || x.homeTeam);
      if (a === away && h === home) return true;
      return cleanCode(x.matchup) === `${away} @ ${home}`;
    });
    if (!g) return null;
    const board = Array.isArray(g.props_board) ? g.props_board : [];
    const mk = String(marketHint || "").toLowerCase();
    let prop = null;
    if (mk.includes("spread")) prop = board.find((p) => p.market_type === "spread");
    else if (mk.includes("total")) prop = board.find((p) => p.market_type === "total");
    else if (mk.includes("money")) prop = board.find((p) => p.market_type === "moneyline");
    return { sport: "ncaab", game: g, raw: g, prop: prop, props: board };
  }

  function extractContext(el) {
    const card = el.closest(".matchup-card, .pick-row, .inspector-card, .clean-card, tr");
    const cell = el.closest(".market-cell");
    const ctx = {
      sport: "football",
      matchup: "",
      away: "",
      home: "",
      cellMarket: "",
      cellLine: "",
      cellFoot: "",
      cellBadge: "",
      live: null,
    };

    if (cell) {
      const topSpan = cell.querySelector(".mc-top span");
      const badgeEl = cell.querySelector(".badge");
      const lineEl = cell.querySelector(".mc-line");
      const footSpan = cell.querySelector(".mc-foot span");
      ctx.cellMarket = topSpan ? topSpan.textContent.trim().toUpperCase() : "";
      ctx.cellBadge = badgeEl ? badgeEl.textContent.replace(/\s+/g, " ").trim().toUpperCase() : "";
      ctx.cellLine = lineEl ? lineEl.textContent.trim() : "";
      ctx.cellFoot = footSpan ? footSpan.textContent.trim() : "";
    } else if (card && card.classList.contains("pick-row")) {
      const txt = card.textContent || "";
      if (/\bSPREAD\b/i.test(txt)) ctx.cellMarket = "SPREAD";
      else if (/\bTOTAL\b|O\/U/i.test(txt)) ctx.cellMarket = "TOTAL";
      else if (/\bMONEYLINE\b|\bML\b/i.test(txt)) ctx.cellMarket = "MONEYLINE";
    }

    const cbbActive = Boolean(document.querySelector(".sport-btn.active-cbb"));
    if (cbbActive) ctx.sport = "ncaab";

    if (card) {
      const text = card.textContent || "";
      if (/\bNCAAB\b/.test(text)) ctx.sport = "ncaab";
      else if (/\bNFL\b|\bNCAA\b/.test(text)) ctx.sport = "football";

      const m = text.match(/(?:#\d+\s+)?([A-Z0-9]{2,6})\s*@\s*(?:#\d+\s+)?([A-Z0-9]{2,6})/);
      if (m) {
        ctx.away = cleanCode(m[1]);
        ctx.home = cleanCode(m[2]);
        ctx.matchup = `${ctx.away} @ ${ctx.home}`;
      }
    }

    if (ctx.away && ctx.home) {
      ctx.live =
        ctx.sport === "ncaab"
          ? findHoopsContext(ctx.away, ctx.home, ctx.cellMarket)
          : findFootballContext(ctx.away, ctx.home, ctx.cellMarket, ctx.cellLine);
    }
    return ctx;
  }

  function footballWeatherSummary(g, raw) {
    const env = (g && g.envPayload) || (raw && raw.environment) || {};
    const m7 = (g && g.m7) || {};
    if (env.is_dome) {
      const fg = m7.fgRangeShiftYards != null ? ` · FG ${fmtSigned(m7.fgRangeShiftYards, 1)} yds` : "";
      return `Dome 72°F · ρ ${Number(m7.airDensityRho || 1.204).toFixed(3)}${fg}`;
    }
    const parts = [];
    if (env.temperature_f != null) parts.push(`${Math.round(env.temperature_f)}°F`);
    if (env.wind_mph != null) {
      const gMph = Number(env.wind_gusts_mph || 0);
      parts.push(`${Math.round(env.wind_mph)}mph${gMph >= 18 ? ` (G${Math.round(gMph)})` : ""}`);
    }
    if (m7.airDensityRho != null) parts.push(`ρ ${Number(m7.airDensityRho).toFixed(3)}`);
    if (m7.fgRangeShiftYards != null && Math.abs(m7.fgRangeShiftYards) >= 0.5) {
      parts.push(`FG ${fmtSigned(m7.fgRangeShiftYards, 1)} yds`);
    }
    return parts.join(" · ");
  }

  function footballDivergenceCapLabel(league, marketType, isTop25) {
    const mk = String(marketType || "").toLowerCase();
    if (mk.includes("total")) return "Totals > 7.5 pts";
    if (league === "NFL") return "NFL Spread > 6.5 pts (or > 21.5 blowout)";
    return isTop25 ? "Top-25 NCAA Spread > 6.0 pts" : "NCAA Spread > 8.5 pts (or > 21.5 blowout)";
  }

  function extractQbInjuryNote(raw) {
    if (!raw) return "";
    const list = [];
    const tt = raw.team_telemetry || {};
    [["away", tt.away || raw.away_telemetry], ["home", tt.home || raw.home_telemetry]].forEach(([side, tel]) => {
      if (!tel) return;
      const team = side === "away" ? cleanCode(raw.away_team) : cleanCode(raw.home_team);
      if (Array.isArray(tel.injuries_summary)) {
        tel.injuries_summary.forEach((s) => {
          if (/\((QB|K|PK),/i.test(String(s))) list.push(`${team}: ${s}`);
        });
      }
    });
    return list.slice(0, 2).join(" | ");
  }

  // =========================================================================
  // 3. FOOTBALL CARD / MARKET-CELL POPUP ("WHY [PICK]?" — MATCHES CBB STYLE)
  // =========================================================================
  function buildFootballCellHTML(el) {
    const ctx = extractContext(el);
    if (ctx.sport !== "football") return null;

    const live = ctx.live;
    const g = live && live.game;
    const raw = live && live.raw;
    const p = live && live.prop;
    const mode = getActiveMode();
    const isUnlocked = mode === "balls_deep" || mode === "davinci";

    const league = (g && g.league) || (raw && raw.league) || "FOOTBALL";
    const mk = (p && p.marketType) || ctx.cellMarket.toLowerCase();
    const pickLabel =
      (p && (p.shortTitle || p.lineDisplay)) ||
      ctx.cellLine ||
      ctx.matchup ||
      "PICK";

    const tierRaw = (p && (p.tierBadge || p.tipBadge)) || ctx.cellBadge || "MODEL";
    const tierTag = tierRaw === "TOO_CLOSE" ? "TEASE" : tierRaw;
    const head = mk === "total" && ctx.away && ctx.home
      ? `WHY ${ctx.away}/${ctx.home} ${ctx.cellLine || pickLabel}?`
      : `WHY ${pickLabel}?`;

    let why = "";
    const rows = [];

    // v4.0: WHY THE PICK plain-English receipts are strictly locked inside Balls Deep / DaVinci!
    let whyListHTML = "";
    const whyMap = (g && g.whyBullets) || (raw && raw.why_bullets) || null;
    const whyBlks = isUnlocked && whyMap && whyMap[mk] && Array.isArray(whyMap[mk].bullets) ? whyMap[mk].bullets.slice(0, 3) : [];
    if (!isUnlocked) {
      why = "WHY THE PICK [LOCKED] — Switch to Balls Deep to unlock the plain-English matchup breakdown, trench/pace edges & injury receipts.";
    } else if (whyBlks.length && !(p && Array.isArray(p.gatekeeperFlags) && p.gatekeeperFlags.length)) {
      whyListHTML = `<div class="dp-pop-why-list">${whyBlks.map((b) => {
        const tc = b.tone === "emerald" ? "t-em" : (b.tone === "cyan" ? "t-cy" : (b.tone === "gold" ? "t-gd" : (b.tone === "red" ? "t-rd" : "t-nt")));
        return `<div class="dp-pop-why-item"><span class="dp-pop-why-tag ${tc}">${esc(b.tag || "Key Read")}:</span> ${esc(b.text || "")}</div>`;
      }).join("")}</div>`;
    } else if (p && Array.isArray(p.gatekeeperFlags) && p.gatekeeperFlags.length) {
      why = p.gatekeeperFlags[0];
    } else if (tierTag === "DIVERGENCE") {
      why = `Hold off for now — our fair line is way off Vegas (past our ${footballDivergenceCapLabel(league, mk, g && g.top25SpreadQuarantined)} limit). Double-check late QB, injury, or portal news before touching it.`;
    } else if (tierTag === "SMASH") {
      why =
        league === "NFL"
          ? "Strong spot on the board — the matchup in the trenches, quarterback play, and kickoff weather all line up clearly better than what Vegas is charging."
          : "Strong spot on the board — schedule-adjusted scoring, pace, and stadium conditions all point to real value at this number.";
    } else if (tierTag === "PASS") {
      why = "Stay away from this side — you're getting a bad price on a public trap. Skip it straight or look at Porky's Fade on the other side.";
    } else {
      why = "Slight lean only — not enough cushion to beat standard sportsbook juice, so we keep it off the official action card.";
    }

    // Row 1: Vegas vs. DixPix Projection + Gap
    if (p) {
      const proj = Number(p.projectedMean ?? p.tipProjectedMean);
      const vLine = Number(p.baseLine);
      if (mk === "spread" && isFinite(proj) && isFinite(vLine)) {
        const gap = Math.abs(vLine - proj);
        rows.push(
          row(
            "Vegas → DixPix Proj",
            `${fmtSigned(vLine, 1)} → ${fmtSigned(proj, 1)} (Gap ${gap.toFixed(1)} pts)`,
            tierTag === "SMASH" ? "var(--emerald)" : tierTag === "DIVERGENCE" ? "var(--gold)" : ""
          )
        );
      } else if (mk === "total" && isFinite(proj) && isFinite(vLine)) {
        const diff = proj - vLine;
        rows.push(
          row(
            "Vegas → DixPix Total",
            `${vLine.toFixed(1)} → ${proj.toFixed(1)} (${fmtSigned(diff, 1)} pts)`,
            tierTag === "SMASH" ? "var(--emerald)" : tierTag === "DIVERGENCE" ? "var(--gold)" : ""
          )
        );
      } else if (mk === "moneyline") {
        const oddsStr = Number(p.baseOdds) > 0 ? `+${p.baseOdds}` : `${p.baseOdds}`;
        rows.push(
          row(
            "ML Odds · Vig-Free",
            `${oddsStr} · ${Number(p.vigFreePct || 50).toFixed(1)}% Implied`,
            p.isUpsetMlPick ? "var(--gold)" : ""
          )
        );
      }
    } else if (ctx.cellFoot) {
      rows.push(row("Model Read", ctx.cellFoot));
    }

    // Row 2: M7 Weather & Ballistics (always useful for Football)
    const wSum = footballWeatherSummary(g, raw);
    if (wSum) rows.push(row("M7 Weather / Air", wSum, "var(--cyan)"));

    // Row 3: M11 Elevation & M8 Travel CSI (if notable)
    const elev = g && (g.elevActive || g.elevMatrix);
    const csi = g && ((g.m8 && g.m8.csi) ?? g.travelCsi ?? (raw && raw.m8_csi));
    if (elev && elev.zoneNumber >= 4) {
      rows.push(
        row(
          "M11 Elevation",
          `Z${elev.zoneNumber} ${elev.direction || ""} (${(elev.venueElevFeet || 0).toLocaleString()} ft)`,
          elev.zoneNumber >= 7 ? "var(--cyan)" : ""
        )
      );
    } else if (csi != null && Math.abs(Number(csi)) >= 1.0) {
      rows.push(row("M8 Travel CSI", fmtSigned(csi, 2)));
    }

    // Row 4: Outright Winner / Raw Dog or QB Injury Wire
    const qbNote = extractQbInjuryNote(raw);
    if (qbNote) {
      rows.push(row("QB Injury Wire", qbNote, "var(--gold)"));
    } else if (g && g.mlWinnerTeam) {
      const dogTag = g.mlIsUpset ? " · RAW DOG" : g.mlIsDog ? " · ML DOG" : "";
      rows.push(row("Outright Winner", `${g.mlWinnerTeam} (${g.mlWinnerProbPct}%)${dogTag}`, g.mlIsUpset ? "var(--gold)" : ""));
    }

    // Row 5: Balls Deep Execution (only if unlocked & available)
    if (isUnlocked && p && p.safeFloorLabel) {
      rows.push(row("Safe Alt / 2-Key", `${p.safeFloorLabel} (${Number(p.safeFloorWinPct || 0).toFixed(1)}%)`, "var(--cyan)"));
    }

    // Bottom Row: Win% · EV% · Kelly (matches CBB bottom row)
    if (p) {
      const winPct = Number(p.activeModelPct ?? p.tipModelPct ?? 0).toFixed(1);
      const evPct = fmtSigned(p.evPct ?? p.tipEvPct ?? 0, 1);
      const kelly = p.quarterKellyPct != null && Number(p.quarterKellyPct) > 0 ? ` · ${Number(p.quarterKellyPct).toFixed(1)}% Kelly` : "";
      const col =
        Number(p.evPct ?? p.tipEvPct) >= 10
          ? "var(--emerald)"
          : Number(p.evPct ?? p.tipEvPct) <= -19
          ? "var(--red)"
          : "";
      rows.push(row("Win% · EV%", `${winPct}% · ${evPct}%${kelly}`, col));
    }

    return `
      <div class="dp-pop-head"><span>${esc(head)}</span><span>${esc(tierTag)}</span></div>
      ${whyListHTML || `<div class="dp-pop-why">${esc(why)}</div>`}
      ${rows.length ? `<div class="dp-pop-rows">${rows.join("")}</div>` : ""}
    `;
  }

  // =========================================================================
  // 4. BADGE & PILL CLASSIFIER (FOOTBALL + MEN'S CBB)
  // =========================================================================
  function buildBadgeHTML(el) {
    const rawText = (el.textContent || "").replace(/\s+/g, " ").trim();
    if (!rawText) return null;
    const upper = rawText.toUpperCase();
    const ctx = extractContext(el);
    const live = ctx.live;
    const g = live && live.game;
    const raw = live && live.raw;
    const p = live && live.prop;
    const league = (g && g.league) || (raw && raw.league) || (ctx.sport === "ncaab" ? "NCAAB" : "FOOTBALL");

    let head = `WHY ${rawText}?`;
    let tag = ctx.sport === "ncaab" ? "NCAAB" : league;
    let why = "";
    let statKey = "";
    const rows = [];

    if (ctx.matchup) rows.push(row("Matchup", ctx.matchup));

    // --- 1. DIVERGENCE QUARANTINE ---
    if (upper.includes("DIVERGENCE")) {
      head = "WHY MARKET DIVERGENCE?";
      tag = "QUARANTINED";
      statKey = "DIVERGENCE";
      why =
        (p && Array.isArray(p.gatekeeperFlags) && p.gatekeeperFlags[0]) ||
        "DixPix's pure projection disagrees sharply with Vegas beyond our outlier cap. Quarantined from SMASH, Flagship 6-Pack & Ceilings as a likely blind spot—check late QB, injury, or lineup news before firing.";
      if (ctx.cellLine) rows.push(row("Market Line", `${ctx.cellMarket} ${ctx.cellLine}`.trim()));
      if (p && p.baseLine != null && p.tipProjectedMean != null) {
        const gap = Math.abs(Number(p.baseLine) - Number(p.tipProjectedMean));
        rows.push(row("Model vs. Vegas Gap", `${gap.toFixed(1)} pts (Proj ${p.marketType === "spread" ? fmtSigned(p.tipProjectedMean, 1) : Number(p.tipProjectedMean).toFixed(1)})`, "var(--gold)"));
      } else if (ctx.cellFoot) {
        rows.push(row("Model Read", ctx.cellFoot, "var(--gold)"));
      }
      rows.push(
        row(
          "Quarantine Cap",
          ctx.sport === "ncaab"
            ? "CBB Outlier Quarantine"
            : footballDivergenceCapLabel(league, (p && p.marketType) || ctx.cellMarket, g && g.top25SpreadQuarantined)
        )
      );
    }

    // --- 2. OPT-OUT / TRANSFER PORTAL (BOWL SEASON) ---
    else if (upper.includes("OPT-OUT") || upper.includes("PORTAL")) {
      head = "WHY OPT-OUT / PORTAL?";
      tag = "BOWL ROSTER RISK";
      why =
        "Postseason bowl & transfer-portal volatility alert. Season-long Ridge SOS and EPA ratings assume regular-season starters who may sit for the NFL Draft or enter the portal—confirm active starting QBs and depth charts before sizing up.";
      if (raw && (raw.bowl_name || raw.venue_name || raw.stadium)) {
        rows.push(row("Venue / Bowl", raw.bowl_name || raw.venue_name || raw.stadium));
      }
      const qbNote = extractQbInjuryNote(raw);
      if (qbNote) rows.push(row("QB Wire", qbNote, "var(--gold)"));
      if (g && g.spreadDivergencePts != null) {
        rows.push(row("Model vs. Vegas Gap", `${Number(g.spreadDivergencePts).toFixed(1)} pts`, "var(--gold)"));
      }
      if (g && g.mlWinnerTeam) {
        rows.push(row("Projected Winner", `${g.mlWinnerTeam} (${g.mlWinnerProbPct}%)`));
      }
      rows.push(row("Action", "Verify active QB & portal wire", "var(--gold)"));
    }

    // --- 2a. BACKUP KICKER / KICKER P3 NET-REPLACEMENT (FOOTBALL) ---
    else if (upper.includes("BACKUP K") || upper.includes("KICKER")) {
      head = "WHY BACKUP KICKER / KICKER Δ?";
      tag = "UNCAPPED P3 FIB";
      why =
        "Computes the uncapped net kicking-points gap over the past 3 games played (P3_repl - P3_out) multiplied by DixPix's 61.8% Fibonacci ratio (k = 0.2391), with 0.618x rust scaling on Game-1 returns and 1.15x total drag in cold/windy outdoor games.";
      if (g) {
        const aK = g.awayTel && g.awayTel.kicker_note;
        const hK = g.homeTel && g.homeTel.kicker_note;
        if (aK) rows.push(row(`${ctx.away} Kicker`, aK, "var(--red)"));
        if (hK) rows.push(row(`${ctx.home} Kicker`, hK, "var(--red)"));
        if ((g.awayTel && g.awayTel.st_epa_pg != null) || (g.homeTel && g.homeTel.st_epa_pg != null)) {
          rows.push(row("Special Teams EPA/g", `${ctx.away} ${fmtSigned((g.awayTel && g.awayTel.st_epa_pg) || 0, 2)} | ${ctx.home} ${fmtSigned((g.homeTel && g.homeTel.st_epa_pg) || 0, 2)}`, "var(--cyan)"));
        }
      }
      rows.push(row("Hard Cap", "None (Uncapped Net Replacement + Inverse)"));
    }

    // --- 2aa. ROSTER TRANSACTION / DEPTH-CHART DIFF (TXN — FOOTBALL & CBB) ---
    else if (upper.includes("TXN")) {
      head = "WHY ROSTER TXN?";
      tag = "DEPTH & WIRE DIFF";
      why =
        "Automated non-injury roster move detected via live Depth Chart #1 diff or 7-day Transaction Wire (cuts, waivers, trades, signings, elevations, suspensions, or IR activations). Incoming & outgoing players route through the exact same continuous 1-100 QB, uncapped Fibonacci P3 Kicker (k = 0.2391), and CBB P3>15 Net-Replacement math (with 0.618x rust on Game-1 IR return upgrades and 0.00 zero-double-count after 3+ games).";
      if (g) {
        const aTel = g.awayTel || (g.team_telemetry && g.team_telemetry.away) || {};
        const hTel = g.homeTel || (g.team_telemetry && g.team_telemetry.home) || {};
        const aTx = Array.isArray(aTel.txn_notes) ? aTel.txn_notes.join(" | ") : (aTel.txn_note || "");
        const hTx = Array.isArray(hTel.txn_notes) ? hTel.txn_notes.join(" | ") : (hTel.txn_note || "");
        if (aTx) rows.push(row(`${ctx.away} Move`, aTx, "var(--cyan)"));
        if (hTx) rows.push(row(`${ctx.home} Move`, hTx, "var(--cyan)"));
      }
      rows.push(row("Priority Waterfall", "1. Override -> 2. Injury Wire -> 3. Depth/Txn Wire"));
    }

    // --- 2b. REVERSE STEAM VETO (CBB INJURY BLIND-SPOT FALLBACK) ---
    else if (upper.includes("REVERSE STEAM")) {
      head = "WHY REVERSE STEAM VETO?";
      tag = "BLIND-SPOT GUARD";
      statKey = "REVERSE_STEAM";
      why =
        "Sharp market money moved >= 2.0 pts (spread) or >= 2.5 pts (total) against our side with no player injury yet priced into star_injury_delta. Automatically downgraded from SMASH to TEASE to protect against unreported scratches.";
      if (g && g.spread_steam_home != null) {
        rows.push(row("Open -> Current Move", `${fmtSigned(g.spread_steam_home, 1)} pts (Home)`, "var(--gold)"));
      }
      rows.push(row("Effect", "SMASH & 6-Pack blocked until wire clears", "var(--red)"));
    }

    // --- 3. HOT-STREAK VETO (3+W CHALK — CBB) ---
    else if (upper.includes("HOT-STREAK VETO") || upper.includes("3+W CHALK")) {
      head = "WHY HOT-STREAK VETO?";
      tag = "BLOCK 3 VETO";
      statKey = "HOT_STREAK_VETO";
      why =
        "Anti-chalk guardrail: blocks SMASH status when backing a favorite riding a 3+ game winning streak. Public recency bias systematically inflates spreads on hot favorites in Men's CBB.";
      if (g) {
        const tt = g.team_telemetry || {};
        const aTel = tt.away || g.away_telemetry || g.away_tel || {};
        const hTel = tt.home || g.home_telemetry || g.home_tel || {};
        const aStk = aTel.signed_streak ?? aTel.active_win_streak ?? aTel.streak;
        const hStk = hTel.signed_streak ?? hTel.active_win_streak ?? hTel.streak;
        if (aStk != null || hStk != null) {
          rows.push(row("Streaks", `${ctx.away} ${aStk ?? "--"} | ${ctx.home} ${hStk ?? "--"}`, "var(--red)"));
        }
        if (g.vegas_home_spread != null) rows.push(row("Vegas Home Spread", fmtSigned(g.vegas_home_spread, 1)));
      }
      rows.push(row("Effect", "SMASH blocked on chalk side", "var(--red)"));
    }

    // --- 3b. NFL v253.2 & NCAA v1.1 LCD (61%-71%) DIAMOND, SNIPESHOT, GUARDS & ANCHOR ---
    else if (upper.includes("NY6/CFP") || upper.includes("NY6_CFP")) {
      head = "WHY NY6 / CFP GUARD?";
      tag = "NCAA v1.1 GUARD";
      statKey = "NY6_CFP_GUARD";
      why =
        "Quarantines NY6 and College Football Playoff spreads & MLs from SMASH/Anchor status. Across 23 seasons of real lines, NY6/CFP spreads hit just 40.86% (-21.99% ROI) due to hyper-efficient market pricing and month-long prep variance.";
      rows.push(row("Effect", "Spread & ML SMASH quarantined", "var(--gold)"));
    } else if (upper.includes("BOWL DOG GUARD") || upper.includes("BOWL GUARD") || upper.includes("NON-CFP BOWL") || upper.includes("PORTAL/HC VETO")) {
      head = "WHY NON-CFP BOWL DOG VETO?";
      tag = "NON-CFP VETO";
      statKey = "BOWL_DOG_GUARD";
      why =
        "Blocks SMASH & Raw Dog status on Non-CFP Bowl underdogs when the underdog has >= 2 portal/opt-outs (<= -1.5 pts), QB1 out/watch, HC departed, or >= 2.0 pts sharp reverse steam against them.";
      if (g && Array.isArray(g.portalOptouts) && g.portalOptouts.length > 0) {
        rows.push(row("Active Portal Wire", g.portalOptouts.join(" | "), "var(--gold)"));
      }
      rows.push(row("Effect", "Spread SMASH & Raw Dog vetoed to LEAN/TEASE", "var(--red)"));
    } else if (upper.includes("ROSTER CLIFF")) {
      head = "WHY ROSTER CLIFF (ALL-POS 3-PATH FIB5)?";
      tag = "NFL v253.2 WIRE";
      statKey = "DIAMOND_SPREAD";
      why =
        "Verified pre-game injury/depth cliff detected across any of the 12 NFL position groups (QB, WR, RB, TE, OT, IOL, EDGE, IDL, LB, CB, S, K) using 3-Path replacement math (Current -> Vet L3 -> Draft Pedigree) and the 5-Game Golden-Ratio Fibonacci Fade [1.00, 0.62, 0.38, 0.24, 0.15, 0.00].";
      rows.push(row("Fade Window", "Games 1–5 (100% baked by Game 6+)", "var(--cyan)"));
    } else if (upper.includes("W17-18 REST") || upper.includes("REST GUARD")) {
      head = "WHY W17-18 REST GUARD?";
      tag = "NFL v253.2 GUARD";
      why =
        "Late regular-season (Weeks 17–18) playoff-seeding rest & motivation guardrail protecting against unpriced starter resting or tanking incentives.";
      rows.push(row("Effect", "Tightens SMASH & ML conviction gates", "var(--gold)"));
    } else if (upper.includes("HOT DOG")) {
      head = "WHY DIAMOND HOT DOG?";
      tag = "NCAA v1.1 DIAMOND";
      statKey = "DIAMOND_HOT_DOG";
      why =
        "Highest-conviction NCAA v1.1 LCD convergence: Underdog riding a +2 or better win-streak edge where Pure Layer-1 C4 physics (Ridge + EPA + Trench + ST) beats Vegas by >= 4.0 pts. Market consistently underprices hot underdogs against brand-name chalk.";
      rows.push(row("Profitable Seasons", "18 of 22 Seasons (+32.4% to +36.7% ROI)", "var(--gold)"));
    } else if (upper.includes("W1-4 BIG DOG")) {
      head = "WHY DIAMOND W1-4 BIG DOG?";
      tag = "NCAA v1.1 DIAMOND";
      statKey = "DIAMOND_EARLY_BIG_DOG";
      why =
        "Early-Season Big Dog (Weeks 1–4, Dog >= +10.5) backed by Dual-Core agreement (C8 >= 1.5 & Pure L1 C4 >= 2.5). Exploits inflated early-season favorite lines priced on preseason reputation rather than trench & efficiency physics.";
      rows.push(row("Profitable Seasons", "14 of 22 Seasons (+32.2% ROI)", "var(--gold)"));
    } else if (upper.includes("UNRANKED ROAD DOG")) {
      head = "WHY DIAMOND UNRANKED ROAD DOG?";
      tag = "NCAA v1.1 DIAMOND";
      statKey = "DIAMOND_UNRK_ROAD_DOG";
      why =
        "Both teams unranked + Road Underdog backed by Dual-Core convergence (C8 >= 1.5 & C4 >= 2.5). Exploits the softest liquidity pocket on the FBS board where home-field reputation gets overbet.";
      rows.push(row("Profitable Seasons", "18 of 20 Seasons (+21.2% to +28.4% ROI)", "var(--gold)"));
    } else if (upper.includes("CORE SHORT DOG")) {
      head = "WHY DIAMOND CORE SHORT DOG?";
      tag = "NCAA v1.1 DIAMOND";
      statKey = "DIAMOND_CORE_SHORT_DOG";
      why =
        "Mid-Season Core Short Dog (Weeks 5–11, Dog <= +7.0) with strong Dual-Core agreement (C8 >= 2.0 & C4 >= 3.0). Climbed even higher in the NIL/Portal era (70.7% Post-NIL).";
      rows.push(row("Profitable Seasons", "17 of 21 Seasons (+23.5% ROI)", "var(--gold)"));
    } else if (upper.includes("TRENCH SHORT DOG")) {
      head = "WHY DIAMOND TRENCH SHORT DOG?";
      tag = "NCAA v1.1 DIAMOND";
      statKey = "DIAMOND_TRENCH_SHORT_DOG";
      why =
        "Short Underdog (<= +7.0) with verified Trench superiority (Stuff Rate > +2% AND Line Yards/Carry > +0.25) plus C8 >= 2.0 (or Dual C8>=1.5 & C4>=2.5).";
      rows.push(row("Profitable Seasons", "18 of 22 Seasons (+21.2% ROI)", "var(--gold)"));
    } else if (upper.includes("TRENCH DOG")) {
      head = "WHY SNIPESHOT TRENCH DOG?";
      tag = "NCAA v1.1 SNIPESHOT";
      statKey = "SNIPESHOT_TRENCH_DOG";
      why =
        "Workhorse weekly NCAA v1.1 LCD Sniper (~23 picks/yr): Underdog with C8 residual >= 1.50 AND verified Stuff Rate + Line Yards trench dominance.";
      rows.push(row("Profitable Seasons", "18 of 22 Seasons (+17.1% ROI · 316-199)", "var(--cyan)"));
    } else if (upper.includes("4-PILLAR DOG")) {
      head = "WHY SNIPESHOT 4-PILLAR DOG?";
      tag = "NCAA v1.1 SNIPESHOT";
      statKey = "SNIPESHOT_4PILLAR_DOG";
      why =
        "Underdog backed by Dual-Core (C8 >= 2.0 & C4 >= 3.0) AND >= 4 independent confirming physical pillars (C4 Edge, Stuff Rate, Line Yards, ST EPA, QB QBR, Talent).";
      rows.push(row("Profitable Seasons", "20 of 22 Seasons (Most Consistent NCAA Tier)", "var(--cyan)"));
    } else if (upper.includes("UNRK SHORT DOG")) {
      head = "WHY SNIPESHOT UNRK SHORT DOG?";
      tag = "NCAA v1.1 SNIPESHOT";
      statKey = "SNIPESHOT_UNRK_SHORT_DOG";
      why =
        "Both teams unranked + Short Underdog (<= +7.0) backed by Dual-Core convergence (C8 >= 1.5 & C4 >= 2.5). Hits 77.8% on +6 Alts across 428 games.";
      rows.push(row("Profitable Seasons", "18 of 22 Seasons (262-166)", "var(--cyan)"));
    } else if (upper.includes("ROAD RAW DOG")) {
      head = "WHY DIAMOND ROAD RAW DOG ML?";
      tag = "NCAA v1.1 DIAMOND ML";
      statKey = "ROAD_RAW_DOG_ML";
      why =
        "Road Underdog (<= +3.5 / <= +185) where BOTH Layer-1 C4 and Layer-2 C8 flip the road dog into an outright favorite with >= 2.0 pts of C4 edge.";
      rows.push(row("Rule Gate", "Road Dog <= +3.5 · Dual-Core Outright Flip", "var(--gold)"));
    } else if (upper.includes("SHORT RAW DOG")) {
      head = "WHY DIAMOND SHORT RAW DOG ML?";
      tag = "NCAA v1.1 DIAMOND ML";
      statKey = "SHORT_RAW_DOG_ML";
      why =
        "Short Underdog Moneyline flip (<= +3.5 / <= +185) where Layer-2 C8 flips the dog into an outright favorite with >= 1.50 pts of edge (or Conference-Game flip).";
      rows.push(row("Rule Gate", "Dog <= +3.5 · C8 Outright Flip", "var(--gold)"));
    } else if (upper.includes("EARLY W1-4")) {
      head = "WHY DIAMOND EARLY W1-4 TOTAL?";
      tag = "NCAA v1.1 TOTALS";
      statKey = "EARLY_W1_4_TOTAL";
      why =
        "NCAA v1.1 Early-Season Totals (Weeks 1–4): |T1 gap| >= 2.50 pts exploiting early-season market miscalibration before sportsbook tempo/scoring priors fully converge.";
    } else if (upper.includes("WIDE-GAP") || upper.includes("HEAVY STORM") || upper.includes("GALE") || upper.includes("WIND-ALIGNED") || upper.includes("WIND UNDER")) {
      const hasWide = upper.includes("WIDE-GAP");
      const hasStorm = upper.includes("HEAVY STORM") || upper.includes("GALE") || upper.includes("WIND UNDER") || upper.includes("WIND-ALIGNED");
      head = hasWide && hasStorm
        ? "WHY DUAL DIAMOND TOTAL?"
        : (hasWide ? "WHY DIAMOND WIDE-GAP TOTAL?" : `WHY ${rawText}?`);
      tag = (upper.includes("DIAMOND") || hasWide || upper.includes("GALE") || upper.includes("HEAVY STORM")) ? "NCAA v1.1 DIAMOND" : "SNIPESHOT TOTALS";
      statKey = hasWide ? "WIDE_GAP_TOTAL" : (league === "NCAA" ? "SNIPESHOT_TOTAL" : "WIND_UNDER");
      if (hasWide && hasStorm) {
        why =
          "Dual [DIAMOND] Totals convergence: BOTH (1) Heavy Storm / Gale Wind weather drag AND (2) Wide-Gap T1 Fair Total (>= 4.5 pts off Vegas, <= 7.5 cap) align on the Under with zero conflicting Over triggers.";
      } else if (hasWide) {
        why =
          "Qualifies as [DIAMOND] when clean T1 Fair Total diverges >= 4.50 pts (up to 7.5 cap) from Vegas with zero conflicting O/U triggers (Dome-Under trap retired, opt-out total drag baked in).";
      } else {
        why =
          "Qualifies as [DIAMOND] when outdoor effective wind >= 18 mph OR heavy rain/snow storm (>= 3.5 mm/hr or storm code) aligns with DixPix's Under projection ([SNIPESHOT] at 15–17 mph wind).";
      }
      const vm = (g && g.v250Model) || (raw && raw.v250_model) || null;
      if (vm && vm.fair_tot != null && vm.vegas_tot != null) {
        const diff = Number(vm.fair_tot) - Number(vm.vegas_tot);
        rows.push(row("Vegas -> T1 Fair Total", `${Number(vm.vegas_tot).toFixed(1)} -> ${Number(vm.fair_tot).toFixed(1)} (${fmtSigned(diff, 1)} pts)`, "var(--emerald)"));
      }
      if (vm && vm.smooth_wind_drag != null && Math.abs(Number(vm.smooth_wind_drag)) >= 0.1) {
        rows.push(row("M7 Weather Drag", `${fmtSigned(vm.smooth_wind_drag, 2)} pts${vm.heavy_storm ? " (Heavy Storm)" : ""}`, "var(--cyan)"));
      }
      if (vm && vm.bowl_overrides && vm.bowl_overrides.optout_tot_drag && Math.abs(Number(vm.bowl_overrides.optout_tot_drag)) >= 0.1) {
        rows.push(row("Opt-Out Total Drag", `${fmtSigned(vm.bowl_overrides.optout_tot_drag, 2)} pts (Baked In)`, "var(--gold)"));
      }
      rows.push(row("Diamond Gate", hasWide ? "|T1 Gap| >= 4.5 pts (<= 7.5 cap)" : "Eff Wind >= 18 mph OR Heavy Storm", "var(--cyan)"));
    } else if (upper.includes("BLUE MOON") || upper.includes("BLUE-MOON") || upper.includes("DOUBLE-UNDER") || upper.includes("DIAMOND")) {
      head = `WHY ${rawText}?`;
      tag = "DIAMOND TIER";
      statKey = upper.includes("RAW DOG") || upper.includes("ML")
        ? "RAW_DOG_ML"
        : (upper.includes("UNDER") || upper.includes("OVER") || upper.includes("TOTAL") ? "DIAMOND_TOTAL" : (upper.includes("DOG") ? "BLUE_MOON_DOG" : "DIAMOND_SPREAD"));
      why =
        league === "NCAA"
          ? "NCAA v1.1 LCD Diamond Tier: Multi-pillar zero-leakage convergence verified at 63.5%–71.6% Straight (-110) and 75%–81% on +6 Alts across 23 seasons (Pre-NIL & Post-NIL)."
          : "NFL v253.2 Diamond in the Rough ('Once in a Blue Moon'): highest-conviction multi-factor convergence verified across 12–20 NFL seasons (62.0%–64.8% Spreads, 59.2%–65.0% Totals, 78%–80% +6 Alts).";
    } else if (upper.includes("SNIPESHOT")) {
      head = `WHY ${rawText}?`;
      tag = "WEEKLY SNIPESHOT";
      statKey = (upper.includes("UNDER") || upper.includes("OVER") || upper.includes("TOTAL")) ? "SNIPESHOT_TOTAL" : (league === "NCAA" ? "SNIPESHOT_TRENCH_DOG" : "SNIPESHOT_SPREAD");
      why =
        league === "NCAA"
          ? "NCAA v1.1 LCD Weekly Snipeshot: Disciplined multi-factor convergence verified at 61.2%–62.4% Straight (-110) and 74%–78% on +6 Alts across 18–20 of 22 seasons."
          : "NFL v253.2 Weekly Snipeshot: Disciplined conviction tier verified at 60.8% Spreads (78.0% +6 Alt) and 57.9% Totals (69.6% +4 Safe) across the Snap Era.";
    } else if (upper.includes("ANCHOR")) {
      head = "WHY COMBINATORIC PARLAY ANCHOR?";
      tag = league === "NCAA" ? "NCAA v1.1 ANCHOR" : "NFL v253.2 ANCHOR";
      statKey = "ANCHOR";
      why =
        league === "NCAA"
          ? "NCAA v1.1 calibrated favorite anchor (-181 to -350 with EV >= +2.5% or C8 >= 1.50 + Trench aligned, non-NY6). Built to stabilize multi-leg Round Robin, Patent, Yankee, Lucky 15, Lucky 31, and Heinz tickets."
          : "NFL v253.2 calibrated favorite anchor (-181 to -350 with EV >= +2.5% or sp_edge >= 1.25 + Roster Cliff). Built to stabilize Round Robin, Patent, Yankee, Lucky 15, Lucky 31, and Heinz tickets.";
      rows.push(row("Eligible Tickets", "RR / Patent / Yankee / Lucky 15 / Lucky 31 / Heinz", "var(--cyan)"));
    } else if (upper.includes("DOME") && upper.includes("UNDER")) {
      head = "WHY DOME SIGHTLINE UNDER?";
      tag = "MARCH MADNESS ELITE";
      statKey = "DOME_UNDER";
      why =
        "March Madness NFL Dome Sightline Under (Alamodome, Lucas Oil, Superdome, State Farm): vast stadium depth perception suppresses 3PT shooting eFG% when T1 Asymmetric Tempo leans Under (>= 2.5 pts).";
    } else if (upper.includes("ZONE-7") || upper.includes("ZONE 7") || upper.includes("MOUNTAIN UNDER")) {
      head = "WHY ZONE-7 MOUNTAIN UNDER?";
      tag = "ALTITUDE TOTALS";
      statKey = "ZONE7_UNDER";
      why =
        "High-altitude venue (Zone 7+ Mountain Ascent, >= 10 GP) aligned with a T1 Asymmetric Tempo Under (>= 2.5 pts). Thin air induces 2H leg fatigue and flat jump shots.";
    } else if (upper.includes("SLOW-GRIND") || upper.includes("SLOW GRIND")) {
      head = "WHY SLOW-GRIND UNDER?";
      tag = "TEMPO TOTALS SMASH";
      statKey = "SLOW_GRIND_UNDER";
      why =
        "Confirmed half-court grind (slow_pace <= 65.0, avg_pace <= 68.5, avg_ftr <= 35.0, >= 10 GP) aligned with T1 Under (>= 3.0 pts). Crushes even harder in Conference Tournaments & March Madness.";
    } else if (upper.includes("FAST-TEMPO")) {
      head = "WHY FAST-TEMPO FADE UNDER?";
      tag = "CBB v338 TOTALS";
      statKey = "SMASH";
      why =
        "Fades inflated high-total pace spots (>= 152.5 O/U, avg pace >= 71.5, mature conference/postseason) where DixPix's asymmetric T1 tempo projection sits >= 2.5 pts below Vegas.";
    } else if (upper.includes("CONF TOURNEY SPREAD GUARD") || upper.includes("CT_SPREAD_GUARD")) {
      head = "WHY CONF TOURNEY SPREAD GUARD?";
      tag = "POSTSEASON GUARD";
      why =
        "Blocks Tier B (X10) spread SMASH status during conference tournaments where neutral-floor fatigue and compressed rest create high spread variance.";
      rows.push(row("Effect", "Spread SMASH downgraded to TEASE", "var(--gold)"));
    } else if (upper.includes("TOURNEY STYLE GUARD") || upper.includes("POST_STYLE_GUARD")) {
      head = "WHY TOURNEY STYLE GUARD?";
      tag = "POSTSEASON GUARD";
      why =
        "Disables standalone X5 Press/Zone spread triggers during Conference Tournaments and March Madness, where single-elimination scout prep neutralizes regular-season scheme edges.";
      rows.push(row("Effect", "Standalone X5 spread SMASH paused in postseason", "var(--gold)"));
    }

    // --- 4. TIER A · P1 ELITE (CBB) ---
    else if (upper.includes("TIER A")) {
      head = "WHY TIER A · P1 ELITE?";
      tag = "ELITE CONVERGENCE";
      statKey = "TIER_A_X7";
      why =
        "Top-tier Men's CBB Block 3 convergence (X7): fades a 3+ win-streak opponent with a verified Last-5-Min Clutch FT% edge (>= 0.35), >= 1.5 pt Ridge gap, >= 8 GP, and <= 12.5 spread cap.";
      rows.push(row("Verified Hit Rate", "62.6%–63.0% (-110) | 74.8% Alt", "var(--emerald)"));
      if (g) {
        const tt = g.team_telemetry || {};
        const aTel = tt.away || g.away_telemetry || g.away_tel || {};
        const hTel = tt.home || g.home_telemetry || g.home_tel || {};
        const aFt = aTel.clutch_ft_pct ?? aTel.ft_pct;
        const hFt = hTel.clutch_ft_pct ?? hTel.ft_pct;
        if (aFt != null && hFt != null) {
          rows.push(row("Clutch / Season FT%", `${ctx.away} ${Number(aFt).toFixed(1)}% vs ${ctx.home} ${Number(hFt).toFixed(1)}%`, "var(--gold)"));
        }
      }
    }

    // --- 5. TIER B · P1 ELITE (CBB) ---
    else if (upper.includes("TIER B") || upper.includes("P1 ELITE")) {
      head = "WHY P1 ELITE · TIER B?";
      tag = "BLOCK 3 ELITE";
      statKey = upper.includes("TIER B") ? "TIER_B_X10" : "P1_ELITE";
      why =
        "Verified Tier B convergence (X10): tight spread (<= 6.5) with >= 1.5 pt Ridge gap, >= 10 GP maturity, Clutch Closer edge (>= 0.45), and Press/Zone style edge (>= 0.40).";
      rows.push(row("Verified Hit Rate", "56.0%–61.4% (-110) | 67.9%–71.4% Alt", "var(--cyan)"));
      rows.push(row("Filter Bucket", "P1 Elite (Tier A + Tier B)"));
    }

    // --- 6. X7 FADE HOT + CLUTCH FT (CBB) ---
    else if (upper.includes("X7") || (upper.includes("FADE HOT") && upper.includes("CLUTCH"))) {
      head = "WHY X7 FADE HOT + CLUTCH FT?";
      tag = "TIER A SIGNAL";
      statKey = "TIER_A_X7";
      why =
        "Triggers when fading an opponent inflated by a 3+ game win streak while holding a meaningful M12 Clutch Free Throw % advantage in the final 5 minutes.";
      rows.push(row("Out-of-Sample", "62.6% (-110) · 74.8% Alt", "var(--emerald)"));
      if (g) {
        const tt = g.team_telemetry || {};
        const aTel = tt.away || g.away_telemetry || g.away_tel || {};
        const hTel = tt.home || g.home_telemetry || g.home_tel || {};
        const aFt = aTel.clutch_ft_pct ?? aTel.ft_pct;
        const hFt = hTel.clutch_ft_pct ?? hTel.ft_pct;
        if (aFt != null && hFt != null) {
          rows.push(row("M12 Clutch FT%", `${ctx.away} ${Number(aFt).toFixed(1)}% vs ${ctx.home} ${Number(hFt).toFixed(1)}%`, "var(--emerald)"));
        }
      }
    }

    // --- 7. X5 PRESS / ZONE STYLE EDGE (CBB) ---
    else if (upper.includes("X5") || upper.includes("PRESS/ZONE")) {
      head = "WHY X5 PRESS / ZONE EDGE?";
      tag = "SCHEME MISMATCH";
      statKey = "TIER_E_X5";
      why =
        "Defensive scheme mismatch detected by Block 3: one team's Press or Zone defense directly exploits the opponent's ball-handling, turnover rate, or perimeter shot profile.";
      if (g) {
        const tt = g.team_telemetry || {};
        const aTel = tt.away || g.away_telemetry || g.away_tel || {};
        const hTel = tt.home || g.home_telemetry || g.home_tel || {};
        if (aTel.def_style || hTel.def_style) {
          rows.push(row("Defensive Styles", `${ctx.away} ${aTel.def_style || "BAL"} vs ${ctx.home} ${hTel.def_style || "BAL"}`, "var(--cyan)"));
        }
        if (aTel.stl_pct != null && hTel.stl_pct != null) {
          rows.push(row("Steal / Havoc %", `${ctx.away} ${Number(aTel.stl_pct).toFixed(1)}% vs ${ctx.home} ${Number(hTel.stl_pct).toFixed(1)}%`));
        }
      }
      rows.push(row("Trigger Gate", "Mature (>=10 GP) · >=1.25 pt Gap · >=0.35 P/Z Edge"));
    }

    // --- 8. OTHER BLOCK 3 X-SIGNALS ---
    else if (/\bX\d+\b/.test(upper)) {
      head = `WHY ${rawText}?`;
      tag = "BLOCK 3 SIGNAL";
      statKey = upper.includes("X10") ? "TIER_B_X10" : (upper.includes("X2") ? "TIER_D_X2" : (upper.includes("X1") ? "TIER_C_X1" : "SMASH"));
      why =
        "Verified Men's CBB Block 3 convergence trigger combining core efficiency margin with situational, defensive-style, pace, or late-game free-throw edges.";
      rows.push(row("Trigger", rawText, "var(--cyan)"));
    }

    // --- 9. MÉNAGE À TROIS / FLEX 6-PACK SLOTS ---
    else if (upper.includes("MÉNAGE") || upper.includes("MENAGE")) {
      head = `WHY ${rawText}?`;
      tag = "TOP 3 CORE";
      statKey = "MENAGE";
      why =
        "Ménage à Trois: one of the top 3 pre-kickoff/pre-tip plays on the entire board, ranked by highest non-quarantined Tip EV% (Football) or Block 3 Convergence Priority (Men's CBB). Strictly 1 play per game.";
      if (p) {
        rows.push(row("Tip EV · Win%", `${fmtSigned(p.tipEvPct ?? p.evPct, 1)}% EV · ${Number(p.tipModelPct ?? p.activeModelPct ?? 0).toFixed(1)}%`, "var(--gold)"));
      }
      rows.push(row("Ledger Vault", "Flagship 6-Pack (Ménage Core)"));
    } else if (upper.includes("FLEX")) {
      head = `WHY ${rawText}?`;
      tag = "6-PACK FLEX";
      statKey = "FLEX";
      why =
        "Slots #4–#6 rounding out the Flagship 6-Pack with balanced Spread/Total exposure, excluding extreme divergence outliers and blocked traps.";
      if (p) {
        rows.push(row("Tip EV · Win%", `${fmtSigned(p.tipEvPct ?? p.evPct, 1)}% EV · ${Number(p.tipModelPct ?? p.activeModelPct ?? 0).toFixed(1)}%`, "var(--cyan)"));
      }
      rows.push(row("Ledger Vault", "Flagship 6-Pack"));
    }

    // --- 10. RAW DOG / UPSET ALERT ---
    else if (upper.includes("RAW DOG") || upper.includes("UPSET")) {
      head = "WHY RAW DOG?";
      tag = "OUTRIGHT DOG";
      statKey = (league === "NCAA") ? "SHORT_RAW_DOG_ML" : "RAW_DOG_ML";
      why =
        league === "NCAA"
          ? "DixPix projects this Vegas underdog to win outright on the Moneyline, clearing the ≥ 58.7% NCAA outright win-probability floor and ≤ +300 odds cap."
          : "DixPix projects this Vegas underdog to win the game straight up on the Moneyline (> 50.0% win probability and ≤ +300 odds cap).";
      if (g && g.mlWinnerTeam) {
        rows.push(row("Projected Winner", `${g.mlWinnerTeam} (${g.mlWinnerProbPct}% Win)`, "var(--gold)"));
      }
      rows.push(row("Tier Access", upper.includes("LOCKED") ? "Unlock Balls Deep for full call" : "Unlocked · Tracked in ML Vault", "var(--gold)"));
    }

    // --- 11. SMASH / TEASE / PASS ---
    else if (upper === "SMASH") {
      head = `WHY SMASH${ctx.cellLine ? ` (${ctx.cellLine})` : ""}?`;
      tag = "HIGH CONVICTION";
      statKey = "SMASH";
      why =
        ctx.sport === "ncaab"
          ? "Cleared all Men's CBB Block 3 conviction & EV gates with zero divergence quarantine or Hot-Streak Veto."
          : "High-conviction mispricing: Model EV clears our ≥ +10.0% SMASH threshold (57.6%+ at -110) and passes all ML credibility, blowout, and divergence guardrails.";
      if (ctx.cellMarket) rows.push(row("Market", `${ctx.cellMarket} · ${ctx.cellLine}`));
      if (p) {
        rows.push(row("Win% · EV%", `${Number(p.activeModelPct ?? p.tipModelPct ?? 0).toFixed(1)}% · ${fmtSigned(p.evPct ?? p.tipEvPct, 1)}%`, "var(--emerald)"));
        if (p.quarterKellyPct != null) rows.push(row("Quarter-Kelly Stake", `${Number(p.quarterKellyPct).toFixed(2)}% (4% cap)`));
      } else if (ctx.cellFoot) {
        rows.push(row("Model Projection", ctx.cellFoot, "var(--emerald)"));
      }
    } else if (upper === "LEAN") {
      head = `WHY LEAN${ctx.cellLine ? ` (${ctx.cellLine})` : ""}?`;
      tag = "DIRECTIONAL LEAN";
      statKey = "LEAN";
      why =
        "Real directional model edge (1.0+ pt NFL / 1.75+ pt NCAA) sitting below our tightened 61%+ SMASH/Snipeshot gate. Monitor Wed–Fri injury/weather updates or use in alt cushions/teasers.";
      if (ctx.cellMarket) rows.push(row("Market", `${ctx.cellMarket} · ${ctx.cellLine}`));
      if (p) rows.push(row("Win% · EV%", `${Number(p.activeModelPct ?? p.tipModelPct ?? 0).toFixed(1)}% · ${fmtSigned(p.evPct ?? p.tipEvPct, 1)}%`, "var(--cyan)"));
    } else if (upper === "TEASE" || upper === "TOO_CLOSE") {
      head = `WHY TEASE${ctx.cellLine ? ` (${ctx.cellLine})` : ""}?`;
      tag = "SKIP / NO BET";
      statKey = "TEASE";
      why =
        "All Tease, No Squeeze: sits in the -18.9% to +9.9% EV buffer (or below ML credibility floor) where sportsbook juice eats the edge. Quarantined out of core Ledger hit rates so coin-flips don't dilute conviction plays.";
      if (ctx.cellMarket) rows.push(row("Market", `${ctx.cellMarket} · ${ctx.cellLine}`));
      if (p) {
        rows.push(row("Win% · EV%", `${Number(p.activeModelPct ?? p.tipModelPct ?? 0).toFixed(1)}% · ${fmtSigned(p.evPct ?? p.tipEvPct, 1)}%`));
      } else if (ctx.cellFoot) {
        rows.push(row("Model Projection", ctx.cellFoot));
      }
      rows.push(row("Guidance", "Pass straight or use only for Alt/Teaser", "var(--cyan)"));
    } else if (upper === "PASS") {
      head = `WHY PASS${ctx.cellLine ? ` (${ctx.cellLine})` : ""}?`;
      tag = "PUBLIC TRAP";
      statKey = "PASS";
      why =
        (p && Array.isArray(p.gatekeeperFlags) && p.gatekeeperFlags[0]) ||
        "Definitive fade: Model EV drops to ≤ -19.0% (exact -110 mirror of SMASH) or trips a hard guardrail veto. Backing the opposite side qualifies for Porky's Safe Floor Fades.";
      if (ctx.cellMarket) rows.push(row("Market", `${ctx.cellMarket} · ${ctx.cellLine}`));
      if (p) {
        rows.push(row("Win% · EV%", `${Number(p.activeModelPct ?? p.tipModelPct ?? 0).toFixed(1)}% · ${fmtSigned(p.evPct ?? p.tipEvPct, 1)}%`, "var(--red)"));
      } else if (ctx.cellFoot) {
        rows.push(row("Model Projection", ctx.cellFoot, "var(--red)"));
      }
      rows.push(row("Ledger Vault", "Grenades Dodged / Porky's"));
    }

    // --- 12. DAVINCI CUSTOM SCRIPT ---
    else if (upper.includes("CUSTOM")) {
      head = "WHY CUSTOM?";
      tag = "DAVINCI ACTIVE";
      why =
        "Active DaVinci dual-slider game-script override applied to this matchup, dynamically bending fair projections, win %, and EV% in real time.";
      if (g && g.daVinciScript) {
        rows.push(row("Spread Shift", fmtSigned(g.daVinciScript.spreadDelta, 1) + " pts", "var(--gold)"));
        rows.push(row("Total Shift", fmtSigned(g.daVinciScript.totalDelta, 1) + " pts", "var(--gold)"));
      }
    }

    // --- 13. NEUTRAL SITE / B2B / MTE ---
    else if (upper.includes("NEUTRAL")) {
      head = "WHY NEUTRAL SITE?";
      tag = "0.0 HFA";
      why =
        "Played on a neutral court/field rather than a team's home venue. Standard Home Field / Home Floor Advantage (HFA) is zeroed out to 0.0 points in the pricing engine.";
      const v = g && (g.venue_label || g.venueLabel || g.arena || (raw && (raw.bowl_name || raw.venue_name)));
      if (v) rows.push(row("Venue", v, "var(--cyan)"));
    } else if (upper.includes("B2B") || upper.includes("MTE")) {
      head = "WHY B2B / MTE?";
      tag = "SCHEDULE FATIGUE";
      why =
        "Back-to-Back game or Multi-Team Event (tournament) spot. Flags compressed turnaround fatigue, shortened prep, and neutral-gym shooting variance in M8/M11.";
      if (g && (g.venue_label || g.venueLabel || g.arena)) rows.push(row("Venue", g.venue_label || g.venueLabel || g.arena, "var(--cyan)"));
    }

    // --- 14. ALTITUDE / ELEVATION PILLS ---
    else if (/\bZ\d+\b|FT\b|ASCENT|DESCENT/.test(upper)) {
      head = "WHY ELEVATION ZONE?";
      tag = "M11 ALTITUDE";
      const elev = g && (g.elevActive || g.elevMatrix);
      why =
        "M11 10-Zone Fibonacci Elevation physics: measures net altitude climb (ascent = thinner air, longer kicks & 4Q hypoxic fatigue for visitors) or descent relative to the road team's home stadium.";
      rows.push(row("Elevation Tag", rawText, "var(--cyan)"));
      if (elev && elev.deltaFeet != null) {
        rows.push(row("Net Climb", `${fmtSigned(elev.deltaFeet, 0)} ft (${elev.direction || ""})`));
      }
      if (g && g.m7 && g.m7.airDensityRho != null) {
        rows.push(row("Air Density (ρ)", `${Number(g.m7.airDensityRho).toFixed(3)} kg/m³`));
      }
    }

    // --- 15. WEATHER / DOME / WIND / RAIN / SNOW / FREEZE PILLS ---
    else if (/°F|MPH|DOME|RAIN|SNOW|WIND|FREEZE/.test(upper)) {
      head = "WHY STADIUM WEATHER?";
      tag = "M7 BALLISTICS";
      why =
        (g && g.weatherImpact && g.weatherImpact.summary) ||
        (upper.includes("DOME")
          ? "Climate-controlled indoor stadium (72°F, 0 mph wind). Removes wind friction and slightly extends field-goal carry distance."
          : "Live Open-Meteo kickoff-hour weather driving M7 air density (ρ), field-goal carry shift (ΔD_FG), passing efficiency, and smooth wind/precip total drag.");
      rows.push(row("Kickoff Weather", rawText, "var(--cyan)"));
      if (g && g.m7) {
        if (g.m7.airDensityRho != null) rows.push(row("Air Density (ρ)", `${Number(g.m7.airDensityRho).toFixed(3)} kg/m³`));
        if (g.m7.fgRangeShiftYards != null) rows.push(row("FG Carry Shift", `${fmtSigned(g.m7.fgRangeShiftYards, 1)} yds`));
      }
      if (g && g.weatherImpact && g.weatherImpact.score != null) {
        rows.push(row("M7 Weather Score", `${g.weatherImpact.score} / 10`));
      }
    }

    // --- 16. LEDGER OUTCOMES ---
    else if (upper.includes("BB") || upper.includes("BLUE BALLS")) {
      head = "WHY BLUE BALLS (BB)?";
      tag = "≤ 3.0 PT MISS";
      why =
        "Missed covering the raw Vegas line by 3.0 points or less. Tracked separately to expose near-misses where Balls Deep's 2-Key Alts or Safe Cushions convert heartbreak losses into wins.";
    } else if (upper.includes("DODGED")) {
      head = "WHY GRENADE DODGED?";
      tag = "TRAP AVOIDED";
      why =
        "A ≤ -19.0% EV PASS trap flagged pre-game that subsequently failed to cover—confirming the filter protected your bankroll.";
    } else if (upper === "ML DOG" || upper === "DOG" || upper === "FAV") {
      head = `WHY ${upper}?`;
      tag = "ML ROLE";
      why =
        upper === "FAV"
          ? "Listed as the Vegas Moneyline favorite (negative American odds)."
          : "Projected outright winner or Vegas Moneyline underdog (plus-money American odds).";
    }

    // --- 17. LEAGUE / ENGINE BADGES ---
    else if (upper === "NFL" || upper === "NCAA" || upper === "NCAAB") {
      head = `${upper} QUANT ENGINE`;
      tag = "CALIBRATION";
      if (upper === "NFL") {
        why = "Priced by the isolated NFL v253.2 Core (4-regime position-unit EPA, Universal All-Position 3-Path + 5-Game Fibonacci Fade across 12 positions, 25-Yr EB Cliffs, Platt+EB Layer-2 & k_ML = 0.140).";
      } else if (upper === "NCAA") {
        why = "Priced by the isolated NCAA v1.0 Core (Layer-1 C4 15-Pass Margin + Adj EPA/play + Trench/ST + Blue-Chip Path-3 Fib5, Layer-2 C8 Market Residual, 23-Yr Real-Line Verified Badges & NY6/Bowl Guards).";
      } else {
        why = "Priced by the isolated Men's CBB Hardwood Engine (M12 Steals/Blocks/Clutch FT + M13 Glass Control + Block 3 Convergence gates).";
      }
    }

    // --- 18. VENUE / ARENA CITY PILL ---
    else if (el.classList.contains("weather-pill")) {
      head = "ARENA & HOME FLOOR";
      tag = "VENUE CONTEXT";
      why =
        "Verified game location synced to the pricing engine. True campus home arenas receive calibrated Home Floor Advantage (HFA); neutral courts zero HFA out.";
      rows.push(row("Location", rawText, "var(--cyan)"));
      if (g && (g.venue_label || g.venueLabel || g.arena)) rows.push(row("Arena", g.venue_label || g.venueLabel || g.arena));
    }

    // --- 19. GENERIC FALLBACK ---
    else {
      head = `BADGE: ${rawText}`;
      tag = "CLASSIFICATION";
      why = "Active DixPix model classification or status tag assigned to this matchup by the live quantitative engine.";
    }

    if (statKey) appendStatsRows(rows, ctx.sport, league, statKey);

    return `
      <div class="dp-pop-head"><span>${esc(head)}</span><span>${esc(tag)}</span></div>
      <div class="dp-pop-why">${esc(why)}</div>
      ${rows.length ? `<div class="dp-pop-rows">${rows.join("")}</div>` : ""}
    `;
  }

  // =========================================================================
  // 5. TARGET RESOLUTION, POSITIONING & DELEGATED EVENTS
  // =========================================================================
  function positionPopover(el) {
    const pop = ensurePopover();
    const r = el.getBoundingClientRect();
    const pw = pop.offsetWidth || 335;
    const ph = pop.offsetHeight || 150;
    const pad = 12;

    let left = r.left + r.width / 2 - pw / 2;
    left = Math.max(pad, Math.min(window.innerWidth - pw - pad, left));

    let top = r.top - ph - 10;
    if (top < pad) top = r.bottom + 10;
    if (top + ph > window.innerHeight - pad) {
      top = Math.max(pad, window.innerHeight - ph - pad);
    }

    pop.style.left = Math.round(left) + "px";
    pop.style.top = Math.round(top) + "px";
  }

  function showTarget(target) {
    const html =
      target.type === "badge"
        ? buildBadgeHTML(target.el)
        : buildFootballCellHTML(target.el);
    if (!html) {
      hide();
      return;
    }
    const pop = ensurePopover();
    pop.innerHTML = html;
    pop.classList.add("show");
    document.body.classList.add("dp-badge-tip-open");
    activeEl = target.el;
    positionPopover(target.el);
  }

  function hide() {
    if (popEl) popEl.classList.remove("show");
    document.body.classList.remove("dp-badge-tip-open");
    activeEl = null;
  }

  function findTarget(node) {
    if (!node || !node.closest) return null;
    if (node.closest("#dp-badge-popover")) return null;
    if (node.closest("button, .add-btn, .mini-add-btn, input, select")) return null;

    // 1. Badges & weather/venue pills take priority (Football & CBB)
    const badge = node.closest(".badge, .weather-pill");
    if (badge && !badge.hasAttribute("data-tip-key")) {
      return { type: "badge", el: badge };
    }

    // 2. Football market cells & single-market pick rows (that don't already have native [data-tip-key])
    const cell = node.closest(".market-cell");
    if (cell && !cell.hasAttribute("data-tip-key") && !cell.closest("[data-tip-key]")) {
      const lineEl = cell.querySelector(".mc-line");
      const lineTxt = lineEl ? lineEl.textContent.trim().toUpperCase() : "";
      if (lineTxt && lineTxt !== "N/A" && lineTxt !== "--") {
        return { type: "cell", el: cell };
      }
    }

    const pickRow = node.closest(".pick-row");
    if (pickRow && !pickRow.hasAttribute("data-tip-key")) {
      return { type: "cell", el: pickRow };
    }

    return null;
  }

  function init() {
    injectStyles();
    ensurePopover();
    refreshCaches();

    const isTouchOnly = () => Boolean(window.matchMedia && window.matchMedia("(hover: none)").matches);

    document.addEventListener("mouseover", (e) => {
      if (isTouchOnly()) return;
      const t = findTarget(e.target);
      if (t) {
        if (t.el !== activeEl) showTarget(t);
      } else if (activeEl) {
        hide();
      }
    });

    document.addEventListener("mouseout", (e) => {
      if (isTouchOnly() || !activeEl) return;
      const to = findTarget(e.relatedTarget);
      if (!to) hide();
    });

    // Click/tap support on BOTH desktop and mobile for header badges without blocking market-cell clicks
    document.addEventListener("click", (e) => {
      const t = findTarget(e.target);
      if (!t || t.type !== "badge") {
        if (activeEl) hide();
        return;
      }
      if (t.el.closest(".market-cell")) return;
      e.stopPropagation();
      if (activeEl === t.el) hide();
      else showTarget(t);
    });

    window.addEventListener("scroll", hide, true);
    window.addEventListener("resize", hide);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
