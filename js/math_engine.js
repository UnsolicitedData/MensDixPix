/**
 * DIXPIX QUANTITATIVE ENGINE — MASTER UI & RESEARCH CONTROLLER (v268.0 — FOOTBALL v267.9 LOCKED 100% UNTOUCHED + ISOLATED MEN'S CBB [NCAAB] HARDWOOD MODULE [M12 BLOCKS+STEALS+FT | M13 OREB/DREB GLASS | SYNCED ARENA/NEUTRAL LOCATION] | DEDUPLICATED LEDGER VAULT CARDS + INTERACTIVE WHY-THIS-CALL HOVER POPOVERS + AUTO BOWL PORTAL/OPT-OUT BADGES + DESCENT ALTITUDE FIX)
 * Synced 1:1 with math_engine.js (v330), v250_core_engine.py (v250.2) & scraper.py (v250.2)
 *  - Pure OG M1–M9 Firewall in Just the Tip | Full M11–M13 Physics, 2-Key-Rung Alts, Always-On Wong Teasers & Regime Safe Totals in Balls Deep / DaVinci
 *  - PickFinder-Style Scannable Picks Feed + Split Research Inspector (Weather & Ballistic Physics Moat)
 *  - Flagship 5-Pack (Ménage à Trois) & Porky's Safe Floor Fades + Weather Lab + 13 Modules (Home-Team Frame) + FAGquestions + 6 Ledger Vaults + Slide-Over Bet Slip
 */

const AppState = {
    activeSport: "football",          // "football" (NFL/NCAA untouched) | "ncaab" (Isolated Men's CBB)
    rawPayload: null,
    lastDataHash: "",
    activeView: "picks",              // "picks" | "fivepack" | "weather" | "ledger" | "modules" | "faq"
    activeMode: "tip",                // "tip" | "balls_deep" | "davinci"
    intensitySlider: 0.0,             // Legacy compatibility (0.0 default)
    daVinciScripts: {},               // { [gameId]: { spreadDelta: 0.0, totalDelta: 0.0 } }
    filters: { nfl: true, ncaa: true },
    leagueFilter: "ALL",              // "ALL" | "NFL" | "NCAA"
    ncaaTop25Only: false,             // Default false = All FBS, Army-Navy & Bowls visible on Main Picks & Ledger; 1-click toggle to Top-25 Only
    marketFilter: "ALL",              // "ALL" | "spread" | "total" | "moneyline"
    smashOnly: false,
    weatherOnly: false,
    searchQuery: "",
    sortOrder: "kickoff",             // Default chronological kickoff order (Upgrade #2)
    selectedPropKey: null,
    ledgerWeekFilter: "CURRENT",      // Default Active Week; W13+ Overall Strip always visible; Legacy Beta W10-W12 on demand
    ledgerOutcomeFilter: "ALL",       // "ALL" | "HIT" | "BLUE_BALLS" | "MISS"
    ledgerMarketFilter: "ALL",        // "ALL" | "SPREAD" | "TOTAL" | "ML"
    ledgerSearchQuery: "",
    activeDossier: null,              // { kind: "live" | "ledger", id: string }
    fivePackView: "main_stage",       // "main_stage" | "porkys"
    weatherLabView: "cards",          // "cards" | "table"
    modulesSubView: "compendium",     // "compendium" | "telemetry"
    showModuleGuide: false,
    showHorseCocks: false,
    ledgerFivePackView: "flagship",   // "flagship" | "porkys"
    activeLedgerVault: "flagship_5pack",
    selectedFivePackWeek: "ALL",
    selectedPorkysWeek: "ALL",
    ledgerShowAllCompleted: true,
    selectedParlayLegs: new Set(),
    safeFloorParlayLegs: new Set(),
    wongTeaserParlayLegs: new Set(),
    openFaq: new Set([0, 2, 4]),
    mnfCutoffMs: Infinity,
    processedGames: [],
    processedProps: [],
    flagshipFivePack: [],
    porkysFivePack: []
};

const MODEL_TOTAL_INTERCEPT = 42.986;
const SMASH_EV_CUTOFF = 10.0;         // >= +10.0% EV threshold for SMASH
const PASS_EV_CUTOFF = -19.0;         // <= -19.0% EV threshold for definitive PASS (exact -110 mirror of +10.0% SMASH)
const BLUE_BALLS_MARGIN = 3.0;        // <= 3.0 pts miss from Vegas line = BLUE BALLS
const ML_DOG_SMASH_FLOOR = 0.587;     // 58.7% minimum win prob for NFL & NCAA underdog ML SMASH badge ONLY (every >50% dog in both leagues is a 🍆💦 Raw Dog)
const TOP25_SPREAD_DIVERGENCE_CAP = 6.0; // Quarantine Top-25 NCAA spreads >6.0 pts off Vegas from SMASH/5-Pack/Porky's/Ceilings
const PROD_ENGINE_MIN_WEEK = 14;      // Production v250 engine starts Week 14 (W10-W13 tucked in Legacy Beta)
const BLOWOUT_SMASH_CAP = 21.5;       // Exclude >21.5-pt blowouts from Flagship 5-Pack & Porky's

function compareModelSideFirst(a, b) {
    const aFav = (Number(a.tipModelPct || 0) >= 50.0) ? 1 : 0;
    const bFav = (Number(b.tipModelPct || 0) >= 50.0) ? 1 : 0;
    if (bFav !== aFav) return bFav - aFav;
    const pDiff = Number(b.tipModelPct || 0) - Number(a.tipModelPct || 0);
    if (Math.abs(pDiff) > 0.001) return pDiff;
    return Number(b.tipEvPct || 0) - Number(a.tipEvPct || 0);
}
const PHI = (typeof GOLDEN_RATIO_PHI !== "undefined") ? GOLDEN_RATIO_PHI : 1.6180339887;
let sliderDragTimer = null;
let dvRafPending = false;

// Official AP / CFP Top-25 Ranked NCAA Programs (Fallback if slate_info.ranked_ncaa_teams is empty)
const RANKED_NCAA_FULL_NAMES = [
    "Georgia Bulldogs", "Utah Utes", "Notre Dame Fighting Irish", "UCLA Bruins",
    "Miami Hurricanes", "Indiana Hoosiers", "Alabama Crimson Tide", "Texas Longhorns",
    "Tennessee Volunteers", "Wake Forest Demon Deacons", "BYU Cougars", "Texas Tech Red Raiders",
    "Kentucky Wildcats", "Houston Cougars", "Iowa Hawkeyes", "USC Trojans",
    "Oregon Ducks", "Ole Miss Rebels", "Ohio State Buckeyes", "LSU Tigers",
    "Boise State Broncos", "South Carolina Gamecocks", "Arizona Wildcats",
    "New Mexico Lobos", "SMU Mustangs", "Oklahoma State Cowboys"
];

const RANKED_NCAA_CODES = new Set([
    "UGA", "UTAH", "ND", "UCLA", "UCBR", "MIA", "IND", "ALA", "TEX",
    "TENN", "WAKE", "WAFO", "BYU", "TTU", "UK", "KEWI", "HOU", "HOCO", "IOWA",
    "IOHA", "USC", "ORE", "MISS", "OSU", "LSU", "BSU", "SCAR", "ARI", "ARWI",
    "UNM", "SMU", "OKST", "FLA", "TAMU", "OU", "LOU", "PSU", "MIZZ"
]);

const CLEAN_CODE_OVERRIDES = {
    "TCHO": "TCU", "KAJA": "KAN", "KAST": "KSU", "OKST": "OKST", "IOST": "ISU",
    "WEVI": "WVU", "BABE": "BAY", "TETE": "TTU", "BYCO": "BYU", "UTUT": "UTAH",
    "ARWI": "ARIZ", "COBU": "COLO", "UCKN": "UCF", "CIBE": "CIN", "HOCO": "HOU",
    "NECO": "NEB", "IOHA": "IOWA", "ILFI": "ILL", "NOWI": "NW", "WIBA": "WIS",
    "MIGO": "MINN", "PUBO": "PUR", "INHO": "IND", "OHST": "OSU", "MIWO": "MICH",
    "PEST": "PSU", "RUSC": "RUTG", "MATE": "MD", "ORDU": "ORE", "WAHU": "WASH",
    "USTR": "USC", "UCBR": "UCLA", "ALCR": "ALA", "GEBU": "UGA", "TELO": "TEX",
    "OKSO": "OU", "TEVO": "TENN", "OLMI": "MISS", "LSTI": "LSU", "TEA&": "TAMU",
    "TEAG": "TAMU", "MITI": "MIZZ", "KEWI": "UK", "SOCA": "SCAR", "FLGA": "FLA",
    "AUTI": "AUB", "ARRA": "ARK", "VACO": "VAN", "NODA": "NDSU", "MIHU": "MIA",
    "CLTI": "CLEM", "SMMU": "SMU", "PIPA": "PITT", "LOCA": "LOU", "GETE": "GT",
    "WAFO": "WAKE", "DUBL": "DUKE", "NOCA": "UNC", "NCST": "NCST", "VATE": "VT",
    "VICA": "UVA", "BOCO": "BC", "SYOR": "SYR", "FLST": "FSU", "CAGO": "CAL",
    "STCA": "STAN", "UCHU": "CONN", "UMMI": "MASS", "WOTE": "WOF", "CHMO": "UTC",
    "NOIL": "NIU", "WYCO": "WYO", "NEME": "UNM", "BOST": "BSU", "UNRE": "UNLV",
    "COST": "CSU", "FRST": "FRES", "SADI": "SDSU", "SAJO": "SJSU", "AIFO": "AFA",
    "UTST": "USU", "NEWO": "NEV", "HARA": "HAW", "ORST": "ORST", "WAST": "WSU",
    "ARBL": "ARMY", "NAMI": "NAVY", "TUGR": "TULN", "METI": "MEM", "USBU": "USF",
    "EACA": "ECU", "UTRO": "UTSA", "LIBL": "LIB", "JAMA": "JMU", "APST": "APP",
    "COCH": "CCU", "GESO": "GASO", "GEST": "GAST", "MAHE": "MRSH", "WEKE": "WKU",
    "WACA": "WCU", "MEME": "MERC", "THCI": "CIT", "EAMI": "EMU", "KEST": "KENT",
    "WEMI": "WMU", "AKZI": "AKR", "BAST": "BALL", "CEMI": "CMU", "DEBL": "DEL",
    "NOTE": "UNT", "TEOW": "TEM", "SOMI": "USM", "ULMO": "ULM", "LORA": "ULL",
    "SAHO": "SHSU",
    "BUBU": "UB", "TORO": "TOL", "OHBO": "OHIO", "TUGO": "TLSA", "SOAL": "USA",
    "LOTE": "LT", "FLAT": "FAU", "MATH": "MRSH", "OLDO": "ODU", "RIOW": "RICE",
    "COCA": "CCU", "FLIN": "FIU", "MITE": "MTSU", "TRTR": "TROY", "BOGR": "BGSU",
    "JAST": "JVST", "UABL": "UAB", "CH49": "CLT", "TEST": "TXST", "SAST": "SAC",
    "MI(O": "MIOH", "SOFL": "USF", "LIFL": "LIB", "SABU": "SAM", "VITE": "VT",
    "TA&M": "TAMU", "MIZ": "MIZZ", "SC": "SCAR", "KU": "KAN", "WSH": "WAS",
    "JAC": "JAX", "LA": "LAR", "M-OH": "MIOH", "UL": "ULL", "BOIS": "BSU",
    "BUFF": "UB", "UCONN": "CONN", "UMASS": "MASS", "TLS": "TLSA", "OKLA": "OU",
    "BAMA": "ALA", "SFLA": "USF", "SMISS": "USM", "LATECH": "LT", "SACST": "SAC", "CSUS": "SAC"
};

function resolveCanonicalLedgerCode(rawCode, fullName = "", oppCode = "") {
    const c = String(rawCode || "").trim().toUpperCase();
    const fn = normNameKey(fullName);
    if (c === "KEST") {
        if (fn.includes("kennesaw") || ["WKU", "WEKE"].includes(String(oppCode || "").toUpperCase())) return "KENN";
        return "KENT";
    }
    if (c === "MIST") {
        if (fn.includes("missouri state") || ["LIB", "LIFL", "LIBL", "JVST", "JAST", "DEL", "DEBL", "WKU", "WEKE"].includes(String(oppCode || "").toUpperCase())) return "MOST";
        if (fn.includes("michigan state") || ["ORE", "ORDU", "MICH", "MIWO", "RUTG", "RUSC", "OSU", "OHST", "PSU", "PEST", "IND", "INHO"].includes(String(oppCode || "").toUpperCase())) return "MSU";
        return "MOST";
    }
    return CLEAN_CODE_OVERRIDES[c] || c;
}

function isLegacyGhostCode(rawCode) {
    const c = String(rawCode || "").trim().toUpperCase();
    return Boolean((CLEAN_CODE_OVERRIDES[c] && CLEAN_CODE_OVERRIDES[c] !== c) || c === "KEST" || c === "MIST");
}

function parseEngineVerNum(verStr) {
    const m = String(verStr || "").match(/v(\d+)/i);
    return m ? parseInt(m[1], 10) : 0;
}

