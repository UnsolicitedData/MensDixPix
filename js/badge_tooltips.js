/**
 * DIXPIX — UNIVERSAL CARD & BADGE EXPLAINER POPOVERS (v3.6 — NFL v253.2 ALL-POS 3-PATH FIB5 + NCAA v1.0 ISOLATED C4/C8 BADGES & GUARDS + COMBINATORIC ANCHOR RR/PATENT/YANKEE/L15/L31/HEINZ + ZERO-EMOJI WIN97 SKIN LOCK + ROSTER TXN TOOLTIPS + UNIFIED 6-PACK + KICKER P3 & ST TOOLTIPS + SHARED DATA STORE + TEAM_TELEMETRY FIX + v337 CBB BADGES)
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

    // Concise plain-English classification reason
    if (p && Array.isArray(p.gatekeeperFlags) && p.gatekeeperFlags.length) {
      why = p.gatekeeperFlags[0];
    } else if (tierTag === "DIVERGENCE") {
      why = `Quarantined outlier: DixPix's fair line exceeds our ${footballDivergenceCapLabel(league, mk, g && g.top25SpreadQuarantined)} cap. Verify QB, injury, or portal news before betting.`;
    } else if (tierTag === "SMASH") {
      why =
        league === "NFL"
          ? "High-conviction NFL mispricing: position-unit EPA, trenches, QB 1–100 rating & M7 weather clear the ≥ +10.0% EV SMASH gate inside divergence caps."
          : "High-conviction NCAA FBS mispricing: 15-pass Ridge SOS, pace & stadium physics clear the ≥ +10.0% EV SMASH gate inside divergence caps.";
    } else if (tierTag === "PASS") {
      why = "Hard fade / public trap: negative expected value (≤ -19.0% EV) or guardrail-blocked spot. Avoid straight or look to Porky's Safe Floor Fade on the opposite side.";
    } else {
      why = "All Tease, No Squeeze: real directional lean, but the edge sits below our +10.0% SMASH threshold (or ML credibility floor). Skipped from core Ledger win rates.";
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
      <div class="dp-pop-why">${esc(why)}</div>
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
    const rows = [];

    if (ctx.matchup) rows.push(row("Matchup", ctx.matchup));

    // --- 1. DIVERGENCE QUARANTINE ---
    if (upper.includes("DIVERGENCE")) {
      head = "WHY MARKET DIVERGENCE?";
      tag = "QUARANTINED";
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

    // --- 3b. NFL v253.2 & NCAA v1.0 DIAMOND, SNIPESHOT, GUARDS & COMBINATORIC ANCHOR ---
    else if (upper.includes("NY6/CFP") || upper.includes("NY6_CFP")) {
      head = "WHY NY6 / CFP GUARD?";
      tag = "NCAA v1.0 GUARD";
      why =
        "Quarantines NY6 and College Football Playoff spreads & MLs from SMASH/Anchor status. Across 23 seasons of real lines, NY6/CFP spreads hit just 40.86% (-21.99% ROI) due to hyper-efficient market pricing and month-long prep variance.";
      rows.push(row("23-Yr Historical Trap", "40.86% ATS (-21.99% ROI)", "var(--gold)"));
      rows.push(row("Effect", "Spread & ML SMASH quarantined", "var(--gold)"));
    } else if (upper.includes("BOWL DOG GUARD") || upper.includes("BOWL GUARD")) {
      head = "WHY BOWL DOG GUARD?";
      tag = "NON-CFP VETO";
      why =
        "Protects against Non-CFP Bowl underdog blowouts caused by transfer-portal attrition, opt-outs, QB1 scratches, head-coach departures, or >= 2.0-pt sharp reverse steam against the dog.";
      rows.push(row("Trigger", "Portal / HC / QB1 Attrition or Rev Steam", "var(--red)"));
    } else if (upper.includes("ROSTER CLIFF")) {
      head = "WHY ROSTER CLIFF (ALL-POS 3-PATH FIB5)?";
      tag = "NFL v253.2 WIRE";
      why =
        "Verified pre-game injury/depth cliff detected across any of the 12 NFL position groups (QB, WR, RB, TE, OT, IOL, EDGE, IDL, LB, CB, S, K) using 3-Path replacement math (Current -> Vet L3 -> Draft Pedigree) and the 5-Game Golden-Ratio Fibonacci Fade [1.00, 0.62, 0.38, 0.24, 0.15, 0.00].";
      rows.push(row("Fade Window", "Games 1–5 (100% baked by Game 6+)", "var(--cyan)"));
    } else if (upper.includes("W17-18 REST") || upper.includes("REST GUARD")) {
      head = "WHY W17-18 REST GUARD?";
      tag = "NFL v253.2 GUARD";
      why =
        "Late regular-season (Weeks 17–18) playoff-seeding rest & motivation guardrail protecting against unpriced starter resting or tanking incentives.";
      rows.push(row("Effect", "Tightens SMASH & ML conviction gates", "var(--gold)"));
    } else if (upper.includes("STRETCH CORE")) {
      head = "WHY DIAMOND STRETCH CORE?";
      tag = "NCAA v1.0 DIAMOND";
      why =
        "NCAA v1.0 Late-Season Stretch Core (Weeks 12–15 & Conference Championships): Pure Layer-1 C4 physics divergence >= 3.50 pts with C4 & C8 dual-core directional agreement.";
      rows.push(row("23-Yr Verified ATS", "55.31% Full (55.30% Pre / 55.32% Post-NIL)", "var(--emerald)"));
    } else if (upper.includes("ELITE RESIDUAL")) {
      head = "WHY DIAMOND ELITE RESIDUAL?";
      tag = "NCAA v1.0 DIAMOND";
      why =
        "NCAA v1.0 Layer-2 C8 Market-Residual outlier (>= 2.25 pts) backed by era-invariant Stuff Rate, Line Yards, Special Teams EPA, and Talent/Portal priors (favorites strictly require Trench/ST >= +1.0 outside W5–11 mid-band traps).";
      rows.push(row("Post-NIL Verified", "54.4% ATS · Zero Box-Score Leakage", "var(--emerald)"));
    } else if (upper.includes("SHORT RAW DOG")) {
      head = "WHY DIAMOND SHORT RAW DOG ML?";
      tag = "NCAA v1.0 DIAMOND";
      why =
        "NCAA v1.0 Short Underdog Moneyline flip: Vegas underdog <= +3.5 (<= +185) where Layer-2 C8 flips the dog into an outright favorite with >= 1.25 pts of spread edge.";
      rows.push(row("23-Yr Verified SU", "58.39% SU (~+24.8% ROI) · 60.0% Post-NIL", "var(--emerald)"));
    } else if (upper.includes("RANKED DOG ML")) {
      head = "WHY DIAMOND RANKED DOG ML?";
      tag = "NCAA v1.0 DIAMOND";
      why =
        "NCAA v1.0 Top-25 Underdog Ambush: Ranked underdog facing an unranked favorite (<= +200 ML) with >= 0.75 pts C8 edge and >= 44% outright win probability.";
      rows.push(row("Post-NIL Profile", "~+12.7% Est. ROI (DOG_TOP25_ONLY)", "var(--emerald)"));
    } else if (upper.includes("EARLY W1-4")) {
      head = "WHY DIAMOND EARLY W1-4 TOTAL?";
      tag = "NCAA v1.0 TOTALS";
      why =
        "NCAA v1.0 Early-Season Totals (Weeks 1–4): |T1 gap| >= 2.50 pts exploiting early-season market miscalibration before sportsbook tempo/scoring priors fully converge.";
      rows.push(row("23-Yr Verified", "60.09% (+14.71% ROI) · 72.5% +4.0 Safe", "var(--emerald)"));
    } else if (upper.includes("WIDE-GAP")) {
      head = "WHY DIAMOND WIDE-GAP TOTAL?";
      tag = "NCAA v1.0 TOTALS";
      why =
        "NCAA v1.0 Wide-Gap Totals trigger: clean T1 Fair Total diverges >= 4.50 pts (up to 7.5 cap) from Vegas with Dome-Under trap retired and Service Academy penalty calibrated.";
      rows.push(row("23-Yr Verified", "55.12% (+5.24% ROI excl. 55.5)", "var(--emerald)"));
    } else if (upper.includes("BLUE MOON") || upper.includes("BLUE-MOON") || upper.includes("GALE") || upper.includes("DOUBLE-UNDER")) {
      head = `WHY ${rawText}?`;
      tag = "DIAMOND TIER";
      why =
        league === "NCAA"
          ? "NCAA v1.0 Diamond Blue Moon Dog: Underdog with Layer-2 C8 residual >= 1.50 pts (or >= 1.25 + Trench/ST >= +1.0) verified across 23 seasons (54.3% Full / 55.1% Post-NIL), or Gale/Storm outdoor Under (>= 18 mph)."
          : "NFL v253.2 Diamond in the Rough ('Once in a Blue Moon'): highest-conviction multi-factor convergence verified across 25 NFL seasons (6,721 games). Fires on Underdog/Dome-Cold/Playoff Core >=3.0 spreads, Heavy OL+K or Gale Wind >=18 / Double-Under totals, or p>=55% / Playoff Dual-Core Raw Dog MLs.";
      rows.push(row("Verified Tier", league === "NCAA" ? "55.1% Post-NIL ATS · 67.7% +3.5 Alt" : "66–76% Spreads · 60–70% Totals · +32–50% ML ROI", "var(--emerald)"));
    } else if (upper.includes("FAV CONFLUENCE") || upper.includes("DOG SMASH") || upper.includes("SNIPESHOT")) {
      head = `WHY ${rawText}?`;
      tag = "WEEKLY SNIPESHOT";
      why =
        league === "NCAA"
          ? "NCAA v1.0 Snipeshot Tier: Underdog with C8 >= 1.00 (54.3% Full / 55.1% Post-NIL), Strict Favorite Confluence (C8 >= 2.0 + C4 >= 2.5 + Trench/ST >= +1.0 outside W5–11 trap), or Block-3 Totals (Wind >= 15, Dry Over >= +3.0, Alt Z7+ Under, High-Total >= 60 Under)."
          : "NFL v253.2 Weekly Snipeshot: disciplined conviction tier verified across 25 NFL seasons. Requires Core >=3.0 or Dual-Core (B0 & C4 same side >=2.5) on spreads, Pure 3-Pillar Totals (Wind>=15, OL+K<=-0.35, Calm Mkt-Rev>=2.5), or k_ML=0.140 Dog ML EV>=10%.";
      rows.push(row("Verified Tier", league === "NCAA" ? "54.2% Dog EB · 54.0% Block-3 Totals" : "59.9% Spreads · 56.5% Totals · +19.9% ML ROI", "var(--cyan)"));
    } else if (upper.includes("ANCHOR")) {
      head = "WHY COMBINATORIC PARLAY ANCHOR?";
      tag = league === "NCAA" ? "NCAA v1.0 ANCHOR" : "NFL v253.2 ANCHOR";
      why =
        league === "NCAA"
          ? "NCAA v1.0 calibrated favorite anchor (-181 to -350 with EV >= +2.5% or C8 >= 1.50 + Trench aligned, non-NY6). Built to stabilize multi-leg Round Robin, Patent, Yankee, Lucky 15, Lucky 31, and Heinz tickets."
          : "NFL v253.2 calibrated favorite anchor (-181 to -350 with >= 0% EV at k_ML = 0.140; 73.0% hit rate across 5/5 profitable 5-year eras). Designed to anchor Round Robin, Patent, Yankee, Lucky 15, Lucky 31, and Heinz tickets.";
      rows.push(row("Eligible Tickets", "RR / Patent / Yankee / Lucky 15 / Lucky 31 / Heinz", "var(--cyan)"));
      rows.push(row("Calibration", league === "NCAA" ? "k_ML = 0.105 (Non-NY6 Only)" : "k_ML = 0.140 · 73.0% 25-Yr Hit%", "var(--emerald)"));
    }

    // --- 4. TIER A · P1 ELITE (CBB) ---
    else if (upper.includes("TIER A")) {
      head = "WHY TIER A · P1 ELITE?";
      tag = "ELITE CONVERGENCE";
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
      why =
        "Verified Tier B convergence (X10): tight spread (<= 6.5) with >= 1.5 pt Ridge gap, >= 10 GP maturity, Clutch Closer edge (>= 0.45), and Press/Zone style edge (>= 0.40).";
      rows.push(row("Verified Hit Rate", "56.0%–61.4% (-110) | 67.9%–71.4% Alt", "var(--cyan)"));
      rows.push(row("Filter Bucket", "P1 Elite (Tier A + Tier B)"));
    }

    // --- 6. X7 FADE HOT + CLUTCH FT (CBB) ---
    else if (upper.includes("X7") || (upper.includes("FADE HOT") && upper.includes("CLUTCH"))) {
      head = "WHY X7 FADE HOT + CLUTCH FT?";
      tag = "TIER A SIGNAL";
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
      why =
        "Verified Men's CBB Block 3 convergence trigger combining core efficiency margin with situational, defensive-style, pace, or late-game free-throw edges.";
      rows.push(row("Trigger", rawText, "var(--cyan)"));
    }

    // --- 9. MÉNAGE À TROIS / FLEX 6-PACK SLOTS ---
    else if (upper.includes("MÉNAGE") || upper.includes("MENAGE")) {
      head = `WHY ${rawText}?`;
      tag = "TOP 3 CORE";
      why =
        "Ménage à Trois: one of the top 3 pre-kickoff/pre-tip plays on the entire board, ranked by highest non-quarantined Tip EV% (Football) or Block 3 Convergence Priority (Men's CBB). Strictly 1 play per game.";
      if (p) {
        rows.push(row("Tip EV · Win%", `${fmtSigned(p.tipEvPct ?? p.evPct, 1)}% EV · ${Number(p.tipModelPct ?? p.activeModelPct ?? 0).toFixed(1)}%`, "var(--gold)"));
      }
      rows.push(row("Ledger Vault", "Flagship 6-Pack (Ménage Core)"));
    } else if (upper.includes("FLEX")) {
      head = `WHY ${rawText}?`;
      tag = "6-PACK FLEX";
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
    } else if (upper === "TEASE" || upper === "TOO_CLOSE") {
      head = `WHY TEASE${ctx.cellLine ? ` (${ctx.cellLine})` : ""}?`;
      tag = "SKIP / LEAN ONLY";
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

    // Touch support: tap header badges on mobile without blocking market-cell selection
    document.addEventListener("click", (e) => {
      const t = findTarget(e.target);
      if (!t || t.type !== "badge") {
        if (activeEl) hide();
        return;
      }
      if (t.el.closest(".market-cell")) return;
      if (window.matchMedia && window.matchMedia("(hover: none)").matches) {
        e.stopPropagation();
        if (activeEl === t.el) hide();
        else showTarget(t);
      }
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
