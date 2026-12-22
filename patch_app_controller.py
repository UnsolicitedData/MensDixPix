#!/usr/bin/env python3
"""Surgical patcher for js/app_controller.js (v272.0 -> v272.1).
Syncs Proj to v250_model, unfreezes Balls Deep Win%/EV%, and adds visual LEAN tier.
"""
import shutil
from pathlib import Path

TARGET = Path("js/app_controller.js")
if not TARGET.exists():
    TARGET = Path("app_controller.js")
if not TARGET.exists():
    raise SystemExit("Could not find js/app_controller.js or app_controller.js")

raw = TARGET.read_text(encoding="utf-8")
crlf = "\r\n" in raw
src = raw.replace("\r\n", "\n")

def must_replace(text: str, old: str, new: str, label: str) -> str:
    n = text.count(old)
    if n == 0:
        raise RuntimeError(f"[{label}] Anchor not found!")
    if n > 1:
        raise RuntimeError(f"[{label}] Ambiguous anchor ({n} matches)!")
    return text.replace(old, new, 1)

# 1. Version bump in header
src = must_replace(
    src,
    "MASTER UI & RESEARCH CONTROLLER (v272.0 —",
    "MASTER UI & RESEARCH CONTROLLER (v272.1 — v253.2/v1.0 PROJ PARITY + BALLS DEEP UNFREEZE + LEAN TIER +",
    "header"
)

# 2. Add optional isLean styling to getTierColor & renderTierBadgeHTML
src = must_replace(
    src,
    """function getTierColor(tierBadge) {
    if (tierBadge === "SMASH") return "var(--emerald)";
    if (tierBadge === "DIVERGENCE") return "var(--gold)";
    if (tierBadge === "PASS") return "var(--red)";
    return "var(--text-2)";
}

function renderTierBadgeHTML(tierBadge) {
    if (tierBadge === "SMASH") return `<span class="badge b-smash">SMASH</span>`;
    if (tierBadge === "DIVERGENCE") return `<span class="badge b-gold">DIVERGENCE</span>`;
    if (tierBadge === "PASS") return `<span class="badge b-pass">PASS</span>`;
    return `<span class="badge b-muted">TEASE</span>`;
}""",
    """function getTierColor(tierBadge, isLean = false) {
    if (tierBadge === "SMASH") return "var(--emerald)";
    if (tierBadge === "DIVERGENCE") return "var(--gold)";
    if (tierBadge === "PASS") return "var(--red)";
    if (isLean) return "var(--cyan)";
    return "var(--text-2)";
}

function renderTierBadgeHTML(tierBadge, isLean = false) {
    if (tierBadge === "SMASH") return `<span class="badge b-smash">SMASH</span>`;
    if (tierBadge === "DIVERGENCE") return `<span class="badge b-gold">DIVERGENCE</span>`;
    if (tierBadge === "PASS") return `<span class="badge b-pass">PASS</span>`;
    if (isLean) return `<span class="badge b-cyan" style="opacity:0.88;">LEAN</span>`;
    return `<span class="badge b-muted">TEASE</span>`;
}""",
    "tier_helpers"
)