function normNameKey(str) {
    return String(str || "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
}

function cleanTeamCode(code) {
    return CLEAN_CODE_OVERRIDES[code] || code;
}

function escapeRegexChars(str) {
    return String(str).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

const CLEAN_LABEL_PATTERNS = Object.keys(CLEAN_CODE_OVERRIDES)
    .filter(bad => CLEAN_CODE_OVERRIDES[bad] && CLEAN_CODE_OVERRIDES[bad] !== bad)
    .map(bad => {
        const esc = escapeRegexChars(bad);
        const hasPunct = /[^A-Za-z0-9]/.test(bad);
        const re = hasPunct
            ? new RegExp(`(^|[\\s(@])${esc}(?=$|[\\s)@])`, "g")
            : new RegExp(`\\b${esc}\\b`, "g");
        return { re, good: CLEAN_CODE_OVERRIDES[bad], hasPunct };
    });

function cleanLabelCodes(labelStr) {
    if (!labelStr) return "";
    let out = String(labelStr);
    for (let i = 0; i < CLEAN_LABEL_PATTERNS.length; i++) {
        const item = CLEAN_LABEL_PATTERNS[i];
        out = item.hasPunct
            ? out.replace(item.re, `$1${item.good}`)
            : out.replace(item.re, item.good);
    }
    return out;
}

function fmtSigned(val, decimals = 1) {
    const n = Number(val || 0);
    const s = n.toFixed(decimals);
    return n > 0 ? `+${s}` : s;
}

function getTierFromEv(evPct) {
    const ev = Number(evPct);
    if (ev >= SMASH_EV_CUTOFF) return "SMASH";
    if (ev <= PASS_EV_CUTOFF) return "PASS";
    return "TOO_CLOSE";
}

function getTierColor(tierBadge) {
    if (tierBadge === "SMASH") return "var(--emerald)";
    if (tierBadge === "DIVERGENCE") return "var(--gold)";
    if (tierBadge === "PASS") return "var(--red)";
    return "var(--text-2)";
}

function renderTierBadgeHTML(tierBadge) {
    if (tierBadge === "SMASH") return `<span class="badge b-smash">SMASH</span>`;
    if (tierBadge === "DIVERGENCE") return `<span class="badge b-gold">⚠️ DIVERGENCE</span>`;
    if (tierBadge === "PASS") return `<span class="badge b-pass">PASS</span>`;
    return `<span class="badge b-muted">TEASE</span>`;
}

function renderGatekeeperPillsHTML(flags, action = "ALLOW") {
    if (!Array.isArray(flags) || flags.length === 0) return "";
    const isHard = (action === "PASS" || action === "PIVOT_TEAM_TOTAL_UNDER" || action === "PIVOT_SAFE_FLOOR");
    const icon = action === "PIVOT_TEAM_TOTAL_UNDER" ? "🔄" : (isHard ? "🛑" : "⚠️");
    return flags.map(flagText => `
        <div class="guardrail-alert ${isHard ? "hard" : "warn"}">${icon} ${flagText}</div>
    `).join("");
}

function renderGameGuardrailChipsHTML(gameRecord) {
    if (!gameRecord) return "";
    const chips = [];
    const isUnlocked = (AppState.activeMode !== "tip");

    if (isUnlocked && gameRecord.elevMatrix && gameRecord.elevMatrix.hypoxicOverrideM13) {
        chips.push(`<span class="badge b-gold">🏔️ M11&gt;M13 ZONE ${gameRecord.elevMatrix.zoneNumber} HYPOXIA</span>`);
    }
    if (isUnlocked && gameRecord.m13Details && gameRecord.m13Details.coachSyncBlocked) {
        chips.push(`<span class="badge b-pass">🔒 M13 COACH/QB LOCK</span>`);
    }
    if (gameRecord.thirdStringQbAlert) {
        chips.push(`<span class="badge b-cyan">🔄 3RD-STRING QB → ${gameRecord.thirdStringTeam} TT UNDER</span>`);
    }
    if (gameRecord.m8 && gameRecord.m8.charterDelayShock > 0) {
        chips.push(`<span class="badge b-purple">✈️ FAA DELAY (${gameRecord.m8.delayTotalDragPts} TOT)</span>`);
    }
    if (gameRecord.m9Base && Math.abs(gameRecord.m9Base.injurySpreadDiff || 0) >= 0.75) {
        const injPts = gameRecord.m9Base.injurySpreadDiff;
        const favTeam = injPts < 0 ? gameRecord.homeTeam : gameRecord.awayTeam;
        chips.push(`<span class="badge b-pass">🚑 INJURY WIRE (${favTeam} +${Math.abs(injPts).toFixed(1)} pts)</span>`);
    }
    if (Array.isArray(gameRecord.portalOptouts) && gameRecord.portalOptouts.length > 0) {
        gameRecord.portalOptouts.forEach(noteTxt => {
            chips.push(`<span class="badge b-gold">⚠️ PORTAL / OPT-OUT: ${noteTxt}</span>`);
        });
    }
    if (gameRecord.divergenceAlert) {
        chips.push(`<span class="badge b-gold">⚠️ MARKET DIVERGENCE (${Number(gameRecord.spreadDivergencePts || 0).toFixed(1)} pts)</span>`);
    }
    if (chips.length === 0) return "";
    return `<div class="chip-group" style="gap:5px;">${chips.join("")}</div>`;
}

function isRankedNCAAGame(game) {
    const hFull = game.home_full_name || "";
    const aFull = game.away_full_name || "";
    const homeTel = (game.team_telemetry && game.team_telemetry.home) || {};
    const awayTel = (game.team_telemetry && game.team_telemetry.away) || {};
    if ((homeTel.poll_rank && homeTel.poll_rank <= 25) || (awayTel.poll_rank && awayTel.poll_rank <= 25)) {
        return true;
    }
    const hasLivePoll = Boolean(
        AppState.rawPayload &&
        AppState.rawPayload.slate_info &&
        Array.isArray(AppState.rawPayload.slate_info.ranked_ncaa_teams) &&
        AppState.rawPayload.slate_info.ranked_ncaa_teams.length >= 20
    );
    if (hasLivePoll) {
        const liveRanked = AppState.rawPayload.slate_info.ranked_ncaa_teams;
        return liveRanked.includes(hFull) || liveRanked.includes(aFull);
    }
    if (RANKED_NCAA_FULL_NAMES.includes(hFull) || RANKED_NCAA_FULL_NAMES.includes(aFull)) {
        return true;
    }
    return RANKED_NCAA_CODES.has(game.home_team) || RANKED_NCAA_CODES.has(game.away_team);
}

function shouldIncludeGame(game, defaultLeague = "NFL") {
    const lg = game.league || defaultLeague;
    if (lg === "NFL") return AppState.filters.nfl;
    if (lg === "NCAA") return AppState.filters.ncaa && (!AppState.ncaaTop25Only || isRankedNCAAGame(game));
    return true;
}

function computeUpcomingMnfCutoffMs(gamesList) {
    const validTimes = (gamesList || [])
        .map(g => g.commence_time || g.commenceTime)
        .filter(Boolean)
        .map(t => new Date(t).getTime())
        .filter(ms => !isNaN(ms));

    const anchorMs = validTimes.length > 0 ? Math.min(...validTimes) : Date.now();
    const EST_OFFSET_MS = 5 * 60 * 60 * 1000;
    const estAnchor = new Date(anchorMs - EST_OFFSET_MS);
    const day = estAnchor.getUTCDay();
    const daysUntilTueAfterMnf = (day === 2) ? 7 : ((9 - day) % 7 || 7);

    const cutoffEstMs = Date.UTC(
        estAnchor.getUTCFullYear(),
        estAnchor.getUTCMonth(),
        estAnchor.getUTCDate() + daysUntilTueAfterMnf,
        5, 0, 0, 0
    );
    return cutoffEstMs + EST_OFFSET_MS;
}

function isGameInCurrentWeek(commenceTimeStr, cutoffMs) {
    if (!commenceTimeStr) return true;
    const ms = new Date(commenceTimeStr).getTime();
    if (isNaN(ms)) return true;
    return ms <= cutoffMs;
}

function inferFootballWeekLabel(entryOrGame, fallbackLabel = "Week 11") {
    if (!entryOrGame) return fallbackLabel;
    if (entryOrGame.week_label) return entryOrGame.week_label;
    if (entryOrGame.week) return `Week ${entryOrGame.week}`;
    const timeStr = entryOrGame.commence_time || entryOrGame.commenceTime || entryOrGame.timestamp;
    if (timeStr) {
        const ms = new Date(timeStr).getTime();
        if (!isNaN(ms)) {
            const week1StartMs = new Date("2026-09-02T00:00:00Z").getTime();
            const diffDays = Math.floor((ms - week1StartMs) / (1000 * 60 * 60 * 24));
            const weekNum = Math.max(1, Math.min(22, Math.floor(diffDays / 7) + 1));
            if (weekNum === 19) return "Wild Card";
            if (weekNum === 20) return "Divisional";
            if (weekNum === 21) return "Conf Champ";
            if (weekNum >= 22) return "Super Bowl";
            return `Week ${weekNum}`;
        }
    }
    return fallbackLabel;
}

function formatKickoffShort(commenceTimeStr) {
    if (!commenceTimeStr) return "TBD";
    const dt = new Date(commenceTimeStr);
    if (isNaN(dt.getTime())) return "TBD";
    const day = dt.toLocaleDateString("en-US", { weekday: "short" });
    const tm = dt.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });
    return `${day} ${tm}`;
}

const ESPN_SCORE_CACHE = {
    lastFetchMs: 0,
    gamesByMatchup: {}
};

function getEspnScoreMatch(league, matchupKey, awayFull = "", homeFull = "") {
    const lg = String(league || "NFL").toUpperCase();
    if (matchupKey) {
        const direct = ESPN_SCORE_CACHE.gamesByMatchup[`${lg}_${matchupKey}`] || ESPN_SCORE_CACHE.gamesByMatchup[matchupKey];
        if (direct) return direct;
    }
    if (awayFull && homeFull) {
        const nk = `${lg}:name:${normNameKey(awayFull)}__${normNameKey(homeFull)}`;
        if (ESPN_SCORE_CACHE.gamesByMatchup[nk]) return ESPN_SCORE_CACHE.gamesByMatchup[nk];
    }
    return null;
}

function isGameCompletedFinal(game) {
    if (!game) return false;
    if (game.status === "FINAL") return true;
    const cleanHome = cleanTeamCode(game.home_team || game.homeTeam || "");
    const cleanAway = cleanTeamCode(game.away_team || game.awayTeam || "");
    const matchupKey = game.matchup || `${cleanAway} @ ${cleanHome}`;
    const gameLeague = game.league || "NFL";
    const espnMatch = getEspnScoreMatch(
        gameLeague, matchupKey,
        game.awayFullName || game.away_full_name || "",
        game.homeFullName || game.home_full_name || ""
    );
    return Boolean(espnMatch && espnMatch.state === "post");
}

function computeWeatherImpact(envPayload, m7, elevObj) {
    const isDome = Boolean(envPayload && envPayload.is_dome);
    const tempF = isDome ? 72 : Number(envPayload.temperature_f !== undefined ? envPayload.temperature_f : 58);
    const windMph = isDome ? 0 : Number(envPayload.wind_mph !== undefined ? envPayload.wind_mph : 5);
    const rho = Number((m7 && m7.airDensityRho) || 1.225);
    const fgShift = Number((m7 && m7.fgRangeShiftYards) || 0);
    const zone = Number((elevObj && elevObj.zoneNumber) || 1);
    const elevFt = Math.round(Number((envPayload && envPayload.elevation_m) || 0) * 3.28084);

    if (isDome) {
        return {
            score: 3.5,
            isEdge: false,
            summary: `Controlled 72°F dome air (ρ ${rho}) removes wind friction and adds +${Math.abs(fgShift).toFixed(1)} yds FG carry.`
        };
    }

    let score = 0;
    score += Math.min(4.8, Math.max(0, (windMph - 6) * 0.38));
    score += Math.min(2.6, Math.max(0, (46 - tempF) * 0.14));
    score += Math.min(2.4, Math.abs(rho - 1.225) * 35.0);
    const isAscent = !elevObj || elevObj.direction !== "DESCENT";
    if (zone >= 7 && isAscent) {
        score = Math.max(score, 8.2 + (zone - 7) * 0.55);
    } else if (zone >= 7) {
        score = Math.max(score, 5.8 + (zone - 7) * 0.35);
    }
    score = Number(Math.min(10.0, Math.max(1.0, score)).toFixed(1));

    const rawBadges = Array.isArray(envPayload && envPayload.weather_badges) ? envPayload.weather_badges : [];
    const badges = [...rawBadges];
    if (!isDome) {
        if (windMph >= 12 && !badges.includes("WIND")) badges.push("WIND");
        if (tempF <= 32 && !badges.includes("FREEZE")) badges.push("FREEZE");
    }
    const isEdge = (zone >= 7 || windMph >= 12 || tempF <= 40 || Math.abs(fgShift) >= 2.2 || badges.includes("SNOW") || badges.includes("RAIN") || badges.includes("FREEZE"));
    let summary = "";
    if (zone >= 7 && isAscent) {
        summary = `Zone ${zone} ASCENT (${elevFt.toLocaleString()} ft, Δ+${Math.abs(elevObj.deltaFeet || 0).toLocaleString()} ft) triggers mountain air & 4Q hypoxic stamina drag.`;
    } else if (zone >= 7 && !isAscent) {
        summary = `Zone ${zone} DESCENT (Δ${(elevObj.deltaFeet || 0).toLocaleString()} ft down to ${elevFt.toLocaleString()} ft) gives the road team a 1Q oxygen burst — zero mountain hypoxia drag.`;
    } else if (windMph >= 12 && tempF <= 42) {
        summary = `Heavy ${windMph} mph wind + cold ${tempF}°F air (ρ ${rho}) drags kicks ${fmtSigned(fgShift)} yds and suppresses downfield passing.`;
    } else if (windMph >= 12) {
        summary = `Sustained ${windMph} mph wind shifts FG range ${fmtSigned(fgShift)} yds and tightens deep passing efficiency.`;
    } else if (tempF <= 40) {
        summary = `Cold ${tempF}°F dense air (ρ ${rho}) increases ballistic drag (${fmtSigned(fgShift)} yds FG shift).`;
    } else {
        summary = `Mild outdoor conditions (${tempF}°F · ${windMph} mph · ρ ${rho}); efficiency & matchup physics lead.`;
    }

    return { score, isEdge, summary, badges };
}

function renderWeatherPillHTML(gameRecord) {
    if (!gameRecord) return "";
    const env = gameRecord.envPayload || {};
    const em = gameRecord.elevActive || gameRecord.elevMatrix || { zoneNumber: 1, venueElevFeet: 0, direction: "ASCENT", deltaFeet: 0 };
    if (env.is_dome) return `<span class="weather-pill">🏟️ Dome 72°F</span>`;

    const pills = [];
    const badges = (gameRecord.weatherImpact && Array.isArray(gameRecord.weatherImpact.badges))
        ? gameRecord.weatherImpact.badges
        : (Array.isArray(env.weather_badges) ? env.weather_badges : []);

    if (em.zoneNumber >= 7) {
        if (em.direction === "DESCENT") {
            const dFt = Number(em.deltaFeet || 0);
            const dFtStr = dFt < 0 ? dFt.toLocaleString() : `-${Math.abs(dFt).toLocaleString()}`;
            pills.push(`<span class="weather-pill">⬇️ ${dFtStr}ft Z${em.zoneNumber}</span>`);
        } else {
            pills.push(`<span class="weather-pill edge">🏔️ ${(em.venueElevFeet || 0).toLocaleString()}ft Z${em.zoneNumber}</span>`);
        }
    }
    if (badges.includes("SNOW")) pills.push(`<span class="weather-pill snow">❄️ Snow</span>`);
    if (badges.includes("RAIN")) pills.push(`<span class="weather-pill rain">🌧️ Rain</span>`);

    const tempDisp = env.temperature_f !== undefined ? `${Math.round(env.temperature_f)}°F` : "--°F";
    const windDisp = `${Math.round(gameRecord.windMph || 0)}mph`;
    const gusts = Number(env.wind_gusts_mph || 0);
    const hasFreeze = badges.includes("FREEZE");
    const hasWind = badges.includes("WIND");

    if (hasFreeze && hasWind) {
        pills.push(`<span class="weather-pill freeze">🥶 ${tempDisp}</span>`);
        pills.push(`<span class="weather-pill wind">💨 ${windDisp}${gusts >= 20 ? ` (G${Math.round(gusts)})` : ""}</span>`);
    } else if (hasFreeze) {
        pills.push(`<span class="weather-pill freeze">🥶 ${tempDisp} · ${windDisp}</span>`);
    } else if (hasWind) {
        pills.push(`<span class="weather-pill wind">💨 ${tempDisp} · ${windDisp}${gusts >= 20 ? ` (G${Math.round(gusts)})` : ""}</span>`);
    } else {
        const edgeCls = gameRecord.weatherImpact && gameRecord.weatherImpact.isEdge ? "edge" : "";
        pills.push(`<span class="weather-pill ${edgeCls}">🌬️ ${tempDisp} · ${windDisp}</span>`);
    }
    const wxTipKey = registerTipHTML(`wx_${gameRecord.gameId}`, buildM7WeatherTipHTML(gameRecord));
    return `<span class="has-tip" data-tip-key="${wxTipKey}" style="display:inline-flex; align-items:center; gap:5px; flex-wrap:wrap;">${pills.join(" ")}</span>`;
}

function renderLockSpanHTML(text = "🔒 Balls Deep") {
    return `<span onclick="window.unlockBallsDeepMode(event)" title="Click to unlock Balls Deep Telemetry" style="cursor:pointer; color:var(--gold); font-weight:700; user-select:none;">${text}</span>`;
}


// ==========================================
// INTERACTIVE "WHY THIS CALL?" HOVER & TAP POPOVER SYSTEM (v267.8)
// ==========================================
const TIP_REGISTRY = new Map();
let _activeTipEl = null;

function registerTipHTML(key, htmlContent) {
    TIP_REGISTRY.set(key, htmlContent);
    return key;
}

function positionDixPixPopover(targetEl, popEl) {
    if (!targetEl || !popEl) return;
    const rect = targetEl.getBoundingClientRect();
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const margin = 12;

    popEl.style.left = "0px";
    popEl.style.top = "0px";
    popEl.classList.add("open");
    popEl.setAttribute("aria-hidden", "false");

    const pw = popEl.offsetWidth || 320;
    const ph = popEl.offsetHeight || 160;

    // Prefer opening above the hovered element; flip below if not enough top clearance
    let top = rect.top - ph - 10;
    if (top < margin) {
        top = rect.bottom + 10;
    }
    if (top + ph > vh - margin) {
        top = Math.max(margin, vh - ph - margin);
    }

    let left = rect.left + (rect.width / 2) - (pw / 2);
    if (left < margin) left = margin;
    if (left + pw > vw - margin) left = Math.max(margin, vw - pw - margin);

    popEl.style.left = `${Math.round(left)}px`;
    popEl.style.top = `${Math.round(top)}px`;
}

function showDixPixPopover(targetEl) {
    const popEl = document.getElementById("dixpix-popover");
    if (!popEl || !targetEl) return;
    const key = targetEl.getAttribute("data-tip-key");
    if (!key || !TIP_REGISTRY.has(key)) return;
    _activeTipEl = targetEl;
    popEl.innerHTML = TIP_REGISTRY.get(key);
    positionDixPixPopover(targetEl, popEl);
}

function hideDixPixPopover() {
    const popEl = document.getElementById("dixpix-popover");
    _activeTipEl = null;
    if (!popEl) return;
    popEl.classList.remove("open");
    popEl.setAttribute("aria-hidden", "true");
}

function initDixPixPopovers() {
    if (window._dpPopoversBound) return;
    window._dpPopoversBound = true;

    document.addEventListener("mouseover", (e) => {
        if (!e.target || typeof e.target.closest !== "function") return;
        const tipTarget = e.target.closest("[data-tip-key]");
        if (tipTarget) {
            if (tipTarget !== _activeTipEl) showDixPixPopover(tipTarget);
        } else if (_activeTipEl) {
            hideDixPixPopover();
        }
    });

    document.addEventListener("mouseout", (e) => {
        if (!_activeTipEl) return;
        const rel = e.relatedTarget;
        if (rel && typeof rel.closest === "function" && rel.closest("[data-tip-key]") === _activeTipEl) {
            return;
        }
        hideDixPixPopover();
    });

    document.addEventListener("click", (e) => {
        if (!e.target || typeof e.target.closest !== "function") return;
        const tipTarget = e.target.closest("[data-tip-key]");
        if (tipTarget && tipTarget.getAttribute("data-tip-tap") === "1") {
            if (_activeTipEl === tipTarget) hideDixPixPopover();
            else showDixPixPopover(tipTarget);
            return;
        }
        if (!tipTarget) hideDixPixPopover();
    });

    window.addEventListener("scroll", hideDixPixPopover, true);
    window.addEventListener("resize", hideDixPixPopover);
}

function _popRow(k, v, color = "") {
    return `<div class="dp-pop-row"><span class="dp-pop-k">${k}</span><span class="dp-pop-v"${color ? ` style="color:${color};"` : ""}>${v}</span></div>`;
}

function buildM9WhyTipHTML(p) {
    const g = p.gameRecord;
    const vm = g.v250Model || {};
    const ht = g.homeTel || {};
    const at = g.awayTel || {};
    const rows = [];
    let whyTxt = "";

    const fmtQbShort = (tm, tel) => {
        if (!tel || !tel.qb_starter || tel.qb_starter === "Unknown") return `${tm} --`;
        const rk = tel.qb_rank ? `#${tel.qb_rank}` : "";
        const sc = tel.qb_100 !== undefined ? ` (${Number(tel.qb_100).toFixed(0)})` : "";
        return `${tm}: ${tel.qb_starter} ${rk}${sc}`;
    };

    if (p.marketType === "total") {
        const isUnder = p.projectedMean < p.baseLine;
        const gapPts = Math.abs(p.projectedMean - p.baseLine).toFixed(1);
        const env = g.envPayload || {};
        const wxDrag = Number(ht.weather_total_drag !== undefined ? ht.weather_total_drag : (vm.smooth_wind_drag || 0));
        whyTxt = `DixPix projects <strong>${Number(p.projectedMean).toFixed(1)}</strong> vs Vegas <strong>${p.baseLine}</strong> (${gapPts} pts ${isUnder ? "lower → Under" : "higher → Over"}), driven by opponent-adjusted scoring, pace, and kickoff weather.`;

        if (vm.lg_tot) rows.push(_popRow("Live League Avg Total", `${Number(vm.lg_tot).toFixed(1)} pts`));
        if (at.adj_off_ppg !== undefined && ht.adj_off_ppg !== undefined) {
            rows.push(_popRow("Adj Offense PPG", `${g.awayTeam} ${Number(at.adj_off_ppg).toFixed(1)} · ${g.homeTeam} ${Number(ht.adj_off_ppg).toFixed(1)}`));
            rows.push(_popRow("Adj Defense Allowed", `${g.awayTeam} ${Number(at.adj_def_ppg).toFixed(1)} · ${g.homeTeam} ${Number(ht.adj_def_ppg).toFixed(1)}`));
        }
        if (at.pace_pg !== undefined && ht.pace_pg !== undefined) {
            const avgPace = ((Number(at.pace_pg) + Number(ht.pace_pg)) / 2).toFixed(1);
            rows.push(_popRow("Combined Team Pace", `${avgPace} plays/gm (${g.awayTeam} ${at.pace_pg} / ${g.homeTeam} ${ht.pace_pg})`));
        }
        if (g.league === "NFL" && at.o_sr !== undefined && ht.o_sr !== undefined) {
            rows.push(_popRow("Off Success Rate Δ", `${g.awayTeam} ${fmtSigned(at.o_sr * 100, 1)}% · ${g.homeTeam} ${fmtSigned(ht.o_sr * 100, 1)}%`));
        }
        if (wxDrag !== 0) {
            rows.push(_popRow("M7 Kickoff Weather Drag", `${fmtSigned(wxDrag, 2)} pts`, wxDrag < 0 ? "var(--cyan)" : "var(--emerald)"));
        }
        if (g.league === "NCAA" && (["ARMY", "NAVY", "AFA"].includes(g.homeTeam) || ["ARMY", "NAVY", "AFA"].includes(g.awayTeam))) {
            const bothSvc = ["ARMY", "NAVY", "AFA"].includes(g.homeTeam) && ["ARMY", "NAVY", "AFA"].includes(g.awayTeam);
            rows.push(_popRow("Service-Academy Bleed", bothSvc ? "-9.5 pts (Dual Option)" : "-3.5 pts (Triple Option)", "var(--gold)"));
        }
        if (vm.bowl_overrides && vm.bowl_overrides.optout_tot_drag) {
            rows.push(_popRow("Auto Bowl Opt-Out Drag", `${fmtSigned(vm.bowl_overrides.optout_tot_drag, 2)} pts`, "var(--gold)"));
        }
        if (vm.unit_breakdown && (vm.unit_breakdown.calm_over_trigger || vm.unit_breakdown.wind_under_trigger)) {
            rows.push(_popRow("Regime Trigger", vm.unit_breakdown.calm_over_trigger ? "Calm / Dome Over Trigger" : "Windy Outdoor Under Trigger", "var(--emerald)"));
        }
    } else if (g.league === "NFL") {
        const ub = vm.unit_breakdown || {};
        const edgePts = (p.marketType === "moneyline")
            ? Math.abs(p.projectedMean).toFixed(1)
            : Math.abs(p.baseLine - p.projectedMean).toFixed(1);
        whyTxt = p.marketType === "moneyline"
            ? `Model projects <strong>${p.pickTeamCode}</strong> at <strong>${p.activeModelPct.toFixed(1)}%</strong> straight-up win prob (fair margin ${fmtSigned(p.projectedMean, 1)}) from position-unit trench &amp; secondary matchups.`
            : `Model makes fair line <strong>${p.pickTeamCode} ${fmtSigned(p.projectedMean, 1)}</strong> vs Vegas <strong>${p.lineDisplay}</strong> (${edgePts} pt edge) from NFL position-unit &amp; trench ratings.`;

        if (at.rating_100 !== undefined && ht.rating_100 !== undefined) {
            rows.push(_popRow("Power Index (1–100)", `${g.awayTeam} ${Number(at.rating_100).toFixed(1)} vs ${g.homeTeam} ${Number(ht.rating_100).toFixed(1)}`));
        }
        if (ub.wr_te_rb_vs_sec_pts !== undefined) {
            rows.push(_popRow("WR/TE/RB vs Secondary", `${g.homeTeam} ${fmtSigned(ub.wr_te_rb_vs_sec_pts, 2)} pts`, ub.wr_te_rb_vs_sec_pts > 0 ? "var(--emerald)" : "var(--cyan)"));
        }
        if (ub.run_trench_fit_pts !== undefined) {
            rows.push(_popRow("Run Trench Matchup", `${g.homeTeam} ${fmtSigned(ub.run_trench_fit_pts, 2)} pts`));
        }
        if (ub.pass_trench_linear_pts !== undefined && Math.abs(ub.pass_trench_linear_pts) >= 0.05) {
            rows.push(_popRow("Pass Protection Trench", `${g.homeTeam} ${fmtSigned(ub.pass_trench_linear_pts, 2)} pts`));
        }
        if (ub.m12_turnover_pts !== undefined && Math.abs(ub.m12_turnover_pts) >= 0.05) {
            rows.push(_popRow("M12 1H/2H Turnovers", `${g.homeTeam} ${fmtSigned(ub.m12_turnover_pts, 2)} pts`));
        }
        if (ub.rest_home_pts !== undefined && Math.abs(ub.rest_home_pts) >= 0.05) {
            rows.push(_popRow("Rest Differential", `${g.homeTeam} ${fmtSigned(ub.rest_home_pts, 2)} pts`));
        }
        if (ub.qb_home_edge !== undefined && Math.abs(ub.qb_home_edge) >= 0.05) {
            rows.push(_popRow("Active QB Delta", `${g.homeTeam} ${fmtSigned(ub.qb_home_edge, 2)} pts`, "var(--gold)"));
        }
        if (at.qb_starter || ht.qb_starter) {
            rows.push(_popRow("QB1 (Rank / 1–100)", `${fmtQbShort(g.awayTeam, at)} | ${fmtQbShort(g.homeTeam, ht)}`));
        }
    } else {
        // NCAA 15-Pass Ridge + QB-vs-Havoc + M12/M13 + Auto Bowl Opt-Outs
        const nb = vm.ncaa_breakdown || {};
        const edgePts = (p.marketType === "moneyline")
            ? Math.abs(p.projectedMean).toFixed(1)
            : Math.abs(p.baseLine - p.projectedMean).toFixed(1);
        whyTxt = p.marketType === "moneyline"
            ? `15-Pass Ridge projects <strong>${p.pickTeamCode}</strong> at <strong>${p.activeModelPct.toFixed(1)}%</strong> outright win prob (fair margin ${fmtSigned(p.projectedMean, 1)}).`
            : `15-Pass Ridge makes <strong>${p.pickTeamCode} ${fmtSigned(p.projectedMean, 1)}</strong> vs Vegas <strong>${p.lineDisplay}</strong> (${edgePts} pt edge) after SOS, QB-vs-Havoc, and venue adjustments.`;

        if (at.power_pts !== undefined && ht.power_pts !== undefined) {
            const aRk = at.epa_rank ? ` #${at.epa_rank}` : "";
            const hRk = ht.epa_rank ? ` #${ht.epa_rank}` : "";
            rows.push(_popRow("15-Pass Ridge Power", `${g.awayTeam}${aRk} (${fmtSigned(at.power_pts, 1)}) vs ${g.homeTeam}${hRk} (${fmtSigned(ht.power_pts, 1)})`));
        }
        if (nb.qb_havoc_home_pts !== undefined && Math.abs(nb.qb_havoc_home_pts) >= 0.05) {
            rows.push(_popRow("QB-vs-Havoc Mismatch", `${g.homeTeam} ${fmtSigned(nb.qb_havoc_home_pts, 2)} pts`, "var(--cyan)"));
        }
        if (nb.m12_turnover_home_pts !== undefined && Math.abs(nb.m12_turnover_home_pts) >= 0.05) {
            rows.push(_popRow("M12 Turnover Edge", `${g.homeTeam} ${fmtSigned(nb.m12_turnover_home_pts, 2)} pts`));
        }
        if (nb.m13_havoc_home_pts !== undefined && Math.abs(nb.m13_havoc_home_pts) >= 0.05) {
            rows.push(_popRow("M13 Havoc Spoiler", `${g.homeTeam} ${fmtSigned(nb.m13_havoc_home_pts, 2)} pts`, "var(--gold)"));
        }
        rows.push(_popRow("Venue / HFA", g.neutralSite ? `Neutral Site (0.0 HFA${g.venueName ? " · " + g.venueName : ""})` : `${g.homeTeam} Home Field (+2.6 pts)`));
        if (at.qb_starter || ht.qb_starter) {
            rows.push(_popRow("QB1 (Rank / 1–100)", `${fmtQbShort(g.awayTeam, at)} | ${fmtQbShort(g.homeTeam, ht)}`));
        }
    }

    if (g.m9Base && Math.abs(g.m9Base.injurySpreadDiff || 0) >= 0.25) {
        rows.push(_popRow("Verified QB Wire", `${g.homeTeam} ${fmtSigned(-g.m9Base.injurySpreadDiff, 1)} pts`, "var(--red)"));
    }
    if (Array.isArray(g.portalOptouts) && g.portalOptouts.length > 0) {
        rows.push(_popRow("⚠️ Auto Portal/Opt-Out", g.portalOptouts[0], "var(--gold)"));
    }

    return `
        <div class="dp-pop-head">
            <span>WHY M9 EPA EDGE (${p.tipModelPct.toFixed(1)}%)</span>
            <span style="color:${getTierColor(p.tipBadge)};">${p.shortTitle}</span>
        </div>
        <div class="dp-pop-why">${whyTxt}</div>
        ${rows.length ? `<div class="dp-pop-rows">${rows.join("")}</div>` : ""}
    `;
}