# 3. Sync fairHomeSpread & baseTelemetryTotal to Python v250_model (v253.x / v1.x)
src = must_replace(
    src,
    """            const psiBd = Number((m9Bd.fairHomeSpread - m9Base.fairHomeSpread).toFixed(2));
            const psi11_12 = (mode === "tip") ? 0 : Number((m9.fairHomeSpread - m9Base.fairHomeSpread).toFixed(2));

            const windMph = envPayload.is_dome ? 0 : (envPayload.wind_mph || 0);
            const windPenalty = Math.max(0, (windMph - 10.0) * 0.25);
            const totalIntercept = (gameLeague === "NCAA") ? 51.450 : MODEL_TOTAL_INTERCEPT;

            let baseTelemetryTotal;
            if (typeof calcIndependentTotalTip === "function") {
                baseTelemetryTotal = calcIndependentTotalTip(homeTel, awayTel, gameLeague, windMph, m8.delayTotalDragPts, envPayload);
            } else {
                const epaSum = Math.max(-0.20, Math.min(0.20, (homeTel.net_epa_per_play || 0) + (awayTel.net_epa_per_play || 0)));
                baseTelemetryTotal = Number(Math.max(28.0, Math.min(78.0, totalIntercept + (epaSum * playScaler) - windPenalty)).toFixed(1));
            }""",
    """            const _vmAuth = game.v250_model || null;
            const _vmVer = String((_vmAuth && _vmAuth.engine_version) || "");
            const _useAuthV253OrV1 = Boolean(_vmAuth && (_vmVer.startsWith("v253.") || _vmVer.startsWith("v1.")));
            if (_useAuthV253OrV1) {
                const _authSp = (_vmAuth.fair_home_sp !== undefined && _vmAuth.fair_home_sp !== null)
                    ? Number(_vmAuth.fair_home_sp)
                    : ((_vmAuth.c4_fair_sp !== undefined && _vmAuth.c4_fair_sp !== null) ? Number(_vmAuth.c4_fair_sp) : null);
                if (_authSp !== null && !isNaN(_authSp)) {
                    const _spDeltaBd = Number((m9Bd.fairHomeSpread - m9Base.fairHomeSpread).toFixed(2));
                    const _spDeltaAct = Number((m9.fairHomeSpread - m9Base.fairHomeSpread).toFixed(2));
                    const _clampNoFlip = (baseSp, rawNext) => {
                        const baseDiff = vegasHomeSpread - baseSp;
                        const nextDiff = vegasHomeSpread - rawNext;
                        if (baseDiff > 0 && nextDiff <= 0) return Number((vegasHomeSpread - 0.10).toFixed(2));
                        if (baseDiff < 0 && nextDiff >= 0) return Number((vegasHomeSpread + 0.10).toFixed(2));
                        return Number(rawNext.toFixed(2));
                    };
                    m9Base.fairHomeSpread = Number(_authSp.toFixed(2));
                    m9Bd.fairHomeSpread = _clampNoFlip(m9Base.fairHomeSpread, m9Base.fairHomeSpread + _spDeltaBd);
                    if (mode === "tip") m9.fairHomeSpread = m9Base.fairHomeSpread;
                    else if (mode === "balls_deep") m9.fairHomeSpread = m9Bd.fairHomeSpread;
                    else m9.fairHomeSpread = Number((m9Base.fairHomeSpread + _spDeltaAct).toFixed(2));
                }
            }

            const psiBd = Number((m9Bd.fairHomeSpread - m9Base.fairHomeSpread).toFixed(2));
            const psi11_12 = (mode === "tip") ? 0 : Number((m9.fairHomeSpread - m9Base.fairHomeSpread).toFixed(2));

            const windMph = envPayload.is_dome ? 0 : (envPayload.wind_mph || 0);
            const windPenalty = Math.max(0, (windMph - 10.0) * 0.25);
            const totalIntercept = (gameLeague === "NCAA") ? 51.450 : MODEL_TOTAL_INTERCEPT;

            let baseTelemetryTotal;
            if (typeof calcIndependentTotalTip === "function") {
                baseTelemetryTotal = calcIndependentTotalTip(homeTel, awayTel, gameLeague, windMph, m8.delayTotalDragPts, envPayload);
            } else {
                const epaSum = Math.max(-0.20, Math.min(0.20, (homeTel.net_epa_per_play || 0) + (awayTel.net_epa_per_play || 0)));
                baseTelemetryTotal = Number(Math.max(28.0, Math.min(78.0, totalIntercept + (epaSum * playScaler) - windPenalty)).toFixed(1));
            }
            if (_useAuthV253OrV1) {
                const _authTot = (_vmAuth.fair_tot !== undefined && _vmAuth.fair_tot !== null)
                    ? Number(_vmAuth.fair_tot)
                    : ((_vmAuth.tot_fair !== undefined && _vmAuth.tot_fair !== null) ? Number(_vmAuth.tot_fair) : null);
                if (_authTot !== null && !isNaN(_authTot)) {
                    baseTelemetryTotal = Number(_authTot.toFixed(1));
                }
            }""",
    "v250_model_proj_sync"
)