function buildM7WeatherTipHTML(g) {
    const env = g.envPayload || {};
    const m7 = g.m7 || {};
    const isDome = Boolean(env.is_dome);
    const wScore = Number((g.weatherImpact && g.weatherImpact.score) || 2.0);
    const sh = Number(env.shelter_mult !== undefined ? env.shelter_mult : 1.0);
    const effW = Number(env.eff_wind_mph !== undefined ? env.eff_wind_mph : (g.windMph || 0));
    const gusts = Number(env.wind_gusts_mph || 0);
    const wxDrag = Number((g.homeTel && g.homeTel.weather_total_drag !== undefined) ? g.homeTel.weather_total_drag : (env.smooth_wind_drag || 0));
    const rows = [
        _popRow("Kickoff Forecast", isDome ? "Indoor Dome (72°F · 0 mph)" : `${Math.round(env.temperature_f || 54)}°F · ${Math.round(env.wind_mph || 0)} mph${gusts > 0 ? ` (G${Math.round(gusts)})` : ""}`),
        _popRow("Effective Field Wind", isDome ? "0.0 mph" : `${effW.toFixed(1)} mph${sh < 0.99 ? ` (${Math.round(sh * 100)}% canopy shelter)` : ""}`),
        _popRow("Air Density (ρ)", `${m7.airDensityRho || 1.225} kg/m³ (sea lvl 1.225)`),
        _popRow("Total Weather Impact", `${fmtSigned(wxDrag, 2)} pts`, wxDrag < 0 ? "var(--cyan)" : "var(--emerald)"),
        _popRow("FG Shift / Pass Mod", `${fmtSigned(m7.fgRangeShiftYards || 0, 1)} yds / ${fmtSigned(m7.passGameModifierYards || 0, 1)} yds`)
    ];
    return `
        <div class="dp-pop-head">
            <span>M7 WEATHER &amp; BALLISTICS</span>
            <span style="color:var(--cyan);">${wScore.toFixed(1)}/10</span>
        </div>
        <div class="dp-pop-why">${(g.weatherImpact && g.weatherImpact.summary) || "3-hour kickoff weather window from Open-Meteo."}</div>
        <div class="dp-pop-rows">${rows.join("")}</div>
    `;
}

function buildM8TravelTipHTML(g) {
    const circ = g.circPayload || {};
    const m8 = g.m8 || {};
    const miles = Math.round(circ.away_travel_miles || 0);
    const tz = Number(circ.away_tz_shift || 0);
    const rest = Number(circ.rest_differential_days || 0);
    const csi = Number(m8.circadianStrainIndex || 0);
    const dirTxt = tz > 0 ? `+${tz} TZ Eastbound (harder)` : (tz < 0 ? `${tz} TZ Westbound` : "Same Time Zone (0 TZ)");
    const whyTxt = g.neutralSite
        ? `Neutral-site game (${g.venueName || "Bowl/Neutral"}) — home-field &amp; road circadian bias are zeroed out.`
        : (csi > 0.8
            ? `Heavy road travel strain on <strong>${g.awayTeam}</strong> (${miles.toLocaleString()} mi, ${dirTxt}) gives <strong>${g.homeTeam}</strong> a late-game fatigue edge.`
            : `Manageable travel for <strong>${g.awayTeam}</strong> (${miles.toLocaleString()} mi, ${dirTxt}) — minimal circadian disruption.`);
    const rows = [
        _popRow("Road Travel Distance", `${miles.toLocaleString()} miles`),
        _popRow("Timezone Shift", dirTxt),
        _popRow("Circadian Penalty (Φ)", `${fmtSigned(m8.phiCircadianPenalty || 0, 2)} pts`),
        _popRow("Rest Differential", rest !== 0 ? `${g.homeTeam} ${rest > 0 ? "+" : ""}${rest} days` : "Even Rest (0 days)")
    ];
    return `
        <div class="dp-pop-head">
            <span>M8 TRAVEL &amp; CIRCADIAN</span>
            <span style="color:${csi > 0.8 ? "var(--red)" : "var(--text-1)"};">CSI ${csi.toFixed(2)}</span>
        </div>
        <div class="dp-pop-why">${whyTxt}</div>
        <div class="dp-pop-rows">${rows.join("")}</div>
    `;
}

function buildM11AltitudeTipHTML(g) {
    const em = g.elevActive || g.elevMatrix || { zoneNumber: 1, venueElevFeet: 0, direction: "ASCENT", deltaFeet: 0, psiElevPts: 0, qCurve: [0.382, 0.618, 1.618, 1.618] };
    const isDesc = em.direction === "DESCENT";
    const dFt = Number(em.deltaFeet || 0);
    const whyTxt = em.zoneNumber >= 7
        ? (isDesc
            ? `<strong>${g.awayTeam}</strong> is dropping <strong>${Math.abs(dFt).toLocaleString()} ft</strong> down to sea-level air — gives the visitor a 1Q oxygen burst with <strong>zero</strong> mountain hypoxia drag.`
            : `<strong>${g.awayTeam}</strong> is climbing <strong>+${Math.abs(dFt).toLocaleString()} ft</strong> into thin mountain air — triggers 4Q visitor hypoxia drag and overrides M13 underdog hype.`)
        : `Lowland / modest elevation change (${dFt >= 0 ? "+" : ""}${dFt.toLocaleString()} ft) — stays inside neutral Zones 1–6 with minimal altitude fatigue.`;
    const rows = [
        _popRow("Venue Elevation", `${Math.round(em.venueElevFeet || 0).toLocaleString()} ft`),
        _popRow("Elevation Swing (Δh)", `${dFt >= 0 ? "+" : ""}${dFt.toLocaleString()} ft (${em.direction})`),
        _popRow("M11 Spread Impact (Ψ)", `${fmtSigned(em.psiElevPts || 0, 2)} pts`),
        _popRow("Q1–Q4 Stamina Curve", (em.qCurve || [0.382, 0.618, 1.618, 1.618]).join(" → "))
    ];
    return `
        <div class="dp-pop-head">
            <span>M11 10-ZONE ALTITUDE</span>
            <span style="color:${em.zoneNumber >= 7 ? "var(--gold)" : "var(--text-1)"};">Zone ${em.zoneNumber} ${em.direction}</span>
        </div>
        <div class="dp-pop-why">${whyTxt}</div>
        <div class="dp-pop-rows">${rows.join("")}</div>
    `;
}

function buildProjTipHTML(p) {
    const g = p.gameRecord;
    const isMl = p.marketType === "moneyline";
    const gapPts = isMl ? Math.abs(p.projectedMean) : Math.abs(p.baseLine - p.projectedMean);
    const tipStr = p.marketType === "spread" ? fmtSigned(p.tipProjectedMean, 1) : Number(p.tipProjectedMean).toFixed(1);
    const bdStr = p.marketType === "spread" ? fmtSigned(p.bdProjectedMean, 1) : Number(p.bdProjectedMean).toFixed(1);
    const whyTxt = isMl
        ? `Fair margin of <strong>${fmtSigned(p.projectedMean, 1)}</strong> converts via our ${g.league} logistic curve into a <strong>${p.activeModelPct.toFixed(1)}%</strong> straight-up win probability.`
        : `DixPix's fair line sits <strong>${gapPts.toFixed(1)} pts</strong> off Vegas (${p.lineDisplay}), putting real value on <strong>${p.shortTitle}</strong>.`;
    const rows = [
        _popRow("Vegas Line", p.lineDisplay),
        _popRow("Just the Tip Fair", isMl ? `${p.tipModelPct.toFixed(1)}% Win` : tipStr),
        _popRow("Balls Deep Fair", AppState.activeMode === "tip" ? "🔒 Locked in Tip Mode" : (isMl ? `${p.bdModelPct.toFixed(1)}% Win` : bdStr)),
        _popRow("Mode Active", AppState.activeMode.replace("_", " ").toUpperCase())
    ];
    return `
        <div class="dp-pop-head"><span>WHY THIS PROJECTION</span><span>${p.shortTitle}</span></div>
        <div class="dp-pop-why">${whyTxt}</div>
        <div class="dp-pop-rows">${rows.join("")}</div>
    `;
}

function buildEvTipHTML(p) {
    const tierExplain = p.tierBadge === "SMASH"
        ? "Clears our ≥+10.0% EV (or validated v250.3 edge) SMASH threshold."
        : (p.tierBadge === "DIVERGENCE"
            ? "Quarantined (>6.0 pt Top-25 / >6.5 pt NFL divergence) — verify late QB/opt-out news before betting."
            : (p.tierBadge === "PASS"
                ? "≤-19.0% EV public trap or guardrail-blocked spot — fade or stay away."
                : "Inside the -18.9% to +9.9% EV TEASE zone — sportsbook vig eats most of the standalone edge."));
    const rows = [
        _popRow("Model Win Prob", `${p.activeModelPct.toFixed(1)}%`, getTierColor(p.tierBadge)),
        _popRow("Vegas Vig-Free Implied", `${p.vigFreePct.toFixed(1)}% (${p.baseOdds > 0 ? "+" : ""}${p.baseOdds})`),
        _popRow("Expected Value (EV)", `${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(1)}%`, getTierColor(p.tierBadge)),
        _popRow("Quarter-Kelly Stake", p.quarterKellyPct > 0 ? `${p.quarterKellyPct}% bankroll${p.isKellyCapped ? " (4% CAP)" : ""}` : "0.0% (No Bet)")
    ];
    return `
        <div class="dp-pop-head"><span>EXPECTED VALUE &amp; TIER</span><span>${p.tierBadge}</span></div>
        <div class="dp-pop-why">${tierExplain}</div>
        <div class="dp-pop-rows">${rows.join("")}</div>
    `;
}

function buildMarketCellTipHTML(p) {
    const g = p.gameRecord;
    const vm = g.v250Model || {};
    const rows = [];
    if (p.marketType === "spread") {
        const edge = Math.abs(p.baseLine - p.projectedMean).toFixed(1);
        rows.push(_popRow("Fair Line vs Vegas", `${fmtSigned(p.projectedMean, 1)} vs ${p.lineDisplay} (${edge} pt edge)`));
        if (g.league === "NFL" && vm.unit_breakdown) {
            const ub = vm.unit_breakdown;
            rows.push(_popRow("Unit Fit (Sec / Run)", `${fmtSigned(ub.wr_te_rb_vs_sec_pts || 0, 1)} / ${fmtSigned(ub.run_trench_fit_pts || 0, 1)} pts`));
            if (Math.abs(ub.qb_home_edge || 0) >= 0.1) rows.push(_popRow("QB Edge", `${g.homeTeam} ${fmtSigned(ub.qb_home_edge, 1)} pts`, "var(--gold)"));
        } else if (g.league === "NCAA" && vm.ncaa_breakdown) {
            const nb = vm.ncaa_breakdown;
            if (Math.abs(nb.qb_havoc_home_pts || 0) >= 0.1) rows.push(_popRow("QB-vs-Havoc", `${g.homeTeam} ${fmtSigned(nb.qb_havoc_home_pts, 1)} pts`, "var(--cyan)"));
            if (Array.isArray(g.portalOptouts) && g.portalOptouts.length > 0) rows.push(_popRow("⚠️ Portal/Opt-Out", g.portalOptouts[0], "var(--gold)"));
        }
    } else if (p.marketType === "total") {
        const isU = p.projectedMean < p.baseLine;
        const wxDrag = Number((g.homeTel && g.homeTel.weather_total_drag !== undefined) ? g.homeTel.weather_total_drag : (vm.smooth_wind_drag || 0));
        rows.push(_popRow("Proj vs Vegas O/U", `${Number(p.projectedMean).toFixed(1)} vs ${p.baseLine} (${isU ? "Under" : "Over"})`));
        rows.push(_popRow("Kickoff Weather Drag", `${fmtSigned(wxDrag, 2)} pts`, wxDrag < 0 ? "var(--cyan)" : "var(--emerald)"));
        if (g.awayTel && g.awayTel.pace_pg && g.homeTel && g.homeTel.pace_pg) {
            rows.push(_popRow("Avg Pace", `${((Number(g.awayTel.pace_pg) + Number(g.homeTel.pace_pg)) / 2).toFixed(1)} plays/gm`));
        }
    } else {
        rows.push(_popRow("Win% vs Market Imp", `${p.activeModelPct.toFixed(1)}% vs ${p.vigFreePct.toFixed(1)}%`));
        rows.push(_popRow("Fair Spread Margin", `${p.pickTeamCode} ${fmtSigned(p.projectedMean, 1)}`));
        if (p.isUpsetMlPick) rows.push(_popRow("Spot", "🍆💦 Raw Dog Outright Call", "var(--gold)"));
    }
    rows.push(_popRow("Win% · EV%", `${p.activeModelPct.toFixed(1)}% · ${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(1)}%`, getTierColor(p.tierBadge)));
    return `
        <div class="dp-pop-head"><span>WHY ${p.shortTitle}?</span><span>${p.tierBadge}</span></div>
        <div class="dp-pop-rows" style="border-top:none; padding-top:0;">${rows.join("")}</div>
        <div class="mono" style="font-size:9.5px; color:var(--text-3); margin-top:7px;">Click card for full Research Inspector breakdown →</div>
    `;
}

// ==========================================
// LIFECYCLE & LIVE POLLING
// ==========================================
document.addEventListener("DOMContentLoaded", () => {
    initDixPixPopovers();
    bindUIControls();
    syncModeButtonsUI();
    pollDataFeed();
    syncEspnLiveScores();
    setInterval(pollDataFeed, 5000);
    setInterval(syncEspnLiveScores, 60000);
});

function syncNcaaScopeUI() {
    const btn = document.getElementById("f-ncaa-scope");
    if (!btn) return;
    btn.classList.toggle("active-gold", AppState.ncaaTop25Only);
    btn.textContent = AppState.ncaaTop25Only ? "🏆 Top-25 Only" : "📋 All FBS & Bowls";
}

function bindUIControls() {
    const sortSel = document.getElementById("sort-select");
    if (sortSel) sortSel.value = AppState.sortOrder;
    syncNcaaScopeUI();
}

function updateDaVinciCustomCountBadge() {
    const badge = document.getElementById("davinci-custom-count");
    if (!badge) return;
    const cnt = Object.values(AppState.daVinciScripts).filter(
        s => s && (Math.abs(s.spreadDelta || 0) >= 0.05 || Math.abs(s.totalDelta || 0) >= 0.05)
    ).length;
    badge.textContent = `${cnt} Custom Script${cnt === 1 ? "" : "s"}`;
}

function syncModeButtonsUI() {
    const m = AppState.activeMode;
    const bTip = document.getElementById("btn-mode-tip");
    const bBd = document.getElementById("btn-mode-bd");
    const bDv = document.getElementById("btn-mode-dv");
    const dvBar = document.getElementById("davinci-bar");
    if (bTip) bTip.className = `mode-btn ${m === "tip" ? "active-tip" : ""}`;
    if (bBd) bBd.className = `mode-btn ${m === "balls_deep" ? "active-bd" : ""}`;
    if (bDv) bDv.className = `mode-btn ${m === "davinci" ? "active-dv" : ""}`;
    if (dvBar) dvBar.classList.toggle("open", m === "davinci");
    updateDaVinciCustomCountBadge();
}

// ==========================================
// GLOBAL WINDOW HANDLERS (MATCHING index.html 1:1)
// ==========================================
window.setAppView = function(viewName) {
    AppState.activeView = viewName;
    document.querySelectorAll(".view-section").forEach(sec => {
        sec.classList.toggle("active", sec.id === `view-${viewName}`);
    });
    document.querySelectorAll(".nav-btn, .mob-tab, .mob-faq-btn").forEach(btn => {
        btn.classList.toggle("active", btn.dataset.view === viewName);
    });
    const filterBar = document.getElementById("picks-filter-bar");
    if (filterBar) filterBar.style.display = (viewName === "picks") ? "flex" : "none";
    window.closeMobileInspector();
    window.scrollTo({ top: 0, behavior: "smooth" });
};

window.setEngineMode = function(modeName) {
    AppState.activeMode = modeName;
    syncModeButtonsUI();
    recalculateAndRenderAll({ isSliderDrag: false });
};

window.unlockBallsDeepMode = function(event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    window.setEngineMode("balls_deep");
};

function patchInspectorDaVinciLive(gameId) {
    const p = AppState.processedProps.find(x => x.propKey === AppState.selectedPropKey);
    if (!p || !p.gameRecord || p.gameRecord.gameId !== gameId) return;
    const g = p.gameRecord;
    const rawSc = AppState.daVinciScripts[gameId] || { spreadDelta: 0.0, totalDelta: 0.0 };
    const sc = (typeof calcDaVinciGameScript === "function")
        ? calcDaVinciGameScript(g.m9Bd.fairHomeSpread, g.baseTelemetryTotal, rawSc.spreadDelta, rawSc.totalDelta, g.league)
        : { isCustom: false, spreadDelta: rawSc.spreadDelta || 0, totalDelta: rawSc.totalDelta || 0, simHomeSpread: g.m9Bd.fairHomeSpread + (rawSc.spreadDelta || 0), simTotal: g.baseTelemetryTotal + (rawSc.totalDelta || 0), simHomePts: 21, simAwayPts: 21 };

    const spLbl = document.getElementById("insp-dv-spread-lbl");
    const totLbl = document.getElementById("insp-dv-total-lbl");
    const scLeft = document.getElementById("insp-dv-score-left");
    const scRight = document.getElementById("insp-dv-score-right");
    const stEl = document.getElementById("insp-dv-status");
    if (spLbl) spLbl.textContent = `${sc.spreadDelta > 0 ? "+" : ""}${sc.spreadDelta.toFixed(1)} pts`;
    if (totLbl) totLbl.textContent = `${sc.totalDelta > 0 ? "+" : ""}${sc.totalDelta.toFixed(1)} pts`;
    if (scLeft) scLeft.textContent = `Script: ${g.awayTeam} ${sc.simAwayPts} – ${g.homeTeam} ${sc.simHomePts}`;
    if (scRight) scRight.textContent = `${g.homeTeam} ${fmtSigned(sc.simHomeSpread, 1)} · O/U ${sc.simTotal}`;
    if (stEl) {
        stEl.innerHTML = sc.isCustom
            ? `<button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.resetDaVinciGameScript('${g.gameId}')">Reset Game</button>`
            : `<span class="mono" style="font-size:10px; color:var(--text-3);">Model Baseline</span>`;
    }

    // Live-recalculate selected prop Proj, Win%, EV%, and Badge without rebuilding the slider DOM
    const lgE = (typeof getLeagueEngine === "function") ? getLeagueEngine(g.league) : null;
    const spProbFn = (gap) => (lgE && g.league === "NCAA") ? lgE.winProb(gap) : calcPointGapWinProb(gap);
    const totProbFn = (gap) => (lgE && g.league === "NCAA" && lgE.totalWinProb) ? lgE.totalWinProb(gap) : calcPointGapWinProb(gap);

    let projVal = p.projectedMean;
    let winProb = p.activeModelProbRaw;
    if (p.marketType === "spread") {
        const dvSp = p.isHomeSpread ? sc.spreadDelta : -sc.spreadDelta;
        projVal = Number((p.bdProjectedMean + dvSp).toFixed(2));
        winProb = spProbFn(p.baseLine - projVal);
    } else if (p.marketType === "total") {
        projVal = Number(Math.max(17.5, Math.min(99.5, p.bdProjectedMean + sc.totalDelta)).toFixed(1));
        winProb = Math.max(0.50, totProbFn(Math.abs(projVal - p.baseLine)));
    } else if (p.marketType === "moneyline") {
        const isHomeMl = (p.pickTeamCode === g.homeTeam);
        const dvSp = isHomeMl ? sc.spreadDelta : -sc.spreadDelta;
        projVal = Number((p.bdProjectedMean + dvSp).toFixed(2));
        winProb = spProbFn(0.0 - projVal);
    }

    const evRes = calcExpectedValueAndKelly(winProb, p.baseOdds || -110);
    const evPct = Number(evRes.evPercentage.toFixed(1));
    const winPct = Number((winProb * 100.0).toFixed(1));
    const tier = p.gatekeeperBlocked ? "PASS" : getTierFromEv(evPct);
    const col = getTierColor(tier);

    const projEl = document.getElementById("insp-proj-val");
    const evEl = document.getElementById("insp-ev-val");
    const badgeWrap = document.getElementById("insp-tier-badge-wrap");
    const sigMeta = document.getElementById("insp-sig-meta");
    if (projEl) {
        projEl.style.color = col;
        projEl.textContent = (p.marketType === "moneyline")
            ? `${winPct.toFixed(1)}%`
            : (p.marketType === "spread" ? fmtSigned(projVal, 1) : Number(projVal).toFixed(1));
    }
    if (evEl) {
        evEl.style.color = col;
        evEl.textContent = `${evPct > 0 ? "+" : ""}${evPct.toFixed(1)}%`;
    }
    if (badgeWrap) badgeWrap.innerHTML = renderTierBadgeHTML(tier);
    if (sigMeta) {
        const kStr = evRes.quarterKellyStakePct > 0
            ? `f*: ${evRes.quarterKellyStakePct.toFixed(2)}%${evRes.isKellyCapped ? " (4% CAP)" : ""}`
            : "0% Kelly";
        sigMeta.textContent = `Win ${winPct.toFixed(1)}% · ${kStr}`;
    }

    // Also update Outright Winner callout live
    const mlWrap = document.getElementById("insp-ml-winner-txt");
    if (mlWrap) {
        const simWinner = (sc.simHomeSpread <= 0) ? g.homeTeam : g.awayTeam;
        const simWp = Number((spProbFn(Math.abs(sc.simHomeSpread)) * 100.0).toFixed(1));
        mlWrap.innerHTML = `🏆 Outright Winner: <strong style="color:var(--text-1);">${simWinner}</strong> (${simWp}%)`;
    }
}

window.updateDaVinciGameScript = function(gameId, field, rawVal) {
    if (!gameId) return;
    const val = parseFloat(rawVal) || 0.0;
    if (!AppState.daVinciScripts[gameId]) {
        AppState.daVinciScripts[gameId] = { spreadDelta: 0.0, totalDelta: 0.0 };
    }
    AppState.daVinciScripts[gameId][field] = val;
    updateDaVinciCustomCountBadge();
    if (dvRafPending) return;
    dvRafPending = true;
    requestAnimationFrame(() => {
        dvRafPending = false;
        patchInspectorDaVinciLive(gameId);
    });
};

window.commitDaVinciGameScript = function() {
    recalculateAndRenderAll({ isSliderDrag: false });
};

window.resetDaVinciGameScript = function(gameId) {
    if (gameId && AppState.daVinciScripts[gameId]) {
        delete AppState.daVinciScripts[gameId];
    }
    updateDaVinciCustomCountBadge();
    recalculateAndRenderAll({ isSliderDrag: false });
};

window.resetAllDaVinciScripts = function() {
    AppState.daVinciScripts = {};
    AppState.intensitySlider = 0.0;
    updateDaVinciCustomCountBadge();
    recalculateAndRenderAll({ isSliderDrag: false });
};

window.setLeagueFilter = function(lg) {
    AppState.leagueFilter = lg;
    AppState.filters.nfl = (lg === "ALL" || lg === "NFL");
    AppState.filters.ncaa = (lg === "ALL" || lg === "NCAA");
    ["ALL", "NFL", "NCAA"].forEach(k => {
        const el = document.getElementById(`f-lg-${k}`);
        if (el) el.classList.toggle("active", k === lg);
    });
    recalculateAndRenderAll({ isSliderDrag: false });
};

window.toggleNcaaTop25Filter = function() {
    AppState.ncaaTop25Only = !AppState.ncaaTop25Only;
    AppState.ledgerShowAllCompleted = !AppState.ncaaTop25Only;
    syncNcaaScopeUI();
    recalculateAndRenderAll({ isSliderDrag: false });
};

window.setMarketFilter = function(mk) {
    AppState.marketFilter = mk;
    ["ALL", "spread", "total", "moneyline"].forEach(k => {
        const el = document.getElementById(`f-mk-${k}`);
        if (el) el.classList.toggle("active", k === mk);
    });
    renderPicksFeed();
};

window.toggleSmashFilter = function() {
    AppState.smashOnly = !AppState.smashOnly;
    const el = document.getElementById("f-smash");
    if (el) el.classList.toggle("active-smash", AppState.smashOnly);
    renderPicksFeed();
};

window.toggleWeatherFilter = function() {
    AppState.weatherOnly = !AppState.weatherOnly;
    const el = document.getElementById("f-weather");
    if (el) el.classList.toggle("active-weather", AppState.weatherOnly);
    renderPicksFeed();
};

window.setSearchFilter = function(val) {
    AppState.searchQuery = String(val || "").trim().toLowerCase();
    renderPicksFeed();
};

window.setSortOrder = function(val) {
    AppState.sortOrder = val || "ev";
    renderPicksFeed();
};

window.selectPick = function(propKey, openMobileSheet = false) {
    AppState.selectedPropKey = propKey;
    renderPicksFeed();
    renderPickInspector();
    if (openMobileSheet && window.innerWidth <= 960) {
        const wrap = document.getElementById("inspector-wrap");
        const bd = document.getElementById("drawer-backdrop");
        if (wrap) wrap.classList.add("mobile-open");
        if (bd) bd.classList.add("open");
    }
};

window.closeMobileInspector = function() {
    const wrap = document.getElementById("inspector-wrap");
    const slip = document.getElementById("slip-drawer");
    const bd = document.getElementById("drawer-backdrop");
    if (wrap) wrap.classList.remove("mobile-open");
    if (bd && (!slip || !slip.classList.contains("open"))) {
        bd.classList.remove("open");
    }
};