# 4. Unfreeze Balls Deep Win% / EV% while keeping Just the Tip locked 1:1 to _calP
src = must_replace(
    src,
    """                    if (_isIsolatedV253OrV1 && !_isCustomDvEarly && prop.model_win_prob !== undefined && prop.model_win_prob !== null && (prop.market_type === "spread" || prop.market_type === "total" || prop.market_type === "moneyline")) {
                        const _calP = Math.max(0.005, Math.min(0.995, Number(prop.model_win_prob)));
                        tipModelProb = _calP;
                        if (mode === "tip" || mode === "balls_deep") {
                            activeModelProb = _calP;
                        }
                    }""",
    """                    if (_isIsolatedV253OrV1 && !_isCustomDvEarly && prop.model_win_prob !== undefined && prop.model_win_prob !== null && (prop.market_type === "spread" || prop.market_type === "total" || prop.market_type === "moneyline")) {
                        const _calP = Math.max(0.005, Math.min(0.995, Number(prop.model_win_prob)));
                        const _bdShift = Math.max(-0.04, Math.min(0.04, bdModelProb - tipModelProb));
                        tipModelProb = _calP;
                        bdModelProb = Math.max(0.005, Math.min(0.995, _calP + _bdShift));
                        if (mode === "tip") {
                            activeModelProb = tipModelProb;
                        } else if (mode === "balls_deep") {
                            activeModelProb = bdModelProb;
                        }
                    }""",
    "unfreeze_balls_deep_prob"
)

# 5. Compute visual isLean flag on Football props (never mutates tierBadge / Ledger / 6-Pack)
src = must_replace(
    src,
    """                        propFlags.push(`Market Divergence Quarantine (${Number(gameRecord.spreadDivergencePts || Math.abs(vegasLine - baseProjectedLine)).toFixed(1)} pts) — Quarantined from SMASH, 6-Pack & Ceilings. Verify QB/injury wire before firing.`);
                    }

                    AppState.processedProps.push({""",
    """                        propFlags.push(`Market Divergence Quarantine (${Number(gameRecord.spreadDivergencePts || Math.abs(vegasLine - baseProjectedLine)).toFixed(1)} pts) — Quarantined from SMASH, 6-Pack & Ceilings. Verify QB/injury wire before firing.`);
                    }

                    const isLean = Boolean(
                        activeBadge === "TOO_CLOSE" &&
                        !gatekeeper.blocked &&
                        !isDivQuarantine &&
                        (
                            (prop.market_type === "spread" && (vegasLine - finalCalculatedLine) >= (gameLeague === "NCAA" ? 1.75 : 1.0)) ||
                            (prop.market_type === "total" && Math.abs(finalCalculatedLine - vegasLine) >= (gameLeague === "NCAA" ? 2.0 : 1.5)) ||
                            (prop.market_type === "moneyline" && activeModelProb >= 0.525 && activeEvPct >= 0.0)
                        )
                    );

                    AppState.processedProps.push({""",
    "compute_is_lean"
)

src = must_replace(
    src,
    """                        tierBadge: activeBadge,
                        gatekeeperBlocked: gatekeeper.blocked,""",
    """                        tierBadge: activeBadge,
                        isLean,
                        gatekeeperBlocked: gatekeeper.blocked,""",
    "store_is_lean"
)

# 6. Wire isLean into EV popover, Matchup Cells, Pick Rows & Research Inspector
src = must_replace(
    src,
    """            : (p.tierBadge === "PASS"
                ? "≤-19.0% EV public trap or guardrail-blocked spot — fade or stay away."
                : "Inside the -18.9% to +9.9% EV TEASE zone — sportsbook vig eats most of the standalone edge."));""",
    """            : (p.tierBadge === "PASS"
                ? "≤-19.0% EV public trap or guardrail-blocked spot — fade or stay away."
                : (p.isLean
                    ? "Directional model LEAN (1.0+ pt NFL / 1.75+ pt NCAA) — below standalone SMASH/Sniper threshold; watch Wed–Fri injury news or pair in teasers/alts."
                    : "Inside the -18.9% to +9.9% EV TEASE zone — sportsbook vig eats most of the standalone edge.")));""",
    "ev_tip_lean_copy"
)

src = must_replace(
    src,
    '<div class="dp-pop-head"><span>EXPECTED VALUE &amp; TIER</span><span>${p.tierBadge}</span></div>',
    '<div class="dp-pop-head"><span>EXPECTED VALUE &amp; TIER</span><span>${p.isLean ? "LEAN" : p.tierBadge}</span></div>',
    "ev_tip_lean_head"
)