window.toggleSlipDrawer = function(open) {
    const drawer = document.getElementById("slip-drawer");
    const bd = document.getElementById("drawer-backdrop");
    const wrap = document.getElementById("inspector-wrap");
    if (wrap && open) wrap.classList.remove("mobile-open");
    if (drawer) drawer.classList.toggle("open", Boolean(open));
    if (bd) bd.classList.toggle("open", Boolean(open));
};

window.closeModuleDossier = function() {
    AppState.activeDossier = null;
    const drawer = document.getElementById("dossier-drawer");
    const slip = document.getElementById("slip-drawer");
    const wrap = document.getElementById("inspector-wrap");
    const bd = document.getElementById("drawer-backdrop");
    if (drawer) drawer.classList.remove("open");
    if (bd && (!slip || !slip.classList.contains("open")) && (!wrap || !wrap.classList.contains("mobile-open"))) {
        bd.classList.remove("open");
    }
};

window.closeAllOverlays = function() {
    window.toggleSlipDrawer(false);
    window.closeMobileInspector();
    window.closeModuleDossier();
};

window.setFivePackView = function(view) {
    AppState.fivePackView = view || "main_stage";
    const mainBtn = document.getElementById("fp-tab-main");
    const porkyBtn = document.getElementById("fp-tab-porkys");
    if (mainBtn) mainBtn.classList.toggle("active", AppState.fivePackView === "main_stage");
    if (porkyBtn) porkyBtn.classList.toggle("active", AppState.fivePackView === "porkys");
    renderFlagshipFivePack();
};

window.setWeatherLabView = function(mode) {
    AppState.weatherLabView = mode || "cards";
    const cBtn = document.getElementById("wl-view-cards");
    const tBtn = document.getElementById("wl-view-table");
    const grid = document.getElementById("weather-lab-grid");
    const tbl = document.getElementById("biolab-container");
    if (cBtn) cBtn.classList.toggle("active", AppState.weatherLabView === "cards");
    if (tBtn) tBtn.classList.toggle("active", AppState.weatherLabView === "table");
    if (grid) grid.style.display = (AppState.weatherLabView === "cards") ? "grid" : "none";
    if (tbl) tbl.style.display = (AppState.weatherLabView === "table") ? "block" : "none";
};

window.setModulesSubView = function(sub) {
    AppState.modulesSubView = sub || "compendium";
    const compBtn = document.getElementById("mod-tab-comp");
    const telBtn = document.getElementById("mod-tab-tel");
    const compPanel = document.getElementById("modules-compendium-panel");
    const telPanel = document.getElementById("modules-telemetry-panel");
    if (compBtn) compBtn.classList.toggle("active", AppState.modulesSubView === "compendium");
    if (telBtn) telBtn.classList.toggle("active", AppState.modulesSubView === "telemetry");
    if (compPanel) compPanel.style.display = (AppState.modulesSubView === "compendium") ? "block" : "none";
    if (telPanel) telPanel.style.display = (AppState.modulesSubView === "telemetry") ? "block" : "none";
};

window.toggleModuleGuide = function() {
    AppState.showModuleGuide = !AppState.showModuleGuide;
    const box = document.getElementById("module-reader-guide");
    const btn = document.getElementById("mod-tab-guide");
    if (box) box.style.display = AppState.showModuleGuide ? "grid" : "none";
    if (btn) {
        btn.classList.toggle("active", AppState.showModuleGuide);
        btn.textContent = AppState.showModuleGuide ? "How to Read ▲" : "How to Read ▼";
    }
};

window.toggleHorseCocks = function() {
    AppState.showHorseCocks = !AppState.showHorseCocks;
    const box = document.getElementById("horsecocks-stage-wrap");
    const btn = document.getElementById("mod-tab-horse");
    if (box) box.style.display = AppState.showHorseCocks ? "block" : "none";
    if (btn) btn.classList.toggle("active-gold", AppState.showHorseCocks);
};

window.toggleParlayLeg = function(propKey, event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    if (AppState.selectedParlayLegs.has(propKey)) {
        AppState.selectedParlayLegs.delete(propKey);
        AppState.safeFloorParlayLegs.delete(propKey);
        AppState.wongTeaserParlayLegs.delete(propKey);
    } else {
        AppState.selectedParlayLegs.add(propKey);
    }
    renderPicksFeed();
    renderPickInspector();
    renderFlagshipFivePack();
    if (typeof renderCombinatoricsDeck === "function") renderCombinatoricsDeck();
};

window.loadFlagshipPreset = function(onlyMenage = false, useKeyAlts = false, useWongTeaser = false) {
    AppState.selectedParlayLegs.clear();
    AppState.safeFloorParlayLegs.clear();
    AppState.wongTeaserParlayLegs.clear();
    AppState.flagshipFivePack.forEach(p => {
        if (!onlyMenage || (p.flagshipSlot && p.flagshipSlot.includes("MÉNAGE"))) {
            AppState.selectedParlayLegs.add(p.propKey);
            if (useWongTeaser) AppState.wongTeaserParlayLegs.add(p.propKey);
            else if (useKeyAlts) AppState.safeFloorParlayLegs.add(p.propKey);
        }
    });
    renderPicksFeed();
    renderPickInspector();
    renderFlagshipFivePack();
    if (typeof renderCombinatoricsDeck === "function") renderCombinatoricsDeck();
    window.toggleSlipDrawer(true);
};

window.loadPorkysPreset = function(event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    AppState.selectedParlayLegs.clear();
    AppState.safeFloorParlayLegs.clear();
    AppState.wongTeaserParlayLegs.clear();
    AppState.porkysFivePack.forEach(item => {
        if (item.fadeProp && item.fadeProp.propKey) {
            AppState.selectedParlayLegs.add(item.fadeProp.propKey);
            AppState.safeFloorParlayLegs.add(item.fadeProp.propKey);
        }
    });
    renderPicksFeed();
    renderPickInspector();
    renderFlagshipFivePack();
    if (typeof renderCombinatoricsDeck === "function") renderCombinatoricsDeck();
    window.toggleSlipDrawer(true);
};

window.clearParlaySlip = function(event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    AppState.selectedParlayLegs.clear();
    AppState.safeFloorParlayLegs.clear();
    AppState.wongTeaserParlayLegs.clear();
    renderPicksFeed();
    renderPickInspector();
    renderFlagshipFivePack();
    if (typeof renderCombinatoricsDeck === "function") renderCombinatoricsDeck();
};

// ==========================================
// DATA FEED POLLING & MATH SAFE WRAPPERS
// ==========================================
async function pollDataFeed() {
    let textData = "";
    try {
        const response = await fetch(`./data.json?t=${Date.now()}`, { cache: "no-store" });
        if (!response.ok) return;
        textData = await response.text();
    } catch (err) {
        console.warn("DixPix Polling Notice: Waiting for data.json feed...", err.message);
        return;
    }
    if (textData !== AppState.lastDataHash) {
        try {
            AppState.rawPayload = JSON.parse(textData);
            AppState.lastDataHash = textData;
        } catch (parseErr) {
            console.error("DixPix data.json Parse Error:", parseErr);
            return;
        }
        if (AppState.activeSport === "football") {
            recalculateAndRenderAll({ isSliderDrag: false });
        }
    }
}

function snapToHalfPointHook(lineVal, deltaPts) {
    return Math.floor(lineVal + deltaPts) + 0.5;
}

function calcMomentumArc(sliderVal, scale = 1.0) {
    if (!sliderVal) return 0.0;
    const norm = Math.max(-1.0, Math.min(1.0, sliderVal / (2.0 * PHI)));
    const exponent = 2.0 / PHI;
    const arc = Math.sign(norm) * Math.pow(Math.abs(norm), exponent) * (PHI * PHI) * scale;
    return Number(arc.toFixed(3));
}

function getVerifiedQbDeltaSafe(teamTel) {
    if (typeof getVerifiedQbDelta === "function") return getVerifiedQbDelta(teamTel);
    if (!teamTel) return 0.0;
    const raw = Number(teamTel.qb_replacement_delta || 0);
    if (raw === 0) return 0.0;
    if (Array.isArray(teamTel.injuries_summary) && teamTel.injuries_summary.length > 0) {
        if (!teamTel.injuries_summary.some(s => String(s).toUpperCase().includes("(QB,"))) return 0.0;
    }
    return Number(Math.max(-3.5, Math.min(0.0, raw)).toFixed(2));
}

function calcKeyNumberAltSpreadSafe(baseLine, modelFairLine, baseOdds = -110) {
    if (typeof calcKeyNumberAltSpread === "function") {
        return calcKeyNumberAltSpread(baseLine, modelFairLine, baseOdds);
    }
    const line = Number(baseLine || 0);
    const fair = Number(modelFairLine !== undefined ? modelFairLine : line);
    const altLine = snapToHalfPointHook(line, +3.5);
    const altProb = Math.min(0.95, Math.max(0.05, calcPointGapWinProb(altLine - fair)));
    const evObj = calcExpectedValueAndKelly(altProb, -185);
    return {
        altLine, altOdds: -185, altProb, altProbPct: Number((altProb * 100).toFixed(1)),
        merRatio: 1.2, isMerApproved: true, altEvPct: Number(evObj.evPercentage.toFixed(2)),
        keyLabel: "2-Key Alt Buy", altStr: `Alt ${altLine > 0 ? "+" : ""}${altLine.toFixed(1)} (-185)`,
        tier2Line: null, tier2Mode: null, tier2Approved: false, tier2Label: ""
    };
}

function calcReportCalibratedTotalSafe(vegasTotal, ogTipTotal, envPayload = {}, circPayload = {}, elevMatrix = null, gameLeague = "NFL", hasBackupQb = false) {
    if (typeof calcReportCalibratedTotal === "function") {
        const res = calcReportCalibratedTotal(vegasTotal, ogTipTotal, envPayload, circPayload, elevMatrix, gameLeague, hasBackupQb);
        if (res && res.regime) return res;
    }
    const vTot = Number(vegasTotal || ogTipTotal || 45.0);
    const tipTot = Number(ogTipTotal !== undefined && ogTipTotal !== null ? ogTipTotal : vTot);
    const safeDir = tipTot < vTot ? "U" : "O";
    const safeLine = safeDir === "U" ? (Math.floor(vTot + 4.0) + 0.5) : (Math.floor(vTot - 4.0) + 0.5);
    return {
        regime: "TIP_ALIGNED_SAFE",
        ballsDeepTotal: Number(tipTot.toFixed(1)),
        safeDir, safeLine, safeOdds: -175, safeProb: 0.75, safeProbPct: 75.0, safeEvPct: 17.8,
        safeLabel: `Alt ${safeDir} ${safeLine.toFixed(1)} (-175)`
    };
}

// ==========================================
// MASTER CALCULATION PIPELINE (1:1 WITH math_engine.js v323)
// ==========================================
function recalculateAndRenderAll(opts = {}) {
    const isSliderDrag = Boolean(opts && opts.isSliderDrag);
    if (!AppState.rawPayload || !AppState.rawPayload.games) return;

    const defaultLeague = (AppState.rawPayload.slate_info && AppState.rawPayload.slate_info.league) || "NFL";
    const mode = AppState.activeMode;
    const sliderVal = (mode === "davinci") ? AppState.intensitySlider : 0.0;
    const isActiveMomentumArc = (mode === "davinci" && sliderVal !== 0);
    const playScaler = (typeof GOLDEN_PLAY_SCALER !== "undefined") ? GOLDEN_PLAY_SCALER : 38.5145;

    const eligibleGamesForCutoff = AppState.rawPayload.games.filter(g => shouldIncludeGame(g, defaultLeague));
    AppState.mnfCutoffMs = computeUpcomingMnfCutoffMs(eligibleGamesForCutoff);

    AppState.processedGames = [];
    AppState.processedProps = [];

    AppState.rawPayload.games.forEach(game => {
        try {
            const gameLeague = game.league || defaultLeague;
            if (!shouldIncludeGame(game, defaultLeague)) return;

            const isCurrentWeek = isGameInCurrentWeek(game.commence_time, AppState.mnfCutoffMs);
            const cleanHome = cleanTeamCode(game.home_team);
            const cleanAway = cleanTeamCode(game.away_team);

            const envPayload = game.environmental_payload || {};
            const circPayload = game.circadian_payload || {};
            const homeTel = (game.team_telemetry && game.team_telemetry.home) || {};
            const awayTel = (game.team_telemetry && game.team_telemetry.away) || {};

            const m7 = calcBarometricBallistics(envPayload);
            const m8 = calcCircadianStrain(circPayload, game.kickoff_local_hour);

            let vegasHomeSpread = 0;
            let vegasTotalLine = (gameLeague === "NCAA") ? 51.5 : 43.5;
            if (Array.isArray(game.props_board)) {
                const homeSpreadObj = game.props_board.find(
                    p => p.market_type === "spread" && p.player.startsWith(`${game.home_team} `)
                );
                const awaySpreadObj = game.props_board.find(
                    p => p.market_type === "spread" && p.player.startsWith(`${game.away_team} `)
                );
                if (homeSpreadObj && homeSpreadObj.base_line !== undefined) {
                    vegasHomeSpread = Number(homeSpreadObj.base_line);
                } else if (awaySpreadObj && awaySpreadObj.base_line !== undefined) {
                    vegasHomeSpread = -Number(awaySpreadObj.base_line);
                }
                const totalObj = game.props_board.find(p => p.market_type === "total");
                if (totalObj && totalObj.base_line !== undefined) {
                    vegasTotalLine = Number(totalObj.base_line);
                }
            }

            const elevTip = calcTenZoneElevationMatrix(envPayload, circPayload, "tip", 0.0);
            const elevBd = calcTenZoneElevationMatrix(envPayload, circPayload, "balls_deep", 0.0);
            const elevActive = calcTenZoneElevationMatrix(envPayload, circPayload, mode, sliderVal);

            const m11Bd = calcBiophysicalMassLoad(envPayload, homeTel, 95.0, 0.62, "balls_deep", 0.0);
            const m12Bd = calcTurnoverEPAMatrix({ home: homeTel, away: awayTel }, gameLeague, "balls_deep", 0.0);

            const m11 = calcBiophysicalMassLoad(envPayload, homeTel, 95.0, 0.62, mode, sliderVal);
            const m12 = calcTurnoverEPAMatrix({ home: homeTel, away: awayTel }, gameLeague, mode, sliderVal);

            const rawCoupledBd = -calcCoupledInteractionPsi(m11Bd.phiBioScore, m12Bd.netTurnoverEPA, 0.0);
            const psiCoupledBd = Number(Math.max(-2.85, Math.min(2.85, rawCoupledBd)).toFixed(3));

            const rawCoupledActive = (mode === "tip")
                ? 0.0
                : -calcCoupledInteractionPsi(m11.phiBioScore, m12.netTurnoverEPA, sliderVal);
            const psiCoupledActive = Number(Math.max(-3.65, Math.min(3.65, rawCoupledActive)).toFixed(3));

            const gameWithLeague = Object.assign({}, game, { league: gameLeague });

            const m9Base = calcFullGameFairMargin(
                gameWithLeague, m8.phiCircadianPenalty, 0, "tip", vegasHomeSpread, 0, elevTip, 0.0
            );
            const m9Bd = calcFullGameFairMargin(
                gameWithLeague, m8.phiCircadianPenalty, psiCoupledBd, "balls_deep", vegasHomeSpread, elevBd.psiElevPts, elevBd, 0.0
            );
            const m9 = (mode === "tip")
                ? m9Base
                : ((mode === "balls_deep")
                    ? m9Bd
                    : calcFullGameFairMargin(
                        gameWithLeague, m8.phiCircadianPenalty, psiCoupledActive, "davinci", vegasHomeSpread, elevActive.psiElevPts, elevActive, sliderVal
                    ));

            const psiBd = Number((m9Bd.fairHomeSpread - m9Base.fairHomeSpread).toFixed(2));
            const psi11_12 = (mode === "tip") ? 0 : Number((m9.fairHomeSpread - m9Base.fairHomeSpread).toFixed(2));

            const windMph = envPayload.is_dome ? 0 : (envPayload.wind_mph || 0);
            const windPenalty = Math.max(0, (windMph - 10.0) * 0.25);
            const totalIntercept = (gameLeague === "NCAA") ? 51.450 : MODEL_TOTAL_INTERCEPT;

            let baseTelemetryTotal;
            if (typeof calcIndependentTotalTip === "function") {
                baseTelemetryTotal = calcIndependentTotalTip(homeTel, awayTel, gameLeague, windMph, m8.delayTotalDragPts);
            } else {
                const epaSum = Math.max(-0.20, Math.min(0.20, (homeTel.net_epa_per_play || 0) + (awayTel.net_epa_per_play || 0)));
                baseTelemetryTotal = Number(Math.max(28.0, Math.min(78.0, totalIntercept + (epaSum * playScaler) - windPenalty)).toFixed(1));
            }

            const m13Details = (mode === "davinci" ? m9.m13Details : m9Bd.m13Details) || {
                mRiseMultiplier: 1.0, mRiseDog: 1.0, mRiseFav: 1.0, mRiseSignedHomeDelta: 0.0,
                deltaContext: 0.0, dogHavocRatio: 1.0, riseHomeSpreadAdj: 0.0,
                propMeanMultDog: 1.0, propMeanMultFav: 1.0, m11OverrideApplied: false, coachSyncBlocked: false
            };

            const thirdStringTeamClean = m9Base.thirdStringTeam ? cleanTeamCode(m9Base.thirdStringTeam) : null;
            const weatherImpact = computeWeatherImpact(envPayload, m7, elevBd);

            const gameRecord = {
                gameId: game.game_id,
                league: gameLeague,
                isCurrentWeek,
                weekLabel: inferFootballWeekLabel(game, "Week 11"),
                matchup: `${cleanAway} @ ${cleanHome}`,
                homeTeam: cleanHome,
                awayTeam: cleanAway,
                homeFullName: game.home_full_name || cleanHome,
                awayFullName: game.away_full_name || cleanAway,
                commenceTime: game.commence_time,
                kickoffShort: formatKickoffShort(game.commence_time),
                envPayload,
                circPayload,
                elevationM: envPayload.elevation_m || 0,
                windMph,
                vegasHomeSpread,
                vegasTotalLine,
                m7, m8, m9Base, m9Bd, m9, m11, m12,
                elevMatrix: elevBd,
                elevActive,
                psiElev: elevActive.psiElevPts,
                m11CombinedDisplay: Number((m11.phiBioScore + Math.abs(elevActive.psiElevPts)).toFixed(4)),
                m13Details,
                m13Rise: m13Details.mRiseSignedHomeDelta,
                thirdStringQbAlert: m9Base.thirdStringQbAlert,
                thirdStringTeam: thirdStringTeamClean,
                psiBd,
                psi11_12,
                baseTelemetryTotal,
                weatherImpact,
                spreadDivergencePts: Number(Math.abs(m9Base.fairHomeSpread - vegasHomeSpread).toFixed(2)),
                top25SpreadQuarantined: Boolean(gameLeague === "NCAA" && isRankedNCAAGame(game) && Math.abs(m9Base.fairHomeSpread - vegasHomeSpread) > TOP25_SPREAD_DIVERGENCE_CAP),
                divergenceAlert: Boolean(game.divergence_alert || (gameLeague === "NCAA" && isRankedNCAAGame(game) && Math.abs(m9Base.fairHomeSpread - vegasHomeSpread) > TOP25_SPREAD_DIVERGENCE_CAP)),
                portalOptouts: Array.isArray(game.portal_optout_summary) ? game.portal_optout_summary : [],
                v250Model: game.v250_model || null,
                venueName: game.venue_name || "",
                neutralSite: Boolean(game.neutral_site),
                homeTel,
                awayTel,
                daVinciScript: (() => {
                    const rawSc = (mode === "davinci" && AppState.daVinciScripts[game.game_id]) || { spreadDelta: 0, totalDelta: 0 };
                    const baseSp = m9Bd.fairHomeSpread;
                    const baseTot = baseTelemetryTotal;
                    if (typeof calcDaVinciGameScript === "function") {
                        return calcDaVinciGameScript(baseSp, baseTot, rawSc.spreadDelta, rawSc.totalDelta, gameLeague);
                    }
                    return { isCustom: false, spreadDelta: 0, totalDelta: 0, simHomeSpread: baseSp, simTotal: baseTot, simHomePts: 21, simAwayPts: 21, simHomeMlPct: 50, simAwayMlPct: 50 };
                })(),
                ...(() => {
                    const rawSc = (mode === "davinci" && AppState.daVinciScripts[game.game_id]) || null;
                    const effHomeSp = (rawSc && (rawSc.spreadDelta || 0) !== 0) ? (m9Bd.fairHomeSpread + rawSc.spreadDelta) : m9.fairHomeSpread;
                    const lgE = (typeof getLeagueEngine === "function") ? getLeagueEngine(gameLeague) : null;
                    const pFn = (gap) => (lgE && gameLeague === "NCAA") ? lgE.winProb(gap) : calcPointGapWinProb(gap);
                    const pickHome = (effHomeSp <= 0);
                    const winProb = pFn(Math.abs(effHomeSp));
                    const isDog = Boolean((pickHome && vegasHomeSpread > 0) || (!pickHome && vegasHomeSpread < 0));
                    // v267.3 RAW DOGS: Every >50% outright Vegas underdog (NFL & NCAA) is a 🍆💦 Raw Dog (58.7% gates underdog ML SMASH for both leagues)
                    return {
                        mlWinnerTeam: pickHome ? cleanHome : cleanAway,
                        mlTipWinnerTeam: (m9Base.fairHomeSpread <= 0) ? cleanHome : cleanAway,
                        mlWinnerProbPct: Number((winProb * 100.0).toFixed(1)),
                        mlIsDog: isDog,
                        mlIsUpset: isDog
                    };
                })(),
                mlHomeOdds: (() => {
                    const m = Array.isArray(game.props_board) && game.props_board.find(x => x.market_type === "moneyline" && !x.is_away_player);
                    return m ? Number(m.base_odds_over) : null;
                })(),
                mlAwayOdds: (() => {
                    const m = Array.isArray(game.props_board) && game.props_board.find(x => x.market_type === "moneyline" && x.is_away_player);
                    return m ? Number(m.base_odds_over) : null;
                })()
            };

            AppState.processedGames.push(gameRecord);

            if (Array.isArray(game.props_board)) {
                game.props_board.forEach((prop, idx) => {
                    const propKey = `${game.game_id}_${prop.market_type}_${idx}`;
                    const m1 = calcVigFreeProbability(prop.base_odds_over || -110, prop.base_odds_under || -110);
                    const vigFreeOver = m1.trueProbA;
                    const vegasLine = (prop.base_line !== undefined && prop.base_line !== null) ? Number(prop.base_line) : 0;
                    const isHomeSpread = prop.market_type === "spread" && prop.player.startsWith(`${game.home_team} `);
                    const isAwayPlayer = Boolean(
                        prop.is_away_player ||
                        (prop.team && cleanTeamCode(prop.team) === cleanAway) ||
                        (prop.player && prop.player.startsWith(`${game.away_team} `))
                    );
                    const playerTeamSpread = isAwayPlayer ? -vegasHomeSpread : vegasHomeSpread;
                    const isUnderdogPlayer = playerTeamSpread > 0;

                    const gatekeeper = evaluatePropGatekeepers(prop, {
                        playerTeamSpread,
                        isRoadPlayer: isAwayPlayer,
                        elevMatrix: (mode === "tip") ? null : elevActive,
                        teamTelemetry: isAwayPlayer ? awayTel : homeTel,
                        oppTelemetry: isAwayPlayer ? homeTel : awayTel,
                        thirdStringQbAlert: m9Base.thirdStringQbAlert,
                        thirdStringTeam: thirdStringTeamClean,
                        isUnderLean: (prop.market_type === "total" && baseTelemetryTotal < vegasLine)
                    });

                    let baseProjectedLine = vegasLine, tipModelProb = 0.50;
                    let bdProjectedLine = vegasLine, bdModelProb = 0.50;
                    let finalCalculatedLine = vegasLine, activeModelProb = 0.50;

                    let safeFloorHookNum = vegasLine, safeFloorLabel = "", safeFloorOdds = -175;
                    let safeFloorWinPct = 82.0, safeFloorEvPct = 0.0, keyAltMer = 1.0, keyAltNote = "";
                    let tier2Line = null, tier2ProbPct = 78.0, tier2Approved = false, tier2Mode = null, tier2Label = "";
                    let totalRegime = "", ceilingHookNum = vegasLine, bdAltLineLabel = "", bdLongerOdds = 145, bdReachProb = 0.50;
                    const hasBackupQb = Boolean(getVerifiedQbDeltaSafe(homeTel) < 0 || getVerifiedQbDeltaSafe(awayTel) < 0);

                    if (prop.market_type === "spread") {
                        baseProjectedLine = isHomeSpread ? m9Base.fairHomeSpread : Number((-m9Base.fairHomeSpread).toFixed(2));
                        bdProjectedLine = isHomeSpread ? m9Bd.fairHomeSpread : Number((-m9Bd.fairHomeSpread).toFixed(2));
                        const dvSpDelta = (mode === "davinci" && gameRecord.daVinciScript && gameRecord.daVinciScript.isCustom)
                            ? (isHomeSpread ? gameRecord.daVinciScript.spreadDelta : -gameRecord.daVinciScript.spreadDelta)
                            : 0.0;
                        finalCalculatedLine = (mode === "balls_deep")
                            ? bdProjectedLine
                            : ((mode === "davinci")
                                ? Number((bdProjectedLine + dvSpDelta).toFixed(2))
                                : baseProjectedLine);

                        const lgEng = (typeof getLeagueEngine === "function") ? getLeagueEngine(gameLeague) : null;
                        const probFn = (gap) => (lgEng && gameLeague === "NCAA") ? lgEng.winProb(gap) : calcPointGapWinProb(gap);
                        tipModelProb = probFn(vegasLine - baseProjectedLine);
                        bdModelProb = probFn(vegasLine - bdProjectedLine);
                        activeModelProb = (mode === "balls_deep") ? bdModelProb : ((mode === "davinci") ? probFn(vegasLine - finalCalculatedLine) : tipModelProb);

                        const keyAltObj = (lgEng && gameLeague === "NCAA")
                            ? lgEng.keyAlt(vegasLine, bdProjectedLine, prop.base_odds_over || -110)
                            : calcKeyNumberAltSpreadSafe(vegasLine, bdProjectedLine, prop.base_odds_over || -110);
                        const baseAltSpread = snapToHalfPointHook(vegasLine, -3.0);
                        const spreadArc = isActiveMomentumArc ? calcMomentumArc(sliderVal, 1.0) : 0.0;

                        const safeSpreadVal = isActiveMomentumArc ? Number((keyAltObj.altLine - spreadArc).toFixed(2)) : keyAltObj.altLine;
                        safeFloorHookNum = safeSpreadVal;
                        safeFloorOdds = keyAltObj.altOdds;
                        keyAltMer = keyAltObj.merRatio;
                        keyAltNote = keyAltObj.keyLabel;
                        tier2Line = keyAltObj.tier2Line;
                        tier2ProbPct = keyAltObj.tier2ProbPct || 78.0;
                        tier2Approved = Boolean(keyAltObj.tier2Approved);
                        tier2Mode = keyAltObj.tier2Mode || null;
                        tier2Label = keyAltObj.tier2Label || "";

                        if (isActiveMomentumArc) {
                            const safeProbRaw = Math.min(0.96, Math.max(0.05, probFn(safeSpreadVal - finalCalculatedLine)));
                            safeFloorWinPct = Number((safeProbRaw * 100).toFixed(1));
                            safeFloorEvPct = Number(calcExpectedValueAndKelly(safeProbRaw, safeFloorOdds).evPercentage.toFixed(2));
                            safeFloorLabel = `Alt ${safeSpreadVal > 0 ? "+" : ""}${safeSpreadVal.toFixed(2)} (${safeFloorOdds})`;
                        } else {
                            safeFloorWinPct = keyAltObj.altProbPct;
                            safeFloorEvPct = keyAltObj.altEvPct;
                            safeFloorLabel = keyAltObj.altStr;
                        }

                        const altSpreadVal = isActiveMomentumArc ? Number((baseAltSpread - spreadArc).toFixed(2)) : baseAltSpread;
                        ceilingHookNum = altSpreadVal;
                        const altFmt = isActiveMomentumArc ? altSpreadVal.toFixed(2) : altSpreadVal.toFixed(1);
                        bdAltLineLabel = `Alt ${altSpreadVal > 0 ? "+" : ""}${altFmt} (+145)`;
                        bdLongerOdds = 145;
                        bdReachProb = probFn(altSpreadVal - finalCalculatedLine);

                    } else if (prop.market_type === "total") {
                        baseProjectedLine = baseTelemetryTotal;
                        const lgTotEng = (typeof getLeagueEngine === "function") ? getLeagueEngine(gameLeague) : null;
                        const totProbFn = (gap) => lgTotEng ? (lgTotEng.totalWinProb ? lgTotEng.totalWinProb(gap) : lgTotEng.winProb(gap)) : calcPointGapWinProb(gap);
                        tipModelProb = Math.max(0.50, totProbFn(Math.abs(baseProjectedLine - vegasLine)));

                        const bdTotObj = (lgTotEng && gameLeague === "NCAA")
                            ? lgTotEng.safeTotal(vegasLine, baseProjectedLine, envPayload, circPayload, elevBd, hasBackupQb)
                            : calcReportCalibratedTotalSafe(vegasLine, baseProjectedLine, envPayload, circPayload, elevBd, gameLeague, hasBackupQb);
                        bdProjectedLine = bdTotObj.ballsDeepTotal;
                        totalRegime = bdTotObj.regime || "TIP_ALIGNED_SAFE";
                        bdModelProb = Math.max(0.50, totProbFn(Math.abs(bdProjectedLine - vegasLine)));

                        const bdDirSign = (bdTotObj.safeDir === "U") ? -1 : 1;
                        const totalArc = isActiveMomentumArc ? calcMomentumArc(sliderVal, 1.15) : 0.0;
                        if (mode === "balls_deep") {
                            finalCalculatedLine = bdProjectedLine;
                            activeModelProb = bdModelProb;
                        } else if (mode === "davinci") {
                            const dvTotDelta = (gameRecord.daVinciScript && gameRecord.daVinciScript.isCustom) ? gameRecord.daVinciScript.totalDelta : 0.0;
                            finalCalculatedLine = Number(Math.max(17.5, Math.min(99.5, bdProjectedLine + dvTotDelta)).toFixed(1));
                            activeModelProb = Math.max(0.50, totProbFn(Math.abs(finalCalculatedLine - vegasLine)));
                        } else {
                            finalCalculatedLine = baseProjectedLine;
                            activeModelProb = tipModelProb;
                        }

                        const isUnderActive = (mode === "tip") ? (finalCalculatedLine < vegasLine) : (bdTotObj.safeDir === "U");
                        safeFloorOdds = bdTotObj.safeOdds || -175;
                        keyAltNote = (totalRegime === "SHOOTOUT_SAFE_OVER")
                            ? "Shootout Safe Over"
                            : (totalRegime === "GRIND_SAFE_UNDER" ? "Grind Safe Under" : "Tip-Aligned Safe Alt");

                        const safeTotalVal = isActiveMomentumArc
                            ? Number((isUnderActive ? (bdTotObj.safeLine - totalArc) : (bdTotObj.safeLine + totalArc)).toFixed(1))
                            : bdTotObj.safeLine;
                        safeFloorHookNum = safeTotalVal;
                        if (isActiveMomentumArc) {
                            const safeTotalEdge = isUnderActive ? (safeTotalVal - finalCalculatedLine) : (finalCalculatedLine - safeTotalVal);
                            const safeTotalProb = Math.min(0.96, Math.max(0.05, totProbFn(safeTotalEdge)));
                            safeFloorWinPct = Number((safeTotalProb * 100).toFixed(1));
                            safeFloorEvPct = Number(calcExpectedValueAndKelly(safeTotalProb, safeFloorOdds).evPercentage.toFixed(2));
                            safeFloorLabel = `Alt ${isUnderActive ? "U" : "O"} ${safeTotalVal.toFixed(1)} (${safeFloorOdds})`;
                        } else {
                            safeFloorWinPct = bdTotObj.safeProbPct;
                            safeFloorEvPct = bdTotObj.safeEvPct;
                            safeFloorLabel = bdTotObj.safeLabel;
                        }

                        const baseAltTotal = isUnderActive ? (Math.floor(vegasLine - 3.0) + 0.5) : (Math.floor(vegasLine + 3.0) + 0.5);
                        const altTotalVal = isActiveMomentumArc
                            ? Number((isUnderActive ? (baseAltTotal - totalArc) : (baseAltTotal + totalArc)).toFixed(1))
                            : baseAltTotal;
                        ceilingHookNum = altTotalVal;
                        bdAltLineLabel = `Alt ${isUnderActive ? "U" : "O"} ${altTotalVal.toFixed(1)} (+155)`;
                        bdLongerOdds = 155;
                        const altTotalEdge = isUnderActive ? (altTotalVal - finalCalculatedLine) : (finalCalculatedLine - altTotalVal);
                        bdReachProb = totProbFn(altTotalEdge);

                    } else if (prop.market_type === "moneyline") {
                        const isHomeMl = !isAwayPlayer;
                        baseProjectedLine = isHomeMl ? m9Base.fairHomeSpread : Number((-m9Base.fairHomeSpread).toFixed(2));
                        bdProjectedLine = isHomeMl ? m9Bd.fairHomeSpread : Number((-m9Bd.fairHomeSpread).toFixed(2));
                        const dvMlDelta = (mode === "davinci" && gameRecord.daVinciScript && gameRecord.daVinciScript.isCustom)
                            ? (isHomeMl ? gameRecord.daVinciScript.spreadDelta : -gameRecord.daVinciScript.spreadDelta)
                            : 0.0;
                        finalCalculatedLine = (mode === "balls_deep")
                            ? bdProjectedLine
                            : ((mode === "davinci")
                                ? Number((bdProjectedLine + dvMlDelta).toFixed(2))
                                : baseProjectedLine);

                        const lgMlEng = (typeof getLeagueEngine === "function") ? getLeagueEngine(gameLeague) : null;
                        const mlProbFn = (gap) => (lgMlEng && gameLeague === "NCAA") ? lgMlEng.winProb(gap) : calcPointGapWinProb(gap);
                        tipModelProb = mlProbFn(0.0 - baseProjectedLine);
                        bdModelProb = mlProbFn(0.0 - bdProjectedLine);
                        activeModelProb = (mode === "balls_deep") ? bdModelProb : ((mode === "davinci") ? mlProbFn(0.0 - finalCalculatedLine) : tipModelProb);

                        const mlPx = Number(prop.base_odds_over || -110);
                        const mlPxStr = `${mlPx > 0 ? "+" : ""}${mlPx}`;
                        safeFloorHookNum = 0.0;
                        safeFloorOdds = mlPx;
                        safeFloorWinPct = Number((activeModelProb * 100.0).toFixed(1));
                        safeFloorEvPct = Number(calcExpectedValueAndKelly(activeModelProb, mlPx).evPercentage.toFixed(2));
                        keyAltNote = (mlPx > 0) ? "Underdog ML Ambush" : "Straight-Up Favorite ML";
                        safeFloorLabel = `ML ${mlPxStr}`;
                        bdAltLineLabel = `${isHomeMl ? cleanHome : cleanAway} -3.5 (+145)`;
                        bdLongerOdds = 145;
                        bdReachProb = mlProbFn(-3.5 - finalCalculatedLine);

                    } else {
                        const gatedMu = gatekeeper.adjustedMu > 0 ? gatekeeper.adjustedMu : (prop.projected_mean_mu || vegasLine || 50);
                        baseProjectedLine = Number(gatedMu.toFixed(1));
                        const varianceSigma2 = prop.projected_variance_sigma2 || 225;
                        tipModelProb = calcGammaSurvivalProb(baseProjectedLine, varianceSigma2, vegasLine || 45.5).trueOverProb;

                        const m13PropMult = isUnderdogPlayer ? (m13Details.propMeanMultDog || 1.0) : (m13Details.propMeanMultFav || 1.0);
                        bdProjectedLine = Number((baseProjectedLine * m13PropMult).toFixed(1));
                        bdModelProb = Math.max(0.01, Math.min(0.99, calcGammaSurvivalProb(bdProjectedLine, varianceSigma2, vegasLine || 45.5).trueOverProb));

                        const propArcPct = isActiveMomentumArc ? calcMomentumArc(sliderVal, 0.085) : 0.0;
                        if (mode === "tip") {
                            finalCalculatedLine = baseProjectedLine;
                            activeModelProb = tipModelProb;
                        } else if (mode === "balls_deep") {
                            finalCalculatedLine = bdProjectedLine;
                            activeModelProb = bdModelProb;
                        } else {
                            finalCalculatedLine = Math.max(1, Number((bdProjectedLine * (1.0 + propArcPct)).toFixed(1)));
                            activeModelProb = calcGammaSurvivalProb(finalCalculatedLine, varianceSigma2, vegasLine || 45.5).trueOverProb;
                        }

                        const baseFloorMilestone = Math.max(5, Math.round((baseProjectedLine * 0.70) / 5) * 5);
                        const safeFloorMilestone = isActiveMomentumArc ? Math.max(1, Number((finalCalculatedLine * 0.70).toFixed(1))) : baseFloorMilestone;
                        safeFloorHookNum = safeFloorMilestone;
                        safeFloorOdds = -190;
                        safeFloorWinPct = Number((Math.min(0.97, Math.max(0.05, calcGammaSurvivalProb(finalCalculatedLine, varianceSigma2, safeFloorMilestone).trueOverProb)) * 100).toFixed(1));
                        safeFloorLabel = `${safeFloorMilestone}+ Safe Floor (-190)`;

                        const baseCeilMilestone = Math.max(10, Math.round((baseProjectedLine * 1.25) / 5) * 5);
                        const ceilingMilestone = isActiveMomentumArc ? Math.max(5, Number((finalCalculatedLine * 1.25).toFixed(1))) : baseCeilMilestone;
                        ceilingHookNum = ceilingMilestone;
                        bdAltLineLabel = `${ceilingMilestone}+ Escalator (+160)`;
                        bdLongerOdds = 160;
                        bdReachProb = Math.max(0.05, calcGammaSurvivalProb(finalCalculatedLine, varianceSigma2, ceilingMilestone).trueOverProb);
                    }

                    const pickTeamCode = (prop.market_type === "spread")
                        ? (isHomeSpread ? cleanHome : cleanAway)
                        : (prop.market_type === "moneyline" ? (isAwayPlayer ? cleanAway : cleanHome) : `${cleanAway}/${cleanHome}`);
                    let shortTitle = cleanLabelCodes(prop.player);
                    let tipDisplayLabel = cleanLabelCodes(prop.player);
                    let activeDisplayLabel = cleanLabelCodes(prop.player);
                    let lineDisplay = fmtSigned(vegasLine);
                    const mlOddsVal = Number(prop.base_odds_over || -110);
                    const isUnderdogMl = Boolean(prop.market_type === "moneyline" && (prop.is_underdog || mlOddsVal > 0));
                    const mlCredFloor = isUnderdogMl ? ML_DOG_SMASH_FLOOR : 0.48;
                    const mlCredible = Boolean(prop.market_type !== "moneyline" || (activeModelProb >= mlCredFloor && mlOddsVal <= 300));
                    const isUpsetMlPick = Boolean(prop.market_type === "moneyline" && isUnderdogMl && activeModelProb > 0.50);

                    if (prop.market_type === "spread") {
                        shortTitle = `${pickTeamCode} ${fmtSigned(vegasLine)}`;
                        lineDisplay = fmtSigned(vegasLine);
                    } else if (prop.market_type === "moneyline") {
                        const mlPx = Number(prop.base_odds_over || -110);
                        const mlPxStr = `${mlPx > 0 ? "+" : ""}${mlPx}`;
                        shortTitle = `${pickTeamCode} ML (${mlPxStr})`;
                        lineDisplay = `ML ${mlPxStr}`;
                    } else if (prop.market_type === "total") {
                        const isUnderTip = baseProjectedLine < vegasLine;
                        const isUnderActive = finalCalculatedLine < vegasLine;
                        shortTitle = `${cleanAway}/${cleanHome} ${isUnderActive ? "U" : "O"} ${vegasLine}`;
                        lineDisplay = `${isUnderActive ? "U" : "O"} ${vegasLine}`;
                        tipDisplayLabel = `${cleanAway}@${cleanHome} Total (${isUnderTip ? "U" : "O"} ${vegasLine})`;
                        activeDisplayLabel = `${cleanAway}@${cleanHome} Total (${isUnderActive ? "U" : "O"} ${vegasLine})`;
                    }

                    let bdSideOdds = prop.base_odds_over || -110;
                    let activeSideOdds = prop.base_odds_over || -110;
                    if (prop.market_type === "total") {
                        const tipIsUnder = baseProjectedLine < vegasLine;
                        if ((bdProjectedLine < vegasLine) !== tipIsUnder && prop.base_odds_under) bdSideOdds = prop.base_odds_under;
                        if ((finalCalculatedLine < vegasLine) !== tipIsUnder && prop.base_odds_under) activeSideOdds = prop.base_odds_under;
                    }

                    const m2Tip = calcExpectedValueAndKelly(tipModelProb, prop.base_odds_over || -110);
                    const m2Bd = calcExpectedValueAndKelly(bdModelProb, bdSideOdds);
                    const m2BdAlt = calcExpectedValueAndKelly(bdReachProb, bdLongerOdds);
                    const m2Active = calcExpectedValueAndKelly(activeModelProb, activeSideOdds);

                    const tipEvPct = Number(m2Tip.evPercentage.toFixed(2));
                    const activeEvPct = Number(m2Active.evPercentage.toFixed(2));
                    const rawTipTier = getTierFromEv(tipEvPct);
                    const rawActiveTier = getTierFromEv(activeEvPct);
                    const tipCredible = (prop.market_type !== "moneyline") || (tipModelProb >= mlCredFloor && mlOddsVal <= 300);
                    const isDivQuarantine = Boolean(
                        prop.divergence_quarantined ||
                        prop.tier_badge === "DIVERGENCE" ||
                        (prop.market_type === "spread" && gameRecord.top25SpreadQuarantined)
                    );
                    let tipBadge = gatekeeper.blocked ? "PASS" : ((rawTipT