src = must_replace(
    src,
    """    const col = getTierColor(p.tierBadge);
    const isMl = (p.marketType === "moneyline");
    const projTxt = isMl
        ? `${p.activeModelPct.toFixed(0)}% Win`
        : `Proj ${p.marketType === "spread" ? fmtSigned(p.projectedMean, 1) : Number(p.projectedMean).toFixed(1)}`;
    const cellTitle = isMl
        ? `${p.pickTeamCode} ${p.baseOdds > 0 ? "+" : ""}${p.baseOdds}`
        : (p.marketType === "spread" ? p.shortTitle : p.lineDisplay);

    return `
        <div class="market-cell ${isSel ? "selected" : ""}" data-tip-key="${registerTipHTML('mc_' + p.propKey, buildMarketCellTipHTML(p))}" onclick="window.selectPick('${p.propKey}', true)">
            <div class="mc-top">
                <span>${labelTag}</span>
                ${renderTierBadgeHTML(p.tierBadge)}
            </div>""",
    """    const col = getTierColor(p.tierBadge, p.isLean);
    const isMl = (p.marketType === "moneyline");
    const projTxt = isMl
        ? `${p.activeModelPct.toFixed(0)}% Win`
        : `Proj ${p.marketType === "spread" ? fmtSigned(p.projectedMean, 1) : Number(p.projectedMean).toFixed(1)}`;
    const cellTitle = isMl
        ? `${p.pickTeamCode} ${p.baseOdds > 0 ? "+" : ""}${p.baseOdds}`
        : (p.marketType === "spread" ? p.shortTitle : p.lineDisplay);

    return `
        <div class="market-cell ${isSel ? "selected" : ""}" data-tip-key="${registerTipHTML('mc_' + p.propKey, buildMarketCellTipHTML(p))}" onclick="window.selectPick('${p.propKey}', true)">
            <div class="mc-top">
                <span>${labelTag}</span>
                ${renderTierBadgeHTML(p.tierBadge, p.isLean)}
            </div>""",
    "market_cell_lean"
)

src = must_replace(
    src,
    """    const col = getTierColor(p.tierBadge);
    const isMl = (p.marketType === "moneyline");
    const projDisp = isMl""",
    """    const col = getTierColor(p.tierBadge, p.isLean);
    const isMl = (p.marketType === "moneyline");
    const projDisp = isMl""",
    "pick_row_col_lean"
)

src = must_replace(
    src,
    """            <div style="display:flex; align-items:center; gap:8px;">
                ${renderTierBadgeHTML(p.tierBadge)}
                <button type="button" class="add-btn ${inSlip ? "in-slip" : ""}" title="${inSlip ? "Remove from Slip" : "Add to Slip"}" onclick="window.toggleParlayLeg('${p.propKey}', event)">""",
    """            <div style="display:flex; align-items:center; gap:8px;">
                ${renderTierBadgeHTML(p.tierBadge, p.isLean)}
                <button type="button" class="add-btn ${inSlip ? "in-slip" : ""}" title="${inSlip ? "Remove from Slip" : "Add to Slip"}" onclick="window.toggleParlayLeg('${p.propKey}', event)">""",
    "pick_row_badge_lean"
)

src = must_replace(
    src,
    """    const col = getTierColor(p.tierBadge);
    const isMlPick = (p.marketType === "moneyline");""",
    """    const col = getTierColor(p.tierBadge, p.isLean);
    const isMlPick = (p.marketType === "moneyline");""",
    "inspector_col_lean"
)

src = must_replace(
    src,
    '<span id="insp-tier-badge-wrap">${renderTierBadgeHTML(p.tierBadge)}</span>',
    '<span id="insp-tier-badge-wrap">${renderTierBadgeHTML(p.tierBadge, p.isLean)}</span>',
    "inspector_badge_lean"
)

# Backup & write
backup = TARGET.with_suffix(".js.bak")
shutil.copy2(TARGET, backup)
TARGET.write_text(src.replace("\n", "\r\n") if crlf else src, encoding="utf-8")
print(f"[PASS] Patched {TARGET} -> v272.1 ({len(src.splitlines())} lines). Backup saved to {backup}")