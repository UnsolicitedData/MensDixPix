/**
 * DIXPIX QUANTITATIVE ENGINE — MASTER UI & RESEARCH CONTROLLER (v275.7 — NEON AUDIT: EXACT LEAGUE UNIT RANKS + 100%-SUM RB/WR USAGE + 0.0-SLIDER FINAL AUDIT + DAVINCI UNIT RANKS [TRENCH / LB-RB / WR-SEC] + EXPLICIT RB CARRY & WR TARGET USAGE + ZERO-CLIP PLAYER CARDS + DAVINCI DAMPENED STACK + RB/WR COMMITTEE SHARES + 60FPS CORRELATED STATS STRIP + LIVE/FINAL SNAP-TO-ACTUAL STUDIO + ZERO-EMOJI & WIN98 MATTE AESTHETIC HYGIENE + ISOLATED SIDE-BY-SIDE DAVINCI GAME-SCRIPT & PROP STUDIO (NFL/NCAAF/CBB) + ZERO-JUMP LIVE-PLAY SCROLL PRESERVATION + FORENSIC UNIT CARD & TEAM SNAPSHOT HIERARCHY POLISH + HOVER EXPLAINERS + EVERY-GAME BALLS-DEEP ROSTER PILL + AUTO-OPEN INSPECTOR RECEIPT + 10-MAN CBB ROTATION + BALLS-DEEP-ONLY ROTOWIRE BREAKING WIRE (NFL/NCAAF/CBB) + ZERO-LEAK TIP PAYWALL + FROZEN ACROSS-THE-BOARD FORENSIC LINEUP RECEIPTS (NFL/NCAAF/CBB) + BALLS-DEEP-LOCKED INSPECTOR & LEDGER RECEIPT LINEUPS + BALLS-DEEP-LOCKED FORENSIC LINEUP & ROSTER RECEIPT POPUP + FULL OFFENSE/DEFENSE/TRENCH UNIT BREAKDOWN + LIVE ESPN OFF/DEF/OL/ST DEPTH+BOXSCORE + M7 RAIN/DRAG SCORE + M8 CSI BAR SCALE + NCAA v1.3.1 FIB-PI/Z7 PARITY + ZERO-DOUBLE-COUNT AUTH PROJ LOCK + TRI-ENGINE BREAD-AND-BUTTER SMASH + UNIFIED TIP/BD PROJECTION + WHY LOCKED IN BALLS DEEP + TOL@GASO BADGE-SIDE LOCK + CBB OFF-DAY BANNER + ZERO-WEIGHT WHY THE PICK RECEIPTS (NFL/NCAAF/CBB) + T-3M BROWSER CARD LOCK FREEZE ACROSS NFL/NCAAF/CBB + MONOTONIC LIVE SCORE CACHE + STAGGERED ALL-BOARD 15S SUMMARY SYNC ACROSS NFL/NCAAF/CBB + STACKED PBP CLOCK SUBSCRIPT + NEUTRAL-SITE ALTITUDE ATTRIBUTION + LIVE PICKS BOARD CARRY-FORWARD + 15S ADAPTIVE LIVE PBP + LIVE IN-GAME ODDS SUBSCRIPTS + SURGICAL BATCH: TIER-FIRST SWEET-SPOT MENAGE CURATION + NET ROI EXEC LIFT + GRENADES DENOMINATOR + CURRENT-ENGINE ERA FILTER + CBB CLV FALLBACK + FAGQUESTIONS BADGES & MONIKERS SUB-TAB + PICKS CLICK-ON-BADGE POPUP WITH 'WHAT ARE BADGES?' LINK + CROSS-SPORT [APEX STACK] 5-10L CONVERGENCE + GOLD MINE IDENTIFIERS + EXACT n/EB% TOOLTIP DISCLOSURES + — CLASSIC 1-COL PICK BOARD + TRULY STICKY RIGHT INSPECTOR + DIAMOND/SNIPESHOT/GUARD QUALIFICATION CALLOUT + BAKED-IN OPTOUT MATH & PRE->POST ANNOTATION + GUARDRAIL VETO ENFORCEMENT & RED WARNING STYLING + WRAPPED INSPECTOR TXN/KICKER/PORTAL BANNERS + SELF-SWAP FILTER + NCAA v1.1 LCD BADGES + v253.2/v1.0 PROJ SYNC + BALLS DEEP UNFREEZE + LEAN TIER + NFL v253.2 ALL-POS 3-PATH FIB5 + NCAA v1.0 ISOLATED C4/C8 TIGHT BADGES + COMBINATORIC ANCHOR RR/PATENT/YANKEE/L15/L31/HEINZ UI + ZERO-EMOJI WIN97 SKIN LOCK + k_ML=0.140/0.105 + ALL 5 MOBILE/POPUP/WHOLE-CARD/NO-FLICKER/SCROLL-LOCK FIXES + PEER-LEVEL NFL/NCAAF/CBB TOP BAR + LEDGER LEAGUE SWITCHER & SPLIT W14+ BANNER + LIVE ROSTER TXN & DEPTH-CHART UI + UNIFIED 6-PACK ACROSS FOOTBALL & MEN'S CBB + FOOTBALL KICKER P3 FIB & SPECIAL TEAMS EPA UI + TIGHTENED CBB BLOCK 3 + FILTERABLE X5/ALL-BADGES + RAW DOG SPLIT + 60S VISIBILITY-AWARE POLLING + DYNAMIC STATUS BAR | STRICT DIVERGENCE QUARANTINE + FILTERABLE DIVERGENCES VAULT CARD #8 + THURSDAY WEEKLY 6-PACK LOCK + LATE WEATHER SHIFT BADGE + NWS/OPEN-METEO & VENUE VERIFY UI + LIVE SCORES + MEN'S CBB PARENTHETICAL NAME ALIASES + DUPLICATE CARD DEDUP + ML BLIND-SPOT & UNRATED TEAM QUARANTINE)
 * Synced 1:1 with math_engine.js (v337.1), v250_core_engine.py (v250.2) & scraper.py (v250.2)
 *  - Pure OG M1–M9 Firewall in Just the Tip | Full M11–M13 Physics, 2-Key-Rung Alts, Always-On Wong Teasers & Regime Safe Totals in Balls Deep / DaVinci
 *  - PickFinder-Style Scannable Picks Feed + Split Research Inspector (Weather & Ballistic Physics Moat)
 *  - Flagship 6-Pack (Ménage à Trois) & Porky's Safe Floor Fades + Weather Lab + 13 Modules (Home-Team Frame) + FAGquestions + 6 Ledger Vaults + Slide-Over Bet Slip
 */

const AppState = {
    activeSport: "football",          // "football" (NFL/NCAA untouched) | "ncaab" (Isolated Men's CBB)
    rawPayload: null,
    lastDataHash: "",
    activeView: "picks",              // "picks" | "fivepack" | "weather" | "ledger" | "modules" | "faq"
    activeMode: "tip",                // "tip" | "balls_deep" | "davinci"
    intensitySlider: 0.0,             // Legacy compatibility (0.0 default)
    daVinciScripts: {},               // { [gameId]: { anchor: "dixpix"|"vegas", spreadDelta: 0.0, totalDelta: 0.0 } }
    daVinciSlipProps: {},             // ISOLATED DaVinci simulated prop legs ONLY (never mixed with Tip/Balls Deep)
    _lastRenderedInspectorKey: null,
    filters: { nfl: true, ncaa: false },
    leagueFilter: "NFL",              // "NFL" | "NCAA" | "ALL" (Default: NFL)
    ncaaTop25Only: false,             // Default false = All FBS, Army-Navy & Bowls visible on Main Picks & Ledger; 1-click toggle to Top-25 Only
    marketFilter: "ALL",              // "ALL" | "spread" | "total" | "moneyline"
    smashOnly: false,
    weatherOnly: false,
    searchQuery: "",
    sortOrder: "kickoff",             // Default chronological kickoff order (Upgrade #2)
    selectedPropKey: null,
    ledgerWeekFilter: "CURRENT",      // Default Active Week; W13+ Overall Strip always visible; Legacy Beta W10-W12 on demand
    ledgerStageTab: "ALL",            // "ALL" | "REGULAR" | "BOWLS_CFP" | "PLAYOFFS"
    ledgerOutcomeFilter: "ALL",       // "ALL" | "HIT" | "BLUE_BALLS" | "MISS"
    ledgerMarketFilter: "ALL",        // "ALL" | "SPREAD" | "TOTAL" | "ML"
    ledgerSearchQuery: "",
    ledgerDivMarketFilter: "ALL",     // "ALL" | "SPREAD" | "TOTAL"
    ledgerDivLeagueFilter: "ALL",     // "ALL" | "NFL" | "NCAA"
    ledgerDivTagFilter: "ALL",        // "ALL" | "WEATHER" | "SPREAD_CAP" | "TOTAL_CAP"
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
    faqSubTab: "questions",           // "questions" | "badges"
    faqBadgeFilter: "ALL",            // "ALL" | "NFL" | "NCAA" | "NCAAB" | "CORE"
    faqBadgeSearch: "",
    faqHighlightBadgeId: null,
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
const ML_DOG_SMASH_FLOOR = 0.587;     // 58.7% minimum win prob for NFL & NCAA underdog ML SMASH badge ONLY (every >50% dog in both leagues is a Raw Dog)
const TOP25_SPREAD_DIVERGENCE_CAP = 6.0; // Quarantine Top-25 NCAA spreads >6.0 pts off Vegas from SMASH/6-Pack/Porky's/Ceilings
const PROD_ENGINE_MIN_WEEK = 14;      // Production v250 engine starts Week 14 (W10-W13 tucked in Legacy Beta)
const BLOWOUT_SMASH_CAP = 21.5;       // Exclude >21.5-pt blowouts from Flagship 6-Pack & Porky's

function compareModelSideFirst(a, b) {
    const aFav = (Number(a.tipModelPct || 0) >= 50.0) ? 1 : 0;
    const bFav = (Number(b.tipModelPct || 0) >= 50.0) ? 1 : 0;
    if (bFav !== aFav) return bFav - aFav;
    const pDiff = Number(b.tipModelPct || 0) - Number(a.tipModelPct || 0);
    if (Math.abs(pDiff) > 0.001) return pDiff;
    return Number(b.tipEvPct || 0) - Number(a.tipEvPct || 0);
}

// Flat-1u ROI profit helper (Blue Balls settles as a real -1.0u loss; Push settles at 0.0u)
function calcFlatUnitProfit(outcome, americanOdds = -110) {
    if (outcome === "PUSH") return 0.0;
    if (outcome === "MISS" || outcome === "BLUE_BALLS") return -1.0;
    if (outcome !== "HIT") return 0.0;
    const o = Number(americanOdds || -110);
    if (!isFinite(o) || o === 0) return 100.0 / 110.0;
    return o > 0 ? (o / 100.0) : (100.0 / Math.abs(o));
}

function parseAltOddsFromLabel(labelStr, fallbackOdds = -185) {
    const m = String(labelStr || "").match(/\(([+-]\d{3,4})\)/);
    if (m) {
        const n = parseInt(m[1], 10);
        if (isFinite(n) && Math.abs(n) >= 100) return n;
    }
    return fallbackOdds;
}

// Football Tier-First + Sweet-Spot + Capped-EV Flagship 6-Pack Comparator (kills Menage EV% inversion)
function getFootballFlagshipRankTuple(p) {
    if (!p) return [0, -1, 0, 0, -100, -99];
    const tRank = p.isApexStack ? 4 : (p.isGoldMine ? 3 : (p.isDiamond ? 2 : (p.tipBadge === "SMASH" ? 1 : 0)));
    const mk = p.marketType || "spread";
    const lg = String(p.league || "NFL").toUpperCase();
    const gapPts = Math.abs(Number(p.baseLine || 0) - Number(p.tipProjectedMean !== undefined ? p.tipProjectedMean : (p.projectedMean || 0)));
    const inSweet = (mk === "total")
        ? ((gapPts >= 2.0 && gapPts <= 5.5) ? 1 : 0)
        : (lg === "NFL"
            ? ((gapPts >= 1.5 && gapPts <= 4.5) ? 1 : 0)
            : ((gapPts >= 2.5 && gapPts <= 5.5) ? 1 : 0));
    const totPref = (mk === "total") ? 1 : 0;
    const outlierPen = (tRank >= 2 || gapPts <= 5.5) ? 0 : -1;
    const cappedEv = Math.min(22.0, Number(p.tipEvPct || -100));
    return [tRank, outlierPen, inSweet, totPref, Number(cappedEv.toFixed(2)), -Number(Math.abs(gapPts - 3.5).toFixed(2))];
}

function compareFootballFlagship(a, b) {
    const ta = getFootballFlagshipRankTuple(a);
    const tb = getFootballFlagshipRankTuple(b);
    for (let i = 0; i < ta.length; i++) {
        if (tb[i] !== ta[i]) return tb[i] - ta[i];
    }
    return Number(b.tipEvPct || 0) - Number(a.tipEvPct || 0);
}

// Men's CBB Tier-First + Sweet-Spot + Capped-EV Flagship 6-Pack Comparator
function getHoopsFlagshipRankTuple(p) {
    if (!p) return [0, 0, 0, -1, 0, -100, -99];
    const ax = p.isApexStack ? 1 : 0;
    const gm = p.isGoldMine ? 1 : 0;
    const tierBkt = Math.floor(Number(p.convPriority || 0) / 50) * 50;
    const mk = p.marketType || "spread";
    const gapPts = Math.abs(Number(p.baseLine || 0) - Number(p.tipProjectedMean !== undefined ? p.tipProjectedMean : (p.projectedMean || 0)));
    const inSweet = (mk === "total")
        ? ((gapPts >= 2.5 && gapPts <= 5.5) ? 1 : 0)
        : ((gapPts >= 1.5 && gapPts <= 4.5) ? 1 : 0);
    const outlierPen = (ax || gm || gapPts <= (mk === "total" ? 6.5 : 5.5)) ? 0 : -1;
    const cappedEv = Math.min(22.0, Number(p.tipEvPct || -100));
    const centerGap = (mk === "total") ? 3.5 : 3.0;
    return [ax, gm, tierBkt, outlierPen, inSweet, Number(cappedEv.toFixed(2)), -Number(Math.abs(gapPts - centerGap).toFixed(2))];
}

function compareHoopsFlagship(a, b) {
    const ta = getHoopsFlagshipRankTuple(a);
    const tb = getHoopsFlagshipRankTuple(b);
    for (let i = 0; i < ta.length; i++) {
        if (tb[i] !== ta[i]) return tb[i] - ta[i];
    }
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

function stripUiEmojis(s) {
    return String(s || "").replace(/[\u{1F000}-\u{1FAFF}\u2300-\u23FF\u2600-\u26FF\u2700-\u2712\u2714\u2716-\u27BF\u2B00-\u2BFF\uFE0F\u200D]/gu, "").replace(/\s{2,}/g, " ").trim();
}

function formatAnchorVehiclesFull(vehicles) {
    const arr = (Array.isArray(vehicles) && vehicles.length > 0)
        ? vehicles
        : ["RR", "PATENT", "YANKEE", "LUCKY_15", "LUCKY_31", "HEINZ"];
    const mapLbl = {
        RR: "Round Robin",
        PATENT: "Patent",
        YANKEE: "Yankee",
        LUCKY_15: "Lucky 15",
        LUCKY_31: "Lucky 31",
        HEINZ: "Heinz"
    };
    return arr.map(v => mapLbl[String(v || "").toUpperCase()] || String(v)).join(" / ");
}

function renderAnchorBadgeHTML(isAnchor, vehicles, compact = false) {
    if (!isAnchor) return "";
    const fullList = formatAnchorVehiclesFull(vehicles);
    const lbl = compact ? "ANCHOR · RR/PAT/L31/HNZ" : "ANCHOR · RR/PATENT/L31/HEINZ";
    return `<span class="badge b-cyan" title="Combinatoric Parlay Anchor: ${fullList}">${lbl}</span>`;
}

const GOLD_MINE_PROFILES = {
    GOLD_MINE_ROAD_DOG: {
        shortLabel: "[GOLD MINE] ROAD DOG (86.2% HO)",
        hit5yrPct: 86.2,
        record5yr: "25-4 (2023-26 HO) | 63-31 (15-26 Snap Era)",
        ebPct: 59.47,
        n5yr: 29,
        nFull: 94,
        roiFullPct: 27.95,
        rule: "NFL Road Underdog + |v253 C4 Edge| >= 1.25 (straight -110, zero alt lines).",
        sampleNote: "2023-26 Holdout: 25-4 (86.2%); 12-Yr Snap Era: 63-31 (67.0%, EB 59.5%, P(>BE)=97.7%, 9/12 prof yrs)."
    },
    GOLD_MINE_PLAYOFF_RAW_DOG: {
        shortLabel: "[GOLD MINE] PLAYOFF RAW DOG (88.9% HO)",
        hit5yrPct: 88.9,
        record5yr: "8-1 (2023-26 Dual) | 8-2 (2022-26 All R4)",
        ebPct: 55.80,
        n5yr: 9,
        nFull: 43,
        roiFullPct: 33.50,
        rule: "NFL R4 Playoffs (Wks 19-22) + Vegas Underdog ML + B0 & C4 Dual-Core Win% > 50.0% (k_ML=0.140).",
        sampleNote: "Small sample (~2/yr): 8-1 Dual HO (88.9%), 8-2 All R4 22-26 (80.0%), 25-Yr 55.8% SU (+33.5% ROI, 5/5 eras)."
    },
    GOLD_MINE_CONF_CHAMP: {
        shortLabel: "[GOLD MINE] CONF CHAMP SMASH (80.0%)",
        hit5yrPct: 80.0,
        record5yr: "8-2-1BB (All CC SMASH) | 4-0 (CC Favs)",
        ebPct: 54.89,
        n5yr: 10,
        nFull: 10,
        roiFullPct: 52.73,
        rule: "NCAA FBS Conference Championship (neutral-site converged Ridge) + |Fair Spread - Vegas| >= 3.50 (straight -110).",
        sampleNote: "Ultra-rare (n=10): 80.0% straight (+52.7% ROI), EB-shrunk 54.9% -- size strictly via Quarter-Kelly."
    },
    GOLD_MINE_MARCH_DOME_UNDER: {
        shortLabel: "[GOLD MINE] MARCH DOME UNDER (80.0%)",
        hit5yrPct: 80.0,
        record5yr: "8-2-0BB (2022-26 March Madness)",
        ebPct: 54.89,
        n5yr: 10,
        nFull: 10,
        roiFullPct: 52.73,
        rule: "March Madness + NFL Dome Sightline + Mature (>=10 GP) + T1 Fair Total <= Vegas - 2.5 (straight -110).",
        sampleNote: "5-Yr March Madness NFL Domes (n=10): 8-2-0BB (80.0% straight, +52.7% ROI; 9-1 Safe Alt), EB 54.9%."
    },
    GOLD_MINE_MARCH_R1_R2_P1: {
        shortLabel: "[GOLD MINE] MARCH R1-R2 P1 ELITE (80.0%)",
        hit5yrPct: 80.0,
        record5yr: "16-3-1BB (2023-26 R1-R2; 7-0 in 2025)",
        ebPct: 56.98,
        n5yr: 20,
        nFull: 20,
        roiFullPct: 52.73,
        rule: "March Madness Opening Round / R64 / R32 + P1 Elite (TIER_A_X7 or TIER_B_X10, straight -110).",
        sampleNote: "Early-round March Madness (n=20): 16-3-1BB (80.0% straight), EB 57.0% -- strictly off in Conf Tourneys."
    }
};

function resolveGoldMineMeta(tierKey, rawMeta) {
    const base = GOLD_MINE_PROFILES[tierKey] || null;
    if (!base && !rawMeta) return null;
    const m = rawMeta || {};
    return {
        shortLabel: (base && base.shortLabel) || "[GOLD MINE]",
        hit5yrPct: Number(m.hit_5yr_pct !== undefined ? m.hit_5yr_pct : (base ? base.hit5yrPct : 80.0)),
        record5yr: String(m.record_5yr || (base ? base.record5yr : "")),
        ebPct: Number(m.eb_pct !== undefined ? m.eb_pct : (base ? base.ebPct : 55.0)),
        n5yr: Number(m.n_5yr !== undefined ? m.n_5yr : (base ? base.n5yr : 10)),
        nFull: Number(m.n_full !== undefined ? m.n_full : (base ? base.nFull : (m.n_5yr || 10))),
        roiFullPct: Number(m.roi_full_pct !== undefined ? m.roi_full_pct : (base ? base.roiFullPct : 0.0)),
        rule: String(m.rule || (base ? base.rule : "")),
        sampleNote: String(m.sample_note || (base ? base.sampleNote : ""))
    };
}

function buildGoldMineTipHTML(tierKey, label, rawMeta) {
    return `
        <div class="dp-pop-head"><span style="color:var(--gold);">[GOLD MINE]</span><span>83.3% Overall</span></div>
        <div class="dp-pop-why"><strong>Gold Mine — Verified High-Hit Pocket</strong><br>Ultra-selective situational tier reserved for rare, historically dominant spots graded strictly on standard straight lines.</div>
        <div class="dp-pop-rows">
            ${_popRow("Overall Hit Rate", "83.3% Straight", "var(--emerald)")}
        </div>
    `;
}

function renderGoldMineBadgeHTML(p, compact = false) {
    if (!p || !p.isGoldMine) return "";
    const tierKey = p.goldMineTier || p.convTier || "";
    const lbl = "[GOLD MINE]";
    const tipKey = registerTipHTML(`gm_${p.propKey || tierKey}_${compact ? "c" : "f"}`, buildGoldMineTipHTML(tierKey, lbl, p.goldMineMeta));
    return `<span class="badge b-gold-mine has-tip" data-tip-key="${tipKey}" data-tip-tap="1">${lbl}</span>`;
}

const APEX_STACK_PROFILES = {
    APEX_NFL_10L_ROAD_DOG: {
        shortLabel: "[APEX STACK 10L] DIV ROAD DOG (93.8%)",
        layers: 10, hitPct: 93.8, nFull: 16, ebPct: 58.09, roiFullPct: 79.0, altPct: 93.8,
        recordStr: "15-1 (2002-26 | 5/5 Eras | 12/13 Yrs | 93.8% ML SU)",
        rule: "NFL 10-Layer Max Apex: Divisional + Road + Dog + Short <=6.5 + Wk>=10 + Net EPA >+2.0 + Rush >+1.0 + TE >+0.5 + Pass-Pro >+0.3 + Underrated Margin >+2.0.",
        sampleNote: "25-Yr Zero-Leakage Scan (n=16, p=0.0005, 5/5 eras): 15-1 ATS & 15-1 SU ML as +1..+4 Road Dog; EB 58.1%."
    },
    APEX_NFL_8L_DIV_ROAD_DOG: {
        shortLabel: "[APEX STACK 8L] DIV ROAD DOG (79.5%)",
        layers: 8, hitPct: 79.5, nFull: 39, ebPct: 59.99, roiFullPct: 51.7, altPct: 84.6,
        recordStr: "31-8 (2002-26 | 5/5 Eras | 15/18 Yrs | 84.6% +6 Alt)",
        rule: "NFL 8-Layer Div Road Dog: Divisional + Road + Dog + Short <=6.5 + Low Tot <=43.5 + Wk>=10 + Net EPA >+2.0 + Fade Opp 3g Havoc >=+3.0.",
        sampleNote: "25-Yr Zero-Leakage Scan (n=39, p=0.0004, 5/5 eras): 31-8 (79.5% ATS / 84.6% +6 Alt); EB 60.0%."
    },
    APEX_NFL_7L_ROAD_TRENCH: {
        shortLabel: "[APEX STACK 7L] ROAD TRENCH (78.7%)",
        layers: 7, hitPct: 78.7, nFull: 47, ebPct: 60.80, roiFullPct: 50.3, altPct: 83.0,
        recordStr: "37-10 (2002-26 | 5/5 Eras | 18/21 Yrs | 83.0% +6 Alt)",
        rule: "NFL 7-Layer Road Trench Fade: Divisional + Road + Wk>=10 + Net EPA >+2.0 + Rush >+1.0 + Fade Opp 3g TO >=2.0 + Fade Opp 3g Havoc >=+3.0.",
        sampleNote: "25-Yr Zero-Leakage Scan (n=47, p=0.0002, 5/5 eras): 37-10 (78.7% ATS / 72.3% SU ML); EB 60.8%."
    },
    APEX_NFL_6L_GRIND_UNDER: {
        shortLabel: "[APEX STACK 6L] GRIND UNDER (79.4%)",
        layers: 6, hitPct: 79.4, nFull: 34, ebPct: 59.24, roiFullPct: 51.6, altPct: 82.4,
        recordStr: "27-7 (2002-26 | 5/5 Eras | 12/15 Yrs | 82.4% Safe+4)",
        rule: "NFL 6-Layer Outdoor Late Sack/TO Grind Under: Outdoor + Wk>=11 + Short <=6.5 + Comb Def Sacks >=5.2 + Comb 3g TO >=3.5 + Comb Pass EPA <=0.0.",
        sampleNote: "25-Yr Zero-Leakage Scan (n=34, p=0.0011, 5/5 eras): 27-7 (79.4% Straight / 82.4% Safe+4); EB 59.2%."
    },
    APEX_NFL_8L_DIV_HIGH_UNDER: {
        shortLabel: "[APEX STACK 8L] DIV HIGH UNDER (77.1%)",
        layers: 8, hitPct: 77.1, nFull: 35, ebPct: 58.80, roiFullPct: 47.3, altPct: 82.9,
        recordStr: "27-8 (2002-26 | 5/5 Eras | 13/16 Yrs | 82.9% Safe+4)",
        rule: "NFL 8-Layer Div High-Line Over-Fade Under: Divisional + Wk>=11 + Line >=46.5 + Comb Scoring >=46 + Fade Szn Over >=+1.5 + Comb Havoc >=26 + Comb 3g TO >=3.5 + Comb Rush <=-1.0.",
        sampleNote: "25-Yr Zero-Leakage Scan (n=35, p=0.0023, 5/5 eras): 27-8 (77.1% Straight / 82.9% Safe+4); EB 58.8%."
    },
    APEX_NFL_8L_DOME_REBOUND_OVER: {
        shortLabel: "[APEX STACK 8L] DOME OVER (100.0%)",
        layers: 8, hitPct: 100.0, nFull: 12, ebPct: 57.48, roiFullPct: 90.9, altPct: 100.0,
        recordStr: "12-0 (2002-26 | 5/5 Eras | 7/7 Yrs | 100.0% Safe-4)",
        rule: "NFL 8-Layer Dome Low-Var Rebound Over: Dome + Non-Div + Wk<=12 + Line <=45.5 + Short <=6.5 + Comb Scoring <=42 + Fade Szn Under <=-1.5 + Comb 3g TO <=2.0.",
        sampleNote: "25-Yr Zero-Leakage Scan (n=12, p=0.0004, 5/5 eras): 12-0 (100.0% Straight & Safe-4); EB 57.5%."
    },
    APEX_NFL_5L_CLEAN_AIR_OVER: {
        shortLabel: "[APEX STACK 5L] CLEAN AIR OVER (78.8%)",
        layers: 5, hitPct: 78.8, nFull: 33, ebPct: 58.93, roiFullPct: 50.4, altPct: 90.9,
        recordStr: "26-7 (2002-26 | 4/5+1T Eras | 13/17 Yrs | 90.9% Safe-4)",
        rule: "NFL 5-Layer Clean Air-Raid Over: Line <=45.5 + Short <=6.5 + Comb Pass EPA >=+2.0 + Comb Def Sacks <=4.2 + Comb 3g TO <=2.0 (Dry).",
        sampleNote: "25-Yr Zero-Leakage Scan (n=33, p=0.0016): 26-7 (78.8% Straight / 90.9% Safe-4); EB 58.9%."
    },
    APEX_NCAA_CONF_CHAMP: {
        shortLabel: "[APEX STACK 4L] CONF CHAMP (80.0%)",
        layers: 4, hitPct: 80.0, nFull: 10, ebPct: 54.89, roiFullPct: 52.73, altPct: 90.0,
        recordStr: "8-2-1BB (All CC SMASH | Favs 4-0 | 90.0% +6 Alt)",
        rule: "NCAA FBS 4-Layer Converged Conf Champ: CONF_CHAMP Neutral Regime + L1 C4 Ridge >=3.50 + Non-Divergent / <=21.5 Cap.",
        sampleNote: "23-Yr Zero-Leakage Walk-Forward (n=10): 80.0% Straight (+52.7% ROI) / 90.0% +6 Alt; EB 54.9%."
    },
    APEX_NCAA_TRENCH_HOT_DOG: {
        shortLabel: "[APEX STACK 6L] TRENCH HOT DOG (71.0%)",
        layers: 6, hitPct: 70.97, nFull: 62, ebPct: 64.48, roiFullPct: 35.48, altPct: 79.2,
        recordStr: "Post-NIL 71.0% | Full 70.4% Short Hot Dog | 79.2% +6 Alt",
        rule: "NCAA FBS 6-Layer Dual-Core Short Trench Hot Dog: Dog <=+7.0 + Dual-Core Agree (C4 >=4.0 & C8 >=1.5) + Def Stuff >+0.02 + Off Line Yds >+0.25 + Streak >=+2.",
        sampleNote: "Pre- & Post-NIL Invariant (n=62): 70.4%-71.0% Straight / 79.2% +6 Alt; EB 64.5%."
    },
    APEX_CBB_MARCH_R1_R2_P1: {
        shortLabel: "[APEX STACK 8L] MARCH R1-R2 P1 (80.0%)",
        layers: 8, hitPct: 80.0, nFull: 20, ebPct: 56.98, roiFullPct: 52.73, altPct: 86.7,
        recordStr: "16-3-1BB (2023-26 March R1-R2 | 7-0 in 2025 | 86.7% Alt)",
        rule: "Men's CBB 8-Layer Early-Round March P1 Elite: MARCH_MADNESS Opening/R64/R32 + Mature + Line Cap + C3 Ridge >=1.5 + Fade 3+W / PZ + PBP Clutch + No Rev Steam.",
        sampleNote: "5-Yr March Madness Audit (n=20): 16-3-1BB (80.0% Straight / 86.7% Alt); EB 57.0% -- off in Conf Tourneys."
    },
    APEX_CBB_MARCH_DOME_UNDER: {
        shortLabel: "[APEX STACK 6L] MARCH DOME U (80.0%)",
        layers: 6, hitPct: 80.0, nFull: 10, ebPct: 54.89, roiFullPct: 52.73, altPct: 90.0,
        recordStr: "8-2-0BB (2022-26 March NFL Domes | 90.0% Safe Alt)",
        rule: "Men's CBB 6-Layer March Dome Under: MARCH_MADNESS + NFL Dome Sightline (-2.8% eFG) + Mature (>=10 GP) + T1 65%-Slow Tempo + Under >=2.5 + No Rev Steam.",
        sampleNote: "5-Yr March Madness NFL Domes (n=10): 8-2-0BB (80.0% Straight / 90.0% Safe Alt); EB 54.9%."
    }
};

function resolveApexStackMeta(tierKey, rawMeta) {
    const base = APEX_STACK_PROFILES[tierKey] || null;
    if (!base && !rawMeta) return null;
    const m = rawMeta || {};
    return {
        shortLabel: (base && base.shortLabel) || "[APEX STACK]",
        layers: Number(m.layers !== undefined ? m.layers : (base ? base.layers : 5)),
        hitPct: Number(m.hit_25yr_pct !== undefined ? m.hit_25yr_pct : (base ? base.hitPct : 80.0)),
        recordStr: String(m.record_25yr || (base ? base.recordStr : "")),
        ebPct: Number(m.eb_pct !== undefined ? m.eb_pct : (base ? base.ebPct : 58.0)),
        nFull: Number(m.n_full !== undefined ? m.n_full : (base ? base.nFull : 10)),
        roiFullPct: Number(m.roi_full_pct !== undefined ? m.roi_full_pct : (base ? base.roiFullPct : 50.0)),
        altPct: Number(m.alt_pct !== undefined ? m.alt_pct : (base ? base.altPct : 85.0)),
        rule: String(m.rule || (base ? base.rule : "")),
        sampleNote: String(m.sample_note || (base ? base.sampleNote : ""))
    };
}

function buildApexStackTipHTML(tierKey, label, rawMeta) {
    return `
        <div class="dp-pop-head"><span style="color:var(--purple);">[APEX STACK]</span><span>78.9% Overall</span></div>
        <div class="dp-pop-why"><strong>Apex Stack — Highest-Conviction Tier</strong><br>Our rarest top-shelf designation, reserved for matchups where multiple independent DixPix signals lock into full alignment on standard straight lines.</div>
        <div class="dp-pop-rows">
            ${_popRow("Overall Hit Rate", "78.9% Straight", "var(--emerald)")}
        </div>
    `;
}

function renderApexStackBadgeHTML(p, compact = false) {
    if (!p || !p.isApexStack) return "";
    const tierKey = p.apexTier || p.convTier || "";
    const lbl = "[APEX STACK]";
    const tipKey = registerTipHTML(`ax_${p.propKey || tierKey}_${compact ? "c" : "f"}`, buildApexStackTipHTML(tierKey, lbl, p.apexMeta));
    return `<span class="badge b-apex has-tip" data-tip-key="${tipKey}" data-tip-tap="1">${lbl}</span>`;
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

function getTierColor(tierBadge, isLean = false) {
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
}

function renderGatekeeperPillsHTML(flags, action = "ALLOW") {
    if (!Array.isArray(flags) || flags.length === 0) return "";
    const isHard = (action === "PASS" || action === "PIVOT_TEAM_TOTAL_UNDER" || action === "PIVOT_SAFE_FLOOR");
    const icon = action === "PIVOT_TEAM_TOTAL_UNDER" ? "[PIVOT]" : (isHard ? "[BLOCK]" : "[WARN]");
    return flags.map(flagText => `
        <div class="guardrail-alert ${isHard ? "hard" : "warn"}">${icon} ${flagText}</div>
    `).join("");
}

function renderGameGuardrailChipsHTML(gameRecord) {
    if (!gameRecord) return "";
    const chips = [];
    const isUnlocked = (AppState.activeMode !== "tip");

    if (isUnlocked && gameRecord.elevMatrix && gameRecord.elevMatrix.hypoxicOverrideM13) {
        chips.push(`<span class="badge b-gold">M11&gt;M13 ZONE ${gameRecord.elevMatrix.zoneNumber} HYPOXIA</span>`);
    }
    if (isUnlocked && gameRecord.m13Details && gameRecord.m13Details.coachSyncBlocked) {
        chips.push(`<span class="badge b-pass">M13 COACH/QB LOCK</span>`);
    }
    if (gameRecord.thirdStringQbAlert) {
        chips.push(`<span class="badge b-cyan">3RD-STRING QB → ${gameRecord.thirdStringTeam} TT UNDER</span>`);
    }
    if (gameRecord.m8 && gameRecord.m8.charterDelayShock > 0) {
        chips.push(`<span class="badge b-purple">FAA DELAY (${gameRecord.m8.delayTotalDragPts} TOT)</span>`);
    }
    if (gameRecord.m9Base && Math.abs(gameRecord.m9Base.injurySpreadDiff || 0) >= 0.75) {
        const injPts = gameRecord.m9Base.injurySpreadDiff;
        const favTeam = injPts < 0 ? gameRecord.homeTeam : gameRecord.awayTeam;
        chips.push(`<span class="badge b-pass">INJURY WIRE (${favTeam} +${Math.abs(injPts).toFixed(1)} pts)</span>`);
    }
    const banners = [];
    const _isSelfSwap = (txt) => {
        const m = String(txt || "").match(/:\s*([A-Za-z0-9'. -]+?)\s*(?:->|→)\s*([A-Za-z0-9'. -]+?)\s*$/);
        return Boolean(m && m[1].trim().toLowerCase() === m[2].trim().toLowerCase());
    };
    const _hkD = Number((gameRecord.homeTel && gameRecord.homeTel.kicker_delta_pts) || 0);
    const _akD = Number((gameRecord.awayTel && gameRecord.awayTel.kicker_delta_pts) || 0);
    const _hkBak = Boolean(gameRecord.homeTel && gameRecord.homeTel.backup_kicker_alert);
    const _akBak = Boolean(gameRecord.awayTel && gameRecord.awayTel.backup_kicker_alert);
    const _hasKickerBanner = Boolean(_hkBak || _akBak || Math.abs(_hkD) >= 0.1 || Math.abs(_akD) >= 0.1);
    const _aTxNotes = (gameRecord.awayTel && Array.isArray(gameRecord.awayTel.txn_notes)) ? gameRecord.awayTel.txn_notes.filter(n => !_isSelfSwap(n)) : [];
    const _hTxNotes = (gameRecord.homeTel && Array.isArray(gameRecord.homeTel.txn_notes)) ? gameRecord.homeTel.txn_notes.filter(n => !_isSelfSwap(n)) : [];
    const _allTxNotes = [
        ..._aTxNotes.map(n => `${gameRecord.awayTeam}: ${n}`),
        ..._hTxNotes.map(n => `${gameRecord.homeTeam}: ${n}`)
    ];
    const _hasPortalBanners = Boolean(Array.isArray(gameRecord.portalOptouts) && gameRecord.portalOptouts.length > 0);
    const _aRw = (gameRecord.awayTel && Array.isArray(gameRecord.awayTel.rotowire_wire)) ? gameRecord.awayTel.rotowire_wire : [];
    const _hRw = (gameRecord.homeTel && Array.isArray(gameRecord.homeTel.rotowire_wire)) ? gameRecord.homeTel.rotowire_wire : [];
    const _allRwItems = [
        ..._aRw.map(r => Object.assign({ team: gameRecord.awayTeam }, r)),
        ..._hRw.map(r => Object.assign({ team: gameRecord.homeTeam }, r))
    ];

    if (!isUnlocked && (_hasKickerBanner || _allTxNotes.length > 0 || _hasPortalBanners || _allRwItems.length > 0)) {
        const _lockedTags = [];
        if (_allRwItems.length > 0) _lockedTags.push(`RotoWire (${_allRwItems.length})`);
        if (_allTxNotes.length > 0) _lockedTags.push("Roster TXN");
        if (_hasKickerBanner) _lockedTags.push(_hkBak || _akBak ? "Backup Kicker" : "Kicker Δ");
        if (_hasPortalBanners) _lockedTags.push("Portal / Opt-Outs");
        banners.push(`<div class="guardrail-alert warn" style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; cursor:pointer;" onclick="window.unlockBallsDeepMode(event)"><span><strong>FORENSIC ROSTER &amp; ROTOWIRE RECEIPT (${_lockedTags.join(" · ")}) [LOCKED]:</strong> Unlock Balls Deep for live RotoWire blurbs, lineup &amp; unit deltas.</span><span style="color:var(--gold); font-weight:800; white-space:nowrap;">Unlock &rarr;</span></div>`);
    } else {
        if (_allRwItems.length > 0) {
            const rwLine = _allRwItems.slice(0, 4).map(r => `${r.team}: [${r.status || "WIRE"}] ${r.headline}`).join(" | ");
            banners.push(`<div class="guardrail-alert warn" style="border-color:var(--cyan-bd); color:var(--cyan);"><strong>ROTOWIRE WIRE (BALLS DEEP):</strong> ${_bcpEsc(rwLine)}</div>`);
        }
        if (_hasKickerBanner) {
            const _kNotes = [];
            if (_akBak || Math.abs(_akD) >= 0.1) _kNotes.push(`${gameRecord.awayTeam}: ${(gameRecord.awayTel && gameRecord.awayTel.kicker_note) || fmtSigned(_akD, 2) + " pts"}`);
            if (_hkBak || Math.abs(_hkD) >= 0.1) _kNotes.push(`${gameRecord.homeTeam}: ${(gameRecord.homeTel && gameRecord.homeTel.kicker_note) || fmtSigned(_hkD, 2) + " pts"}`);
            const _isBak = (_hkBak || _akBak);
            banners.push(`<div class="guardrail-alert ${_isBak ? "hard" : "warn"}" style="${_isBak ? "" : "border-color:var(--cyan-bd); color:var(--cyan);"}"><strong>${_isBak ? "BACKUP KICKER" : "KICKER Δ"}:</strong> ${_kNotes.join(" | ")}</div>`);
        }
        if (_allTxNotes.length > 0) {
            banners.push(`<div class="guardrail-alert warn" style="border-color:var(--cyan-bd); color:var(--cyan);"><strong>ROSTER TXN:</strong> ${_allTxNotes.join(" | ")}</div>`);
        }
        if (_hasPortalBanners) {
            const _bov = (gameRecord.v250Model && gameRecord.v250Model.bowl_overrides) || null;
            const _isBaked = Boolean(gameRecord.optoutBakedIn || (_bov && _bov.optout_baked_in));
            const _fmtOptPlayers = (telObj) => {
                const arr = (telObj && Array.isArray(telObj.portal_optout_players)) ? telObj.portal_optout_players.filter(p => p && p.name) : [];
                return arr.length ? arr.map(p => `${p.name} (${p.pos || "OPT"})`).join(", ") : "";
            };
            const _hOptNames = _fmtOptPlayers(gameRecord.homeTel);
            const _aOptNames = _fmtOptPlayers(gameRecord.awayTel);
            gameRecord.portalOptouts.forEach(noteTxt => {
                const _raw = String(noteTxt || "");
                const _hasTag = /BAKED IN/i.test(_raw);
                const _suffix = (_isBaked && !_hasTag) ? " · BAKED INTO PROJ" : "";
                const _isHomeLine = _raw.toUpperCase().startsWith(`${String(gameRecord.homeTeam || "").toUpperCase()}:`);
                const _isAwayLine = _raw.toUpperCase().startsWith(`${String(gameRecord.awayTeam || "").toUpperCase()}:`);
                const _namedList = _isHomeLine ? _hOptNames : (_isAwayLine ? _aOptNames : "");
                const _needsList = Boolean(_namedList && !_raw.includes(_namedList.split(",")[0].split("(")[0].trim()));
                const _listHTML = _needsList ? `<div class="mono" style="font-size:10px; color:var(--text-1); margin-top:3px; line-height:1.35;">OUT/PORTAL: ${_bcpEsc(_namedList)}</div>` : "";
                banners.push(`<div class="guardrail-alert warn"><strong>PORTAL / OPT-OUT${_isBaked ? " (BAKED IN)" : ""}:</strong> ${_bcpEsc(_raw)}${_suffix}${_listHTML}</div>`);
            });
            if (_bov && _bov.pre_roster_fair_home_c4 !== undefined && _bov.post_roster_fair_home_c4 !== undefined && Math.abs(Number(_bov.optout_net_home_spread_shift || 0)) >= 0.1) {
                banners.push(`<div class="guardrail-alert warn" style="border-color:var(--cyan-bd); color:var(--cyan);"><strong>BAKED INTO LINE:</strong> Pre-OptOut ${gameRecord.homeTeam} ${fmtSigned(_bov.pre_roster_fair_home_c4, 1)} &rarr; Post-OptOut ${fmtSigned(_bov.post_roster_fair_home_c4, 1)} (Net ${fmtSigned(_bov.optout_net_home_spread_shift, 1)} pts)</div>`);
            }
        }
    }
    if (gameRecord.lateWeatherShift) {
        const lwsTxt = String(gameRecord.lateWeatherShiftNote || "Late Weather Shift since Thu Lock").replace(/"/g, "&quot;");
        chips.push(`<span class="badge b-cyan" title="${lwsTxt}">LATE WEATHER SHIFT (LIVE &amp; ACTIVE)</span>`);
    }
    if (gameRecord.venueMismatchAlert) {
        const vmTxt = String((gameRecord.venueCheck && gameRecord.venueCheck.note) || "ESPN vs theScore venue mismatch").replace(/"/g, "&quot;");
        chips.push(`<span class="badge b-pass" title="${vmTxt}">VENUE CHECK (ESPN vs theScore)</span>`);
    }
    const _vmG = gameRecord.v250Model || {};
    if (_vmG.ny6_cfp_guard) {
        chips.push(`<span class="badge b-gold">NY6/CFP GUARD (Spread &amp; ML Quarantine)</span>`);
    }
    if (_vmG.bowl_dog_guard) {
        chips.push(`<span class="badge b-pass">BOWL DOG GUARD (Portal/HC/QB1 Veto)</span>`);
    }
    if (_vmG.w17_18_rest_guard) {
        chips.push(`<span class="badge b-gold">W17-18 REST GUARD</span>`);
    }
    if (_vmG.unit_breakdown && _vmG.unit_breakdown.has_roster_cliff) {
        chips.push(`<span class="badge b-gold">ROSTER CLIFF (All-Pos 3-Path Fib5)</span>`);
    }
    if (gameRecord.divergenceAlert) {
        chips.push(`<span class="badge b-gold">MARKET DIVERGENCE (${Number(gameRecord.spreadDivergencePts || 0).toFixed(1)} pts)</span>`);
    }
    if (chips.length === 0 && banners.length === 0) return "";
    const chipRow = chips.length > 0 ? `<div class="chip-group" style="gap:5px; flex-wrap:wrap;">${chips.join("")}</div>` : "";
    return `${chipRow}${banners.join("")}`;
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
            const week1StartMs = new Date("2026-09-08T00:00:00Z").getTime();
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

// ==========================================
// LIVE PLAY-BY-PLAY + IN-GAME ODDS SUBSCRIPT ENGINE (v273.3 — READ-ONLY BROWSER OVERLAY)
// Never mutates data.json, hoops_data.json, pre-game locked lines, or Ledger receipts.
// ==========================================
const CARD_LOCK_LEAD_MS = 3 * 60 * 1000; // Freeze pre-game card lines 3 min before kickoff/tip-off

const LIVE_STREAM_CACHE = {
    SCORE_POLL_LIVE_MS: 15000,
    SCORE_POLL_IDLE_MS: 60000,
    PBP_POLL_MS: 15000,
    BOARD_SUMMARY_BATCH_SIZE: 6,
    BOARD_SUMMARY_STAGGER_MS: 180,
    BOARD_SUMMARY_MIN_AGE_MS: 14000,
    LIVE_ODDS_POLL_MS: 25000,
    lastLiveOddsSweepMs: 0,
    boardCursor: 0,
    boardSyncInFlight: false,
    liveScoreByEventId: {},
    frozenCardByKey: {},
    pbpByEventId: {},
    oddsByEventId: {},
    boxByEventId: {},
    pbpCollapsed: false,
    loopStarted: false
};

function isCardLockedWindow(commenceTimeStr, espnMatch = null, rawGame = null) {
    if (rawGame && rawGame.is_card_locked) return true;
    const m = _resolveFreshEspnMatch(espnMatch);
    if (m && (m.state === "in" || m.state === "post")) return true;
    const ms = commenceTimeStr ? Date.parse(commenceTimeStr) : NaN;
    if (!isNaN(ms) && Date.now() >= (ms - CARD_LOCK_LEAD_MS)) return true;
    return false;
}

function _applyBrowserCardFreeze(cacheKey, rawGame, espnMatch = null, ledgerFallbackGame = null) {
    if (!cacheKey || !rawGame) return rawGame;
    const lockedNow = isCardLockedWindow(rawGame.commence_time, espnMatch, rawGame);
    const cached = LIVE_STREAM_CACHE.frozenCardByKey[cacheKey];
    if (!lockedNow) {
        LIVE_STREAM_CACHE.frozenCardByKey[cacheKey] = rawGame;
        return rawGame;
    }
    if (cached) {
        return Object.assign({}, cached, { is_card_locked: true });
    }
    let chosen = rawGame;
    if (ledgerFallbackGame) {
        const startMs = rawGame.commence_time ? Date.parse(rawGame.commence_time) : NaN;
        const rawLockMs = rawGame.locked_at_utc ? Date.parse(rawGame.locked_at_utc) : NaN;
        const ledLockMs = ledgerFallbackGame.locked_at_utc ? Date.parse(ledgerFallbackGame.locked_at_utc) : NaN;
        const rawLooksPostStart = !rawGame.is_card_locked && !isNaN(startMs) && (isNaN(rawLockMs) || rawLockMs > (startMs - 2 * 60000));
        const ledLooksPreStart = !isNaN(startMs) && !isNaN(ledLockMs) && ledLockMs <= (startMs - 2 * 60000);
        if (rawLooksPostStart && ledLooksPreStart) {
            chosen = ledgerFallbackGame;
        }
    }
    const frozen = Object.assign({}, chosen, { is_card_locked: true });
    LIVE_STREAM_CACHE.frozenCardByKey[cacheKey] = frozen;
    return frozen;
}

function _parseClockRemSecLive(displayClock, shortDetail) {
    const sd = String(shortDetail || "").toLowerCase();
    if (sd.includes("end") || sd.includes("half") || sd.includes("final")) return 0;
    const raw = String(displayClock || sd).trim();
    const mmss = raw.match(/(\d{1,2}):(\d{2})/);
    if (mmss) return (parseInt(mmss[1], 10) * 60) + parseInt(mmss[2], 10);
    const secOnly = raw.match(/^(\d{1,2})(?:\.\d+)?$/);
    if (secOnly) return parseInt(secOnly[1], 10);
    return null;
}

function _liveProgressTuple(rec, isHoops) {
    const stRank = rec.state === "post" ? 2 : (rec.state === "in" ? 1 : 0);
    const sd = String(rec.shortDetail || "").toLowerCase();
    let effPeriod = Number(rec.period || 1);
    if (sd.includes("half")) effPeriod = isHoops ? 1.5 : 2.5;
    const remSec = _parseClockRemSecLive(rec.displayClock, rec.shortDetail);
    const elapsedInPeriod = (remSec !== null) ? (3600 - remSec) : 0;
    const totPts = (Number(rec.espnHomeScore || 0) + Number(rec.espnAwayScore || 0));
    const srcRank = rec.source === "summary" ? 2 : 1;
    return [stRank, effPeriod, elapsedInPeriod, totPts, srcRank];
}

function _isFreshOrEqualLiveState(nextRec, prevRec, isHoops) {
    if (!prevRec) return true;
    const a = _liveProgressTuple(nextRec, isHoops);
    const b = _liveProgressTuple(prevRec, isHoops);
    for (let i = 0; i < a.length; i++) {
        if (a[i] !== b[i]) return a[i] > b[i];
    }
    return true;
}

function _recordCanonicalLiveScore(eid, rec, isHoops) {
    if (!eid || !rec) return false;
    const key = String(eid);
    const prev = LIVE_STREAM_CACHE.liveScoreByEventId[key];
    if (!_isFreshOrEqualLiveState(rec, prev, isHoops)) return false;
    const changed = !prev
        || prev.state !== rec.state
        || prev.espnHomeScore !== rec.espnHomeScore
        || prev.espnAwayScore !== rec.espnAwayScore
        || prev.shortDetail !== rec.shortDetail;
    LIVE_STREAM_CACHE.liveScoreByEventId[key] = Object.assign({}, prev || {}, rec, { updatedAtMs: Date.now() });
    return changed;
}

function _resolveFreshEspnMatch(espnMatch) {
    if (!espnMatch || !espnMatch.eventId) return espnMatch;
    const fresh = LIVE_STREAM_CACHE.liveScoreByEventId[String(espnMatch.eventId)];
    if (!fresh) return espnMatch;
    const lgUp = String(espnMatch.league || "").toUpperCase();
    const isHoops = Boolean(espnMatch._homeVars || lgUp === "NCAAB" || lgUp === "CBB");
    const curCanon = {
        state: espnMatch.state,
        period: espnMatch.period,
        displayClock: espnMatch.displayClock,
        shortDetail: espnMatch.shortDetail,
        espnHomeScore: espnMatch.swapped ? espnMatch.awayScore : espnMatch.homeScore,
        espnAwayScore: espnMatch.swapped ? espnMatch.homeScore : espnMatch.awayScore,
        source: "scoreboard"
    };
    if (!_isFreshOrEqualLiveState(fresh, curCanon, isHoops)) return espnMatch;
    const effH = espnMatch.swapped ? fresh.espnAwayScore : fresh.espnHomeScore;
    const effA = espnMatch.swapped ? fresh.espnHomeScore : fresh.espnAwayScore;
    const pbp = LIVE_STREAM_CACHE.pbpByEventId[String(espnMatch.eventId)];
    return Object.assign({}, espnMatch, {
        state: fresh.state || espnMatch.state,
        homeScore: effH,
        awayScore: effA,
        scoreStr: `${espnMatch.awayCode} ${effA} - ${espnMatch.homeCode} ${effH}`,
        shortDetail: fresh.shortDetail || espnMatch.shortDetail,
        period: fresh.period || espnMatch.period,
        displayClock: fresh.displayClock !== undefined ? fresh.displayClock : espnMatch.displayClock,
        elapsedFrac: fresh.elapsedFrac !== undefined ? fresh.elapsedFrac : espnMatch.elapsedFrac,
        lastPlayText: (pbp && pbp.lastPlayText) || espnMatch.lastPlayText,
        downDistance: (pbp && pbp.downDistance) || espnMatch.downDistance,
        isRedZone: Boolean((pbp && pbp.isRedZone) || espnMatch.isRedZone)
    });
}

function _espnSportPathsForLeague(league) {
    const lg = String(league || "NFL").toUpperCase();
    if (lg === "NCAAB" || lg === "CBB") {
        return { sport: "basketball", league: "mens-college-basketball", isHoops: true };
    }
    if (lg === "NCAA" || lg === "NCAAF") {
        return { sport: "football", league: "college-football", isHoops: false };
    }
    return { sport: "football", league: "nfl", isHoops: false };
}

function _parseAmericanOddsLive(rawVal) {
    if (rawVal === null || rawVal === undefined || rawVal === "") return null;
    if (typeof rawVal === "string") {
        const s = rawVal.trim().toUpperCase();
        if (s === "EVEN" || s === "EV" || s === "PK") return 100;
        const n = Math.round(parseFloat(s.replace("+", "")));
        return (!isNaN(n) && Math.abs(n) >= 100 && Math.abs(n) <= 100000) ? n : null;
    }
    const n = Math.round(Number(rawVal));
    return (!isNaN(n) && Math.abs(n) >= 100 && Math.abs(n) <= 100000) ? n : null;
}

function _parseFloatLive(rawVal) {
    if (rawVal === null || rawVal === undefined || rawVal === "") return null;
    if (typeof rawVal === "string") {
        const s = rawVal.trim().toUpperCase();
        if (s === "PK" || s === "EVEN" || s === "EV") return 0.0;
        const n = parseFloat(s.replace(/^[OU]\s*/i, ""));
        return (!isNaN(n) && isFinite(n)) ? n : null;
    }
    const n = Number(rawVal);
    return (!isNaN(n) && isFinite(n)) ? n : null;
}

function _extractEspnLiveOddsFromList(oddsList, homeCode = "", awayCode = "", isHoops = false) {
    if (!Array.isArray(oddsList) || oddsList.length === 0) return null;
    const provRank = (od) => {
        const prov = (od && od.provider) || {};
        const nm = String(prov.name || prov.displayName || "").toLowerCase();
        const pid = String(prov.id || "");
        if (nm.includes("draftkings") || pid === "100") return 0;
        if (nm.includes("espn") || pid === "58") return 1;
        if (nm.includes("fanduel")) return 2;
        if (nm.includes("betmgm") || nm.includes("mgm")) return 3;
        if (nm.includes("caesars")) return 4;
        return 20;
    };

    const sorted = oddsList.filter(x => x && typeof x === "object").sort((a, b) => provRank(a) - provRank(b));
    const hc = String(homeCode || "").toUpperCase();
    const ac = String(awayCode || "").toUpperCase();
    const minTot = isHoops ? 80 : 14;
    const maxTot = isHoops ? 260 : 120;

    const readNestedLine = (blk, sideKey) => {
        const s = (blk && blk[sideKey]) || {};
        for (const k of ["live", "current", "close"]) {
            if (s[k] && typeof s[k] === "object") {
                const lv = _parseFloatLive(s[k].line !== undefined ? s[k].line : s[k].point);
                const ov = _parseAmericanOddsLive(s[k].odds !== undefined ? s[k].odds : s[k].american);
                if (lv !== null || ov !== null) return { line: lv, odds: ov };
            }
        }
        return { line: _parseFloatLive(s.line), odds: _parseAmericanOddsLive(s.odds) };
    };

    for (let i = 0; i < sorted.length; i++) {
        const od = sorted[i];
        const hBlk = od.homeTeamOdds || {};
        const aBlk = od.awayTeamOdds || {};
        const curBlk = od.current || {};
        const psBlk = od.pointSpread || {};
        const totBlk = od.total || {};
        const mlBlk = od.moneyline || {};

        // 1. Live / Current Spread (home perspective)
        let homeSpread = null;
        let homeSpreadOdds = _parseAmericanOddsLive(hBlk.spreadOdds);
        let awaySpreadOdds = _parseAmericanOddsLive(aBlk.spreadOdds);

        const psH = readNestedLine(psBlk, "home");
        const psA = readNestedLine(psBlk, "away");
        if (psH.line !== null) homeSpread = psH.line;
        else if (psA.line !== null) homeSpread = -psA.line;
        if (homeSpreadOdds === null && psH.odds !== null) homeSpreadOdds = psH.odds;
        if (awaySpreadOdds === null && psA.odds !== null) awaySpreadOdds = psA.odds;

        if (homeSpread === null && curBlk.pointSpread && curBlk.pointSpread.alternateDisplayValue) {
            homeSpread = _parseFloatLive(curBlk.pointSpread.alternateDisplayValue);
        }
        if (homeSpread === null && od.details) {
            const det = String(od.details).trim().toUpperCase();
            if (det === "EVEN" || det === "PK") {
                homeSpread = 0.0;
            } else {
                const dm = det.match(/^([A-Z0-9&.\-\s]+?)\s+([+-]?\d+(?:\.\d+)?)$/);
                if (dm) {
                    const tok = dm[1].trim();
                    const v = _parseFloatLive(dm[2]);
                    if (v !== null) {
                        if (hc && (tok === hc || cleanTeamCode(tok) === hc)) homeSpread = v;
                        else if (ac && (tok === ac || cleanTeamCode(tok) === ac)) homeSpread = -v;
                    }
                }
            }
        }
        if (homeSpread === null && od.spread !== undefined && od.spread !== null) {
            const rawSp = _parseFloatLive(od.spread);
            if (rawSp !== null) {
                if (hBlk.favorite === true) homeSpread = -Math.abs(rawSp);
                else if (aBlk.favorite === true) homeSpread = Math.abs(rawSp);
                else homeSpread = rawSp;
            }
        }

        // 2. Live / Current Total
        let total = null;
        let overOdds = _parseAmericanOddsLive(od.overOdds);
        let underOdds = _parseAmericanOddsLive(od.underOdds);
        const tO = readNestedLine(totBlk, "over");
        const tU = readNestedLine(totBlk, "under");
        if (tO.line !== null && tO.line >= minTot && tO.line <= maxTot) total = tO.line;
        else if (tU.line !== null && tU.line >= minTot && tU.line <= maxTot) total = tU.line;
        if (overOdds === null && tO.odds !== null) overOdds = tO.odds;
        if (underOdds === null && tU.odds !== null) underOdds = tU.odds;
        if (total === null && curBlk.total && curBlk.total.alternateDisplayValue) {
            const ct = _parseFloatLive(curBlk.total.alternateDisplayValue);
            if (ct !== null && ct >= minTot && ct <= maxTot) total = ct;
        }
        if (total === null && od.overUnder !== undefined && od.overUnder !== null) {
            const ou = _parseFloatLive(od.overUnder);
            if (ou !== null && ou >= minTot && ou <= maxTot) total = ou;
        }

        // 3. Live / Current Moneyline
        let homeMl = _parseAmericanOddsLive(hBlk.moneyLine);
        let awayMl = _parseAmericanOddsLive(aBlk.moneyLine);
        const mlH = readNestedLine(mlBlk, "home");
        const mlA = readNestedLine(mlBlk, "away");
        if (homeMl === null && mlH.odds !== null) homeMl = mlH.odds;
        if (awayMl === null && mlA.odds !== null) awayMl = mlA.odds;
        if (homeMl === null && curBlk.home && curBlk.home.moneyLine) homeMl = _parseAmericanOddsLive(curBlk.home.moneyLine);
        if (awayMl === null && curBlk.away && curBlk.away.moneyLine) awayMl = _parseAmericanOddsLive(curBlk.away.moneyLine);

        if (homeSpread !== null || total !== null || (homeMl !== null && awayMl !== null)) {
            return {
                homeSpread: homeSpread !== null ? Number(homeSpread.toFixed(1)) : null,
                homeSpreadOdds,
                awaySpreadOdds,
                total: total !== null ? Number(total.toFixed(1)) : null,
                overOdds,
                underOdds,
                homeMl,
                awayMl,
                providerName: String((od.provider && (od.provider.name || od.provider.displayName)) || "ESPN Live")
            };
        }
    }
    return null;
}

function getLiveOddsForEspnMatch(espnMatch) {
    if (!espnMatch || espnMatch.state !== "in" || !espnMatch.eventId) return null;
    const raw = LIVE_STREAM_CACHE.oddsByEventId[String(espnMatch.eventId)];
    if (!raw) return null;
    if (!espnMatch.swapped) return raw;
    return {
        homeSpread: raw.homeSpread !== null ? Number((-raw.homeSpread).toFixed(1)) : null,
        homeSpreadOdds: raw.awaySpreadOdds,
        awaySpreadOdds: raw.homeSpreadOdds,
        total: raw.total,
        overOdds: raw.overOdds,
        underOdds: raw.underOdds,
        homeMl: raw.awayMl,
        awayMl: raw.homeMl,
        providerName: raw.providerName
    };
}

function renderLiveOddsSubscriptHTML(p, espnMatch, isInspector = false) {
    if (!p || !espnMatch || espnMatch.state !== "in") return "";
    const lo = getLiveOddsForEspnMatch(espnMatch);
    if (!lo) return "";
    const g = p.gameRecord || {};
    let txt = "";
    if (p.marketType === "spread" && lo.homeSpread !== null) {
        const isH = Boolean(p.isHomeSpread);
        const sideSp = isH ? lo.homeSpread : Number((-lo.homeSpread).toFixed(1));
        const sidePx = isH ? lo.homeSpreadOdds : lo.awaySpreadOdds;
        const pxStr = sidePx !== null ? ` (${sidePx > 0 ? "+" : ""}${sidePx})` : "";
        txt = `LIVE ${fmtSigned(sideSp, 1)}${pxStr}`;
    } else if (p.marketType === "total" && lo.total !== null) {
        const isU = Number(p.projectedMean !== undefined ? p.projectedMean : p.baseLine) < Number(p.baseLine || 0);
        const px = isU ? lo.underOdds : lo.overOdds;
        const pxStr = px !== null ? ` (${px > 0 ? "+" : ""}${px})` : "";
        txt = `LIVE ${isU ? "U" : "O"} ${lo.total.toFixed(1)}${pxStr}`;
    } else if (p.marketType === "moneyline" && lo.homeMl !== null && lo.awayMl !== null) {
        const isH = (p.pickTeamCode === g.homeTeam);
        const mlVal = isH ? lo.homeMl : lo.awayMl;
        txt = `LIVE ${mlVal > 0 ? "+" : ""}${mlVal}`;
    }
    if (!txt) return "";
    const cls = isInspector ? "insp-live-sub" : "mc-live-sub";
    const provTitle = `Live in-game line (${lo.providerName}) — pre-game line stays locked for model & Ledger`.replace(/"/g, "&quot;");
    return `<div class="${cls}" title="${provTitle}">${txt}</div>`;
}

function renderCardLivePlayStripHTML(espnMatch) {
    espnMatch = _resolveFreshEspnMatch(espnMatch);
    if (!espnMatch || espnMatch.state !== "in") return "";
    const pbp = espnMatch.eventId ? LIVE_STREAM_CACHE.pbpByEventId[String(espnMatch.eventId)] : null;
    const dd = (pbp && pbp.downDistance) || espnMatch.downDistance || "";
    const lp = (pbp && pbp.lastPlayText) || espnMatch.lastPlayText || "";
    if (!dd && !lp) return "";
    const cleanDd = String(dd).replace(/</g, "&lt;");
    const cleanLp = String(lp).replace(/</g, "&lt;");
    const isRz = Boolean((pbp && pbp.isRedZone) || espnMatch.isRedZone);
    return `
        <div class="live-play-strip${isRz ? " is-rz" : ""}">
            ${cleanDd ? `<span class="lps-sit">${isRz ? "RZ · " : ""}${cleanDd}</span>` : `<span class="lps-sit">LAST PLAY</span>`}
            <span class="lps-txt" title="${cleanLp.replace(/"/g, "&quot;")}">${cleanLp || cleanDd}</span>
        </div>
    `;
}

window.toggleLivePbpFeed = function(event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    LIVE_STREAM_CACHE.pbpCollapsed = !LIVE_STREAM_CACHE.pbpCollapsed;
    if (AppState.activeSport === "ncaab") renderHoopsPickInspector();
    else renderPickInspector();
};

async function _fetchEspnJsonFallback(urls) {
    for (let i = 0; i < urls.length; i++) {
        try {
            const res = await fetch(urls[i], { cache: "no-store" });
            if (res.ok) return await res.json();
        } catch (e) {}
    }
    return null;
}


// ==========================================
// ZERO-JUMP LIVE-PLAY IN-PLACE PATCHER (v274.11 — NFL / NCAAF / MEN'S CBB)
// Prevents 15s live ESPN score/PBP/odds ticks from resetting Inspector scroll or breaking DaVinci drags!
// ==========================================
function _captureInspectorScrollState(container) {
    if (!container) return { inspTop: 0, pbpTop: 0 };
    const bodyEl = container.querySelector(".insp-body");
    const pbpEl = container.querySelector(".live-pbp-list");
    return {
        inspTop: bodyEl ? bodyEl.scrollTop : 0,
        pbpTop: pbpEl ? pbpEl.scrollTop : 0
    };
}

function _restoreInspectorScrollState(container, snap) {
    if (!container || !snap) return;
    const bodyEl = container.querySelector(".insp-body");
    const pbpEl = container.querySelector(".live-pbp-list");
    if (bodyEl && snap.inspTop > 0) bodyEl.scrollTop = snap.inspTop;
    if (pbpEl && snap.pbpTop > 0) pbpEl.scrollTop = snap.pbpTop;
}

function patchLiveInspectorBannerInPlace(sport) {
    const slot = document.getElementById("insp-live-banner-slot");
    if (!slot) return false;
    const isHoops = (sport === "ncaab");
    const p = isHoops
        ? ((HoopsState.processedProps || []).find(x => x.propKey === HoopsState.selectedPropKey)
            || (HoopsState.flagshipFivePack && HoopsState.flagshipFivePack[0])
            || (HoopsState.processedProps && HoopsState.processedProps[0]))
        : ((AppState.processedProps || []).find(x => x.propKey === AppState.selectedPropKey)
            || (AppState.flagshipFivePack && AppState.flagshipFivePack[0])
            || (AppState.processedProps && AppState.processedProps[0]));
    if (!p || !p.gameRecord) return false;
    const g = p.gameRecord;
    const espnM = isHoops
        ? getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName, g.slateDate)
        : getEspnScoreMatch(p.league, p.matchup, g.awayFullName, g.homeFullName);
    const prevPbpEl = slot.querySelector(".live-pbp-list");
    const prevPbpTop = prevPbpEl ? prevPbpEl.scrollTop : 0;
    slot.innerHTML = renderLiveInspectorBannerHTML(espnM, pickToLiveOpts(p, isHoops ? "ncaab" : "football"));
    const nextPbpEl = slot.querySelector(".live-pbp-list");
    if (nextPbpEl && prevPbpTop > 0) nextPbpEl.scrollTop = prevPbpTop;
    return true;
}

function _isUserDraggingDaVinciSlider() {
    const el = document.activeElement;
    return Boolean(el && el.tagName === "INPUT" && el.type === "range" && el.classList && el.classList.contains("dv-range"));
}

function _parseEspnSummaryPlayerBox(data, isHoops, homeCode = "", awayCode = "", swapped = false) {
    if (!data || !data.boxscore || !Array.isArray(data.boxscore.players) || data.boxscore.players.length === 0) return null;
    const hdrComp = (data.header && Array.isArray(data.header.competitions) && data.header.competitions[0]) || null;
    let espnHomeTid = "";
    let espnAwayTid = "";
    if (hdrComp && Array.isArray(hdrComp.competitors)) {
        hdrComp.competitors.forEach(c => {
            const tid = String((c.team && c.team.id) || "");
            if (c.homeAway === "home") espnHomeTid = tid;
            else if (c.homeAway === "away") espnAwayTid = tid;
        });
    }
    if (swapped) {
        const tmp = espnHomeTid; espnHomeTid = espnAwayTid; espnAwayTid = tmp;
    }
    const hcU = String(homeCode || "").toUpperCase();
    const acU = String(awayCode || "").toUpperCase();
    const out = { home: {}, away: {} };

    data.boxscore.players.forEach((grp, idxG) => {
        const tObj = grp.team || {};
        const tid = String(tObj.id || "");
        const ab = cleanTeamCode(String(tObj.abbreviation || "").toUpperCase());
        let side = (idxG === 0) ? "away" : "home";
        if (tid && tid === espnHomeTid) side = "home";
        else if (tid && tid === espnAwayTid) side = "away";
        else if (ab && hcU && ab === hcU) side = "home";
        else if (ab && acU && ab === acU) side = "away";

        const sideMap = out[side];
        const statsBlocks = Array.isArray(grp.statistics) ? grp.statistics : [];
        if (isHoops) {
            statsBlocks.forEach(blk => {
                const labels = (blk.labels || blk.names || []).map(x => String(x || "").toUpperCase());
                const iMin = labels.indexOf("MIN");
                const iPts = labels.indexOf("PTS");
                const iReb = labels.indexOf("REB");
                const iAst = labels.indexOf("AST");
                const i3 = labels.findIndex(l => l === "3PT" || l === "3PM" || l === "3FG");
                (blk.athletes || []).forEach(ar => {
                    const nm = String((ar.athlete && (ar.athlete.displayName || ar.athlete.shortName)) || "").trim();
                    const st = Array.isArray(ar.stats) ? ar.stats : [];
                    if (!nm || !st.length) return;
                    const gNum = (ix) => (ix >= 0 && ix < st.length) ? (parseFloat(st[ix]) || 0) : 0;
                    const raw3 = (i3 >= 0 && i3 < st.length) ? String(st[i3] || "0") : "0";
                    const tpm = raw3.includes("-") ? (parseFloat(raw3.split("-")[0]) || 0) : (parseFloat(raw3) || 0);
                    const minVal = (iMin >= 0 && iMin < st.length) ? (parseFloat(String(st[iMin]).split(":")[0]) || 0) : 0;
                    if (minVal <= 0 && gNum(iPts) <= 0) return;
                    sideMap[nm] = { min: minVal, pts: gNum(iPts), reb: gNum(iReb), ast: gNum(iAst), tpm };
                });
            });
        } else {
            statsBlocks.forEach(blk => {
                const cat = String(blk.name || "").toLowerCase();
                if (cat !== "passing" && cat !== "rushing" && cat !== "receiving") return;
                const labels = (blk.labels || blk.keys || []).map(x => String(x || "").toUpperCase());
                const iYds = labels.indexOf("YDS");
                const iTd = labels.indexOf("TD");
                const iRec = labels.indexOf("REC");
                const iCar = labels.indexOf("CAR");
                (blk.athletes || []).forEach(ar => {
                    const nm = String((ar.athlete && (ar.athlete.displayName || ar.athlete.shortName)) || "").trim();
                    const st = Array.isArray(ar.stats) ? ar.stats : [];
                    if (!nm || !st.length) return;
                    const gNum = (ix) => (ix >= 0 && ix < st.length) ? (parseFloat(st[ix]) || 0) : 0;
                    if (!sideMap[nm]) sideMap[nm] = {};
                    if (cat === "passing") {
                        sideMap[nm].pass_yds = gNum(iYds);
                        sideMap[nm].pass_td = Math.round(gNum(iTd));
                    } else if (cat === "rushing") {
                        sideMap[nm].rush_yds = gNum(iYds);
                        sideMap[nm].car = Math.round(gNum(iCar));
                        sideMap[nm].tds = (sideMap[nm].tds || 0) + Math.round(gNum(iTd));
                    } else if (cat === "receiving") {
                        sideMap[nm].rec = Math.round(gNum(iRec));
                        sideMap[nm].rec_yds = gNum(iYds);
                        sideMap[nm].tds = (sideMap[nm].tds || 0) + Math.round(gNum(iTd));
                    }
                });
            });
        }
    });
    if (!Object.keys(out.home).length && !Object.keys(out.away).length) return null;
    return out;
}

async function fetchDaVinciActualBoxByEvent(league, espnMatch, force = false) {
    if (!espnMatch || !espnMatch.eventId) return null;
    const eid = String(espnMatch.eventId);
    const cached = LIVE_STREAM_CACHE.boxByEventId[eid];
    if (!force && cached && cached.box && (Date.now() - cached.lastFetchMs < 20000 || espnMatch.state === "post")) {
        return cached.box;
    }
    const sp = _espnSportPathsForLeague(league);
    const data = await _fetchEspnJsonFallback([
        `https://site.api.espn.com/apis/site/v2/sports/${sp.sport}/${sp.league}/summary?event=${eid}`,
        `https://site.web.api.espn.com/apis/site/v2/sports/${sp.sport}/${sp.league}/summary?event=${eid}`
    ]);
    if (!data) return null;
    const parsedBox = _parseEspnSummaryPlayerBox(
        data, sp.isHoops,
        espnMatch.homeCode || "", espnMatch.awayCode || "",
        Boolean(espnMatch.swapped)
    );
    if (parsedBox) {
        LIVE_STREAM_CACHE.boxByEventId[eid] = { lastFetchMs: Date.now(), state: espnMatch.state || "in", box: parsedBox };
    }
    return parsedBox;
}

async function syncLiveGamePbp(league, espnMatch, force = false, silentRender = false) {
    espnMatch = _resolveFreshEspnMatch(espnMatch);
    if (!espnMatch || espnMatch.state !== "in" || !espnMatch.eventId) return false;
    const eid = String(espnMatch.eventId);
    const now = Date.now();
    const prev = LIVE_STREAM_CACHE.pbpByEventId[eid];
    if (!force && prev && (now - prev.lastFetchMs < LIVE_STREAM_CACHE.BOARD_SUMMARY_MIN_AGE_MS)) return false;
    LIVE_STREAM_CACHE.pbpByEventId[eid] = Object.assign({ lastFetchMs: now, plays: [] }, prev || {}, { lastFetchMs: now });

    const sp = _espnSportPathsForLeague(league);
    const data = await _fetchEspnJsonFallback([
        `https://site.api.espn.com/apis/site/v2/sports/${sp.sport}/${sp.league}/summary?event=${eid}`,
        `https://site.web.api.espn.com/apis/site/v2/sports/${sp.sport}/${sp.league}/summary?event=${eid}`
    ]);
    if (!data || typeof data !== "object") return false;

    const playsOut = [];
    let downDistance = espnMatch.downDistance || "";
    let isRedZone = Boolean(espnMatch.isRedZone);

    if (sp.isHoops) {
        const rawPlays = Array.isArray(data.plays) ? data.plays : [];
        const recent = rawPlays.slice(-14).reverse();
        recent.forEach(pl => {
            if (!pl || !pl.text) return;
            const pLbl = (pl.period && (pl.period.displayValue || `H${pl.period.number || 1}`)) || "";
            const clk = (pl.clock && pl.clock.displayValue) || "";
            playsOut.push({
                id: String(pl.id || ""),
                clock: clk,
                period: pLbl,
                text: String(pl.text || "").trim(),
                awayScore: pl.awayScore !== undefined ? Number(pl.awayScore) : null,
                homeScore: pl.homeScore !== undefined ? Number(pl.homeScore) : null,
                scoringPlay: Boolean(pl.scoringPlay)
            });
        });
    } else {
        const drives = data.drives || {};
        const curDrv = drives.current || null;
        const prevDrvs = Array.isArray(drives.previous) ? drives.previous : [];
        let combined = [];
        if (prevDrvs.length > 0 && Array.isArray(prevDrvs[prevDrvs.length - 1].plays)) {
            combined = combined.concat(prevDrvs[prevDrvs.length - 1].plays.slice(-5));
        }
        if (curDrv && Array.isArray(curDrv.plays)) {
            combined = combined.concat(curDrv.plays);
        }
        if (combined.length === 0 && Array.isArray(data.plays)) {
            combined = data.plays;
        }
        combined.slice(-12).reverse().forEach(pl => {
            if (!pl || !pl.text) return;
            const pNum = (pl.period && pl.period.number) || "";
            const clk = (pl.clock && pl.clock.displayValue) || "";
            const endDown = (pl.end && pl.end.shortDownDistanceText) || (pl.start && pl.start.shortDownDistanceText) || "";
            if (!downDistance && endDown) downDistance = endDown;
            if (pl.end && Number(pl.end.yardsToEndzone) > 0 && Number(pl.end.yardsToEndzone) <= 20) isRedZone = true;
            playsOut.push({
                id: String(pl.id || ""),
                clock: clk,
                period: pNum ? `Q${pNum}` : "",
                text: String(pl.text || "").trim(),
                awayScore: pl.awayScore !== undefined ? Number(pl.awayScore) : null,
                homeScore: pl.homeScore !== undefined ? Number(pl.homeScore) : null,
                scoringPlay: Boolean(pl.scoringPlay)
            });
        });
    }

    // Live Win Probability from ESPN Summary
    let homeWinPct = null;
    if (Array.isArray(data.winprobability) && data.winprobability.length > 0) {
        const lastWp = data.winprobability[data.winprobability.length - 1];
        if (lastWp && lastWp.homeWinPercentage !== undefined && lastWp.homeWinPercentage !== null) {
            homeWinPct = Number((Number(lastWp.homeWinPercentage) * 100).toFixed(1));
        }
    }

    // Persist canonical live score/clock into LIVE_STREAM_CACHE so /scoreboard can NEVER rewind it
    const hdrComp = (data.header && Array.isArray(data.header.competitions) && data.header.competitions[0]) || null;
    let scoreChanged = false;
    let wentFinal = false;
    if (hdrComp && Array.isArray(hdrComp.competitors)) {
        const hC = hdrComp.competitors.find(c => c.homeAway === "home");
        const aC = hdrComp.competitors.find(c => c.homeAway === "away");
        const hS = hC && hC.score !== undefined ? parseFloat(hC.score) : NaN;
        const aS = aC && aC.score !== undefined ? parseFloat(aC.score) : NaN;
        const stH = hdrComp.status || {};
        const stType = stH.type || {};
        if (!isNaN(hS) && !isNaN(aS)) {
            const nextState = stType.state || espnMatch.state || "in";
            const nextPeriod = Number(stH.period || espnMatch.period || 1);
            const nextClock = String(stH.displayClock || "");
            const nextDetail = String(stType.shortDetail || espnMatch.shortDetail || "");
            const nextElapsed = parseLiveElapsedFrac(nextPeriod, nextClock, nextDetail, sp.isHoops ? "ncaab" : "football");
            if (nextState === "post") wentFinal = true;
            scoreChanged = _recordCanonicalLiveScore(eid, {
                state: nextState,
                espnHomeScore: hS,
                espnAwayScore: aS,
                period: nextPeriod,
                displayClock: nextClock,
                shortDetail: nextDetail,
                elapsedFrac: nextElapsed,
                source: "summary"
            }, sp.isHoops);
        }
    }

    // Opportunistically harvest live odds & player box scores from Summary ($0 extra calls!)
    const sumOdds = _extractEspnLiveOddsFromList(data.pickcenter || data.odds, espnMatch.swapped ? espnMatch.awayCode : espnMatch.homeCode, espnMatch.swapped ? espnMatch.homeCode : espnMatch.awayCode, sp.isHoops);
    if (sumOdds) {
        LIVE_STREAM_CACHE.oddsByEventId[eid] = Object.assign({ lastFetchMs: now }, sumOdds);
    }
    const sumBox = _parseEspnSummaryPlayerBox(data, sp.isHoops, espnMatch.homeCode || "", espnMatch.awayCode || "", Boolean(espnMatch.swapped));
    if (sumBox) {
        LIVE_STREAM_CACHE.boxByEventId[eid] = { lastFetchMs: now, state: (LIVE_STREAM_CACHE.liveScoreByEventId[eid] && LIVE_STREAM_CACHE.liveScoreByEventId[eid].state) || espnMatch.state || "in", box: sumBox };
    }

    const lastPlayText = playsOut.length > 0 ? playsOut[0].text : (espnMatch.lastPlayText || "");
    const freshSnap = LIVE_STREAM_CACHE.liveScoreByEventId[eid];
    const sig = `${playsOut.length}:${playsOut[0] ? playsOut[0].id + playsOut[0].text : ""}:${homeWinPct}:${freshSnap ? `${freshSnap.espnAwayScore}-${freshSnap.espnHomeScore}:${freshSnap.shortDetail}:${freshSnap.state}` : ""}`;
    const prevSig = prev ? prev.sig : "";

    LIVE_STREAM_CACHE.pbpByEventId[eid] = {
        lastFetchMs: now,
        sig,
        plays: playsOut,
        lastPlayText,
        downDistance,
        isRedZone,
        homeWinPct,
        awayWinPct: homeWinPct !== null ? Number((100.0 - homeWinPct).toFixed(1)) : null
    };

    const didChange = (sig !== prevSig || scoreChanged || force);
    if (!silentRender && didChange) {
        const winY = window.scrollY;
        if (sp.isHoops && AppState.activeSport === "ncaab") {
            if (!wentFinal && patchLiveInspectorBannerInPlace("ncaab")) {
                renderHoopsPicksFeed();
                renderHoopsLiveBottomTicker();
            } else {
                renderHoopsPickInspector();
                renderHoopsPicksFeed();
                renderHoopsLiveBottomTicker();
                if (wentFinal) renderHoopsHistoricalLedger();
            }
        } else if (!sp.isHoops && AppState.activeSport === "football") {
            if (!wentFinal && patchLiveInspectorBannerInPlace("football")) {
                renderPicksFeed();
                renderLiveBottomTicker();
            } else {
                renderPickInspector();
                renderPicksFeed();
                renderLiveBottomTicker();
                if (wentFinal) renderHistoricalLedger();
            }
        }
        if (Math.abs(window.scrollY - winY) > 4) window.scrollTo(0, winY);
    }
    return didChange;
}

async function syncLiveOddsForActiveSport(force = false) {
    const now = Date.now();
    if (!force && (now - LIVE_STREAM_CACHE.lastLiveOddsSweepMs < LIVE_STREAM_CACHE.LIVE_ODDS_POLL_MS - 1000)) return;
    LIVE_STREAM_CACHE.lastLiveOddsSweepMs = now;

    const targets = [];
    const seenIds = new Set();

    if (AppState.activeSport === "ncaab") {
        (HoopsState.processedGames || []).forEach(g => {
            const m = getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName, g.slateDate);
            if (m && m.state === "in" && m.eventId && !seenIds.has(String(m.eventId))) {
                seenIds.add(String(m.eventId));
                targets.push({ league: "NCAAB", eventId: String(m.eventId), homeCode: m.swapped ? m.awayCode : m.homeCode, awayCode: m.swapped ? m.homeCode : m.awayCode });
            }
        });
    } else {
        (AppState.processedGames || []).forEach(g => {
            const m = getEspnScoreMatch(g.league, g.matchup, g.awayFullName, g.homeFullName);
            if (m && m.state === "in" && m.eventId && !seenIds.has(String(m.eventId))) {
                seenIds.add(String(m.eventId));
                targets.push({ league: g.league || "NFL", eventId: String(m.eventId), homeCode: m.swapped ? m.awayCode : m.homeCode, awayCode: m.swapped ? m.homeCode : m.awayCode });
            }
        });
    }

    if (targets.length === 0) return;

    let anyUpdated = false;
    const batch = targets.slice(0, 14);
    await Promise.allSettled(batch.map(async t => {
        const sp = _espnSportPathsForLeague(t.league);
        const url = `https://sports.core.api.espn.com/v2/sports/${sp.sport}/leagues/${sp.league}/events/${t.eventId}/competitions/${t.eventId}/odds`;
        try {
            const r = await fetch(url, { cache: "no-store" });
            if (!r.ok) return;
            const j = await r.json();
            const items = Array.isArray(j.items) ? j.items : [];
            const parsed = _extractEspnLiveOddsFromList(items, t.homeCode, t.awayCode, sp.isHoops);
            if (!parsed) return;
            const prev = LIVE_STREAM_CACHE.oddsByEventId[t.eventId];
            const prevKey = prev ? `${prev.homeSpread}|${prev.total}|${prev.homeMl}|${prev.awayMl}` : "";
            const nextKey = `${parsed.homeSpread}|${parsed.total}|${parsed.homeMl}|${parsed.awayMl}`;
            LIVE_STREAM_CACHE.oddsByEventId[t.eventId] = Object.assign({ lastFetchMs: now }, parsed);
            if (nextKey !== prevKey) anyUpdated = true;
        } catch (e) {}
    }));

    if (anyUpdated) {
        const winY = window.scrollY;
        if (AppState.activeSport === "ncaab") {
            renderHoopsPicksFeed();
            if (!_isUserDraggingDaVinciSlider()) {
                const subSlot = document.getElementById("insp-live-odds-sub-slot");
                const pC = (HoopsState.processedProps || []).find(x => x.propKey === HoopsState.selectedPropKey);
                if (subSlot && pC && pC.gameRecord) {
                    const mC = getHoopsEspnMatch(pC.gameRecord.awayTeam, pC.gameRecord.homeTeam, pC.gameRecord.awayFullName, pC.gameRecord.homeFullName, pC.gameRecord.slateDate);
                    subSlot.innerHTML = renderLiveOddsSubscriptHTML(pC, mC, true);
                } else {
                    renderHoopsPickInspector();
                }
            }
        } else {
            renderPicksFeed();
            if (!_isUserDraggingDaVinciSlider()) {
                const subSlot = document.getElementById("insp-live-odds-sub-slot");
                const pF = (AppState.processedProps || []).find(x => x.propKey === AppState.selectedPropKey);
                if (subSlot && pF && pF.gameRecord) {
                    const mF = getEspnScoreMatch(pF.league, pF.matchup, pF.gameRecord.awayFullName, pF.gameRecord.homeFullName);
                    subSlot.innerHTML = renderLiveOddsSubscriptHTML(pF, mF, true);
                } else {
                    renderPickInspector();
                }
            }
        }
        if (Math.abs(window.scrollY - winY) > 4) window.scrollTo(0, winY);
    }
}

function syncSelectedLivePbp(force = false) {
    if (AppState.activeSport === "ncaab") {
        const p = (HoopsState.processedProps || []).find(x => x.propKey === HoopsState.selectedPropKey)
            || (HoopsState.flagshipFivePack && HoopsState.flagshipFivePack[0])
            || (HoopsState.processedProps && HoopsState.processedProps[0]);
        if (!p || !p.gameRecord) return;
        const g = p.gameRecord;
        const m = getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName, g.slateDate);
        if (m && m.state === "in" && m.eventId) syncLiveGamePbp("NCAAB", m, force);
    } else {
        const p = (AppState.processedProps || []).find(x => x.propKey === AppState.selectedPropKey)
            || (AppState.flagshipFivePack && AppState.flagshipFivePack[0])
            || (AppState.processedProps && AppState.processedProps[0]);
        if (!p || !p.gameRecord) return;
        const g = p.gameRecord;
        const m = getEspnScoreMatch(g.league, g.matchup, g.awayFullName, g.homeFullName);
        if (m && m.state === "in" && m.eventId) syncLiveGamePbp(g.league, m, force);
    }
}

function hasLiveOrImminentGamesActiveSport() {
    const now = Date.now();
    if (AppState.activeSport === "ncaab") {
        const list = (HoopsState.espnScoreCache && HoopsState.espnScoreCache.eventsList) || [];
        if (list.some(x => x && x.baseObj && x.baseObj.state === "in")) return true;
        return (HoopsState.processedGames || []).some(g => {
            const ms = g.commenceTime ? Date.parse(g.commenceTime) : NaN;
            return !isNaN(ms) && ms <= now + 5 * 60000 && ms >= now - 3.5 * 3600000 && !isHoopsGameFinal(g);
        });
    }
    const vals = Object.values(ESPN_SCORE_CACHE.gamesByMatchup || {});
    if (vals.some(v => v && v.state === "in")) return true;
    return (AppState.processedGames || []).some(g => {
        const ms = g.commenceTime ? Date.parse(g.commenceTime) : NaN;
        return !isNaN(ms) && ms <= now + 5 * 60000 && ms >= now - 4.5 * 3600000 && !isGameCompletedFinal(g);
    });
}

async function syncAllLiveBoardScores(force = false) {
    if (LIVE_STREAM_CACHE.boardSyncInFlight) return;
    LIVE_STREAM_CACHE.boardSyncInFlight = true;
    try {
        const isHoops = (AppState.activeSport === "ncaab");
        const liveTargets = [];
        const seenIds = new Set();

        let selectedEid = null;
        if (isHoops) {
            const selP = (HoopsState.processedProps || []).find(x => x.propKey === HoopsState.selectedPropKey);
            if (selP && selP.gameRecord) {
                const sm = getHoopsEspnMatch(selP.gameRecord.awayTeam, selP.gameRecord.homeTeam, selP.gameRecord.awayFullName, selP.gameRecord.homeFullName, selP.gameRecord.slateDate);
                if (sm && sm.eventId) selectedEid = String(sm.eventId);
            }
            (HoopsState.processedGames || []).forEach(g => {
                const m = getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName, g.slateDate);
                if (m && m.state === "in" && m.eventId) {
                    const eid = String(m.eventId);
                    if (eid !== selectedEid && !seenIds.has(eid)) {
                        seenIds.add(eid);
                        liveTargets.push({ league: "NCAAB", match: m });
                    }
                }
            });
        } else {
            const selP = (AppState.processedProps || []).find(x => x.propKey === AppState.selectedPropKey);
            if (selP && selP.gameRecord) {
                const sm = getEspnScoreMatch(selP.gameRecord.league, selP.gameRecord.matchup, selP.gameRecord.awayFullName, selP.gameRecord.homeFullName);
                if (sm && sm.eventId) selectedEid = String(sm.eventId);
            }
            (AppState.processedGames || []).forEach(g => {
                const m = getEspnScoreMatch(g.league, g.matchup, g.awayFullName, g.homeFullName);
                if (m && m.state === "in" && m.eventId) {
                    const eid = String(m.eventId);
                    if (eid !== selectedEid && !seenIds.has(eid)) {
                        seenIds.add(eid);
                        liveTargets.push({ league: g.league || "NFL", match: m });
                    }
                }
            });
        }

        if (liveTargets.length === 0) return;

        const batchSize = Math.min(LIVE_STREAM_CACHE.BOARD_SUMMARY_BATCH_SIZE, liveTargets.length);
        const startIdx = LIVE_STREAM_CACHE.boardCursor % liveTargets.length;
        const batch = [];
        for (let i = 0; i < batchSize; i++) {
            batch.push(liveTargets[(startIdx + i) % liveTargets.length]);
        }
        LIVE_STREAM_CACHE.boardCursor = (startIdx + batchSize) % liveTargets.length;

        let anyChanged = false;
        let anyFinal = false;
        await Promise.allSettled(batch.map((item, idx) => new Promise(resolve => {
            setTimeout(async () => {
                try {
                    const changed = await syncLiveGamePbp(item.league, item.match, force, true);
                    if (changed) anyChanged = true;
                    const snap = LIVE_STREAM_CACHE.liveScoreByEventId[String(item.match.eventId)];
                    if (snap && snap.state === "post") anyFinal = true;
                } catch (e) {}
                resolve();
            }, idx * LIVE_STREAM_CACHE.BOARD_SUMMARY_STAGGER_MS);
        })));

        if (anyChanged || anyFinal) {
            if (isHoops && AppState.activeSport === "ncaab") {
                renderHoopsPicksFeed();
                renderHoopsLiveBottomTicker();
                if (anyFinal) renderHoopsHistoricalLedger();
            } else if (!isHoops && AppState.activeSport === "football") {
                renderPicksFeed();
                renderLiveBottomTicker();
                if (anyFinal) renderHistoricalLedger();
            }
        }
    } finally {
        LIVE_STREAM_CACHE.boardSyncInFlight = false;
    }
}

function startAdaptiveLiveLoop() {
    if (LIVE_STREAM_CACHE.loopStarted) return;
    LIVE_STREAM_CACHE.loopStarted = true;
    setInterval(() => {
        if (document.hidden) return;
        const liveMode = hasLiveOrImminentGamesActiveSport();
        if (AppState.activeSport === "ncaab") {
            if (liveMode) {
                syncEspnHoopsLiveScores(false, true);
                syncSelectedLivePbp(false);
                syncAllLiveBoardScores(false);
                syncLiveOddsForActiveSport(false);
            } else {
                syncEspnHoopsLiveScores(false, false);
            }
        } else {
            if (liveMode) {
                syncEspnLiveScores(false, true);
                syncSelectedLivePbp(false);
                syncAllLiveBoardScores(false);
                syncLiveOddsForActiveSport(false);
            } else {
                syncEspnLiveScores(false, false);
            }
        }
    }, LIVE_STREAM_CACHE.SCORE_POLL_LIVE_MS);
}

function getEspnScoreMatch(league, matchupKey, awayFull = "", homeFull = "") {
    const lg = String(league || "NFL").toUpperCase();
    if (matchupKey) {
        const direct = ESPN_SCORE_CACHE.gamesByMatchup[`${lg}_${matchupKey}`] || ESPN_SCORE_CACHE.gamesByMatchup[matchupKey];
        if (direct) return _resolveFreshEspnMatch(direct);
    }
    if (awayFull && homeFull) {
        const nk = `${lg}:name:${normNameKey(awayFull)}__${normNameKey(homeFull)}`;
        if (ESPN_SCORE_CACHE.gamesByMatchup[nk]) return _resolveFreshEspnMatch(ESPN_SCORE_CACHE.gamesByMatchup[nk]);
    }
    return null;
}

function parseLiveElapsedFrac(period, displayClock, shortDetail, sport = "football") {
    const sd = String(shortDetail || "").toLowerCase();
    const p = Math.max(1, Number(period || 1));
    const isHoops = (sport === "ncaab");
    if (sd.includes("half")) return 0.50;
    if (sd.includes("final") || sd.includes("ot")) return 1.0;

    let clockRemSec = null;
    const cm = String(displayClock || sd).match(/(\d{1,2}):(\d{2})/);
    if (cm) {
        clockRemSec = (parseInt(cm[1], 10) * 60) + parseInt(cm[2], 10);
    }

    if (isHoops) {
        if (p >= 3) return 1.0;
        const halfSec = 1200;
        const rem = (clockRemSec !== null) ? Math.min(halfSec, clockRemSec) : (sd.includes("end") ? 0 : 600);
        const elapsed = ((p - 1) * halfSec) + (halfSec - rem);
        return Math.max(0.08, Math.min(1.0, elapsed / 2400));
    }
    if (p >= 5) return 1.0;
    const qSec = 900;
    const rem = (clockRemSec !== null) ? Math.min(qSec, clockRemSec) : (sd.includes("end") ? 0 : 450);
    const elapsed = ((p - 1) * qSec) + (qSec - rem);
    return Math.max(0.08, Math.min(1.0, elapsed / 3600));
}

function evalLiveProjectionStatus(espnMatch, opts = {}) {
    espnMatch = _resolveFreshEspnMatch(espnMatch);
    if (!espnMatch || isNaN(espnMatch.homeScore) || isNaN(espnMatch.awayScore)) {
        return {
            tier: "yellow", color: "var(--gold)", bg: "rgba(245,158,11,0.14)", border: "rgba(245,158,11,0.45)",
            dot: "●", statusTag: "LIVE", detailTxt: "Live in progress"
        };
    }
    const hSc = Number(espnMatch.homeScore || 0);
    const aSc = Number(espnMatch.awayScore || 0);
    const sport = opts.sport || "football";
    const mk = String(opts.marketType || "spread").toLowerCase();
    const vLine = Number(opts.vegasLine || 0);
    const projLine = (opts.projLine !== undefined && opts.projLine !== null) ? Number(opts.projLine) : vLine;
    const elapsed = Number(espnMatch.elapsedFrac || parseLiveElapsedFrac(espnMatch.period, espnMatch.displayClock, espnMatch.shortDetail, sport));

    let tier = "yellow";
    let statusTag = "CLOSE";
    let detailTxt = "";

    if (mk === "total") {
        const isU = Boolean(opts.isUnder);
        const curTot = hSc + aSc;
        if (isU && curTot > vLine) {
            tier = "red";
            statusTag = "OUT";
            detailTxt = `Total ${curTot} already over U ${vLine}`;
        } else if (!isU && curTot > vLine) {
            tier = "green";
            statusTag = "CASHED";
            detailTxt = `Total ${curTot} already cleared O ${vLine}`;
        } else {
            const rawPace = curTot / Math.max(0.12, elapsed);
            const paceW = Math.min(1.0, elapsed / 0.25);
            const paceTot = (paceW * rawPace) + ((1.0 - paceW) * vLine);
            const paceEdge = isU ? (vLine - paceTot) : (paceTot - vLine);
            if (paceEdge > 3.0) { tier = "green"; statusTag = "ON PACE"; }
            else if (paceEdge >= -3.0) { tier = "yellow"; statusTag = "CLOSE"; }
            else { tier = "red"; statusTag = "OFF PACE"; }
            detailTxt = `Pace ${paceTot.toFixed(1)} vs ${isU ? "U" : "O"} ${vLine} (Proj ${Number(projLine).toFixed(1)})`;
        }
    } else if (mk === "moneyline") {
        const lead = opts.isHomePick ? (hSc - aSc) : (aSc - hSc);
        const thresh = (sport === "ncaab") ? 4 : 3;
        if (lead > thresh) { tier = "green"; statusTag = "IN PROJ"; }
        else if (lead >= -thresh) { tier = "yellow"; statusTag = "CLOSE"; }
        else { tier = "red"; statusTag = "OUT"; }
        detailTxt = lead > 0 ? `Leading by +${lead} pts` : (lead === 0 ? "Tied game" : `Trailing by ${lead} pts`);
    } else {
        // SPREAD
        const teamMargin = opts.isHomePick ? (hSc - aSc) : (aSc - hSc);
        const coverMargin = Number((teamMargin + vLine).toFixed(1));
        if (coverMargin > 3.0) { tier = "green"; statusTag = "IN PROJ"; }
        else if (coverMargin >= -3.0) { tier = "yellow"; statusTag = "CLOSE"; }
        else { tier = "red"; statusTag = "OUT"; }
        detailTxt = coverMargin >= 0
            ? `Covering by +${coverMargin.toFixed(1)} pts (Proj ${fmtSigned(projLine, 1)})`
            : `Trailing line by ${coverMargin.toFixed(1)} pts (Proj ${fmtSigned(projLine, 1)})`;
    }

    const palette = {
        green:  { color: "var(--emerald)", bg: "rgba(16,185,129,0.14)", border: "rgba(16,185,129,0.45)", dot: "●" },
        yellow: { color: "var(--gold)",    bg: "rgba(245,158,11,0.14)", border: "rgba(245,158,11,0.45)", dot: "●" },
        red:    { color: "var(--red)",     bg: "rgba(239,68,68,0.14)",  border: "rgba(239,68,68,0.45)",  dot: "●" }
    }[tier];

    return Object.assign({ tier, statusTag, detailTxt }, palette);
}

function pickToLiveOpts(p, sport = "football") {
    if (!p) return { marketType: "spread", isHomePick: true, vegasLine: 0, projLine: 0, isUnder: false, sport };
    const mk = String(p.marketType || "spread").toLowerCase();
    const g = p.gameRecord || {};
    const isHomePick = (mk === "spread")
        ? Boolean(p.isHomeSpread)
        : (mk === "moneyline" ? (p.pickTeamCode === g.homeTeam) : false);
    const vLine = Number(p.baseLine || 0);
    const projVal = Number(p.projectedMean !== undefined ? p.projectedMean : (p.tipProjectedMean !== undefined ? p.tipProjectedMean : vLine));
    return {
        marketType: mk,
        isHomePick,
        vegasLine: vLine,
        projLine: projVal,
        isUnder: (mk === "total") ? (projVal < vLine) : false,
        sport
    };
}

function renderLiveScorePillHTML(espnMatch, opts, compact = false) {
    espnMatch = _resolveFreshEspnMatch(espnMatch);
    if (!espnMatch) return "";
    const st = evalLiveProjectionStatus(espnMatch, opts);
    const clk = espnMatch.shortDetail || "LIVE";
    const tipTitle = `${st.statusTag} · ${st.detailTxt}`.replace(/"/g, "&quot;");
    if (compact) {
        return `<span title="${tipTitle}" style="color:${st.color}; font-weight:800;">${st.dot} ${clk} (${espnMatch.scoreStr})</span>`;
    }
    return `<span title="${tipTitle}" style="display:inline-flex; align-items:center; gap:5px; padding:2px 7px; border-radius:4px; background:${st.bg}; border:1px solid ${st.border}; color:${st.color}; font-weight:800; font-size:11px; line-height:1.25;">${st.dot} ${clk} &middot; ${espnMatch.scoreStr}</span>`;
}

function renderLiveInspectorBannerHTML(espnMatch, opts) {
    espnMatch = _resolveFreshEspnMatch(espnMatch);
    if (!espnMatch || espnMatch.state !== "in") return "";
    const st = evalLiveProjectionStatus(espnMatch, opts);
    const clk = espnMatch.shortDetail || "LIVE";
    const eid = espnMatch.eventId ? String(espnMatch.eventId) : "";
    const pbp = eid ? LIVE_STREAM_CACHE.pbpByEventId[eid] : null;
    const plays = (pbp && Array.isArray(pbp.plays)) ? pbp.plays : [];
    const dd = (pbp && pbp.downDistance) || espnMatch.downDistance || "";
    const isRz = Boolean((pbp && pbp.isRedZone) || espnMatch.isRedZone);
    const wpHome = (pbp && pbp.homeWinPct !== null && pbp.homeWinPct !== undefined)
        ? (espnMatch.swapped ? pbp.awayWinPct : pbp.homeWinPct)
        : null;
    const wpAway = wpHome !== null ? Number((100.0 - wpHome).toFixed(1)) : null;
    const wpTag = wpHome !== null
        ? `<span class="live-pbp-wp">ESPN Win%: ${espnMatch.awayCode} ${wpAway.toFixed(0)}% · ${espnMatch.homeCode} ${wpHome.toFixed(0)}%</span>`
        : "";
    const collapsed = Boolean(LIVE_STREAM_CACHE.pbpCollapsed);

    const playsHTML = plays.length > 0
        ? plays.slice(0, 10).map(pl => {
            const scTag = (pl.awayScore !== null && pl.homeScore !== null)
                ? `<span class="live-pbp-sc">${espnMatch.swapped ? `${pl.homeScore}-${pl.awayScore}` : `${pl.awayScore}-${pl.homeScore}`}</span>`
                : "";
            const txtSafe = String(pl.text || "").replace(/</g, "&lt;");
            const perSafe = String(pl.period || "").replace(/</g, "&lt;");
            const clkSafe = String(pl.clock || "").replace(/</g, "&lt;");
            return `
                <div class="live-pbp-row${pl.scoringPlay ? " is-score" : ""}">
                    <span class="live-pbp-clk">${perSafe ? `<span class="live-pbp-per">${perSafe}</span>` : ""}${clkSafe ? `<em class="live-pbp-sub">${clkSafe}</em>` : ""}</span>
                    <span class="live-pbp-txt">${txtSafe}</span>
                    ${scTag}
                </div>
            `;
        }).join("")
        : `<div class="live-pbp-empty">${espnMatch.lastPlayText ? String(espnMatch.lastPlayText).replace(/</g, "&lt;") : "Syncing live play-by-play stream (15s)..."}</div>`;

    return `
        <div class="live-insp-wrap">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; padding:9px 12px; border-radius:var(--r-sm); background:${st.bg}; border:1px solid ${st.border}; font-family:var(--font-mono); font-size:11.5px;">
                <span style="color:${st.color}; font-weight:800;">${st.dot} LIVE (${clk}) &middot; ${espnMatch.scoreStr}</span>
                <span style="color:${st.color}; font-weight:700; font-size:11px;">${st.statusTag} &middot; ${st.detailTxt}</span>
            </div>
            <div class="live-pbp-box">
                <div class="live-pbp-head" onclick="window.toggleLivePbpFeed(event)">
                    <span class="live-pbp-title">
                        <span class="live-pbp-dot"></span>
                        LIVE PLAY-BY-PLAY (15s)${dd ? ` · <span style="color:${isRz ? "var(--red)" : "var(--gold)"};">${isRz ? "RED ZONE · " : ""}${String(dd).replace(/</g, "&lt;")}</span>` : ""}
                    </span>
                    <span style="display:inline-flex; align-items:center; gap:8px;">
                        ${wpTag}
                        <span class="live-pbp-tog">${collapsed ? "Show ▼" : "Hide ▲"}</span>
                    </span>
                </div>
                ${collapsed ? "" : `<div class="live-pbp-list">${playsHTML}</div>`}
            </div>
        </div>
    `;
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

function resolveFootballAltitudeAttribution(envPayload, circPayload, elevObj, awayTeam = "Away", homeTeam = "Home", isNeutral = false, venueName = "") {
    const em = elevObj || { zoneNumber: 1, venueElevFeet: 0, direction: "ASCENT", deltaFeet: 0 };
    const venueM = Number((envPayload && envPayload.elevation_m) || 0);
    const venueFt = Math.round(em.venueElevFeet !== undefined && em.venueElevFeet !== null ? Number(em.venueElevFeet) : (venueM * 3.28084));
    const awayM = Number((circPayload && circPayload.away_elev_m !== undefined) ? circPayload.away_elev_m : 150);
    const homeM = Number((circPayload && circPayload.home_elev_m !== undefined) ? circPayload.home_elev_m : (isNeutral ? 150 : venueM));
    const awayCampusFt = Math.round(awayM * 3.28084);
    const homeCampusFt = Math.round(homeM * 3.28084);
    const awayDeltaFt = Math.round(venueFt - awayCampusFt);
    const homeDeltaFt = isNeutral ? Math.round(venueFt - homeCampusFt) : 0;
    const isDesc = (em.direction === "DESCENT");

    let primaryTeam = awayTeam;
    let primaryDeltaFt = awayDeltaFt;
    let primaryCampusFt = awayCampusFt;
    let otherTeam = homeTeam;
    let otherDeltaFt = homeDeltaFt;
    let bothClimbing = false;

    if (isNeutral) {
        if (isDesc) {
            if (homeDeltaFt < awayDeltaFt) {
                primaryTeam = homeTeam; primaryDeltaFt = homeDeltaFt; primaryCampusFt = homeCampusFt;
                otherTeam = awayTeam; otherDeltaFt = awayDeltaFt;
            }
        } else {
            if (awayDeltaFt >= 1300 && homeDeltaFt >= 1300) bothClimbing = true;
            if (homeDeltaFt > awayDeltaFt) {
                primaryTeam = homeTeam; primaryDeltaFt = homeDeltaFt; primaryCampusFt = homeCampusFt;
                otherTeam = awayTeam; otherDeltaFt = awayDeltaFt;
            }
        }
    }

    return {
        isNeutral: Boolean(isNeutral),
        venueName: String(venueName || "").trim(),
        venueFt,
        zone: Number(em.zoneNumber || 1),
        direction: em.direction || "ASCENT",
        isDesc,
        awayTeam, homeTeam,
        awayCampusFt, homeCampusFt,
        awayDeltaFt, homeDeltaFt,
        primaryTeam, primaryDeltaFt, primaryCampusFt,
        otherTeam, otherDeltaFt,
        bothClimbing
    };
}

function computeWeatherImpact(envPayload, m7, elevObj, ctx = {}) {
    const isDome = Boolean(envPayload && envPayload.is_dome);
    const tempF = isDome ? 72 : Number(envPayload.temperature_f !== undefined ? envPayload.temperature_f : 58);
    const windMph = isDome ? 0 : Number(envPayload.wind_mph !== undefined ? envPayload.wind_mph : 5);
    const rho = Number((m7 && m7.airDensityRho) || 1.225);
    const fgShift = Number((m7 && m7.fgRangeShiftYards) || 0);
    const zone = Number((elevObj && elevObj.zoneNumber) || 1);
    const elevFt = Math.round(Number((envPayload && envPayload.elevation_m) || 0) * 3.28084);
    const venueTag = ctx.venueName ? `${ctx.venueName} (${elevFt.toLocaleString()} ft)` : `${elevFt.toLocaleString()} ft`;

    if (isDome) {
        const domePlace = ctx.venueName ? `${ctx.venueName} — ` : "";
        return {
            score: 3.5,
            isEdge: false,
            summary: `${domePlace}Controlled 72°F dome air (ρ ${rho}) removes wind friction and adds +${Math.abs(fgShift).toFixed(1)} yds FG carry.`
        };
    }

    const effWind = (envPayload && envPayload.eff_wind_mph !== undefined && envPayload.eff_wind_mph !== null)
        ? Number(envPayload.eff_wind_mph)
        : windMph;
    const precipMm = Math.max(0, Number((envPayload && (envPayload.precipitation || envPayload.rain)) || 0));
    const snowCm = Math.max(0, Number((envPayload && envPayload.snowfall) || 0));
    const effPrecip = precipMm + (1.5 * snowCm);
    const rawWxBadges = Array.isArray(envPayload && envPayload.weather_badges) ? envPayload.weather_badges : [];
    const isHeavyStorm = Boolean(envPayload && envPayload.heavy_storm) || effPrecip >= 2.3;
    const smoothDragAbs = Math.abs(Number((envPayload && envPayload.smooth_wind_drag) || 0));

    let score = 0;
    score += Math.min(4.8, Math.max(0, (effWind - 6) * 0.38));
    score += Math.min(2.6, Math.max(0, (46 - tempF) * 0.14));
    score += Math.min(2.4, Math.abs(rho - 1.225) * 35.0);
    if (effPrecip > 0.05) {
        score += Math.min(4.2, 1.5 + 1.15 * Math.pow(effPrecip, 0.65));
    } else if (rawWxBadges.includes("SNOW")) {
        score += 3.0;
    } else if (rawWxBadges.includes("RAIN")) {
        score += 2.2;
    }
    if (isHeavyStorm) {
        score = Math.max(score, 7.8);
    }
    if (smoothDragAbs >= 1.0) {
        score = Math.max(score, Math.min(9.6, smoothDragAbs * 2.0));
    }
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
    const alt = resolveFootballAltitudeAttribution(
        envPayload, ctx.circPayload || {}, elevObj,
        ctx.awayTeam || "Road team", ctx.homeTeam || "Home team",
        Boolean(ctx.neutralSite || (envPayload && envPayload.neutral_site)),
        ctx.venueName || ""
    );

    let summary = "";
    if (zone >= 7 && isAscent) {
        if (alt.bothClimbing) {
            summary = `Zone ${zone} ASCENT at ${venueTag}: both ${alt.awayTeam} (+${alt.awayDeltaFt.toLocaleString()} ft) & ${alt.homeTeam} (+${alt.homeDeltaFt.toLocaleString()} ft) climb into thin mountain air — triggers 4Q hypoxic stamina drag.`;
        } else {
            const otherPart = alt.isNeutral ? ` (${alt.otherTeam} ${alt.otherDeltaFt >= 0 ? "+" : ""}${alt.otherDeltaFt.toLocaleString()} ft)` : "";
            summary = `Zone ${zone} ASCENT at ${venueTag}: ${alt.primaryTeam} climbs +${Math.abs(alt.primaryDeltaFt).toLocaleString()} ft${otherPart} — triggers mountain air & 4Q hypoxic stamina drag on ${alt.primaryTeam}.`;
        }
    } else if (zone >= 7 && !isAscent) {
        const otherPart = alt.isNeutral ? ` (${alt.otherTeam} ${alt.otherDeltaFt >= 0 ? "+" : ""}${alt.otherDeltaFt.toLocaleString()} ft)` : "";
        summary = `Zone ${zone} DESCENT at ${venueTag}: ${alt.primaryTeam} drops ${Math.abs(alt.primaryDeltaFt).toLocaleString()} ft from ${alt.primaryCampusFt.toLocaleString()} ft${otherPart} — gives ${alt.primaryTeam} a 1Q oxygen burst with zero mountain hypoxia drag.`;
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
    if (env.is_dome) return `<span class="weather-pill">Dome 72°F</span>`;

    const pills = [];
    const badges = (gameRecord.weatherImpact && Array.isArray(gameRecord.weatherImpact.badges))
        ? gameRecord.weatherImpact.badges
        : (Array.isArray(env.weather_badges) ? env.weather_badges : []);

    if (em.zoneNumber >= 7) {
        const alt = resolveFootballAltitudeAttribution(env, gameRecord.circPayload || {}, em, gameRecord.awayTeam, gameRecord.homeTeam, gameRecord.neutralSite, gameRecord.venueName);
        if (em.direction === "DESCENT") {
            pills.push(`<span class="weather-pill">${alt.primaryTeam} ↓-${Math.abs(alt.primaryDeltaFt).toLocaleString()}ft Z${em.zoneNumber}</span>`);
        } else {
            const climbTag = alt.isNeutral ? (alt.bothClimbing ? " (BOTH ↑)" : ` (${alt.primaryTeam} ↑)`) : "";
            pills.push(`<span class="weather-pill edge">${alt.venueFt.toLocaleString()}ft Z${em.zoneNumber}${climbTag}</span>`);
        }
    }
    if (badges.includes("SNOW")) pills.push(`<span class="weather-pill snow">Snow</span>`);
    if (badges.includes("RAIN")) pills.push(`<span class="weather-pill rain">Rain</span>`);

    const tempDisp = env.temperature_f !== undefined ? `${Math.round(env.temperature_f)}°F` : "--°F";
    const windDisp = `${Math.round(gameRecord.windMph || 0)}mph`;
    const gusts = Number(env.wind_gusts_mph || 0);
    const hasFreeze = badges.includes("FREEZE");
    const hasWind = badges.includes("WIND");

    if (hasFreeze && hasWind) {
        pills.push(`<span class="weather-pill freeze">${tempDisp}</span>`);
        pills.push(`<span class="weather-pill wind">${windDisp}${gusts >= 20 ? ` (G${Math.round(gusts)})` : ""}</span>`);
    } else if (hasFreeze) {
        pills.push(`<span class="weather-pill freeze">${tempDisp} · ${windDisp}</span>`);
    } else if (hasWind) {
        pills.push(`<span class="weather-pill wind">${tempDisp} · ${windDisp}${gusts >= 20 ? ` (G${Math.round(gusts)})` : ""}</span>`);
    } else {
        const edgeCls = gameRecord.weatherImpact && gameRecord.weatherImpact.isEdge ? "edge" : "";
        pills.push(`<span class="weather-pill ${edgeCls}">${tempDisp} · ${windDisp}</span>`);
    }
    const wxTipKey = registerTipHTML(`wx_${gameRecord.gameId}`, buildM7WeatherTipHTML(gameRecord));
    return `<span class="has-tip" data-tip-key="${wxTipKey}" style="display:inline-flex; align-items:center; gap:5px; flex-wrap:wrap;">${pills.join(" ")}</span>`;
}

function renderLockSpanHTML(text = "Balls Deep [LOCKED]") {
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

    const isTouchOnly = () => Boolean(window.matchMedia && window.matchMedia("(hover: none)").matches);

    document.addEventListener("mouseover", (e) => {
        if (isTouchOnly()) return;
        if (!e.target || typeof e.target.closest !== "function") return;
        const tipTarget = e.target.closest("[data-tip-key]");
        if (tipTarget) {
            if (tipTarget !== _activeTipEl) showDixPixPopover(tipTarget);
        } else if (_activeTipEl) {
            hideDixPixPopover();
        }
    });

    document.addEventListener("mouseout", (e) => {
        if (isTouchOnly() || !_activeTipEl) return;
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
            e.stopPropagation();
            if (_activeTipEl === tipTarget) hideDixPixPopover();
            else showDixPixPopover(tipTarget);
            return;
        }
        hideDixPixPopover();
    });

    window.addEventListener("scroll", hideDixPixPopover, true);
    window.addEventListener("resize", hideDixPixPopover);
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
            hideDixPixPopover();
            if (typeof window.closeAllOverlays === "function") window.closeAllOverlays();
        }
    });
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
        const _kTotD = Number((vm.unit_breakdown && vm.unit_breakdown.kicker_tot_delta) || (vm.ncaa_breakdown && vm.ncaa_breakdown.kicker_tot_delta) || 0);
        if (Math.abs(_kTotD) >= 0.05) {
            rows.push(_popRow("Kicker P3 Net Total Δ", `${fmtSigned(_kTotD, 2)} pts (k=0.2391 Fib)`, _kTotD < 0 ? "var(--red)" : "var(--emerald)"));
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
        if (ub.ol_trench_home_edge !== undefined && Math.abs(ub.ol_trench_home_edge) >= 0.05) {
            rows.push(_popRow("Live OL Trench Injuries", `${g.homeTeam} ${fmtSigned(ub.ol_trench_home_edge, 2)} pts`, "var(--red)"));
        }
        if (ub.nfl_regime) {
            const b0g = vm.b0_gap !== undefined ? `B0 ${Number(vm.b0_gap).toFixed(1)}` : "";
            const c4g = vm.c4_gap !== undefined ? `C4 ${Number(vm.c4_gap).toFixed(1)}` : "";
            const dualTxt = (b0g && c4g) ? ` (${b0g} / ${c4g}${vm.dual_core_agree ? " ✓" : ""})` : "";
            const _nflVerLbl = String(vm.engine_version || "").startsWith("v253.2") ? "NFL v253.2 Regime" : "NFL Regime";
            rows.push(_popRow(_nflVerLbl, `${ub.nfl_regime}${dualTxt}`, "var(--cyan)"));
        }
        if (ub.has_roster_cliff) {
            rows.push(_popRow("All-Pos 3-Path Fib5", "Active Roster Cliff Detected", "var(--gold)"));
        }
        if (ub.wr_cb_clean_edge !== undefined && Math.abs(ub.wr_cb_clean_edge) >= 0.05) {
            rows.push(_popRow("WR / CB Clean Injuries", `${g.homeTeam} ${fmtSigned(ub.wr_cb_clean_edge, 2)} pts`, "var(--gold)"));
        }
        if (ub.ret_vs_cov_pts !== undefined && Math.abs(ub.ret_vs_cov_pts) >= 0.05) {
            rows.push(_popRow("KR/PR Return vs Cov", `${g.homeTeam} ${fmtSigned(ub.ret_vs_cov_pts, 2)} pts`, "var(--cyan)"));
        }
        if (ub.dome_cold_edge_pts !== undefined && Math.abs(ub.dome_cold_edge_pts) >= 0.05) {
            rows.push(_popRow("Dome-Team Cold/Wind", `${g.homeTeam} ${fmtSigned(ub.dome_cold_edge_pts, 2)} pts`, "var(--emerald)"));
        }
        if (ub.flip_1sc_havoc_pts !== undefined && Math.abs(ub.flip_1sc_havoc_pts) >= 0.05) {
            rows.push(_popRow("Flipped 4Q-TO/Havoc Fade", `${g.homeTeam} ${fmtSigned(ub.flip_1sc_havoc_pts, 2)} pts`));
        } else if (ub.m12_turnover_pts !== undefined && Math.abs(ub.m12_turnover_pts) >= 0.05) {
            rows.push(_popRow("M12 1H/2H Turnovers", `${g.homeTeam} ${fmtSigned(ub.m12_turnover_pts, 2)} pts`));
        }
        if (ub.td_conv_fade_pts !== undefined && Math.abs(ub.td_conv_fade_pts) >= 0.05) {
            rows.push(_popRow("3rd-Down Luck Fade", `${g.homeTeam} ${fmtSigned(ub.td_conv_fade_pts, 2)} pts`));
        }
        if (ub.rest_home_pts !== undefined && Math.abs(ub.rest_home_pts) >= 0.05) {
            rows.push(_popRow("Rest Differential", `${g.homeTeam} ${fmtSigned(ub.rest_home_pts, 2)} pts`));
        }
        if (ub.qb_home_edge !== undefined && Math.abs(ub.qb_home_edge) >= 0.05) {
            rows.push(_popRow("3-Path QB Delta", `${g.homeTeam} ${fmtSigned(ub.qb_home_edge, 2)} pts`, "var(--gold)"));
        }
        if (ub.ret_vs_cov_pts === undefined && ub.st_home_edge !== undefined && Math.abs(ub.st_home_edge) >= 0.05) {
            rows.push(_popRow("Special Teams EPA", `${g.homeTeam} ${fmtSigned(ub.st_home_edge, 2)} pts`));
        }
        if (ub.kicker_home_edge !== undefined && Math.abs(ub.kicker_home_edge) >= 0.05) {
            rows.push(_popRow("Kicker P3 Net Δ (Fib)", `${g.homeTeam} ${fmtSigned(ub.kicker_home_edge, 2)} sp / ${fmtSigned(ub.kicker_tot_delta || 0, 2)} tot`, "var(--red)"));
        }
        if (at.qb_starter || ht.qb_starter) {
            rows.push(_popRow("QB1 (Rank / 1–100)", `${fmtQbShort(g.awayTeam, at)} | ${fmtQbShort(g.homeTeam, ht)}`));
        }
    } else {
        // NCAA v1.0 Isolated Core (C4 Pure Physics + C8 Residual + Trench/ST + Blue-Chip Fib5) with v250 fallback
        const nb = vm.ncaa_breakdown || {};
        const isV1Ncaa = Boolean(String(vm.engine_version || "").startsWith("v1.") || nb.c4_pure_fair_home !== undefined);
        const edgePts = (p.marketType === "moneyline")
            ? Math.abs(p.projectedMean).toFixed(1)
            : Math.abs(p.baseLine - p.projectedMean).toFixed(1);
        whyTxt = p.marketType === "moneyline"
            ? `${isV1Ncaa ? "NCAA v1.0 (C4/C8)" : "15-Pass Ridge"} projects <strong>${p.pickTeamCode}</strong> at <strong>${p.activeModelPct.toFixed(1)}%</strong> outright win prob (fair margin ${fmtSigned(p.projectedMean, 1)}).`
            : `${isV1Ncaa ? "NCAA v1.0 (C4 Pure Physics + C8 Residual)" : "15-Pass Ridge"} makes <strong>${p.pickTeamCode} ${fmtSigned(p.projectedMean, 1)}</strong> vs Vegas <strong>${p.lineDisplay}</strong> (${edgePts} pt edge).`;

        if (isV1Ncaa && nb.ncaa_regime) {
            const c4g = vm.c4_gap !== undefined ? `C4 ${Number(vm.c4_gap).toFixed(1)}` : "";
            const c8g = vm.c8_gap !== undefined ? `C8 ${Number(vm.c8_gap).toFixed(1)}` : "";
            const dTxt = (c4g && c8g) ? ` (${c4g} / ${c8g}${vm.dual_core_agree ? " ✓" : ""})` : "";
            rows.push(_popRow("NCAA v1.0 Regime", `${nb.ncaa_regime}${dTxt}`, "var(--cyan)"));
        }
        if (at.power_pts !== undefined && ht.power_pts !== undefined) {
            const aRk = at.epa_rank ? ` #${at.epa_rank}` : "";
            const hRk = ht.epa_rank ? ` #${ht.epa_rank}` : "";
            rows.push(_popRow("15-Pass Ridge Power", `${g.awayTeam}${aRk} (${fmtSigned(at.power_pts, 1)}) vs ${g.homeTeam}${hRk} (${fmtSigned(ht.power_pts, 1)})`));
        }
        if (nb.l4_form_home_pts !== undefined && Math.abs(nb.l4_form_home_pts) >= 0.15) {
            rows.push(_popRow("L4 Opp-Adj Team Form", `${g.homeTeam} ${fmtSigned(nb.l4_form_home_pts, 2)} pts`, "var(--cyan)"));
        }
        if (nb.low_tot_comp_mult !== undefined && Number(nb.low_tot_comp_mult) < 0.99) {
            rows.push(_popRow("Low-Total Compression", `${Number(nb.low_tot_comp_mult).toFixed(2)}x (${nb.avg_matchup_pace || "--"} pace)`, "var(--gold)"));
        }
        if (nb.trench_st_home_pts !== undefined && Math.abs(nb.trench_st_home_pts) >= 0.05) {
            rows.push(_popRow("Trench + ST EPA", `${g.homeTeam} ${fmtSigned(nb.trench_st_home_pts, 2)} pts`, "var(--emerald)"));
        }
        if (nb.talent_prior_home_pts !== undefined && Math.abs(nb.talent_prior_home_pts) >= 0.05) {
            rows.push(_popRow("Talent / Ret Prior", `${g.homeTeam} ${fmtSigned(nb.talent_prior_home_pts, 2)} / ${fmtSigned(nb.returning_prior_home_pts || 0, 2)} pts`));
        }
        if (nb.verified_roster_home_pts !== undefined && Math.abs(nb.verified_roster_home_pts) >= 0.05) {
            rows.push(_popRow("3-Path Fib5 Roster", `${g.homeTeam} ${fmtSigned(nb.verified_roster_home_pts, 2)} pts`, "var(--gold)"));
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
    if (AppState.activeMode !== "tip" && Array.isArray(g.portalOptouts) && g.portalOptouts.length > 0) {
        rows.push(_popRow("Auto Portal/Opt-Out", g.portalOptouts[0], "var(--gold)"));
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
        ...(g.venueName ? [_popRow(g.neutralSite ? "Neutral Stadium" : "Stadium", `${g.venueName} (${Math.round(Number(env.elevation_m || 0) * 3.28084).toLocaleString()} ft)`)] : []),
        _popRow("Kickoff Forecast", isDome ? "Indoor Dome (72°F · 0 mph)" : `${Math.round(env.temperature_f || 54)}°F · ${Math.round(env.wind_mph || 0)} mph${gusts > 0 ? ` (G${Math.round(gusts)})` : ""}`),
        _popRow("Effective Field Wind", isDome ? "0.0 mph" : `${effW.toFixed(1)} mph${sh < 0.99 ? ` (${Math.round(sh * 100)}% canopy shelter)` : ""}`),
        _popRow("Air Density (ρ)", `${m7.airDensityRho || 1.225} kg/m³ (sea lvl 1.225)`),
        _popRow("Total Weather Impact", `${fmtSigned(wxDrag, 2)} pts`, wxDrag < 0 ? "var(--cyan)" : "var(--emerald)"),
        _popRow("FG Shift / Pass Mod", `${fmtSigned(m7.fgRangeShiftYards || 0, 1)} yds / ${fmtSigned(m7.passGameModifierYards || 0, 1)} yds`)
    ];
    const wcc = env.weather_crosscheck || null;
    if (wcc && wcc.primary === "NWS+OpenMeteo") {
        rows.push(_popRow("NWS vs Open-Meteo", `NWS ${wcc.nws_temp_f}°/${wcc.nws_wind_mph}m · OM ${wcc.om_temp_f}°/${wcc.om_wind_mph}m`, "var(--cyan)"));
        if (wcc.nws_short) rows.push(_popRow("NWS Forecast", `${wcc.nws_short} (${wcc.nws_pop_pct || 0}% PoP)`));
    }
    if (g.venueCheck && g.venueCheck.status) {
        const vcCol = g.venueMismatchAlert ? "var(--red)" : "var(--emerald)";
        rows.push(_popRow("Venue Cross-Check", `${g.venueCheck.status.replace("_", " ")} (ESPN × theScore)`, vcCol));
    }
    if (g.lateWeatherShift && g.lateWeatherShiftNote) {
        rows.push(_popRow("Late Shift", g.lateWeatherShiftNote, "var(--gold)"));
    }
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
    const alt = resolveFootballAltitudeAttribution(g.envPayload || {}, g.circPayload || {}, em, g.awayTeam, g.homeTeam, g.neutralSite, g.venueName);
    const fmtDeltaFt = (v) => `${v >= 0 ? "+" : ""}${Math.round(v).toLocaleString()} ft`;
    let whyTxt = "";
    if (alt.zone >= 7) {
        if (alt.isDesc) {
            const otherNote = alt.isNeutral ? ` (${alt.otherTeam}: ${fmtDeltaFt(alt.otherDeltaFt)})` : "";
            whyTxt = `<strong>${alt.primaryTeam}</strong> is dropping <strong>${Math.abs(alt.primaryDeltaFt).toLocaleString()} ft</strong> (${alt.primaryCampusFt.toLocaleString()} ft → ${alt.venueFt.toLocaleString()} ft) down to low-altitude air — gives ${alt.primaryTeam} a 1Q oxygen burst with <strong>zero</strong> mountain hypoxia drag.${otherNote}`;
        } else if (alt.bothClimbing) {
            whyTxt = `Neutral mountain venue (${alt.venueFt.toLocaleString()} ft): both <strong>${alt.awayTeam}</strong> (${fmtDeltaFt(alt.awayDeltaFt)}) and <strong>${alt.homeTeam}</strong> (${fmtDeltaFt(alt.homeDeltaFt)}) climb into thin air — triggers 4Q hypoxic fatigue on both sides.`;
        } else {
            const otherNote = alt.isNeutral ? ` (${alt.otherTeam}: ${fmtDeltaFt(alt.otherDeltaFt)})` : "";
            whyTxt = `<strong>${alt.primaryTeam}</strong> is climbing <strong>+${Math.abs(alt.primaryDeltaFt).toLocaleString()} ft</strong> (${alt.primaryCampusFt.toLocaleString()} ft → ${alt.venueFt.toLocaleString()} ft) into thin mountain air — triggers 4Q hypoxic stamina drag on ${alt.primaryTeam} and overrides M13 hype.${otherNote}`;
        }
    } else {
        whyTxt = `Lowland / modest elevation change (${alt.primaryTeam} ${fmtDeltaFt(alt.primaryDeltaFt)}) — stays inside neutral Zones 1–6 with minimal altitude fatigue.`;
    }
    const rows = [
        _popRow(alt.isNeutral ? "Neutral Venue" : "Stadium Elevation", `${alt.venueName ? alt.venueName + " · " : ""}${alt.venueFt.toLocaleString()} ft`),
        _popRow(`${g.awayTeam} Swing`, `${alt.awayCampusFt.toLocaleString()} ft → ${alt.venueFt.toLocaleString()} ft (${fmtDeltaFt(alt.awayDeltaFt)})`),
        ...(alt.isNeutral
            ? [_popRow(`${g.homeTeam} Swing`, `${alt.homeCampusFt.toLocaleString()} ft → ${alt.venueFt.toLocaleString()} ft (${fmtDeltaFt(alt.homeDeltaFt)})`)]
            : [_popRow(`${g.homeTeam} Campus`, `${alt.homeCampusFt.toLocaleString()} ft (Home)`)]),
        _popRow("M11 Spread Impact (Ψ)", `${fmtSigned(em.psiElevPts || 0, 2)} pts`),
        _popRow("Q1–Q4 Stamina Curve", (em.qCurve || [0.382, 0.618, 1.618, 1.618]).join(" → "))
    ];
    return `
        <div class="dp-pop-head">
            <span>M11 10-ZONE ALTITUDE</span>
            <span style="color:${alt.zone >= 7 ? "var(--gold)" : "var(--text-1)"};">Zone ${alt.zone} ${alt.direction}</span>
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
        _popRow("Balls Deep Fair", AppState.activeMode === "tip" ? "Locked in Tip Mode" : (isMl ? `${p.bdModelPct.toFixed(1)}% Win` : bdStr)),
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
                : (p.isLean
                    ? "Directional model LEAN (1.0+ pt NFL / 1.75+ pt NCAA) — below standalone SMASH/Sniper threshold; monitor Wed–Fri injury reports or pair in teasers/alts."
                    : "Inside the -18.9% to +9.9% EV TEASE zone — sportsbook vig eats most of the standalone edge.")));
    const rows = [
        _popRow("Model Win Prob", `${p.activeModelPct.toFixed(1)}%`, getTierColor(p.tierBadge, p.isLean)),
        _popRow("Vegas Vig-Free Implied", `${p.vigFreePct.toFixed(1)}% (${p.baseOdds > 0 ? "+" : ""}${p.baseOdds})`),
        _popRow("Expected Value (EV)", `${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(1)}%`, getTierColor(p.tierBadge, p.isLean)),
        _popRow("Quarter-Kelly Stake", p.quarterKellyPct > 0 ? `${p.quarterKellyPct}% bankroll${p.isKellyCapped ? " (4% CAP)" : ""}` : "0.0% (No Bet)")
    ];
    return `
        <div class="dp-pop-head"><span>EXPECTED VALUE &amp; TIER</span><span>${p.isLean ? "LEAN" : p.tierBadge}</span></div>
        <div class="dp-pop-why">${tierExplain}</div>
        <div class="dp-pop-rows">${rows.join("")}</div>
    `;
}


// ==========================================
// ZERO-WEIGHT "WHY THE PICK" RECEIPT RENDERER (v1.0 — NFL / NCAAF / MEN'S CBB)
// Consumes server-generated game.why_bullets with 1:1 client fallback & live DaVinci support.
// ==========================================
function _escWhyHtml(s) {
    return String(s == null ? "" : s)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}

const _WHY_NFL_SHORT_JS = {
    ARI: "Arizona", ATL: "Atlanta", BAL: "Baltimore", BUF: "Buffalo", CAR: "Carolina", CHI: "Chicago",
    CIN: "Cincinnati", CLE: "Cleveland", DAL: "Dallas", DEN: "Denver", DET: "Detroit", GB: "Green Bay",
    HOU: "Houston", IND: "Indianapolis", JAX: "Jacksonville", KC: "Kansas City", LV: "Las Vegas",
    LAC: "the Chargers", LAR: "the Rams", MIA: "Miami", MIN: "Minnesota", NE: "New England",
    NO: "New Orleans", NYG: "the Giants", NYJ: "the Jets", PHI: "Philadelphia", PIT: "Pittsburgh",
    SF: "San Francisco", SEA: "Seattle", TB: "Tampa Bay", TEN: "Tennessee", WAS: "Washington"
};

function _whyTeamLabelJs(fullName, code, sport = "football") {
    const c = String(code || "").trim().toUpperCase();
    if (sport === "football" && _WHY_NFL_SHORT_JS[c]) return _WHY_NFL_SHORT_JS[c];
    const raw = String(fullName || "").trim();
    if (!raw || raw.toUpperCase() === c) return c || "This team";
    const parts = raw.split(/\s+/);
    const school = (parts.length >= 2) ? parts.slice(0, -1).join(" ") : raw;
    if (/[A-Z]/.test(school) && /[a-z]/.test(school)) return school;
    return school.replace(/\b\w/g, ch => ch.toUpperCase());
}

function _whyCapJs(s) {
    const str = String(s || "").trim();
    return str ? (str[0].toUpperCase() + str.slice(1)) : "";
}

function _whyPossJs(name) {
    const s = String(name || "").trim();
    if (!s) return "their";
    return s.toLowerCase().endsWith("s") ? `${s}'` : `${s}'s`;
}

function buildClientWhyPayload(p, sport = "football") {
    if (!p || !p.gameRecord) return null;
    const g = p.gameRecord;
    const mk = String(p.marketType || "spread").toLowerCase();
    // v274.12 ISOLATED DAVINCI: Why bullets always explain the true Tip/Balls Deep model pick; custom script lives in DaVinci Studio
    const isCustomDv = false;

    // 1. Prefer server-generated human why_bullets when available and not overridden by custom DaVinci sliders
    const srvMap = g.whyBullets || null;
    if (!isCustomDv && srvMap && srvMap[mk] && Array.isArray(srvMap[mk].bullets) && srvMap[mk].bullets.length > 0) {
        return srvMap[mk];
    }

    // 2. Plain-English client fallback (matches why_engine.py v1.1 & reacts live to DaVinci sliders)
    const bullets = [];
    const ht = g.homeTel || {};
    const at = g.awayTel || {};
    const vm = g.v250Model || {};
    const env = g.envPayload || {};
    const tier = String(p.tierBadge || p.tipBadge || "TOO_CLOSE").toUpperCase();
    const hLbl = _whyTeamLabelJs(g.homeFullName, g.homeTeam, sport);
    const aLbl = _whyTeamLabelJs(g.awayFullName, g.awayTeam, sport);
    const isHomePick = (mk === "spread") ? Boolean(p.isHomeSpread) : (p.pickTeamCode === g.homeTeam);
    const pickLbl = isHomePick ? hLbl : aLbl;
    const oppLbl = isHomePick ? aLbl : hLbl;
    const pTel = isHomePick ? ht : at;
    const oTel = isHomePick ? at : ht;
    const vLine = Number(p.baseLine || 0);
    const projVal = Number(p.projectedMean !== undefined ? p.projectedMean : vLine);
    const dirWord = (projVal < vLine) ? "Under" : "Over";

    let mode = "pick";
    let headline = `Our read on ${p.shortTitle}`;

    if (tier === "DIVERGENCE" || p.divergenceQuarantined) {
        mode = "warn";
        headline = (mk === "total") ? `Hold off on the ${dirWord} ${vLine.toFixed(1)} for now` : `Hold off on ${pickLbl} ${fmtSigned(vLine, 1)} for now`;
        const gapTxt = (mk === "moneyline") ? "" : ` (${Math.abs(vLine - projVal).toFixed(1)} pts off Vegas)`;
        bullets.push({
            tag: "Check the news first",
            text: `Our number disagrees sharply with the sportsbooks${gapTxt}. Double-check late injury, QB, or lineup news before jumping in.`,
            tone: "gold"
        });
    } else if (tier === "PASS" || p.gatekeeperBlocked) {
        mode = "pass";
        headline = (mk === "total") ? `Why we're skipping the ${dirWord} ${vLine.toFixed(1)}` : `Why we're passing on ${pickLbl} ${fmtSigned(vLine, 1)}`;
    } else if (isCustomDv) {
        headline = `Your DaVinci script: ${p.shortTitle}`;
    } else if (tier === "SMASH") {
        headline = (mk === "total") ? `Why we like the ${dirWord} ${vLine.toFixed(1)}` : `Why we like ${pickLbl} ${fmtSigned(vLine, 1)}`;
    } else {
        headline = (mk === "total") ? `Slight lean to the ${dirWord} ${vLine.toFixed(1)}` : `Slight lean to ${pickLbl} ${fmtSigned(vLine, 1)}`;
    }

    if (sport === "ncaab") {
        if (mk === "total") {
            const gap = Math.abs(projVal - vLine).toFixed(1);
            const poss = Number((g.m9Base && g.m9Base.projectedPossessions) || vm.proj_poss || 68.0);
            const feel = poss <= 66.0 ? "deliberate, half-court" : (poss >= 71.5 ? "fast, up-and-down" : "moderate");
            bullets.push({
                tag: "Pace of play",
                text: `We see this finishing closer to ${projVal.toFixed(1)} than the ${vLine.toFixed(1)} on the board (${gap} pts ${projVal < vLine ? "lower" : "higher"}). Expect a ${feel} game (~${poss.toFixed(0)} possessions).`,
                tone: tier === "SMASH" ? "emerald" : "cyan"
            });
            if (at.ftr !== undefined && ht.ftr !== undefined) {
                const avgFtr = (Number(at.ftr) + Number(ht.ftr)) / 2;
                const whistle = avgFtr <= 31 ? "don't get to the foul line much" : (avgFtr >= 36.5 ? "live at the free-throw line" : "draw an average number of fouls");
                bullets.push({
                    tag: "Whistles & defense",
                    text: `These teams ${whistle} (${avgFtr.toFixed(0)}% free-throw rate), while allowing ${Number(at.adj_d || 104).toFixed(0)} (${aLbl}) and ${Number(ht.adj_d || 104).toFixed(0)} (${hLbl}) per 100 trips.`,
                    tone: "neutral"
                });
            }
            if (g.arenaImpact && g.arenaImpact.summary) {
                bullets.push({ tag: "Gym & travel", text: g.arenaImpact.summary, tone: g.arenaImpact.isEdge ? "gold" : "neutral" });
            }
        } else {
            if (pTel.adj_o !== undefined && oTel.adj_o !== undefined) {
                const pNet = Number(pTel.net_rtg || 0);
                const oNet = Number(oTel.net_rtg || 0);
                const stkTxt = (vLine > 0 && pNet < oNet)
                    ? `${_whyCapJs(oppLbl)} is the stronger team on paper, just not by ${vLine.toFixed(1)} points — ${pickLbl} plays well enough on both ends (${fmtSigned(pNet, 1)} vs. ${fmtSigned(oNet, 1)} per 100 trips) to stay inside this number.`
                    : `${_whyCapJs(pickLbl)}${pTel.power_rank ? ` (#${pTel.power_rank} nationally)` : ""} has been the better two-way team — outscoring opponents by ${fmtSigned(pNet, 1)} per 100 trips vs. ${oppLbl} at ${fmtSigned(oNet, 1)}.`;
                bullets.push({ tag: "How they stack up", text: stkTxt, tone: tier === "SMASH" ? "emerald" : "cyan" });
            }
            const pCft = Number(pTel.clutch_ft_pct || pTel.ft_pct || 0);
            const oCft = Number(oTel.clutch_ft_pct || oTel.ft_pct || 0);
            if (pCft > 0 && oCft > 0) {
                bullets.push({
                    tag: "Free throws down the stretch",
                    text: `If this comes down to the final minutes, ${pickLbl} shoots ${pCft.toFixed(0)}% at the free-throw line compared to ${oCft.toFixed(0)}% for ${oppLbl}.`,
                    tone: (pCft - oCft >= 2.5) ? "emerald" : "neutral"
                });
            }
            if (g.arenaImpact && g.arenaImpact.isEdge && g.arenaImpact.summary) {
                bullets.push({ tag: "Spot to know", text: g.arenaImpact.summary, tone: "gold" });
            }
        }
    } else {
        const signM = isHomePick ? 1 : -1;
        if (mk === "total") {
            if (ht.adj_off_ppg !== undefined && at.adj_off_ppg !== undefined) {
                const paceTxt = (ht.pace_pg && at.pace_pg) ? ` at ~${((Number(ht.pace_pg) + Number(at.pace_pg)) / 2).toFixed(0)} plays each` : "";
                bullets.push({
                    tag: "How this game scores",
                    text: `We see this finishing closer to ${projVal.toFixed(1)} than the ${vLine.toFixed(1)} on the board. ${aLbl} (${Number(at.adj_off_ppg).toFixed(1)} PPG) and ${hLbl} (${Number(ht.adj_off_ppg).toFixed(1)} PPG) face defenses allowing ${Number(at.adj_def_ppg).toFixed(1)} and ${Number(ht.adj_def_ppg).toFixed(1)}${paceTxt}.`,
                    tone: tier === "SMASH" ? "emerald" : "cyan"
                });
            }
            if (g.weatherImpact && g.weatherImpact.summary) {
                bullets.push({ tag: env.is_dome ? "Fast track indoors" : "Weather at kickoff", text: g.weatherImpact.summary, tone: g.weatherImpact.isEdge ? "cyan" : "neutral" });
            }
        } else {
            if (g.league === "NFL" && vm.unit_breakdown) {
                const ub = vm.unit_breakdown;
                const cands = [
                    [Number(ub.wr_te_rb_vs_sec_pts || 0) * signM, "Mismatch through the air", `${_whyCapJs(_whyPossJs(pickLbl))} receivers have a real edge against ${_whyPossJs(oppLbl)} secondary`],
                    [Number(ub.run_trench_fit_pts || 0) * signM, "Winning the ground game", `${_whyCapJs(pickLbl)} has the stronger run-blocking matchup up front`],
                    [Number(ub.pass_trench_linear_pts || 0) * signM, "Protection up front", `${_whyCapJs(_whyPossJs(pickLbl))} offensive line should keep the pocket clean`],
                    [Number(ub.dome_cold_edge_pts || 0) * signM, "Dome team in the cold", `${_whyCapJs(oppLbl)} is an indoor team traveling into cold, windy football`],
                    [Number(ub.td_conv_fade_pts || 0) * signM, "Luck due to cool off", `${_whyCapJs(oppLbl)} has been riding unsustainable 3rd-down luck`],
                    [Number(ub.flip_1sc_havoc_pts || 0) * signM, "Fluky bounces fading", `${_whyCapJs(_whyPossJs(oppLbl))} recent record is propped up by turnovers that rarely repeat`],
                    [Number(ub.qb_home_edge || 0) * signM, "Advantage at quarterback", `${_whyCapJs(pickLbl)} brings the steadier quarterback play into this spot`]
                ].filter(x => x[0] >= 0.35).sort((a, b) => b[0] - a[0]);
                if (cands.length > 0) {
                    bullets.push({
                        tag: cands[0][1],
                        text: `${cands[0][2]} — worth about +${cands[0][0].toFixed(1)} points on the spread.`,
                        tone: "emerald"
                    });
                }
            }
            if (pTel.adj_off_ppg !== undefined && oTel.adj_off_ppg !== undefined) {
                bullets.push({
                    tag: "How they stack up",
                    text: `Adjusted for who they've played, ${pickLbl} scores ${Number(pTel.adj_off_ppg).toFixed(1)} a game and gives up ${Number(pTel.adj_def_ppg).toFixed(1)}, while ${oppLbl} sits at ${Number(oTel.adj_off_ppg).toFixed(1)} for and ${Number(oTel.adj_def_ppg).toFixed(1)} allowed.`,
                    tone: "cyan"
                });
            }
            if (Array.isArray(g.portalOptouts) && g.portalOptouts.length > 0) {
                const cleanP = String(g.portalOptouts[0] || "").replace(/^([A-Z0-9&]{2,5}:\s*)?Auto:\s*/i, "").replace(/\s*\[[^\]]+\]/g, "").trim();
                bullets.push({ tag: "Bowl roster watch", text: `${cleanP} — already baked into our number.`, tone: "gold" });
            } else if (pTel.qb_starter && oTel.qb_starter && pTel.qb_starter !== "Unknown" && oTel.qb_starter !== "Unknown") {
                const pQb = `${pTel.qb_starter}${pTel.qb_rank ? ` (#${pTel.qb_rank})` : ""}`;
                const oQb = `${oTel.qb_starter}${oTel.qb_rank ? ` (#${oTel.qb_rank})` : ""}`;
                bullets.push({ tag: "Under center", text: `You're backing ${pQb} against ${oQb}.`, tone: "neutral" });
            } else if (g.neutralSite) {
                bullets.push({ tag: "Neutral field", text: `With this game on a neutral field${g.venueName ? ` at ${g.venueName}` : ""}, neither side gets a true home-crowd boost.`, tone: "neutral" });
            }
        }
    }

    if (bullets.length === 0) return null;
    return { headline, mode, bullets: bullets.slice(0, 3) };
}

function renderWhyPickBoxHTML(p, sport = "football") {
    if (AppState.activeMode === "tip") {
        return `
            <div class="bd-panel locked" style="padding:13px 14px; text-align:left; display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap;">
                <div style="min-width:200px; flex:1;">
                    <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--gold); letter-spacing:0.04em; margin-bottom:3px;">WHY THE PICK [LOCKED — BALLS DEEP]</div>
                    <div style="font-size:11.5px; color:var(--text-2); line-height:1.45;">Unlock Balls Deep to see the plain-English matchup breakdown, trench/pace drivers &amp; injury receipts behind this pick.</div>
                </div>
                <button type="button" class="primary-btn gold" style="width:auto; padding:7px 12px; font-size:11.5px; white-space:nowrap;" onclick="window.unlockBallsDeepMode(event)">Unlock Balls Deep</button>
            </div>
        `;
    }
    const payload = buildClientWhyPayload(p, sport);
    if (!payload || !Array.isArray(payload.bullets) || payload.bullets.length === 0) return "";
    const modeCls = payload.mode === "warn" ? "is-warn" : (payload.mode === "pass" ? "is-pass" : "is-pick");
    const itemsHTML = payload.bullets.slice(0, 3).map(b => {
        const tone = String(b.tone || "neutral");
        const tagCls = tone === "emerald" ? "t-em" : (tone === "cyan" ? "t-cy" : (tone === "gold" ? "t-gd" : (tone === "red" ? "t-rd" : "t-nt")));
        return `
            <li class="why-pick-item">
                <span class="why-tag ${tagCls}">${_escWhyHtml(b.tag || "Why")}</span>
                <span class="why-txt">${_escWhyHtml(b.text || "")}</span>
            </li>
        `;
    }).join("");
    return `
        <div class="why-pick-box ${modeCls}">
            <div class="why-pick-head">
                <span>${_escWhyHtml(payload.headline || "Why we like this spot")}</span>
                <span class="why-pick-sub">PLAIN ENGLISH</span>
            </div>
            <ul class="why-pick-list">${itemsHTML}</ul>
        </div>
    `;
}

function renderWhyPopupBulletsHTML(payload) {
    if (!payload || !Array.isArray(payload.bullets) || !payload.bullets.length) return "";
    const items = payload.bullets.slice(0, 3).map(b => {
        const tc = b.tone === "emerald" ? "t-em" : (b.tone === "cyan" ? "t-cy" : (b.tone === "gold" ? "t-gd" : (b.tone === "red" ? "t-rd" : "t-nt")));
        return `<div class="dp-pop-why-item"><span class="dp-pop-why-tag ${tc}">${_escWhyHtml(b.tag || "Key Read")}:</span> ${_escWhyHtml(b.text || "")}</div>`;
    }).join("");
    return `<div class="dp-pop-why-list">${items}</div>`;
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
            if (nb.c4_pure_fair_home !== undefined && nb.c8_residual_fair_home !== undefined) {
                rows.push(_popRow("NCAA v1.0 (C4 / C8)", `C4 ${fmtSigned(nb.c4_pure_fair_home, 1)} / C8 ${fmtSigned(nb.c8_residual_fair_home, 1)}`, "var(--cyan)"));
            }
            if (Math.abs(nb.trench_st_home_pts || 0) >= 0.1) rows.push(_popRow("Trench + ST EPA", `${g.homeTeam} ${fmtSigned(nb.trench_st_home_pts, 1)} pts`, "var(--emerald)"));
            else if (Math.abs(nb.qb_havoc_home_pts || 0) >= 0.1) rows.push(_popRow("QB-vs-Havoc", `${g.homeTeam} ${fmtSigned(nb.qb_havoc_home_pts, 1)} pts`, "var(--cyan)"));
            if (AppState.activeMode !== "tip" && Array.isArray(g.portalOptouts) && g.portalOptouts.length > 0) rows.push(_popRow("Portal/Opt-Out", g.portalOptouts[0], "var(--gold)"));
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
        if (p.isUpsetMlPick) rows.push(_popRow("Spot", p.isDiamond ? (p.convLabel || "Diamond Raw Dog Call") : "Raw Dog Outright Call", "var(--gold)"));
        if (p.isFavAnchor) rows.push(_popRow("Parlay Anchor", formatAnchorVehiclesFull(p.anchorVehicles), "var(--cyan)"));
    }
    rows.push(_popRow("Win% · EV%", `${p.activeModelPct.toFixed(1)}% · ${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(1)}%`, getTierColor(p.tierBadge, p.isLean)));
    const _whyUnlockedFb = (AppState.activeMode !== "tip");
    const _whyTop = _whyUnlockedFb ? buildClientWhyPayload(p, "football") : null;
    const _whyLeadHTML = _whyUnlockedFb
        ? renderWhyPopupBulletsHTML(_whyTop)
        : `<div class="dp-pop-why" style="color:var(--gold); font-family:var(--font-mono); font-size:10.5px; margin-bottom:6px;">WHY THE PICK: Balls Deep [LOCKED] — switch to Balls Deep for the full plain-English read.</div>`;
    return `
        <div class="dp-pop-head"><span>WHY ${p.shortTitle}?</span><span>${p.isLean ? "LEAN" : p.tierBadge}</span></div>
        ${_whyLeadHTML}
        <div class="dp-pop-rows" style="${_whyLeadHTML ? "" : "border-top:none; padding-top:0;"}">${rows.join("")}</div>
        <div class="mono" style="font-size:9.5px; color:var(--text-3); margin-top:7px;">Click card for full Research Inspector breakdown →</div>
    `;
}

// ==========================================
// LIFECYCLE & LIVE POLLING
// ==========================================
document.addEventListener("DOMContentLoaded", () => {
    document.body.setAttribute("data-sport", AppState.activeSport || "football");
    initDixPixPopovers();
    initPicksBadgeClickPopups();
    bindUIControls();
    syncModeButtonsUI();
    pollDataFeed();
    syncEspnLiveScores(true);
    startAdaptiveLiveLoop();
    setInterval(() => {
        if (!document.hidden && AppState.activeSport === "football") pollDataFeed();
    }, 60000);
    document.addEventListener("visibilitychange", () => {
        if (document.hidden) return;
        if (AppState.activeSport === "ncaab") {
            pollHoopsDataFeed();
            syncEspnHoopsLiveScores(true);
            syncSelectedLivePbp(true);
            syncAllLiveBoardScores(true);
            syncLiveOddsForActiveSport(true);
        } else {
            pollDataFeed();
            syncEspnLiveScores(true);
            syncSelectedLivePbp(true);
            syncAllLiveBoardScores(true);
            syncLiveOddsForActiveSport(true);
        }
    });
});

function syncNcaaScopeUI() {
    const btn = document.getElementById("f-ncaa-scope");
    if (!btn) return;
    btn.style.display = (AppState.leagueFilter === "NFL") ? "none" : "";
    btn.classList.toggle("active-gold", AppState.ncaaTop25Only);
    btn.textContent = AppState.ncaaTop25Only ? "Top-25 Only" : "All FBS & Bowls";
}

function syncSportSwitcherUI() {
    const isHoops = (AppState.activeSport === "ncaab");
    const lg = AppState.leagueFilter || "NFL";
    if (document.body) {
        document.body.setAttribute("data-sport", isHoops ? "ncaab" : "football");
        document.body.setAttribute("data-league", isHoops ? "NCAAB" : lg);
    }

    const nflBtn = document.getElementById("btn-sport-nfl");
    const ncaafBtn = document.getElementById("btn-sport-ncaaf");
    const fbLegacyBtn = document.getElementById("btn-sport-football");
    const cbbBtn = document.getElementById("btn-sport-ncaab");

    if (nflBtn) {
        nflBtn.className = `sport-btn ${!isHoops ? (lg === "NFL" ? "active-fb" : (lg === "ALL" ? "active-allfb" : "")) : ""}`.trim();
    }
    if (ncaafBtn) {
        ncaafBtn.className = `sport-btn ${!isHoops ? (lg === "NCAA" ? "active-ncaaf" : (lg === "ALL" ? "active-allfb" : "")) : ""}`.trim();
    }
    if (fbLegacyBtn) {
        fbLegacyBtn.className = `sport-btn ${!isHoops ? "active-fb" : ""}`.trim();
    }
    if (cbbBtn) {
        cbbBtn.className = `sport-btn ${isHoops ? "active-cbb" : ""}`.trim();
    }

    ["NFL", "NCAA", "ALL"].forEach(k => {
        const el = document.getElementById(`f-lg-${k}`);
        if (!el) return;
        el.classList.remove("active", "active-smash", "active-weather");
        if (k === lg) {
            if (k === "NCAA") el.classList.add("active-smash");
            else if (k === "ALL") el.classList.add("active-weather");
            else el.classList.add("active");
        }
    });
    syncNcaaScopeUI();
}

function bindUIControls() {
    const sortSel = document.getElementById("sort-select");
    if (sortSel) sortSel.value = AppState.sortOrder;
    syncSportSwitcherUI();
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
    if (typeof closeBadgeClickPopup === "function") closeBadgeClickPopup();
    window.closeMobileInspector();
    if (viewName === "faq" && typeof syncFaqSubTabUI === "function") syncFaqSubTabUI();
    window.scrollTo({ top: 0, behavior: "smooth" });
};

window.setEngineMode = function(modeName) {
    AppState.activeMode = modeName;
    syncModeButtonsUI();
    recalculateAndRenderAll({ isSliderDrag: false });
    if (modeName === "davinci") {
        const inspBody = document.querySelector("#pick-inspector .insp-body");
        if (inspBody) inspBody.scrollTop = 0;
    }
    if (AppState.activeDossier && AppState.activeDossier.kind && AppState.activeDossier.id) {
        const dDrawer = document.getElementById("dossier-drawer");
        if (dDrawer && dDrawer.classList.contains("open")) {
            window.openModuleDossier(AppState.activeDossier.kind, AppState.activeDossier.id);
        }
    }
};

window.unlockBallsDeepMode = function(event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    window.setEngineMode("balls_deep");
};


// ==========================================
// ISOLATED DAVINCI GAME-SCRIPT & CORRELATED PROP STUDIO (v274.11)
// Strictly isolated from Tip, Balls Deep, Flagship 6-Pack, Porky's, and Historical Ledger!
// Shows DixPix Line Script vs. Vegas Line Script SIDE BY SIDE + 60fps Live Custom Slider Stage.
// ==========================================
function _dvGetScriptStore(sport) {
    return (sport === "ncaab") ? HoopsState.daVinciScripts : AppState.daVinciScripts;
}

function _dvGetSlipStore(sport) {
    return (sport === "ncaab") ? HoopsState.daVinciSlipProps : AppState.daVinciSlipProps;
}

function _dvGetCalibration(sport) {
    if (sport === "ncaab") {
        return (typeof HoopsState !== "undefined" && HoopsState.rawPayload && HoopsState.rawPayload.davinci_calibration) || null;
    }
    return (AppState.rawPayload && AppState.rawPayload.davinci_calibration) || null;
}

const _dvLedgerState = {}; // Isolated slider state for Ledger Receipt Replay: { [key]: { g, sport, actualBox, finalAwayPts, finalHomePts, anchor, spreadDelta, totalDelta } }

function _dvResolveLiveOrFinalContext(g, sport) {
    if (!g) return null;
    const isHoops = (sport === "ncaab");
    const espnM = isHoops
        ? getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName, g.slateDate)
        : getEspnScoreMatch(g.league, g.matchup, g.awayFullName, g.homeFullName);
    if (espnM && (espnM.state === "in" || espnM.state === "post") && !isNaN(espnM.awayScore) && !isNaN(espnM.homeScore)) {
        const eid = espnM.eventId ? String(espnM.eventId) : "";
        const cachedBox = (eid && LIVE_STREAM_CACHE.boxByEventId[eid]) ? LIVE_STREAM_CACHE.boxByEventId[eid].box : null;
        return {
            state: espnM.state,
            isFinal: (espnM.state === "post"),
            awayPts: Number(espnM.awayScore),
            homePts: Number(espnM.homeScore),
            clock: espnM.shortDetail || (espnM.state === "post" ? "FINAL" : "LIVE"),
            espnMatch: espnM,
            actualBox: cachedBox
        };
    }
    // Fallback to ledger entry if already finalized in data.json / hoops_data.json
    const ledEnts = isHoops
        ? ((HoopsState.rawPayload && HoopsState.rawPayload.historical_ledger && HoopsState.rawPayload.historical_ledger.entries) || {})
        : ((AppState.rawPayload && AppState.rawPayload.historical_ledger && AppState.rawPayload.historical_ledger.entries) || {});
    const le = ledEnts[g.gameId];
    if (le && le.status === "FINAL" && le.final_score) {
        const fp = _parseFinalScorePairForDv(le.final_score);
        if (fp) {
            return {
                state: "post",
                isFinal: true,
                awayPts: fp.awayPts,
                homePts: fp.homePts,
                clock: "FINAL",
                espnMatch: espnM || null,
                actualBox: le.actual_player_box || null
            };
        }
    }
    return null;
}

function _dvLookupPlayerActualStat(pr, scriptObj, actualBox) {
    if (!pr || !actualBox || !scriptObj) return null;
    const isHoops = (scriptObj.sport === "ncaab");
    const side = (pr.team === scriptObj.homeTeam) ? "home" : "away";
    const sideMap = actualBox[side];
    if (!sideMap || typeof sideMap !== "object") return null;
    const fieldMap = isHoops
        ? { player_points: "pts", player_rebounds: "reb", player_assists: "ast", player_threes: "tpm" }
        : { player_pass_yds: "pass_yds", player_rush_yds: "rush_yds", player_reception_yds: "rec_yds", player_receptions: "rec", player_pass_tds: "pass_td", player_anytime_td: "tds" };
    const fld = fieldMap[pr.marketKey];
    if (!fld) return null;

    let actObj = sideMap[pr.player] || null;
    if (!actObj) {
        const nk = normNameKey(pr.player);
        const ks = Object.keys(sideMap);
        for (let i = 0; i < ks.length; i++) {
            if (normNameKey(ks[i]) === nk) { actObj = sideMap[ks[i]]; break; }
        }
        if (!actObj) {
            const toks = nk.split(" ");
            if (toks.length >= 2 && toks[toks.length - 1].length >= 4) {
                const last = toks[toks.length - 1];
                const f0 = toks[0][0];
                for (let i = 0; i < ks.length; i++) {
                    const kt = normNameKey(ks[i]).split(" ");
                    if (kt.length >= 2 && kt[kt.length - 1] === last && kt[0][0] === f0) { actObj = sideMap[ks[i]]; break; }
                }
            }
        }
    }
    if (!actObj || actObj[fld] === undefined || actObj[fld] === null) return null;
    const val = Number(actObj[fld]);
    let status = "";
    if (pr.direction === "YES") status = (val >= 1) ? "HIT" : "MISS";
    else if (pr.direction === "O") status = (val > Number(pr.line)) ? "HIT" : "MISS";
    else if (pr.direction === "U") status = (val < Number(pr.line)) ? "HIT" : "MISS";
    return { val, status };
}

function _dvRenderCorrelatedStatsStripHTML(scriptObj) {
    if (!scriptObj || !scriptObj.teamStats) return "";
    const tsA = scriptObj.teamStats.away;
    const tsH = scriptObj.teamStats.home;
    if (!tsA || !tsH) return "";
    const isHoops = (scriptObj.sport === "ncaab");

    const renderTeamCol = (ts) => {
        const ur = ts.unitRanks || null;
        const unitRanksHTML = (!isHoops && ur) ? `
            <div class="dv-ts-ranks">
                <div class="dv-ts-rk-row"><span>Trench (OL vs DL):</span><strong class="${_bcpEsc(ur.trenchTone || "is-even")}">${_bcpEsc(ur.trenchLine)}</strong></div>
                <div class="dv-ts-rk-row"><span>RB vs Opp LB/Front:</span><strong class="${_bcpEsc(ur.lbRbTone || "is-even")}">${_bcpEsc(ur.lbRbLine)}</strong></div>
                <div class="dv-ts-rk-row"><span>WR vs Opp Sec:</span><strong class="${_bcpEsc(ur.wrSecTone || "is-even")}">${_bcpEsc(ur.wrSecLine)}</strong></div>
            </div>
        ` : "";
        const metaRow = isHoops
            ? `<div class="dv-ts-meta"><span>Proj <strong>${ts.pts} pts</strong></span><span>Clutch FT <strong>${ts.cftPct}%</strong></span></div>`
            : `
                <div class="dv-ts-meta">
                    <span><strong>${ts.passSharePct}%</strong> Pass / <strong>${ts.rushSharePct}%</strong> Run</span>
                    <span>${ts.plays} plays</span>
                </div>
                <div class="dv-ts-splits">
                    <span>Pass: <strong>${ts.passAtt} att · ${ts.passYds} yds</strong></span>
                    <span>Rush: <strong>${ts.rushAtt} car · ${ts.rushYds} yds</strong></span>
                </div>
                ${unitRanksHTML}
                <div class="dv-ts-usage-box">
                    ${ts.rbSplitLabel ? `<div class="dv-ts-rb">RB Carry Share: <strong>${_bcpEsc(ts.rbSplitLabel)}</strong></div>` : ""}
                    ${ts.wrSplitLabel ? `<div class="dv-ts-wr">WR/TE Target Share: <strong>${_bcpEsc(ts.wrSplitLabel)}</strong></div>` : ""}
                </div>
            `;
        const plRows = (ts.topPlayers || []).slice(0, isHoops ? 3 : 6).map(pl => `
            <div class="dv-ts-pl">
                <div class="dv-ts-pl-top">
                    <span class="dv-ts-pnm"><em>${_bcpEsc(pl.pos)}</em> ${_bcpEsc(pl.name)}</span>
                    ${pl.usageTag ? `<span class="dv-ts-utag">${_bcpEsc(pl.usageTag)}</span>` : ""}
                </div>
                <div class="dv-ts-pln">${_bcpEsc(pl.line)}</div>
            </div>
        `).join("");
        return `
            <div class="dv-team-stat-box">
                <div class="dv-ts-head">
                    <strong>${_bcpEsc(ts.team)} CORRELATED STATS</strong>
                    <span class="dv-ts-pts">${ts.pts} pts</span>
                </div>
                ${metaRow}
                <div class="dv-ts-players">${plRows}</div>
            </div>
        `;
    };

    return `
        <div class="dv-stats-strip">
            ${renderTeamCol(tsA)}
            ${renderTeamCol(tsH)}
        </div>
    `;
}

function _dvRenderPropRowsHTML(propsList, sport, gameId, scriptTag, scriptObj = null, liveCtx = null) {
    const slipStore = _dvGetSlipStore(sport) || {};
    if (!Array.isArray(propsList) || propsList.length === 0) {
        return `<div class="dv-prop-empty">No active player prop projections available yet.</div>`;
    }
    const actualBox = (liveCtx && liveCtx.actualBox) ? liveCtx.actualBox : null;
    const isFinalBox = Boolean(liveCtx && liveCtx.isFinal);

    return propsList.map(pr => {
        const inSimSlip = Boolean(slipStore[pr.id]);
        const oddsStr = `${Number(pr.odds || -110) > 0 ? "+" : ""}${Number(pr.odds || -110)}`;
        const hitCol = pr.hitPct >= 62 ? "var(--emerald)" : (pr.hitPct >= 54 ? "var(--cyan)" : "var(--gold)");
        const srcBadge = pr.hasBookLine
            ? `<span class="dv-src-tag is-book">${_bcpEsc(pr.bookName)}</span>`
            : `<span class="dv-src-tag">Stat Base</span>`;
        const actInfo = actualBox ? _dvLookupPlayerActualStat(pr, scriptObj, actualBox) : null;
        const actPillHTML = actInfo
            ? `<span class="dv-actual-pill ${isFinalBox ? (actInfo.status === "HIT" ? "is-hit" : "is-miss") : "is-live"}">${isFinalBox ? "Final" : "Live"}: ${actInfo.val}${isFinalBox && actInfo.status ? ` · ${actInfo.status}` : ""}</span>`
            : "";
        const payloadSafe = encodeURIComponent(JSON.stringify({
            id: pr.id, gameId, sport, scriptTag,
            team: pr.team, player: pr.player, pos: pr.pos,
            lineStr: pr.lineStr, projStr: pr.projStr,
            hitPct: pr.hitPct, odds: pr.odds, reasonTag: pr.reasonTag
        }));
        return `
            <div class="dv-prop-row">
                <div class="dv-prop-main">
                    <div class="dv-prop-top">
                        <span class="dv-prop-team">${_bcpEsc(pr.team)} ${_bcpEsc(pr.pos)}</span>
                        <strong class="dv-prop-name">${_bcpEsc(pr.player)}</strong>
                        ${srcBadge}${actPillHTML}
                    </div>
                    <div class="dv-prop-sub">
                        <span class="dv-prop-line">${_bcpEsc(pr.lineStr)}</span>
                        <span class="dv-prop-proj">Proj <strong>${_bcpEsc(pr.projStr)}</strong></span>
                        <span class="dv-prop-reason">${_bcpEsc(pr.reasonTag)}</span>
                    </div>
                    ${pr.corrLine ? `<div class="dv-prop-corr">Script Line: ${_bcpEsc(pr.corrLine)}</div>` : ""}
                    ${pr.stageSummary ? `<div class="dv-prop-cascade">${_bcpEsc(pr.stageSummary)}</div>` : ""}
                </div>
                <div class="dv-prop-right">
                    <span class="dv-prop-hit" style="color:${hitCol};">${pr.hitPct.toFixed(0)}%</span>
                    <span class="dv-prop-odds">${oddsStr}</span>
                    <button type="button" class="mini-add-btn ${inSimSlip ? "in-slip" : ""}" title="${inSimSlip ? "Remove from DaVinci Sim Slip" : "Add to Isolated DaVinci Sim Slip"}" onclick="window.toggleDaVinciSimProp('${pr.id}', '${payloadSafe}', event)">${inSimSlip ? "✓" : "+"}</button>
                </div>
            </div>
        `;
    }).join("");
}

function _dvRenderScriptColumnHTML(scriptObj, colTitle, colAccentCls, sport, gameId, maxProps = 4, liveCtx = null) {
    if (!scriptObj) return "";
    const sc = scriptObj.score || { awayPts: 0, homePts: 0 };
    const lineSummary = `${scriptObj.homeTeam} ${fmtSigned(scriptObj.targetHomeSpread, 1)} · O/U ${scriptObj.targetTotal.toFixed(1)}`;
    const bulletsHTML = (scriptObj.bullets || []).map(b => `<li>${_bcpEsc(b)}</li>`).join("");
    return `
        <div class="dv-col-card ${colAccentCls}">
            <div class="dv-col-head">
                <span class="dv-col-title">${colTitle}</span>
                <span class="dv-col-line">${_bcpEsc(lineSummary)}</span>
            </div>
            <div class="dv-score-hero">
                <div class="dv-score-final">${_bcpEsc(scriptObj.awayTeam)} <span>${sc.awayPts}</span> &ndash; ${_bcpEsc(scriptObj.homeTeam)} <span>${sc.homePts}</span></div>
                <div class="dv-score-meta">${_bcpEsc(scriptObj.archetype)} · ${_bcpEsc(scriptObj.winnerTeam)} ${scriptObj.winnerTeam === scriptObj.homeTeam ? scriptObj.homeMlPct : scriptObj.awayMlPct}% ML</div>
            </div>
            <ul class="dv-bullets">${bulletsHTML}</ul>
            <div class="dv-props-hdr">
                <span>CORRELATED PROPS (${colTitle.split(" ")[0]})</span>
                <span>HIT %</span>
            </div>
            <div class="dv-props-list">
                ${_dvRenderPropRowsHTML((scriptObj.props || []).slice(0, maxProps), sport, gameId, scriptObj.anchorLabel, scriptObj, liveCtx)}
            </div>
        </div>
    `;
}

function _dvRenderCustomStageHTML(bundle, liveCtx = null) {
    const activeSc = bundle && bundle.active;
    const renderBoxAuditBlock = (targetSc) => {
        if (!targetSc || !liveCtx || !liveCtx.actualBox || !DixPixDaVinciEngine.gradeScriptAgainstActualBox) return "";
        const actualAudit = DixPixDaVinciEngine.gradeScriptAgainstActualBox(targetSc, liveCtx.actualBox);
        if (!actualAudit) return "";
        return `
            <div class="dv-tol-audit" style="margin-top:4px;">
                <div class="dv-tol-head">
                    <span>${liveCtx.isFinal ? "ACTUAL FINAL BOX" : "LIVE BOX"} vs. PROJ (${actualAudit.withinTolCount}/${actualAudit.matchedCount})</span>
                    <span style="color:${actualAudit.withinTolPct >= 70 ? "var(--emerald)" : "var(--gold)"};">${actualAudit.withinTolPct.toFixed(0)}% IN TOL · MAE ${actualAudit.avgAbsErr}</span>
                </div>
                <div class="dv-tol-rows">
                    ${actualAudit.rows.slice(0, 6).map(r => `
                        <div class="dv-tol-row">
                            <span class="dv-tol-p"><b>${_bcpEsc(r.team)}</b> ${_bcpEsc(r.player)} <small>${_bcpEsc(r.statLabel)}</small></span>
                            <span class="dv-tol-nums">Proj <strong>${r.projVal}</strong> · ${liveCtx.isFinal ? "Act" : "Live"} <strong>${r.actualVal}</strong> (${r.diffVal > 0 ? "+" : ""}${r.diffVal})</span>
                            <span class="dv-tol-badge ${r.inTol ? "is-ok" : "is-drift"}">${r.status}</span>
                        </div>
                    `).join("")}
                </div>
            </div>
        `;
    };
    if (!bundle || !bundle.isCustom || !bundle.custom) {
        const baseStatsHTML = activeSc ? _dvRenderCorrelatedStatsStripHTML(activeSc) : "";
        const baseAuditHTML = renderBoxAuditBlock(activeSc);
        return `
            ${baseStatsHTML}
            ${baseAuditHTML}
            <div class="dv-custom-hint">Drag either slider above to bend the game outcome — correlated team splits, unit matchups, RB/WR usage, final score &amp; player props update live at 60fps (100% isolated from Tip &amp; Balls Deep).</div>
        `;
    }
    const c = bundle.custom;
    const sc = c.score;
    const anchorName = (bundle.anchor === "vegas") ? "Vegas" : "DixPix";
    const bulletsHTML = (c.bullets || []).map(b => `<li>${_bcpEsc(b)}</li>`).join("");
    const auditHTML = renderBoxAuditBlock(c);

    return `
        <div class="dv-custom-card">
            <div class="dv-custom-head">
                <span class="dv-custom-tag">CUSTOM SLIDER SCRIPT (FROM ${anchorName.toUpperCase()} · ${fmtSigned(bundle.spreadDelta, 1)} SP / ${fmtSigned(bundle.totalDelta, 1)} TOT)</span>
                <span class="dv-col-line">${_bcpEsc(c.homeTeam)} ${fmtSigned(c.targetHomeSpread, 1)} · O/U ${c.targetTotal.toFixed(1)}</span>
            </div>
            <div class="dv-score-hero is-custom">
                <div class="dv-score-final">${_bcpEsc(c.awayTeam)} <span>${sc.awayPts}</span> &ndash; ${_bcpEsc(c.homeTeam)} <span>${sc.homePts}</span></div>
                <div class="dv-score-meta">${_bcpEsc(c.archetype)} · ${_bcpEsc(c.splitLine)} · ${_bcpEsc(c.winnerTeam)} ${c.winnerTeam === c.homeTeam ? c.homeMlPct : c.awayMlPct}% ML</div>
            </div>
            ${_dvRenderCorrelatedStatsStripHTML(c)}
            ${auditHTML}
            <ul class="dv-bullets">${bulletsHTML}</ul>
            <div class="dv-props-hdr">
                <span>CUSTOM-SCRIPT CORRELATED PROPS (TOP ${(c.props || []).length})</span>
                <span>HIT %</span>
            </div>
            <div class="dv-props-list">
                ${_dvRenderPropRowsHTML(c.props || [], bundle.sport, bundle.gameId, "CUSTOM", c, liveCtx)}
            </div>
        </div>
    `;
}

function renderDaVinciStudioHTML(g, sport) {
    if (AppState.activeMode !== "davinci" || !g) return "";
    if (typeof DixPixDaVinciEngine === "undefined" || !DixPixDaVinciEngine.buildComparisonBundle) return "";
    const isHoops = (sport === "ncaab");
    const store = _dvGetScriptStore(sport);
    const rawSc = store[g.gameId] || { anchor: "dixpix", spreadDelta: 0.0, totalDelta: 0.0 };
    const dvCal = _dvGetCalibration(sport);
    const bundle = DixPixDaVinciEngine.buildComparisonBundle(g, sport, rawSc, dvCal);
    const calSum = (bundle.active && bundle.active.calSummary) || (DixPixDaVinciEngine.getActiveCalibrationSummary ? DixPixDaVinciEngine.getActiveCalibrationSummary(sport, g.league, dvCal) : null);
    const spMax = isHoops ? 25 : 30;
    const totMax = isHoops ? 25 : 20;
    const activeSc = bundle.active;
    const liveCtx = _dvResolveLiveOrFinalContext(g, sport);
    const snapActualBtnHTML = liveCtx
        ? `<button type="button" class="dv-snap-btn" onclick="window.snapStudioDaVinciToScore('${g.gameId}', '${sport}', ${liveCtx.awayPts}, ${liveCtx.homePts}, event)" title="Snap sliders to ${liveCtx.isFinal ? "actual final" : "live"} score &amp; pull ESPN box stats">${liveCtx.isFinal ? "Snap Actual" : "Snap Live"} (${_bcpEsc(g.awayTeam)} ${liveCtx.awayPts}&ndash;${_bcpEsc(g.homeTeam)} ${liveCtx.homePts})</button>`
        : "";

    return `
        <div class="dv-script-box dv-studio" data-dv-game="${g.gameId}" data-dv-sport="${sport}">
            <div class="dv-studio-head">
                <div>
                    <span class="mono" style="font-size:11px; font-weight:800; color:var(--gold);">DAVINCI GAME-SCRIPT STUDIO</span>
                    <span class="dv-iso-badge">ISOLATED · ${g.matchup}</span>
                </div>
                <span id="insp-dv-status">${bundle.isCustom
                    ? `<button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.resetDaVinciGameScript('${g.gameId}')">Reset Game</button>`
                    : `<span class="mono" style="font-size:10px; color:var(--text-3);">Baseline Pair</span>`
                }</span>
            </div>
            ${calSum ? `<div class="dv-cal-strip ${calSum.active ? "is-active" : ""}">${_bcpEsc(calSum.pillText)}</div>` : ""}

            <!-- 60FPS INTERACTIVE DUAL SLIDER CONSOLE (PINNED AT TOP OF CARD — DOM-PRESERVED) -->
            <div class="dv-slider-console">
                <div class="dv-anchor-bar">
                    <span class="mono" style="font-size:10px; color:var(--text-2); font-weight:700;">SLIDE FROM:</span>
                    <div class="dv-anchor-seg">
                        <button type="button" id="dv-anc-dixpix" class="dv-anc-btn ${bundle.anchor === "dixpix" ? "active" : ""}" onclick="window.setDaVinciAnchor('${g.gameId}', 'dixpix')">DixPix Line</button>
                        <button type="button" id="dv-anc-vegas" class="dv-anc-btn ${bundle.anchor === "vegas" ? "active" : ""}" onclick="window.setDaVinciAnchor('${g.gameId}', 'vegas')">Vegas Line</button>
                    </div>
                    ${snapActualBtnHTML}
                    <span id="insp-dv-score-right" class="mono" style="font-size:10.5px; color:var(--cyan); font-weight:800; margin-left:auto;">${g.homeTeam} ${fmtSigned(activeSc.targetHomeSpread, 1)} · O/U ${activeSc.targetTotal.toFixed(1)}</span>
                </div>
                <div class="dv-slider-row">
                    <div class="dv-slider-meta">
                        <span>Margin Shift (${g.homeTeam} Spread · <span id="insp-dv-score-left">${g.awayTeam} ${activeSc.score.awayPts}–${g.homeTeam} ${activeSc.score.homePts}</span>)</span>
                        <strong id="insp-dv-spread-lbl" style="color:var(--gold);">${bundle.spreadDelta > 0 ? "+" : ""}${bundle.spreadDelta.toFixed(1)} pts</strong>
                    </div>
                    <input type="range" id="dv-sp-range" class="dv-range" min="${-spMax}" max="${spMax}" step="0.5" value="${bundle.spreadDelta}" oninput="window.updateDaVinciGameScript('${g.gameId}', 'spreadDelta', this.value)" onchange="window.commitDaVinciGameScript()" />
                </div>
                <div class="dv-slider-row">
                    <div class="dv-slider-meta">
                        <span>Total / Pace Shift</span>
                        <strong id="insp-dv-total-lbl" style="color:var(--cyan);">${bundle.totalDelta > 0 ? "+" : ""}${bundle.totalDelta.toFixed(1)} pts</strong>
                    </div>
                    <input type="range" id="dv-tot-range" class="dv-range" min="${-totMax}" max="${totMax}" step="0.5" value="${bundle.totalDelta}" oninput="window.updateDaVinciGameScript('${g.gameId}', 'totalDelta', this.value)" onchange="window.commitDaVinciGameScript()" />
                </div>
            </div>

            <!-- LIVE CORRELATED STATS STRIP + CUSTOM GAME SCRIPT & PROP OUTPUT -->
            <div id="insp-dv-custom-stage">
                ${_dvRenderCustomStageHTML(bundle, liveCtx)}
            </div>

            <!-- SIDE-BY-SIDE: DIXPIX LINE SCRIPT vs VEGAS LINE SCRIPT -->
            <div class="dv-compare-grid">
                ${_dvRenderScriptColumnHTML(bundle.dixpix, "DIXPIX LINE SCRIPT", "is-dixpix", sport, g.gameId, 4, liveCtx)}
                ${_dvRenderScriptColumnHTML(bundle.vegas, "VEGAS LINE SCRIPT", "is-vegas", sport, g.gameId, 4, liveCtx)}
            </div>
        </div>
    `;
}

function patchDaVinciStudioCustomLive(gameId, sport) {
    if (typeof DixPixDaVinciEngine === "undefined") return;
    const isHoops = (sport === "ncaab");
    const gamesList = isHoops ? (HoopsState.processedGames || []) : (AppState.processedGames || []);
    const g = gamesList.find(x => x.gameId === gameId);
    if (!g) return;
    const store = _dvGetScriptStore(sport);
    const rawSc = store[gameId] || { anchor: "dixpix", spreadDelta: 0.0, totalDelta: 0.0 };
    const bundle = DixPixDaVinciEngine.buildComparisonBundle(g, sport, rawSc, _dvGetCalibration(sport));
    const activeSc = bundle.active;
    const liveCtx = _dvResolveLiveOrFinalContext(g, sport);

    const spLbl = document.getElementById("insp-dv-spread-lbl");
    const totLbl = document.getElementById("insp-dv-total-lbl");
    const spR = document.getElementById("dv-sp-range");
    const totR = document.getElementById("dv-tot-range");
    const scLeft = document.getElementById("insp-dv-score-left");
    const scRight = document.getElementById("insp-dv-score-right");
    const stEl = document.getElementById("insp-dv-status");
    const stageEl = document.getElementById("insp-dv-custom-stage");

    if (spLbl) spLbl.textContent = `${bundle.spreadDelta > 0 ? "+" : ""}${bundle.spreadDelta.toFixed(1)} pts`;
    if (totLbl) totLbl.textContent = `${bundle.totalDelta > 0 ? "+" : ""}${bundle.totalDelta.toFixed(1)} pts`;
    if (spR && Math.abs(Number(spR.value) - bundle.spreadDelta) > 0.01) spR.value = bundle.spreadDelta;
    if (totR && Math.abs(Number(totR.value) - bundle.totalDelta) > 0.01) totR.value = bundle.totalDelta;
    if (scLeft) scLeft.textContent = `${g.awayTeam} ${activeSc.score.awayPts}–${g.homeTeam} ${activeSc.score.homePts}`;
    if (scRight) scRight.textContent = `${g.homeTeam} ${fmtSigned(activeSc.targetHomeSpread, 1)} · O/U ${activeSc.targetTotal.toFixed(1)}`;
    if (stEl) {
        stEl.innerHTML = bundle.isCustom
            ? `<button type="button" class="chip" style="padding:2px 8px; font-size:10.5px;" onclick="window.resetDaVinciGameScript('${g.gameId}')">Reset Game</button>`
            : `<span class="mono" style="font-size:10px; color:var(--text-3);">Baseline Pair</span>`;
    }
    if (stageEl) {
        stageEl.innerHTML = _dvRenderCustomStageHTML(bundle, liveCtx);
    }
}

window.snapStudioDaVinciToScore = function(gameId, sport, awayPts, homePts, event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    const isHoops = (sport === "ncaab");
    const gamesList = isHoops ? (HoopsState.processedGames || []) : (AppState.processedGames || []);
    const g = gamesList.find(x => x.gameId === gameId);
    if (!g) return;
    const store = _dvGetScriptStore(sport);
    const cur = store[gameId] || { anchor: "dixpix", spreadDelta: 0.0, totalDelta: 0.0 };
    const anchor = (cur.anchor === "vegas") ? "vegas" : "dixpix";
    const baseSp = (anchor === "vegas")
        ? Number(g.vegasHomeSpread || 0)
        : Number((g.m9Bd && g.m9Bd.fairHomeSpread !== undefined) ? g.m9Bd.fairHomeSpread : (g.m9Base ? g.m9Base.fairHomeSpread : 0));
    const baseTot = (anchor === "vegas")
        ? Number(g.vegasTotalLine || (isHoops ? 144.5 : 44.5))
        : Number(g.baseTelemetryTotal !== undefined ? g.baseTelemetryTotal : (isHoops ? 144.5 : 44.5));

    const actHomeSp = Number(awayPts) - Number(homePts); // negative = home winning
    const actTot = Number(awayPts) + Number(homePts);
    const spMax = isHoops ? 25 : 30;
    const totMax = isHoops ? 25 : 20;
    const roundHalfStep = (v) => Math.round(v * 2.0) / 2.0;

    store[gameId] = {
        anchor,
        spreadDelta: clamp(roundHalfStep(actHomeSp - baseSp), -spMax, spMax),
        totalDelta: clamp(roundHalfStep(actTot - baseTot), -totMax, totMax)
    };
    updateDaVinciCustomCountBadge();
    patchDaVinciStudioCustomLive(gameId, sport);

    // Fetch $0 ESPN box score on demand if not cached yet so Actual vs. Proj overlays immediately
    const liveCtx = _dvResolveLiveOrFinalContext(g, sport);
    if (liveCtx && liveCtx.espnMatch && liveCtx.espnMatch.eventId && !liveCtx.actualBox) {
        fetchDaVinciActualBoxByEvent(isHoops ? "NCAAB" : (g.league || "NFL"), liveCtx.espnMatch, true).then(box => {
            if (box) {
                patchDaVinciStudioCustomLive(gameId, sport);
                if (isHoops) renderHoopsPickInspector();
                else renderPickInspector();
            }
        });
    }
};

window.setDaVinciAnchor = function(gameId, anchor) {
    const sport = (AppState.activeSport === "ncaab") ? "ncaab" : "football";
    const store = _dvGetScriptStore(sport);
    if (!store[gameId]) store[gameId] = { anchor: "dixpix", spreadDelta: 0.0, totalDelta: 0.0 };
    store[gameId].anchor = (anchor === "vegas") ? "vegas" : "dixpix";
    const bDp = document.getElementById("dv-anc-dixpix");
    const bVg = document.getElementById("dv-anc-vegas");
    if (bDp) bDp.classList.toggle("active", store[gameId].anchor === "dixpix");
    if (bVg) bVg.classList.toggle("active", store[gameId].anchor === "vegas");
    patchDaVinciStudioCustomLive(gameId, sport);
};

window.toggleDaVinciSimProp = function(propId, encodedJson, event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    if (AppState.activeMode !== "davinci") return;
    const sport = (AppState.activeSport === "ncaab") ? "ncaab" : "football";
    const slipStore = _dvGetSlipStore(sport);
    if (slipStore[propId]) {
        delete slipStore[propId];
    } else {
        try {
            slipStore[propId] = JSON.parse(decodeURIComponent(encodedJson));
        } catch (e) { return; }
    }
    const studioEl = document.querySelector(".dv-studio");
    if (studioEl) {
        const gid = studioEl.getAttribute("data-dv-game");
        if (gid) {
            if (sport === "ncaab") renderHoopsPickInspector();
            else renderPickInspector();
        }
    }
    if (sport === "ncaab") renderHoopsCombinatoricsDeck();
    else renderCombinatoricsDeck();
};

window.removeDaVinciSimProp = function(propId, event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    const sport = (AppState.activeSport === "ncaab") ? "ncaab" : "football";
    const slipStore = _dvGetSlipStore(sport);
    delete slipStore[propId];
    if (sport === "ncaab") {
        renderHoopsCombinatoricsDeck();
        if (AppState.activeMode === "davinci") renderHoopsPickInspector();
    } else {
        renderCombinatoricsDeck();
        if (AppState.activeMode === "davinci") renderPickInspector();
    }
};

window.clearDaVinciSimProps = function(event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    if (AppState.activeSport === "ncaab") {
        HoopsState.daVinciSlipProps = {};
        renderHoopsCombinatoricsDeck();
        if (AppState.activeMode === "davinci") renderHoopsPickInspector();
    } else {
        AppState.daVinciSlipProps = {};
        renderCombinatoricsDeck();
        if (AppState.activeMode === "davinci") renderPickInspector();
    }
};

function renderIsolatedDaVinciSimSlipHTML(sport) {
    if (AppState.activeMode !== "davinci") return "";
    const slipStore = _dvGetSlipStore(sport) || {};
    const list = Object.values(slipStore);
    if (list.length === 0) return "";
    const combProb = list.reduce((acc, x) => acc * clamp((Number(x.hitPct || 55) / 100.0), 0.05, 0.95), 1.0);
    const combDec = list.reduce((acc, x) => {
        const o = Number(x.odds || -110);
        return acc * (o > 0 ? (o / 100 + 1) : (100 / Math.abs(o) + 1));
    }, 1.0);
    return `
        <div class="dv-sim-slip-box">
            <div class="dv-sim-slip-head">
                <span>DAVINCI SIM PROPS (${list.length}) · ISOLATED</span>
                <button type="button" class="chip" style="padding:1px 7px; font-size:10px;" onclick="window.clearDaVinciSimProps(event)">Clear Sim</button>
            </div>
            ${list.map(x => `
                <div class="slip-leg-item" style="border-left:2px solid var(--gold);">
                    <div style="min-width:0;">
                        <div class="mono" style="font-size:9.5px; color:var(--gold); font-weight:800;">[DAVINCI SIM · ${_bcpEsc(x.scriptTag)}] · ${_bcpEsc(x.team)} ${_bcpEsc(x.pos)}</div>
                        <div style="font-weight:700; font-size:12px;">${_bcpEsc(x.player)} — ${_bcpEsc(x.lineStr)}</div>
                        <div class="mono" style="font-size:10.5px; color:var(--cyan);">Proj ${_bcpEsc(x.projStr)} · ${Number(x.hitPct).toFixed(0)}% (${x.odds > 0 ? "+" : ""}${x.odds}) · ${_bcpEsc(x.reasonTag)}</div>
                    </div>
                    <button type="button" class="chip" style="padding:2px 7px;" onclick="window.removeDaVinciSimProp('${x.id}', event)">✕</button>
                </div>
            `).join("")}
            <div class="mono" style="font-size:10.5px; color:var(--text-2); display:flex; justify-content:space-between; padding-top:4px; border-top:1px solid #333;">
                <span>Sim SGP Hit%: <strong style="color:var(--gold);">${(combProb * 100).toFixed(1)}%</strong></span>
                <span>$10 Pays: <strong style="color:var(--emerald);">$${(10 * combDec).toFixed(2)}</strong></span>
            </div>
        </div>
    `;
}


// ==========================================
// LEDGER RECEIPT DAVINCI SLIDER, SNAP-TO-ACTUAL & AUTO-TUNE TOLERANCE AUDIT (v2753)
// 100% isolated inside #dossier-drawer; teaches & audits DaVinci slopes against actual box scores.
// ==========================================
function _parseFinalScorePairForDv(scoreStr) {
    if (!scoreStr || typeof scoreStr !== "string") return null;
    const m = scoreStr.match(/\s(\d+)\s*-\s*[A-Za-z0-9().&]+\s+(\d+)/);
    return m ? { awayPts: parseInt(m[1], 10), homePts: parseInt(m[2], 10) } : null;
}

function _buildLedgerDaVinciGameRecord(entry, snap, sport) {
    const isHoops = (sport === "ncaab");
    const homeTeam = isHoops ? String(entry.home_team || "HOME") : cleanTeamCode(entry.home_team || "HOME");
    const awayTeam = isHoops ? String(entry.away_team || "AWAY") : cleanTeamCode(entry.away_team || "AWAY");
    const tt = (snap && snap.team_telemetry) || {};
    const homeTel = tt.home || {};
    const awayTel = tt.away || {};
    const vm = (snap && snap.v250_model) || {};
    const sr = entry.spread_record || {};
    const tr = entry.total_record || {};

    let vgHomeSp = (snap && snap.vegas_home_spread !== undefined && snap.vegas_home_spread !== null)
        ? Number(snap.vegas_home_spread)
        : ((snap && snap.vegas_home_sp !== undefined && snap.vegas_home_sp !== null) ? Number(snap.vegas_home_sp) : null);
    if (vgHomeSp === null && sr.vegas_closing_line !== undefined) {
        const isH = (cleanTeamCode(sr.pick_team || "") === homeTeam);
        vgHomeSp = isH ? Number(sr.vegas_closing_line) : -Number(sr.vegas_closing_line);
    } else if (vgHomeSp === null && sr.vegas_line !== undefined) {
        const isH = Boolean(sr.is_home || sr.pick_team === homeTeam);
        vgHomeSp = isH ? Number(sr.vegas_line) : -Number(sr.vegas_line);
    }
    if (vgHomeSp === null || isNaN(vgHomeSp)) vgHomeSp = 0.0;

    let vgTot = (snap && snap.vegas_total_line !== undefined && snap.vegas_total_line !== null)
        ? Number(snap.vegas_total_line)
        : ((snap && snap.vegas_tot !== undefined && snap.vegas_tot !== null) ? Number(snap.vegas_tot) : null);
    if (vgTot === null) vgTot = Number(tr.vegas_closing_line || tr.vegas_line || (isHoops ? 144.5 : 44.5));

    let dpHomeSp = (vm.fair_home_sp !== undefined && vm.fair_home_sp !== null)
        ? Number(vm.fair_home_sp)
        : ((vm.fair_home_bd !== undefined && vm.fair_home_bd !== null) ? Number(vm.fair_home_bd) : null);
    if (dpHomeSp === null && sr.tip_proj !== undefined && sr.tip_proj !== null) {
        const isH = isHoops ? Boolean(sr.is_home || sr.pick_team === homeTeam) : (cleanTeamCode(sr.pick_team || "") === homeTeam);
        dpHomeSp = isH ? Number(sr.tip_proj) : -Number(sr.tip_proj);
    }
    if (dpHomeSp === null || isNaN(dpHomeSp)) dpHomeSp = vgHomeSp;

    let dpTot = (vm.fair_tot !== undefined && vm.fair_tot !== null)
        ? Number(vm.fair_tot)
        : ((tr.tip_proj !== undefined && tr.tip_proj !== null) ? Number(tr.tip_proj) : vgTot);

    return {
        gameId: String(entry.game_id || `${awayTeam}_${homeTeam}`),
        league: isHoops ? "NCAAB" : String(entry.league || "NFL"),
        matchup: `${awayTeam} @ ${homeTeam}`,
        homeTeam,
        awayTeam,
        vegasHomeSpread: Number(vgHomeSp.toFixed(1)),
        vegasTotalLine: Number(vgTot.toFixed(1)),
        baseTelemetryTotal: Number(dpTot.toFixed(1)),
        m9Base: { fairHomeSpread: Number(dpHomeSp.toFixed(2)) },
        m9Bd: { fairHomeSpread: Number(dpHomeSp.toFixed(2)) },
        envPayload: (snap && snap.environmental_payload) || {},
        circPayload: (snap && snap.circadian_payload) || {},
        v250Model: vm,
        homeTel,
        awayTel,
        m7: { sightlineType: (snap && snap.sightline_type) || ((snap && snap.environmental_payload && snap.environmental_payload.sightline_type) || "campus") },
        m12: { homeClutchFtPct: homeTel.clutch_ft_pct || homeTel.ft_pct || 72, awayClutchFtPct: awayTel.clutch_ft_pct || awayTel.ft_pct || 72 },
        m13Details: { netGlassHomePts: 0 }
    };
}

function _renderLedgerDaVinciAuditBodyHTML(stateObj) {
    if (!stateObj || typeof DixPixDaVinciEngine === "undefined") return "";
    const cal = _dvGetCalibration(stateObj.sport);
    const bundle = DixPixDaVinciEngine.buildComparisonBundle(stateObj.g, stateObj.sport, {
        anchor: stateObj.anchor,
        spreadDelta: stateObj.spreadDelta,
        totalDelta: stateObj.totalDelta
    }, cal);
    const sc = bundle.active;
    const score = sc.score || { awayPts: 0, homePts: 0 };
    const audit = (stateObj.actualBox && DixPixDaVinciEngine.gradeScriptAgainstActualBox)
        ? DixPixDaVinciEngine.gradeScriptAgainstActualBox(sc, stateObj.actualBox)
        : null;

    const auditTableHTML = audit ? `
        <div class="dv-tol-audit">
            <div class="dv-tol-head">
                <span>ACTUAL BOX vs. DAVINCI TOLERANCE (${audit.withinTolCount}/${audit.matchedCount})</span>
                <span style="color:${audit.withinTolPct >= 70 ? "var(--emerald)" : "var(--gold)"};">${audit.withinTolPct.toFixed(0)}% IN TOL · MAE ${audit.avgAbsErr}</span>
            </div>
            <div class="dv-tol-rows">
                ${audit.rows.map(r => `
                    <div class="dv-tol-row">
                        <span class="dv-tol-p"><b>${_bcpEsc(r.team)}</b> ${_bcpEsc(r.player)} <small>${_bcpEsc(r.statLabel)}</small></span>
                        <span class="dv-tol-nums">Proj <strong>${r.projVal}</strong> · Act <strong>${r.actualVal}</strong> (${r.diffVal > 0 ? "+" : ""}${r.diffVal})</span>
                        <span class="dv-tol-badge ${r.inTol ? "is-ok" : "is-drift"}">${r.status}</span>
                    </div>
                `).join("")}
            </div>
        </div>
    ` : `<div class="dv-custom-hint" style="margin-top:4px;">${stateObj.finalAwayPts !== null
        ? "Snap the slider to the actual final score above to inspect the full game script &amp; player projections. Auto-tuned actual box comparisons populate automatically on all newly finalized games."
        : "Drag the sliders to simulate game scripts on this locked receipt."}</div>`;

    const propsHTML = (sc.props || []).slice(0, 6).map(pr => `
        <div class="dv-prop-row">
            <div class="dv-prop-main">
                <div class="dv-prop-top">
                    <span class="dv-prop-team">${_bcpEsc(pr.team)} ${_bcpEsc(pr.pos)}</span>
                    <strong class="dv-prop-name">${_bcpEsc(pr.player)}</strong>
                </div>
                <div class="dv-prop-sub">
                    <span class="dv-prop-line">${_bcpEsc(pr.lineStr)}</span>
                    <span class="dv-prop-proj">Proj <strong>${_bcpEsc(pr.projStr)}</strong></span>
                    <span class="dv-prop-reason">${_bcpEsc(pr.reasonTag)}</span>
                </div>
                ${pr.stageSummary ? `<div class="dv-prop-cascade">${_bcpEsc(pr.stageSummary)}</div>` : ""}
            </div>
            <div class="dv-prop-right">
                <span class="dv-prop-hit" style="color:${pr.hitPct >= 62 ? "var(--emerald)" : "var(--cyan)"};">${pr.hitPct.toFixed(0)}%</span>
            </div>
        </div>
    `).join("");

    return `
        <div class="dv-score-hero ${bundle.isCustom ? "is-custom" : ""}" style="margin-top:4px;">
            <div class="dv-score-final">${_bcpEsc(sc.awayTeam)} <span>${score.awayPts}</span> &ndash; ${_bcpEsc(sc.homeTeam)} <span>${score.homePts}</span></div>
            <div class="dv-score-meta">${_bcpEsc(sc.archetype)} · ${_bcpEsc(sc.splitLine)} · Regime: ${String(sc.regime || "close").toUpperCase()}</div>
        </div>
        ${_dvRenderCorrelatedStatsStripHTML(sc)}
        ${auditTableHTML}
        <ul class="dv-bullets" style="margin-top:4px;">${(sc.bullets || []).map(b => `<li>${_bcpEsc(b)}</li>`).join("")}</ul>
        <div class="dv-props-hdr"><span>RECEIPT SCRIPT PLAYER PROJECTIONS</span><span>HIT %</span></div>
        <div class="dv-props-list">${propsHTML}</div>
    `;
}

function renderLedgerReceiptDaVinciHTML(entry, snap, sport, receiptId) {
    if (!entry || !snap || typeof DixPixDaVinciEngine === "undefined") return "";
    const isHoops = (sport === "ncaab");
    const locked = (AppState.activeMode === "tip");
    const dvCal = _dvGetCalibration(sport);
    const leagueLbl = isHoops ? "NCAAB" : String(entry.league || "NFL");
    const calSum = DixPixDaVinciEngine.getActiveCalibrationSummary
        ? DixPixDaVinciEngine.getActiveCalibrationSummary(sport, leagueLbl, dvCal)
        : null;

    if (locked) {
        return `
            <div class="bd-panel locked" style="margin:8px 0; padding:11px 12px; text-align:left; display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;">
                <div style="flex:1; min-width:190px;">
                    <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--gold);">DAVINCI RECEIPT SLIDER &amp; AUTO-TUNE AUDIT [LOCKED]</div>
                    <div style="font-size:11px; color:var(--text-2); margin-top:2px;">Unlock DaVinci Mode to replay this receipt's sliders, snap to actual final score, and inspect learned tolerance averages.</div>
                </div>
                <button type="button" class="primary-btn gold" style="width:auto; padding:6px 11px; font-size:11px;" onclick="window.setEngineMode('davinci')">Unlock DaVinci</button>
            </div>
        `;
    }

    const g = _buildLedgerDaVinciGameRecord(entry, snap, sport);
    const finalPair = _parseFinalScorePairForDv(entry.final_score);
    const stKey = `${sport}:${receiptId}`;
    // Default FINAL receipts to snapped-to-actual on first open if final score is known, else 0/0!
    if (!_dvLedgerState[stKey]) {
        let initSpD = 0.0;
        let initTotD = 0.0;
        if (finalPair) {
            const actHomeSp = finalPair.awayPts - finalPair.homePts; // spread convention: negative = home won
            const actTot = finalPair.awayPts + finalPair.homePts;
            initSpD = Number((actHomeSp - g.m9Bd.fairHomeSpread).toFixed(1));
            initTotD = Number((actTot - g.baseTelemetryTotal).toFixed(1));
        }
        _dvLedgerState[stKey] = {
            key: stKey,
            g,
            sport,
            actualBox: entry.actual_player_box || null,
            finalAwayPts: finalPair ? finalPair.awayPts : null,
            finalHomePts: finalPair ? finalPair.homePts : null,
            anchor: "dixpix",
            spreadDelta: clamp(initSpD, isHoops ? -35 : -40, isHoops ? 35 : 40),
            totalDelta: clamp(initTotD, isHoops ? -35 : -30, isHoops ? 35 : 30)
        };
    } else {
        _dvLedgerState[stKey].g = g;
        _dvLedgerState[stKey].actualBox = entry.actual_player_box || _dvLedgerState[stKey].actualBox;
    }

    const st = _dvLedgerState[stKey];
    const spMax = isHoops ? 35 : 40;
    const totMax = isHoops ? 35 : 30;
    const baseSp = (st.anchor === "vegas") ? g.vegasHomeSpread : g.m9Bd.fairHomeSpread;
    const baseTot = (st.anchor === "vegas") ? g.vegasTotalLine : g.baseTelemetryTotal;
    const curSp = Number((baseSp + st.spreadDelta).toFixed(1));
    const curTot = Number((baseTot + st.totalDelta).toFixed(1));
    const safeKey = stKey.replace(/'/g, "");
    const snapBtnHTML = (st.finalAwayPts !== null)
        ? `<button type="button" class="chip active-gold" style="padding:2px 8px; font-size:10px;" onclick="window.snapLedgerDaVinciToFinal('${safeKey}')">Snap Actual (${g.awayTeam} ${st.finalAwayPts}–${g.homeTeam} ${st.finalHomePts})</button>`
        : "";

    return `
        <div class="dv-script-box dv-studio dv-ledger-studio" style="margin:8px 0;" data-dv-ledger-key="${_bcpEsc(safeKey)}">
            <div class="dv-studio-head">
                <div>
                    <span class="mono" style="font-size:11px; font-weight:800; color:var(--gold);">DAVINCI RECEIPT REPLAY &amp; TOLERANCE LAB</span>
                    <span class="dv-iso-badge">AUTO-TUNE LOOP</span>
                </div>
                <div style="display:flex; align-items:center; gap:5px; flex-wrap:wrap;">
                    ${snapBtnHTML}
                    <button type="button" class="chip" style="padding:2px 7px; font-size:10px;" onclick="window.resetLedgerDaVinci('${safeKey}')">0/0 Base</button>
                </div>
            </div>
            ${calSum ? `<div class="dv-cal-strip ${calSum.active ? "is-active" : ""}">${_bcpEsc(calSum.pillText)}</div>` : ""}

            <div class="dv-slider-console">
                <div class="dv-anchor-bar">
                    <span class="mono" style="font-size:10px; color:var(--text-2); font-weight:700;">ANCHOR:</span>
                    <div class="dv-anchor-seg">
                        <button type="button" id="ldv-anc-dixpix" class="dv-anc-btn ${st.anchor === "dixpix" ? "active" : ""}" onclick="window.setLedgerDaVinciAnchor('${safeKey}', 'dixpix')">DixPix</button>
                        <button type="button" id="ldv-anc-vegas" class="dv-anc-btn ${st.anchor === "vegas" ? "active" : ""}" onclick="window.setLedgerDaVinciAnchor('${safeKey}', 'vegas')">Vegas</button>
                    </div>
                    <span id="ldv-line-readout" class="mono" style="font-size:10.5px; color:var(--cyan); font-weight:800; margin-left:auto;">${g.homeTeam} ${fmtSigned(curSp, 1)} · O/U ${curTot.toFixed(1)}</span>
                </div>
                <div class="dv-slider-row">
                    <div class="dv-slider-meta">
                        <span>Margin Shift (${g.homeTeam} Spread)</span>
                        <strong id="ldv-sp-lbl" style="color:var(--gold);">${st.spreadDelta > 0 ? "+" : ""}${st.spreadDelta.toFixed(1)} pts</strong>
                    </div>
                    <input type="range" id="ldv-sp-range" class="dv-range" min="${-spMax}" max="${spMax}" step="0.5" value="${st.spreadDelta}" oninput="window.updateLedgerDaVinciSlider('${safeKey}', 'spreadDelta', this.value)" />
                </div>
                <div class="dv-slider-row">
                    <div class="dv-slider-meta">
                        <span>Total / Pace Shift</span>
                        <strong id="ldv-tot-lbl" style="color:var(--cyan);">${st.totalDelta > 0 ? "+" : ""}${st.totalDelta.toFixed(1)} pts</strong>
                    </div>
                    <input type="range" id="ldv-tot-range" class="dv-range" min="${-totMax}" max="${totMax}" step="0.5" value="${st.totalDelta}" oninput="window.updateLedgerDaVinciSlider('${safeKey}', 'totalDelta', this.value)" />
                </div>
            </div>

            <div id="ldv-audit-stage">
                ${_renderLedgerDaVinciAuditBodyHTML(st)}
            </div>
        </div>
    `;
}

function _patchLedgerDaVinciDOM(stKey) {
    const st = _dvLedgerState[stKey];
    if (!st) return;
    const g = st.g;
    const baseSp = (st.anchor === "vegas") ? g.vegasHomeSpread : g.m9Bd.fairHomeSpread;
    const baseTot = (st.anchor === "vegas") ? g.vegasTotalLine : g.baseTelemetryTotal;
    const curSp = Number((baseSp + st.spreadDelta).toFixed(1));
    const curTot = Number((baseTot + st.totalDelta).toFixed(1));

    const spL = document.getElementById("ldv-sp-lbl");
    const totL = document.getElementById("ldv-tot-lbl");
    const spR = document.getElementById("ldv-sp-range");
    const totR = document.getElementById("ldv-tot-range");
    const rd = document.getElementById("ldv-line-readout");
    const bDp = document.getElementById("ldv-anc-dixpix");
    const bVg = document.getElementById("ldv-anc-vegas");
    const stage = document.getElementById("ldv-audit-stage");

    if (spL) spL.textContent = `${st.spreadDelta > 0 ? "+" : ""}${st.spreadDelta.toFixed(1)} pts`;
    if (totL) totL.textContent = `${st.totalDelta > 0 ? "+" : ""}${st.totalDelta.toFixed(1)} pts`;
    if (spR && Number(spR.value) !== st.spreadDelta) spR.value = st.spreadDelta;
    if (totR && Number(totR.value) !== st.totalDelta) totR.value = st.totalDelta;
    if (rd) rd.textContent = `${g.homeTeam} ${fmtSigned(curSp, 1)} · O/U ${curTot.toFixed(1)}`;
    if (bDp) bDp.classList.toggle("active", st.anchor === "dixpix");
    if (bVg) bVg.classList.toggle("active", st.anchor === "vegas");
    if (stage) stage.innerHTML = _renderLedgerDaVinciAuditBodyHTML(st);
}

window.updateLedgerDaVinciSlider = function(stKey, field, rawVal) {
    const st = _dvLedgerState[stKey];
    if (!st) return;
    st[field] = parseFloat(rawVal) || 0.0;
    _patchLedgerDaVinciDOM(stKey);
};

window.setLedgerDaVinciAnchor = function(stKey, anchor) {
    const st = _dvLedgerState[stKey];
    if (!st) return;
    st.anchor = (anchor === "vegas") ? "vegas" : "dixpix";
    _patchLedgerDaVinciDOM(stKey);
};

window.snapLedgerDaVinciToFinal = function(stKey) {
    const st = _dvLedgerState[stKey];
    if (!st || st.finalAwayPts === null) return;
    const isHoops = (st.sport === "ncaab");
    const g = st.g;
    const baseSp = (st.anchor === "vegas") ? g.vegasHomeSpread : g.m9Bd.fairHomeSpread;
    const baseTot = (st.anchor === "vegas") ? g.vegasTotalLine : g.baseTelemetryTotal;
    const actHomeSp = st.finalAwayPts - st.finalHomePts;
    const actTot = st.finalAwayPts + st.finalHomePts;
    st.spreadDelta = clamp(Number((actHomeSp - baseSp).toFixed(1)), isHoops ? -35 : -40, isHoops ? 35 : 40);
    st.totalDelta = clamp(Number((actTot - baseTot).toFixed(1)), isHoops ? -35 : -30, isHoops ? 35 : 30);
    _patchLedgerDaVinciDOM(stKey);
};

window.resetLedgerDaVinci = function(stKey) {
    const st = _dvLedgerState[stKey];
    if (!st) return;
    st.spreadDelta = 0.0;
    st.totalDelta = 0.0;
    _patchLedgerDaVinciDOM(stKey);
};

function patchInspectorDaVinciLive(gameId) {
    // v274.12 TRUE ISOLATION: Sliders update ONLY the isolated DaVinci Game-Script Studio.
    // Master Pick Board & Main Inspector Model Proj/EV/Badges remain 100% locked to Tip/Balls Deep!
    patchDaVinciStudioCustomLive(gameId, "football");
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

window.setLeagueFilter = function(lg, event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    const targetLg = (lg === "NCAA" || lg === "NCAAF") ? "NCAA" : (lg === "ALL" ? "ALL" : "NFL");
    AppState.leagueFilter = targetLg;
    AppState.filters.nfl = (targetLg === "ALL" || targetLg === "NFL");
    AppState.filters.ncaa = (targetLg === "ALL" || targetLg === "NCAA");
    if (targetLg === "NFL" && AppState.ledgerStageTab === "BOWLS_CFP") AppState.ledgerStageTab = "ALL";
    if (targetLg === "NCAA" && AppState.ledgerStageTab === "PLAYOFFS") AppState.ledgerStageTab = "ALL";
    syncSportSwitcherUI();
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

function syncBodyScrollLock() {
    const slip = document.getElementById("slip-drawer");
    const doss = document.getElementById("dossier-drawer");
    const wrap = document.getElementById("inspector-wrap");
    const anyOpen = Boolean(
        (slip && slip.classList.contains("open")) ||
        (doss && doss.classList.contains("open")) ||
        (wrap && wrap.classList.contains("mobile-open"))
    );
    if (document.body) document.body.classList.toggle("dp-scroll-lock", anyOpen);
}

window.selectPick = function(propKey, openMobileSheet = false) {
    hideDixPixPopover();
    AppState.selectedPropKey = propKey;
    renderPicksFeed();
    renderPickInspector();
    syncSelectedLivePbp(false);
    if (openMobileSheet && window.innerWidth <= 960) {
        const wrap = document.getElementById("inspector-wrap");
        const bd = document.getElementById("drawer-backdrop");
        if (wrap) wrap.classList.add("mobile-open");
        if (bd) bd.classList.add("open");
    }
    syncBodyScrollLock();
};

window.closeMobileInspector = function() {
    const wrap = document.getElementById("inspector-wrap");
    const slip = document.getElementById("slip-drawer");
    const doss = document.getElementById("dossier-drawer");
    const bd = document.getElementById("drawer-backdrop");
    if (wrap) wrap.classList.remove("mobile-open");
    if (bd && (!slip || !slip.classList.contains("open")) && (!doss || !doss.classList.contains("open"))) {
        bd.classList.remove("open");
    }
    syncBodyScrollLock();
};

window.toggleSlipDrawer = function(open) {
    hideDixPixPopover();
    const drawer = document.getElementById("slip-drawer");
    const bd = document.getElementById("drawer-backdrop");
    const wrap = document.getElementById("inspector-wrap");
    const doss = document.getElementById("dossier-drawer");
    if (wrap && open) wrap.classList.remove("mobile-open");
    if (doss && open) doss.classList.remove("open");
    if (drawer) drawer.classList.toggle("open", Boolean(open));
    if (bd) bd.classList.toggle("open", Boolean(open));
    syncBodyScrollLock();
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
    syncBodyScrollLock();
};

window.closeAllOverlays = function() {
    if (typeof closeBadgeClickPopup === "function") closeBadgeClickPopup();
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

    // LIVE CARRY-FORWARD RECOVERY (Football): Resurrect any in-progress NFL/NCAAF game from historical_ledger.entries
    // if an upstream feed dropped it at kickoff so live games stay pinned on the Main Picks board until FINAL!
    const _fbRawGamesWithLive = (() => {
        const ledEnts = (AppState.rawPayload.historical_ledger && AppState.rawPayload.historical_ledger.entries) || {};
        const _buildFbLedgerFallback = (e, lid) => {
            if (!e || e.status === "FINAL") return null;
            const snap = e.pre_kick_snapshot;
            if (!snap || snap.vegas_home_spread === undefined || snap.vegas_home_spread === null) return null;
            const lg = String(e.league || (lid.startsWith("NCAA_") ? "NCAA" : "NFL")).toUpperCase();
            if (lg !== "NFL" && lg !== "NCAA") return null;
            const ac = cleanTeamCode(e.away_team || "");
            const hc = cleanTeamCode(e.home_team || "");
            if (!ac || !hc) return null;
            const vHsp = Number(snap.vegas_home_spread);
            const vTot = Number(snap.vegas_total_line || 44.5);
            const sr = e.spread_record || {};
            const tr = e.total_record || {};
            const mr = e.ml_record || {};
            const spTeam = cleanTeamCode(sr.pick_team || hc);
            const spIsH = (spTeam === hc);
            const spTier = sr.tier_badge || "TOO_CLOSE";
            const totTier = tr.tier_badge || "TOO_CLOSE";
            const propsB = [
                {
                    player: `${hc} Spread (${fmtSigned(vHsp, 1)}) (${hc} vs ${ac})`,
                    market_type: "spread", base_line: vHsp, base_odds_over: Number(sr.odds || -110), base_odds_under: -110,
                    tier_badge: spIsH ? spTier : (spTier === "DIVERGENCE" ? "DIVERGENCE" : "TOO_CLOSE"),
                    divergence_quarantined: (spTier === "DIVERGENCE"),
                    is_diamond: Boolean(spIsH && sr.is_diamond),
                    conv_tier: spIsH ? (sr.conv_tier || "") : "",
                    conv_label: spIsH ? (sr.conv_label || "") : "",
                    flagship_slot: spIsH ? (sr.flagship_slot || "") : ""
                },
                {
                    player: `${ac} Spread (${fmtSigned(-vHsp, 1)}) (${ac} @ ${hc})`,
                    market_type: "spread", base_line: -vHsp, base_odds_over: Number(sr.odds || -110), base_odds_under: -110,
                    tier_badge: !spIsH ? spTier : (spTier === "DIVERGENCE" ? "DIVERGENCE" : "TOO_CLOSE"),
                    divergence_quarantined: (spTier === "DIVERGENCE"),
                    is_diamond: Boolean(!spIsH && sr.is_diamond),
                    conv_tier: !spIsH ? (sr.conv_tier || "") : "",
                    conv_label: !spIsH ? (sr.conv_label || "") : "",
                    flagship_slot: !spIsH ? (sr.flagship_slot || "") : ""
                },
                {
                    player: `${ac}@${hc} Total (${tr.tip_direction || "O"} ${vTot}) (${ac} @ ${hc})`,
                    market_type: "total", base_line: vTot, base_odds_over: Number(tr.odds || -110), base_odds_under: -110,
                    tier_badge: totTier, divergence_quarantined: (totTier === "DIVERGENCE"),
                    is_diamond: Boolean(tr.is_diamond),
                    conv_tier: tr.conv_tier || "", conv_label: tr.conv_label || "",
                    flagship_slot: tr.flagship_slot || ""
                }
            ];
            if (snap.home_ml_odds !== null && snap.home_ml_odds !== undefined && snap.away_ml_odds !== null && snap.away_ml_odds !== undefined) {
                const hMl = Math.round(Number(snap.home_ml_odds));
                const aMl = Math.round(Number(snap.away_ml_odds));
                propsB.push({
                    player: `${hc} ML (${hMl > 0 ? "+" : ""}${hMl}) (${hc} vs ${ac})`,
                    team: hc, market_type: "moneyline", is_away_player: false, base_line: 0,
                    base_odds_over: hMl, base_odds_under: aMl, is_underdog: (hMl > 0),
                    tier_badge: (cleanTeamCode(mr.pick_team || "") === hc) ? (mr.tier_badge || "TOO_CLOSE") : "TOO_CLOSE"
                });
                propsB.push({
                    player: `${ac} ML (${aMl > 0 ? "+" : ""}${aMl}) (${ac} @ ${hc})`,
                    team: ac, market_type: "moneyline", is_away_player: true, base_line: 0,
                    base_odds_over: aMl, base_odds_under: hMl, is_underdog: (aMl > 0),
                    tier_badge: (cleanTeamCode(mr.pick_team || "") === ac) ? (mr.tier_badge || "TOO_CLOSE") : "TOO_CLOSE"
                });
            }
            return {
                game_id: e.game_id || lid, league: lg,
                is_card_locked: true, locked_at_utc: snap.locked_at_utc || "",
                home_team: hc, away_team: ac,
                home_full_name: e.home_full_name || hc, away_full_name: e.away_full_name || ac,
                commence_time: e.commence_time || "",
                kickoff_local_hour: snap.kickoff_local_hour || 13,
                hfa_base: snap.hfa_base, expected_plays: snap.expected_plays || 126,
                spread_divergence_pts: snap.spread_divergence_pts,
                divergence_alert: Boolean(snap.divergence_alert),
                v250_model: snap.v250_model || null,
                environmental_payload: snap.environmental_payload || {},
                circadian_payload: snap.circadian_payload || {},
                team_telemetry: snap.team_telemetry || { home: {}, away: {} },
                props_board: propsB, _restoredFromLedger: true
            };
        };
        const fbLedByPair = {};
        Object.keys(ledEnts).forEach(lid => {
            const e = ledEnts[lid];
            if (!e || e.status === "FINAL" || !e.pre_kick_snapshot) return;
            const lg = String(e.league || (lid.startsWith("NCAA_") ? "NCAA" : "NFL")).toUpperCase();
            const pk = `${lg}_${[cleanTeamCode(e.away_team || ""), cleanTeamCode(e.home_team || "")].sort().join("__")}`;
            if (!fbLedByPair[pk]) fbLedByPair[pk] = { e, lid };
        });
        const list = AppState.rawPayload.games.map(gm => {
            const lg = String(gm.league || defaultLeague).toUpperCase();
            const ac = cleanTeamCode(gm.away_team || "");
            const hc = cleanTeamCode(gm.home_team || "");
            const pairKey = `${lg}_${[ac, hc].sort().join("__")}`;
            const dtKey = String(gm.commence_time || "").slice(0, 10);
            const espnM = getEspnScoreMatch(lg, `${ac} @ ${hc}`, gm.away_full_name || "", gm.home_full_name || "");
            const ledHit = fbLedByPair[pairKey];
            const fbFallback = ledHit ? _buildFbLedgerFallback(ledHit.e, ledHit.lid) : null;
            return _applyBrowserCardFreeze(`FB:${pairKey}:${dtKey}`, gm, espnM, fbFallback);
        });
        const seenFbPairs = new Set(list.map(gm => {
            const lg = String(gm.league || defaultLeague).toUpperCase();
            return `${lg}_${[cleanTeamCode(gm.away_team || ""), cleanTeamCode(gm.home_team || "")].sort().join("__")}`;
        }));
        const nowMs = Date.now();
        Object.keys(ledEnts).forEach(lid => {
            const e = ledEnts[lid];
            if (!e || e.status === "FINAL") return;
            const snap = e.pre_kick_snapshot;
            if (!snap || snap.vegas_home_spread === undefined || snap.vegas_home_spread === null) return;
            const lg = String(e.league || (lid.startsWith("NCAA_") ? "NCAA" : "NFL")).toUpperCase();
            if (lg !== "NFL" && lg !== "NCAA") return;
            const ac = cleanTeamCode(e.away_team || "");
            const hc = cleanTeamCode(e.home_team || "");
            if (!ac || !hc) return;
            const pairKey = `${lg}_${[ac, hc].sort().join("__")}`;
            if (seenFbPairs.has(pairKey)) return;

            const commMs = e.commence_time ? Date.parse(e.commence_time) : NaN;
            const hrsSince = !isNaN(commMs) ? ((nowMs - commMs) / 3600000) : 99;
            const espnM = getEspnScoreMatch(lg, `${ac} @ ${hc}`, e.away_full_name || "", e.home_full_name || "");
            if (espnM && espnM.state === "post") return;
            const isLiveNow = Boolean(espnM && espnM.state === "in");
            if (!isLiveNow && !(hrsSince >= -0.05 && hrsSince <= 5.5)) return;

            const vHsp = Number(snap.vegas_home_spread);
            const vTot = Number(snap.vegas_total_line || 44.5);
            const sr = e.spread_record || {};
            const tr = e.total_record || {};
            const mr = e.ml_record || {};
            const spTeam = cleanTeamCode(sr.pick_team || hc);
            const spIsH = (spTeam === hc);
            const spTier = sr.tier_badge || "TOO_CLOSE";
            const totTier = tr.tier_badge || "TOO_CLOSE";
            const propsB = [
                {
                    player: `${hc} Spread (${fmtSigned(vHsp, 1)}) (${hc} vs ${ac})`,
                    market_type: "spread", base_line: vHsp, base_odds_over: Number(sr.odds || -110), base_odds_under: -110,
                    tier_badge: spIsH ? spTier : (spTier === "DIVERGENCE" ? "DIVERGENCE" : "TOO_CLOSE"),
                    divergence_quarantined: (spTier === "DIVERGENCE"),
                    is_diamond: Boolean(spIsH && sr.is_diamond),
                    conv_tier: spIsH ? (sr.conv_tier || "") : "",
                    conv_label: spIsH ? (sr.conv_label || "") : "",
                    flagship_slot: spIsH ? (sr.flagship_slot || "") : ""
                },
                {
                    player: `${ac} Spread (${fmtSigned(-vHsp, 1)}) (${ac} @ ${hc})`,
                    market_type: "spread", base_line: -vHsp, base_odds_over: Number(sr.odds || -110), base_odds_under: -110,
                    tier_badge: !spIsH ? spTier : (spTier === "DIVERGENCE" ? "DIVERGENCE" : "TOO_CLOSE"),
                    divergence_quarantined: (spTier === "DIVERGENCE"),
                    is_diamond: Boolean(!spIsH && sr.is_diamond),
                    conv_tier: !spIsH ? (sr.conv_tier || "") : "",
                    conv_label: !spIsH ? (sr.conv_label || "") : "",
                    flagship_slot: !spIsH ? (sr.flagship_slot || "") : ""
                },
                {
                    player: `${ac}@${hc} Total (${tr.tip_direction || "O"} ${vTot}) (${ac} @ ${hc})`,
                    market_type: "total", base_line: vTot, base_odds_over: Number(tr.odds || -110), base_odds_under: -110,
                    tier_badge: totTier, divergence_quarantined: (totTier === "DIVERGENCE"),
                    is_diamond: Boolean(tr.is_diamond),
                    conv_tier: tr.conv_tier || "", conv_label: tr.conv_label || "",
                    flagship_slot: tr.flagship_slot || ""
                }
            ];
            if (snap.home_ml_odds !== null && snap.home_ml_odds !== undefined && snap.away_ml_odds !== null && snap.away_ml_odds !== undefined) {
                const hMl = Math.round(Number(snap.home_ml_odds));
                const aMl = Math.round(Number(snap.away_ml_odds));
                propsB.push({
                    player: `${hc} ML (${hMl > 0 ? "+" : ""}${hMl}) (${hc} vs ${ac})`,
                    team: hc, market_type: "moneyline", is_away_player: false, base_line: 0,
                    base_odds_over: hMl, base_odds_under: aMl, is_underdog: (hMl > 0),
                    tier_badge: (cleanTeamCode(mr.pick_team || "") === hc) ? (mr.tier_badge || "TOO_CLOSE") : "TOO_CLOSE"
                });
                propsB.push({
                    player: `${ac} ML (${aMl > 0 ? "+" : ""}${aMl}) (${ac} @ ${hc})`,
                    team: ac, market_type: "moneyline", is_away_player: true, base_line: 0,
                    base_odds_over: aMl, base_odds_under: hMl, is_underdog: (aMl > 0),
                    tier_badge: (cleanTeamCode(mr.pick_team || "") === ac) ? (mr.tier_badge || "TOO_CLOSE") : "TOO_CLOSE"
                });
            }
            seenFbPairs.add(pairKey);
            list.push({
                game_id: e.game_id || lid, league: lg,
                home_team: hc, away_team: ac,
                home_full_name: e.home_full_name || hc, away_full_name: e.away_full_name || ac,
                commence_time: e.commence_time || "",
                kickoff_local_hour: snap.kickoff_local_hour || 13,
                hfa_base: snap.hfa_base,
                expected_plays: snap.expected_plays || 126,
                spread_divergence_pts: snap.spread_divergence_pts,
                divergence_alert: Boolean(snap.divergence_alert),
                v250_model: snap.v250_model || null,
                environmental_payload: snap.environmental_payload || {},
                circadian_payload: snap.circadian_payload || {},
                team_telemetry: snap.team_telemetry || { home: {}, away: {} },
                props_board: propsB,
                _restoredFromLedger: true
            });
        });
        return list;
    })();

    const eligibleGamesForCutoff = _fbRawGamesWithLive.filter(g => shouldIncludeGame(g, defaultLeague));
    AppState.mnfCutoffMs = computeUpcomingMnfCutoffMs(eligibleGamesForCutoff);

    AppState.processedGames = [];
    AppState.processedProps = [];

    _fbRawGamesWithLive.forEach(game => {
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
            // v274.12 UNIFIED PROJECTION LOCK: Tip, Balls Deep & DaVinci share ONE authoritative model projection!
            // DaVinci sliders live strictly inside the isolated DaVinci Game-Script Studio.
            const m9 = m9Bd;

            const _vmAuth = game.v250_model || null;
            const _vmVer = String((_vmAuth && _vmAuth.engine_version) || "");
            const _useAuthV253OrV1 = Boolean(_vmAuth && (_vmVer.startsWith("v253.") || _vmVer.startsWith("v1.")));
            if (_useAuthV253OrV1) {
                const _authSp = (_vmAuth.fair_home_sp !== undefined && _vmAuth.fair_home_sp !== null)
                    ? Number(_vmAuth.fair_home_sp)
                    : ((_vmAuth.c4_fair_sp !== undefined && _vmAuth.c4_fair_sp !== null) ? Number(_vmAuth.c4_fair_sp) : null);
                if (_authSp !== null && !isNaN(_authSp)) {
                    // v274.3+ ZERO-DOUBLE-COUNT AUTH LOCK: v253.x NFL & v1.x NCAA Python engines already bake M11
                    // and intentionally retire noisy M12/M13 spread overlays; keep Tip & Balls Deep 1:1 with Python!
                    const _baseSp = Number(_authSp.toFixed(2));
                    const _dvOnlyDelta = Number((m9.fairHomeSpread - m9Bd.fairHomeSpread).toFixed(2));
                    m9Base.fairHomeSpread = _baseSp;
                    m9Bd.fairHomeSpread = _baseSp;
                    m9.fairHomeSpread = _baseSp;
                }
            } else if (gameLeague === "NCAA") {
                // Fallback safety: bake portal_optout_pts directly into JS fairHomeSpread so ghost pre-opt-out lines can NEVER render
                const _hOpt = Number(homeTel.portal_optout_pts || 0);
                const _aOpt = Number(awayTel.portal_optout_pts || 0);
                const _netHomeOptShift = Number((-(_hOpt - _aOpt)).toFixed(2));
                if (Math.abs(_netHomeOptShift) >= 0.05) {
                    m9Base.fairHomeSpread = Number((m9Base.fairHomeSpread + _netHomeOptShift).toFixed(2));
                    m9Bd.fairHomeSpread = Number((m9Bd.fairHomeSpread + _netHomeOptShift).toFixed(2));
                    m9.fairHomeSpread = Number((m9.fairHomeSpread + _netHomeOptShift).toFixed(2));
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
            }

            const m13Details = (mode === "davinci" ? m9.m13Details : m9Bd.m13Details) || {
                mRiseMultiplier: 1.0, mRiseDog: 1.0, mRiseFav: 1.0, mRiseSignedHomeDelta: 0.0,
                deltaContext: 0.0, dogHavocRatio: 1.0, riseHomeSpreadAdj: 0.0,
                propMeanMultDog: 1.0, propMeanMultFav: 1.0, m11OverrideApplied: false, coachSyncBlocked: false
            };

            const thirdStringTeamClean = m9Base.thirdStringTeam ? cleanTeamCode(m9Base.thirdStringTeam) : null;
            const weatherImpact = computeWeatherImpact(envPayload, m7, elevBd, {
                circPayload,
                awayTeam: cleanAway,
                homeTeam: cleanHome,
                neutralSite: Boolean(game.neutral_site || (envPayload && envPayload.neutral_site)),
                venueName: game.venue_name || ""
            });

            const gameRecord = {
                gameId: game.game_id,
                league: gameLeague,
                isCardLocked: Boolean(game.is_card_locked),
                lockedAtUtc: game.locked_at_utc || "", 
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
                optoutBakedIn: Boolean(game.optout_baked_in || (game.v250_model && game.v250_model.optout_baked_in) || Math.abs(Number(homeTel.portal_optout_pts || 0)) >= 0.05 || Math.abs(Number(awayTel.portal_optout_pts || 0)) >= 0.05),
                portalOptouts: Array.isArray(game.portal_optout_summary) ? game.portal_optout_summary : [],
                v250Model: game.v250_model || null,
                venueName: game.venue_name || "",
                neutralSite: Boolean(game.neutral_site),
                venueCheck: game.venue_check || null,
                venueMismatchAlert: Boolean(game.venue_mismatch_alert),
                lateWeatherShift: Boolean(game.late_weather_shift),
                lateWeatherShiftNote: String(game.late_weather_shift_note || ""),
                homeTel,
                awayTel,
                whyBullets: game.why_bullets || null,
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
                    const effHomeSp = m9Bd.fairHomeSpread;
                    const lgE = (typeof getLeagueEngine === "function") ? getLeagueEngine(gameLeague) : null;
                    const pFn = (gap) => (lgE && typeof lgE.mlWinProb === "function") ? lgE.mlWinProb(gap) : ((lgE && gameLeague === "NCAA") ? lgE.winProb(gap) : calcPointGapWinProb(gap));
                    const pickHome = (effHomeSp <= 0);
                    const winProb = pFn(Math.abs(effHomeSp));
                    const isDog = Boolean((pickHome && vegasHomeSpread > 0) || (!pickHome && vegasHomeSpread < 0));
                    const _mlVetoed = Boolean(
                        (game.v250_model && (game.v250_model.bowl_dog_guard || game.v250_model.ny6_cfp_guard)) ||
                        (Array.isArray(game.props_board) && game.props_board.some(x => x.conv_tier === "BOWL_DOG_GUARD" || x.conv_tier === "BOWL_ML_GUARD" || x.conv_tier === "NY6_CFP_GUARD" || x.conv_tier === "FIGHT_HOT_VETO"))
                    );
                    return {
                        mlWinnerTeam: pickHome ? cleanHome : cleanAway,
                        mlTipWinnerTeam: (m9Base.fairHomeSpread <= 0) ? cleanHome : cleanAway,
                        mlWinnerProbPct: Number((winProb * 100.0).toFixed(1)),
                        mlIsDog: isDog,
                        mlIsUpset: Boolean(isDog && !_mlVetoed)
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
                        bdProjectedLine = isHomeSpread ? m9Bd.fairHomeSpread : Number((-m9Bd.fairHomeSpread).toFixed(2));
                        baseProjectedLine = bdProjectedLine;
                        finalCalculatedLine = bdProjectedLine;

                        const lgEng = (typeof getLeagueEngine === "function") ? getLeagueEngine(gameLeague) : null;
                        const probFn = (gap) => (lgEng && gameLeague === "NCAA") ? lgEng.winProb(gap) : calcPointGapWinProb(gap);
                        bdModelProb = probFn(vegasLine - bdProjectedLine);
                        tipModelProb = bdModelProb;
                        activeModelProb = bdModelProb;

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
                        baseProjectedLine = bdProjectedLine;
                        tipModelProb = bdModelProb;
                        finalCalculatedLine = bdProjectedLine;
                        activeModelProb = bdModelProb;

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
                        bdProjectedLine = isHomeMl ? m9Bd.fairHomeSpread : Number((-m9Bd.fairHomeSpread).toFixed(2));
                        baseProjectedLine = bdProjectedLine;
                        finalCalculatedLine = bdProjectedLine;

                        const lgMlEng = (typeof getLeagueEngine === "function") ? getLeagueEngine(gameLeague) : null;
                        const mlProbFn = (gap) => (lgMlEng && typeof lgMlEng.mlWinProb === "function") ? lgMlEng.mlWinProb(gap) : ((lgMlEng && gameLeague === "NCAA") ? lgMlEng.winProb(gap) : calcPointGapWinProb(gap));
                        bdModelProb = mlProbFn(0.0 - bdProjectedLine);
                        tipModelProb = bdModelProb;
                        activeModelProb = bdModelProb;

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
                    const _vEngStr = String((game.v250_model && game.v250_model.engine_version) || "");
                    const _isIsolatedV253OrV1 = Boolean(_vEngStr.startsWith("v253.") || _vEngStr.startsWith("v1."));
                    const _isCustomDvEarly = false;
                    if (_isIsolatedV253OrV1 && prop.model_win_prob !== undefined && prop.model_win_prob !== null && (prop.market_type === "spread" || prop.market_type === "total" || prop.market_type === "moneyline")) {
                        const _calP = Math.max(0.005, Math.min(0.995, Number(prop.model_win_prob)));
                        const _bdShift = Math.max(-0.04, Math.min(0.04, bdModelProb - tipModelProb));
                        tipModelProb = _calP;
                        bdModelProb = Math.max(0.005, Math.min(0.995, _calP + _bdShift));
                        activeModelProb = (mode === "tip") ? tipModelProb : bdModelProb;
                    }
                    const mlOddsVal = Number(prop.base_odds_over || -110);
                    const isUnderdogMl = Boolean(prop.market_type === "moneyline" && (prop.is_underdog || mlOddsVal > 0));
                    const mlCredFloor = isUnderdogMl ? ML_DOG_SMASH_FLOOR : 0.48;
                    const mlCredible = Boolean(prop.market_type !== "moneyline" || (_isIsolatedV253OrV1 && prop.tier_badge === "SMASH") || (activeModelProb >= mlCredFloor && mlOddsVal <= 300));
                    const _propGuardVetoed = Boolean(prop.conv_tier === "BOWL_DOG_GUARD" || prop.conv_tier === "BOWL_ML_GUARD" || prop.conv_tier === "NY6_CFP_GUARD" || prop.conv_tier === "FIGHT_HOT_VETO");
                    const isUpsetMlPick = _propGuardVetoed
                        ? false
                        : ((_isIsolatedV253OrV1 && !_isCustomDvEarly && prop.market_type === "moneyline" && prop.is_upset_pick !== undefined)
                            ? Boolean(prop.is_upset_pick)
                            : Boolean(prop.market_type === "moneyline" && isUnderdogMl && activeModelProb > 0.50 && prop.is_upset_pick !== false));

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
                    let tipBadge = gatekeeper.blocked ? "PASS" : ((rawTipTier === "SMASH" && !tipCredible) ? "TOO_CLOSE" : rawTipTier);
                    let activeBadge = gatekeeper.blocked ? "PASS" : ((rawActiveTier === "SMASH" && !mlCredible) ? "TOO_CLOSE" : rawActiveTier);
                    // Honor NFL v253.2 & NCAA v1.0 validated SMASH / Guardrail stamps across Spread, Total & ML when not custom DaVinci
                    const isCustomDv = false;
                    if (_propGuardVetoed) {
                        tipBadge = "TOO_CLOSE";
                        if (!isCustomDv) activeBadge = "TOO_CLOSE";
                    } else if (!gatekeeper.blocked && !isDivQuarantine && (prop.market_type === "spread" || prop.market_type === "total" || ((gameLeague === "NFL" || gameLeague === "NCAA") && prop.market_type === "moneyline"))) {
                        if (prop.tier_badge === "SMASH") {
                            tipBadge = "SMASH";
                            if (!isCustomDv) activeBadge = "SMASH";
                        } else if (prop.tier_badge === "TOO_CLOSE" && (tipBadge === "SMASH" || activeBadge === "SMASH")) {
                            tipBadge = "TOO_CLOSE";
                            if (!isCustomDv) activeBadge = "TOO_CLOSE";
                        }
                    }
                    const propFlags = Array.isArray(gatekeeper.flags) ? [...gatekeeper.flags] : [];
                    if (isDivQuarantine) {
                        tipBadge = "DIVERGENCE";
                        const activeGapPts = Math.abs(vegasLine - finalCalculatedLine);
                        if (!isCustomDv || activeGapPts > TOP25_SPREAD_DIVERGENCE_CAP) {
                            activeBadge = "DIVERGENCE";
                        }
                        propFlags.push(`Market Divergence Quarantine (${Number(gameRecord.spreadDivergencePts || Math.abs(vegasLine - baseProjectedLine)).toFixed(1)} pts) — Quarantined from SMASH, 6-Pack & Ceilings. Verify QB/injury wire before firing.`);
                    }

                    AppState.processedProps.push({
                        propKey,
                        gameRecord,
                        commenceTime: game.commence_time,
                        commenceMs: game.commence_time ? (new Date(game.commence_time).getTime() || 0) : 0,
                        isCurrentWeek,
                        weekLabel: gameRecord.weekLabel,
                        gameId: game.game_id,
                        league: gameLeague,
                        matchup: gameRecord.matchup,
                        homeTeam: cleanHome,
                        awayTeam: cleanAway,
                        pickTeamCode,
                        shortTitle,
                        lineDisplay,
                        player: tipDisplayLabel,
                        activePlayerLabel: activeDisplayLabel,
                        marketType: prop.market_type,
                        baseLine: vegasLine,
                        baseOdds: activeSideOdds,
                        isHomeSpread,
                        tipProjectedMean: baseProjectedLine,
                        tipModelPct: Number((tipModelProb * 100).toFixed(2)),
                        tipEvPct,
                        tipBadge,
                        projectedMean: finalCalculatedLine,
                        bdProjectedMean: bdProjectedLine,
                        vigFreePct: Number((vigFreeOver * 100).toFixed(2)),
                        bdModelPct: Number((bdModelProb * 100).toFixed(2)),
                        bdEvPct: Number(m2Bd.evPercentage.toFixed(2)),
                        safeFloorHookNum,
                        safeFloorLabel,
                        safeFloorOdds,
                        safeFloorWinPct,
                        safeFloorEvPct,
                        keyAltMer,
                        keyAltNote,
                        tier2Line,
                        tier2ProbPct,
                        tier2Approved,
                        tier2Mode,
                        tier2Label,
                        totalRegime,
                        ceilingHookNum,
                        bdAltLabel: bdAltLineLabel,
                        bdAltEvPct: Number(m2BdAlt.evPercentage.toFixed(2)),
                        activeModelPct: Number((activeModelProb * 100).toFixed(2)),
                        activeModelProbRaw: activeModelProb,
                        evPct: activeEvPct,
                        quarterKellyPct: gatekeeper.blocked ? 0.0 : Number(m2Active.quarterKellyStakePct.toFixed(2)),
                        isKellyCapped: Boolean(m2Active.isKellyCapped && !gatekeeper.blocked),
                        tierBadge: activeBadge,
                        isLean: Boolean(
                            activeBadge === "TOO_CLOSE" &&
                            !gatekeeper.blocked &&
                            !isDivQuarantine &&
                            (
                                (prop.market_type === "spread" && (vegasLine - finalCalculatedLine) >= (gameLeague === "NCAA" ? 1.75 : 1.0)) ||
                                (prop.market_type === "total" && Math.abs(finalCalculatedLine - vegasLine) >= (gameLeague === "NCAA" ? 2.0 : 1.5)) ||
                                (prop.market_type === "moneyline" && activeModelProb >= 0.525 && activeEvPct >= 0.0)
                            )
                        ),
                        gatekeeperBlocked: gatekeeper.blocked,
                        gatekeeperAction: gatekeeper.action,
                        gatekeeperFlags: propFlags,
                        divergenceQuarantined: isDivQuarantine,
                        isUnderdogMl,
                        isUpsetMlPick,
                        // v274.2 TOL@GASO BADGE-SIDE LOCK: Spread badges strictly lock to the favored model side (never bleed across sides!)
                        ...(() => {
                            const _vmG = game.v250_model || {};
                            const _ubG = _vmG.unit_breakdown || {};
                            const _nflReg = String(_vmG.nfl_regime || _ubG.nfl_regime || "").toUpperCase();
                            const _ncaaReg = String(_vmG.ncaa_regime || (_vmG.ncaa_breakdown && _vmG.ncaa_breakdown.ncaa_regime) || "").toUpperCase();
                            const _onModelSpSide = (prop.market_type !== "spread")
                                ? true
                                : ((_vmG.pick_home !== undefined && _vmG.pick_home !== null)
                                    ? (Boolean(_vmG.pick_home) === Boolean(isHomeSpread))
                                    : ((vegasLine - finalCalculatedLine) >= 0.0));
                            let gmTier = _onModelSpSide ? String(prop.gold_mine_tier || "") : "";
                            let gmLabel = _onModelSpSide ? stripUiEmojis(prop.gold_mine_label || "") : "";
                            let gmMeta = _onModelSpSide ? (prop.gold_mine_meta || null) : null;
                            let isGm = Boolean(_onModelSpSide && prop.is_gold_mine && !_propGuardVetoed && !isDivQuarantine);
                            if (!isGm && _onModelSpSide && !_propGuardVetoed && !isDivQuarantine) {
                                // v253.5: Retired blind GOLD_MINE_ROAD_DOG client fallback (49.2% Snap / 34.6% HO bleed).
                                if (gameLeague === "NFL" && prop.market_type === "moneyline" && _nflReg === "R4_PLAYOFFS" && (prop.conv_tier === "DIAMOND_R4_RAW_DOG" || prop.conv_tier === "GOLD_MINE_PLAYOFF_RAW_DOG" || (isUpsetMlPick && activeBadge === "SMASH"))) {
                                    isGm = true;
                                    gmTier = "GOLD_MINE_PLAYOFF_RAW_DOG";
                                } else if (gameLeague === "NCAA" && prop.market_type === "spread" && _ncaaReg === "CONF_CHAMP" && activeBadge === "SMASH" && Math.abs(vegasLine - baseProjectedLine) >= 3.5) {
                                    isGm = true;
                                    gmTier = "GOLD_MINE_CONF_CHAMP";
                                }
                            }
                            if (isGm && gmTier && !gmLabel && GOLD_MINE_PROFILES[gmTier]) {
                                gmLabel = GOLD_MINE_PROFILES[gmTier].shortLabel;
                            }
                            if (isGm && gmTier && !gmMeta) {
                                gmMeta = resolveGoldMineMeta(gmTier, null);
                            }
                            let axTier = _onModelSpSide ? String(prop.apex_tier || "") : "";
                            let axLabel = _onModelSpSide ? stripUiEmojis(prop.apex_label || "") : "";
                            let axMeta = _onModelSpSide ? (prop.apex_meta || null) : null;
                            let axLayers = _onModelSpSide ? Number(prop.apex_layers || 0) : 0;
                            let isAx = Boolean(_onModelSpSide && prop.is_apex_stack && !_propGuardVetoed && !isDivQuarantine);
                            if (!isAx && _onModelSpSide && !_propGuardVetoed && !isDivQuarantine) {
                                if (prop.market_type === "spread" && _vmG.sp_is_apex_stack && activeBadge === "SMASH") {
                                    isAx = true;
                                    axTier = String(_vmG.sp_apex_tier || "");
                                    axLabel = stripUiEmojis(_vmG.sp_apex_label || "");
                                    axMeta = _vmG.sp_apex_meta || null;
                                    axLayers = Number(_vmG.sp_apex_layers || 0);
                                } else if (prop.market_type === "total" && _vmG.tot_is_apex_stack && activeBadge === "SMASH") {
                                    isAx = true;
                                    axTier = String(_vmG.tot_apex_tier || "");
                                    axLabel = stripUiEmojis(_vmG.tot_apex_label || "");
                                    axMeta = _vmG.tot_apex_meta || null;
                                    axLayers = Number(_vmG.tot_apex_layers || 0);
                                } else if (gameLeague === "NCAA" && prop.market_type === "spread" && _ncaaReg === "CONF_CHAMP" && activeBadge === "SMASH" && Math.abs(vegasLine - baseProjectedLine) >= 3.5) {
                                    isAx = true;
                                    axTier = "APEX_NCAA_CONF_CHAMP";
                                }
                            }
                            if (isAx && axTier && !axLabel && APEX_STACK_PROFILES[axTier]) {
                                axLabel = APEX_STACK_PROFILES[axTier].shortLabel;
                            }
                            if (isAx && axTier && !axMeta) {
                                axMeta = resolveApexStackMeta(axTier, null);
                            }
                            if (isAx && !axLayers && axMeta) {
                                axLayers = Number(axMeta.layers || 0);
                            }
                            return {
                                isDiamond: Boolean(_onModelSpSide && prop.is_diamond && !_propGuardVetoed),
                                convTier: _onModelSpSide ? (prop.conv_tier || "") : "",
                                convLabel: _onModelSpSide ? stripUiEmojis(prop.conv_label || "") : "",
                                isGoldMine: isGm,
                                goldMineTier: gmTier,
                                goldMineLabel: gmLabel,
                                goldMineMeta: gmMeta,
                                isApexStack: isAx,
                                apexTier: axTier,
                                apexLabel: axLabel,
                                apexMeta: axMeta,
                                apexLayers: axLayers
                            };
                        })(),
                        isFavAnchor: Boolean(prop.is_fav_anchor),
                        isRrAnchor: Boolean(prop.is_rr_anchor || prop.is_fav_anchor),
                        anchorVehicles: Array.isArray(prop.anchor_vehicles) ? prop.anchor_vehicles : (prop.is_fav_anchor ? ["RR", "PATENT", "YANKEE", "LUCKY_15", "LUCKY_31", "HEINZ"] : []),
                        flagshipSlot: prop.flagship_slot || "",
                        porkysSlot: prop.porkys_slot || "",
                        lockedThursdayLine: (prop.locked_thursday_line !== undefined && prop.locked_thursday_line !== null) ? Number(prop.locked_thursday_line) : null,
                        lockedThursdayProj: (prop.locked_thursday_proj !== undefined && prop.locked_thursday_proj !== null) ? Number(prop.locked_thursday_proj) : null,
                        lockedThursdayEvPct: (prop.locked_thursday_ev_pct !== undefined && prop.locked_thursday_ev_pct !== null) ? Number(prop.locked_thursday_ev_pct) : null,
                        lateWeatherShift: Boolean(prop.late_weather_shift || game.late_weather_shift),
                        lateWeatherShiftNote: String(prop.late_weather_shift_note || game.late_weather_shift_note || ""),
                        psiBd,
                        psiActive: psi11_12
                    });
                });
            }
        } catch (gameErr) {
            console.error("DixPix Game Render Skip:", game && game.game_id, gameErr);
        }
    });

    // Lock Main Stage Flagship 6-Pack & Porky's 5-Pack to pre-kickoff current-week games
    const nowMs = Date.now();
    const isPreKickoffGame = (g) => {
        if (g.isCardLocked) return false;
        if (!g.commenceTime) return true;
        const kickMs = new Date(g.commenceTime).getTime();
        return isNaN(kickMs) || kickMs > (nowMs + CARD_LOCK_LEAD_MS);
    };
    const currentWeekGames = AppState.processedGames.filter(g => g.isCurrentWeek && isPreKickoffGame(g));
    const activeWeekPool = currentWeekGames.length > 0 ? currentWeekGames : AppState.processedGames.filter(isPreKickoffGame);

    const bestPlayPerGame = [];
    const trapPairsPool = [];

    activeWeekPool.forEach(g => {
        const isExtremeNcaaOutlier = Boolean(g.divergenceAlert || g.top25SpreadQuarantined || (g.league === "NCAA" && Number(g.spreadDivergencePts || 0) >= 14.0));
        const gameSpreads = isExtremeNcaaOutlier ? [] : AppState.processedProps.filter(
            p => p.gameId === g.gameId && p.marketType === "spread" && !p.divergenceQuarantined && p.tipBadge !== "DIVERGENCE" && p.convTier !== "BOWL_DOG_GUARD" && p.convTier !== "BOWL_ML_GUARD" && p.convTier !== "NY6_CFP_GUARD" && p.convTier !== "FIGHT_HOT_VETO" && Math.abs(p.baseLine) <= BLOWOUT_SMASH_CAP && Math.abs(p.baseOdds || -110) < 220
        );
        const gameTotals = AppState.processedProps.filter(
            p => p.gameId === g.gameId && p.marketType === "total" && !p.gatekeeperBlocked && !p.divergenceQuarantined && p.tipBadge !== "DIVERGENCE" && Math.abs(p.baseOdds || -110) < 220
        );

        const gameCandidates = [];
        if (gameSpreads.length > 0) {
            gameSpreads.sort(compareModelSideFirst);
            const bestSide = gameSpreads[0];
            const worstSide = gameSpreads[gameSpreads.length - 1];
            if (!bestSide.gatekeeperBlocked) gameCandidates.push(bestSide);
            if (gameSpreads.length > 1 && worstSide.tipEvPct <= PASS_EV_CUTOFF) {
                trapPairsPool.push({ trapProp: worstSide, fadeProp: bestSide });
            }
        }
        if (gameTotals.length > 0) {
            gameTotals.sort((a, b) => b.tipEvPct - a.tipEvPct);
            gameCandidates.push(gameTotals[0]);
        }
        if (gameCandidates.length > 0) {
            gameCandidates.sort(compareFootballFlagship);
            bestPlayPerGame.push(gameCandidates[0]);
        }
    });

    // Honor frozen Thursday Weekly 6-Pack Lock from data.json when present (never silently drop locked picks!)
    const thuLock = (AppState.rawPayload && AppState.rawPayload.weekly_6pack_lock) || null;
    const lockedMatched = [];
    if (thuLock && Array.isArray(thuLock.picks) && thuLock.picks.length > 0 && thuLock.is_locked) {
        thuLock.picks.forEach(lk => {
            const foundP = AppState.processedProps.find(p =>
                p.gameId === lk.game_id &&
                p.marketType === lk.market_type &&
                (lk.market_type === "total" || p.pickTeamCode === cleanTeamCode(lk.pick_team || ""))
            );
            if (foundP && foundP.tipBadge !== "DIVERGENCE" && !foundP.divergenceQuarantined && foundP.convTier !== "BOWL_DOG_GUARD" && foundP.convTier !== "BOWL_ML_GUARD" && foundP.convTier !== "NY6_CFP_GUARD" && foundP.convTier !== "FIGHT_HOT_VETO") {
                foundP.flagshipSlot = lk.slot || foundP.flagshipSlot;
                foundP.lockedThursdayLine = (lk.locked_line !== undefined && lk.locked_line !== null) ? Number(lk.locked_line) : foundP.baseLine;
                foundP.lockedThursdayProj = (lk.locked_proj !== undefined && lk.locked_proj !== null) ? Number(lk.locked_proj) : foundP.tipProjectedMean;
                foundP.lockedThursdayEvPct = (lk.locked_ev_pct !== undefined && lk.locked_ev_pct !== null) ? Number(lk.locked_ev_pct) : foundP.tipEvPct;
                if (lk.late_weather_shift) {
                    foundP.lateWeatherShift = true;
                    foundP.lateWeatherShiftNote = lk.late_weather_shift_note || foundP.lateWeatherShiftNote;
                    if (foundP.gameRecord) {
                        foundP.gameRecord.lateWeatherShift = true;
                        foundP.gameRecord.lateWeatherShiftNote = foundP.lateWeatherShiftNote;
                    }
                }
                lockedMatched.push(foundP);
            }
        });
    }

    if (lockedMatched.length > 0) {
        AppState.flagshipFivePack = lockedMatched;
    } else {
        bestPlayPerGame.sort(compareFootballFlagship);
        const selectedSix = [];
        const usedGameIds = new Set();
        let spreadCount = 0, totalCount = 0;

        for (const p of bestPlayPerGame) {
            if (selectedSix.length >= 6) break;
            if (usedGameIds.has(p.gameId)) continue;
            if (p.gameRecord && p.gameRecord.venueMismatchAlert) continue;
            if (p.marketType === "spread" && spreadCount >= 4) continue;
            if (p.marketType === "total" && totalCount >= 4) continue;
            selectedSix.push(p);
            usedGameIds.add(p.gameId);
            if (p.marketType === "spread") spreadCount++;
            else if (p.marketType === "total") totalCount++;
        }
        if (selectedSix.length < 6) {
            for (const p of bestPlayPerGame) {
                if (selectedSix.length >= 6) break;
                if (usedGameIds.has(p.gameId)) continue;
                if (p.gameRecord && p.gameRecord.venueMismatchAlert) continue;
                selectedSix.push(p);
                usedGameIds.add(p.gameId);
            }
        }
        selectedSix.sort(compareFootballFlagship);
        selectedSix.slice(0, 3).forEach((p, i) => { p.flagshipSlot = `MÉNAGE À TROIS #${i + 1}`; });
        selectedSix.slice(3, 6).forEach((p, i) => { p.flagshipSlot = `6-PACK FLEX #${i + 4}`; });
        AppState.flagshipFivePack = selectedSix;
    }

    trapPairsPool.sort((a, b) => a.trapProp.tipEvPct - b.trapProp.tipEvPct);
    AppState.porkysFivePack = trapPairsPool.slice(0, 6).map((pair, idx) => {
        const slotLabel = idx < 3 ? `DAY-SHIFT TRAP #${idx + 1}` : `KEEP IT IN YOUR PANTS #${idx + 1}`;
        pair.trapProp.porkysSlot = slotLabel;
        return { slotLabel, isTopThreeTrap: idx < 3, trapProp: pair.trapProp, fadeProp: pair.fadeProp };
    });

    // Ensure a valid active pick is selected for the Research Inspector
    const activeNonFinalProps = AppState.processedProps.filter(p => !isGameCompletedFinal(p.gameRecord));
    if (!AppState.selectedPropKey || !activeNonFinalProps.some(p => p.propKey === AppState.selectedPropKey)) {
        AppState.selectedPropKey = (AppState.flagshipFivePack[0] && AppState.flagshipFivePack[0].propKey)
            || (activeNonFinalProps[0] && activeNonFinalProps[0].propKey)
            || null;
    }

    if (isSliderDrag) {
        if (AppState.activeView === "picks") {
            renderPicksFeed();
            renderPickInspector();
        } else if (AppState.activeView === "fivepack") {
            renderFlagshipFivePack();
        } else if (AppState.activeView === "weather") {
            renderWeatherLab();
        } else if (AppState.activeView === "modules") {
            if (typeof renderCompendiumBoard === "function") renderCompendiumBoard();
            if (typeof renderTelemetryInspector === "function") renderTelemetryInspector();
        }
        if (typeof renderCombinatoricsDeck === "function") renderCombinatoricsDeck();
    } else {
        renderPicksFeed();
        renderPickInspector();
        renderFlagshipFivePack();
        renderWeatherLab();
        if (typeof renderCompendiumBoard === "function") renderCompendiumBoard();
        if (typeof renderTelemetryInspector === "function") renderTelemetryInspector();
        if (typeof renderCombinatoricsDeck === "function") renderCombinatoricsDeck();
        if (typeof renderHistoricalLedger === "function") renderHistoricalLedger();
        if (typeof renderFaqAccordion === "function") renderFaqAccordion();
        if (typeof renderLiveBottomTicker === "function") renderLiveBottomTicker();
    }
}

// ==========================================
// VIEW 1A: 1-TILE-PER-GAME MATCHUP CARDS (ALL MARKETS) + SINGLE-MARKET LEADERBOARD
// ==========================================
function getConfidenceScore(p) {
    if (!p) return -999;
    return Number((p.evPct * Math.pow(Math.max(0.05, p.activeModelProbRaw || 0.5), 1.5)).toFixed(3));
}

function getVisibleFeedProps() {
    const activeGames = AppState.processedGames.filter(g => !isGameCompletedFinal(g));
    const activeGameIds = new Set(activeGames.map(g => g.gameId));
    const pool = [];

    activeGames.forEach(g => {
        const gSpreads = AppState.processedProps
            .filter(p => p.gameId === g.gameId && p.marketType === "spread")
            .sort(compareModelSideFirst);
        const gTotals = AppState.processedProps
            .filter(p => p.gameId === g.gameId && p.marketType === "total");
        const gMls = AppState.processedProps
            .filter(p => p.gameId === g.gameId && p.marketType === "moneyline")
            .sort((a, b) => b.activeModelPct - a.activeModelPct);

        if (gSpreads[0]) pool.push(gSpreads[0]);
        if (gTotals[0]) pool.push(gTotals[0]);
        if (gMls.length > 0) {
            if (AppState.marketFilter === "moneyline") {
                gMls.forEach(m => pool.push(m));
            } else {
                // v267.2 RAW DOGS: Always display the model's >50% outright winner; every >50% Vegas dog is a Raw Dog
                pool.push(gMls[0]);
            }
        }
        AppState.processedProps
            .filter(p => p.gameId === g.gameId && p.marketType !== "spread" && p.marketType !== "total" && p.marketType !== "moneyline")
            .forEach(p => pool.push(p));
    });

    return pool.filter(p => {
        if (!activeGameIds.has(p.gameId)) return false;
        if (AppState.marketFilter !== "ALL" && p.marketType !== AppState.marketFilter) return false;
        if (AppState.smashOnly && p.tierBadge !== "SMASH") return false;
        if (AppState.weatherOnly && !(p.gameRecord && p.gameRecord.weatherImpact && p.gameRecord.weatherImpact.isEdge)) return false;
        if (AppState.searchQuery) {
            const hay = `${p.matchup} ${p.shortTitle} ${p.player} ${p.gameRecord.homeFullName} ${p.gameRecord.awayFullName}`.toLowerCase();
            if (!hay.includes(AppState.searchQuery)) return false;
        }
        return true;
    });
}

function sortFeedProps(list) {
    const arr = [...list];
    if (AppState.sortOrder === "prob") {
        arr.sort((a, b) => b.activeModelPct - a.activeModelPct);
    } else if (AppState.sortOrder === "weather") {
        arr.sort((a, b) => ((b.gameRecord && b.gameRecord.weatherImpact.score) || 0) - ((a.gameRecord && a.gameRecord.weatherImpact.score) || 0));
    } else if (AppState.sortOrder === "ev") {
        arr.sort((a, b) => getConfidenceScore(b) - getConfidenceScore(a));
    } else {
        // Default: Chronological Kickoff Order (Live in-play games pinned first, then earliest kickoff, tie-break confidence edge)
        arr.sort((a, b) => {
            const aLive = Boolean(getEspnScoreMatch(a.league, a.matchup) && getEspnScoreMatch(a.league, a.matchup).state === "in") ? 0 : 1;
            const bLive = Boolean(getEspnScoreMatch(b.league, b.matchup) && getEspnScoreMatch(b.league, b.matchup).state === "in") ? 0 : 1;
            if (aLive !== bLive) return aLive - bLive;
            const timeDiff = (a.commenceMs || 0) - (b.commenceMs || 0);
            if (timeDiff !== 0) return timeDiff;
            return getConfidenceScore(b) - getConfidenceScore(a);
        });
    }
    return arr;
}

function buildMarketCellHTML(p, labelTag, espnMatch = null) {
    if (!p) {
        return `<div class="market-cell" style="opacity:0.45; cursor:default;"><div class="mc-top"><span>${labelTag}</span></div><div class="mc-line" style="color:var(--text-3);">N/A</div><div class="mc-foot"><span style="color:var(--text-3);">--</span></div></div>`;
    }
    const isSel = (p.propKey === AppState.selectedPropKey);
    const inSlip = AppState.selectedParlayLegs.has(p.propKey);
    const col = getTierColor(p.tierBadge, p.isLean);
    const isMl = (p.marketType === "moneyline");
    const projTxt = isMl
        ? `${p.activeModelPct.toFixed(0)}% Win`
        : `Proj ${p.marketType === "spread" ? fmtSigned(p.projectedMean, 1) : Number(p.projectedMean).toFixed(1)}`;
    const cellTitle = isMl
        ? `${p.pickTeamCode} ${p.baseOdds > 0 ? "+" : ""}${p.baseOdds}`
        : (p.marketType === "spread" ? p.shortTitle : p.lineDisplay);
    const liveSubHTML = renderLiveOddsSubscriptHTML(p, espnMatch, false);

    return `
        <div class="market-cell ${isSel ? "selected" : ""}" data-tip-key="${registerTipHTML('mc_' + p.propKey, buildMarketCellTipHTML(p))}" onclick="window.selectPick('${p.propKey}', true)">
            <div class="mc-top">
                <span>${labelTag}</span>
                ${renderTierBadgeHTML(p.tierBadge, p.isLean)}
            </div>
            <div class="mc-line">${cellTitle}</div>
            ${liveSubHTML}
            <div class="mc-foot">
                <span style="color:${col}; font-weight:700;">${projTxt} · ${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(0)}%</span>
                <button type="button" class="mini-add-btn ${inSlip ? "in-slip" : ""}" title="${inSlip ? "Remove from Slip" : "Add to Slip"}" onclick="window.toggleParlayLeg('${p.propKey}', event)">${inSlip ? "✓" : "+"}</button>
            </div>
        </div>
    `;
}

function buildUnifiedMatchupCardHTML(gameBundle) {
    const { g, spreadProp, totalProp, mlProp } = gameBundle;
    const espnMatch = getEspnScoreMatch(g.league, g.matchup, g.awayFullName, g.homeFullName);
    const isLive = Boolean(espnMatch && espnMatch.state === "in");
    const isLockedPre = Boolean(!isLive && isCardLockedWindow(g.commenceTime, espnMatch, { is_card_locked: g.isCardLocked }));
    const preLockBadge = isLockedPre ? `<span class="badge b-muted" title="Card pre-game lines locked 3 min before kickoff">LOCKED</span>` : "";
    const hasSelected = [spreadProp, totalProp, mlProp].some(p => p && p.propKey === AppState.selectedPropKey);
    const slotProp = [spreadProp, totalProp].find(p => p && p.flagshipSlot);
    const slotBadge = slotProp
        ? `<span class="badge ${slotProp.flagshipSlot.includes("MÉNAGE") ? "b-gold" : "b-cyan"}">${slotProp.flagshipSlot.replace("MÉNAGE À TROIS", "MÉNAGE").replace("5-PACK ", "").replace("6-PACK ", "")}</span>`
        : "";
    const upsetBadge = (mlProp && mlProp.isUpsetMlPick)
        ? (AppState.activeMode === "tip" ? `<span class="badge b-gold">RAW DOG [LOCKED]</span>` : `<span class="badge b-gold">RAW DOG</span>`)
        : "";
    const customBadge = (AppState.activeMode === "davinci" && g.daVinciScript && g.daVinciScript.isCustom)
        ? `<span class="badge b-gold">CUSTOM</span>`
        : "";
    const _cardTipLocked = (AppState.activeMode === "tip");
    const optoutBadge = (Array.isArray(g.portalOptouts) && g.portalOptouts.length > 0)
        ? `<span class="badge b-gold" title="${_cardTipLocked ? "Balls Deep Only — Unlock to view Bowl Portal &amp; Opt-Out receipt" : g.portalOptouts.join(" | ").replace(/"/g, "&quot;")}">OPT-OUT/PORTAL</span>`
        : "";
    const lateWxBadge = g.lateWeatherShift
        ? `<span class="badge b-cyan" title="${String(g.lateWeatherShiftNote || "Late Weather Shift since Thu Lock").replace(/"/g, "&quot;")}">LATE WX SHIFT</span>`
        : "";
    const venueWarnBadge = g.venueMismatchAlert
        ? `<span class="badge b-pass" title="${String((g.venueCheck && g.venueCheck.note) || "ESPN vs theScore venue mismatch").replace(/"/g, "&quot;")}">VENUE CHECK</span>`
        : "";
    const backupKBadge = ((g.homeTel && g.homeTel.backup_kicker_alert) || (g.awayTel && g.awayTel.backup_kicker_alert))
        ? `<span class="badge b-pass" title="${_cardTipLocked ? "Balls Deep Only — Unlock to view Kicker P3 receipt" : [g.awayTel && g.awayTel.kicker_note, g.homeTel && g.homeTel.kicker_note].filter(Boolean).join(" | ").replace(/"/g, "&quot;")}">BACKUP K</span>`
        : "";
    const txnCardNotes = [
        ...((g.awayTel && Array.isArray(g.awayTel.txn_notes)) ? g.awayTel.txn_notes.map(n => `${g.awayTeam}: ${n}`) : []),
        ...((g.homeTel && Array.isArray(g.homeTel.txn_notes)) ? g.homeTel.txn_notes.map(n => `${g.homeTeam}: ${n}`) : [])
    ];
    const txnCardBadge = (txnCardNotes.length > 0 || (g.homeTel && g.homeTel.txn_alert) || (g.awayTel && g.awayTel.txn_alert))
        ? `<span class="badge b-cyan" title="${_cardTipLocked ? "Balls Deep Only — Unlock to view Roster TXN receipt" : txnCardNotes.join(" | ").replace(/"/g, "&quot;")}">TXN</span>`
        : "";
    const rwCardItems = [
        ...((g.awayTel && Array.isArray(g.awayTel.rotowire_wire)) ? g.awayTel.rotowire_wire.map(r => `${g.awayTeam}: ${r.headline}`) : []),
        ...((g.homeTel && Array.isArray(g.homeTel.rotowire_wire)) ? g.homeTel.rotowire_wire.map(r => `${g.homeTeam}: ${r.headline}`) : [])
    ];
    const rwCardBadge = rwCardItems.length > 0
        ? (_cardTipLocked
            ? `<span class="badge b-gold" title="Balls Deep Only — Unlock to view live RotoWire breaking blurbs">ROTOWIRE [LOCKED]</span>`
            : `<span class="badge b-cyan" title="${rwCardItems.join(" | ").replace(/"/g, "&quot;")}">ROTOWIRE</span>`)
        : "";
    const rosterCardBadge = _cardTipLocked
        ? `<span class="badge b-gold" title="Balls Deep Only — Unlock to open full Forensic Roster &amp; Unit Matchups">ROSTER [LOCKED]</span>`
        : `<span class="badge b-cyan" title="Open Forensic Lineup, Unit Matchups, RotoWire &amp; Injury Wire">ROSTER</span>`;
    const _isGuardLbl = (p) => Boolean(p && (p.convTier === "BOWL_DOG_GUARD" || p.convTier === "BOWL_ML_GUARD" || p.convTier === "NY6_CFP_GUARD" || p.convTier === "FIGHT_HOT_VETO" || /\[(?:BOWL )?GUARD\]|VETO/i.test(String(p.convLabel || ""))));
    const guardProp = [spreadProp, totalProp, mlProp].find(_isGuardLbl);
    const apexProp = [spreadProp, totalProp, mlProp].find(p => p && p.isApexStack && !_isGuardLbl(p));
    const goldMineProp = [spreadProp, totalProp, mlProp].find(p => p && p.isGoldMine && !_isGuardLbl(p));
    const diamondProp = (!apexProp && !goldMineProp) ? [spreadProp, totalProp, mlProp].find(p => p && p.isDiamond && !_isGuardLbl(p)) : null;
    const snipeProp = (!apexProp && !goldMineProp && !diamondProp) ? [spreadProp, totalProp, mlProp].find(p => p && p.convLabel && p.tierBadge === "SMASH" && !_isGuardLbl(p)) : null;
    const favAnchorBadge = (mlProp && mlProp.isFavAnchor) ? renderAnchorBadgeHTML(true, mlProp.anchorVehicles, true) : "";
    const guardBadge = guardProp
        ? `<span class="badge ${guardProp.convTier === "NY6_CFP_GUARD" ? "b-gold" : "b-pass"}">${guardProp.convLabel}</span>`
        : "";
    const v252Badge = guardBadge + (apexProp
        ? renderApexStackBadgeHTML(apexProp, true)
        : (goldMineProp
            ? renderGoldMineBadgeHTML(goldMineProp, true)
            : (diamondProp
                ? `<span class="badge b-diamond">${diamondProp.convLabel || "BLUE MOON"}</span>`
                : (snipeProp ? `<span class="badge b-smash">${snipeProp.convLabel}</span>` : ""))));
    const primaryCardProp = apexProp || goldMineProp || [spreadProp, totalProp, mlProp].find(p => p && p.isDiamond) || [spreadProp, totalProp, mlProp].find(p => p && p.tierBadge === "SMASH") || spreadProp || totalProp || mlProp;
    const headClickAttr = primaryCardProp ? ` onclick="if(!event.target.closest('.weather-pill, .badge, button')) window.selectPick('${primaryCardProp.propKey}', true)" style="cursor:pointer;"` : "";

    return `
        <div class="matchup-card ${hasSelected ? "selected" : ""} ${isLive ? "is-live" : ""}${diamondProp ? " is-diamond" : ""}">
            <div class="matchup-head"${headClickAttr}>
                <div class="matchup-title-row">
                    <span class="mono" style="font-size:11px; color:var(--text-3);">${g.league}</span>
                    <span>${g.matchup}</span>
                    <span class="mono" style="font-size:11px; color:var(--text-2); font-weight:600;">
                        ${isLive ? renderLiveScorePillHTML(espnMatch, pickToLiveOpts([spreadProp, totalProp, mlProp].find(x => x && x.propKey === AppState.selectedPropKey) || spreadProp || totalProp || mlProp, "football")) : g.kickoffShort}
                    </span>
                    ${preLockBadge}${v252Badge}${slotBadge}${upsetBadge}${favAnchorBadge}${rosterCardBadge}${backupKBadge}${txnCardBadge}${rwCardBadge}${optoutBadge}${lateWxBadge}${venueWarnBadge}${customBadge}
                </div>
                <div style="display:flex; align-items:center; gap:5px; flex-wrap:wrap;">
                    ${renderWeatherPillHTML(g)}
                </div>
            </div>
            ${isLive ? renderCardLivePlayStripHTML(espnMatch) : ""}
            <div class="market-strip">
                ${buildMarketCellHTML(spreadProp, "SPREAD", espnMatch)}
                ${buildMarketCellHTML(totalProp, "TOTAL", espnMatch)}
                ${buildMarketCellHTML(mlProp, "MONEYLINE", espnMatch)}
            </div>
        </div>
    `;
}

function buildPickRowHTML(p) {
    const g = p.gameRecord;
    const isSelected = (p.propKey === AppState.selectedPropKey);
    const inSlip = AppState.selectedParlayLegs.has(p.propKey);
    const espnMatch = getEspnScoreMatch(p.league, p.matchup, g.awayFullName, g.homeFullName);
    const isLive = Boolean(espnMatch && espnMatch.state === "in");
    const col = getTierColor(p.tierBadge, p.isLean);
    const isMl = (p.marketType === "moneyline");
    const projDisp = isMl
        ? `${p.activeModelPct.toFixed(0)}% Win`
        : ((p.marketType === "spread") ? fmtSigned(p.projectedMean, 1) : Number(p.projectedMean).toFixed(1));
    const upsetBadge = p.isApexStack
        ? renderApexStackBadgeHTML(p, true)
        : (p.isGoldMine
            ? renderGoldMineBadgeHTML(p, true)
            : ((isMl && p.isDiamond && p.isUpsetMlPick)
                ? (AppState.activeMode === "tip"
                    ? `<span class="badge b-diamond">BLUE MOON DOG [LOCKED]</span>`
                    : `<span class="badge b-diamond">${p.convLabel || "BLUE MOON RAW DOG"}</span>`)
                : ((isMl && p.isUpsetMlPick)
                    ? (AppState.activeMode === "tip"
                        ? `<span class="badge b-gold">RAW DOG [LOCKED]</span>`
                        : `<span class="badge b-gold">RAW DOG</span>`)
                    : (isMl
                        ? (p.isFavAnchor
                            ? renderAnchorBadgeHTML(true, p.anchorVehicles, true)
                            : (p.isUnderdogMl ? `<span class="badge b-muted">DOG</span>` : `<span class="badge b-muted">FAV</span>`))
                        : (p.isDiamond ? `<span class="badge b-diamond">${p.convLabel || "BLUE MOON"}</span>` : "")))));
    const slotBadge = p.flagshipSlot
        ? `<span class="badge ${p.flagshipSlot.includes("MÉNAGE") ? "b-gold" : "b-cyan"}">${p.flagshipSlot.replace("MÉNAGE À TROIS", "MÉNAGE").replace("5-PACK ", "").replace("6-PACK ", "")}</span>`
        : upsetBadge;
    const optoutRowBadge = (Array.isArray(g.portalOptouts) && g.portalOptouts.length > 0)
        ? `<span class="badge b-gold" title="${g.portalOptouts.join(" | ").replace(/"/g, "&quot;")}">OPT-OUT/PORTAL</span>`
        : "";

    const _prTipKey = registerTipHTML(`pr_${p.propKey}`, buildMarketCellTipHTML(p));
    return `
        <div class="pick-row ${isSelected ? "selected" : ""} ${isLive ? "is-live" : ""}" data-tip-key="${_prTipKey}" onclick="window.selectPick('${p.propKey}', true)">
            <div class="pick-id-col">
                <div class="pick-top-meta">
                    <span class="mono" style="font-weight:700; color:var(--text-2);">${p.league}</span>
                    <span>•</span>
                    <span>${isLive ? renderLiveScorePillHTML(espnMatch, pickToLiveOpts(p, "football")) : g.kickoffShort}</span>
                    ${slotBadge}${optoutRowBadge}
                </div>
                <div class="pick-title">
                    <span>${p.shortTitle}</span>
                    ${renderWeatherPillHTML(g)}
                </div>
            </div>

            <div class="pick-line-col">
                <div class="line-main">${isMl ? projDisp : `Proj ${projDisp}`}</div>
                <div class="line-sub">${isMl ? `Imp ${p.vigFreePct.toFixed(0)}%` : `Vegas ${p.lineDisplay}`}</div>
                ${isLive ? renderLiveOddsSubscriptHTML(p, espnMatch, false) : ""}
            </div>

            <div class="prob-col">
                <div class="prob-nums">
                    <span style="color:${col};">${p.activeModelPct.toFixed(1)}%</span>
                    <span style="font-size:10.5px; color:${col};">${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(1)}%</span>
                </div>
                <div class="meter-track">
                    <div class="meter-fill" style="width:${Math.min(100, Math.max(5, p.activeModelPct))}%; background:${col};"></div>
                </div>
            </div>

            <div style="display:flex; align-items:center; gap:8px;">
                ${renderTierBadgeHTML(p.tierBadge, p.isLean)}
                <button type="button" class="add-btn ${inSlip ? "in-slip" : ""}" title="${inSlip ? "Remove from Slip" : "Add to Slip"}" onclick="window.toggleParlayLeg('${p.propKey}', event)">
                    ${inSlip ? "✓" : "+"}
                </button>
            </div>
        </div>
    `;
}

function renderPicksFeed() {
    const container = document.getElementById("picks-feed-list");
    if (!container) return;

    const visible = getVisibleFeedProps();
    if (visible.length === 0) {
        const rawGames = (AppState.rawPayload && Array.isArray(AppState.rawPayload.games)) ? AppState.rawPayload.games : [];
        const updatedAt = (AppState.rawPayload && AppState.rawPayload.slate_info && AppState.rawPayload.slate_info.last_updated) || "Waiting for feed";
        container.innerHTML = `
            <div class="empty-state">
                <div style="font-weight:800; color:var(--gold); margin-bottom:6px;">No active picks match the current filters</div>
                <div>Loaded ${rawGames.length} raw slate games · Last sync: ${updatedAt}</div>
            </div>
        `;
        return;
    }

    // Upgrade #1: Unified 1-Tile-Per-Game Matchup Cards when viewing "All Markets"
    if (AppState.marketFilter === "ALL") {
        const byGame = new Map();
        visible.forEach(p => {
            if (!byGame.has(p.gameId)) {
                byGame.set(p.gameId, { g: p.gameRecord, spreadProp: null, totalProp: null, mlProp: null, bestScore: -999, maxProb: 0 });
            }
            const b = byGame.get(p.gameId);
            if (p.marketType === "spread" && !b.spreadProp) b.spreadProp = p;
            else if (p.marketType === "total" && !b.totalProp) b.totalProp = p;
            else if (p.marketType === "moneyline" && !b.mlProp) b.mlProp = p;
            b.bestScore = Math.max(b.bestScore, getConfidenceScore(p));
            b.maxProb = Math.max(b.maxProb, p.activeModelPct || 0);
        });

        const sortBundles = (list) => {
            const arr = [...list];
            if (AppState.sortOrder === "prob") arr.sort((a, b) => b.maxProb - a.maxProb);
            else if (AppState.sortOrder === "weather") arr.sort((a, b) => ((b.g.weatherImpact && b.g.weatherImpact.score) || 0) - ((a.g.weatherImpact && a.g.weatherImpact.score) || 0));
            else if (AppState.sortOrder === "ev") arr.sort((a, b) => b.bestScore - a.bestScore);
            else {
                arr.sort((a, b) => {
                    const aLive = Boolean(getEspnScoreMatch(a.g.league, a.g.matchup) && getEspnScoreMatch(a.g.league, a.g.matchup).state === "in") ? 0 : 1;
                    const bLive = Boolean(getEspnScoreMatch(b.g.league, b.g.matchup) && getEspnScoreMatch(b.g.league, b.g.matchup).state === "in") ? 0 : 1;
                    if (aLive !== bLive) return aLive - bLive;
                    const aMs = a.g.commenceTime ? (new Date(a.g.commenceTime).getTime() || 0) : 0;
                    const bMs = b.g.commenceTime ? (new Date(b.g.commenceTime).getTime() || 0) : 0;
                    if (aMs !== bMs) return aMs - bMs;
                    return b.bestScore - a.bestScore;
                });
            }
            return arr;
        };

        const allBundles = Array.from(byGame.values());
        const currBundles = sortBundles(allBundles.filter(b => b.g.isCurrentWeek));
        const lookBundles = sortBundles(allBundles.filter(b => !b.g.isCurrentWeek));

        let html = currBundles.map(buildUnifiedMatchupCardHTML).join("");
        if (lookBundles.length > 0) {
            const cutoffDt = new Date(AppState.mnfCutoffMs);
            const cutoffLabel = isNaN(cutoffDt.getTime()) ? "Post-MNF" : cutoffDt.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" });
            html += `
                <div class="lookahead-divider">
                    <span style="color:var(--gold); font-weight:800;">POST-MNF LOOKAHEAD SLATE (${cutoffLabel})</span>
                    <span style="color:var(--text-2);">${lookBundles.length} Early Matchups · Excluded from this week's 6-Pack</span>
                </div>
                ${lookBundles.map(buildUnifiedMatchupCardHTML).join("")}
            `;
        }
        container.innerHTML = html;
        return;
    }

    // Single-Market Leaderboard (Spreads / Totals / Moneyline)
    const currentWeekPicks = sortFeedProps(visible.filter(p => p.isCurrentWeek));
    const lookaheadPicks = sortFeedProps(visible.filter(p => !p.isCurrentWeek));

    let html = currentWeekPicks.map(buildPickRowHTML).join("");
    if (lookaheadPicks.length > 0) {
        const cutoffDt = new Date(AppState.mnfCutoffMs);
        const cutoffLabel = isNaN(cutoffDt.getTime()) ? "Post-MNF" : cutoffDt.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" });
        html += `
            <div class="lookahead-divider">
                <span style="color:var(--gold); font-weight:800;">POST-MNF LOOKAHEAD SLATE (${cutoffLabel})</span>
                <span style="color:var(--text-2);">${lookaheadPicks.length} Early Lines · Excluded from this week's 6-Pack</span>
            </div>
            ${lookaheadPicks.map(buildPickRowHTML).join("")}
        `;
    }
    container.innerHTML = html;
}

// ==========================================
// VIEW 1B: SPLIT RESEARCH INSPECTOR (WEATHER & BALLISTIC MOAT + TIP PAYWALL)
// ==========================================
function renderPickInspector() {
    const container = document.getElementById("pick-inspector");
    if (!container) return;

    const p = AppState.processedProps.find(x => x.propKey === AppState.selectedPropKey)
        || AppState.flagshipFivePack[0]
        || AppState.processedProps[0];
    if (!p) {
        AppState._lastRenderedInspectorKey = null;
        container.innerHTML = `<div class="empty-state" style="border:none;">Select any pick to inspect Weather &amp; Model telemetry.</div>`;
        return;
    }
    const _sameInspKey = (AppState._lastRenderedInspectorKey === `fb:${p.propKey}`);
    const _savedInspScroll = _sameInspKey ? _captureInspectorScrollState(container) : null;
    AppState._lastRenderedInspectorKey = `fb:${p.propKey}`;

    const g = p.gameRecord;
    const locked = (AppState.activeMode === "tip");
    const inSlip = AppState.selectedParlayLegs.has(p.propKey);
    const col = getTierColor(p.tierBadge, p.isLean);
    const isMlPick = (p.marketType === "moneyline");
    const projDisp = isMlPick
        ? `${p.activeModelPct.toFixed(1)}%`
        : ((p.marketType === "spread") ? fmtSigned(p.projectedMean, 1) : Number(p.projectedMean).toFixed(1));
    const em = g.elevActive || g.elevMatrix || { zoneNumber: 1, venueElevFeet: 0, direction: "ASCENT", psiElevPts: 0 };
    const env = g.envPayload || {};
    const csiVal = Number((g.m8 && g.m8.circadianStrainIndex) || 0);
    const wScore = Number((g.weatherImpact && g.weatherImpact.score) || 2.0);
    const fgShift = Number((g.m7 && g.m7.fgRangeShiftYards) || 0);
    const passMod = Number((g.m7 && g.m7.passGameModifierYards) || 0);

    const tipM9Key = registerTipHTML(`insp_m9_${p.propKey}`, buildM9WhyTipHTML(p));
    const tipM7Key = registerTipHTML(`insp_m7_${p.propKey}`, buildM7WeatherTipHTML(g));
    const tipM8Key = registerTipHTML(`insp_m8_${p.propKey}`, buildM8TravelTipHTML(g));
    const tipM11Key = registerTipHTML(`insp_m11_${p.propKey}`, buildM11AltitudeTipHTML(g));
    const tipProjKey = registerTipHTML(`insp_proj_${p.propKey}`, buildProjTipHTML(p));
    const tipEvKey = registerTipHTML(`insp_ev_${p.propKey}`, buildEvTipHTML(p));
    const tipKeyAltKey = registerTipHTML(`insp_ka_${p.propKey}`, `
        <div class="dp-pop-head"><span>2-KEY / SAFE FLOOR ALT</span><span style="color:var(--cyan);">${p.safeFloorWinPct}% Win</span></div>
        <div class="dp-pop-why">${p.marketType === "spread"
            ? `Buys across two key football scoring rungs (${p.keyAltNote || "2-Key Buy"}) onto a .5 hook so common margins (3, 7, 10, 14) convert into wins instead of pushes.`
            : `Regime Safe Total (${p.keyAltNote || "Tip-Aligned"}) buys 4 points of cushion on the model's favored side to maximize hit rate in parlays and Round Robins.`}</div>
        <div class="dp-pop-rows">
            ${_popRow("Recommended Alt", p.safeFloorLabel, "var(--cyan)")}
            ${_popRow("Alt Win% · EV%", `${p.safeFloorWinPct}% · ${p.safeFloorEvPct > 0 ? "+" : ""}${Number(p.safeFloorEvPct || 0).toFixed(1)}%`)}
        </div>
    `);
    const tipWongKey = registerTipHTML(`insp_wong_${p.propKey}`, `
        <div class="dp-pop-head"><span>ALWAYS-ON WONG TEASER</span><span style="color:var(--emerald);">${p.tier2Mode === "WONG_7PT" ? "7-pt (-135)" : "6-pt (-120)"}</span></div>
        <div class="dp-pop-why">Uses a ${p.tier2Mode === "WONG_7PT" ? "7-point" : "6-point"} teaser leg to cross multiple prime scoring numbers cleanly without landing on a push — ideal for 2-leg teasers.</div>
        <div class="dp-pop-rows">
            ${_popRow("Teaser Line", p.tier2Line !== null ? fmtSigned(p.tier2Line, 1) : "--", "var(--emerald)")}
            ${_popRow("Projected Leg Win%", `${p.tier2ProbPct || 78}%`)}
        </div>
    `);
    const tipCeilKey = registerTipHTML(`insp_ceil_${p.propKey}`, `
        <div class="dp-pop-head"><span>CEILING (+φ) ESCALATOR</span><span style="color:var(--gold);">${p.bdAltLabel}</span></div>
        <div class="dp-pop-why">Plus-money alternate line for high-conviction spots where our fair projection clears the standard Vegas line with extra upside.</div>
        <div class="dp-pop-rows">
            ${_popRow("Escalator EV", `${p.bdAltEvPct > 0 ? "+" : ""}${p.bdAltEvPct.toFixed(1)}%`, "var(--gold)")}
        </div>
    `);

    const signalBars = [
        { label: "M9 EPA Edge", val: Math.min(96, Math.max(15, p.tipModelPct)), txt: `${p.tipModelPct.toFixed(1)}%`, color: getTierColor(p.tipBadge), tipKey: tipM9Key },
        { label: "M7 Weather", val: Math.min(96, Math.max(12, wScore * 10)), txt: `${wScore.toFixed(1)}/10`, color: g.weatherImpact.isEdge ? "var(--cyan)" : "var(--text-2)", tipKey: tipM7Key },
        { label: "M8 Travel CSI", val: Math.min(96, Math.max(10, Math.abs(csiVal) * 40)), txt: `CSI ${csiVal.toFixed(2)}`, color: csiVal > 1.25 ? "var(--red)" : (csiVal > 0.8 ? "var(--gold)" : "var(--text-2)"), tipKey: tipM8Key },
        { label: "M11 Altitude", val: Math.min(96, Math.max(10, em.zoneNumber * 10)), txt: `Zone ${em.zoneNumber}`, color: em.zoneNumber >= 7 ? "var(--gold)" : "var(--text-2)", tipKey: tipM11Key }
    ];

    const floorBadgeHTML = (!p.gatekeeperBlocked && p.safeFloorEvPct >= SMASH_EV_CUTOFF && p.totalRegime !== "NEUTRAL_PASS")
        ? `<span class="badge b-cyan">KEY SMASH +${p.safeFloorEvPct.toFixed(1)}%</span>`
        : "";

    const modeHeading = AppState.activeMode === "davinci" ? "DaVinci Flow Execution" : "Balls Deep Execution";
    const kellyStr = p.quarterKellyPct > 0
        ? `f*: ${p.quarterKellyPct}%${p.isKellyCapped ? " (4% CAP)" : ""}`
        : "0% Kelly";

    container.innerHTML = `
        <div class="insp-head">
            <div>
                <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap; margin-bottom:4px;">
                    <span class="mono" style="font-size:11px; color:var(--text-2);">${p.league} • ${p.matchup} • ${g.kickoffShort}</span>
                    ${p.flagshipSlot ? `<span class="badge ${p.flagshipSlot.includes("MÉNAGE") ? "b-gold" : "b-cyan"}">${p.flagshipSlot}</span>` : ""}
                </div>
                <div style="font-size:18px; font-weight:800; display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                    <span>${p.shortTitle}</span>
                    <span id="insp-tier-badge-wrap">${renderTierBadgeHTML(p.tierBadge, p.isLean)}</span>
                </div>
            </div>
            <button type="button" class="chip mobile-close-btn" onclick="window.closeMobileInspector()">✕</button>
        </div>

        <div class="insp-body">
            <!-- ISOLATED SIDE-BY-SIDE DAVINCI GAME-SCRIPT STUDIO (TOP OF CARD IN DAVINCI MODE) -->
            ${AppState.activeMode === "davinci" ? renderDaVinciStudioHTML(g, "football") : ""}
            <div id="insp-live-banner-slot">${renderLiveInspectorBannerHTML(getEspnScoreMatch(p.league, p.matchup, g.awayFullName, g.homeFullName), pickToLiveOpts(p, "football"))}</div>
            ${(() => {
                const vm = g.v250Model || {};
                const nb = vm.ncaa_breakdown || {};
                const ub = vm.unit_breakdown || {};
                const bov = vm.bowl_overrides || {};
                const gameProps = AppState.processedProps.filter(x => x.gameId === g.gameId);
                const otherDia = (!p.isApexStack && !p.isGoldMine && !p.isDiamond && !p.convLabel) ? gameProps.find(x => x.isApexStack || x.isGoldMine || x.isDiamond || (x.convLabel && x.tierBadge === "SMASH")) : null;
                const activeP = (p.isApexStack || p.isGoldMine || p.convLabel) ? p : otherDia;
                if (!activeP || (!activeP.isApexStack && !activeP.isGoldMine && !activeP.convLabel)) return "";
                const ct = String(activeP.apexTier || activeP.goldMineTier || activeP.convTier || "").toUpperCase();
                const lbl = String(activeP.apexLabel || activeP.goldMineLabel || activeP.convLabel || "");
                const isGuard = (ct === "BOWL_DOG_GUARD" || ct === "BOWL_ML_GUARD" || ct === "NY6_CFP_GUARD" || ct === "FIGHT_HOT_VETO" || /\[(?:BOWL )?GUARD\]|VETO/i.test(lbl));
                const isAx = Boolean(activeP.isApexStack && !isGuard);
                const isGm = Boolean(activeP.isGoldMine && !isGuard && !isAx);
                const isDia = Boolean(activeP.isDiamond && !isGuard && !isAx && !isGm);
                const isOnOtherMkt = (activeP.propKey !== p.propKey);
                let ruleTxt = "";
                let proofParts = [];
                if (isAx) {
                    ruleTxt = "Highest-conviction DixPix tier — fires when multiple independent model signals align cleanly on standard straight lines.";
                    proofParts.push("Overall Hit Rate: 78.9% Straight");
                } else if (isGm) {
                    ruleTxt = "Ultra-selective situational tier reserved for rare, historically dominant straight-line spots.";
                    proofParts.push("Overall Hit Rate: 83.3% Straight");
                } else if (ct === "BOWL_ML_GUARD") {
                    ruleTxt = "NCAA v1.3.1 Bowl Raw Dog ML Guardrail: hard-blocks outright Bowl underdog ML DIAMOND flips (37.9% SU / -27.6% ROI across 23 seasons of non-CFP bowls).";
                } else if (ct === "FIGHT_HOT_VETO") {
                    ruleTxt = "NCAA v1.3.1 Regular-Season Fight-Hot Veto: blocks SMASH & Raw Dog status when fading a 3+W hot opponent with a <=1W team.";
                } else if (ct === "BOWL_DOG_GUARD" || /NON-CFP BOWL|PORTAL\/HC VETO/i.test(lbl)) {
                    ruleTxt = "Non-CFP Bowl Underdog Guardrail: vetoes SMASH & Raw Dog status when the bowl underdog has >= 2 portal/opt-outs (<= -1.5 pts), QB1 out/watch, HC departed, or >= 2.0 pts sharp reverse steam.";
                    if (Array.isArray(g.portalOptouts) && g.portalOptouts.length > 0) proofParts.push(g.portalOptouts.join(" | "));
                } else if (ct === "NY6_CFP_GUARD") {
                    ruleTxt = "NY6 / CFP Guardrail: quarantines Playoff/NY6 spreads & MLs from SMASH/Anchor status (historically 40.9% / -22% ROI over 23 seasons).";
                } else if (ct === "TT6_WIDE_GAP" || /WIDE-GAP/i.test(lbl)) {
                    const totGap = Math.abs(Number(activeP.projectedMean) - Number(activeP.baseLine)).toFixed(1);
                    const wxD = Number((g.homeTel && g.homeTel.weather_total_drag !== undefined) ? g.homeTel.weather_total_drag : (vm.smooth_wind_drag || 0));
                    ruleTxt = "NCAA v1.1 [DIAMOND] Wide-Gap Total: requires clean T1 Fair Total divergence >= 4.5 pts (capped <= 7.5) from Vegas with zero conflicting O/U triggers (Dome-Under trap retired).";
                    proofParts.push(`T1 Fair ${Number(activeP.projectedMean).toFixed(1)} vs Vegas ${activeP.baseLine} (${totGap} pt gap)`);
                    if (Math.abs(wxD) >= 0.1) proofParts.push(`Weather Drag ${fmtSigned(wxD, 1)} pts`);
                    if (bov.optout_tot_drag && Math.abs(Number(bov.optout_tot_drag)) >= 0.1) proofParts.push(`Opt-Out Total Drag ${fmtSigned(bov.optout_tot_drag, 1)} pts`);
                    proofParts.push("23-Yr Verified: 55.1% Straight / 65.7% +4 Safe");
                } else if (ct === "X1_WIND_UNDER" || /GALE|STORM|WIND UNDER/i.test(lbl)) {
                    const effW = Number((g.envPayload && g.envPayload.eff_wind_mph) || g.windMph || 0);
                    const precip = Number((g.envPayload && g.envPayload.precipitation) || 0);
                    const totGap = Math.abs(Number(activeP.projectedMean) - Number(activeP.baseLine)).toFixed(1);
                    ruleTxt = "Outdoor Gale/Heavy Storm Under: triggers [DIAMOND] when outdoor effective wind >= 18 mph OR heavy rain/snow storm (>= 2.3mm/hr or storm WMO code) aligns with DixPix's Under projection.";
                    proofParts.push(`Eff Wind ${effW.toFixed(0)} mph${precip > 0 ? ` · Precip ${precip.toFixed(1)} mm/hr` : ""}`);
                    proofParts.push(`Fair ${Number(activeP.projectedMean).toFixed(1)} vs Vegas ${activeP.baseLine} (-${totGap} pts)`);
                } else if (ct === "TT1_EARLY_W1_4" || /EARLY W1-4/i.test(lbl)) {
                    const totGap = Math.abs(Number(activeP.projectedMean) - Number(activeP.baseLine)).toFixed(1);
                    ruleTxt = "NCAA v1.1 [DIAMOND] Early W1-4 Total: |T1 Fair - Vegas| >= 2.5 pts in Weeks 1–4 before sportsbook tempo/scoring priors stabilize.";
                    proofParts.push(`Gap ${totGap} pts · 23-Yr Verified: 60.1% Straight (+14.7% ROI) / 72.5% +4 Safe`);
                } else if (ct === "DIAMOND_HOT_DOG" || /HOT DOG/i.test(lbl)) {
                    ruleTxt = "NCAA v1.1 [DIAMOND] Hot Dog: Underdog with >= +2 streak edge AND Pure Layer-1 C4 physics beating Vegas by >= 4.0 pts.";
                    proofParts.push(`C4 Gap ${Number(vm.c4_gap || 0).toFixed(1)} pts · Streak Diff ${nb.streak_diff !== undefined ? fmtSigned(nb.streak_diff, 0) : "--"} · 23-Yr Verified: 69.4%–70.4% Straight / 79.2% +6 Alt`);
                } else if (ct.startsWith("DIAMOND_") || isDia) {
                    ruleTxt = (g.league === "NCAA")
                        ? "NCAA v1.1 [DIAMOND] Tier: Multi-pillar zero-leakage convergence verified across 23 seasons (Pre-NIL & Post-NIL invariant)."
                        : "NFL v253.2 [DIAMOND] Blue Moon Tier: Highest-conviction multi-factor convergence verified across 12–25 NFL seasons.";
                    if (vm.c4_gap !== undefined && vm.c8_gap !== undefined) proofParts.push(`C4 ${Number(vm.c4_gap).toFixed(1)} / C8 ${Number(vm.c8_gap).toFixed(1)} pts`);
                    if (vm.b0_gap !== undefined && vm.c4_gap !== undefined) proofParts.push(`B0 ${Number(vm.b0_gap).toFixed(1)} / C4 ${Number(vm.c4_gap).toFixed(1)} pts`);
                    if (ub.nfl_regime) proofParts.push(`Regime ${ub.nfl_regime}`);
                } else {
                    ruleTxt = (g.league === "NCAA")
                        ? "NCAA v1.1 [SNIPESHOT] Tier: Disciplined multi-factor convergence verified across 18–20 of 22 seasons."
                        : "NFL v253.2 [SNIPESHOT] Tier: Disciplined weekly convergence verified across the Snap Era.";
                }
                const calloutCls = isGuard ? "is-guard" : (isAx ? "is-apex" : (isGm ? "is-gold-mine" : (isDia ? "is-diamond" : "is-snipe")));
                const hdrTag = isGuard ? "GUARDRAIL VETO" : (isAx ? "APEX STACK CALLOUT" : (isGm ? "GOLD MINE CALLOUT" : (isDia ? "WHY DIAMOND BADGE" : "WHY SNIPESHOT BADGE")));
                const dispLbl = isAx ? "[APEX STACK]" : (isGm ? "[GOLD MINE]" : lbl);
                return `
                    <div class="dp-insp-callout ${calloutCls}">
                        <div class="dp-insp-callout-head mono">
                            <span>${hdrTag}${isOnOtherMkt ? ` (ON ${activeP.shortTitle})` : ""}</span>
                            <span>${dispLbl}</span>
                        </div>
                        <div class="dp-insp-callout-body" style="margin-bottom:${proofParts.length ? "5px" : "0"};">${ruleTxt}</div>
                        ${proofParts.length ? `<div class="dp-insp-callout-proof mono">${proofParts.join(" · ")}</div>` : ""}
                    </div>
                `;
            })()}
            ${renderGameGuardrailChipsHTML(g)}
            ${renderGatekeeperPillsHTML(p.gatekeeperFlags, p.gatekeeperAction)}

            <div class="stat-trio">
                <div class="stat-box">
                    <div class="stat-k">${isMlPick ? "Vegas ML" : "Vegas Line"}</div>
                    <div class="stat-v">${p.lineDisplay}</div>
                    <div id="insp-live-odds-sub-slot">${renderLiveOddsSubscriptHTML(p, getEspnScoreMatch(p.league, p.matchup, g.awayFullName, g.homeFullName), true)}</div>
                </div>
                <div class="stat-box has-tip" data-tip-key="${tipProjKey}" data-tip-tap="1">
                    <div class="stat-k">${isMlPick ? "DixPix Win %" : "DixPix Proj"}<span class="tip-hint">ⓘ</span></div>
                    <div class="stat-v" id="insp-proj-val" style="color:${col};">${projDisp}</div>
                </div>
                <div class="stat-box has-tip" data-tip-key="${tipEvKey}" data-tip-tap="1">
                    <div class="stat-k">Model EV<span class="tip-hint">ⓘ</span></div>
                    <div class="stat-v" id="insp-ev-val" style="color:${col};">${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(1)}%</div>
                </div>
            </div>

            <!-- STRAIGHT-UP OUTRIGHT ML WINNER & COMBINATORIC ANCHOR CALLOUT -->
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; padding:9px 12px; border-radius:var(--r-sm); background:var(--bg-input); border:1px solid ${g.mlIsUpset && !locked ? "var(--gold-bd)" : (p.isFavAnchor ? "var(--cyan-bd)" : "var(--border)")}; font-family:var(--font-mono); font-size:11.5px;">
                <span id="insp-ml-winner-txt">
                    Outright Winner: <strong style="color:var(--text-1);">${g.mlWinnerTeam}</strong> (${g.mlWinnerProbPct}%)
                    ${isMlPick ? ` · <span style="color:var(--text-2);">Mkt Imp ${p.vigFreePct.toFixed(1)}%</span>` : ""}
                </span>
                ${g.mlIsUpset
                    ? (locked
                        ? renderLockSpanHTML("Raw Dog [LOCKED]")
                        : `<span class="badge b-gold">RAW DOG</span>`)
                    : `<span style="color:var(--text-3); font-size:10.5px;">Fair Margin ${fmtSigned(g.m9.fairHomeSpread, 1)}</span>`
                }
            </div>
            ${(() => {
                const ancProp = p.isFavAnchor
                    ? p
                    : AppState.processedProps.find(x => x.gameId === g.gameId && x.marketType === "moneyline" && x.isFavAnchor);
                if (!ancProp) return "";
                const ancInSlip = AppState.selectedParlayLegs.has(ancProp.propKey);
                return `
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; padding:9px 12px; border-radius:var(--r-sm); background:rgba(6,182,212,0.09); border:1px solid var(--cyan-bd); font-family:var(--font-mono); font-size:11px;">
                        <div style="display:flex; flex-direction:column; gap:3px;">
                            <span style="color:var(--cyan); font-weight:800;">COMBINATORIC ANCHOR: ${ancProp.shortTitle} (${ancProp.activeModelPct.toFixed(1)}% Win)</span>
                            <span style="color:var(--text-2); font-size:10.5px;">Eligible Leg: ${formatAnchorVehiclesFull(ancProp.anchorVehicles)}</span>
                        </div>
                        <button type="button" class="chip ${ancInSlip ? "active-weather" : ""}" style="padding:3px 9px; font-size:10.5px;" onclick="window.toggleParlayLeg('${ancProp.propKey}', event)">${ancInSlip ? "✓ Anchor in Slip" : "+ Add Anchor"}</button>
                    </div>
                `;
            })()}

            <!-- ZERO-WEIGHT WHY THE PICK RECEIPTS -->
            ${renderWhyPickBoxHTML(p, "football")}
            ${renderForensicLineupReceiptCardHTML(g, false, { collapsibleOpen: true })}

            <!-- DIXPIX WEATHER & BALLISTIC PHYSICS MOAT -->
            <div class="weather-edge-box">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px;">
                    <span style="font-weight:800; font-size:12.5px; color:var(--cyan);">Weather &amp; Ballistic Edge</span>
                    <span class="mono" style="font-size:11px; color:var(--text-2);">
                        ${g.venueName ? `${g.neutralSite ? "Neutral · " : ""}${g.venueName} · ` : (g.neutralSite ? "Neutral Site · " : "")}${env.is_dome ? "Dome 72°F" : `${env.temperature_f !== undefined ? Math.round(env.temperature_f) : "--"}°F · ${Math.round(g.windMph || 0)} mph`}
                    </span>
                </div>
                <p style="font-size:12px; color:var(--text-2); margin-top:6px;">${g.weatherImpact.summary}</p>
                <div class="weather-grid">
                    <div class="w-metric has-tip" data-tip-key="${tipM7Key}" data-tip-tap="1">
                        <div class="w-metric-k">AIR DENSITY (&rho;)<span class="tip-hint">ⓘ</span></div>
                        <div class="w-metric-v">${g.m7.airDensityRho} kg/m³</div>
                    </div>
                    <div class="w-metric has-tip" data-tip-key="${tipM7Key}" data-tip-tap="1">
                        <div class="w-metric-k">FG RANGE SHIFT<span class="tip-hint">ⓘ</span></div>
                        <div class="w-metric-v" style="color:${locked ? "var(--gold)" : (fgShift < 0 ? "var(--red)" : "var(--emerald)")};">
                            ${locked ? renderLockSpanHTML("Balls Deep [LOCKED]") : `${fmtSigned(fgShift, 1)} yds`}
                        </div>
                    </div>
                    <div class="w-metric has-tip" data-tip-key="${tipM7Key}" data-tip-tap="1">
                        <div class="w-metric-k">PASS GAME MOD<span class="tip-hint">ⓘ</span></div>
                        <div class="w-metric-v">${locked ? renderLockSpanHTML("Balls Deep [LOCKED]") : `${fmtSigned(passMod, 1)} yds`}</div>
                    </div>
                    <div class="w-metric has-tip" data-tip-key="${tipM11Key}" data-tip-tap="1">
                        <div class="w-metric-k">10-ZONE ALTITUDE<span class="tip-hint">ⓘ</span></div>
                        <div class="w-metric-v" style="color:${em.zoneNumber >= 7 ? "var(--gold)" : "var(--text-1)"};">
                            ${locked ? `${g.elevationM}m` : `Z${em.zoneNumber} ${em.direction} (${(em.venueElevFeet || 0).toLocaleString()} ft)`}
                        </div>
                    </div>
                </div>
            </div>

            <!-- SIGNAL DRIVERS CHART -->
            <div class="chart-box">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-weight:700; font-size:12.5px;">Signal Drivers</span>
                    <span class="mono" id="insp-sig-meta" style="font-size:11px; color:var(--text-3);">Win ${p.activeModelPct.toFixed(1)}% · ${kellyStr}</span>
                </div>
                <div class="bar-chart">
                    ${signalBars.map(b => `
                        <div class="bar-row has-tip" data-tip-key="${b.tipKey}" data-tip-tap="1">
                            <span style="color:var(--text-2);">${b.label}<span class="tip-hint">ⓘ</span></span>
                            <div class="bar-track"><div class="bar-fill" style="width:${b.val}%; background:${b.color};"></div></div>
                            <span style="text-align:right; font-weight:700; color:${b.color};">${b.txt}</span>
                        </div>
                    `).join("")}
                </div>
            </div>

            <!-- BALLS DEEP EXECUTION PANEL (STRICT PAYWALL IN JUST THE TIP MODE) -->
            ${locked ? `
                <div class="bd-panel locked">
                    <div class="mono" style="font-size:11px; font-weight:800; color:var(--gold); margin-bottom:5px;">BALLS DEEP EXECUTION LOCKED</div>
                    <div style="font-size:12px; color:var(--text-2); margin-bottom:12px;">
                        Unlock 2-Key-Rung Perpetuity Alts, Always-On Wong Teasers, Regime Safe Totals, Ceiling (+&phi;) &amp; M11–M13 Telemetry.
                    </div>
                    <button type="button" class="primary-btn gold" onclick="window.unlockBallsDeepMode(event)">Unlock Balls Deep Mode</button>
                </div>
            ` : `
                <div class="bd-panel">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:6px;">
                        <span style="font-weight:800; font-size:12.5px; color:var(--emerald);">${modeHeading}</span>
                        <span class="mono" style="font-size:10.5px; color:var(--text-2);">&Psi;_11,12: <strong>${fmtSigned(p.psiActive, 2)} pts</strong></span>
                    </div>
                    <div class="exec-row has-tip" data-tip-key="${tipKeyAltKey}" data-tip-tap="1">
                        <span style="color:var(--cyan);">${p.keyAltNote || "2-Key / Safe Floor"}<span class="tip-hint">ⓘ</span></span>
                        <span style="text-align:right;"><strong>${p.safeFloorLabel}</strong> · ${p.safeFloorWinPct}% ${floorBadgeHTML}</span>
                    </div>
                    ${(p.marketType === "spread" && p.tier2Approved && p.tier2Label) ? `
                        <div class="exec-row has-tip" data-tip-key="${tipWongKey}" data-tip-tap="1">
                            <span style="color:var(--emerald);">Always-On Wong<span class="tip-hint">ⓘ</span></span>
                            <strong style="color:var(--emerald); text-align:right;">${p.tier2Line > 0 ? "+" : ""}${Number(p.tier2Line).toFixed(1)} (${p.tier2Mode === "WONG_7PT" ? "7-pt" : "6-pt"} · ${p.tier2ProbPct}%)</strong>
                        </div>
                    ` : ""}
                    <div class="exec-row has-tip" data-tip-key="${tipCeilKey}" data-tip-tap="1">
                        <span style="color:var(--gold);">Ceiling (+&phi;)<span class="tip-hint">ⓘ</span></span>
                        ${p.divergenceQuarantined
                            ? `<strong style="color:var(--gold);">Quarantined (Top-25 &gt;6pt Divergence)</strong>`
                            : `<strong>${p.bdAltLabel} (${p.bdAltEvPct > 0 ? "+" : ""}${p.bdAltEvPct.toFixed(1)}% EV)</strong>`
                        }
                    </div>
                </div>
            `}

            <div class="ql-deeplink-bar">
                <button type="button" class="chip active-weather" style="flex:1; justify-content:center; font-size:10.5px;" onclick="if(window.DixPixQuantLab) window.DixPixQuantLab.openGameIn('decision_inspector', '${g.gameId}', '${p.marketType}', 'ACTIVE')">Decision Inspector</button>
                <button type="button" class="chip" style="flex:1; justify-content:center; font-size:10.5px;" onclick="if(window.DixPixQuantLab) window.DixPixQuantLab.openGameIn('prob_explorer', '${g.gameId}', '${p.marketType}', 'ACTIVE')">Prob Explorer</button>
                <button type="button" class="chip" style="flex:1; justify-content:center; font-size:10.5px;" onclick="if(window.DixPixQuantLab) window.DixPixQuantLab.openGameIn('scenario_lab', '${g.gameId}', '${p.marketType}', 'ACTIVE')">Scenario Lab</button>
            </div>

            <button type="button" class="primary-btn ${inSlip ? "cyan" : ""}" onclick="window.toggleParlayLeg('${p.propKey}', event)">
                ${inSlip ? "✓ In Slip (Click to Remove)" : "+ Add to Bet Slip"}
            </button>
        </div>
    `;
    if (_savedInspScroll) _restoreInspectorScrollState(container, _savedInspScroll);
}

// ==========================================
// VIEW 2: FLAGSHIP 5-PACK & PORKY'S SAFE FLOOR FADES
// ==========================================
function renderFlagshipFivePack() {
    const container = document.getElementById("flagship-five-pack-container");
    if (!container) return;

    const locked = (AppState.activeMode === "tip");
    const isPorkys = (AppState.fivePackView === "porkys");

    if (!isPorkys) {
        if (AppState.flagshipFivePack.length === 0) {
            container.innerHTML = `<div class="empty-state">No Flagship 6-Pack plays available for the current filter.</div>`;
            return;
        }
        const thuLock = (AppState.rawPayload && AppState.rawPayload.weekly_6pack_lock) || null;
        const lockBannerHTML = thuLock ? `
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; padding:9px 12px; margin-bottom:10px; border-radius:var(--r-sm); background:${thuLock.is_locked ? "rgba(16,185,129,0.10)" : "rgba(245,158,11,0.10)"}; border:1px solid ${thuLock.is_locked ? "var(--emerald-bd)" : "var(--gold-bd)"}; font-family:var(--font-mono); font-size:11px;">
                <span style="font-weight:800; color:${thuLock.is_locked ? "var(--emerald)" : "var(--gold)"};">
                    ${thuLock.is_locked ? `THURSDAY WEEKLY 6-PACK LOCKED (Week ${thuLock.week || ""})` : `PREVIEW 6-PACK — LOCKS THURSDAY 9:00 AM EST`}
                </span>
                <span style="color:var(--text-2);">
                    ${thuLock.is_locked ? `Frozen picks stay live &amp; active all week · Late weather shifts tagged automatically` : `NWS + Open-Meteo &amp; ESPN × theScore venue verified`}
                </span>
            </div>
        ` : "";

        container.innerHTML = lockBannerHTML + AppState.flagshipFivePack.map(p => {
            const inSlip = AppState.selectedParlayLegs.has(p.propKey);
            const isMenage = p.flagshipSlot.includes("MÉNAGE");
            const col = getTierColor(p.tierBadge);
            const projDisp = (p.marketType === "spread") ? fmtSigned(p.projectedMean, 1) : Number(p.projectedMean).toFixed(1);
            const espnM = getEspnScoreMatch(p.league, p.matchup, p.gameRecord.awayFullName, p.gameRecord.homeFullName);
            const isLiveP = Boolean(espnM && espnM.state === "in");
            const lwsBadge = (p.lateWeatherShift || (p.gameRecord && p.gameRecord.lateWeatherShift))
                ? `<span class="badge b-cyan" title="${String(p.lateWeatherShiftNote || (p.gameRecord && p.gameRecord.lateWeatherShiftNote) || "Late Weather Shift").replace(/"/g, "&quot;")}">LATE WX SHIFT</span>`
                : "";
            const thuLineTag = (p.lockedThursdayLine !== null && Math.abs(p.lockedThursdayLine - p.baseLine) >= 0.5)
                ? `<span class="mono" style="font-size:10.5px; color:var(--gold); font-weight:700;">(Thu Lock: ${p.marketType === "spread" ? fmtSigned(p.lockedThursdayLine, 1) : p.lockedThursdayLine})</span>`
                : "";

            return `
                <div class="clean-card" style="display:flex; justify-content:space-between; align-items:center; gap:14px; flex-wrap:wrap; cursor:pointer;" onclick="window.setAppView('picks'); window.selectPick('${p.propKey}', true);">
                    <div style="flex:1; min-width:240px;">
                        <div style="display:flex; align-items:center; gap:7px; flex-wrap:wrap; margin-bottom:6px;">
                            <span class="badge ${isMenage ? "b-gold" : "b-cyan"}">${p.flagshipSlot}</span>
                            <span class="mono" style="font-size:11px; color:var(--text-3);">${p.league} • ${p.matchup} • ${isLiveP ? renderLiveScorePillHTML(espnM, pickToLiveOpts(p, "football"), true) : p.gameRecord.kickoffShort}</span>
                            ${renderWeatherPillHTML(p.gameRecord)}
                            ${lwsBadge}
                        </div>
                        <div style="font-size:15.5px; font-weight:800; display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                            <span>${p.shortTitle}</span>
                            ${renderTierBadgeHTML(p.tierBadge)}
                            ${thuLineTag}
                        </div>
                        <div class="mono" style="font-size:11.5px; color:var(--text-2); margin-top:5px;">
                            Proj <strong style="color:${col};">${projDisp}</strong> · Win <strong style="color:${col};">${p.activeModelPct.toFixed(1)}%</strong> (${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(1)}% EV)
                            ${p.quarterKellyPct > 0 ? ` · f* ${p.quarterKellyPct}%` : ""}
                        </div>
                        <div class="mono" style="font-size:11px; margin-top:6px;">
                            ${locked
                                ? renderLockSpanHTML("Unlock Balls Deep for 2-Key Alt, Wong Teaser & Ceiling (+φ)")
                                : `<span style="color:var(--cyan);">${p.safeFloorLabel} (${p.safeFloorWinPct}%)</span>${p.tier2Approved && p.tier2Line !== null ? ` · <span style="color:var(--emerald);">Wong ${fmtSigned(p.tier2Line, 1)}</span>` : ""} · <span style="color:var(--gold);">${p.bdAltLabel}</span>`
                            }
                        </div>
                    </div>
                    <button type="button" class="add-btn ${inSlip ? "in-slip" : ""}" onclick="window.toggleParlayLeg('${p.propKey}', event)">
                        ${inSlip ? "✓" : "+"}
                    </button>
                </div>
            `;
        }).join("");
        return;
    }

    // Wednesday Night at Porky's Safe Floor Fades
    if (AppState.porkysFivePack.length === 0) {
        container.innerHTML = `<div class="empty-state">No &le;-19.0% EV public traps flagged on this week's board yet.</div>`;
        return;
    }

    container.innerHTML = AppState.porkysFivePack.map(item => {
        const trap = item.trapProp;
        const fade = item.fadeProp;
        const inSlip = AppState.selectedParlayLegs.has(fade.propKey);
        const porkyFloorOdds = fade.safeFloorOdds || -175;
        const floorEv = calcExpectedValueAndKelly((fade.safeFloorWinPct || 82.0) / 100.0, porkyFloorOdds).evPercentage;

        return `
            <div class="clean-card">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">
                    <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                        <span class="badge b-pass">${item.slotLabel}</span>
                        <span class="mono" style="font-size:11px; color:var(--text-3);">${fade.league} • ${fade.matchup}</span>
                        ${renderWeatherPillHTML(fade.gameRecord)}
                    </div>
                    <button type="button" class="add-btn ${inSlip ? "in-slip" : ""}" title="Add Fade to Slip" onclick="window.toggleParlayLeg('${fade.propKey}', event)">
                        ${inSlip ? "✓" : "+"}
                    </button>
                </div>
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:10px;">
                    <div style="padding:10px 12px; border-radius:8px; background:var(--red-bg); border:1px solid var(--red-bd);">
                        <div class="mono" style="font-size:10px; font-weight:800; color:var(--red);">1:45 AM PUBLIC TRAP (PASS)</div>
                        <div style="font-weight:800; font-size:14px; margin-top:3px;">${trap.shortTitle}</div>
                        <div class="mono" style="font-size:11.5px; color:var(--red); margin-top:2px;">
                            Proj ${fmtSigned(trap.tipProjectedMean, 1)} · Win ${trap.tipModelPct.toFixed(1)}% (${trap.tipEvPct.toFixed(1)}% EV)
                        </div>
                    </div>
                    <div style="padding:10px 12px; border-radius:8px; background:var(--cyan-bg); border:1px solid var(--cyan-bd);">
                        <div class="mono" style="font-size:10px; font-weight:800; color:var(--cyan);">COUNTER-STRIKE SAFE FLOOR FADE</div>
                        <div style="font-weight:800; font-size:14px; margin-top:3px;">
                            ${locked ? `${fade.shortTitle} · ${renderLockSpanHTML("Floor [LOCKED]")}` : `${fade.pickTeamCode} ${fade.safeFloorLabel}`}
                        </div>
                        <div class="mono" style="font-size:11.5px; color:var(--cyan); margin-top:2px;">
                            ${locked
                                ? `Straight Fade Win: ${fade.tipModelPct.toFixed(1)}% (+${fade.tipEvPct.toFixed(1)}% EV)`
                                : `Floor Win ${fade.safeFloorWinPct}% (${floorEv > 0 ? "+" : ""}${floorEv.toFixed(1)}% EV) · Base ${fade.lineDisplay}`
                            }
                        </div>
                    </div>
                </div>
            </div>
        `;
    }).join("");
}

// ==========================================
// VIEW 3: SYNOPTIC WEATHER & BIOPHYSICAL LAB (CARDS + FULL TABLE)
// ==========================================
function renderWeatherLab() {
    const grid = document.getElementById("weather-lab-grid");
    const tblContainer = document.getElementById("biolab-container");
    const games = AppState.processedGames.filter(g => !isGameCompletedFinal(g));
    const locked = (AppState.activeMode === "tip");
    const modeScale = AppState.activeMode === "davinci" ? (1.0 + AppState.intensitySlider * 0.382) : 1.0;

    if (grid) {
        if (games.length === 0) {
            grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;">No active slate stadiums loaded.</div>`;
        } else {
            const sortedByWeather = [...games].sort((a, b) => (b.weatherImpact.score || 0) - (a.weatherImpact.score || 0));
            grid.innerHTML = sortedByWeather.map(g => {
                const em = g.elevActive || g.elevMatrix || { zoneNumber: 1, direction: "ASCENT", psiElevPts: 0, venueElevFeet: 0, qCurve: [0.382, 0.618, 1.618, 1.618] };
                const fgShift = Number((g.m7.fgRangeShiftYards * modeScale).toFixed(2));
                const passMod = Number((g.m7.passGameModifierYards * modeScale).toFixed(2));

                return `
                    <div class="clean-card">
                        <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:8px;">
                            <div>
                                <span class="mono" style="font-size:10.5px; color:var(--text-3);">${g.league} · ${g.kickoffShort}</span>
                                <div style="font-size:16px; font-weight:800;">${g.matchup}</div>
                            </div>
                            ${renderWeatherPillHTML(g)}
                        </div>
                        <p style="font-size:12px; color:var(--text-2); margin-bottom:10px;">${g.weatherImpact.summary}</p>
                        <div class="weather-grid">
                            <div class="w-metric">
                                <div class="w-metric-k">AIR DENSITY &rho;</div>
                                <div class="w-metric-v">${g.m7.airDensityRho} kg/m³</div>
                            </div>
                            <div class="w-metric">
                                <div class="w-metric-k">FG SHIFT (&Delta;D_FG)</div>
                                <div class="w-metric-v" style="color:${locked ? "var(--gold)" : (fgShift < 0 ? "var(--red)" : "var(--emerald)")};">
                                    ${locked ? renderLockSpanHTML() : `${fmtSigned(fgShift, 2)} yds`}
                                </div>
                            </div>
                            <div class="w-metric">
                                <div class="w-metric-k">PASS MOD (&Delta;Y)</div>
                                <div class="w-metric-v">${locked ? renderLockSpanHTML() : `${fmtSigned(passMod, 2)} yds`}</div>
                            </div>
                            <div class="w-metric">
                                <div class="w-metric-k">10-ZONE ALTITUDE</div>
                                <div class="w-metric-v" style="color:${em.zoneNumber >= 7 ? "var(--gold)" : "var(--cyan)"};">
                                    ${locked ? `${g.elevationM}m` : `Z${em.zoneNumber} ${em.direction} (${em.psiElevPts} pts)`}
                                </div>
                            </div>
                        </div>
                    </div>
                `;
            }).join("");
        }
    }

    if (tblContainer) {
        const fmtShiftCell = (val) => {
            if (locked) return renderLockSpanHTML("LOCKED");
            const scaled = Number((val * modeScale).toFixed(2));
            const col = scaled > 0 ? "var(--emerald)" : (scaled < 0 ? "var(--red)" : "var(--text-2)");
            return `<span style="color:${col}; font-weight:700;">${fmtSigned(scaled, 2)} yds</span>`;
        };
        tblContainer.innerHTML = `
            <table class="pf-table">
                <thead>
                    <tr>
                        <th>Matchup</th>
                        <th>10-Zone Elevation (&Delta;h / Q1–Q4)</th>
                        <th>Gravity g(h)</th>
                        <th>Air Density &rho;</th>
                        <th>FG Shift</th>
                        <th>Pass Carry</th>
                        <th>Pass Mod</th>
                        <th>Somatic &rho;</th>
                        <th>Bio + 10-Zone</th>
                    </tr>
                </thead>
                <tbody>
                    ${games.map(g => {
                        const em = g.elevActive || g.elevMatrix || { zoneNumber: 1, wzWeight: 0.1, deltaFeet: 0, direction: "ASCENT", qCurve: [0.382, 0.618, 1.618, 1.618], psiElevPts: 0, hypoxicOverrideM13: false };
                        const bioColor = em.hypoxicOverrideM13 ? "var(--gold)" : "var(--cyan)";
                        return `
                            <tr>
                                <td><strong>${g.matchup}</strong></td>
                                <td>${locked ? `${g.elevationM}m` : `Z${em.zoneNumber} (0.1×F=${em.wzWeight}) ${em.direction}<br><small style="color:var(--text-2);">${em.deltaFeet > 0 ? "+" : ""}${em.deltaFeet} ft · ${em.qCurve.join("→")}</small>`}</td>
                                <td>${g.m11.localGravityG} m/s²</td>
                                <td>${g.m7.airDensityRho}</td>
                                <td>${fmtShiftCell(g.m7.fgRangeShiftYards)}</td>
                                <td>${fmtShiftCell(g.m7.deepPassShiftYards)}</td>
                                <td>${fmtShiftCell(g.m7.passGameModifierYards)}</td>
                                <td>${locked ? renderLockSpanHTML("LOCKED") : `${g.m11.rhoPlayerDensity} kg/m³`}</td>
                                <td>${locked ? renderLockSpanHTML("LOCKED") : `<span style="color:${bioColor}; font-weight:700;">&Psi;: ${em.psiElevPts} · &Phi;: ${g.m11.phiBioScore}</span>`}</td>
                            </tr>
                        `;
                    }).join("")}
                </tbody>
            </table>
        `;
    }
}
// ==========================================
// SLIDE-OVER BET SLIP & ROUND ROBIN DRAWER (M10 COMBINATORICS)
// ==========================================
function renderCombinatoricsDeck() {
    const countBadge = document.getElementById("slip-count-badge");
    const mobCount = document.getElementById("mob-slip-n");
    const triggerBtn = document.getElementById("slip-trigger-btn");
    const modeSub = document.getElementById("slip-mode-sub");
    const body = document.getElementById("slip-drawer-body");
    const foot = document.getElementById("slip-drawer-foot");

    const selectedProps = AppState.processedProps.filter(p => AppState.selectedParlayLegs.has(p.propKey));
    const hasWong = AppState.wongTeaserParlayLegs.size > 0;
    const hasFloor = AppState.safeFloorParlayLegs.size > 0;

    const dvSimCnt = (AppState.activeMode === "davinci") ? Object.keys(AppState.daVinciSlipProps || {}).length : 0;
    const totBadgeCnt = selectedProps.length + dvSimCnt;
    if (countBadge) countBadge.textContent = String(totBadgeCnt);
    if (mobCount) mobCount.textContent = String(totBadgeCnt);
    if (triggerBtn) triggerBtn.classList.toggle("has-legs", totBadgeCnt > 0);
    if (modeSub) {
        modeSub.textContent = hasWong
            ? "ALWAYS-ON WONG TEASER SLIP (6/7-PT)"
            : (hasFloor
                ? "2-KEY-RUNG / SAFE FLOOR ALT SLIP"
                : `STANDARD PARLAY & ROUND ROBIN (${AppState.activeMode.toUpperCase()})`);
    }

    if (!body || !foot) return;

    const legsPayload = selectedProps.map(p => {
        const useWong = AppState.wongTeaserParlayLegs.has(p.propKey);
        const useSafeFloor = AppState.safeFloorParlayLegs.has(p.propKey);
        if (useWong) {
            const is7Pt = (p.tier2Mode === "WONG_7PT");
            const perLegAm = is7Pt ? -313 : -282;
            const wProb = (p.marketType === "spread" && p.tier2ProbPct) ? (p.tier2ProbPct / 100.0) : ((p.safeFloorWinPct || 76.0) / 100.0);
            return { americanOdds: perLegAm, trueProb: wProb };
        }
        return {
            americanOdds: useSafeFloor ? (p.safeFloorOdds || -185) : (p.baseOdds || -110),
            trueProb: useSafeFloor ? ((p.safeFloorWinPct || 75.0) / 100.0) : p.activeModelProbRaw
        };
    });

    const m10 = calcProfitBoostParlayEV(legsPayload, 1.30);
    const rrTiers = (typeof calcRoundRobinMatrix === "function") ? calcRoundRobinMatrix(legsPayload) : [];
    const baseStake = 10.0;
    const rawPayout = (baseStake * m10.dRaw).toFixed(2);
    const boostedPayout = (baseStake * m10.dBoost).toFixed(2);
    const locked = (AppState.activeMode === "tip");

    const presetsHTML = `
        <div class="chip-group">
            <button type="button" class="chip" onclick="window.loadFlagshipPreset(true, false, false)">Ménage (3)</button>
            <button type="button" class="chip" onclick="window.loadFlagshipPreset(false, false, false)">6-Pack</button>
            <button type="button" class="chip" onclick="${locked ? "window.unlockBallsDeepMode(event)" : "window.loadFlagshipPreset(false, true, false)"}">${locked ? "[LOCKED]" : ""} 2-Key Alts</button>
            <button type="button" class="chip" onclick="${locked ? "window.unlockBallsDeepMode(event)" : "window.loadFlagshipPreset(false, false, true)"}">${locked ? "[LOCKED]" : ""} Wong Teasers</button>
            <button type="button" class="chip" onclick="window.loadPorkysPreset(event)">Porky's Fades</button>
        </div>
    `;

    const legsHTML = selectedProps.length === 0
        ? `<div class="empty-state" style="padding:28px 14px;">Tap <strong>+</strong> on any pick row or choose a 1-tap preset above to calculate Parlay, 30% Profit Boost, and Round Robin EV.</div>`
        : selectedProps.map(p => {
            const isWong = AppState.wongTeaserParlayLegs.has(p.propKey);
            const isFloor = AppState.safeFloorParlayLegs.has(p.propKey);
            const fmtWongLine = (p.tier2Line !== null && p.tier2Line !== undefined) ? fmtSigned(p.tier2Line, 1) : "";
            const legTitle = isWong
                ? (p.marketType === "spread" && fmtWongLine
                    ? `${p.pickTeamCode} ${fmtWongLine} (${p.tier2Mode === "WONG_7PT" ? "7-pt" : "6-pt"} Wong)`
                    : `${p.matchup} ${p.safeFloorLabel}`)
                : (isFloor
                    ? `${p.marketType === "spread" ? p.pickTeamCode : p.matchup} ${p.safeFloorLabel}`
                    : p.shortTitle);
            const effOdds = isWong
                ? (p.tier2Mode === "WONG_7PT" ? "7pt -135" : "6pt -120")
                : (isFloor ? `${p.safeFloorOdds > 0 ? "+" : ""}${p.safeFloorOdds}` : `${p.baseOdds > 0 ? "+" : ""}${p.baseOdds}`);
            const effWin = isWong
                ? (p.marketType === "spread" && p.tier2ProbPct ? p.tier2ProbPct : p.safeFloorWinPct)
                : (isFloor ? p.safeFloorWinPct : p.activeModelPct.toFixed(1));

            return `
                <div class="slip-leg-item">
                    <div style="min-width:0;">
                        <div class="mono" style="font-size:10.5px; color:var(--text-3);">${p.league} · ${p.matchup}</div>
                        <div style="font-weight:700; font-size:13px; margin-top:2px;">${legTitle}</div>
                        <div class="mono" style="font-size:11px; color:var(--cyan); margin-top:2px;">Win ${effWin}% · ${effOdds}</div>
                    </div>
                    <button type="button" class="chip" style="padding:3px 8px;" onclick="window.toggleParlayLeg('${p.propKey}', event)">✕</button>
                </div>
            `;
        }).join("");

    const rrHTML = rrTiers.length > 0 ? `
        <div class="rr-matrix-box">
            <div style="color:var(--gold); font-weight:800; font-size:10.5px; letter-spacing:0.04em;">ROUND ROBIN MATRIX</div>
            ${rrTiers.map(t => `
                <div style="display:flex; justify-content:space-between; gap:8px;">
                    <span><strong>${t.legSize}</strong> · ${t.avgMultiplier}x (${t.avgWinProbPct}%)</span>
                    <span style="color:${getTierColor(getTierFromEv(t.expectedRoiPct))}; font-weight:800;">${t.expectedRoiPct > 0 ? "+" : ""}${t.expectedRoiPct}% EV</span>
                </div>
            `).join("")}
        </div>
    ` : "";

    body.innerHTML = `${presetsHTML}${legsHTML}${rrHTML}${renderIsolatedDaVinciSimSlipHTML("football")}`;

    const evCol = getTierColor(getTierFromEv(m10.evBoostPct));
    foot.innerHTML = `
        <div class="stat-trio" style="margin-bottom:10px;">
            <div class="stat-box">
                <div class="stat-k">Win %</div>
                <div class="stat-v" style="font-size:14px; color:var(--cyan);">${selectedProps.length ? m10.trueParlayProb + "%" : "0.0%"}</div>
            </div>
            <div class="stat-box">
                <div class="stat-k">$10 +30%</div>
                <div class="stat-v" style="font-size:14px; color:var(--gold);">${selectedProps.length ? "$" + boostedPayout : "--"}</div>
                <div class="mono" style="font-size:9.5px; color:var(--text-3);">${selectedProps.length ? "Raw $" + rawPayout : "M10 Boost"}</div>
            </div>
            <div class="stat-box">
                <div class="stat-k">Boost EV</div>
                <div class="stat-v" style="font-size:14px; color:${evCol};">${selectedProps.length ? (m10.evBoostPct > 0 ? "+" : "") + m10.evBoostPct + "%" : "0.0%"}</div>
            </div>
        </div>
        <div style="display:flex; gap:8px;">
            <button type="button" class="chip" style="flex:1; justify-content:center;" onclick="window.clearParlaySlip(event)">Clear (${selectedProps.length})</button>
            <button type="button" class="primary-btn cyan" style="flex:2;" onclick="window.toggleSlipDrawer(false)">Done</button>
        </div>
    `;
}

// ==========================================
// VIEW 5A: 13-MODULE COMPENDIUM BOARD (HOME-TEAM PERSPECTIVE)
// ==========================================
function renderCompendiumBoard() {
    const tbody = document.getElementById("compendium-board-body");
    if (!tbody) return;

    const games = AppState.processedGames;
    if (games.length === 0) {
        tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; color:var(--text-2); padding:20px;">No active slate matchups loaded.</td></tr>`;
        return;
    }

    const isLocked = (AppState.activeMode === "tip");
    const sliderForAgg = (AppState.activeMode === "davinci") ? AppState.intensitySlider : 0.618;

    tbody.innerHTML = games.map(g => {
        if (isLocked) {
            return `
                <tr class="clickable-row" title="Click to open M1–M9 Dossier" onclick="window.openModuleDossier('live', '${g.gameId}')">
                    <td><strong>${g.matchup}</strong> <span style="color:var(--cyan); font-size:10px;">↗</span><br><small style="color:var(--text-3);">${g.league} · ${g.mlWinnerTeam} ML ${g.mlWinnerProbPct}%</small></td>
                    <td colspan="7" style="cursor:pointer;" onclick="window.unlockBallsDeepMode(event)">
                        ${renderLockSpanHTML("Unlock Balls Deep to view M7–M13 Home-Team Compendium & Unified P_agg →")}
                    </td>
                </tr>
            `;
        }

        const em = g.elevActive || g.elevMatrix || { zoneNumber: 1, direction: "ASCENT", psiElevPts: 0, hypoxicOverrideM13: false };
        const m13 = g.m13Details || { mRiseMultiplier: 1.0, mRiseSignedHomeDelta: 0, m11OverrideApplied: false, coachSyncBlocked: false };
        const tovVal = g.m12.netTurnoverEPA || 0;

        const fibRes = calcMasterFibonacciAggregate({
            m1: (g.vegasHomeSpread - g.m9Base.fairHomeSpread) * 0.08,
            m5: -(g.m9Base.epaContribution || 0) * 0.05,
            m7: (1.225 - g.m7.airDensityRho) * 2.0,
            m6: (g.m9Base.deltaRzFin || 0) * -0.08,
            m10: 0,
            m12: tovVal * 0.12,
            m2: 0,
            m3: 0,
            m11: (g.m11.phiBioScore - em.psiElevPts) * 0.25,
            m4: 0,
            m8: g.m8.circadianStrainIndex * 0.12
        }, 13, sliderForAgg, m13.mRiseMultiplier);

        const m12Color = tovVal >= 0 ? "var(--emerald)" : "var(--red)";
        const m13Color = (m13.m11OverrideApplied || m13.coachSyncBlocked)
            ? "var(--gold)"
            : (m13.mRiseSignedHomeDelta >= 0 ? "var(--emerald)" : "var(--red)");
        const omegaColor = fibRes.omegaFibScore >= 0 ? "var(--emerald)" : "var(--red)";
        const probColor = fibRes.liveAdjustedProb >= 52.4 ? "var(--emerald)" : "var(--red)";

        const overrideTag = m13.m11OverrideApplied
            ? `<br><small style="color:var(--gold);">M11&gt;M13 ZEROED</small>`
            : (m13.coachSyncBlocked ? `<br><small style="color:var(--red);">COACH LOCK</small>` : "");
        const delayTag = g.m8.charterDelayShock > 0
            ? `<br><small style="color:var(--purple);">Delay: ${g.m8.delayTotalDragPts} tot</small>` : "";

        return `
            <tr class="clickable-row" title="Click to open full 13-Module Dossier" onclick="window.openModuleDossier('live', '${g.gameId}')">
                <td><strong>${g.matchup}</strong> <span style="color:var(--cyan); font-size:10px;">↗</span><br><small style="color:var(--text-3);">${g.league} · Home: ${g.homeTeam}</small><br><small style="color:var(--gold); font-weight:700;">${g.mlWinnerTeam} ML ${g.mlWinnerProbPct}%</small></td>
                <td>${g.m7.airDensityRho} kg/m³</td>
                <td style="color:${g.m8.circadianStrainIndex > 0.8 ? "var(--red)" : "var(--text-1)"};">${g.m8.circadianStrainIndex}${delayTag}</td>
                <td style="color:var(--cyan); font-weight:700;">Z${em.zoneNumber} ${em.direction.slice(0, 4)} (${em.psiElevPts} pts)<br><small style="color:var(--text-2);">&Phi;_bio: ${g.m11.phiBioScore}</small></td>
                <td style="color:${m12Color}; font-weight:700;">${tovVal > 0 ? "+" : ""}${tovVal}</td>
                <td style="color:${m13Color}; font-weight:700;">${m13.mRiseMultiplier.toFixed(4)}x (${m13.mRiseSignedHomeDelta > 0 ? "+" : ""}${m13.mRiseSignedHomeDelta})${overrideTag}</td>
                <td style="font-weight:700; color:${omegaColor};">${fibRes.omegaFibScore > 0 ? "+" : ""}${fibRes.omegaFibScore.toFixed(4)}</td>
                <td style="font-weight:800; color:${probColor};">${fibRes.liveAdjustedProb.toFixed(1)}%</td>
            </tr>
        `;
    }).join("");
}

// ==========================================
// VIEW 5B: SPREAD TELEMETRY INSPECTOR
// ==========================================
function renderTelemetryInspector() {
    const container = document.getElementById("telemetry-container");
    if (!container) return;

    const games = AppState.processedGames;
    if (games.length === 0) {
        container.innerHTML = `<div class="empty-state" style="border:none;">No active telemetry games loaded.</div>`;
        return;
    }

    const showCoupledPsi = (AppState.activeMode !== "tip");
    const modeDisplay = AppState.activeMode === "tip"
        ? "JUST THE TIP (M1–M9)"
        : (AppState.activeMode === "balls_deep" ? "BALLS DEEP (M1–M13)" : "DAVINCI FLOW");

    container.innerHTML = `
        <table class="pf-table">
            <thead>
                <tr>
                    <th>Matchup</th>
                    <th>Mode Active</th>
                    <th>M8 Circadian</th>
                    <th>M9 Red-Zone (&Delta;RZ_fin)</th>
                    <th>M12 Turnover EPA</th>
                    <th>Coupled (&Psi;_11,12)</th>
                    <th>Model Fair Home Spread (M9)</th>
                </tr>
            </thead>
            <tbody>
                ${games.map(g => {
                    const tipSpreadStr = `${g.homeTeam} ${fmtSigned(g.m9Base.fairHomeSpread, 2)}`;
                    const activeSpreadStr = `${g.homeTeam} ${fmtSigned(g.m9.fairHomeSpread, 2)}`;
                    const tovColor = g.m12.netTurnoverEPA >= 0 ? "var(--emerald)" : "var(--red)";
                    const rzVal = g.m9Base.deltaRzFin || 0;
                    const rzColor = rzVal <= 0 ? "var(--emerald)" : "var(--red)";
                    const qbTag = g.thirdStringQbAlert ? `<br><small style="color:var(--cyan);">3rd-QB: ${g.thirdStringTeam} TT Under</small>` : "";

                    return `
                        <tr class="clickable-row" title="Click to open full 13-Module Dossier" onclick="window.openModuleDossier('live', '${g.gameId}')">
                            <td><strong>${g.matchup}</strong> <span style="color:var(--cyan); font-size:10px;">↗</span>${qbTag}</td>
                            <td style="color:var(--cyan); font-weight:700;">${modeDisplay}</td>
                            <td>CSI: ${g.m8.circadianStrainIndex} (&Phi;: ${g.m8.phiCircadianPenalty})</td>
                            <td style="color:${rzColor}; font-weight:700;">${rzVal > 0 ? "+" : ""}${rzVal} pts</td>
                            <td style="color:${tovColor}; font-weight:700;">${g.m12.netTurnoverEPA > 0 ? "+" : ""}${g.m12.netTurnoverEPA}</td>
                            <td>${showCoupledPsi ? `<span style="color:var(--gold); font-weight:700;">${fmtSigned(g.psi11_12, 2)} pts</span>` : renderLockSpanHTML("LOCKED")}</td>
                            <td>
                                ${showCoupledPsi
                                    ? `<span style="color:var(--text-2); margin-right:8px;">Tip: ${tipSpreadStr}</span><strong style="color:var(--emerald);">Active: ${activeSpreadStr}</strong>`
                                    : `<strong>${tipSpreadStr}</strong>`
                                }
                            </td>
                        </tr>
                    `;
                }).join("")}
            </tbody>
        </table>
    `;
}

// ==========================================
// VIEW 6: FAGQUESTIONS + BADGES & MONIKERS SUB-TAB + PICKS CLICK-ON-BADGE POPUP
// ==========================================
const FAG_QUESTIONS_LIST = [
    {
        q: "How do I read a pick row and the Research Inspector?",
        a: "Every row on <strong>Picks</strong> shows four things at a glance: the <strong>bold title</strong> is the Vegas sportsbook line you actually bet, <strong>Proj</strong> is what DixPix says the true fair line is, the <strong>Weather/Altitude pill</strong> highlights stadium physics, and the right-hand meter shows our <strong>Win Probability &amp; Expected Value (EV%)</strong>. Tap any pick to open the Research Inspector with live weather drag, visual Signal Drivers, and execution lines. Single-bet Quarter-Kelly sizing (<strong>f*</strong>) is hard-capped at <strong>4.0%</strong> of bankroll."
    },
    {
        q: "What do the SMASH, LEAN, TEASE, PASS, DIVERGENCE, and specialty badges mean?",
        a: "<span class='badge b-smash'>SMASH</span> flags green-light conviction plays (<strong>&ge; +10.0% EV</strong> or validated engine SMASH stamp passing all guardrails).<br><br><span class='badge b-cyan' style='opacity:0.88;'>LEAN</span> marks a real directional model edge (<strong>1.0+ pt</strong> NFL / <strong>1.75+ pt</strong> NCAA / <strong>&ge; 52.5%</strong> ML) below standalone SMASH threshold.<br><br><span class='badge b-muted'>TEASE</span> sits in the tight <strong>-18.9% to +9.9% EV</strong> buffer where sportsbook juice eats the edge—quarantined off the card.<br><br><span class='badge b-gold'>DIVERGENCE</span> quarantines extreme Vegas-vs-Model mismatches into Ledger Vault #8 so blind-spot outliers never pollute SMASH or the 6-Pack.<br><br><span class='badge b-pass'>PASS</span> marks <strong>&le; -19.0% EV</strong> public traps (or guardrail-blocked spots) that we avoid or fade in Porky's.<br><br>Want the full breakdown of <strong>[APEX STACK]</strong>, <strong>[GOLD MINE]</strong>, <strong>[DIAMOND]</strong>, <strong>[SNIPESHOT]</strong>, <strong>ANCHOR</strong>, <strong>P1 ELITE</strong>, and every Guardrail? <button type='button' class='chip active-gold' style='padding:3px 10px; font-size:11px; margin-left:4px;' onclick=\"window.setFaqSubTab('badges')\">Open Badges &amp; Monikers &rarr;</button>"
    },
    {
        q: "What is the difference between Just the Tip, Balls Deep, and DaVinci?",
        a: "<strong>Just the Tip:</strong> Runs our pure Vegas-independent <strong>M1–M9</strong> baseline (efficiency, snap-by-snap EPA, turnover regression, weather ballistics, and travel strain) with zero M11–M13 leakage.<br><br><strong>Balls Deep:</strong> Unlocks <strong>M11–M13</strong> (10-Zone Elevation Hypoxia, Turnover EPA, Sacred Geometry M_rise), verified QB-only injury adjustments, the <strong>2-Key-Rung Perpetuity Alt Ladder</strong>, <strong>Always-On Wong Teasers</strong>, <strong>Regime Safe Totals</strong>, and <strong>Ceiling (+&phi;)</strong> escalators—and Balls Deep never overrules Just the Tip's side.<br><br><strong>DaVinci Mode:</strong> Opens the dual-slider <strong>Game-Script Simulator</strong> inside the Research Inspector so you can bend Margin and Total organically and watch spreads, totals, floors, and ceilings shift in real time."
    },
    {
        q: "Why does DixPix emphasize Weather & Altitude Physics?",
        a: "Standard sports research apps only look backward at box scores and hit rates. DixPix pulls live stadium temperature, wind speed, barometric pressure, and elevation to compute real <strong>Air Density (&rho;)</strong>, <strong>Field Goal Range Shifts (&Delta;D_FG)</strong>, <strong>Pass Game Modifiers (&Delta;Y)</strong>, and <strong>10-Zone Altitude Hypoxia</strong>. Tap the <strong>Weather Edge</strong> filter on Picks or visit the <strong>Weather Lab</strong> tab to spot outdoor wind/cold Unders and mountain altitude fatigue spots before the market adjusts."
    },
    {
        q: "How do I read and use all 13 Modules on the 13 Modules tab?",
        a: "<strong>Golden Rule: Every column on the 13 Modules table feeds directly into the Home Team's Unified Win &amp; Cover Probability (P_agg).</strong><br><br>• <strong>Tier 1 (Weight 34 — Core Efficiency):</strong> <strong>M1</strong> strips Vegas vig; <strong>M5</strong> models continuous yardage via Gamma survival curves; <strong>M7</strong> computes Air Density (&rho; vs 1.225 kg/m&sup3; sea level—lower = thinner air/Overs, higher = heavy cold air/Unders).<br>• <strong>Tier 2 (Weight 21 — High Leverage):</strong> <strong>M6</strong> checks prop alt efficiency (MER &gt; 1.15); <strong>M10</strong> computes 30% Profit Boost &amp; Round Robin EV; <strong>M12</strong> measures net 4Q-weighted Turnover EPA (<strong>Green +</strong> favors Home, <strong>Red -</strong> favors Away).<br>• <strong>Tier 3 (Weight 13 — Tempo, Sizing &amp; Altitude):</strong> <strong>M2</strong> enforces Quarter-Kelly sizing (4.0% cap); <strong>M3</strong> runs our 2-Key-Rung Alt &amp; Wong Teaser ladder; <strong>M11</strong> tracks somatic load (&Phi;_bio) and 10-Zone elevation climbs/drops (&Psi;_elev—uses spread sign, so <strong>negative points like -1.52 favor the Home Team</strong>, and Zone 7+ climbs override M13 hype).<br>• <strong>Tier 4 (Weight 8 — Friction &amp; Travel):</strong> <strong>M4</strong> models discrete counts (Poisson/NegBin); <strong>M8</strong> tracks the <strong>away team's</strong> jet lag &amp; travel CSI—so <strong>Red (&gt; 0.80) helps the Home Team</strong>.<br>• <strong>M9 (Fair Margin Hub) &amp; M13 (Sacred Geometry):</strong> <strong>M9</strong> combines pure EPA, turnovers, HFA, and travel into the independent fair spread; <strong>M13</strong> multiplies poll/market hype divergence by underdog defensive havoc (first number is the underdog's multiplier; the signed number in parentheses is the Home Team delta).<br>• <strong>Final Readout:</strong> <strong>&Omega;_fib</strong> combines all active modules into <strong>Home P_agg</strong>—<strong>&gt; 52.4% (Green)</strong> clears -110 break-even for the Home Team; <strong>&lt; 52.4% (Red)</strong> leans Away."
    },
    {
        q: "How do 2-Key-Rung Alts, Always-On Wong Teasers, and Regime Safe Totals work?",
        a: "Football games cluster heavily on key scoring margins (3, 7, 10, 14, 17, 21)—and a push doesn't pay. In Balls Deep, every spread gets two disciplined execution routes: a <strong>2-Key-Rung Alt</strong> that buys cleanly across two full scoring rungs with a .5 hook (e.g., -8.5 &rarr; -2.5 or +5.5 &rarr; +10.5), and an <strong>Always-On Wong Teaser</strong> (6-pt at -120 or 7-pt at -135) built for 2-leg teasers without eating heavy standalone alt juice. Totals route into <strong>Regime Safe Totals</strong>—dropping 4 points into Safe Alt Overs in confirmed dome/high-pace shootouts, or buying 4 points up into Safe Alt Unders in cold/wind/backup-QB grind games."
    },
    {
        q: "How do I use the Flagship 6-Pack, Porky's Fades, and the Bet Slip?",
        a: "The <strong>Flagship 6-Pack</strong> locks in our top 6 pre-kickoff plays of the current week (strictly 1 pick per game, blended Spread + O/U for clean uncorrelated Round Robins), led by our top 3 plays—the <strong>Ménage à Trois</strong>. Flip to <strong>Porky's Safe Floor Fades</strong> to see the 6 ugliest public traps (&le; -19.0% EV) paired with counter-strike Safe Floor fades. Tap <strong>+</strong> on any pick or open the slide-over <strong>Slip</strong> from any page to load 1-tap presets and inspect 30% Profit Boost payouts plus 2-Leg/3-Leg Round Robin ROI."
    },
    {
        q: "How do Moneyline (ML) Winners, Raw Dogs, Anchors, and ML Parlays work?",
        a: "Every game's independent fair spread feeds directly into our NFL/NCAA/CBB logistic curve at zero margin (<code>0 - Fair Spread</code>) to project the <strong>Straight-Up Outright Winner (ML Win %)</strong> and compare it against live sportsbook Moneyline odds (<code>h2h</code>).<br><br>• Filter by <strong>Moneyline</strong> on the Picks tab to shop priced MLs, compare DixPix Win% against Vig-Free Implied %, and add ML legs directly into the slide-over <strong>Slip</strong> for parlays or Round Robins.<br>• Anytime DixPix projects a Vegas underdog to win outright (&gt;50.0%), it triggers a gold <strong>RAW DOG</strong> badge (underdog ML SMASH stamps remain gated at &ge;58.7%).<br>• High-probability favorites priced between <strong>-350 and -181</strong> earn the cyan <strong>ANCHOR</strong> moniker for Round Robins, Patents, Yankees, Lucky 15/31 &amp; Heinz builds.<br>• On the <strong>Ledger</strong> tab, click the <strong>ML WINNERS &amp; RAW DOGS</strong> vault card to track our overall straight-up winner record and <strong>Raw Dogs</strong>."
    },
    {
        q: "How does the Historical Ledger grade picks—and what is 'Blue Balls'?",
        a: "Every game locks its closing line automatically at kickoff and grades live against ESPN final scores.<br><br>• <strong>HIT:</strong> Cleared the closing line (or won outright on ML).<br>• <strong>BLUE BALLS (BB):</strong> Brutal spread/total beat missed by <strong>&le; 3.0 points</strong> (a single field goal or less).<br>• <strong>MISS:</strong> Missed by more than 3.0 points.<br>• <strong>Grenades Dodged:</strong> Counts every public trap we stamped PASS (&le; -19.0% EV) that failed to cover. Click any of the <strong>8 Ledger Vault cards</strong> (including the quarantined <strong>Divergences</strong> Vault #8) to inspect every completed receipt."
    }
];

const BADGE_MONIKERS_CATALOG = [
    // --- GROUP 1: APEX & GOLD MINE ---
    {
        id: "apex_stack",
        group: "1. Apex Stack & Gold Mine (Ultra-Selective Top Tiers)",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-apex">[APEX STACK]</span>`,
        title: "Apex Stack — Highest-Conviction Tier",
        meaning: "The rarest top-shelf designation in DixPix. Fires only when multiple independent signals across our engine stack in full agreement on standard straight lines.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "78.9% Straight"
    },
    {
        id: "gold_mine",
        group: "1. Apex Stack & Gold Mine (Ultra-Selective Top Tiers)",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-gold-mine">[GOLD MINE]</span>`,
        title: "Gold Mine — Verified High-Hit Pocket",
        meaning: "Reserved for ultra-selective situational spots that have consistently produced our strongest long-term straight-line results across multiple seasons.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "83.3% Straight"
    },

    // --- GROUP 2: CONVERGENCE & CORE ACTION TIERS ---
    {
        id: "diamond",
        group: "2. Convergence & Core Action Tiers",
        sports: ["NFL", "NCAA"],
        pillHTML: `<span class="badge b-diamond">[DIAMOND]</span>`,
        title: "Diamond / Blue Moon Convergence",
        meaning: "Top-tier football conviction directly below Apex Stack and Gold Mine. Fires when core efficiency, matchup physics, and situational factors align cleanly.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "60.4% Straight"
    },
    {
        id: "snipeshot",
        group: "2. Convergence & Core Action Tiers",
        sports: ["NFL", "NCAA"],
        pillHTML: `<span class="badge b-smash">[SNIPESHOT]</span>`,
        title: "Snipeshot — Disciplined Weekly Convergence",
        meaning: "Disciplined secondary SMASH tier capturing reliable weekly edges where DixPix's core matchup and environmental ratings clear our action bar.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "59.1% Straight"
    },
    {
        id: "smash",
        group: "2. Convergence & Core Action Tiers",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-smash">SMASH</span>`,
        title: "SMASH — Green-Light Action Play",
        meaning: "Official DixPix green light. Indicates a high-value play where our fair projection beats the sportsbook line and passes every safety guardrail.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "58.8% Straight"
    },
    {
        id: "lean",
        group: "2. Convergence & Core Action Tiers",
        sports: ["NFL", "NCAA"],
        pillHTML: `<span class="badge b-cyan" style="opacity:0.88;">LEAN</span>`,
        title: "LEAN — Directional Edge Below SMASH",
        meaning: "DixPix sees a directional edge on this side, but it sits below full SMASH conviction. Best used to monitor injury news or pair into alternate lines.",
        rateLabel: "ROLE",
        overallRate: "Watch / Secondary Edge"
    },
    {
        id: "tease",
        group: "2. Convergence & Core Action Tiers",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-muted">TEASE</span>`,
        title: "TEASE — Tight Buffer / Skip Straight",
        meaning: "All Tease, No Squeeze. The margin is too tight to overcome standard sportsbook vig, so DixPix keeps it off the official action card.",
        rateLabel: "ROLE",
        overallRate: "Skipped Coin-Flip Buffer"
    },
    {
        id: "pass",
        group: "2. Convergence & Core Action Tiers",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-pass">PASS</span>`,
        title: "PASS — Public Trap or Hard Block",
        meaning: "Definitive stay-away or fade signal. Marks heavy negative-value public traps or guardrail-blocked spots that feed our Porky's Fades.",
        rateLabel: "ROLE",
        overallRate: "Avoid / Fade Candidate"
    },

    // --- GROUP 3: MONEYLINE, PARLAY & PACK MONIKERS ---
    {
        id: "raw_dog",
        group: "3. Moneyline, Parlay & Pack Monikers",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-gold">RAW DOG</span> <span class="badge b-smash">RAW DOG SMASH</span>`,
        title: "Raw Dog — Outright Underdog ML Call",
        meaning: "DixPix projects a Vegas Moneyline underdog to win the game outright. Raw Dog SMASH highlights our highest-confidence outright upset calls.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "50.9% Overall (65.4% SMASH)"
    },
    {
        id: "anchor",
        group: "3. Moneyline, Parlay & Pack Monikers",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-cyan">ANCHOR · RR/PAT/L31/HNZ</span>`,
        title: "Combinatoric Parlay / Round Robin Anchor",
        meaning: "High-reliability Moneyline favorite built to stabilize Round Robins, Patents, Yankees, Lucky 15/31, and Heinz tickets without heavy chalk juice.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "74.9% Overall"
    },
    {
        id: "menage_flex",
        group: "3. Moneyline, Parlay & Pack Monikers",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-gold">MÉNAGE #1</span> <span class="badge b-cyan">FLEX #4</span>`,
        title: "Flagship 6-Pack Slots (Ménage à Trois & Flex)",
        meaning: "MÉNAGE (#1–#3) marks the top 3 plays on the board; FLEX (#4–#6) rounds out the 6-Pack with clean, single-pick-per-game diversification.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "57.6% Straight"
    },
    {
        id: "porkys_trap",
        group: "3. Moneyline, Parlay & Pack Monikers",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-pass">DAY-SHIFT TRAP #1</span> <span class="badge b-pass">KEEP IT IN YOUR PANTS #4</span>`,
        title: "Porky's 6-Pack Trap & Safe Floor Fade Slots",
        meaning: "Spotlights the 6 ugliest public sucker bets on the slate and pairs each trap with a counter-strike Safe Floor fade on the opposite side.",
        rateLabel: "ROLE",
        overallRate: "Public Trap Counter-Strike"
    },

    // --- GROUP 4: MEN'S CBB HARDWOOD TIERS ---
    {
        id: "cbb_tier_a",
        group: "4. Men's CBB (NCAAB) Hardwood Tiers",
        sports: ["NCAAB"],
        pillHTML: `<span class="badge b-gold">TIER A · P1 ELITE</span>`,
        title: "Tier A · P1 Elite",
        meaning: "Top regular-season Men's CBB spread designation, reserved for our strongest hardwood convergence spots.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "63.0% Straight"
    },
    {
        id: "cbb_tier_b",
        group: "4. Men's CBB (NCAAB) Hardwood Tiers",
        sports: ["NCAAB"],
        pillHTML: `<span class="badge b-purple">P1 ELITE · TIER B</span>`,
        title: "P1 Elite · Tier B",
        meaning: "Secondary P1 Elite Men's CBB tier built for competitive hardwood matchups where late-game execution and style advantages align.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "59.4% Straight"
    },
    {
        id: "cbb_x5_scheme",
        group: "4. Men's CBB (NCAAB) Hardwood Tiers",
        sports: ["NCAAB"],
        pillHTML: `<span class="badge b-cyan">X5 PRESS/ZONE</span> <span class="badge b-cyan">X1 / X2</span>`,
        title: "CBB Situational & Style Badges (X5 / X1 / X2)",
        meaning: "Highlights standalone Men's CBB matchup edges driven by defensive style mismatches, hot-streak regression, or schedule/altitude fatigue.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "51.7% Straight (65.6% Safe Alt)"
    },
    {
        id: "cbb_tot_smash",
        group: "4. Men's CBB (NCAAB) Hardwood Tiers",
        sports: ["NCAAB"],
        pillHTML: `<span class="badge b-smash">TOT SMASH (UNDER)</span>`,
        title: "CBB Totals Under SMASH",
        meaning: "Highlights high-conviction Men's CBB Under spots where arena sightlines, tempo physics, or altitude suppress scoring below the posted total.",
        rateLabel: "OVERALL HIT RATE",
        overallRate: "56.9% Straight"
    },

    // --- GROUP 5: GUARDRAILS, QUARANTINE & LIVE WIRE ALERTS ---
    {
        id: "divergence",
        group: "5. Guardrails, Quarantine & Live Wire Alerts",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-gold">DIVERGENCE</span>`,
        title: "Market Divergence Quarantine",
        meaning: "Quarantines extreme model-vs-market gaps off the official SMASH and 6-Pack card so potential hidden-news outliers never pollute your bets.",
        rateLabel: "ROLE",
        overallRate: "Quarantined in Ledger Vault #8"
    },
    {
        id: "guard_veto",
        group: "5. Guardrails, Quarantine & Live Wire Alerts",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-pass">[GUARD] VETO</span> <span class="badge b-gold">NY6/CFP GUARD</span>`,
        title: "Hard Guardrail & Anti-Trap Vetoes",
        meaning: "Automatic safety overrides that strip SMASH or Raw Dog status in historically volatile spots like depleted bowl teams, late-season rest weeks, or sharp reverse steam.",
        rateLabel: "ROLE",
        overallRate: "Automatic Safety Override"
    },
    {
        id: "optout_portal",
        group: "5. Guardrails, Quarantine & Live Wire Alerts",
        sports: ["NCAA"],
        pillHTML: `<span class="badge b-gold">OPT-OUT/PORTAL</span>`,
        title: "Bowl Opt-Out & Transfer Portal Impact",
        meaning: "Flags active NCAA postseason opt-outs, transfer-portal exits, or coaching changes—already priced directly into DixPix's live fair spread and total.",
        rateLabel: "ROLE",
        overallRate: "Auto-Baked Roster Adjustment"
    },
    {
        id: "roster_txn",
        group: "5. Guardrails, Quarantine & Live Wire Alerts",
        sports: ["NFL", "NCAA"],
        pillHTML: `<span class="badge b-cyan">TXN</span> <span class="badge b-pass">BACKUP K</span> <span class="badge b-gold">ROSTER CLIFF</span>`,
        title: "Live Roster Wire (TXN · Backup Kicker · Roster Cliff)",
        meaning: "Alerts you to verified starter swaps, backup kicker downgrades, or significant multi-position roster dropoffs already factored into the line.",
        rateLabel: "ROLE",
        overallRate: "Live Roster Intelligence"
    },
    {
        id: "weather_venue",
        group: "5. Guardrails, Quarantine & Live Wire Alerts",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-cyan">LATE WX SHIFT</span> <span class="badge b-pass">VENUE CHECK</span> <span class="badge b-gold">CUSTOM</span>`,
        title: "Late Weather Shift · Venue Check · DaVinci Custom",
        meaning: "Flags late meteorological swings after Thursday's 6-Pack lock, cross-source stadium checks, or your own custom DaVinci Game-Script slider adjustments.",
        rateLabel: "ROLE",
        overallRate: "Live Environmental / Sim Alert"
    },
    {
        id: "ledger_outcomes",
        group: "5. Guardrails, Quarantine & Live Wire Alerts",
        sports: ["NFL", "NCAA", "NCAAB"],
        pillHTML: `<span class="badge b-smash">HIT</span> <span class="badge b-blue">BB (-1.5)</span> <span class="badge b-pass">MISS</span> <span class="badge b-smash">DODGED</span>`,
        title: "Auto-Graded Ledger Outcome Badges",
        meaning: "Every closing line freezes at kickoff/tip-off and grades automatically against ESPN finals. HIT = covered; BB (Blue Balls) = missed by 3 points or less; MISS = lost; DODGED = avoided PASS trap.",
        rateLabel: "ROLE",
        overallRate: "Auto-Graded ESPN Settlement"
    }
];

function classifyBadgeToMonikerId(rawText) {
    const u = String(rawText || "").toUpperCase().trim();
    if (!u) return "smash";
    if (u.includes("APEX STACK")) return "apex_stack";
    if (u.includes("GOLD MINE")) return "gold_mine";
    if (u.includes("DIAMOND") || u.includes("BLUE MOON")) return "diamond";
    if (u.includes("SNIPESHOT")) return "snipeshot";
    if (u.includes("TIER A") || u.includes("X7")) return "cbb_tier_a";
    if (u.includes("TIER B") || u.includes("P1 ELITE") || u.includes("X10")) return "cbb_tier_b";
    if (u.includes("X5") || u.includes("PRESS/ZONE") || /\bX[12]\b/.test(u)) return "cbb_x5_scheme";
    if (u.includes("TOT SMASH") || u.includes("MARCH DOME")) return "cbb_tot_smash";
    if (u.includes("GUARD") || u.includes("VETO") || u.includes("REST GUARD") || u.includes("NY6") || u.includes("CFP")) return "guard_veto";
    if (u.includes("DIVERGENCE")) return "divergence";
    if (u.includes("OPT-OUT") || u.includes("PORTAL")) return "optout_portal";
    if (u.includes("ANCHOR")) return "anchor";
    if (u.includes("RAW DOG") || u.includes("UPSET")) return "raw_dog";
    if (u.includes("MÉNAGE") || u.includes("MENAGE") || u.includes("FLEX") || u.includes("6-PACK")) return "menage_flex";
    if (u.includes("DAY-SHIFT") || u.includes("PANTS") || u.includes("PORKY")) return "porkys_trap";
    if (u.includes("ROSTER") || u.includes("ROTOWIRE") || u.includes("BACKUP K") || u.includes("TXN") || u.includes("INJURY WIRE") || u.includes("3RD-STRING")) return "roster_txn";
    if (u.includes("LATE WX") || u.includes("LATE WEATHER") || u.includes("VENUE CHECK") || u.includes("CUSTOM") || u.includes("M11>M13") || u.includes("FAA DELAY")) return "weather_venue";
    if (u === "SMASH" || u.includes("KEY SMASH")) return "smash";
    if (u === "LEAN") return "lean";
    if (u === "TEASE" || u === "TOO_CLOSE") return "tease";
    if (u === "PASS" || u.includes("PASS TRAP")) return "pass";
    if (u === "HIT" || u === "MISS" || u.startsWith("BB") || u.includes("BLUE BALLS") || u.includes("DODGED")) return "ledger_outcomes";
    return "smash";
}

function getBadgeCatalogEntry(monikerId) {
    return BADGE_MONIKERS_CATALOG.find(item => item.id === monikerId) || BADGE_MONIKERS_CATALOG[0];
}

function syncFaqSubTabUI() {
    const isBadges = (AppState.faqSubTab === "badges");
    const btnQ = document.getElementById("faq-subtab-questions");
    const btnB = document.getElementById("faq-subtab-badges");
    const panQ = document.getElementById("faq-panel-questions");
    const panB = document.getElementById("faq-panel-badges");
    const cntB = document.getElementById("faq-badge-count");
    if (btnQ) {
        btnQ.classList.toggle("active", !isBadges);
        btnQ.setAttribute("aria-selected", !isBadges ? "true" : "false");
    }
    if (btnB) {
        btnB.classList.toggle("active", isBadges);
        btnB.setAttribute("aria-selected", isBadges ? "true" : "false");
    }
    if (panQ) panQ.style.display = isBadges ? "none" : "block";
    if (panB) panB.style.display = isBadges ? "block" : "none";
    if (cntB) cntB.textContent = String(BADGE_MONIKERS_CATALOG.length);
    if (isBadges) renderBadgesGlossary();
}

window.setFaqSubTab = function(subTab, highlightBadgeId = null) {
    AppState.faqSubTab = (subTab === "badges") ? "badges" : "questions";
    if (highlightBadgeId) {
        AppState.faqBadgeFilter = "ALL";
        AppState.faqBadgeSearch = "";
        AppState.faqHighlightBadgeId = highlightBadgeId;
    } else {
        AppState.faqHighlightBadgeId = null;
    }
    syncFaqSubTabUI();
    if (AppState.faqSubTab === "badges" && highlightBadgeId) {
        requestAnimationFrame(() => {
            const targetCard = document.getElementById(`badge-card-${highlightBadgeId}`);
            if (targetCard) {
                targetCard.scrollIntoView({ behavior: "smooth", block: "center" });
                targetCard.classList.add("is-highlighted");
                setTimeout(() => {
                    targetCard.classList.remove("is-highlighted");
                    if (AppState.faqHighlightBadgeId === highlightBadgeId) AppState.faqHighlightBadgeId = null;
                }, 3200);
            }
        });
    }
};

window.setFaqBadgeFilter = function(flt) {
    AppState.faqBadgeFilter = flt || "ALL";
    AppState.faqHighlightBadgeId = null;
    renderBadgesGlossary();
};

window.setFaqBadgeSearch = function(val) {
    AppState.faqBadgeSearch = String(val || "").trim().toLowerCase();
    AppState.faqHighlightBadgeId = null;
    renderBadgesGlossary();
};

window.openBadgeGlossary = function(monikerId = null, event = null) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    closeBadgeClickPopup();
    hideDixPixPopover();
    window.closeMobileInspector();
    window.setAppView("faq");
    window.setFaqSubTab("badges", monikerId || null);
};

function renderBadgesGlossary() {
    const container = document.getElementById("faq-badges-glossary");
    if (!container) return;

    const flt = AppState.faqBadgeFilter || "ALL";
    const q = AppState.faqBadgeSearch || "";

    const filtered = BADGE_MONIKERS_CATALOG.filter(item => {
        if (flt === "NFL" && !item.sports.includes("NFL")) return false;
        if (flt === "NCAA" && !item.sports.includes("NCAA")) return false;
        if (flt === "NCAAB" && !item.sports.includes("NCAAB")) return false;
        if (flt === "CORE" && !(item.group.startsWith("2.") || item.group.startsWith("5."))) return false;
        if (q) {
            const hay = `${item.title} ${item.meaning} ${item.overallRate} ${item.group} ${item.sports.join(" ")}`.toLowerCase();
            if (!hay.includes(q)) return false;
        }
        return true;
    });

    const groupsMap = new Map();
    filtered.forEach(item => {
        if (!groupsMap.has(item.group)) groupsMap.set(item.group, []);
        groupsMap.get(item.group).push(item);
    });

    const toolbarHTML = `
        <div class="badge-glossary-toolbar">
            <div class="chip-group">
                <button type="button" class="chip ${flt === "ALL" ? "active" : ""}" onclick="window.setFaqBadgeFilter('ALL')">All Badges (${BADGE_MONIKERS_CATALOG.length})</button>
                <button type="button" class="chip ${flt === "NFL" ? "active" : ""}" onclick="window.setFaqBadgeFilter('NFL')">NFL</button>
                <button type="button" class="chip ${flt === "NCAA" ? "active-smash" : ""}" onclick="window.setFaqBadgeFilter('NCAA')">NCAAF</button>
                <button type="button" class="chip ${flt === "NCAAB" ? "active-gold" : ""}" onclick="window.setFaqBadgeFilter('NCAAB')">Men's CBB</button>
                <button type="button" class="chip ${flt === "CORE" ? "active-weather" : ""}" onclick="window.setFaqBadgeFilter('CORE')">Core Tiers &amp; Guards</button>
            </div>
            <input type="text" class="search-input" style="width:210px;" placeholder="Search badge or moniker..." value="${(AppState.faqBadgeSearch || "").replace(/"/g, "&quot;")}" oninput="window.setFaqBadgeSearch(this.value)" />
        </div>
    `;

    const sectionsHTML = groupsMap.size === 0
        ? `<div class="empty-state">No badges or monikers match "${AppState.faqBadgeSearch}".</div>`
        : Array.from(groupsMap.entries()).map(([groupName, items]) => `
            <div class="badge-glossary-section">
                <div class="badge-glossary-sec-head">
                    <span>${groupName}</span>
                    <span>${items.length} ${items.length === 1 ? "BADGE" : "BADGES"}</span>
                </div>
                <div class="badge-glossary-grid">
                    ${items.map(item => `
                        <div class="badge-glossary-card ${AppState.faqHighlightBadgeId === item.id ? "is-highlighted" : ""}" id="badge-card-${item.id}">
                            <div class="bgc-top">
                                <div class="bgc-pills">${item.pillHTML}</div>
                                <div class="bgc-sports">
                                    ${item.sports.map(sp => `<span class="bgc-sport-tag">${sp === "NCAA" ? "NCAAF" : (sp === "NCAAB" ? "CBB" : sp)}</span>`).join("")}
                                </div>
                            </div>
                            <div class="bgc-title">${item.title}</div>
                            <div class="bgc-meaning">${item.meaning}</div>
                            <div class="bgc-meta">
                                <div class="bgc-meta-row"><span class="bgc-meta-k">${item.rateLabel || "OVERALL HIT RATE"}</span><span class="bgc-meta-v" style="color:${item.rateLabel === "ROLE" ? "var(--cyan)" : "var(--emerald)"};">${item.overallRate}</span></div>
                            </div>
                        </div>
                    `).join("")}
                </div>
            </div>
        `).join("");

    container.innerHTML = toolbarHTML + sectionsHTML;
}

// ==========================================
// PICKS-PAGE INTERACTIVE CLICK-ON-BADGE POPUP ("What are Badges?" LINK)
// ==========================================
let _activeBadgeClickEl = null;

const BADGE_ESPN_LINEUP_CACHE = new Map();
const BADGE_ESPN_SB_CACHE = { NFL: null, NCAA: null, NCAAB: null };
const BADGE_LINEUP_TTL_MS = 5 * 60 * 1000;
let _badgePopupRenderSeq = 0;
let _activeBadgeGameCtx = null;

function _bcpEsc(v) {
    return String(v == null ? "" : v)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}

function _bcpIsSelfSwap(txt) {
    const m = String(txt || "").match(/:\s*([A-Za-z0-9'. -]+?)\s*(?:->|→)\s*([A-Za-z0-9'. -]+?)\s*$/);
    return Boolean(m && m[1].trim().toLowerCase() === m[2].trim().toLowerCase());
}

function _bcpIsRosterFocusedBadge(rawText, monikerId) {
    if (monikerId === "roster_txn" || monikerId === "optout_portal" || monikerId === "guard_veto" || monikerId === "divergence") {
        return true;
    }
    return /\bROSTER\b|ROTOWIRE|INJURY\s*WIRE|ROSTER\s*CLIFF|3RD-STRING|BACKUP\s*K|KICKER|\bTXN\b|ROSTER\s*TXN|OPT-OUT|PORTAL|BOWL\s*DOG\s*GUARD|NY6\/CFP|W17-18\s*REST|REST\s*GUARD|LINEUP|STARTER|COACH\/QB|UNRATED/i.test(String(rawText || ""));
}

function _bcpNormPlayerName(nm) {
    return String(nm || "").toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
}

function _bcpIsNameInInjurySet(playerName, injSet) {
    if (!playerName || !injSet || injSet.size === 0) return false;
    const norm = _bcpNormPlayerName(playerName);
    if (!norm) return false;
    if (injSet.has(norm)) return true;
    const parts = norm.split(" ");
    const last = parts[parts.length - 1];
    const firstInit = parts[0] ? parts[0][0] : "";
    for (const inj of injSet) {
        if (inj === norm) return true;
        const ip = inj.split(" ");
        const iLast = ip[ip.length - 1];
        const iFirstInit = ip[0] ? ip[0][0] : "";
        if (last && iLast && last.length >= 4 && last === iLast && firstInit && iFirstInit && firstInit === iFirstInit) {
            return true;
        }
    }
    return false;
}

function _bcpExtractInjuredNameSet(tel) {
    const out = new Set();
    const arr = (tel && Array.isArray(tel.injuries_summary)) ? tel.injuries_summary : [];
    arr.forEach(item => {
        const s = String(item || "");
        if (!/\b(OUT|INJURED RESERVE|IR|SUSPENDED|OPT-OUT|PORTAL)\b/i.test(s)) return;
        const nm = s.replace(/\s*\([^)]*\)\s*$/, "").trim();
        const norm = _bcpNormPlayerName(nm);
        if (norm) out.add(norm);
    });
    return out;
}

function _bcpClassifyInjuryUnit(itemStr) {
    const m = String(itemStr || "").match(/\(\s*([A-Z0-9/ -]+?)\s*,/i);
    const pos = m ? m[1].trim().toUpperCase() : "";
    if (/^(K|PK|P|LS|KR|PR|ST)$/.test(pos)) return "ST";
    if (/^(DE|DT|DL|NT|EDGE|LB|ILB|OLB|MLB|WLB|SLB|CB|DB|S|FS|SS|SAF|NB)$/.test(pos)) return "DEF";
    if (/^(QB|RB|FB|WR|TE|OL|OT|OG|OC|G|T|C|LT|LG|RG|RT)$/.test(pos)) return "OFF";
    return "OFF";
}

function getTailoredBadgePopupDef(rawText, monikerId, entry, g, isHoops) {
    const t = String(rawText || "").toUpperCase();
    const vm = (g && g.v250Model) || {};
    const ub = vm.unit_breakdown || {};
    const bov = vm.bowl_overrides || {};

    if (/INJURY\s*WIRE/i.test(t)) {
        const mPts = String(rawText || "").match(/\(([^)]+)\)/);
        const tag = mPts ? ` (${mPts[1]})` : "";
        return {
            title: `Injury Wire Adjustment${tag}`,
            meaning: "Quantifies the verified net spread shift from confirmed OUT / IR starters across offense, defense, and special teams — QB replacement deltas, RB/WR/TE skill losses, OL trenches, and defensive havoc absences already baked into DixPix's fair line."
        };
    }
    if (/ROSTER\s*CLIFF/i.test(t)) {
        const drivers = [];
        if (Math.abs(Number(ub.qb_home_edge || 0)) >= 0.1) drivers.push("QB 3-Path");
        if (Math.abs(Number(ub.wr1_scaled_edge || 0)) >= 0.1) drivers.push("WR1 Alpha");
        if (Math.abs(Number(ub.ol_trench_home_edge || 0)) >= 0.1 || Math.abs(Number(ub.ol_cluster_cliff_pts || 0)) >= 0.1) drivers.push("OL Trench");
        if (Math.abs(Number(ub.wr_cb_clean_edge || 0)) >= 0.1) drivers.push("WR/CB Clean");
        if (Math.abs(Number(ub.def_havoc_home_edge || 0)) >= 0.1) drivers.push("Def Havoc (DL/CB/S)");
        if (Math.abs(Number(ub.lb_cluster_cliff_pts || 0)) >= 0.1) drivers.push("LB Cluster");
        if (Math.abs(Number(ub.skill_home_edge || 0)) >= 0.1) drivers.push("RB/WR/TE Skill");
        const drvTxt = drivers.length ? ` Active drivers: ${drivers.join(", ")}.` : "";
        return {
            title: "Roster Cliff (All-Pos 3-Path Fib-5)",
            meaning: `Fires when verified starter absences create a measurable star-tier or multi-position dropoff across QB, RB, WR, TE, OL, DL/EDGE, LB, or Secondary evaluated on DixPix's 3-Path replacement curve with Fibonacci-5 decay.${drvTxt}`
        };
    }
    if (/3RD-STRING\s*QB/i.test(t)) {
        return {
            title: "3rd-String QB Guardrail & TT Under Pivot",
            meaning: "Fires when a team is forced down to a third-string or deep-backup quarterback. Applies the verified QB replacement spread delta and flags the affected offense's Team Total Under pivot."
        };
    }
    if (/BACKUP\s*K|KICKER/i.test(t)) {
        return {
            title: "Backup Kicker & P3 Field-Goal Delta",
            meaning: "Triggered when a team's starting kicker is OUT or replaced. Applies Fibonacci-weighted P3 kicking accuracy & range adjustments directly to both the fair spread and projected total."
        };
    }
    if (/^ROSTER(?:\s*\[LOCKED\])?$/i.test(t.trim())) {
        return {
            title: isHoops ? "Forensic 10-Man Rotation & Unit Matchups" : "Forensic Full-Depth Lineup & Unit Matchups",
            meaning: isHoops
                ? "Full Balls Deep roster receipt for this matchup — Starting 5 plus 6M–10M bench rotation (PPG/RPG/APG/MPG), defensive scheme, glass control, RotoWire breaking blurbs, and OUT/IR injuries."
                : "Full Balls Deep roster receipt for this matchup — QB1, RB, WR, TE, 5-man O-Line, DL/EDGE, LB, CB, S & K1 depth, unit-vs-unit matchup edges, RotoWire blurbs, and OUT/IR wire."
        };
    }
    if (/ROTOWIRE/i.test(t)) {
        return {
            title: "RotoWire Breaking Player Wire (Balls Deep)",
            meaning: "Live RotoWire breaking availability updates (CLEARED / OUT / WATCH) across NFL, NCAAF, and Men's CBB — strictly locked inside Balls Deep alongside DixPix's Forensic Lineup & Roster Receipt."
        };
    }
    if (/\bTXN\b|ROSTER\s*TXN/i.test(t)) {
        return {
            title: "Live Roster Transaction Wire (TXN)",
            meaning: isHoops
                ? "Tracks confirmed Men's CBB roster transactions, suspensions, injury clearances, and P3 rotation adjustments already priced into this game's fair line."
                : "Verified starter swaps, depth-chart promotions, breaking-wire clearances (CLEARED / expected to play), and position-weighted point deltas across Offense, Defense & Special Teams currently priced into the fair line."
        };
    }
    if (/OPT-OUT|PORTAL/i.test(t)) {
        const netShift = (bov && Math.abs(Number(bov.optout_net_home_spread_shift || 0)) >= 0.1)
            ? ` Net baked-in spread shift: ${fmtSigned(bov.optout_net_home_spread_shift, 1)} pts.`
            : "";
        return {
            title: "Bowl Opt-Out & Transfer Portal Wire",
            meaning: `Tracks verified bowl opt-outs, transfer portal exits, QB1 availability, and coaching changes automatically scraped and baked into DixPix's fair spread and total.${netShift}`
        };
    }
    if (/BOWL\s*DOG\s*GUARD/i.test(t)) {
        return {
            title: "Non-CFP Bowl Underdog Guardrail",
            meaning: "Vetoes SMASH and Raw Dog status on non-playoff bowl underdogs missing a head coach, QB1, or multiple portal/opt-out starters (or taking heavy sharp reverse steam)."
        };
    }
    if (/NY6\/CFP/i.test(t)) {
        return {
            title: "NY6 / CFP Spread & ML Quarantine",
            meaning: "Holds major Playoff and NY6 spreads and moneylines off the official SMASH card because market lines are hyper-efficient with month-long prep variance."
        };
    }
    if (/W17-18\s*REST|REST\s*GUARD/i.test(t)) {
        return {
            title: "Weeks 17-18 Rest & Starter-Sit Guard",
            meaning: "Flags late-season games with playoff-seeding rest risk, snap-count limits, or unannounced starter benchings so spreads are verified against live actives."
        };
    }
    if (/DIVERGENCE/i.test(t)) {
        return {
            title: "Market Divergence Quarantine",
            meaning: "DixPix's fair line sits outside our safety cap from Vegas. Always verify the priced-in active lineup, QB1 status, and injury/portal wire below before firing."
        };
    }
    if (/M11.*M13|HYPOXIA/i.test(t)) {
        return {
            title: "M11 > M13 Altitude Hypoxia Override",
            meaning: "Zone 7+ mountain climb overrides underdog M13 hype because thin-air 4Q stamina drag dominates late-game possessions."
        };
    }
    if (/FAA\s*DELAY/i.test(t)) {
        return {
            title: "M8 Charter Delay Shock",
            meaning: "Applies a live total drag when verified road-team travel disruption compresses pre-game recovery and offensive execution."
        };
    }
    return { title: entry.title, meaning: entry.meaning };
}

function _bcpBuildModelDeltaPills(g, isHoops) {
    if (!g) return [];
    const pills = [];
    const awayCode = cleanTeamCode(g.awayTeam || "AWAY");
    const homeCode = cleanTeamCode(g.homeTeam || "HOME");
    const sideTeam = (val) => (Number(val) >= 0 ? homeCode : awayCode);

    if (isHoops) {
        const at = g.awayTel || {};
        const ht = g.homeTel || {};
        const aStar = Number(at.star_injury_delta || 0);
        const hStar = Number(ht.star_injury_delta || 0);
        if (Math.abs(aStar) >= 0.1) pills.push({ lbl: `${awayCode} Star Δ: ${fmtSigned(aStar, 1)} pts`, cls: "bcp-pill-red", tip: `Live ${awayCode} player availability adjustment (rolling P3>15 Fibonacci net-replacement) baked into the fair spread.` });
        if (Math.abs(hStar) >= 0.1) pills.push({ lbl: `${homeCode} Star Δ: ${fmtSigned(hStar, 1)} pts`, cls: "bcp-pill-red", tip: `Live ${homeCode} player availability adjustment (rolling P3>15 Fibonacci net-replacement) baked into the fair spread.` });
        if (at.txn_alert) pills.push({ lbl: `${awayCode} TXN ACTIVE`, cls: "bcp-pill-cyan", tip: `Verified ${awayCode} non-injury roster transaction (suspension, clearance, or reinstatement) currently priced in.` });
        if (ht.txn_alert) pills.push({ lbl: `${homeCode} TXN ACTIVE`, cls: "bcp-pill-cyan", tip: `Verified ${homeCode} non-injury roster transaction (suspension, clearance, or reinstatement) currently priced in.` });
        return pills;
    }

    const vm = g.v250Model || {};
    const ub = vm.unit_breakdown || {};
    const nb = vm.ncaa_breakdown || {};
    const bov = vm.bowl_overrides || {};

    const injDiff = Number((g.m9Base && g.m9Base.injurySpreadDiff) || 0);
    if (Math.abs(injDiff) >= 0.25) {
        const fav = injDiff < 0 ? homeCode : awayCode;
        pills.push({ lbl: `Inj Wire: ${fav} +${Math.abs(injDiff).toFixed(1)} pts`, cls: "bcp-pill-red", tip: `Net verified starter injury wire edge favoring ${fav} (+${Math.abs(injDiff).toFixed(1)} pts on the spread).` });
    }
    if (Math.abs(Number(ub.qb_home_edge || 0)) >= 0.05) {
        const v = Number(ub.qb_home_edge);
        const fav = sideTeam(v);
        pills.push({ lbl: `QB 3-Path: ${fav} +${Math.abs(v).toFixed(2)}`, cls: "bcp-pill-cyan", tip: `Live QB availability & 3-Path replacement delta (+${Math.abs(v).toFixed(2)} pts toward ${fav}). Prices recent QB status/swap deltas — full-season QB1 rating is already baked into team EPA.` });
    }
    if (Math.abs(Number(ub.wr1_scaled_edge || 0)) >= 0.05) {
        const v = Number(ub.wr1_scaled_edge);
        const fav = sideTeam(v);
        pills.push({ lbl: `WR1 Alpha: ${fav} +${Math.abs(v).toFixed(2)}`, cls: "bcp-pill-gold", tip: `Active WR1 alpha injury/availability delta favoring ${fav} (+${Math.abs(v).toFixed(2)} pts).` });
    }
    if (Math.abs(Number(ub.wr_cb_clean_edge || 0)) >= 0.05) {
        const v = Number(ub.wr_cb_clean_edge);
        const fav = sideTeam(v);
        pills.push({ lbl: `WR/CB Clean: ${fav} +${Math.abs(v).toFixed(2)}`, cls: "bcp-pill-gold", tip: `Verified active WR/CB injury delta favoring ${fav} (+${Math.abs(v).toFixed(2)} pts) from live starter absences.` });
    }
    if (Math.abs(Number(ub.skill_home_edge || 0)) >= 0.1) {
        const v = Number(ub.skill_home_edge);
        const fav = sideTeam(v);
        pills.push({ lbl: `RB/WR/TE Skill: ${fav} +${Math.abs(v).toFixed(2)}`, cls: "bcp-pill-cyan", tip: `Skill-position (RB/WR/TE) availability replacement delta favoring ${fav} (+${Math.abs(v).toFixed(2)} pts).` });
    }
    if (Math.abs(Number(ub.ol_trench_home_edge || 0)) >= 0.05) {
        const v = Number(ub.ol_trench_home_edge);
        const fav = sideTeam(v);
        pills.push({ lbl: `OL Inj Δ: ${fav} +${Math.abs(v).toFixed(2)}`, cls: "bcp-pill-gold", tip: `Live O-Line starter injury delta (+${Math.abs(v).toFixed(2)} pts toward ${fav} from >=70% snap-share absences). Separate from the season-long OL Pass-Pro vs DL matchup below.` });
    }
    if (Math.abs(Number(ub.ol_cluster_cliff_pts || 0)) >= 0.05) {
        const v = Number(ub.ol_cluster_cliff_pts);
        const fav = sideTeam(v);
        pills.push({ lbl: `OL Cliff: ${fav} +${Math.abs(v).toFixed(2)}`, cls: "bcp-pill-red", tip: `Multi-starter offensive line cluster cliff favoring ${fav} (+${Math.abs(v).toFixed(2)} pts).` });
    }
    if (Math.abs(Number(ub.def_havoc_home_edge || 0)) >= 0.05) {
        const v = Number(ub.def_havoc_home_edge);
        const fav = sideTeam(v);
        pills.push({ lbl: `Def Havoc Δ: ${fav} +${Math.abs(v).toFixed(2)}`, cls: "bcp-pill-cyan", tip: `Active defensive havoc starter absence delta (DL/EDGE/LB/CB/S) favoring ${fav} (+${Math.abs(v).toFixed(2)} pts).` });
    }
    if (Math.abs(Number(ub.lb_cluster_cliff_pts || 0)) >= 0.05) {
        const v = Number(ub.lb_cluster_cliff_pts);
        const fav = sideTeam(v);
        pills.push({ lbl: `LB Cliff: ${fav} +${Math.abs(v).toFixed(2)}`, cls: "bcp-pill-red", tip: `Linebacker cluster injury cliff favoring ${fav} (+${Math.abs(v).toFixed(2)} pts).` });
    }

    const kSp = Number(ub.kicker_home_edge || nb.kicker_home_edge || 0);
    const kTot = Number(ub.kicker_tot_delta || nb.kicker_tot_delta || 0);
    if (Math.abs(kSp) >= 0.01 || Math.abs(kTot) >= 0.01) {
        pills.push({ lbl: `Kicker Δ: ${fmtSigned(kSp, 2)} sp / ${fmtSigned(kTot, 2)} tot`, cls: "bcp-pill-red", tip: `Uncapped Kicker P3 Fibonacci net-replacement shift (${fmtSigned(kSp, 2)} spread / ${fmtSigned(kTot, 2)} total).` });
    }
    if (bov && bov.pre_roster_fair_home_c4 !== undefined && bov.post_roster_fair_home_c4 !== undefined && Math.abs(Number(bov.optout_net_home_spread_shift || 0)) >= 0.1) {
        pills.push({
            lbl: `Opt-Out Shift: ${homeCode} ${fmtSigned(bov.pre_roster_fair_home_c4, 1)} -> ${fmtSigned(bov.post_roster_fair_home_c4, 1)}`,
            cls: "bcp-pill-gold",
            tip: `Bowl opt-out and transfer portal spread adjustment already baked into ${homeCode}'s fair line.`
        });
    }
    if (Math.abs(Number(nb.qb_inj_home_edge || 0)) >= 0.1) {
        const v = Number(nb.qb_inj_home_edge);
        const fav = sideTeam(v);
        pills.push({ lbl: `NCAA QB Δ: ${fav} +${Math.abs(v).toFixed(1)}`, cls: "bcp-pill-red", tip: `Verified NCAA QB availability delta favoring ${fav} (+${Math.abs(v).toFixed(1)} pts).` });
    }
    if (Math.abs(Number(bov.optout_tot_drag || 0)) >= 0.1) {
        pills.push({ lbl: `Opt-Out Total: ${fmtSigned(bov.optout_tot_drag, 2)} pts`, cls: "bcp-pill-cyan", tip: `Bowl opt-out total scoring drag (${fmtSigned(bov.optout_tot_drag, 2)} pts) baked into the fair O/U.` });
    }
    if (ub.has_roster_cliff) {
        pills.push({ lbl: "ROSTER CLIFF: ACTIVE", cls: "bcp-pill-gold", tip: "Multi-position or star-tier starter absence crossed DixPix's 3-Path Fib-5 roster cliff threshold." });
    }
    if (vm.w17_18_rest_guard) {
        pills.push({ lbl: "W17-18 REST GUARD", cls: "bcp-pill-gold", tip: "Late-season seeding/rest risk active — spread SMASH quarantined until active inactives lock." });
    }
    return pills;
}

function _bcpRenderDeltaStripHTML(g, isHoops) {
    const pills = _bcpBuildModelDeltaPills(g, isHoops);
    if (!pills.length) return "";
    const gKey = String((g && (g.gameId || g.matchup)) || "g").replace(/[^A-Za-z0-9_]/g, "");
    const rendered = pills.map((p, i) => {
        if (!p.tip) return `<span class="bcp-pill ${p.cls}">${_bcpEsc(p.lbl)}</span>`;
        const tk = registerTipHTML(`bcp_dp_${gKey}_${i}`, `
            <div class="dp-pop-head"><span>ACTIVE ROSTER DELTA</span><span style="color:var(--gold);">${_bcpEsc(p.lbl)}</span></div>
            <div class="dp-pop-why">${_bcpEsc(p.tip)}</div>
        `);
        return `<span class="bcp-pill ${p.cls} has-tip" data-tip-key="${tk}" data-tip-tap="1">${_bcpEsc(p.lbl)}</span>`;
    }).join("");
    return `<div class="bcp-delta-strip"><span class="bcp-delta-lbl">ROSTER Δ</span>${rendered}</div>`;
}

function _bcpBuildForensicUnitGridHTML(g, isHoops) {
    if (!g) return "";
    const awayCode = cleanTeamCode(g.awayTeam || "AWAY");
    const homeCode = cleanTeamCode(g.homeTeam || "HOME");
    const gKey = String(g.gameId || `${awayCode}_${homeCode}`).replace(/[^A-Za-z0-9_]/g, "");
    const at = g.awayTel || {};
    const ht = g.homeTel || {};
    const vm = g.v250Model || {};
    const cells = [];
    const subCells = [];

    const edgeVal = (val, dec = 2) => {
        const n = Number(val || 0);
        if (Math.abs(n) < 0.01) return `<span class="bcp-meta">Even (0.00)</span>`;
        const tm = n > 0 ? homeCode : awayCode;
        const col = Math.abs(n) >= 0.5 ? "bcp-txt-em" : "bcp-txt-cyan";
        return `<span class="${col}">${_bcpEsc(tm)} +${Math.abs(n).toFixed(dec)} pts</span>`;
    };

    const mkTip = (suffix, headLeft, headRight, why, rows = []) => registerTipHTML(
        `bcp_um_${gKey}_${suffix}`,
        `<div class="dp-pop-head"><span>${headLeft}</span><span style="color:var(--cyan);">${headRight}</span></div>` +
        `<div class="dp-pop-why">${why}</div>` +
        (rows.length ? `<div class="dp-pop-rows">${rows.join("")}</div>` : "")
    );

    if (isHoops) {
        if (at.adj_o !== undefined && ht.adj_o !== undefined) {
            const valStr = `${awayCode} ${Number(at.adj_o).toFixed(0)}/${Number(at.adj_d).toFixed(0)} · ${homeCode} ${Number(ht.adj_o).toFixed(0)}/${Number(ht.adj_d).toFixed(0)}`;
            cells.push({
                k: "OFF / DEF EFF",
                v: valStr,
                tipKey: mkTip("cbb_eff", "ADJUSTED EFFICIENCY", "Pts / 100 Poss", "Opponent-adjusted offensive points scored vs. defensive points allowed per 100 possessions (higher Off / lower Def is better).", [
                    _popRow(awayCode, `Off ${Number(at.adj_o).toFixed(1)} · Def ${Number(at.adj_d).toFixed(1)}`),
                    _popRow(homeCode, `Off ${Number(ht.adj_o).toFixed(1)} · Def ${Number(ht.adj_d).toFixed(1)}`)
                ])
            });
        }
        if (g.m12) {
            cells.push({
                k: "DEF STL / BLK",
                v: `${awayCode} ${g.m12.awayStlPct}%/${g.m12.awayBlkPct}% · ${homeCode} ${g.m12.homeStlPct}%/${g.m12.homeBlkPct}%`,
                tipKey: mkTip("cbb_m12", "M12 DEFENSIVE DISRUPTION", "Steal% / Block%", "Live-ball steal rate and rim-protection block rate feeding M12 defensive disruption.")
            });
        }
        if (g.m13Details) {
            cells.push({
                k: "GLASS (OREB/DREB)",
                v: `${edgeVal(g.m13Details.netGlassHomePts, 2)}`,
                tipKey: mkTip("cbb_m13", "M13 GLASS CONTROL", "Second-Chance Edge", "Net offensive & defensive rebounding margin converted into spread points.")
            });
        }
        if (at.def_style || ht.def_style) {
            cells.push({
                k: "DEF SCHEME",
                v: `${awayCode} ${_bcpEsc(at.def_style || "BAL")} · ${homeCode} ${_bcpEsc(ht.def_style || "BAL")}`,
                tipKey: mkTip("cbb_sch", "DEFENSIVE SCHEME MATCHUP", "Press / Zone / Bal", "Play-by-play defensive scheme profile used to detect X5 Press/Zone mismatches.")
            });
        }
    } else if (g.league === "NFL" && vm.unit_breakdown) {
        const ub = vm.unit_breakdown;
        const apx = ub.apex_telemetry || {};

        const airN = Number(ub.wr_te_rb_vs_sec_pts || 0);
        cells.push({
            k: "WR/TE/RB vs SEC",
            v: edgeVal(airN, 2),
            tipKey: mkTip("nfl_air", "PASS-CATCHERS vs SECONDARY", `${airN >= 0 ? homeCode : awayCode} +${Math.abs(airN).toFixed(2)} pts`,
                "Season-level Ridge SOS style-fit matching outside WRs vs boundary CBs, slot/TEs vs middle coverage, and RB checkdowns vs linebackers (non-garbage-time PBP).",
                [_popRow("Priced Spread Edge", `${Math.abs(airN) < 0.01 ? "Even" : `${airN > 0 ? homeCode : awayCode} +${Math.abs(airN).toFixed(2)} pts`}`, "var(--cyan)")])
        });

        const runN = Number(ub.run_trench_fit_pts || 0);
        cells.push({
            k: "RB RUN TRENCH",
            v: edgeVal(runN, 2),
            tipKey: mkTip("nfl_run", "RUN GAME vs FRONT-7", `${runN >= 0 ? homeCode : awayCode} +${Math.abs(runN).toFixed(2)} pts`,
                "Rushing EPA & stuff-avoidance matched directly against the opposing Front-7's run defense and tackle-for-loss rate, weighted by rush share.",
                [_popRow("Priced Spread Edge", `${Math.abs(runN) < 0.01 ? "Even" : `${runN > 0 ? homeCode : awayCode} +${Math.abs(runN).toFixed(2)} pts`}`, "var(--cyan)")])
        });

        const passN = Number(ub.pass_trench_linear_pts || 0);
        const olInjN = Number(ub.ol_trench_home_edge || 0);
        cells.push({
            k: "OL PASS-PRO vs DL",
            v: edgeVal(passN, 2),
            tipKey: mkTip("nfl_ol", "SEASON PASS-PRO vs PASS RUSH", `${passN >= 0 ? homeCode : awayCode} +${Math.abs(passN).toFixed(2)} pts`,
                "Full-season O-Line pressure/sack rate allowed vs opposing D-Line pressure generated, weighted by pass volume. Active starter OL injuries are priced separately in the ROSTER Δ pills above.",
                [
                    _popRow("Season Trench Matchup", `${Math.abs(passN) < 0.01 ? "Even" : `${passN > 0 ? homeCode : awayCode} +${Math.abs(passN).toFixed(2)} pts`}`, "var(--emerald)"),
                    ...(Math.abs(olInjN) >= 0.05 ? [_popRow("Active OL Injury Δ", `${olInjN > 0 ? homeCode : awayCode} +${Math.abs(olInjN).toFixed(2)} pts`, "var(--gold)")] : [])
                ])
        });

        let havValHTML = "";
        let havTipRows = [];
        if (at.def_havoc_rate !== undefined && ht.def_havoc_rate !== undefined) {
            const aHav = Number(at.def_havoc_rate) * 100;
            const hHav = Number(ht.def_havoc_rate) * 100;
            const aCls = aHav >= hHav + 0.5 ? "bcp-txt-cyan" : "";
            const hCls = hHav >= aHav + 0.5 ? "bcp-txt-cyan" : "";
            havValHTML = `<span class="${aCls}">${_bcpEsc(awayCode)} ${aHav.toFixed(1)}%</span><span class="bcp-sep">/</span><span class="${hCls}">${_bcpEsc(homeCode)} ${hHav.toFixed(1)}%</span>`;
            havTipRows = [
                _popRow(`${awayCode} Def Havoc`, `${aHav.toFixed(1)}% (${Number(at.havoc_ratio || 1).toFixed(2)}x lg avg)`),
                _popRow(`${homeCode} Def Havoc`, `${hHav.toFixed(1)}% (${Number(ht.havoc_ratio || 1).toFixed(2)}x lg avg)`)
            ];
        } else {
            havValHTML = edgeVal(ub.def_havoc_home_edge, 2);
        }
        cells.push({
            k: "DEF HAVOC",
            v: havValHTML,
            tipKey: mkTip("nfl_hav", "DEFENSIVE HAVOC (FRONT + SEC)", "Higher = More Disruptive",
                "Percentage of defensive plays producing a Sack, Tackle for Loss, Interception, Forced Fumble, or Pass Defended (1.00x = NFL baseline).",
                havTipRows)
        });

        // Clean 3-slot sub-strip for TE Edge, Combined Sacks/g, and Special Teams EPA
        if (ub.te_rec_epa_edge !== undefined && Math.abs(Number(ub.te_rec_epa_edge || 0)) >= 0.02) {
            const teN = Number(ub.te_rec_epa_edge);
            subCells.push({
                k: "TE EDGE",
                v: edgeVal(teN, 2),
                tipKey: mkTip("nfl_te", "TIGHT END RECEIVING EPA", `${teN > 0 ? homeCode : awayCode} +${Math.abs(teN).toFixed(2)} pts`,
                    "Tight End receiving EPA mismatch — historically one of the strongest underpriced non-QB positional spread signals across 25 NFL seasons.")
            });
        }
        if (apx.comb_def_sacks !== undefined) {
            const skG = Number(apx.comb_def_sacks);
            const skCls = skG >= 5.2 ? "bcp-txt-gold" : (skG <= 4.0 ? "bcp-txt-em" : "");
            subCells.push({
                k: "COMB SACKS/G",
                v: `<span class="${skCls}">${skG.toFixed(1)}/gm</span>`,
                tipKey: mkTip("nfl_sck", "COMBINED DEFENSIVE SACKS/G", `${skG.toFixed(1)} sacks/gm`,
                    "Combined entering defensive sacks per game for both defenses (high >= 5.2/gm suppresses totals & fuels grind Unders; low <= 4.2/gm favors clean-pocket Overs).")
            });
        }
        if (ub.st_home_edge !== undefined && Math.abs(Number(ub.st_home_edge || 0)) >= 0.02) {
            const stN = Number(ub.st_home_edge);
            subCells.push({
                k: "ST EPA EDGE",
                v: edgeVal(stN, 2),
                tipKey: mkTip("nfl_st", "SPECIAL TEAMS NET EPA", `${stN > 0 ? homeCode : awayCode} +${Math.abs(stN).toFixed(2)} pts`,
                    "Recency-decayed net Special Teams EPA (field goals, extra points, punting field position, and kickoff/punt return vs coverage).")
            });
        }
    } else if (g.league === "NCAA") {
        const nb = vm.ncaa_breakdown || {};
        if (nb.trench_st_home_pts !== undefined) {
            cells.push({
                k: "OL/DL TRENCH + ST",
                v: edgeVal(nb.trench_st_home_pts, 2),
                tipKey: mkTip("ncaa_tr", "NCAA TRENCH & SPECIAL TEAMS", "Line & Field Position", "Combined O-Line/D-Line stuff & line-yards trench advantage plus Special Teams EPA.")
            });
        }
        if (nb.l4_form_home_pts !== undefined) {
            cells.push({
                k: "L4 UNIT FORM",
                v: edgeVal(nb.l4_form_home_pts, 2),
                tipKey: mkTip("ncaa_l4", "LAST-4 OPPONENT-ADJ FORM", "Recent Trajectory", "Opponent-adjusted performance over the last 4 games relative to full-season Ridge baseline.")
            });
        }
        if (at.adj_off_ppg !== undefined && ht.adj_off_ppg !== undefined) {
            cells.push({
                k: "ADJ OFF / DEF PPG",
                v: `${awayCode} ${Number(at.adj_off_ppg).toFixed(1)}/${Number(at.adj_def_ppg).toFixed(1)} · ${homeCode} ${Number(ht.adj_off_ppg).toFixed(1)}/${Number(ht.adj_def_ppg).toFixed(1)}`,
                full: true,
                tipKey: mkTip("ncaa_ppg", "OPPONENT-ADJUSTED SCORING", "Off PPG / Def Allowed", "15-pass Ridge SOS adjusted points scored vs. allowed per game.", [
                    _popRow(awayCode, `Off ${Number(at.adj_off_ppg).toFixed(1)} · Def ${Number(at.adj_def_ppg).toFixed(1)}`),
                    _popRow(homeCode, `Off ${Number(ht.adj_off_ppg).toFixed(1)} · Def ${Number(ht.adj_def_ppg).toFixed(1)}`)
                ])
            });
        }
    }

    if (!cells.length && !subCells.length) return "";
    const subStripHTML = subCells.length ? `
        <div class="bcp-unit-substrip">
            ${subCells.map(c => `
                <div class="bcp-unit-subcell has-tip" data-tip-key="${c.tipKey}" data-tip-tap="1">
                    <span class="bcp-unit-k">${_bcpEsc(c.k)}</span>
                    <span class="bcp-unit-v">${c.v}</span>
                </div>
            `).join("")}
        </div>
    ` : "";

    return `
        <div class="bcp-unit-box">
            <div class="bcp-unit-hdr">
                <span>FORENSIC UNIT MATCHUPS (SEASON EDGE)</span>
                <span class="bcp-unit-hint">HOVER ⓘ</span>
            </div>
            <div class="bcp-unit-grid">
                ${cells.map(c => `
                    <div class="bcp-unit-cell${c.full ? " is-full" : ""}${c.tipKey ? " has-tip" : ""}"${c.tipKey ? ` data-tip-key="${c.tipKey}" data-tip-tap="1"` : ""}>
                        <span class="bcp-unit-k">${_bcpEsc(c.k)}</span>
                        <span class="bcp-unit-v">${c.v}</span>
                    </div>
                `).join("")}
            </div>
            ${subStripHTML}
        </div>
    `;
}

function _bcpBuildTeamColHTML(code, tel, ubQbName, isHoops) {
    const t = tel || {};
    const lines = [];
    let hasFrozenData = false;

    if (!isHoops) {
        const qbName = (t.qb_starter && t.qb_starter !== "Unknown") ? t.qb_starter : (ubQbName || "");
        const kName = t.kicker_starter || "";
        const fl = (t.forensic_lineup && typeof t.forensic_lineup === "object") ? t.forensic_lineup : null;
        hasFrozenData = Boolean(
            fl && (
                (Array.isArray(fl.off) && fl.off.length) ||
                (Array.isArray(fl.ol) && fl.ol.length) ||
                (Array.isArray(fl.def) && fl.def.length)
            )
        );

        // 1. TEAM UNIT SNAPSHOT (Top Header Strip — Offense vs. Defense clearly split & polarity-colored)
        const offSnapBits = [];
        const defSnapBits = [];
        const snapTipRows = [];
        if (t.o_sr !== undefined && t.o_sr !== null) {
            const oSrPct = Number(t.o_sr) * 100;
            const oCls = oSrPct > 0.05 ? "bcp-txt-em" : (oSrPct < -0.05 ? "bcp-txt-red" : "");
            offSnapBits.push(`SR <span class="${oCls}"><strong>${_bcpEsc(fmtSigned(oSrPct, 1))}%</strong></span>`);
            snapTipRows.push(_popRow("OFF SR (vs Lg Avg)", `${fmtSigned(oSrPct, 1)}% (+ is better)`, oSrPct > 0.05 ? "var(--emerald)" : (oSrPct < -0.05 ? "var(--red)" : "")));
        }
        if (t.qb_sack_rate !== undefined && t.qb_sack_rate !== null) {
            const skPct = Number(t.qb_sack_rate) * 100;
            const skCls = skPct <= 5.5 ? "bcp-txt-em" : (skPct >= 8.0 ? "bcp-txt-red" : "");
            offSnapBits.push(`QB Sack% <span class="${skCls}"><strong>${_bcpEsc(skPct.toFixed(1))}%</strong></span>`);
            snapTipRows.push(_popRow("OFF QB Sack% Taken", `${skPct.toFixed(1)}% of dropbacks (lower is better)`, skPct <= 5.5 ? "var(--emerald)" : (skPct >= 8.0 ? "var(--red)" : "")));
        }
        if (t.d_sr !== undefined && t.d_sr !== null) {
            const dSrPct = Number(t.d_sr) * 100;
            // Defense SR Allowed: negative is GOOD (holding opponents below league average)
            const dCls = dSrPct < -0.05 ? "bcp-txt-em" : (dSrPct > 0.05 ? "bcp-txt-red" : "");
            defSnapBits.push(`SR <span class="${dCls}"><strong>${_bcpEsc(fmtSigned(dSrPct, 1))}%</strong></span>`);
            snapTipRows.push(_popRow("DEF SR Allowed", `${fmtSigned(dSrPct, 1)}% (- is better)`, dSrPct < -0.05 ? "var(--emerald)" : (dSrPct > 0.05 ? "var(--red)" : "")));
        }
        if (t.def_havoc_rate !== undefined && Number(t.def_havoc_rate) > 0) {
            const hvPct = Number(t.def_havoc_rate) * 100;
            const hvRat = Number(t.havoc_ratio || 1);
            const hvCls = hvRat >= 1.05 ? "bcp-txt-em" : (hvRat <= 0.90 ? "bcp-txt-red" : "");
            defSnapBits.push(`Havoc <span class="${hvCls}"><strong>${_bcpEsc(hvPct.toFixed(1))}%</strong> (${_bcpEsc(hvRat.toFixed(2))}x)</span>`);
            snapTipRows.push(_popRow("DEF Havoc Rate", `${hvPct.toFixed(1)}% (${hvRat.toFixed(2)}x lg avg; higher is better)`, hvRat >= 1.05 ? "var(--emerald)" : (hvRat <= 0.90 ? "var(--red)" : "")));
        }
        if (offSnapBits.length || defSnapBits.length) {
            const snapTipKey = registerTipHTML(
                `bcp_snap_${String(code).replace(/[^A-Za-z0-9]/g, "")}_${Math.round((Number(t.o_sr || 0) + Number(t.d_sr || 0) + Number(t.qb_sack_rate || 0)) * 10000)}`,
                `<div class="dp-pop-head"><span>${_bcpEsc(code)} UNIT EFFICIENCY SNAPSHOT</span><span style="color:var(--cyan);">GREEN = GOOD</span></div>` +
                `<div class="dp-pop-why">Team-wide efficiency &amp; disruption rates priced into DixPix's core. <strong>OFF SR (+)</strong> and <strong>DEF SR (-)</strong> use opposite signs because lower defensive success allowed is stronger — colors always flag good (green) vs. weak (red).</div>` +
                `<div class="dp-pop-rows">${snapTipRows.join("")}</div>`
            );
            const snapRows = [];
            if (offSnapBits.length) {
                snapRows.push(`<div class="bcp-snap-row"><span class="bcp-snap-lbl">OFF</span><span class="bcp-snap-vals">${offSnapBits.join(" · ")}</span></div>`);
            }
            if (defSnapBits.length) {
                snapRows.push(`<div class="bcp-snap-row"><span class="bcp-snap-lbl">DEF</span><span class="bcp-snap-vals">${defSnapBits.join(" · ")}</span></div>`);
            }
            lines.push(`<div class="bcp-unit-mini has-tip" data-tip-key="${snapTipKey}" data-tip-tap="1">${snapRows.join("")}</div>`);
        }

        // Team-wide coaching alert stays up top
        if (t.hc_changed) {
            lines.push(`<div class="bcp-flags-row"><span class="bcp-tag-red">HC CHANGED</span></div>`);
        }

        // 2. OFFENSE (QB1 + Skill Starters unified)
        const qbLow = String(qbName || "").toLowerCase();
        const offSkills = (fl && Array.isArray(fl.off))
            ? fl.off.filter(x => x && x.name && !String(x.pos || "").toUpperCase().startsWith("QB") && String(x.name).toLowerCase() !== qbLow)
            : [];
        if (qbName || offSkills.length) {
            lines.push(`<div class="bcp-subhead bcp-txt-em">OFFENSE (QB · RB · WR · TE)</div>`);
            if (qbName) {
                const rk = t.qb_rank ? ` #${t.qb_rank}${t.qb_pool_size ? "/" + t.qb_pool_size : ""}` : "";
                const sc = (t.qb_100 !== undefined && t.qb_100 !== null) ? ` (${Number(t.qb_100).toFixed(0)})` : "";
                const tags = [];
                if (t.is_third_string_qb) tags.push(`<span class="bcp-tag-red">3RD-QB</span>`);
                if (Number(t.qb_replacement_delta || 0) <= -0.5) {
                    tags.push(`<span class="bcp-tag-red">${fmtSigned(t.qb_replacement_delta, 1)}</span>`);
                }
                lines.push(`
                    <div class="bcp-slot-row">
                        <span class="bcp-pos">QB1</span>
                        <span class="bcp-val"><strong>${_bcpEsc(qbName)}</strong><span class="bcp-meta">${_bcpEsc(rk + sc)}</span> ${tags.join(" ")}</span>
                    </div>
                `);
            }
            offSkills.slice(0, 6).forEach(r => {
                lines.push(`<div class="bcp-slot-row"><span class="bcp-pos">${_bcpEsc(r.pos)}</span><span class="bcp-val">${_bcpEsc(r.name)}${r.meta ? ` <span class="bcp-meta">${_bcpEsc(r.meta)}</span>` : ""}</span></div>`);
            });
        }

        // 3. O-LINE TRENCH (with OL/PASS-PRO OUT badge pinned directly to the unit header)
        const olList = (fl && Array.isArray(fl.ol)) ? fl.ol : [];
        if (olList.length || t.lt_or_rb_pass_pro_out) {
            const olFlag = t.lt_or_rb_pass_pro_out ? `<span class="bcp-tag-gold">OL/PASS-PRO OUT</span>` : "";
            lines.push(`<div class="bcp-grp-lbl bcp-ol-hdr"><span>O-LINE TRENCH</span>${olFlag}</div>`);
            if (olList.length) {
                lines.push(`<div class="bcp-ol-line">${olList.slice(0, 5).map(r => `<span><b>${_bcpEsc(r.pos)}</b> ${_bcpEsc(r.name)}${r.meta && /NEXT UP/i.test(r.meta) ? ` <span class="bcp-stat-pill">NEXT UP</span>` : ""}</span>`).join(" · ")}</div>`);
            }
        }

        // 4. DEFENSE (DL · LB · CB · S)
        if (fl && Array.isArray(fl.def) && fl.def.length) {
            lines.push(`<div class="bcp-subhead bcp-txt-cyan">DEFENSE (DL · LB · CB · S)</div>`);
            fl.def.slice(0, 8).forEach(r => {
                lines.push(`<div class="bcp-slot-row"><span class="bcp-pos">${_bcpEsc(r.pos)}</span><span class="bcp-val">${_bcpEsc(r.name)}${r.meta ? ` <span class="bcp-meta">${_bcpEsc(r.meta)}</span>` : ""}</span></div>`);
            });
        }

        // 5. SPECIAL TEAMS (K1 + Kicker Wire + optional ST depth)
        const kLow = String(kName || "").toLowerCase();
        const extraSt = (fl && Array.isArray(fl.st))
            ? fl.st.filter(x => x && x.name && String(x.name).toLowerCase() !== kLow)
            : [];
        if (kName || t.backup_kicker_alert || t.kicker_note || extraSt.length) {
            lines.push(`<div class="bcp-subhead bcp-txt-gold">SPECIAL TEAMS</div>`);
            if (kName) {
                const kp3 = (t.kicker_p3 !== undefined && t.kicker_p3 !== null) ? ` (P3 ${Number(t.kicker_p3).toFixed(1)})` : "";
                const kTag = t.backup_kicker_alert ? ` <span class="bcp-tag-red">BACKUP K</span>` : "";
                lines.push(`
                    <div class="bcp-slot-row">
                        <span class="bcp-pos">K1</span>
                        <span class="bcp-val"><strong>${_bcpEsc(kName)}</strong><span class="bcp-meta">${_bcpEsc(kp3)}</span>${kTag}</span>
                    </div>
                `);
                if (t.kicker_note) {
                    lines.push(`<div class="bcp-note bcp-note-red"><strong>K WIRE:</strong> ${_bcpEsc(t.kicker_note)}</div>`);
                }
            } else if (t.backup_kicker_alert || t.kicker_note) {
                lines.push(`
                    <div class="bcp-slot-row">
                        <span class="bcp-pos">K1</span>
                        <span class="bcp-val bcp-txt-red">${_bcpEsc(t.kicker_note || "Backup Kicker Active")}</span>
                    </div>
                `);
            }
            extraSt.slice(0, 3).forEach(r => {
                lines.push(`<div class="bcp-slot-row"><span class="bcp-pos">${_bcpEsc(r.pos)}</span><span class="bcp-val">${_bcpEsc(r.name)}${r.meta ? ` <span class="bcp-meta">${_bcpEsc(r.meta)}</span>` : ""}</span></div>`);
            });
        }
    } else {
        if (t.star_injury_note) {
            const sd = Number(t.star_injury_delta || 0);
            lines.push(`<div class="bcp-note bcp-note-red"><strong>STAR WIRE:</strong> ${_bcpEsc(t.star_injury_note)}${Math.abs(sd) >= 0.1 ? ` (${fmtSigned(sd, 1)} pts)` : ""}</div>`);
        }
        const flH = (t.forensic_lineup && typeof t.forensic_lineup === "object") ? t.forensic_lineup : null;
        hasFrozenData = Boolean(flH && Array.isArray(flH.starters) && flH.starters.length);
        if (hasFrozenData) {
            lines.push(`<div class="bcp-subhead bcp-txt-em">STARTING 5 (FROZEN RECEIPT)</div>`);
            flH.starters.slice(0, 5).forEach((r, idx) => {
                lines.push(`<div class="bcp-slot-row"><span class="bcp-pos">${_bcpEsc(r.pos || ("S" + (idx + 1)))}</span><span class="bcp-val"><strong>${_bcpEsc(r.name)}</strong>${r.meta ? ` <span class="bcp-meta">${_bcpEsc(r.meta)}</span>` : ""}</span></div>`);
            });
            if (Array.isArray(flH.bench) && flH.bench.length) {
                lines.push(`<div class="bcp-grp-lbl">BENCH ROTATION (6M–10M)</div>`);
                flH.bench.slice(0, 5).forEach(r => {
                    lines.push(`<div class="bcp-slot-row"><span class="bcp-pos">${_bcpEsc(r.pos || "BN")}</span><span class="bcp-val">${_bcpEsc(r.name)}${r.meta ? ` <span class="bcp-meta">${_bcpEsc(r.meta)}</span>` : ""}</span></div>`);
                });
            }
        } else {
            const starters = t.starting_lineup || t.active_lineup || t.starters;
            if (Array.isArray(starters) && starters.length) {
                lines.push(`<div class="bcp-subhead bcp-txt-em">STARTING 5</div>`);
                starters.slice(0, 5).forEach((p, idx) => {
                    const nm = typeof p === "string" ? p : (p.name || p.player || "");
                    if (nm) lines.push(`<div class="bcp-slot-row"><span class="bcp-pos">S${idx + 1}</span><span class="bcp-val"><strong>${_bcpEsc(nm)}</strong></span></div>`);
                });
            }
        }
    }

    // RotoWire Breaking Wire (Balls Deep / DaVinci ONLY — caller enforces Tip paywall)
    const rwList = Array.isArray(t.rotowire_wire) ? t.rotowire_wire.filter(x => x && x.headline) : [];
    if (rwList.length && AppState.activeMode !== "tip") {
        lines.push(`<div class="bcp-subhead bcp-txt-gold">ROTOWIRE BREAKING WIRE</div>`);
        rwList.slice(0, 4).forEach(r => {
            const stTag = String(r.status || "WIRE").toUpperCase();
            const cls = stTag === "OUT" ? "bcp-note-red" : (stTag === "CLEARED" ? "bcp-note-cyan" : "bcp-note-gold");
            lines.push(`<div class="bcp-note ${cls}"><strong>[${_bcpEsc(stTag)}]</strong> ${_bcpEsc(r.headline)}</div>`);
        });
    }

    // Priced-in TXN Notes (array for Football, string or array for Men's CBB)
    const rawTxns = [];
    if (Array.isArray(t.txn_notes)) {
        t.txn_notes.forEach(n => { if (n && !_bcpIsSelfSwap(n)) rawTxns.push(n); });
    }
    if (t.txn_note && typeof t.txn_note === "string" && !_bcpIsSelfSwap(t.txn_note) && !rawTxns.includes(t.txn_note)) {
        rawTxns.push(t.txn_note);
    }
    if (rawTxns.length) {
        lines.push(`<div class="bcp-subhead bcp-txt-cyan">PRICED-IN TXN &amp; SWAPS</div>`);
        rawTxns.slice(0, 6).forEach(n => {
            lines.push(`<div class="bcp-note bcp-note-cyan">${_bcpEsc(n)}</div>`);
        });
    }

    // NCAA Bowl Opt-Outs / Portal Notes + Named Player List
    const optPlayers = Array.isArray(t.portal_optout_players) ? t.portal_optout_players.filter(p => p && p.name) : [];
    if (t.portal_optout_note || optPlayers.length) {
        const optPts = Number(t.portal_optout_pts || 0);
        const ptsTag = Math.abs(optPts) >= 0.1 ? ` (${fmtSigned(optPts, 1)} pts)` : "";
        lines.push(`<div class="bcp-subhead bcp-txt-gold">PORTAL / OPT-OUTS${_bcpEsc(ptsTag)}${optPlayers.length ? ` · ${optPlayers.length}` : ""}</div>`);
        if (optPlayers.length) {
            lines.push(`<div class="bcp-optout-list">${optPlayers.map(op => {
                const stTag = String(op.status || "OPT-OUT/PORTAL").toUpperCase();
                return `<div class="bcp-optout-row"><span class="bcp-pos">${_bcpEsc(op.pos || "")}</span><span class="bcp-name">${_bcpEsc(op.name)}</span><span class="bcp-optout-st">${_bcpEsc(stTag)}</span></div>`;
            }).join("")}</div>`);
        }
        if (t.portal_optout_note) {
            lines.push(`<div class="bcp-note bcp-note-gold">${_bcpEsc(t.portal_optout_note)}</div>`);
        }
    }
    if (Array.isArray(t.portal_watch_notes) && t.portal_watch_notes.length) {
        t.portal_watch_notes.slice(0, 3).forEach(w => {
            lines.push(`<div class="bcp-note bcp-note-gold">WATCH: ${_bcpEsc(w)}</div>`);
        });
    }

    // Categorized Official OUT / IR Injuries Wire (OFF vs DEF vs ST)
    const injs = Array.isArray(t.injuries_summary) ? t.injuries_summary.filter(Boolean) : [];
    if (injs.length) {
        if (!isHoops) {
            const offInjs = injs.filter(x => _bcpClassifyInjuryUnit(x) === "OFF");
            const defInjs = injs.filter(x => _bcpClassifyInjuryUnit(x) === "DEF");
            const stInjs = injs.filter(x => _bcpClassifyInjuryUnit(x) === "ST");
            lines.push(`<div class="bcp-subhead bcp-txt-red">OUT / IR WIRE (${injs.length})</div>`);
            if (offInjs.length) {
                lines.push(`<div class="bcp-grp-lbl">OFFENSE (${offInjs.length})</div>`);
                offInjs.slice(0, 5).forEach(item => lines.push(`<div class="bcp-inj-row">${_bcpEsc(item)}</div>`));
            }
            if (defInjs.length) {
                lines.push(`<div class="bcp-grp-lbl">DEFENSE (${defInjs.length})</div>`);
                defInjs.slice(0, 5).forEach(item => lines.push(`<div class="bcp-inj-row">${_bcpEsc(item)}</div>`));
            }
            if (stInjs.length) {
                lines.push(`<div class="bcp-grp-lbl">SPECIAL TEAMS (${stInjs.length})</div>`);
                stInjs.slice(0, 2).forEach(item => lines.push(`<div class="bcp-inj-row">${_bcpEsc(item)}</div>`));
            }
        } else {
            lines.push(`<div class="bcp-subhead bcp-txt-red">OUT / IR WIRE (${injs.length})</div>`);
            injs.slice(0, 8).forEach(item => lines.push(`<div class="bcp-inj-row">${_bcpEsc(item)}</div>`));
        }
    }

    if (!lines.length) {
        lines.push(`<div class="bcp-empty">Clean wire — no flagged starter losses</div>`);
    }

    const subLbl = t.epa_rank
        ? `EPA #${t.epa_rank}`
        : (t.power_rank ? `#${t.power_rank}` : (t.poll_rank ? `#${t.poll_rank}` : ""));

    return `
        <div class="bcp-team-col" data-team-code="${_bcpEsc(code)}" data-has-frozen="${hasFrozenData ? "1" : "0"}">
            <div class="bcp-team-hdr">
                <span>${_bcpEsc(code)}</span>
                ${subLbl ? `<span class="bcp-team-sub">${_bcpEsc(subLbl)}</span>` : ""}
            </div>
            <div class="bcp-team-body">${lines.join("")}</div>
            <div class="bcp-espn-slot" data-espn-team="${_bcpEsc(code)}"></div>
        </div>
    `;
}

function buildBadgeLockedLineupHTML(g) {
    const matchupTag = g ? `${cleanTeamCode(g.awayTeam || "")} @ ${cleanTeamCode(g.homeTeam || "")}` : "THIS MATCHUP";
    return `
        <div class="bcp-lock-box">
            <div class="bcp-lock-head">LIVE LINEUP &amp; FORENSIC ROSTER RECEIPT [LOCKED]</div>
            <div class="bcp-lock-txt">
                Unlock <strong>Balls Deep</strong> to inspect live <strong>RotoWire</strong> breaking blurbs, the full offense &amp; defense lineup for <strong>${_bcpEsc(matchupTag)}</strong> (QB, RB, WR, TE, OL, DL/EDGE, LB, CB, S &amp; K), unit-vs-unit matchup deltas, priced-in TXN swaps, and the official OUT/IR wire.
            </div>
            <button type="button" class="primary-btn gold bcp-lock-btn" onclick="window.unlockBallsDeepFromPopup(event)">Unlock Balls Deep</button>
        </div>
    `;
}

function buildBadgeLineupSectionHTML(g, isHoops, autoExpand) {
    if (!g) return "";
    // Strict Balls Deep / DaVinci Paywall Lock (mirrors WHY THE PICK receipt lock in Just the Tip)
    if (AppState.activeMode === "tip") {
        return buildBadgeLockedLineupHTML(g);
    }

    const awayCode = cleanTeamCode(g.awayTeam || "AWAY");
    const homeCode = cleanTeamCode(g.homeTeam || "HOME");
    const awayTel = g.awayTel || {};
    const homeTel = g.homeTel || {};
    const ub = (g.v250Model && g.v250Model.unit_breakdown) || {};

    const pillsHTML = _bcpRenderDeltaStripHTML(g, isHoops);

    const unitGridHTML = _bcpBuildForensicUnitGridHTML(g, isHoops);

    const aQb = awayTel.qb_starter || ub.away_active_qb || "";
    const hQb = homeTel.qb_starter || ub.home_active_qb || "";
    const aInjCnt = Array.isArray(awayTel.injuries_summary) ? awayTel.injuries_summary.length : 0;
    const hInjCnt = Array.isArray(homeTel.injuries_summary) ? homeTel.injuries_summary.length : 0;
    const quickBits = [];
    if (!isHoops && aQb && aQb !== "Unknown") quickBits.push(`${awayCode}: ${aQb}${awayTel.is_third_string_qb ? " [3RD-QB]" : ""}`);
    if (!isHoops && hQb && hQb !== "Unknown") quickBits.push(`${homeCode}: ${hQb}${homeTel.is_third_string_qb ? " [3RD-QB]" : ""}`);
    if (aInjCnt || hInjCnt) quickBits.push(`OUT/IR: ${awayCode} ${aInjCnt} / ${homeCode} ${hInjCnt}`);
    const quickSummary = quickBits.length ? quickBits.join(" · ") : `${awayCode} @ ${homeCode} Forensic Lineup & Unit Receipt`;

    const innerHTML = `
        ${pillsHTML}
        ${unitGridHTML}
        <div class="bcp-roster-grid">
            ${_bcpBuildTeamColHTML(awayCode, awayTel, ub.away_active_qb, isHoops)}
            ${_bcpBuildTeamColHTML(homeCode, homeTel, ub.home_active_qb, isHoops)}
        </div>
        <div class="bcp-espn-status">Syncing live ESPN offense, defense &amp; trench lineup...</div>
    `;

    if (autoExpand) {
        return `
            <div class="bcp-roster-wrap" data-expanded="1">
                <div class="bcp-section-hdr">
                    <span>PRICED-IN LIVE LINEUP &amp; FORENSIC ROSTER WIRE</span>
                    <span class="bcp-section-sub">${_bcpEsc(awayCode)} @ ${_bcpEsc(homeCode)}</span>
                </div>
                <div class="bcp-roster-content">${innerHTML}</div>
            </div>
        `;
    }

    return `
        <div class="bcp-roster-wrap is-compact" data-expanded="0">
            <button type="button" class="bcp-toggle-bar" aria-expanded="false" onclick="window.toggleBadgePopupLineup(event)">
                <span class="bcp-toggle-left"><strong>LIVE LINEUP:</strong> ${_bcpEsc(quickSummary)}</span>
                <span class="bcp-toggle-arrow">Expand [+]</span>
            </button>
            <div class="bcp-roster-content" style="display:none;">${innerHTML}</div>
        </div>
    `;
}

async function _bcpFetchJsonSafe(url, timeoutMs = 4500) {
    const ctrl = (typeof AbortController !== "undefined") ? new AbortController() : null;
    const timer = ctrl ? setTimeout(() => ctrl.abort(), timeoutMs) : null;
    try {
        const res = await fetch(url, { cache: "no-store", signal: ctrl ? ctrl.signal : undefined });
        if (!res.ok) return null;
        return await res.json();
    } catch (_) {
        return null;
    } finally {
        if (timer) clearTimeout(timer);
    }
}

function _bcpFormatBoxStat(catName, labels, stats) {
    if (!Array.isArray(stats) || !stats.length) return "";
    const L = Array.isArray(labels) ? labels.map(x => String(x || "").toUpperCase()) : [];
    const getBy = (keys) => {
        for (const k of keys) {
            const idx = L.indexOf(k);
            if (idx >= 0 && stats[idx] !== undefined && stats[idx] !== "") return String(stats[idx]);
        }
        return "";
    };
    if (catName === "passing") {
        const cmp = getBy(["C/ATT", "CP/AT"]);
        const yds = getBy(["YDS"]);
        const td = getBy(["TD"]);
        const bits = [cmp, yds ? `${yds}y` : "", td && td !== "0" ? `${td}TD` : ""].filter(Boolean);
        return bits.join(" ");
    }
    if (catName === "rushing") {
        const car = getBy(["CAR"]);
        const yds = getBy(["YDS"]);
        const td = getBy(["TD"]);
        const bits = [car ? `${car}c` : "", yds ? `${yds}y` : "", td && td !== "0" ? `${td}TD` : ""].filter(Boolean);
        return bits.join(" ");
    }
    if (catName === "receiving") {
        const rec = getBy(["REC"]);
        const yds = getBy(["YDS"]);
        const td = getBy(["TD"]);
        const bits = [rec ? `${rec}r` : "", yds ? `${yds}y` : "", td && td !== "0" ? `${td}TD` : ""].filter(Boolean);
        return bits.join(" ");
    }
    if (catName === "defensive") {
        const tot = getBy(["TOT", "TKL"]);
        const sck = getBy(["SACKS", "SCK"]);
        const tfl = getBy(["TFL"]);
        const pd = getBy(["PD"]);
        const bits = [];
        if (tot && tot !== "0") bits.push(`${tot}tkl`);
        if (sck && sck !== "0" && sck !== "0.0") bits.push(`${sck}sck`);
        if (tfl && tfl !== "0" && tfl !== "0.0") bits.push(`${tfl}TFL`);
        if (pd && pd !== "0") bits.push(`${pd}PD`);
        return bits.join(" ");
    }
    if (catName === "interceptions") {
        const ints = getBy(["INT"]);
        return ints && ints !== "0" ? `${ints}INT` : "INT";
    }
    if (catName === "kicking") {
        const fg = getBy(["FG"]);
        return fg ? `FG ${fg}` : "";
    }
    return "";
}

function _bcpParseFootballBoxscoreUnits(summaryData) {
    const byAbbr = {};
    const playersArr = (summaryData && summaryData.boxscore && Array.isArray(summaryData.boxscore.players))
        ? summaryData.boxscore.players : [];

    playersArr.forEach(teamBlock => {
        const abbr = cleanTeamCode((teamBlock.team && teamBlock.team.abbreviation) || "");
        if (!abbr) return;
        const off = [];
        const def = [];
        const st = [];
        const seenOff = new Set();
        const seenDef = new Set();
        const seenSt = new Set();

        const stats = Array.isArray(teamBlock.statistics) ? teamBlock.statistics : [];
        const pullCat = (catName, fallbackPos, limit, targetArr, seenSet) => {
            const blk = stats.find(s => String(s.name || "").toLowerCase() === catName);
            if (!blk || !Array.isArray(blk.athletes)) return;
            const labels = blk.labels || blk.keys || [];
            let added = 0;
            blk.athletes.forEach(row => {
                if (added >= limit) return;
                const ath = row.athlete || {};
                const nm = ath.shortName || ath.displayName || "";
                if (!nm) return;
                const key = nm.toLowerCase();
                if (seenSet.has(key)) return;
                const posAbbr = (ath.position && ath.position.abbreviation) || fallbackPos;
                const statStr = _bcpFormatBoxStat(catName, labels, row.stats);
                seenSet.add(key);
                targetArr.push({ pos: posAbbr, name: nm, stat: statStr });
                added++;
            });
        };

        pullCat("passing", "QB", 1, off, seenOff);
        pullCat("rushing", "RB", 2, off, seenOff);
        pullCat("receiving", "WR", 4, off, seenOff);

        pullCat("interceptions", "DB", 2, def, seenDef);
        pullCat("defensive", "DEF", 6, def, seenDef);

        pullCat("kicking", "K", 1, st, seenSt);
        pullCat("punting", "P", 1, st, seenSt);

        if (off.length || def.length || st.length) {
            byAbbr[abbr] = { off, ol: [], def, st };
        }
    });
    return byAbbr;
}

function _bcpParseHoopsStarters(summaryData) {
    const byAbbr = {};
    const playersArr = (summaryData && summaryData.boxscore && Array.isArray(summaryData.boxscore.players))
        ? summaryData.boxscore.players : [];
    playersArr.forEach(teamBlock => {
        const abbr = (typeof canonHoopsCode === "function")
            ? canonHoopsCode((teamBlock.team && teamBlock.team.abbreviation) || "")
            : String((teamBlock.team && teamBlock.team.abbreviation) || "").toUpperCase();
        if (!abbr) return;
        const st0 = (teamBlock.statistics && teamBlock.statistics[0]) || {};
        const labels = (st0.labels || st0.keys || []).map(x => String(x || "").toUpperCase());
        const minIdx = labels.indexOf("MIN");
        const ptsIdx = labels.indexOf("PTS");
        const rebIdx = labels.indexOf("REB");
        const astIdx = labels.indexOf("AST");
        const aths = Array.isArray(st0.athletes) ? st0.athletes : [];
        const mapRow = (r, posOverride) => {
            const a = r.athlete || {};
            const stArr = Array.isArray(r.stats) ? r.stats : [];
            const bits = [];
            if (ptsIdx >= 0 && stArr[ptsIdx] !== undefined) bits.push(`${stArr[ptsIdx]}p`);
            if (rebIdx >= 0 && stArr[rebIdx] !== undefined) bits.push(`${stArr[rebIdx]}r`);
            if (astIdx >= 0 && stArr[astIdx] !== undefined) bits.push(`${stArr[astIdx]}a`);
            if (minIdx >= 0 && stArr[minIdx] !== undefined && stArr[minIdx] !== "--") bits.push(`${stArr[minIdx]}m`);
            return {
                pos: posOverride || (a.position && a.position.abbreviation) || "G/F",
                name: a.shortName || a.displayName || "",
                stat: bits.join("/")
            };
        };
        const starters = aths.filter(r => r.starter).slice(0, 5).map(r => mapRow(r, "")).filter(x => x.name);
        const bench = aths
            .filter(r => !r.starter && !r.didNotPlay)
            .sort((a, b) => {
                const ma = (minIdx >= 0 && Array.isArray(a.stats)) ? (parseFloat(a.stats[minIdx]) || 0) : 0;
                const mb = (minIdx >= 0 && Array.isArray(b.stats)) ? (parseFloat(b.stats[minIdx]) || 0) : 0;
                return mb - ma;
            })
            .slice(0, 5)
            .map((r, idx) => mapRow(r, `${idx + 6}M`))
            .filter(x => x.name);
        const combined = starters.concat(bench);
        if (combined.length) byAbbr[abbr] = { off: combined, ol: [], def: [], st: [] };
    });
    return byAbbr;
}

async function _bcpFetchFootballDepthChartUnits(sp, teamId, injuredNameSet) {
    if (!teamId) return null;
    const dc = await _bcpFetchJsonSafe(`https://site.api.espn.com/apis/site/v2/sports/${sp.sport}/${sp.league}/teams/${teamId}/depthcharts`);
    if (!dc || !Array.isArray(dc.depthchart) || !dc.depthchart.length) return null;

    const pickActive = (slot) => {
        const aths = (slot && Array.isArray(slot.athletes)) ? slot.athletes : [];
        for (let i = 0; i < aths.length; i++) {
            const a = aths[i];
            if (!a) continue;
            const full = a.displayName || a.shortName || "";
            const shortNm = a.shortName || a.displayName || "";
            if (!shortNm) continue;
            if (_bcpIsNameInInjurySet(full, injuredNameSet) || _bcpIsNameInInjurySet(shortNm, injuredNameSet)) {
                continue;
            }
            return { name: shortNm, promoted: i > 0 };
        }
        const first = aths[0];
        return first ? { name: first.shortName || first.displayName || "", promoted: false } : null;
    };

    const pullSlots = (chartObj, slotKeys, maxCount) => {
        if (!chartObj || !chartObj.positions) return [];
        const posMap = chartObj.positions;
        const avail = Object.keys(posMap);
        const ordered = [];
        slotKeys.forEach(want => {
            avail.forEach(k => {
                if (k.toLowerCase() === want && !ordered.includes(k)) ordered.push(k);
            });
        });
        const out = [];
        const seen = new Set();
        ordered.forEach(k => {
            if (out.length >= maxCount) return;
            const slot = posMap[k];
            const picked = pickActive(slot);
            if (!picked || !picked.name) return;
            const norm = picked.name.toLowerCase();
            if (seen.has(norm)) return;
            seen.add(norm);
            const posLbl = (slot.position && slot.position.abbreviation) || k.toUpperCase();
            out.push({ pos: posLbl, name: picked.name, stat: picked.promoted ? "NEXT UP" : "" });
        });
        return out;
    };

    const offChart = dc.depthchart.find(d => /offense/i.test(String(d.name || ""))) || dc.depthchart[0];
    const defChart = dc.depthchart.find(d => /defense|4-3|3-4|base/i.test(String(d.name || "")) && d !== offChart) || dc.depthchart[1] || null;
    const stChart = dc.depthchart.find(d => /special/i.test(String(d.name || ""))) || dc.depthchart[2] || null;

    const off = pullSlots(offChart, ["qb", "rb", "rb1", "wr", "wr1", "wr2", "wr3", "lwr", "rwr", "swr", "te", "te1"], 6);
    const ol = pullSlots(offChart, ["lt", "lg", "c", "rg", "rt"], 5);
    const def = pullSlots(defChart, ["lde", "rde", "de", "edge", "ldt", "rdt", "dt", "nt", "mlb", "wlb", "slb", "lilb", "rilb", "lolb", "rolb", "lb", "lcb", "rcb", "cb", "nb", "fs", "ss", "s"], 8);
    const st = pullSlots(stChart, ["pk", "k", "p", "kr", "pr"], 3);

    if (!off.length && !ol.length && !def.length && !st.length) return null;
    return { off, ol, def, st };
}

function _bcpMergeUnitBlocks(boxUnit, dcUnit) {
    if (!boxUnit && !dcUnit) return null;
    if (!boxUnit) return dcUnit;
    if (!dcUnit) return boxUnit;

    const mergeList = (primary, secondary, limit) => {
        const out = [];
        const seen = new Set();
        const add = (arr) => {
            (arr || []).forEach(r => {
                if (!r || !r.name || out.length >= limit) return;
                const k = r.name.toLowerCase();
                if (seen.has(k)) return;
                seen.add(k);
                out.push(r);
            });
        };
        add(primary);
        add(secondary);
        return out;
    };

    return {
        off: mergeList(boxUnit.off, dcUnit.off, 7),
        ol: mergeList(boxUnit.ol, dcUnit.ol, 5),
        def: mergeList(boxUnit.def, dcUnit.def, 8),
        st: mergeList(boxUnit.st, dcUnit.st, 2)
    };
}

async function hydrateBadgePopupEspnLineup(g, isHoops, renderSeq) {
    if (AppState.activeMode === "tip") return;
    const pop = document.getElementById("dp-badge-click-popup");
    if (!pop || !g || renderSeq !== _badgePopupRenderSeq) return;

    const league = isHoops ? "NCAAB" : (g.league || "NFL");
    const sp = _espnSportPathsForLeague(league);
    const awayCode = isHoops ? canonHoopsCode(g.awayTeam) : cleanTeamCode(g.awayTeam);
    const homeCode = isHoops ? canonHoopsCode(g.homeTeam) : cleanTeamCode(g.homeTeam);
    const cacheKey = `${league}_${awayCode}_${homeCode}_v2`;

    const renderRow = (r) => `
        <div class="bcp-espn-row">
            <span class="bcp-pos">${_bcpEsc(r.pos)}</span>
            <span class="bcp-val">${_bcpEsc(r.name)}${r.stat ? ` <span class="bcp-stat-pill">${_bcpEsc(r.stat)}</span>` : ""}</span>
        </div>
    `;

    const applyPayload = (payload) => {
        if (renderSeq !== _badgePopupRenderSeq || AppState.activeMode === "tip") return;
        const curPop = document.getElementById("dp-badge-click-popup");
        if (!curPop || !curPop.classList.contains("open")) return;
        const statusEl = curPop.querySelector(".bcp-espn-status");
        const slots = curPop.querySelectorAll(".bcp-espn-slot");
        if (!payload || !payload.byAbbr || Object.keys(payload.byAbbr).length === 0) {
            if (statusEl) statusEl.textContent = "Priced-in unit matchups & injury wire synced from DixPix data feed.";
            return;
        }
        slots.forEach(slotEl => {
            const rawAttr = slotEl.getAttribute("data-espn-team") || "";
            const code = isHoops ? canonHoopsCode(rawAttr) : cleanTeamCode(rawAttr);
            const blk = payload.byAbbr[code];
            if (!blk) return;
            const colEl = slotEl.closest(".bcp-team-col");
            const hasFrozenServerLineup = Boolean(
                colEl && (
                    colEl.getAttribute("data-has-frozen") === "1" ||
                    (colEl.getAttribute("data-has-frozen") === null && colEl.querySelector(".bcp-team-body .bcp-subhead.bcp-txt-em"))
                )
            );
            const hasLiveStats = Boolean(
                (blk.off && blk.off.some(r => r && r.stat && r.stat !== "NEXT UP")) ||
                (blk.def && blk.def.some(r => r && r.stat && r.stat !== "NEXT UP"))
            );
            // If frozen server forensic_lineup is already rendered pre-game (no live boxscore stats yet), keep it clean & non-duplicated
            if (hasFrozenServerLineup && !hasLiveStats) return;
            const chunks = [];
            if (isHoops) {
                if (blk.off && blk.off.length) {
                    chunks.push(`<div class="bcp-subhead bcp-txt-gold">${_bcpEsc(hasLiveStats ? "ESPN LIVE BOXSCORE" : payload.label)}</div>`);
                    chunks.push(blk.off.map(renderRow).join(""));
                }
            } else {
                const offShow = hasFrozenServerLineup ? (blk.off || []).filter(r => r && r.stat && r.stat !== "NEXT UP") : (blk.off || []);
                const defShow = hasFrozenServerLineup ? (blk.def || []).filter(r => r && r.stat && r.stat !== "NEXT UP") : (blk.def || []);
                if (offShow.length) {
                    chunks.push(`<div class="bcp-subhead bcp-txt-gold">${hasFrozenServerLineup ? "LIVE OFFENSE BOXSCORE" : "OFFENSE (QB · RB · WR · TE)"}</div>`);
                    chunks.push(offShow.map(renderRow).join(""));
                }
                if (!hasFrozenServerLineup && blk.ol && blk.ol.length) {
                    chunks.push(`<div class="bcp-grp-lbl">O-LINE TRENCH</div>`);
                    chunks.push(`<div class="bcp-ol-line">${blk.ol.map(r => `<span><b>${_bcpEsc(r.pos)}</b> ${_bcpEsc(r.name)}</span>`).join(" · ")}</div>`);
                }
                if (defShow.length) {
                    chunks.push(`<div class="bcp-subhead bcp-txt-cyan">${hasFrozenServerLineup ? "LIVE DEFENSE BOXSCORE" : "DEFENSE (DL · LB · CB · S)"}</div>`);
                    chunks.push(defShow.map(renderRow).join(""));
                }
                if (!hasFrozenServerLineup && blk.st && blk.st.length) {
                    chunks.push(`<div class="bcp-grp-lbl">SPECIAL TEAMS</div>`);
                    chunks.push(`<div class="bcp-ol-line">${blk.st.map(r => `<span><b>${_bcpEsc(r.pos)}</b> ${_bcpEsc(r.name)}${r.stat ? ` (${_bcpEsc(r.stat)})` : ""}</span>`).join(" · ")}</div>`);
                }
            }
            if (chunks.length) slotEl.innerHTML = chunks.join("");
        });
        if (statusEl) statusEl.textContent = `Live ESPN ${payload.label.toLowerCase()} synced (${league}).`;
        if (_activeBadgeClickEl) positionBadgeClickPopup(_activeBadgeClickEl, curPop);
    };

    const cached = BADGE_ESPN_LINEUP_CACHE.get(cacheKey);
    if (cached && (Date.now() - cached.ts) < BADGE_LINEUP_TTL_MS) {
        applyPayload(cached.data);
        return;
    }

    // 1. Check existing in-memory ESPN score cache + resolve ESPN teamIds for depth charts
    let eventId = "";
    let state = "pre";
    let awayTeamId = "";
    let homeTeamId = "";
    const existingMatch = isHoops
        ? getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName, g.slateDate)
        : getEspnScoreMatch(league, g.matchup, g.awayFullName, g.homeFullName);
    if (existingMatch && existingMatch.eventId) {
        eventId = String(existingMatch.eventId);
        state = String(existingMatch.state || "pre");
    }

    const sbKey = isHoops ? "NCAAB" : (league === "NCAA" ? "NCAA" : "NFL");
    const sbQuery = isHoops ? "?groups=50&limit=400" : (league === "NCAA" ? "?groups=80&limit=200" : "");
    if (!eventId || !isHoops) {
        let sbRec = BADGE_ESPN_SB_CACHE[sbKey];
        if (!sbRec || (Date.now() - sbRec.ts) > BADGE_LINEUP_TTL_MS) {
            const sbJson = await _bcpFetchJsonSafe(`https://site.api.espn.com/apis/site/v2/sports/${sp.sport}/${sp.league}/scoreboard${sbQuery}`);
            if (sbJson && Array.isArray(sbJson.events)) {
                sbRec = { ts: Date.now(), events: sbJson.events };
                BADGE_ESPN_SB_CACHE[sbKey] = sbRec;
            }
        }
        if (sbRec && Array.isArray(sbRec.events)) {
            for (const ev of sbRec.events) {
                const comp = (ev.competitions && ev.competitions[0]) || {};
                const comps = comp.competitors || [];
                const hObj = comps.find(c => c.homeAway === "home");
                const aObj = comps.find(c => c.homeAway === "away");
                if (!hObj || !aObj) continue;
                const eA = isHoops ? canonHoopsCode((aObj.team && aObj.team.abbreviation) || "") : cleanTeamCode((aObj.team && aObj.team.abbreviation) || "");
                const eH = isHoops ? canonHoopsCode((hObj.team && hObj.team.abbreviation) || "") : cleanTeamCode((hObj.team && hObj.team.abbreviation) || "");
                if ((eA === awayCode && eH === homeCode) || (eA === homeCode && eH === awayCode)) {
                    eventId = String(ev.id || eventId);
                    state = String((comp.status && comp.status.type && comp.status.type.state) || state);
                    if (eA === awayCode) {
                        awayTeamId = String((aObj.team && aObj.team.id) || "");
                        homeTeamId = String((hObj.team && hObj.team.id) || "");
                    } else {
                        awayTeamId = String((hObj.team && hObj.team.id) || "");
                        homeTeamId = String((aObj.team && aObj.team.id) || "");
                    }
                    break;
                }
            }
        }
    }

    const awayInjSet = _bcpExtractInjuredNameSet(g.awayTel);
    const homeInjSet = _bcpExtractInjuredNameSet(g.homeTel);

    // Fetch ESPN Summary boxscore + Offense/Defense/OL/ST Depth Charts concurrently
    const tasks = [
        eventId
            ? _fetchEspnJsonFallback([
                `https://site.api.espn.com/apis/site/v2/sports/${sp.sport}/${sp.league}/summary?event=${eventId}`,
                `https://site.web.api.espn.com/apis/site/v2/sports/${sp.sport}/${sp.league}/summary?event=${eventId}`
            ])
            : Promise.resolve(null),
        (!isHoops && awayTeamId) ? _bcpFetchFootballDepthChartUnits(sp, awayTeamId, awayInjSet) : Promise.resolve(null),
        (!isHoops && homeTeamId) ? _bcpFetchFootballDepthChartUnits(sp, homeTeamId, homeInjSet) : Promise.resolve(null)
    ];

    const [sumData, aDc, hDc] = await Promise.all(tasks);
    let byAbbr = {};
    let label = isHoops ? "ESPN 10-MAN ROTATION" : "ESPN FULL LINEUP (OFF + DEF + OL)";

    if (isHoops) {
        if (sumData) byAbbr = _bcpParseHoopsStarters(sumData);
    } else {
        const boxMap = sumData ? _bcpParseFootballBoxscoreUnits(sumData) : {};
        const mergedA = _bcpMergeUnitBlocks(boxMap[awayCode] || null, aDc);
        const mergedH = _bcpMergeUnitBlocks(boxMap[homeCode] || null, hDc);
        if (mergedA) byAbbr[awayCode] = mergedA;
        if (mergedH) byAbbr[homeCode] = mergedH;
        const hasBox = Boolean(boxMap[awayCode] || boxMap[homeCode]);
        const hasDc = Boolean(aDc || hDc);
        label = hasBox && hasDc
            ? (state === "in" ? "ESPN LIVE ACTIVES + DEPTH CHART" : "ESPN BOXSCORE + DEPTH CHART")
            : (hasBox ? (state === "in" ? "ESPN LIVE ACTIVES" : "ESPN BOXSCORE ACTIVES") : "ESPN DEPTH CHART STARTERS");
    }

    const finalPayload = Object.keys(byAbbr).length ? { label, byAbbr } : null;
    BADGE_ESPN_LINEUP_CACHE.set(cacheKey, { ts: Date.now(), data: finalPayload });
    applyPayload(finalPayload);
}

function renderForensicLineupReceiptCardHTML(gLike, isHoops, opts = {}) {
    if (!gLike) return "";
    const awayCode = cleanTeamCode(gLike.awayTeam || "AWAY");
    const homeCode = cleanTeamCode(gLike.homeTeam || "HOME");
    const locked = (AppState.activeMode === "tip");
    const defaultOpen = Boolean(opts.defaultOpen);
    const collapsibleOpen = Boolean(opts.collapsibleOpen);
    const titleTxt = opts.title || (isHoops ? "FORENSIC 10-MAN ROTATION & UNIT RECEIPT" : "FORENSIC LINEUP & UNIT RECEIPT (OFF · OL · DEF · ST)");

    if (locked) {
        return `
            <div class="bd-panel locked" style="padding:12px 13px; text-align:left; display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;">
                <div style="min-width:190px; flex:1;">
                    <div class="mono" style="font-size:10px; font-weight:800; color:var(--gold); letter-spacing:0.04em; margin-bottom:3px;">${_bcpEsc(titleTxt)} [LOCKED — BALLS DEEP]</div>
                    <div style="font-size:11px; color:var(--text-2); line-height:1.4;">Unlock Balls Deep to inspect full ${isHoops ? "Starting 5 + 6M–10M bench rotation, RotoWire, and injury" : "QB, RB, WR, TE, O-Line, DL/EDGE, LB, CB, S, K &amp; RotoWire"} receipts and unit-vs-unit matchup edges for <strong>${_bcpEsc(awayCode)} @ ${_bcpEsc(homeCode)}</strong>.</div>
                </div>
                <button type="button" class="primary-btn gold" style="width:auto; padding:6px 11px; font-size:11px; white-space:nowrap;" onclick="window.unlockBallsDeepMode(event)">Unlock Balls Deep</button>
            </div>
        `;
    }

    const pillsHTML = _bcpRenderDeltaStripHTML(gLike, isHoops);
    const unitGridHTML = _bcpBuildForensicUnitGridHTML(gLike, isHoops);
    const ub = (gLike.v250Model && gLike.v250Model.unit_breakdown) || {};
    const bodyHTML = `
        ${pillsHTML}
        ${unitGridHTML}
        <div class="bcp-roster-grid">
            ${_bcpBuildTeamColHTML(awayCode, gLike.awayTel || {}, ub.away_active_qb, isHoops)}
            ${_bcpBuildTeamColHTML(homeCode, gLike.homeTel || {}, ub.home_active_qb, isHoops)}
        </div>
    `;

    if (defaultOpen) {
        return `
            <div class="dossier-tier-card bcp-receipt-card">
                <div class="dossier-tier-head" style="color:var(--cyan);">
                    <span>${_bcpEsc(titleTxt)}</span>
                    <span>${_bcpEsc(awayCode)} @ ${_bcpEsc(homeCode)}</span>
                </div>
                ${bodyHTML}
            </div>
        `;
    }

    const toggleId = `flr_${awayCode}_${homeCode}_${isHoops ? "h" : "f"}`.replace(/[^A-Za-z0-9_]/g, "");
    return `
        <div class="bcp-receipt-collapsible" data-open="${collapsibleOpen ? "1" : "0"}" id="${toggleId}">
            <button type="button" class="bcp-toggle-bar" aria-expanded="${collapsibleOpen ? "true" : "false"}" onclick="window.toggleReceiptForensicLineup('${toggleId}', event)">
                <span class="bcp-toggle-left"><strong>${_bcpEsc(titleTxt)}</strong> · ${_bcpEsc(awayCode)} @ ${_bcpEsc(homeCode)}</span>
                <span class="bcp-toggle-arrow">${collapsibleOpen ? "Hide [-]" : "Inspect [+]"}</span>
            </button>
            <div class="bcp-receipt-body" style="display:${collapsibleOpen ? "block" : "none"};">${bodyHTML}</div>
        </div>
    `;
}

window.toggleReceiptForensicLineup = function(elId, event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    if (AppState.activeMode === "tip") {
        window.unlockBallsDeepMode(event);
        return;
    }
    const wrap = document.getElementById(elId);
    if (!wrap) return;
    const body = wrap.querySelector(".bcp-receipt-body");
    const btn = wrap.querySelector(".bcp-toggle-bar");
    const openNow = wrap.getAttribute("data-open") === "1";
    const nextOpen = !openNow;
    wrap.setAttribute("data-open", nextOpen ? "1" : "0");
    if (body) body.style.display = nextOpen ? "block" : "none";
    if (btn) {
        btn.setAttribute("aria-expanded", nextOpen ? "true" : "false");
        const arr = btn.querySelector(".bcp-toggle-arrow");
        if (arr) arr.textContent = nextOpen ? "Hide [-]" : "Inspect [+]";
    }
};

window.unlockBallsDeepFromPopup = function(event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    const savedBadgeEl = _activeBadgeClickEl;
    const savedCtx = _activeBadgeGameCtx;
    window.setEngineMode("balls_deep");

    // Re-open/refresh the badge popup in-place so the full forensic lineup unlocks seamlessly
    setTimeout(() => {
        if (savedBadgeEl && document.body.contains(savedBadgeEl)) {
            openBadgeClickPopup(savedBadgeEl);
            return;
        }
        // If renderPicksFeed replaced the DOM node, re-render popup body in place using savedCtx
        const pop = document.getElementById("dp-badge-click-popup");
        if (pop && pop.classList.contains("open") && savedCtx && savedCtx.g) {
            const gList = savedCtx.isHoops ? (HoopsState.processedGames || []) : (AppState.processedGames || []);
            const freshG = gList.find(x => x.gameId === savedCtx.g.gameId) || savedCtx.g;
            const lockBox = pop.querySelector(".bcp-lock-box");
            if (lockBox) {
                _badgePopupRenderSeq += 1;
                const seq = _badgePopupRenderSeq;
                pop.classList.add("has-lineup-grid");
                lockBox.outerHTML = buildBadgeLineupSectionHTML(freshG, savedCtx.isHoops, true);
                const wrap = pop.querySelector(".bcp-roster-wrap");
                if (wrap) wrap.setAttribute("data-espn-loaded", "1");
                hydrateBadgePopupEspnLineup(freshG, savedCtx.isHoops, seq);
            }
        }
    }, 20);
};

window.toggleBadgePopupLineup = function(event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    if (AppState.activeMode === "tip") {
        window.unlockBallsDeepFromPopup(event);
        return;
    }
    const pop = document.getElementById("dp-badge-click-popup");
    if (!pop) return;
    const wrap = pop.querySelector(".bcp-roster-wrap");
    if (!wrap) return;
    const content = wrap.querySelector(".bcp-roster-content");
    const btn = wrap.querySelector(".bcp-toggle-bar");
    const isOpen = wrap.getAttribute("data-expanded") === "1";
    const nextOpen = !isOpen;
    wrap.setAttribute("data-expanded", nextOpen ? "1" : "0");
    wrap.classList.toggle("is-compact", !nextOpen);
    pop.classList.toggle("has-lineup-grid", nextOpen);
    if (btn) {
        btn.setAttribute("aria-expanded", nextOpen ? "true" : "false");
        const arrow = btn.querySelector(".bcp-toggle-arrow");
        if (arrow) arrow.textContent = nextOpen ? "Hide [-]" : "Expand [+]";
    }
    if (content) content.style.display = nextOpen ? "block" : "none";
    if (_activeBadgeClickEl) positionBadgeClickPopup(_activeBadgeClickEl, pop);
    if (nextOpen && _activeBadgeGameCtx && !wrap.getAttribute("data-espn-loaded")) {
        wrap.setAttribute("data-espn-loaded", "1");
        hydrateBadgePopupEspnLineup(_activeBadgeGameCtx.g, _activeBadgeGameCtx.isHoops, _badgePopupRenderSeq);
    }
};

function closeBadgeClickPopup() {
    const pop = document.getElementById("dp-badge-click-popup");
    _activeBadgeClickEl = null;
    _activeBadgeGameCtx = null;
    if (!pop) return;
    pop.classList.remove("open", "has-lineup-grid");
    pop.setAttribute("aria-hidden", "true");
}
window.closeBadgeClickPopup = closeBadgeClickPopup;

function positionBadgeClickPopup(anchorEl, popEl) {
    if (!anchorEl || !popEl) return;
    const rect = anchorEl.getBoundingClientRect();
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const pad = 12;
    const bottomReserve = 34;

    popEl.style.left = "0px";
    popEl.style.top = "0px";
    popEl.classList.add("open");
    popEl.setAttribute("aria-hidden", "false");

    const pw = popEl.offsetWidth || 355;
    const ph = popEl.offsetHeight || 200;

    let top = rect.bottom + 10;
    if (top + ph > vh - pad - bottomReserve) {
        top = rect.top - ph - 10;
    }
    if (top < pad) {
        top = Math.max(pad, Math.min(vh - ph - pad - bottomReserve, rect.bottom + 8));
    }

    let left = rect.left + (rect.width / 2) - (pw / 2);
    left = Math.max(pad, Math.min(vw - pw - pad, left));

    popEl.style.left = `${Math.round(left)}px`;
    popEl.style.top = `${Math.round(top)}px`;
}

function buildBadgeClickPopupContent(badgeEl) {
    const rawText = (badgeEl.textContent || "").replace(/\s+/g, " ").trim();
    const monikerId = classifyBadgeToMonikerId(rawText);
    const entry = getBadgeCatalogEntry(monikerId);
    const tipKey = badgeEl.getAttribute("data-tip-key");
    const isLockedTip = (AppState.activeMode === "tip");

    const card = badgeEl.closest(".matchup-card, .pick-row, .inspector-card");
    const cell = badgeEl.closest(".market-cell");
    const isHoops = (AppState.activeSport === "ncaab");

    // Resolve matchup from card/inspector text, falling back to currently selected Inspector game
    let liveMatchup = "";
    if (card) {
        const txt = card.textContent || "";
        const m = txt.match(/(?:#\d+\s+)?([A-Z0-9&]{2,6})\s*@\s*(?:#\d+\s+)?([A-Z0-9&]{2,6})/);
        if (m) liveMatchup = `${m[1]} @ ${m[2]}`;
    }

    const gamesList = isHoops ? (HoopsState.processedGames || []) : (AppState.processedGames || []);
    let g = null;
    if (liveMatchup) {
        g = gamesList.find(x => String(x.matchup || "").toUpperCase().replace(/#\d+\s*/g, "") === liveMatchup.toUpperCase()) || null;
    }
    if (!g && badgeEl.closest(".inspector-card, #pick-inspector")) {
        const selKey = isHoops ? HoopsState.selectedPropKey : AppState.selectedPropKey;
        const propsList = isHoops ? (HoopsState.processedProps || []) : (AppState.processedProps || []);
        const sp = propsList.find(x => x.propKey === selKey);
        if (sp && sp.gameRecord) {
            g = sp.gameRecord;
            if (!liveMatchup) liveMatchup = String(g.matchup || "").replace(/#\d+\s*/g, "");
        }
    }

    const isRosterBadge = _bcpIsRosterFocusedBadge(rawText, monikerId);
    const autoExpandLineup = Boolean(!isLockedTip && g && isRosterBadge);
    const lineupHTML = g ? buildBadgeLineupSectionHTML(g, isHoops, autoExpandLineup) : "";

    // 1. If badge already has rich live TIP_REGISTRY HTML (e.g., [APEX STACK] or [GOLD MINE]), preserve it & attach lineup/lock
    if (tipKey && TIP_REGISTRY.has(tipKey)) {
        return {
            title: rawText || entry.title,
            monikerId,
            bodyHTML: TIP_REGISTRY.get(tipKey) + lineupHTML,
            gameRecord: g,
            isHoops,
            autoExpandLineup
        };
    }

    // 2. Build tailored description + locked/unlocked forensic lineup receipt + metadata rows
    const tailoredDef = getTailoredBadgePopupDef(rawText, monikerId, entry, g, isHoops);
    const rows = [];
    if (liveMatchup) rows.push(_popRow("Matchup", liveMatchup));

    if (cell) {
        const mkEl = cell.querySelector(".mc-top span");
        const lnEl = cell.querySelector(".mc-line");
        const ftEl = cell.querySelector(".mc-foot span");
        if (mkEl && lnEl) rows.push(_popRow("Market & Line", `${mkEl.textContent.trim()} · ${lnEl.textContent.trim()}`));
        if (ftEl) rows.push(_popRow("DixPix Read", ftEl.textContent.trim(), "var(--cyan)"));
    }

    // Never leak forensic roster/opt-out detail rows in Just the Tip mode
    const nativeTitle = (badgeEl.getAttribute("title") || "").trim();
    if (nativeTitle && !autoExpandLineup && !(isLockedTip && isRosterBadge)) {
        rows.push(_popRow("Live Detail", nativeTitle, "var(--gold)"));
    }

    if (g && !isLockedTip) {
        if (monikerId === "raw_dog" && g.mlWinnerTeam) {
            rows.push(_popRow("Projected Winner", `${g.mlWinnerTeam} (${g.mlWinnerProbPct}% Win)`, "var(--gold)"));
        }
        if (monikerId === "divergence" && g.spreadDivergencePts != null) {
            rows.push(_popRow("Model vs Vegas Gap", `${Number(g.spreadDivergencePts).toFixed(1)} pts`, "var(--gold)"));
        }
    }

    rows.push(_popRow(entry.rateLabel === "ROLE" ? "Role" : "Overall Hit Rate", entry.overallRate, entry.rateLabel === "ROLE" ? "var(--cyan)" : "var(--emerald)"));

    const bodyHTML = `
        <div class="dp-pop-why"><strong>${_bcpEsc(tailoredDef.title)}</strong><br>${_bcpEsc(tailoredDef.meaning)}</div>
        ${lineupHTML}
        <div class="dp-pop-rows">${rows.join("")}</div>
    `;
    return {
        title: rawText || tailoredDef.title,
        monikerId,
        bodyHTML,
        gameRecord: g,
        isHoops,
        autoExpandLineup
    };
}

function openBadgeClickPopup(badgeEl) {
    const pop = document.getElementById("dp-badge-click-popup");
    if (!pop || !badgeEl) return;

    // Hide hover tooltips so only our interactive click popup is shown
    hideDixPixPopover();
    const extPop = document.getElementById("dp-badge-popover");
    if (extPop) extPop.classList.remove("show");
    if (document.body) document.body.classList.remove("dp-badge-tip-open");

    _badgePopupRenderSeq += 1;
    const curSeq = _badgePopupRenderSeq;

    const data = buildBadgeClickPopupContent(badgeEl);
    _activeBadgeClickEl = badgeEl;
    _activeBadgeGameCtx = data.gameRecord ? { g: data.gameRecord, isHoops: data.isHoops } : null;

    pop.classList.toggle("has-lineup-grid", Boolean(data.autoExpandLineup));
    pop.innerHTML = `
        <div class="dp-bcp-titlebar">
            <span style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">BADGE: ${String(data.title).replace(/</g, "&lt;")}</span>
            <button type="button" class="dp-bcp-close" aria-label="Close badge popup" onclick="window.closeBadgeClickPopup()">&times;</button>
        </div>
        <div class="dp-bcp-body">${data.bodyHTML}</div>
        <div class="dp-bcp-foot">
            <a href="#badges-monikers" class="dp-bcp-link" onclick="window.openBadgeGlossary('${data.monikerId}', event)">What are Badges? &rarr;</a>
            <span class="mono" style="font-size:10px; color:var(--text-3);">Monikers &amp; Labels Guide</span>
        </div>
    `;
    positionBadgeClickPopup(badgeEl, pop);

    if (data.autoExpandLineup && data.gameRecord && AppState.activeMode !== "tip") {
        const wrap = pop.querySelector(".bcp-roster-wrap");
        if (wrap) wrap.setAttribute("data-espn-loaded", "1");
        hydrateBadgePopupEspnLineup(data.gameRecord, data.isHoops, curSeq);
    }
}

function initPicksBadgeClickPopups() {
    if (window._dpBadgeClickBound) return;
    window._dpBadgeClickBound = true;

    // Capturing click listener so clicking a .badge on the Picks page opens the popup cleanly without hijacking into selectPick()
    document.addEventListener("click", (e) => {
        if (!e.target || typeof e.target.closest !== "function") return;

        // Allow clicks inside the open badge popup (e.g., "What are Badges?" link & close button)
        if (e.target.closest("#dp-badge-click-popup")) return;

        // Only intercept badges inside the Picks view (#view-picks)
        const picksView = e.target.closest("#view-picks");
        const badgeEl = picksView ? e.target.closest(".badge") : null;
        if (badgeEl && !badgeEl.closest("button, a") && !badgeEl.hasAttribute("onclick")) {
            e.preventDefault();
            e.stopPropagation();
            if (_activeBadgeClickEl === badgeEl) {
                closeBadgeClickPopup();
            } else {
                openBadgeClickPopup(badgeEl);
            }
            return;
        }

        // Click anywhere outside closes the pinned popup
        if (_activeBadgeClickEl) {
            closeBadgeClickPopup();
        }
    }, true);

    window.addEventListener("resize", () => {
        if (_activeBadgeClickEl) {
            const pop = document.getElementById("dp-badge-click-popup");
            if (pop && pop.classList.contains("open")) {
                positionBadgeClickPopup(_activeBadgeClickEl, pop);
            }
        }
    });
}

window.toggleFaqItem = function(idx) {
    if (AppState.openFaq.has(idx)) AppState.openFaq.delete(idx);
    else AppState.openFaq.add(idx);
    renderFaqAccordion();
};

function renderFaqAccordion() {
    const el = document.getElementById("faq-accordion-list");
    if (!el) return;
    const cntQ = document.getElementById("faq-q-count");
    if (cntQ) cntQ.textContent = String(FAG_QUESTIONS_LIST.length);
    el.innerHTML = FAG_QUESTIONS_LIST.map((item, idx) => {
        const isOpen = AppState.openFaq.has(idx);
        return `
            <div class="faq-item ${isOpen ? "open" : ""}">
                <button type="button" class="faq-q" onclick="window.toggleFaqItem(${idx})">
                    <span>${item.q}</span>
                    <span class="faq-chev">▼</span>
                </button>
                <div class="faq-a">${item.a}</div>
            </div>
        `;
    }).join("");
    syncFaqSubTabUI();
}


// ==========================================
// UPGRADE #3: UNIFIED LEDGER FILTER HANDLERS
// ==========================================
function parseWeekNum(wkLabel) {
    if (!wkLabel) return 0;
    const s = String(wkLabel).toLowerCase();
    if (s.includes("wild card")) return 19;
    if (s.includes("divisional")) return 20;
    if (s.includes("conf")) return 21;
    if (s.includes("super")) return 22;
    const m = s.match(/(\d+)/);
    return m ? parseInt(m[1], 10) : 0;
}

function classifyFootballEntryStage(entryOrGame, league, weekLabel) {
    const lg = String(league || (entryOrGame && entryOrGame.league) || "NFL").toUpperCase();
    const wkLbl = String(weekLabel || (entryOrGame && (entryOrGame.week_label || entryOrGame.weekLabel)) || "");
    const wkNum = parseWeekNum(wkLbl);
    const snap = (entryOrGame && entryOrGame.pre_kick_snapshot) || {};
    const vm = (entryOrGame && (entryOrGame.v250_model || entryOrGame.v250Model)) || snap.v250_model || {};
    const nb = vm.ncaa_breakdown || {};
    const ub = vm.unit_breakdown || {};
    const commStr = String((entryOrGame && (entryOrGame.commence_time || entryOrGame.commenceTime)) || "");
    const commMs = commStr ? Date.parse(commStr) : NaN;
    let estMonth = 0, estDay = 0;
    if (!isNaN(commMs)) {
        const estDt = new Date(commMs - 5 * 3600000);
        estMonth = estDt.getUTCMonth() + 1;
        estDay = estDt.getUTCDate();
    }
    const hl = String((entryOrGame && (entryOrGame.bowl_headline || entryOrGame.headline || entryOrGame.venue_name || entryOrGame.venueName)) || "").toLowerCase();

    if (lg === "NFL") {
        const nflReg = String(vm.nfl_regime || ub.nfl_regime || (entryOrGame && entryOrGame.nfl_regime) || "").toUpperCase();
        if (
            nflReg === "R4_PLAYOFFS" ||
            wkNum >= 19 ||
            /wild\s*card|divisional|super\s*bowl|playoff/i.test(wkLbl + " " + hl) ||
            Number((entryOrGame && entryOrGame.season_type) || 0) === 3 ||
            (estMonth === 1 && estDay >= 8) ||
            (estMonth === 2 && estDay <= 20)
        ) {
            return "PLAYOFFS";
        }
        return "REGULAR";
    }

    // NCAA Football: Bowls & CFP (explicitly excludes Army-Navy Dec 12 and early-Dec Conf Champs)
    const awayC = cleanTeamCode(String((entryOrGame && (entryOrGame.away_team || entryOrGame.awayTeam)) || "").toUpperCase());
    const homeC = cleanTeamCode(String((entryOrGame && (entryOrGame.home_team || entryOrGame.homeTeam)) || "").toUpperCase());
    const isArmyNavy = (awayC === "ARMY" && homeC === "NAVY") || (awayC === "NAVY" && homeC === "ARMY");
    if (isArmyNavy) return "REGULAR";

    const ncaaReg = String(vm.ncaa_regime || nb.ncaa_regime || (entryOrGame && entryOrGame.ncaa_regime) || "").toUpperCase();
    const spConv = String((entryOrGame && entryOrGame.spread_record && entryOrGame.spread_record.conv_tier) || "").toUpperCase();
    if (
        ncaaReg === "NY6_CFP_BOWL" || ncaaReg === "NON_CFP_BOWL" || ncaaReg === "BOWLS_CFP" || ncaaReg === "BOWL" || ncaaReg === "CFP" ||
        Boolean(entryOrGame && (entryOrGame.is_bowl || entryOrGame.is_ny6_cfp || entryOrGame.is_postseason)) ||
        Boolean(vm.ny6_cfp_guard || vm.bowl_dog_guard) ||
        spConv === "BOWL_DOG_GUARD" || spConv === "NY6_CFP_GUARD" ||
        Number((entryOrGame && entryOrGame.season_type) || 0) === 3 ||
        /bowl|cfp|college football playoff|semifinal|quarterfinal|national championship/i.test(wkLbl + " " + hl) ||
        (estMonth === 12 && estDay >= 13) ||
        (estMonth === 1 && estDay <= 26)
    ) {
        return "BOWLS_CFP";
    }
    return "REGULAR";
}

window.setLedgerStageTab = function(stageKey, event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    const nextStage = stageKey || "ALL";
    AppState.ledgerStageTab = nextStage;
    if (nextStage === "BOWLS_CFP" || nextStage === "PLAYOFFS") {
        AppState.ledgerWeekFilter = "PROD_OVERALL";
    }
    renderHistoricalLedger();
};

window.setLedgerWeekFilter = function(wk) {
    AppState.ledgerWeekFilter = wk || "CURRENT";
    renderHistoricalLedger();
};

window.toggleProdOverallStrip = function() {
    AppState.ledgerWeekFilter = (AppState.ledgerWeekFilter === "PROD_OVERALL") ? "CURRENT" : "PROD_OVERALL";
    renderHistoricalLedger();
};
window.setLedgerOutcomeFilter = function(out) {
    AppState.ledgerOutcomeFilter = out || "ALL";
    renderHistoricalLedger();
};
window.setLedgerMarketFilter = function(mk) {
    AppState.ledgerMarketFilter = mk || "ALL";
    renderHistoricalLedger();
};
window.setLedgerSearchQuery = function(q) {
    AppState.ledgerSearchQuery = String(q || "").trim().toLowerCase();
    renderHistoricalLedger();
};
window.setLedgerDivFilter = function(kind, val, event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    if (kind === "market") {
        AppState.ledgerDivMarketFilter = val || "ALL";
        if (val && val !== "ALL" && AppState.ledgerMarketFilter !== "ALL" && AppState.ledgerMarketFilter !== val) {
            AppState.ledgerMarketFilter = "ALL";
        }
    } else if (kind === "league") {
        AppState.ledgerDivLeagueFilter = val || "ALL";
    } else if (kind === "tag") {
        AppState.ledgerDivTagFilter = val || "ALL";
    } else if (kind === "reset") {
        AppState.ledgerDivMarketFilter = "ALL";
        AppState.ledgerDivLeagueFilter = "ALL";
        AppState.ledgerDivTagFilter = "ALL";
    }
    AppState.activeLedgerVault = "divergences";
    renderHistoricalLedger();
};

// ==========================================
// UPGRADES #4 & #5: UNIFIED 13-MODULE GAME DOSSIER & PRE-KICK RECEIPT DRAWER
// ==========================================
function build13ModuleDossierFromInputs(meta) {
    const locked = (AppState.activeMode === "tip");
    const env = meta.envPayload || {};
    const circ = meta.circPayload || {};
    const homeTel = meta.homeTel || {};
    const awayTel = meta.awayTel || {};
    const lg = meta.league || "NFL";
    const m7 = calcBarometricBallistics(env);
    const m8 = calcCircadianStrain(circ, meta.kickoffLocalHour || 13);
    const elev = calcTenZoneElevationMatrix(env, circ, locked ? "tip" : "balls_deep", 0.0);
    const m11 = calcBiophysicalMassLoad(env, homeTel, 95.0, 0.62, locked ? "tip" : "balls_deep", 0.0);
    const m12 = calcTurnoverEPAMatrix({ home: homeTel, away: awayTel }, lg, locked ? "tip" : "balls_deep", 0.0);
    const psiCoupled = locked ? 0 : Number(Math.max(-2.85, Math.min(2.85, -calcCoupledInteractionPsi(m11.phiBioScore, m12.netTurnoverEPA, 0.0))).toFixed(3));
    const synthGame = {
        league: lg, home_team: meta.homeTeam, away_team: meta.awayTeam,
        hfa_base: meta.hfaBase || (lg === "NCAA" ? 2.6180339887 : 1.9416110252),
        kickoff_local_hour: meta.kickoffLocalHour || 13,
        team_telemetry: { home: homeTel, away: awayTel }
    };
    const vHome = (meta.vegasHomeSpread !== null && meta.vegasHomeSpread !== undefined) ? Number(meta.vegasHomeSpread) : 0.0;
    const m9Tip = calcFullGameFairMargin(synthGame, m8.phiCircadianPenalty, 0, "tip", vHome, 0, elev, 0.0);
    const m9Bd = calcFullGameFairMargin(synthGame, m8.phiCircadianPenalty, psiCoupled, "balls_deep", vHome, elev.psiElevPts, elev, 0.0);
    const m13 = m9Bd.m13Details || { mRiseMultiplier: 1.0, mRiseSignedHomeDelta: 0.0, dogHavocRatio: 1.0, m11OverrideApplied: false, coachSyncBlocked: false };

    const fibRes = calcMasterFibonacciAggregate({
        m1: (vHome - m9Tip.fairHomeSpread) * 0.08,
        m5: -(m9Tip.epaContribution || 0) * 0.05,
        m7: (1.225 - m7.airDensityRho) * 2.0,
        m6: (m9Tip.deltaRzFin || 0) * -0.08,
        m10: 0,
        m12: (m12.netTurnoverEPA || 0) * 0.12,
        m2: 0, m3: 0,
        m11: (m11.phiBioScore - elev.psiElevPts) * 0.25,
        m4: 0,
        m8: (m8.circadianStrainIndex || 0) * 0.12
    }, 13, 0.618, m13.mRiseMultiplier);

    const hTier = homeTel.fbs_tier_label ? ` (${homeTel.fbs_tier_label})` : "";
    const aTier = awayTel.fbs_tier_label ? ` (${awayTel.fbs_tier_label})` : "";
    const probCol = fibRes.liveAdjustedProb >= 52.4 ? "var(--emerald)" : "var(--red)";

    return `
        <div class="stat-trio">
            <div class="stat-box">
                <div class="stat-k">Home Fair (Tip)</div>
                <div class="stat-v">${meta.homeTeam} ${fmtSigned(m9Tip.fairHomeSpread, 1)}</div>
            </div>
            <div class="stat-box">
                <div class="stat-k">Home Fair (BD)</div>
                <div class="stat-v" style="color:${locked ? "var(--gold)" : "var(--cyan)"};">${locked ? renderLockSpanHTML("LOCKED BD") : `${meta.homeTeam} ${fmtSigned(m9Bd.fairHomeSpread, 1)}`}</div>
            </div>
            <div class="stat-box">
                <div class="stat-k">Home ATS P_agg</div>
                <div class="stat-v" style="color:${locked ? "var(--gold)" : probCol};">${locked ? renderLockSpanHTML("LOCKED BD") : `${fibRes.liveAdjustedProb.toFixed(1)}%`}</div>
            </div>
        </div>

        <div class="dossier-tier-card">
            <div class="dossier-tier-head"><span>TIER 1 — CORE EFFICIENCY (WEIGHT 34)</span><span>M1 · M5 · M7</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M1 Vegas Closing</span><span class="dossier-mod-v">${meta.homeTeam} ${fmtSigned(vHome, 1)} · O/U ${meta.vegasTotalLine || "--"}</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M5 Trench / Pass-Pro</span><span class="dossier-mod-v">${(homeTel.lt_or_rb_pass_pro_out || awayTel.lt_or_rb_pass_pro_out) ? "Compromised OL" : "Healthy Pass-Pro"}</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M7 Air Density (&rho;)</span><span class="dossier-mod-v">${env.is_dome ? "Dome 72°F · 1.204" : `${Math.round(env.temperature_f || 58)}°F · ${Math.round(env.wind_mph || 0)}mph · ${m7.airDensityRho}`}</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M7 Ballistics (&Delta;FG / &Delta;Y)</span><span class="dossier-mod-v">${locked ? renderLockSpanHTML() : `${fmtSigned(m7.fgRangeShiftYards, 1)} yds / ${fmtSigned(m7.passGameModifierYards, 1)} yds`}</span></div>
        </div>

        <div class="dossier-tier-card">
            <div class="dossier-tier-head"><span>TIER 2 — HIGH LEVERAGE (WEIGHT 21)</span><span>M6 · M10 · M12</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M6 / M9 Red-Zone (&Delta;RZ)</span><span class="dossier-mod-v">${fmtSigned(m9Tip.deltaRzFin, 2)} pts</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M10 Combinatorics Fit</span><span class="dossier-mod-v">30% Boost &amp; Round Robin Eligible</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M12 Net Turnover EPA (1H/2H)</span><span class="dossier-mod-v" style="color:${locked ? "var(--gold)" : (m12.netTurnoverEPA >= 0 ? "var(--emerald)" : "var(--red)")};">${locked ? renderLockSpanHTML() : ((homeTel.m12_full_to_epa !== undefined && awayTel.m12_full_to_epa !== undefined) ? `${meta.awayTeam} ${fmtSigned(awayTel.m12_full_to_epa, 2)} | ${meta.homeTeam} ${fmtSigned(homeTel.m12_full_to_epa, 2)} (1H ${fmtSigned(homeTel.h1_to_epa || 0, 2)} / 2H ${fmtSigned(homeTel.h2_to_epa || 0, 2)})` : `${fmtSigned(m12.netTurnoverEPA, 3)} (Ψ ${fmtSigned(psiCoupled, 2)})`)}</span></div>
        </div>

        <div class="dossier-tier-card">
            <div class="dossier-tier-head"><span>TIER 3 — SIZING &amp; ALTITUDE (WEIGHT 13)</span><span>M2 · M3 · M11</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M2 Quarter-Kelly Cap</span><span class="dossier-mod-v">4.0% Hard Single-Bet Ceiling</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M3 2-Key &amp; Wong Engine</span><span class="dossier-mod-v">${locked ? renderLockSpanHTML() : "Active 2-Key Perpetuity + 6/7pt Wong"}</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M11 10-Zone Elevation</span><span class="dossier-mod-v">${locked ? renderLockSpanHTML() : `Z${elev.zoneNumber} ${elev.direction} (${elev.deltaFeet > 0 ? "+" : ""}${elev.deltaFeet} ft · Ψ ${elev.psiElevPts} pts)`}</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M11 Gravity / &Phi;_bio</span><span class="dossier-mod-v">${locked ? renderLockSpanHTML() : `${m11.localGravityG} m/s² · &Phi; ${m11.phiBioScore}`}</span></div>
        </div>

        <div class="dossier-tier-card">
            <div class="dossier-tier-head"><span>TIER 4, M9 HUB &amp; M13 SACRED GEO</span><span>M4 · M8 · M9 · M13</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M4 TOP Starvation Check</span><span class="dossier-mod-v">${Math.abs(vHome) >= 10 ? "Active on ≥+10 Dog" : "Clear"}</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M8 Road Travel CSI</span><span class="dossier-mod-v">${Math.round(circ.away_travel_miles || 0)} mi · TZ ${circ.away_tz_shift || 0} · CSI ${m8.circadianStrainIndex}</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M9 Team EPA &amp; Tiers</span><span class="dossier-mod-v">${meta.awayTeam}${aTier}: ${Number(awayTel.net_epa_per_play || 0).toFixed(3)} | ${meta.homeTeam}${hTier}: ${Number(homeTel.net_epa_per_play || 0).toFixed(3)}</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M9 QB 1–100 &amp; Inverse Rank</span><span class="dossier-mod-v">${(() => {
                const fmtQb = (tm, tel) => {
                    if (!tel || !tel.qb_starter || tel.qb_starter === "Unknown") return `${tm}: --`;
                    const rk = tel.qb_rank ? ` #${tel.qb_rank}/${tel.qb_pool_size || "?"}` : "";
                    const sc = tel.qb_100 !== undefined ? ` (${Number(tel.qb_100).toFixed(1)})` : "";
                    return `${tm}: ${tel.qb_starter}${rk}${sc}`;
                };
                return (homeTel.qb_starter || awayTel.qb_starter) ? `${fmtQb(meta.awayTeam, awayTel)} | ${fmtQb(meta.homeTeam, homeTel)}` : "Pending PBP Sync";
            })()}</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M9 Verified QB Wire</span><span class="dossier-mod-v">${Math.abs(m9Tip.injurySpreadDiff || 0) > 0 ? `ΔQB ${fmtSigned(m9Tip.injurySpreadDiff, 2)} pts` : "No Starting QB Out"}</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">M9 Kicker P3 (Fib) &amp; ST EPA</span><span class="dossier-mod-v">${locked ? renderLockSpanHTML() : (() => {
                const kn = [awayTel.kicker_note ? `${meta.awayTeam} ${awayTel.kicker_note}` : "", homeTel.kicker_note ? `${meta.homeTeam} ${homeTel.kicker_note}` : ""].filter(Boolean).join(" | ");
                const stTxt = (homeTel.st_epa_pg !== undefined || awayTel.st_epa_pg !== undefined) ? `ST EPA ${meta.awayTeam} ${fmtSigned(awayTel.st_epa_pg || 0, 2)} / ${meta.homeTeam} ${fmtSigned(homeTel.st_epa_pg || 0, 2)}` : "ST Baseline";
                return kn ? `${kn} · ${stTxt}` : stTxt;
            })()}</span></div>
            ${(() => {
                const txs = [
                    ...((awayTel.txn_notes && Array.isArray(awayTel.txn_notes)) ? awayTel.txn_notes.map(n => `${meta.awayTeam}: ${n}`) : []),
                    ...((homeTel.txn_notes && Array.isArray(homeTel.txn_notes)) ? homeTel.txn_notes.map(n => `${meta.homeTeam}: ${n}`) : [])
                ];
                if (txs.length === 0) return "";
                return `<div class="dossier-mod-row"><span class="dossier-mod-k" style="color:var(--cyan);">Roster Txns / Depth Diff</span><span class="dossier-mod-v" style="color:var(--cyan);">${locked ? renderLockSpanHTML() : txs.join(" | ")}</span></div>`;
            })()}
            ${(() => {
                const items = [];
                const _dosNames = (tl) => (Array.isArray(tl.portal_optout_players) && tl.portal_optout_players.length)
                    ? ` [${tl.portal_optout_players.map(p => `${p.name} (${p.pos || ""})`).join(", ")}]`
                    : "";
                if (awayTel.portal_optout_note || awayTel.portal_optout_pts || awayTel.hc_changed) {
                    const _aNote = awayTel.portal_optout_note || "Opt-Outs";
                    items.push(`${meta.awayTeam}: ${_aNote}${_aNote.includes(":") && _aNote.includes("(") ? "" : _dosNames(awayTel)}${awayTel.portal_optout_pts ? " (" + fmtSigned(awayTel.portal_optout_pts, 1) + " pts)" : ""}${awayTel.hc_changed ? " [HC]" : ""}`);
                }
                if (homeTel.portal_optout_note || homeTel.portal_optout_pts || homeTel.hc_changed) {
                    const _hNote = homeTel.portal_optout_note || "Opt-Outs";
                    items.push(`${meta.homeTeam}: ${_hNote}${_hNote.includes(":") && _hNote.includes("(") ? "" : _dosNames(homeTel)}${homeTel.portal_optout_pts ? " (" + fmtSigned(homeTel.portal_optout_pts, 1) + " pts)" : ""}${homeTel.hc_changed ? " [HC]" : ""}`);
                }
                if (items.length === 0) return "";
                return `<div class="dossier-mod-row"><span class="dossier-mod-k" style="color:var(--gold);">Bowl Portal / Opt-Outs</span><span class="dossier-mod-v" style="color:var(--gold);">${locked ? renderLockSpanHTML() : items.join(" | ")}</span></div>`;
            })()}
            <div class="dossier-mod-row"><span class="dossier-mod-k">M13 Real Havoc / M_rise</span><span class="dossier-mod-v">${locked ? renderLockSpanHTML() : ((homeTel.havoc_ratio !== undefined && awayTel.havoc_ratio !== undefined) ? `Havoc ${meta.awayTeam} ${Number(awayTel.havoc_ratio).toFixed(2)}x | ${meta.homeTeam} ${Number(homeTel.havoc_ratio).toFixed(2)}x · M_rise ${m13.mRiseMultiplier.toFixed(3)}x` : `${m13.mRiseMultiplier.toFixed(4)}x (Home ${fmtSigned(m13.mRiseSignedHomeDelta, 4)})`)}</span></div>
            <div class="dossier-mod-row"><span class="dossier-mod-k">Home Master &Omega;_fib</span><span class="dossier-mod-v" style="color:${locked ? "var(--gold)" : probCol};">${locked ? renderLockSpanHTML() : `${fmtSigned(fibRes.omegaFibScore, 4)} → ${fibRes.liveAdjustedProb.toFixed(1)}%`}</span></div>
        </div>
    `;
}

window.openModuleDossier = function(kind, id, event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    const drawer = document.getElementById("dossier-drawer");
    const bd = document.getElementById("drawer-backdrop");
    const titleEl = document.getElementById("dossier-drawer-title");
    const subEl = document.getElementById("dossier-drawer-sub");
    const bodyEl = document.getElementById("dossier-drawer-body");
    const footEl = document.getElementById("dossier-drawer-foot");
    if (!drawer || !bodyEl) return;

    AppState.activeDossier = { kind, id };
    window.toggleSlipDrawer(false);
    window.closeMobileInspector();

    if (kind === "live") {
        const g = AppState.processedGames.find(x => x.gameId === id);
        if (!g) return;
        if (titleEl) titleEl.textContent = `${g.matchup} — 13-Module Dossier`;
        if (subEl) subEl.textContent = `${g.league} · ${g.kickoffShort} · HOME-TEAM P_AGG FRAME`;
        const topSpread = AppState.processedProps.find(p => p.gameId === g.gameId && p.marketType === "spread")
            || AppState.processedProps.find(p => p.gameId === g.gameId);
        const _dossWhyHTML = topSpread ? `<div style="margin-bottom:10px;">${renderWhyPickBoxHTML(topSpread, "football")}</div>` : "";
        const _dossLineupHTML = `<div style="margin-bottom:10px;">${renderForensicLineupReceiptCardHTML(g, false, { defaultOpen: true })}</div>`;
        bodyEl.innerHTML = _dossWhyHTML + _dossLineupHTML + build13ModuleDossierFromInputs({
            league: g.league, homeTeam: g.homeTeam, awayTeam: g.awayTeam,
            vegasHomeSpread: g.vegasHomeSpread, vegasTotalLine: g.vegasTotalLine,
            kickoffLocalHour: 13, hfaBase: g.league === "NCAA" ? 2.6180339887 : 1.9416110252,
            envPayload: g.envPayload, circPayload: g.circPayload,
            homeTel: g.homeTel, awayTel: g.awayTel
        });
        if (footEl) {
            footEl.innerHTML = `
                <div style="display:flex; gap:8px;">
                    ${topSpread ? `<button type="button" class="primary-btn cyan" style="flex:2;" onclick="window.closeModuleDossier(); window.setAppView('picks'); window.selectPick('${topSpread.propKey}', true);">Open in Research Inspector</button>` : ""}
                    <button type="button" class="chip" style="flex:1; justify-content:center;" onclick="window.closeModuleDossier()">Close</button>
                </div>
            `;
        }
    } else {
        const ledgerObj = (AppState.rawPayload && AppState.rawPayload.historical_ledger) || {};
        const rawEntries = ledgerObj.entries || {};
        const entriesMap = Object.assign({}, rawEntries, PERMANENT_LEDGER_ARCHIVE);
        const entry = entriesMap[id];
        if (!entry) return;
        const cleanMatchup = cleanLabelCodes(entry.matchup || "");
        const snap = entry.pre_kick_snapshot || null;
        if (titleEl) titleEl.textContent = `${cleanMatchup} — Pre-Kick Receipt`;
        if (subEl) subEl.textContent = `${entry.league || "NFL"} · FINAL: ${entry.final_score || "GRADED"}${snap && snap.locked_at_utc ? ` · LOCKED ${snap.locked_at_utc}` : ""}`;

        const sr = entry.spread_record;
        const tr = entry.total_record;
        const mr = entry.ml_record;
        const summaryBadges = `
            <div class="dossier-tier-card" style="border-color:var(--emerald-bd);">
                <div class="dossier-tier-head" style="color:var(--emerald);"><span>LOCKED CLOSING RECEIPT &amp; FINAL GRADE</span><span>${entry.final_score || "FINAL"}</span></div>
                ${sr ? `<div class="dossier-mod-row"><span class="dossier-mod-k">Spread: ${cleanLabelCodes(sr.pick_label || "")}</span><span class="dossier-mod-v">Proj ${sr.tip_proj} · ${sr.result_tip || "GRADED"}</span></div>` : ""}
                ${tr ? `<div class="dossier-mod-row"><span class="dossier-mod-k">Total: ${cleanLabelCodes(tr.pick_label || "")}</span><span class="dossier-mod-v">Proj ${tr.tip_proj} · ${tr.result_tip || "GRADED"}</span></div>` : ""}
                ${mr ? `<div class="dossier-mod-row"><span class="dossier-mod-k">ML Winner: ${cleanTeamCode(mr.pick_team || "")} ML</span><span class="dossier-mod-v">${Number(mr.tip_win_pct || 50).toFixed(1)}% · ${mr.result_tip || "GRADED"}</span></div>` : ""}
                <div class="dossier-mod-row"><span class="dossier-mod-k">Provenance / Engine</span><span class="dossier-mod-v" style="color:${entry.lock_integrity === "POST_START_LOCK_FLAG" ? "var(--red)" : "var(--cyan)"};">${entry.lock_integrity || "VERIFIED"} · ${entry.engine_version || (snap && snap.engine_version) || "LEGACY"}</span></div>
            </div>
        `;

        if (snap) {
            const _snapGLike = {
                league: entry.league || "NFL",
                homeTeam: cleanTeamCode(entry.home_team || ""),
                awayTeam: cleanTeamCode(entry.away_team || ""),
                v250Model: snap.v250_model || null,
                homeTel: (snap.team_telemetry && snap.team_telemetry.home) || {},
                awayTel: (snap.team_telemetry && snap.team_telemetry.away) || {}
            };
            const _snapDvHTML = renderLedgerReceiptDaVinciHTML(entry, snap, "football", id);
            const _snapLineupHTML = `<div style="margin-bottom:10px;">${renderForensicLineupReceiptCardHTML(_snapGLike, false, { defaultOpen: true, title: "FROZEN PRE-KICK FORENSIC LINEUP RECEIPT" })}</div>`;
            bodyEl.innerHTML = summaryBadges + _snapDvHTML + _snapLineupHTML + build13ModuleDossierFromInputs({
                league: _snapGLike.league,
                homeTeam: _snapGLike.homeTeam,
                awayTeam: _snapGLike.awayTeam,
                vegasHomeSpread: snap.vegas_home_spread,
                vegasTotalLine: snap.vegas_total_line,
                kickoffLocalHour: snap.kickoff_local_hour || 13,
                hfaBase: snap.hfa_base,
                envPayload: snap.environmental_payload || {},
                circPayload: snap.circadian_payload || {},
                homeTel: _snapGLike.homeTel,
                awayTel: _snapGLike.awayTel
            });
        } else {
            bodyEl.innerHTML = summaryBadges + `
                <div class="empty-state" style="padding:22px 14px;">
                    <div style="font-weight:800; color:var(--gold); margin-bottom:6px;">Archived Before Full 13-Module Snapshot Rollout</div>
                    <div>Full pre-kick weather, EPA, injury, and 13-module receipt replay automatically activates on all newly locked games starting with scraper v239.</div>
                </div>
            `;
        }
        if (footEl) {
            footEl.innerHTML = `<div style="display:flex; gap:8px;"><button type="button" class="primary-btn gold" style="flex:2;" onclick="window.closeModuleDossier(); if(window.DixPixQuantLab) window.DixPixQuantLab.openGameIn('decision_inspector', '${id}', 'spread', 'LEDGER');">Forensic Decision Inspector</button><button type="button" class="chip" style="flex:1; justify-content:center;" onclick="window.closeModuleDossier()">Close</button></div>`;
        }
    }

    drawer.classList.add("open");
    if (bd) bd.classList.add("open");
    syncBodyScrollLock();
};

// ==========================================
// PERMANENT ARCHIVE + ZERO-TOKEN ESPN SCOREBOARD SYNC & 6 CLICKABLE LEDGER VAULTS
// ==========================================
const PERMANENT_LEDGER_ARCHIVE = {
    "nfl_mnf_lac_bal_2026_w10": {
        league: "NFL",
        week_label: "Week 10",
        matchup: "LAC @ BAL",
        status: "FINAL",
        final_score: "LAC 23 - BAL 20",
        is_locked: true,
        trap_avoided: true,
        trap_pick_label: "LAC Spread (-6.5) (LAC @ BAL)",
        trap_vegas_line: -6.5,
        trap_tip_proj: -2.1,
        trap_tip_ev_pct: -27.62,
        porkys_record: {
            porkys_slot: "DAY-SHIFT TRAP #1",
            is_core_three: true,
            trap_label: "LAC Spread (-6.5) (LAC @ BAL)",
            trap_line: -6.5,
            trap_proj: -2.1,
            trap_ev_pct: -27.62,
            fade_label: "BAL Spread (+6.5) (BAL vs LAC)",
            fade_team: "BAL",
            fade_line: 6.5,
            fade_proj: 2.1,
            fade_ev_pct: 27.62,
            safe_floor_hook: 10.5,
            safe_floor_label: "Alt +10.5 (-185)",
            safe_floor_win_pct: 88.4,
            result_floor: "HIT",
            result_straight: "HIT",
            floor_miss_by: 0,
            straight_miss_by: 0,
            trap_dodged: true
        },
        spread_record: {
            pick_label: "BAL Spread (+6.5) (BAL vs LAC)",
            vegas_line: 6.5,
            odds: -110,
            tip_proj: 2.1,
            tip_win_pct: 66.85,
            tip_ev_pct: 27.62,
            tip_badge: "SMASH",
            bd_proj: 1.4,
            bd_win_pct: 69.25,
            bd_ev_pct: 32.20,
            key_alt_line: 10.5,
            safe_floor_label: "Alt +10.5 (-185)",
            safe_floor_win_pct: 84.9,
            bd_alt_label: "Alt +3.5 (+145)",
            bd_alt_ev_pct: 41.80,
            flagship_slot: "MÉNAGE À TROIS #2",
            result_tip: "HIT",
            result_bd: "HIT",
            result_floor: "HIT",
            result_ceiling: "HIT",
            miss_by_pts: 0
        },
        total_record: {
            pick_label: "LAC@BAL Total (O 44.5)",
            vegas_line: 44.5,
            odds: -110,
            tip_proj: 46.1,
            tip_win_pct: 55.80,
            tip_ev_pct: 6.53,
            tip_badge: "TOO_CLOSE",
            bd_proj: 46.8,
            bd_win_pct: 58.10,
            bd_ev_pct: 10.92,
            safe_floor_label: "Alt O 40.5 (-175)",
            safe_floor_win_pct: 84.2,
            bd_alt_label: "Alt O 47.5 (+155)",
            bd_alt_ev_pct: 14.20,
            flagship_slot: "",
            result_tip: "BLUE_BALLS",
            result_bd: "BLUE_BALLS",
            result_floor: "HIT",
            result_ceiling: "MISS",
            miss_by_pts: 1.5
        },
        ml_record: {
            pick_label: "LAC ML (-265) (LAC @ BAL)",
            pick_team: "LAC",
            ml_odds: -265,
            is_underdog: false,
            is_upset_pick: false,
            tip_win_pct: 56.7,
            tip_ev_pct: -21.9,
            balls_deep_win_pct: 54.5,
            balls_deep_ev_pct: -24.9,
            result_tip: "HIT",
            result_balls_deep: "HIT"
        }
    }
};

async function syncEspnLiveScores(force = false, fastLive = false) {
    const now = Date.now();
    const minInterval = fastLive ? (LIVE_STREAM_CACHE.SCORE_POLL_LIVE_MS - 1000) : LIVE_STREAM_CACHE.SCORE_POLL_IDLE_MS;
    if (!force && now - ESPN_SCORE_CACHE.lastFetchMs < minInterval) return;
    ESPN_SCORE_CACHE.lastFetchMs = now;

    const endpoints = [
        { league: "NFL", url: "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard" },
        { league: "NCAA", url: "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?groups=80&limit=150" },
        { league: "NCAA", url: "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?groups=80&limit=200&seasontype=3" }
    ];

    let foundLiveFb = false;
    await Promise.allSettled(endpoints.map(async ep => {
        try {
            const res = await fetch(ep.url, { cache: "no-store" });
            if (!res.ok) return;
            const data = await res.json();
            (data.events || []).forEach(ev => {
                const eid = String(ev.id || "");
                const comp = (ev.competitions && ev.competitions[0]) || {};
                const competitors = comp.competitors || [];
                const homeObj = competitors.find(c => c.homeAway === "home");
                const awayObj = competitors.find(c => c.homeAway === "away");
                if (!homeObj || !awayObj) return;

                const homeCode = cleanTeamCode((homeObj.team && homeObj.team.abbreviation) || "");
                const awayCode = cleanTeamCode((awayObj.team && awayObj.team.abbreviation) || "");
                const homeScore = parseFloat(homeObj.score || "0");
                const awayScore = parseFloat(awayObj.score || "0");
                const stObj = (comp.status && comp.status.type) ? comp.status : (ev.status || {});
                const state = (stObj.type && stObj.type.state) || "pre";
                if (state === "in") foundLiveFb = true;
                const shortDetail = (stObj.type && stObj.type.shortDetail) || "";
                const period = Number(stObj.period || 1);
                const displayClock = String(stObj.displayClock || "");
                const elapsedFrac = parseLiveElapsedFrac(period, displayClock, shortDetail, "football");
                const sit = comp.situation || {};
                const lastPlayText = String((sit.lastPlay && sit.lastPlay.text) || "").trim();
                const downDistance = String(sit.shortDownDistanceText || sit.downDistanceText || "").trim();
                const isRedZone = Boolean(sit.isRedZone);

                const key = `${awayCode} @ ${homeCode}`;
                const revKey = `${homeCode} @ ${awayCode}`;
                _recordCanonicalLiveScore(eid, {
                    state, espnHomeScore: homeScore, espnAwayScore: awayScore,
                    period, displayClock, shortDetail, elapsedFrac, source: "scoreboard"
                }, false);
                const scoreObj = {
                    eventId: eid,
                    league: ep.league, homeCode, awayCode, homeScore, awayScore,
                    state, shortDetail, period, displayClock, elapsedFrac,
                    lastPlayText, downDistance, isRedZone,
                    scoreStr: `${awayCode} ${awayScore} - ${homeCode} ${homeScore}`,
                    swapped: false
                };
                const revObj = Object.assign({}, scoreObj, {
                    homeCode: awayCode, awayCode: homeCode,
                    homeScore: awayScore, awayScore: homeScore,
                    scoreStr: `${homeCode} ${homeScore} - ${awayCode} ${awayScore}`,
                    swapped: true
                });

                ESPN_SCORE_CACHE.gamesByMatchup[`${ep.league}_${key}`] = scoreObj;
                if (!ESPN_SCORE_CACHE.gamesByMatchup[`${ep.league}_${revKey}`]) {
                    ESPN_SCORE_CACHE.gamesByMatchup[`${ep.league}_${revKey}`] = revObj;
                }
                if (!ESPN_SCORE_CACHE.gamesByMatchup[key] || ep.league === "NFL") {
                    ESPN_SCORE_CACHE.gamesByMatchup[key] = scoreObj;
                }
                if (!ESPN_SCORE_CACHE.gamesByMatchup[revKey]) {
                    ESPN_SCORE_CACHE.gamesByMatchup[revKey] = revObj;
                }
                const hDisp = normNameKey((homeObj.team && (homeObj.team.displayName || homeObj.team.name)) || "");
                const aDisp = normNameKey((awayObj.team && (awayObj.team.displayName || awayObj.team.name)) || "");
                if (hDisp && aDisp) {
                    ESPN_SCORE_CACHE.gamesByMatchup[`${ep.league}:name:${aDisp}__${hDisp}`] = scoreObj;
                    if (!ESPN_SCORE_CACHE.gamesByMatchup[`${ep.league}:name:${hDisp}__${aDisp}`]) {
                        ESPN_SCORE_CACHE.gamesByMatchup[`${ep.league}:name:${hDisp}__${aDisp}`] = revObj;
                    }
                }
            });
        } catch (e) {
            // Silent fallback
        }
    }));

    const scoreSig = Object.keys(ESPN_SCORE_CACHE.gamesByMatchup)
        .filter(k => k.startsWith("NFL_") || k.startsWith("NCAA_"))
        .sort()
        .map(k => {
            const v = ESPN_SCORE_CACHE.gamesByMatchup[k];
            return v ? `${k}:${v.state}:${v.scoreStr}:${v.shortDetail}:${v.lastPlayText || ""}` : "";
        })
        .join("|");
    const stateSigFb = Object.keys(ESPN_SCORE_CACHE.gamesByMatchup)
        .filter(k => k.startsWith("NFL_") || k.startsWith("NCAA_"))
        .sort()
        .map(k => {
            const v = ESPN_SCORE_CACHE.gamesByMatchup[k];
            return v ? `${k}:${v.state}` : "";
        })
        .join("|");
    const stateTransitionFb = (stateSigFb !== ESPN_SCORE_CACHE.lastStateSig);
    if (scoreSig !== ESPN_SCORE_CACHE.lastSig || force) {
        ESPN_SCORE_CACHE.lastSig = scoreSig;
        ESPN_SCORE_CACHE.lastStateSig = stateSigFb;
        if (AppState.activeSport === "football") {
            const winY = window.scrollY;
            if ((stateTransitionFb || force) && foundLiveFb && AppState.rawPayload && !_isUserDraggingDaVinciSlider()) {
                recalculateAndRenderAll({ isSliderDrag: false });
            } else {
                renderPicksFeed();
                if (!patchLiveInspectorBannerInPlace("football") && !_isUserDraggingDaVinciSlider()) {
                    renderPickInspector();
                }
                if (stateTransitionFb || force) renderHistoricalLedger();
                renderLiveBottomTicker();
            }
            if (Math.abs(window.scrollY - winY) > 4) window.scrollTo(0, winY);
        }
    }
    if (foundLiveFb && AppState.activeSport === "football") {
        syncLiveOddsForActiveSport(false);
        syncSelectedLivePbp(false);
        syncAllLiveBoardScores(false);
    }
}
window.syncEspnLiveScores = syncEspnLiveScores;

window.toggleLedgerVault = function(vaultKey, event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    if (AppState.activeMode === "tip" && (vaultKey === "floors_ceilings" || vaultKey === "tip_vs_bd")) {
        window.unlockBallsDeepMode(event);
        return;
    }
    AppState.activeLedgerVault = (AppState.activeLedgerVault === vaultKey) ? null : vaultKey;
    renderHistoricalLedger();
};

window.toggleLedgerFivePackView = function(event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    AppState.ledgerFivePackView = (AppState.ledgerFivePackView === "flagship") ? "porkys" : "flagship";
    if (AppState.activeLedgerVault === "flagship_5pack" || AppState.activeLedgerVault === "porkys_5pack") {
        AppState.activeLedgerVault = (AppState.ledgerFivePackView === "porkys") ? "porkys_5pack" : "flagship_5pack";
    }
    renderHistoricalLedger();
};

window.setFivePackVaultWeek = function(weekVal, event) {
    if (event) event.stopPropagation();
    AppState.selectedFivePackWeek = weekVal || "ALL";
    AppState.ledgerFivePackView = "flagship";
    AppState.activeLedgerVault = "flagship_5pack";
    renderHistoricalLedger();
};

window.setPorkysVaultWeek = function(weekVal, event) {
    if (event) event.stopPropagation();
    AppState.selectedPorkysWeek = weekVal || "ALL";
    AppState.ledgerFivePackView = "porkys";
    AppState.activeLedgerVault = "porkys_5pack";
    renderHistoricalLedger();
};

window.toggleLedgerAllCompleted = function(event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    AppState.ledgerShowAllCompleted = !AppState.ledgerShowAllCompleted;
    AppState.ncaaTop25Only = !AppState.ledgerShowAllCompleted;
    syncNcaaScopeUI();
    recalculateAndRenderAll({ isSliderDrag: false });
};

function isRankedLedgerEntry(matchupStr, league, entryObj = null) {
    if (league === "NFL") return AppState.filters.nfl;
    if (league === "NCAA") {
        if (!AppState.filters.ncaa) return false;
        if (AppState.ledgerShowAllCompleted) return true;
        if (AppState.processedGames.some(g => g.league === "NCAA" && g.matchup === matchupStr)) return true;
        const liveRanked = (AppState.rawPayload && AppState.rawPayload.slate_info && Array.isArray(AppState.rawPayload.slate_info.ranked_ncaa_teams))
            ? AppState.rawPayload.slate_info.ranked_ncaa_teams
            : [];
        if (entryObj && liveRanked.length >= 20) {
            const hFull = entryObj.home_full_name || "";
            const aFull = entryObj.away_full_name || "";
            if (hFull || aFull) return liveRanked.includes(hFull) || liveRanked.includes(aFull);
        }
        if (AppState.rawPayload && Array.isArray(AppState.rawPayload.games)) {
            const rawMatch = AppState.rawPayload.games.find(g => g.league === "NCAA" && `${cleanTeamCode(g.away_team)} @ ${cleanTeamCode(g.home_team)}` === matchupStr);
            if (rawMatch) return isRankedNCAAGame(rawMatch);
        }
        const parts = (matchupStr || "").split("@").map(s => cleanTeamCode(s.trim()));
        return parts.some(code => RANKED_NCAA_CODES.has(code) && code !== "UNM" && code !== "SMU" && code !== "OKST" && code !== "LSU");
    }
    return true;
}

function gradeSpreadPick(isHomeSpread, baseLine, homeScore, awayScore) {
    const teamMargin = isHomeSpread ? (homeScore - awayScore) : (awayScore - homeScore);
    const coverDiff = teamMargin + Number(baseLine);
    if (coverDiff > 0) return { outcome: "HIT", missBy: 0 };
    if (coverDiff === 0) return { outcome: "PUSH", missBy: 0 };
    const missPts = Number(Math.abs(coverDiff).toFixed(1));
    if (missPts <= BLUE_BALLS_MARGIN) return { outcome: "BLUE_BALLS", missBy: missPts };
    return { outcome: "MISS", missBy: missPts };
}

function gradeTotalByDirection(directionChar, targetLine, homeScore, awayScore) {
    const actualTotal = homeScore + awayScore;
    const line = Number(targetLine);
    if (actualTotal === line) return { outcome: "PUSH", missBy: 0 };
    const takingUnder = (String(directionChar || "O").toUpperCase() === "U");
    const coverDiff = takingUnder ? (line - actualTotal) : (actualTotal - line);
    if (coverDiff > 0) return { outcome: "HIT", missBy: 0 };
    const missPts = Number(Math.abs(coverDiff).toFixed(1));
    if (missPts <= BLUE_BALLS_MARGIN) return { outcome: "BLUE_BALLS", missBy: missPts };
    return { outcome: "MISS", missBy: missPts };
}

function renderHistoricalLedger() {
    const container = document.getElementById("ledger-container");
    if (!container) return;

    if (Date.now() - ESPN_SCORE_CACHE.lastFetchMs >= 60000) {
        syncEspnLiveScores();
    }

    const ledgerObj = (AppState.rawPayload && AppState.rawPayload.historical_ledger) || {};
    const rawEntries = ledgerObj.entries || {};
    const showBallsDeep = (AppState.activeMode !== "tip");

    const entriesMap = Object.assign({}, rawEntries, PERMANENT_LEDGER_ARCHIVE);
    Object.keys(rawEntries).forEach(k => {
        const rawE = rawEntries[k];
        if (!rawE) return;
        const cleanM = cleanLabelCodes(rawE.matchup || "");
        if (cleanM === "LAC @ BAL" && rawE.spread_record && rawE.spread_record.flagship_slot) {
            if (entriesMap["nfl_mnf_lac_bal_2026_w10"] && entriesMap["nfl_mnf_lac_bal_2026_w10"].spread_record) {
                entriesMap["nfl_mnf_lac_bal_2026_w10"].spread_record.flagship_slot = rawE.spread_record.flagship_slot;
            }
        }
    });

    const renderGradeBadge = (res, missBy = 0) => {
        if (res === "HIT") return `<span class="badge b-smash">HIT</span>`;
        if (res === "BLUE_BALLS") return `<span class="badge b-blue">BB${missBy > 0 ? ` (-${missBy})` : ""}</span>`;
        if (res === "MISS") return `<span class="badge b-pass">MISS</span>`;
        if (res === "PUSH") return `<span class="badge b-muted">PUSH</span>`;
        return `<span class="badge b-cyan">PENDING</span>`;
    };

    const makeBucket = () => ({ hits: 0, misses: 0, blueBalls: 0, total: 0 });
    const buckets = {
        flagship_5pack: makeBucket(), menage_a_trois: makeBucket(),
        porkys_5pack: makeBucket(), porkys_core3: makeBucket(), porkys_flex2: makeBucket(),
        overall_smash: makeBucket(), smash_key_exec: makeBucket(),
        spread_smash: makeBucket(), total_smash: makeBucket(),
        all_tease: makeBucket(),
        divergences: makeBucket(), spread_div: makeBucket(), total_div: makeBucket(), div_safe_floors: makeBucket(),
        champagne_room: { dodged: 0, total: 0 },
        safe_floors: makeBucket(), ceilings: makeBucket(),
        wong_teasers: makeBucket(),
        tip_all: makeBucket(), balls_deep_all: makeBucket(),
        ml_winners: makeBucket(), ml_upsets: makeBucket()
    };
    // Persistent Production Engine Overall (W14+) rolling summary — scoped to active league & split by NFL vs NCAAF on All FB
    const makeProdOverallSet = () => ({
        spread: makeBucket(), keyAlt: makeBucket(),
        total: makeBucket(), safeTotal: makeBucket(),
        ml: makeBucket(), mlUpsets: makeBucket()
    });
    const prodOverall = makeProdOverallSet();
    const prodOverallByLeague = {
        NFL: makeProdOverallSet(),
        NCAA: makeProdOverallSet()
    };
    const activeWeekNum = Number((AppState.rawPayload && AppState.rawPayload.slate_info && AppState.rawPayload.slate_info.week) || 13);
    const activeWeekLabel = `Week ${activeWeekNum}`;
    const selectedScope = AppState.ledgerWeekFilter || "CURRENT";
    const selectedStage = AppState.ledgerStageTab || "ALL";
    const matchesStageTab = (stageKey) => (selectedStage === "ALL" || stageKey === selectedStage);
    const isCurrentLockedEngineEntry = (entObj, lgCode) => {
        const ev = String((entObj && entObj.engine_version) || ((entObj && entObj.pre_kick_snapshot && entObj.pre_kick_snapshot.v250_model && entObj.pre_kick_snapshot.v250_model.engine_version) || "")).toLowerCase();
        if (lgCode === "NCAA") return ev.startsWith("v1.") || ev.startsWith("v253.");
        return ev.startsWith("v253.");
    };
    const matchesSelectedScope = (wkLabel, stageKey = "REGULAR", entObj = null, lgCode = "NFL") => {
        if (!matchesStageTab(stageKey)) return false;
        const wNum = parseWeekNum(wkLabel);
        if (selectedScope === "CURRENT_ENGINE") {
            return entObj ? isCurrentLockedEngineEntry(entObj, lgCode) : (wNum >= PROD_ENGINE_MIN_WEEK);
        }
        if (selectedStage === "BOWLS_CFP" || selectedStage === "PLAYOFFS") {
            if (selectedScope === "CURRENT" || selectedScope === "PROD_OVERALL" || selectedScope === "ALL_TIME" || selectedScope === "ALL") return true;
            return wkLabel === selectedScope;
        }
        if (selectedScope === "CURRENT") return wkLabel === activeWeekLabel;
        if (selectedScope === "PROD_OVERALL") return wNum >= PROD_ENGINE_MIN_WEEK;
        if (selectedScope === "LEGACY_BETA") return wNum > 0 && wNum < PROD_ENGINE_MIN_WEEK;
        if (selectedScope === "ALL_TIME" || selectedScope === "ALL") return true;
        return wkLabel === selectedScope;
    };
    let fbTipNetUnits = 0.0, fbFloorNetUnits = 0.0;
    const stageCounts = { ALL: 0, REGULAR: 0, BOWLS_CFP: 0, PLAYOFFS: 0 };
    const stageOverall = makeProdOverallSet();

    const fivePackByWeek = {};
    const ensureWeekFivePackBucket = (wk) => {
        if (!fivePackByWeek[wk]) fivePackByWeek[wk] = { hits: 0, misses: 0, blueBalls: 0, total: 0, menage: makeBucket(), rows: [] };
        return fivePackByWeek[wk];
    };

    const porkysByWeek = {};
    const ensureWeekPorkysBucket = (wk) => {
        if (!porkysByWeek[wk]) porkysByWeek[wk] = { hits: 0, misses: 0, blueBalls: 0, total: 0, core3: makeBucket(), flex2: makeBucket(), coreLegs: [], flexLegs: [], rows: [] };
        return porkysByWeek[wk];
    };

    const vaultRows = {
        flagship_5pack: [], porkys_5pack: [], overall_smash: [],
        all_tease: [], grenades_dodged: [], floors_ceilings: [], tip_vs_bd: [], ml_winners: [],
        divergences: []
    };

    const tallyObj = (obj, res) => {
        if (res !== "HIT" && res !== "MISS" && res !== "BLUE_BALLS") return;
        obj.total += 1;
        if (res === "HIT") obj.hits += 1;
        else if (res === "BLUE_BALLS") obj.blueBalls += 1;
        else obj.misses += 1;
    };
    const tally = (key, res) => tallyObj(buckets[key], res);

    const upcomingRowsArr = [];
    const renderedMatchups = new Set();
    const activeSlateMatchups = new Set(AppState.processedGames.map(g => `${g.league}_${g.matchup}_${g.weekLabel || "Week 11"}`));
    const recordedPorkysMatchups = new Set();

    const buildStandardRow = (archId, weekLabel, cleanMatchup, statusLabel, type, slot, pickLabel, ledgerTier, vegasLine, baseOdds, tipColor, fmtTipProj, tipWinPct, tipEvPct, bdColor, fmtBdProj, bdWinPct, bdEvPct, safeFloorLabel, safeFloorWinPct, bdAltLabel, bdAltEvPct, gradedTip, missByPts, extraBadgeHTML = "") => `
        <tr class="clickable-row" title="Click to replay Pre-Kick 13-Module Receipt" onclick="window.openModuleDossier('ledger', '${archId}', event)">
            <td><span style="color:var(--gold); font-size:10px; font-weight:800;">${weekLabel}</span>${parseWeekNum(weekLabel) > 0 && parseWeekNum(weekLabel) < PROD_ENGINE_MIN_WEEK ? `<span class="beta-tag">BETA</span>` : ""}<br><strong>${cleanMatchup}</strong><br><span style="font-size:11px;">${statusLabel}</span></td>
            <td>${type}${slot ? `<br><span class="badge ${slot.includes("MÉNAGE") ? "b-gold" : "b-cyan"}" style="margin-top:3px;">${slot}</span>` : ""}</td>
            <td><strong>${pickLabel}</strong> ${renderTierBadgeHTML(ledgerTier)}${extraBadgeHTML ? ` ${extraBadgeHTML}` : ""}</td>
            <td>${vegasLine} (${baseOdds > 0 ? "+" : ""}${baseOdds})</td>
            <td style="color:${tipColor};">Proj <strong>${fmtTipProj}</strong> (${tipWinPct}% · ${tipEvPct > 0 ? "+" : ""}${tipEvPct}%)</td>
            <td>${showBallsDeep
                ? `<span style="color:${bdColor};">Proj <strong>${fmtBdProj}</strong> (${bdWinPct}% · ${bdEvPct > 0 ? "+" : ""}${bdEvPct}%)<br><small style="color:var(--cyan);">${safeFloorLabel} (${safeFloorWinPct}%)</small> · <small style="color:var(--gold);">${bdAltLabel}</small></span>`
                : renderLockSpanHTML("Balls Deep [LOCKED]")
            }</td>
            <td>${renderGradeBadge(gradedTip, missByPts)}</td>
        </tr>
    `;

    const buildFloorCeilingRow = (weekLabel, cleanMatchup, statusLabel, type, pickLabel, vegasLine, safeFloorLabel, safeFloorWinPct, gradedFloor, floorMissBy, bdAltLabel, bdAltEvPct, gradedCeiling, ceilingMissBy) => `
        <tr>
            <td><span style="color:var(--gold); font-size:10px; font-weight:800;">${weekLabel}</span><br><strong>${cleanMatchup}</strong><br><span style="font-size:11px;">${statusLabel}</span></td>
            <td>${type}</td>
            <td><strong>${pickLabel}</strong><br><small style="color:var(--text-3);">Base: ${vegasLine}</small></td>
            <td style="color:var(--cyan); font-weight:700;">${safeFloorLabel}<br><small style="color:var(--text-2);">Win Prob: ${safeFloorWinPct}%</small></td>
            <td>${renderGradeBadge(gradedFloor, floorMissBy)}</td>
            <td style="color:var(--gold); font-weight:700;">${bdAltLabel}<br><small style="color:var(--text-2);">Alt EV: ${bdAltEvPct > 0 ? "+" : ""}${bdAltEvPct}%</small></td>
            <td>${renderGradeBadge(gradedCeiling, ceilingMissBy)}</td>
        </tr>
    `;

    const buildPorkysRow = (weekLabel, cleanMatchup, statusLabel, slotLabel, isCore3, trapLabel, trapLine, trapProj, trapEvPct, fadeTeam, safeFloorLabel, safeFloorWinPct, fadeBaseLine, gradedFloor, floorMissBy, gradedStraight, straightMissBy) => `
        <tr>
            <td><span style="color:var(--red); font-size:10px; font-weight:800;">${weekLabel}</span><br><strong>${cleanMatchup}</strong><br><span style="font-size:11px;">${statusLabel}</span></td>
            <td><span class="badge b-pass">${slotLabel}</span><br><small style="color:var(--text-3);">${isCore3 ? "3-PICK CORE" : "3-PICK FLEX"}</small></td>
            <td><strong style="color:var(--red);">${trapLabel}</strong><br><small style="color:var(--text-3);">Line ${fmtSigned(trapLine, 1)} · Proj ${trapProj} (${trapEvPct}%)</small></td>
            <td style="color:var(--cyan); font-weight:700;">${showBallsDeep ? `${fadeTeam} ${safeFloorLabel}<br><small style="color:var(--text-2);">Base ${fmtSigned(fadeBaseLine, 1)} · ${safeFloorWinPct}%</small>` : renderLockSpanHTML("Floor [LOCKED]")}</td>
            <td>${showBallsDeep ? renderGradeBadge(gradedFloor, floorMissBy) : renderLockSpanHTML("LOCKED")}</td>
            <td>${renderGradeBadge(gradedStraight, straightMissBy)}</td>
        </tr>
    `;

    const renderPlainGradeBadge = (res, missBy = 0) => {
        if (res === "HIT") return `<span class="badge b-smash">HIT</span>`;
        if (res === "BLUE_BALLS") return `<span class="badge b-blue">BB${missBy > 0 ? ` (-${missBy})` : ""}</span>`;
        if (res === "MISS") return `<span class="badge b-pass">MISS</span>`;
        if (res === "PUSH") return `<span class="badge b-muted">PUSH</span>`;
        return `<span class="badge b-cyan">PENDING</span>`;
    };

    const classifyDivergenceDriver = (entryObj, isSpreadFlag) => {
        if (isSpreadFlag) return { tag: "SPREAD_CAP", label: "SPREAD CAP" };
        const snap = (entryObj && entryObj.pre_kick_snapshot) || {};
        const env = snap.environmental_payload || (entryObj && entryObj.environmental_payload) || {};
        const homeSnapTel = (snap.team_telemetry && snap.team_telemetry.home) || {};
        const isDome = Boolean(env.is_dome);
        const wind = Number(env.wind_mph || 0);
        const gusts = Number(env.wind_gusts_mph || 0);
        const tempF = (env.temperature_f !== undefined && env.temperature_f !== null) ? Number(env.temperature_f) : 60;
        const rain = Number(env.rain || 0);
        const snow = Number(env.snowfall || 0);
        const badges = Array.isArray(env.weather_badges) ? env.weather_badges : [];
        const wxDrag = Math.abs(Number(homeSnapTel.weather_total_drag || 0));
        const hasWxBadge = badges.some(b => ["SNOW", "RAIN", "WIND", "FREEZE"].includes(String(b).toUpperCase()));
        const isWeatherDriven = Boolean(
            (entryObj && entryObj.late_weather_shift) ||
            (!isDome && (wind >= 12 || gusts >= 20 || tempF <= 40 || rain > 0 || snow > 0 || hasWxBadge || wxDrag >= 1.5))
        );
        return isWeatherDriven
            ? { tag: "WEATHER", label: "WEATHER" }
            : { tag: "TOTAL_CAP", label: "TOTAL CAP" };
    };

    const buildDivergenceRow = (archId, weekLabel, entryLeague, cleanMatchup, statusLabel, type, divTagLabel, pickLabel, vegasLine, baseOdds, fmtTipProj, divGapPts, tipWinPct, tipEvPct, fmtBdProj, bdWinPct, safeFloorLabel, safeFloorWinPct, gradedFloor, gradedTip, missByPts) => {
        const cleanFloorLbl = String(safeFloorLabel || "--").replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\uFE0F]/gu, "").replace(/\s{2,}/g, " ").trim();
        const tagClass = divTagLabel === "WEATHER" ? "b-cyan" : "b-gold";
        return `
            <tr class="clickable-row" title="Click to replay Pre-Kick 13-Module Receipt" onclick="window.openModuleDossier('ledger', '${archId}', event)">
                <td><span style="color:var(--gold); font-size:10px; font-weight:800;">${weekLabel}</span>${parseWeekNum(weekLabel) > 0 && parseWeekNum(weekLabel) < PROD_ENGINE_MIN_WEEK ? `<span class="beta-tag">BETA</span>` : ""}<br><strong>${cleanMatchup}</strong><br><span style="font-size:11px;">${statusLabel}</span></td>
                <td><span class="mono" style="font-size:10.5px; font-weight:800; color:var(--text-2);">${entryLeague}</span><br><span class="badge ${tagClass}" style="margin-top:3px;">${divTagLabel}</span></td>
                <td><strong>${pickLabel}</strong><br><small style="color:var(--text-3);">${type}</small></td>
                <td>${vegasLine} (${baseOdds > 0 ? "+" : ""}${baseOdds})</td>
                <td style="color:var(--gold);">Proj <strong>${fmtTipProj}</strong> (Gap ${divGapPts.toFixed(1)} pts)<br><small style="color:var(--text-2);">${tipWinPct}% · ${tipEvPct > 0 ? "+" : ""}${tipEvPct}%</small></td>
                <td>${showBallsDeep
                    ? `<span style="color:var(--cyan);">Proj <strong>${fmtBdProj}</strong> (${bdWinPct}%)<br><small style="color:var(--cyan);">${cleanFloorLbl} (${safeFloorWinPct}%) · ${gradedFloor || "--"}</small></span>`
                    : `<span onclick="window.unlockBallsDeepMode(event)" style="cursor:pointer; color:var(--gold); font-weight:700;">Balls Deep Locked</span>`
                }</td>
                <td>${renderPlainGradeBadge(gradedTip, missByPts)}</td>
            </tr>
        `;
    };

    const parseFinalScores = (entryObj, espnObj) => {
        if (espnObj && espnObj.state === "post" && !isNaN(espnObj.homeScore) && !isNaN(espnObj.awayScore)) {
            return { awayScore: Number(espnObj.awayScore), homeScore: Number(espnObj.homeScore) };
        }
        if (entryObj && typeof entryObj.final_score === "string") {
            const m = entryObj.final_score.match(/\s(\d+)\s*-\s*[A-Za-z0-9()]+\s+(\d+)/);
            if (m) return { awayScore: Number(m[1]), homeScore: Number(m[2]) };
        }
        return null;
    };

    const sortedArchiveIds = Object.keys(entriesMap).sort((a, b) => {
        const scoreEntry = (id, e) => {
            let s = 0;
            if (PERMANENT_LEDGER_ARCHIVE[id]) s += 200;
            const vNum = parseEngineVerNum(e.engine_version);
            if (vNum >= 241) s += 80;
            else if (vNum >= 239) s += 50;
            if (e.pre_kick_snapshot) s += 60;
            // Strongly prioritize clean canonical codes over legacy 4-letter ghosts
            if (!isLegacyGhostCode(e.away_team) && !isLegacyGhostCode(e.home_team)) s += 55;
            const sOdds = Math.abs(Number((e.spread_record && e.spread_record.odds) || -110));
            const tOdds = Math.abs(Number((e.total_record && e.total_record.odds) || -110));
            if (sOdds < 220 && tOdds < 220) s += 40;
            if (e.status === "FINAL") s += 25;
            if (e.home_full_name && e.away_full_name) s += 15;
            if (e.spread_record && e.spread_record.result_tip && e.spread_record.result_tip !== "PENDING") s += 15;
            if (id.startsWith("NFL_") || id.startsWith("NCAA_")) s += 10;
            return s;
        };
        return scoreEntry(b, entriesMap[b] || {}) - scoreEntry(a, entriesMap[a] || {});
    });

    // 1. Completed Archive Entries -> Scorecard Vaults
    sortedArchiveIds.forEach(archId => {
        const entry = entriesMap[archId];
        if (!entry) return;
        const entryLeague = entry.league || "NFL";
        const rawParts = String(entry.matchup || "").split("@").map(s => s.trim());
        const rawAway = entry.away_team || rawParts[0] || "";
        const rawHome = entry.home_team || rawParts[1] || "";
        const entryAwayCode = resolveCanonicalLedgerCode(rawAway, entry.away_full_name || "", rawHome);
        const entryHomeCode = resolveCanonicalLedgerCode(rawHome, entry.home_full_name || "", rawAway);
        const cleanMatchup = (entryAwayCode && entryHomeCode) ? `${entryAwayCode} @ ${entryHomeCode}` : cleanLabelCodes(entry.matchup || "");
        const weekLabel = inferFootballWeekLabel(entry, "Week 11");
        const rematchKey = `${entryLeague}_${cleanMatchup}_${weekLabel}`;
        const fullNameKey = (entry.away_full_name && entry.home_full_name)
            ? `${entryLeague}_FN_${normNameKey(entry.away_full_name)}__${normNameKey(entry.home_full_name)}_${weekLabel}`
            : null;
        if (!cleanMatchup || renderedMatchups.has(rematchKey) || (fullNameKey && renderedMatchups.has(fullNameKey))) return;
        if (!isRankedLedgerEntry(cleanMatchup, entryLeague, entry)) return;

        const espnMatch = getEspnScoreMatch(entryLeague, cleanMatchup, entry.away_full_name || '', entry.home_full_name || '');
        const parsedScores = parseFinalScores(entry, espnMatch);
        const isFinal = entry.status === "FINAL" || Boolean(espnMatch && espnMatch.state === "post");
        const isLiveArch = Boolean(!isFinal && espnMatch && espnMatch.state === "in");
        if (activeSlateMatchups.has(rematchKey) && !isFinal) return;

        const entryStage = classifyFootballEntryStage(entry, entryLeague, weekLabel);
        const hasGraded = entry.spread_record && ["HIT", "MISS", "BLUE_BALLS", "PUSH"].includes(entry.spread_record.result_tip);
        const commMsArch = entry.commence_time ? Date.parse(entry.commence_time) : NaN;
        const inActiveScopeEarly = matchesSelectedScope(weekLabel, entryStage, entry, entryLeague);
        if (!isFinal && !hasGraded) {
            // Render non-final archive entries (especially LIVE / IN_PLAY games that dropped off Odds API!) in Active Week table
            if (!inActiveScopeEarly) return;
            renderedMatchups.add(rematchKey);
            if (fullNameKey) renderedMatchups.add(fullNameKey);
            const kickedArch = !isNaN(commMsArch) && commMsArch <= Date.now();
            const isLockedArch = Boolean(entry.is_locked || isLiveArch || kickedArch || entry.status === "IN_PLAY");
            const sortKeyArch = isLiveArch ? 0 : (isLockedArch ? 1 : 2);
            [{ type: "SPREAD", rec: entry.spread_record }, { type: "TOTAL", rec: entry.total_record }]
                .filter(x => x.rec)
                .forEach(({ type, rec }) => {
                    const isSp = (type === "SPREAD");
                    const pLbl = cleanLabelCodes(rec.pick_label || rec.player || cleanMatchup);
                    const vLine = Number(rec.vegas_line !== undefined ? rec.vegas_line : (rec.vegas_closing_line || 0));
                    const bOdds = Number(rec.odds || -110);
                    const tProj = Number(rec.tip_proj !== undefined ? rec.tip_proj : vLine);
                    const tWin = Number(rec.tip_win_pct !== undefined ? rec.tip_win_pct : 50).toFixed(1);
                    const tEv = Number(rec.tip_ev_pct !== undefined ? rec.tip_ev_pct : 0);
                    const tier = (rec.tier_badge === "DIVERGENCE" || rec.divergence_quarantined) ? "DIVERGENCE" : (rec.tier_badge || getTierFromEv(tEv));
                    const bdProj = Number(rec.bd_proj !== undefined ? rec.bd_proj : (rec.balls_deep_proj !== undefined ? rec.balls_deep_proj : tProj));
                    const bdWin = Number(rec.bd_win_pct !== undefined ? rec.bd_win_pct : (rec.balls_deep_win_pct !== undefined ? rec.balls_deep_win_pct : tWin)).toFixed(1);
                    const bdEv = Number(rec.bd_ev_pct !== undefined ? rec.bd_ev_pct : (rec.balls_deep_ev_pct !== undefined ? rec.balls_deep_ev_pct : tEv));
                    const pickTeamClean = cleanTeamCode(rec.pick_team || "");
                    const isHomeSp = isSp && ((pickTeamClean && pickTeamClean === entryHomeCode) || pLbl.startsWith(`${entryHomeCode} `));
                    const rowStLabel = isLiveArch
                        ? renderLiveScorePillHTML(espnMatch, { marketType: isSp ? "spread" : "total", isHomePick: isHomeSp, vegasLine: vLine, projLine: tProj, isUnder: (!isSp && tProj < vLine), sport: "football" }, true)
                        : (isLockedArch
                            ? `<span style="color:var(--gold); font-weight:700;">IN-PLAY (${espnMatch ? espnMatch.scoreStr : "LOCKED"})</span>`
                            : `<span style="color:var(--text-3);">${formatKickoffShort(entry.commence_time)}</span>`);
                    const sfLbl = rec.key_alt_label || rec.safe_total_label || rec.safe_floor_label || "--";
                    const sfWin = Number(rec.key_alt_win_pct || rec.safe_total_win_pct || rec.safe_floor_win_pct || 75.0);
                    const ceilLbl = rec.bd_alt_label || "--";
                    const ceilEv = Number(rec.bd_alt_ev_pct || 0);
                    const rHTML = buildStandardRow(
                        archId, weekLabel, cleanMatchup, rowStLabel, type, rec.flagship_slot || "",
                        pLbl, tier, vLine, bOdds, getTierColor(tier),
                        isSp ? fmtSigned(tProj, 1) : tProj.toFixed(1), tWin, tEv.toFixed(1),
                        getTierColor(getTierFromEv(bdEv)), isSp ? fmtSigned(bdProj, 1) : bdProj.toFixed(1), bdWin, bdEv.toFixed(1),
                        sfLbl, sfWin, ceilLbl, ceilEv, "PENDING", 0
                    );
                    upcomingRowsArr.push({ sortOrderKey: sortKeyArch, commMs: isNaN(commMsArch) ? 9e15 : commMsArch, rowHTML: rHTML });
                });
            return;
        }

        renderedMatchups.add(rematchKey);
        if (fullNameKey) renderedMatchups.add(fullNameKey);
        const wkNum = parseWeekNum(weekLabel);
        const isProdEra = (wkNum >= PROD_ENGINE_MIN_WEEK);
        stageCounts.ALL += 1;
        if (stageCounts[entryStage] !== undefined) stageCounts[entryStage] += 1;
        const inActiveScope = matchesSelectedScope(weekLabel, entryStage, entry, entryLeague);
        const scoreDisplay = entry.final_score || (espnMatch ? espnMatch.scoreStr : "FINAL");
        const statusLabel = `<span style="color:var(--emerald); font-weight:700;">${scoreDisplay}</span>`;

        // Grenades Dodged Audit (scoped to active view)
        if (inActiveScope && entry.trap_avoided) {
            buckets.champagne_room.total += 1;
            buckets.champagne_room.dodged += 1;
            vaultRows.grenades_dodged.push(`
                <tr>
                    <td><span style="color:var(--gold); font-size:10px; font-weight:800;">${weekLabel}</span><br><strong>${cleanMatchup}</strong><br>${statusLabel}</td>
                    <td><span class="badge b-pass">PASS TRAP</span></td>
                    <td style="color:var(--red);"><strong>${cleanLabelCodes(entry.trap_pick_label || `${cleanMatchup} Trap`)}</strong></td>
                    <td>${entry.trap_vegas_line !== undefined ? entry.trap_vegas_line : "--"} (-110)</td>
                    <td style="color:var(--red);">Proj ${entry.trap_tip_proj !== undefined ? entry.trap_tip_proj : "--"} (${entry.trap_tip_ev_pct !== undefined ? entry.trap_tip_ev_pct + "%" : "≤-19%"})</td>
                    <td style="color:var(--emerald);">${cleanLabelCodes((entry.spread_record && entry.spread_record.pick_label) || "Counter-Strike Fade")}</td>
                    <td><span class="badge b-smash">DODGED</span></td>
                </tr>
            `);
        } else if (inActiveScope && isFinal && entry.spread_record) {
            const sr = entry.spread_record;
            const fadeWinProb = Number(sr.tip_win_pct !== undefined ? sr.tip_win_pct : 50) / 100.0;
            const oppWinProb = Math.max(0.01, Math.min(0.99, 1.0 - fadeWinProb));
            const derivedTrapEv = Number((((oppWinProb * (100.0 / 110.0)) - (1.0 - oppWinProb)) * 100.0).toFixed(2));
            const trapEvNum = (entry.porkys_record && entry.porkys_record.trap_ev_pct !== undefined) ? Number(entry.porkys_record.trap_ev_pct) : derivedTrapEv;

            if (trapEvNum <= PASS_EV_CUTOFF) {
                const fadeLineNum = Number(sr.vegas_line !== undefined ? sr.vegas_line : (sr.vegas_closing_line || 0));
                const fadeTeamClean = cleanTeamCode(sr.pick_team || "");
                const fadeIsHome = (fadeTeamClean && fadeTeamClean === entryHomeCode) || cleanLabelCodes(sr.pick_label || "").startsWith(`${entryHomeCode} `);
                const trapTeamCode = fadeIsHome ? entryAwayCode : entryHomeCode;
                const trapLineNum = -fadeLineNum;
                let trapOutcome = null;
                if (parsedScores) trapOutcome = gradeSpreadPick(!fadeIsHome, trapLineNum, parsedScores.homeScore, parsedScores.awayScore).outcome;
                else if (sr.result_tip && sr.result_tip !== "PENDING") trapOutcome = (sr.result_tip === "HIT" || sr.result_tip === "PUSH") ? "MISS" : "HIT";

                if (trapOutcome) {
                    buckets.champagne_room.total += 1;
                    if (trapOutcome !== "HIT") {
                        buckets.champagne_room.dodged += 1;
                        vaultRows.grenades_dodged.push(`
                            <tr>
                                <td><span style="color:var(--gold); font-size:10px; font-weight:800;">${weekLabel}</span><br><strong>${cleanMatchup}</strong><br>${statusLabel}</td>
                                <td><span class="badge b-pass">PASS TRAP</span></td>
                                <td style="color:var(--red);"><strong>${trapTeamCode} ${fmtSigned(trapLineNum, 1)}</strong></td>
                                <td>${fmtSigned(trapLineNum, 1)} (-110)</td>
                                <td style="color:var(--red);">${trapEvNum}% EV</td>
                                <td style="color:var(--emerald);">${cleanLabelCodes(sr.pick_label || fadeTeamClean)}</td>
                                <td><span class="badge b-smash">DODGED</span></td>
                            </tr>
                        `);
                    }
                }
            }
        }

        // Porky's Audit (scoped to active view)
        if (inActiveScope && entry.porkys_record && !recordedPorkysMatchups.has(rematchKey)) {
            recordedPorkysMatchups.add(rematchKey);
            const pr = entry.porkys_record;
            const pSlot = pr.porkys_slot || "DAY-SHIFT TRAP #1";
            const isCore3 = pr.is_core_three !== undefined ? Boolean(pr.is_core_three) : pSlot.toUpperCase().includes("DAY-SHIFT");
            const pFadeTeam = cleanTeamCode(pr.fade_team || entryHomeCode);
            const isHomeFade = (pFadeTeam === entryHomeCode);
            const pFadeLine = Number(pr.fade_line || 0);
            const pFloorHook = pr.safe_floor_hook !== undefined ? Number(pr.safe_floor_hook) : snapToHalfPointHook(pFadeLine, +3.5);
            const pFloorLabel = pr.safe_floor_label || `Alt ${fmtSigned(pFloorHook, 1)} (-185)`;
            let pFloorRes = pr.result_floor || "PENDING", pFloorMiss = Number(pr.floor_miss_by || 0);
            let pStraightRes = pr.result_straight || "PENDING", pStraightMiss = Number(pr.straight_miss_by || 0);

            if (parsedScores && (pFloorRes === "PENDING" || pStraightRes === "PENDING")) {
                const fl = gradeSpreadPick(isHomeFade, pFloorHook, parsedScores.homeScore, parsedScores.awayScore);
                const st = gradeSpreadPick(isHomeFade, pFadeLine, parsedScores.homeScore, parsedScores.awayScore);
                if (pFloorRes === "PENDING") { pFloorRes = fl.outcome; pFloorMiss = fl.missBy; }
                if (pStraightRes === "PENDING") { pStraightRes = st.outcome; pStraightMiss = st.missBy; }
            }

            const pRow = buildPorkysRow(
                weekLabel, cleanMatchup, statusLabel, pSlot, isCore3,
                cleanLabelCodes(pr.trap_label || `${cleanMatchup} Trap`),
                pr.trap_line !== undefined ? pr.trap_line : -pFadeLine,
                pr.trap_proj !== undefined ? pr.trap_proj : "--",
                pr.trap_ev_pct !== undefined ? pr.trap_ev_pct : "--",
                pFadeTeam, pFloorLabel, pr.safe_floor_win_pct || 85.0, pFadeLine,
                pFloorRes, pFloorMiss, pStraightRes, pStraightMiss
            );
            const pWk = ensureWeekPorkysBucket(weekLabel);
            if (["HIT", "MISS", "BLUE_BALLS"].includes(pFloorRes)) {
                tally("porkys_5pack", pFloorRes);
                tally(isCore3 ? "porkys_core3" : "porkys_flex2", pFloorRes);
                tallyObj(pWk, pFloorRes);
                tallyObj(isCore3 ? pWk.core3 : pWk.flex2, pFloorRes);
            }
            if (isCore3) pWk.coreLegs.push({ outcome: pFloorRes });
            else pWk.flexLegs.push({ outcome: pFloorRes });
            pWk.rows.push(pRow);
            vaultRows.porkys_5pack.push({ weekLabel, rowHTML: pRow });
        }

        // Straight-Up Moneyline (ML) Winners & Outright Dog Upsets Audit (explicit ml_record or retroactive from spread_record)
        let mlRec = entry.ml_record || null;
        if (!mlRec && entry.spread_record && entry.spread_record.tip_proj !== undefined) {
            const sr = entry.spread_record;
            const srTeam = cleanTeamCode(sr.pick_team || "");
            const srIsHome = (srTeam && srTeam === entryHomeCode) || cleanLabelCodes(sr.pick_label || "").startsWith(`${entryHomeCode} `);
            const srTipProj = Number(sr.tip_proj || 0);
            const srLine = Number(sr.vegas_line !== undefined ? sr.vegas_line : (sr.vegas_closing_line || 0));
            const fairHome = srIsHome ? srTipProj : -srTipProj;
            const vegasHome = srIsHome ? srLine : -srLine;
            const pickHomeMl = (fairHome <= 0);
            const mlTeam = pickHomeMl ? entryHomeCode : entryAwayCode;
            const isDogMl = Boolean((vegasHome > 0) ? pickHomeMl : (vegasHome < 0 ? !pickHomeMl : false));
            const lgEng = (typeof getLeagueEngine === "function") ? getLeagueEngine(entryLeague) : null;
            const mlProb = lgEng && entryLeague === "NCAA" ? lgEng.winProb(Math.abs(fairHome)) : calcPointGapWinProb(Math.abs(fairHome));
            mlRec = {
                pick_label: `${mlTeam} ML`,
                pick_team: mlTeam,
                ml_odds: null,
                is_underdog: isDogMl,
                is_upset_pick: isDogMl,
                tip_win_pct: Number((mlProb * 100.0).toFixed(1)),
                tip_ev_pct: 0.0,
                result_tip: "PENDING"
            };
        }
        if (mlRec) {
            const mlTeam = cleanTeamCode(mlRec.pick_team || entryHomeCode);
            let mlOutcome = mlRec.result_tip || "PENDING";
            if (parsedScores && (mlOutcome === "PENDING" || !mlOutcome)) {
                if (parsedScores.homeScore === parsedScores.awayScore) mlOutcome = "PUSH";
                else {
                    const actualWinner = (parsedScores.homeScore > parsedScores.awayScore) ? entryHomeCode : entryAwayCode;
                    mlOutcome = (mlTeam === actualWinner) ? "HIT" : "MISS";
                }
            }
            if (mlOutcome === "HIT" || mlOutcome === "MISS") {
                const isRawDog = Boolean(
                    mlRec.is_underdog ||
                    mlRec.is_upset_pick ||
                    (mlRec.ml_odds !== null && mlRec.ml_odds !== undefined && Number(mlRec.ml_odds) > 0)
                );
                if (isProdEra) {
                    const lgBucket = prodOverallByLeague[entryLeague === "NCAA" ? "NCAA" : "NFL"];
                    tallyObj(prodOverall.ml, mlOutcome);
                    tallyObj(lgBucket.ml, mlOutcome);
                    if (isRawDog) {
                        tallyObj(prodOverall.mlUpsets, mlOutcome);
                        tallyObj(lgBucket.mlUpsets, mlOutcome);
                    }
                }
                if (matchesStageTab(entryStage) && (isProdEra || entryStage === "BOWLS_CFP" || entryStage === "PLAYOFFS")) {
                    tallyObj(stageOverall.ml, mlOutcome);
                    if (isRawDog) tallyObj(stageOverall.mlUpsets, mlOutcome);
                }
                if (!inActiveScope) {
                    // Already tallied into persistent W14+ overall strip; skip current-scope vault row
                } else {
                tally("ml_winners", mlOutcome);
                if (isRawDog) tally("ml_upsets", mlOutcome);
                const oddsText = (mlRec.ml_odds !== null && mlRec.ml_odds !== undefined)
                    ? `${Number(mlRec.ml_odds) > 0 ? "+" : ""}${mlRec.ml_odds}`
                    : (isRawDog ? "Vegas Dog" : "Vegas Fav");
                const mlConvClean = stripUiEmojis(mlRec.conv_label || "");
                const upsetPill = mlRec.is_gold_mine
                    ? (showBallsDeep ? renderGoldMineBadgeHTML({ propKey: `ldg_ml_${archId}`, isGoldMine: true, goldMineTier: mlRec.gold_mine_tier || "GOLD_MINE_PLAYOFF_RAW_DOG", goldMineLabel: mlRec.gold_mine_label || mlConvClean, goldMineMeta: mlRec.gold_mine_meta }, true) : renderLockSpanHTML("Gold Mine [LOCKED]"))
                    : (mlRec.is_diamond
                        ? (showBallsDeep ? `<span class="badge b-diamond">${mlConvClean || "BLUE MOON RAW DOG"}</span>` : renderLockSpanHTML("Blue Moon [LOCKED]"))
                    : (isRawDog
                        ? (showBallsDeep ? `<span class="badge b-gold">${mlConvClean || "RAW DOG"}</span>` : renderLockSpanHTML("Raw Dog [LOCKED]"))
                        : (mlRec.is_fav_anchor ? renderAnchorBadgeHTML(true, mlRec.anchor_vehicles, true) : `<span class="badge b-muted">FAV</span>`)));
                vaultRows.ml_winners.push(`
                    <tr class="clickable-row" title="Click to replay Pre-Kick 13-Module Receipt" onclick="window.openModuleDossier('ledger', '${archId}', event)">
                        <td><span style="color:var(--gold); font-size:10px; font-weight:800;">${weekLabel}</span><br><strong>${cleanMatchup}</strong><br>${statusLabel}</td>
                        <td>${upsetPill}</td>
                        <td><strong>${mlTeam} ML</strong></td>
                        <td>${oddsText}</td>
                        <td>Win ${Number(mlRec.tip_win_pct || 50).toFixed(1)}%</td>
                        <td>${mlOutcome === "HIT" ? `<span class="badge b-smash">WIN</span>` : `<span class="badge b-pass">LOSS</span>`}</td>
                    </tr>
                `);
                }
            }
        }

        // Spread + Total Records
        [{ type: "SPREAD", rec: entry.spread_record }, { type: "TOTAL", rec: entry.total_record }]
            .filter(x => x.rec)
            .forEach(({ type, rec }) => {
                const isSpread = (type === "SPREAD");
                const pickLabel = cleanLabelCodes(rec.pick_label || rec.player || cleanMatchup);
                const vegasLine = Number(rec.vegas_line !== undefined ? rec.vegas_line : (rec.vegas_closing_line !== undefined ? rec.vegas_closing_line : 0));
                const baseOdds = Number(rec.odds || -110);
                const tipProj = Number(rec.tip_proj !== undefined ? rec.tip_proj : vegasLine);
                const tipWinPct = Number(rec.tip_win_pct !== undefined ? rec.tip_win_pct : 50);
                const tipEvPct = Number(rec.tip_ev_pct !== undefined ? rec.tip_ev_pct : 0);
                const rawLedgerBadge = rec.tier_badge || rec.tip_badge || "";
                const ledgerTier = (rawLedgerBadge === "DIVERGENCE" || rec.divergence_quarantined)
                    ? "DIVERGENCE"
                    : (rawLedgerBadge === "SMASH"
                        ? "SMASH"
                        : (rawLedgerBadge === "TOO_CLOSE" ? "TOO_CLOSE" : getTierFromEv(tipEvPct)));
                const tipColor = getTierColor(ledgerTier);

                const archEng = (typeof getLeagueEngine === "function") ? getLeagueEngine(entryLeague) : null;
                const archWinProb = (gap) => !archEng ? calcPointGapWinProb(gap) : (!isSpread && archEng.totalWinProb ? archEng.totalWinProb(gap) : archEng.winProb(gap));

                let bdProj = Number(rec.bd_proj !== undefined ? rec.bd_proj : (rec.balls_deep_proj !== undefined ? rec.balls_deep_proj : tipProj));
                const tipDirChar = !isSpread ? (tipProj < vegasLine ? "U" : "O") : "";
                if (isSpread && (vegasLine - tipProj) >= 0 && (vegasLine - bdProj) < 0) {
                    bdProj = Number((vegasLine - Math.min(0.25, Math.abs(vegasLine - tipProj))).toFixed(2));
                } else if (!isSpread) {
                    if (tipDirChar === "U" && bdProj >= vegasLine) bdProj = Number((vegasLine - 0.2).toFixed(1));
                    if (tipDirChar === "O" && bdProj <= vegasLine) bdProj = Number((vegasLine + 0.2).toFixed(1));
                }
                const isUnderSafe = (tipDirChar === "U");
                const archBdProbRaw = isSpread ? archWinProb(vegasLine - bdProj) : Math.max(0.50, archWinProb(Math.abs(bdProj - vegasLine)));
                const bdWinPct = Number((archBdProbRaw * 100.0).toFixed(1));
                const bdEvPct = Number(calcExpectedValueAndKelly(archBdProbRaw, isSpread ? baseOdds : -110).evPercentage.toFixed(1));
                const bdColor = getTierColor(getTierFromEv(bdEvPct));

                const pickTeamClean = cleanTeamCode(rec.pick_team || "");
                const isHomeSpreadPick = isSpread && ((pickTeamClean && pickTeamClean === entryHomeCode) || pickLabel.startsWith(`${entryHomeCode} `));
                const keyAltFallback = isSpread
                    ? (archEng && entryLeague === "NCAA" ? archEng.keyAlt(vegasLine, bdProj, baseOdds) : calcKeyNumberAltSpreadSafe(vegasLine, bdProj, baseOdds))
                    : null;

                const defaultFloorHook = isSpread
                    ? keyAltFallback.altLine
                    : (rec.safe_total_line !== undefined && rec.safe_total_line !== null ? Number(rec.safe_total_line) : (isUnderSafe ? Math.floor(vegasLine + 4) + 0.5 : Math.floor(vegasLine - 4) + 0.5));
                const defaultCeilHook = isSpread
                    ? snapToHalfPointHook(vegasLine, -3.0)
                    : (isUnderSafe ? Math.floor(vegasLine - 3) + 0.5 : Math.floor(vegasLine + 3) + 0.5);

                const wongSubStr = (isSpread && keyAltFallback && keyAltFallback.tier2Line !== null)
                    ? ` · Wong ${fmtSigned(keyAltFallback.tier2Line, 1)}` : "";
                const safeFloorLabel = isSpread ? `${keyAltFallback.altStr}${wongSubStr}` : (rec.safe_total_label || rec.safe_floor_label || `Alt ${tipDirChar} ${defaultFloorHook.toFixed(1)} (-175)`);
                const safeFloorWinPct = isSpread ? keyAltFallback.altProbPct : (rec.safe_total_win_pct || rec.safe_floor_win_pct || 75.0);
                const bdAltLabel = isSpread
                    ? (rec.bd_alt_label || `Alt ${fmtSigned(defaultCeilHook, 1)} (+145)`)
                    : `Alt ${tipDirChar} ${defaultCeilHook.toFixed(1)} (+155)`;
                const ceilGap = isSpread ? (defaultCeilHook - bdProj) : (isUnderSafe ? (defaultCeilHook - bdProj) : (bdProj - defaultCeilHook));
                const bdAltEvPct = Number(calcExpectedValueAndKelly(archWinProb(ceilGap), isSpread ? 145 : 155).evPercentage.toFixed(1));
                const slot = rec.flagship_slot || "";

                let gradedTip = rec.result_tip || "PENDING";
                let gradedBd = rec.result_bd || rec.result_balls_deep || gradedTip;
                let missByPts = Number(rec.miss_by_pts || 0);
                let gradedFloor = rec.result_key_alt || rec.result_safe_total || rec.result_floor || "";
                let floorMissBy = 0;
                let gradedCeiling = rec.result_ceiling || "";
                let ceilingMissBy = 0;
                let gradedWong = "";

                if (parsedScores) {
                    const { homeScore, awayScore } = parsedScores;
                    const liveTip = isSpread ? gradeSpreadPick(isHomeSpreadPick, vegasLine, homeScore, awayScore) : gradeTotalByDirection(tipDirChar, vegasLine, homeScore, awayScore);
                    const liveFloor = isSpread ? gradeSpreadPick(isHomeSpreadPick, defaultFloorHook, homeScore, awayScore) : gradeTotalByDirection(tipDirChar, defaultFloorHook, homeScore, awayScore);
                    const liveCeil = isSpread ? gradeSpreadPick(isHomeSpreadPick, defaultCeilHook, homeScore, awayScore) : gradeTotalByDirection(tipDirChar, defaultCeilHook, homeScore, awayScore);
                    if (gradedTip === "PENDING" || (gradedTip === "MISS" && missByPts === 0)) { gradedTip = liveTip.outcome; missByPts = liveTip.missBy; }
                    if (gradedBd === "PENDING") gradedBd = liveTip.outcome;
                    gradedFloor = liveFloor.outcome; floorMissBy = liveFloor.missBy;
                    gradedCeiling = liveCeil.outcome; ceilingMissBy = liveCeil.missBy;
                    if (isSpread && keyAltFallback && keyAltFallback.tier2Line !== null) {
                        gradedWong = gradeSpreadPick(isHomeSpreadPick, keyAltFallback.tier2Line, homeScore, awayScore).outcome;
                    }
                } else {
                    if (!gradedFloor) gradedFloor = (gradedTip === "HIT" || gradedTip === "BLUE_BALLS") ? "HIT" : "MISS";
                    if (!gradedCeiling) gradedCeiling = (gradedTip === "HIT") ? "HIT" : "MISS";
                }

                const fmtTipProj = isSpread ? fmtSigned(tipProj, 1) : tipProj.toFixed(1);
                const fmtBdProj = isSpread ? fmtSigned(bdProj, 1) : bdProj.toFixed(1);
                const v252ConvClean = stripUiEmojis(rec.conv_label || "");
                const v252RowBadge = rec.is_apex_stack
                    ? renderApexStackBadgeHTML({ propKey: `ldg_ax_${type}_${archId}`, isApexStack: true, apexTier: rec.apex_tier || rec.conv_tier, apexLabel: rec.apex_label || v252ConvClean, apexMeta: rec.apex_meta }, true)
                    : (rec.is_gold_mine
                        ? renderGoldMineBadgeHTML({ propKey: `ldg_${type}_${archId}`, isGoldMine: true, goldMineTier: rec.gold_mine_tier || rec.conv_tier, goldMineLabel: rec.gold_mine_label || v252ConvClean, goldMineMeta: rec.gold_mine_meta }, true)
                        : (rec.is_diamond
                            ? `<span class="badge b-diamond">${v252ConvClean || "BLUE MOON"}</span>`
                            : ((ledgerTier === "SMASH" && v252ConvClean) ? `<span class="badge b-smash">${v252ConvClean}</span>` : "")));
                const rowHTML = buildStandardRow(
                    archId, weekLabel, cleanMatchup, statusLabel, type, slot, pickLabel, ledgerTier,
                    vegasLine, baseOdds, tipColor, fmtTipProj, tipWinPct, tipEvPct,
                    bdColor, fmtBdProj, bdWinPct, bdEvPct, safeFloorLabel, safeFloorWinPct,
                    bdAltLabel, bdAltEvPct, gradedTip, missByPts, v252RowBadge
                );

                const isTease = (ledgerTier === "TOO_CLOSE");
                const isDivergence = (ledgerTier === "DIVERGENCE");
                const isPass = (ledgerTier === "PASS");
                const isQuarantined = (isTease || isDivergence || isPass);

                if (["HIT", "MISS", "BLUE_BALLS", "PUSH"].includes(gradedTip)) {
                    // Always keep persistent W14+ Production Engine Overall Strip synced strictly with actionable SMASH grades (Teases, Divergences & PASS quarantined out)
                    if (isProdEra && !isQuarantined) {
                        const lgBucket = prodOverallByLeague[entryLeague === "NCAA" ? "NCAA" : "NFL"];
                        if (isSpread) {
                            if (gradedTip !== "PUSH") {
                                tallyObj(prodOverall.spread, gradedTip);
                                tallyObj(lgBucket.spread, gradedTip);
                            }
                            if (gradedFloor && gradedFloor !== "PUSH") {
                                tallyObj(prodOverall.keyAlt, gradedFloor);
                                tallyObj(lgBucket.keyAlt, gradedFloor);
                            }
                        } else {
                            if (gradedTip !== "PUSH") {
                                tallyObj(prodOverall.total, gradedTip);
                                tallyObj(lgBucket.total, gradedTip);
                            }
                            if (gradedFloor && gradedFloor !== "PUSH") {
                                tallyObj(prodOverall.safeTotal, gradedFloor);
                                tallyObj(lgBucket.safeTotal, gradedFloor);
                            }
                        }
                    }
                    if (matchesStageTab(entryStage) && !isQuarantined && (isProdEra || entryStage === "BOWLS_CFP" || entryStage === "PLAYOFFS")) {
                        if (isSpread) {
                            if (gradedTip !== "PUSH") tallyObj(stageOverall.spread, gradedTip);
                            if (gradedFloor && gradedFloor !== "PUSH") tallyObj(stageOverall.keyAlt, gradedFloor);
                        } else {
                            if (gradedTip !== "PUSH") tallyObj(stageOverall.total, gradedTip);
                            if (gradedFloor && gradedFloor !== "PUSH") tallyObj(stageOverall.safeTotal, gradedFloor);
                        }
                    }
                    if (!inActiveScope) return;
                    if (!isQuarantined) {
                        if (gradedTip !== "PUSH") {
                            tally("tip_all", gradedTip);
                            tally("balls_deep_all", gradedBd);
                            tally("safe_floors", gradedFloor);
                            tally("ceilings", gradedCeiling);
                            if (gradedWong && gradedWong !== "PUSH") tally("wong_teasers", gradedWong);
                            const tipOddsUse = (Math.abs(baseOdds) >= 100 && Math.abs(baseOdds) < 220) ? baseOdds : -110;
                            const floorOddsUse = isSpread
                                ? Number(rec.key_alt_odds || (keyAltFallback && keyAltFallback.altOdds) || parseAltOddsFromLabel(safeFloorLabel, -185))
                                : Number(rec.safe_total_odds || parseAltOddsFromLabel(safeFloorLabel, -175));
                            fbTipNetUnits += calcFlatUnitProfit(gradedTip, tipOddsUse);
                            fbFloorNetUnits += calcFlatUnitProfit(gradedFloor, floorOddsUse);
                        }
                        vaultRows.tip_vs_bd.push(rowHTML);
                        vaultRows.floors_ceilings.push(buildFloorCeilingRow(
                            weekLabel, cleanMatchup, statusLabel, type, pickLabel, vegasLine,
                            safeFloorLabel, safeFloorWinPct, gradedFloor, floorMissBy,
                            bdAltLabel, bdAltEvPct, gradedCeiling, ceilingMissBy
                        ));
                    }
                    if (slot) {
                        if (gradedTip !== "PUSH") {
                            tally("flagship_5pack", gradedTip);
                            if (slot.includes("MÉNAGE")) tally("menage_a_trois", gradedTip);
                        }
                        const wkObj = ensureWeekFivePackBucket(weekLabel);
                        if (gradedTip !== "PUSH") {
                            tallyObj(wkObj, gradedTip);
                            if (slot.includes("MÉNAGE")) tallyObj(wkObj.menage, gradedTip);
                        }
                        wkObj.rows.push(rowHTML);
                        vaultRows.flagship_5pack.push({ weekLabel, rowHTML });
                    }
                    if (ledgerTier === "SMASH") {
                        if (gradedTip !== "PUSH") {
                            tally("overall_smash", gradedTip);
                            tally(isSpread ? "spread_smash" : "total_smash", gradedTip);
                        }
                        if (gradedFloor && gradedFloor !== "PUSH") tally("smash_key_exec", gradedFloor);
                        vaultRows.overall_smash.push(rowHTML);
                    } else if (ledgerTier === "TOO_CLOSE") {
                        if (gradedTip !== "PUSH") tally("all_tease", gradedTip);
                        vaultRows.all_tease.push(rowHTML);
                    } else if (ledgerTier === "DIVERGENCE") {
                        if (gradedTip !== "PUSH") {
                            tally("divergences", gradedTip);
                            tally(isSpread ? "spread_div" : "total_div", gradedTip);
                            if (gradedFloor && gradedFloor !== "PUSH") tally("div_safe_floors", gradedFloor);
                        }
                        const divDriver = classifyDivergenceDriver(entry, isSpread);
                        const divGapPts = Number(Math.abs(vegasLine - tipProj).toFixed(1));
                        const divRowHTML = buildDivergenceRow(
                            archId, weekLabel, entryLeague, cleanMatchup, statusLabel, type, divDriver.label,
                            pickLabel, vegasLine, baseOdds, fmtTipProj, divGapPts, tipWinPct, tipEvPct,
                            fmtBdProj, bdWinPct, safeFloorLabel, safeFloorWinPct, gradedFloor, gradedTip, missByPts
                        );
                        vaultRows.divergences.push({
                            weekLabel,
                            league: entryLeague,
                            market: type,
                            tag: divDriver.tag,
                            outcome: gradedTip,
                            floorOutcome: gradedFloor,
                            searchText: `${weekLabel} ${entryLeague} ${cleanMatchup} ${pickLabel} ${type} ${divDriver.label}`.toLowerCase(),
                            rowHTML: divRowHTML
                        });
                    }
                } else if (inActiveScope) {
                    upcomingRowsArr.push({ sortOrderKey: 2, commMs: isNaN(commMsArch) ? 9e15 : commMsArch, rowHTML });
                }
            });
    });

    // 2. Current-Week Active / In-Play Slate Rows
    AppState.processedGames.filter(g => g.isCurrentWeek || selectedStage === "BOWLS_CFP" || selectedStage === "PLAYOFFS").forEach(g => {
        const weekLabel = g.weekLabel || activeWeekLabel;
        const gStage = classifyFootballEntryStage(g, g.league, weekLabel);
        if (!matchesSelectedScope(weekLabel, gStage)) return;
        const currKey = `${g.league}_${g.matchup}_${weekLabel}`;
        if (renderedMatchups.has(currKey)) return;
        if (!isRankedLedgerEntry(g.matchup, g.league)) return;
        renderedMatchups.add(currKey);

        const espnMatch = getEspnScoreMatch(g.league, g.matchup, g.awayFullName, g.homeFullName);
        const commMsG = g.commenceTime ? Date.parse(g.commenceTime) : NaN;
        const kickedOff = !isNaN(commMsG) ? (commMsG <= Date.now()) : false;
        const isFinal = Boolean(espnMatch && espnMatch.state === "post");
        const isLiveG = Boolean(!isFinal && espnMatch && espnMatch.state === "in");
        const isLocked = isFinal || kickedOff || isLiveG;
        const sortKeyG = isLiveG ? 0 : (isLocked ? 1 : 2);

        const gSpreads = AppState.processedProps.filter(p => p.gameId === g.gameId && p.marketType === "spread").sort(compareModelSideFirst);
        const gTotals = AppState.processedProps.filter(p => p.gameId === g.gameId && p.marketType === "total");
        [gSpreads[0], gTotals[0]].filter(Boolean).forEach(p => {
            const isSpread = p.marketType === "spread";
            const ledgerTier = p.gatekeeperBlocked ? "PASS" : (p.divergenceQuarantined ? "DIVERGENCE" : (p.tipBadge || getTierFromEv(p.tipEvPct)));
            const fmtTip = isSpread ? fmtSigned(p.tipProjectedMean, 1) : Number(p.tipProjectedMean).toFixed(1);
            const fmtBd = isSpread ? fmtSigned(p.bdProjectedMean, 1) : Number(p.bdProjectedMean).toFixed(1);
            const rowStatusLabel = isFinal
                ? `<span style="color:var(--emerald); font-weight:700;">FINAL (${espnMatch.scoreStr})</span>`
                : (isLiveG
                    ? renderLiveScorePillHTML(espnMatch, pickToLiveOpts(p, "football"), true)
                    : (isLocked
                        ? `<span style="color:var(--gold); font-weight:700;">IN-PLAY (${espnMatch ? espnMatch.scoreStr : "LOCKED"})</span>`
                        : `<span style="color:var(--text-3);">${g.kickoffShort}</span>`));
            let gradedTip = "PENDING", missBy = 0;
            if (isFinal && espnMatch) {
                const res = isSpread
                    ? gradeSpreadPick(p.isHomeSpread, p.baseLine, espnMatch.homeScore, espnMatch.awayScore)
                    : gradeTotalByDirection(p.tipProjectedMean < p.baseLine ? "U" : "O", p.baseLine, espnMatch.homeScore, espnMatch.awayScore);
                gradedTip = res.outcome; missBy = res.missBy;
            }
            const rHTML = buildStandardRow(
                g.gameId, weekLabel, g.matchup, rowStatusLabel, isSpread ? "SPREAD" : "TOTAL", p.flagshipSlot,
                p.shortTitle, ledgerTier, p.baseLine, p.baseOdds, getTierColor(ledgerTier),
                fmtTip, p.tipModelPct.toFixed(1), p.tipEvPct.toFixed(1),
                getTierColor(getTierFromEv(p.bdEvPct)), fmtBd, p.bdModelPct.toFixed(1), p.bdEvPct.toFixed(1),
                p.safeFloorLabel, p.safeFloorWinPct, p.bdAltLabel, p.bdAltEvPct, gradedTip, missBy
            );
            upcomingRowsArr.push({ sortOrderKey: sortKeyG, commMs: isNaN(commMsG) ? 9e15 : commMsG, rowHTML: rHTML });
        });
    });

    const fmtBucketObj = (b) => {
        if (!b || !b.total) return "0W - 0L - 0BB (0.0%)";
        const pct = ((b.hits / b.total) * 100).toFixed(1);
        return `${b.hits}W - ${b.misses}L - <span style="color:var(--blue);">${b.blueBalls}BB</span> (${pct}%)`;
    };
    const fmtBucket = (k) => fmtBucketObj(buckets[k]);

    const fivePackWeeks = Object.keys(fivePackByWeek).sort((a, b) => (parseInt(b.replace(/\D/g, ""), 10) || 0) - (parseInt(a.replace(/\D/g, ""), 10) || 0));
    if (AppState.selectedFivePackWeek !== "ALL" && !fivePackByWeek[AppState.selectedFivePackWeek]) AppState.selectedFivePackWeek = "ALL";
    const activeFpBucket = AppState.selectedFivePackWeek === "ALL" ? buckets.flagship_5pack : fivePackByWeek[AppState.selectedFivePackWeek];
    const activeMenageBucket = AppState.selectedFivePackWeek === "ALL" ? buckets.menage_a_trois : fivePackByWeek[AppState.selectedFivePackWeek].menage;

    const porkysWeeks = Object.keys(porkysByWeek).sort((a, b) => (parseInt(b.replace(/\D/g, ""), 10) || 0) - (parseInt(a.replace(/\D/g, ""), 10) || 0));
    if (AppState.selectedPorkysWeek !== "ALL" && !porkysByWeek[AppState.selectedPorkysWeek]) AppState.selectedPorkysWeek = "ALL";
    const activePorkysCore = AppState.selectedPorkysWeek === "ALL" ? buckets.porkys_core3 : porkysByWeek[AppState.selectedPorkysWeek].core3;
    const activePorkysFlex = AppState.selectedPorkysWeek === "ALL" ? buckets.porkys_flex2 : porkysByWeek[AppState.selectedPorkysWeek].flex2;

    const fpWeekSelect = `
        <select class="search-select" style="padding:2px 6px; font-size:10.5px;" onchange="window.setFivePackVaultWeek(this.value, event)" onclick="event.stopPropagation()">
            <option value="ALL" ${AppState.selectedFivePackWeek === "ALL" ? "selected" : ""}>All (${buckets.flagship_5pack.hits}/${buckets.flagship_5pack.total})</option>
            ${fivePackWeeks.map(wk => `<option value="${wk}" ${AppState.selectedFivePackWeek === wk ? "selected" : ""}>${wk} (${fivePackByWeek[wk].hits}/${fivePackByWeek[wk].total})</option>`).join("")}
        </select>
    `;
    const porkyWeekSelect = `
        <select class="search-select" style="padding:2px 6px; font-size:10.5px;" onchange="window.setPorkysVaultWeek(this.value, event)" onclick="event.stopPropagation()">
            <option value="ALL" ${AppState.selectedPorkysWeek === "ALL" ? "selected" : ""}>All (${buckets.porkys_5pack.hits}/${buckets.porkys_5pack.total})</option>
            ${porkysWeeks.map(wk => `<option value="${wk}" ${AppState.selectedPorkysWeek === wk ? "selected" : ""}>${wk} (${porkysByWeek[wk].hits}/${porkysByWeek[wk].total})</option>`).join("")}
        </select>
    `;

    const isPorkysCard = (AppState.ledgerFivePackView === "porkys");
    const teasePct = buckets.all_tease.total > 0 ? ((buckets.all_tease.hits / buckets.all_tease.total) * 100) : 0;
    const tipPct = buckets.tip_all.total > 0 ? ((buckets.tip_all.hits / buckets.tip_all.total) * 100) : 0;
    const floorPct = buckets.safe_floors.total > 0 ? ((buckets.safe_floors.hits / buckets.safe_floors.total) * 100) : 0;
    const execLift = Number((floorPct - tipPct).toFixed(1));
    const tipRoiPct = buckets.tip_all.total > 0 ? Number(((fbTipNetUnits / buckets.tip_all.total) * 100).toFixed(1)) : 0.0;
    const floorRoiPct = buckets.safe_floors.total > 0 ? Number(((fbFloorNetUnits / buckets.safe_floors.total) * 100).toFixed(1)) : 0.0;
    const roiLift = Number((floorRoiPct - tipRoiPct).toFixed(1));
    const roiLiftColor = (floorRoiPct >= 0 || (roiLift > 0 && floorRoiPct > -2.0)) ? "var(--emerald)" : (roiLift < 0 && floorRoiPct < -5.0 ? "var(--red)" : "var(--gold)");
    const nDodged = buckets.champagne_room.dodged || 0;
    const nTrapsTotal = buckets.champagne_room.total || 0;
    const dodgePct = nTrapsTotal > 0 ? Number(((nDodged / nTrapsTotal) * 100).toFixed(1)) : 0.0;
    const dodgeColor = nTrapsTotal === 0 ? "var(--text-2)" : (dodgePct >= 52.4 ? "var(--emerald)" : (dodgePct >= 48.0 ? "var(--gold)" : "var(--red)"));

    // Active Vault Drawer
    let activeVaultHTML = "";
    if (AppState.activeLedgerVault) {
        let title = "", rowsHTML = "";
        let colsHead = `<tr><th>Week &amp; Final</th><th>Market</th><th>Official Pick</th><th>Vegas</th><th>Tip Closing</th><th>Balls Deep</th><th>Result</th></tr>`;

        if (AppState.activeLedgerVault === "flagship_5pack") {
            title = `FLAGSHIP 6-PACK VAULT (${AppState.selectedFivePackWeek})`;
            rowsHTML = vaultRows.flagship_5pack.filter(x => AppState.selectedFivePackWeek === "ALL" || x.weekLabel === AppState.selectedFivePackWeek).map(x => x.rowHTML).join("");
        } else if (AppState.activeLedgerVault === "porkys_5pack") {
            title = `PORKY'S 6-PACK FADES VAULT (${AppState.selectedPorkysWeek})`;
            colsHead = `<tr><th>Week &amp; Final</th><th>Slot</th><th>Public Trap</th><th>Safe Floor Fade</th><th>Floor Result</th><th>Straight Fade</th></tr>`;
            rowsHTML = vaultRows.porkys_5pack.filter(x => AppState.selectedPorkysWeek === "ALL" || x.weekLabel === AppState.selectedPorkysWeek).map(x => x.rowHTML).join("");
        } else if (AppState.activeLedgerVault === "overall_smash") {
            title = `OFFICIAL SMASH VAULT (≥+10.0% EV)`;
            rowsHTML = vaultRows.overall_smash.join("");
        } else if (AppState.activeLedgerVault === "all_tease") {
            title = `ALL TEASE, NO SQUEEZE (NO-BET QUARANTINE)`;
            rowsHTML = vaultRows.all_tease.join("");
        } else if (AppState.activeLedgerVault === "grenades_dodged") {
            title = `GRENADES DODGED VAULT (≤-19.0% EV TRAPS AVOIDED)`;
            rowsHTML = vaultRows.grenades_dodged.join("");
        } else if (AppState.activeLedgerVault === "floors_ceilings") {
            title = `2-KEY ALTS, WONG TEASERS & CEILINGS (+φ) · SMASH ONLY`;
            colsHead = `<tr><th>Week &amp; Final</th><th>Market</th><th>Base Pick</th><th>2-Key / Safe Floor</th><th>Floor Result</th><th>Ceiling (+φ)</th><th>Ceiling Result</th></tr>`;
            rowsHTML = vaultRows.floors_ceilings.join("");
        } else if (AppState.activeLedgerVault === "tip_vs_bd") {
            title = `TIP RAW vs. BALLS DEEP MASTER ARCHIVE (SMASH ONLY)`;
            rowsHTML = vaultRows.tip_vs_bd.join("");
        } else if (AppState.activeLedgerVault === "ml_winners") {
            title = `STRAIGHT-UP ML WINNERS & RAW DOGS VAULT`;
            colsHead = `<tr><th>Week &amp; Final</th><th>Spot</th><th>Projected ML Winner</th><th>ML Price</th><th>Model Win %</th><th>Result</th></tr>`;
            rowsHTML = vaultRows.ml_winners.join("");
        } else if (AppState.activeLedgerVault === "divergences") {
            title = `DIVERGENCES VAULT (STRICT QUARANTINE)`;
            colsHead = `<tr><th>Week &amp; Final</th><th>League &amp; Driver</th><th>Market &amp; Pick</th><th>Vegas</th><th>Tip Proj &amp; Gap</th><th>Balls Deep / Safe</th><th>Result</th></tr>`;
        }

        let divSubBarHTML = "";
        let emptyVaultMsg = "Completed games move into this vault automatically once FINAL.";
        if (AppState.activeLedgerVault === "divergences") {
            const divMkt = AppState.ledgerDivMarketFilter || "ALL";
            const divLg = AppState.ledgerDivLeagueFilter || "ALL";
            const divTag = AppState.ledgerDivTagFilter || "ALL";
            const filteredDivs = vaultRows.divergences.filter(item => {
                if (divMkt !== "ALL" && item.market !== divMkt) return false;
                if (divLg !== "ALL" && item.league !== divLg) return false;
                if (divTag !== "ALL" && item.tag !== divTag) return false;
                if (AppState.ledgerMarketFilter === "SPREAD" && item.market !== "SPREAD") return false;
                if (AppState.ledgerMarketFilter === "TOTAL" && item.market !== "TOTAL") return false;
                if (AppState.ledgerMarketFilter === "ML") return false;
                if (AppState.ledgerOutcomeFilter !== "ALL" && item.outcome !== AppState.ledgerOutcomeFilter) return false;
                if (AppState.ledgerSearchQuery && !item.searchText.includes(AppState.ledgerSearchQuery)) return false;
                return true;
            });
            const filtRaw = makeBucket();
            const filtFloor = makeBucket();
            filteredDivs.forEach(item => {
                if (item.outcome && item.outcome !== "PUSH") tallyObj(filtRaw, item.outcome);
                if (item.floorOutcome && item.floorOutcome !== "PUSH") tallyObj(filtFloor, item.floorOutcome);
            });
            const hasActiveDivFilter = (divMkt !== "ALL" || divLg !== "ALL" || divTag !== "ALL");
            rowsHTML = filteredDivs.map(x => x.rowHTML).join("");
            if (vaultRows.divergences.length > 0 && filteredDivs.length === 0) {
                emptyVaultMsg = "No quarantined divergences match the active drawer filters.";
            }
            divSubBarHTML = `
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; padding:10px 14px; border-bottom:1px solid var(--border); background:var(--bg-input);">
                    <div class="chip-group" style="gap:5px;">
                        <button type="button" class="chip ${divMkt === "ALL" ? "active" : ""}" style="padding:3px 9px; font-size:11px;" onclick="window.setLedgerDivFilter('market', 'ALL', event)">All Markets</button>
                        <button type="button" class="chip ${divMkt === "SPREAD" ? "active" : ""}" style="padding:3px 9px; font-size:11px;" onclick="window.setLedgerDivFilter('market', 'SPREAD', event)">Spreads</button>
                        <button type="button" class="chip ${divMkt === "TOTAL" ? "active" : ""}" style="padding:3px 9px; font-size:11px;" onclick="window.setLedgerDivFilter('market', 'TOTAL', event)">Totals</button>
                        <span class="chip-divider"></span>
                        <button type="button" class="chip ${divLg === "ALL" ? "active" : ""}" style="padding:3px 9px; font-size:11px;" onclick="window.setLedgerDivFilter('league', 'ALL', event)">All Leagues</button>
                        <button type="button" class="chip ${divLg === "NFL" ? "active" : ""}" style="padding:3px 9px; font-size:11px;" onclick="window.setLedgerDivFilter('league', 'NFL', event)">NFL</button>
                        <button type="button" class="chip ${divLg === "NCAA" ? "active" : ""}" style="padding:3px 9px; font-size:11px;" onclick="window.setLedgerDivFilter('league', 'NCAA', event)">NCAA</button>
                        <span class="chip-divider"></span>
                        <button type="button" class="chip ${divTag === "ALL" ? "active" : ""}" style="padding:3px 9px; font-size:11px;" onclick="window.setLedgerDivFilter('tag', 'ALL', event)">All Drivers</button>
                        <button type="button" class="chip ${divTag === "WEATHER" ? "active-weather" : ""}" style="padding:3px 9px; font-size:11px;" onclick="window.setLedgerDivFilter('tag', 'WEATHER', event)">Weather</button>
                        <button type="button" class="chip ${divTag === "SPREAD_CAP" ? "active-gold" : ""}" style="padding:3px 9px; font-size:11px;" onclick="window.setLedgerDivFilter('tag', 'SPREAD_CAP', event)">Spread Cap</button>
                        <button type="button" class="chip ${divTag === "TOTAL_CAP" ? "active-gold" : ""}" style="padding:3px 9px; font-size:11px;" onclick="window.setLedgerDivFilter('tag', 'TOTAL_CAP', event)">Total Cap</button>
                        ${hasActiveDivFilter ? `<button type="button" class="chip" style="padding:3px 8px; font-size:10.5px; color:var(--gold);" onclick="window.setLedgerDivFilter('reset', '', event)">Reset</button>` : ""}
                    </div>
                    <div class="mono" style="font-size:11px; color:var(--text-2);">
                        Filtered (${filteredDivs.length}): <strong style="color:var(--text-1);">${fmtBucketObj(filtRaw)}</strong>${showBallsDeep ? ` · 2-Key/Safe: <strong style="color:var(--cyan);">${fmtBucketObj(filtFloor)}</strong>` : ""}
                    </div>
                </div>
            `;
        }

        activeVaultHTML = `
            <div class="vault-drawer">
                <div class="vault-drawer-head">
                    <span class="mono" style="font-size:12px; font-weight:800; color:var(--text-1);">${title}</span>
                    <button type="button" class="chip" style="padding:3px 9px; font-size:11px;" onclick="window.toggleLedgerVault('${AppState.activeLedgerVault}', event)">Close ▲</button>
                </div>
                ${divSubBarHTML}
                <div class="table-box" style="border:none; border-radius:0;">
                    <table class="pf-table">
                        <thead>${colsHead}</thead>
                        <tbody>${rowsHTML || `<tr><td colspan="7" style="text-align:center; color:var(--text-2); padding:18px;">${emptyVaultMsg}</td></tr>`}</tbody>
                    </table>
                </div>
            </div>
        `;
    }

    const allLedgerWeeks = Array.from(new Set(
        Object.values(entriesMap).map(e => inferFootballWeekLabel(e, activeWeekLabel)).filter(Boolean)
    )).sort((a, b) => parseWeekNum(b) - parseWeekNum(a));
    const prodWeeks = allLedgerWeeks.filter(wk => parseWeekNum(wk) >= PROD_ENGINE_MIN_WEEK && wk !== activeWeekLabel);
    const betaWeeks = allLedgerWeeks.filter(wk => parseWeekNum(wk) > 0 && parseWeekNum(wk) < PROD_ENGINE_MIN_WEEK);

    const filterRowHTML = (rawStr) => {
        if (!rawStr) return false;
        const txt = rawStr.toLowerCase();
        if (AppState.ledgerOutcomeFilter === "HIT" && !txt.includes(">hit<") && !txt.includes(">win<") && !txt.includes(">dodged<")) return false;
        if (AppState.ledgerOutcomeFilter === "BLUE_BALLS" && !txt.includes(">bb")) return false;
        if (AppState.ledgerOutcomeFilter === "MISS" && !txt.includes(">miss<") && !txt.includes(">loss<")) return false;
        if (AppState.ledgerMarketFilter === "SPREAD" && !txt.includes("spread")) return false;
        if (AppState.ledgerMarketFilter === "TOTAL" && !txt.includes("total")) return false;
        if (AppState.ledgerMarketFilter === "ML" && !txt.includes(" ml")) return false;
        if (AppState.ledgerSearchQuery && !txt.includes(AppState.ledgerSearchQuery)) return false;
        return true;
    };

    if (activeVaultHTML && AppState.activeLedgerVault !== "divergences" && (AppState.ledgerOutcomeFilter !== "ALL" || AppState.ledgerMarketFilter !== "ALL" || AppState.ledgerSearchQuery)) {
        const bodyMatch = activeVaultHTML.match(/<tbody>([\s\S]*?)<\/tbody>/);
        if (bodyMatch) {
            const trs = bodyMatch[1].match(/<tr[\s\S]*?<\/tr>/g) || [];
            const kept = trs.filter(filterRowHTML);
            const replacement = kept.length > 0
                ? kept.join("")
                : `<tr><td colspan="7" style="text-align:center; color:var(--text-2); padding:18px;">No graded receipts match the active Ledger filters.</td></tr>`;
            activeVaultHTML = activeVaultHTML.replace(bodyMatch[1], replacement);
        }
    }

    const fmtPctShort = (b) => b && b.total ? `${b.hits}/${b.total} (${((b.hits / b.total) * 100).toFixed(1)}%)` : "0/0 (0.0%)";
    const renderProdMetricsRow = (setObj) => `
        <div class="eos-metrics">
            <span class="eos-pill"><span style="color:var(--text-3);">Spread</span> <strong style="color:var(--text-1);">${fmtPctShort(setObj.spread)}</strong></span>
            <span class="eos-pill"><span style="color:var(--cyan);">2-Key Alt</span> <strong style="color:var(--cyan);">${fmtPctShort(setObj.keyAlt)}</strong></span>
            <span class="eos-pill"><span style="color:var(--text-3);">Totals</span> <strong style="color:var(--emerald);">${fmtPctShort(setObj.total)}</strong></span>
            <span class="eos-pill"><span style="color:var(--cyan);">Safe O/U</span> <strong style="color:var(--cyan);">${fmtPctShort(setObj.safeTotal)}</strong></span>
            <span class="eos-pill"><span style="color:var(--gold);">ML</span> <strong style="color:var(--gold);">${fmtPctShort(setObj.ml)}</strong></span>
        </div>
    `;
    const activeBookTag = AppState.leagueFilter === "NCAA"
        ? "NCAAF"
        : (AppState.leagueFilter === "NFL" ? "NFL" : "ALL FOOTBALL");
    const activeEngTag = AppState.leagueFilter === "NCAA"
        ? "v1.0"
        : (AppState.leagueFilter === "NFL" ? "v253.2" : "NFL v253.2 / NCAAF v1.0");
    const fbStageTabs = (AppState.leagueFilter === "NCAA")
        ? [
            { key: "ALL", label: "All NCAAF", count: stageCounts.ALL, accent: false },
            { key: "REGULAR", label: "Regular Season", count: stageCounts.REGULAR, accent: false },
            { key: "BOWLS_CFP", label: "Bowls & CFP", count: stageCounts.BOWLS_CFP, accent: true }
        ]
        : (AppState.leagueFilter === "NFL"
            ? [
                { key: "ALL", label: "All NFL", count: stageCounts.ALL, accent: false },
                { key: "REGULAR", label: "Regular Season", count: stageCounts.REGULAR, accent: false },
                { key: "PLAYOFFS", label: "NFL Playoffs", count: stageCounts.PLAYOFFS, accent: true }
            ]
            : [
                { key: "ALL", label: "All Football", count: stageCounts.ALL, accent: false },
                { key: "REGULAR", label: "Regular Season", count: stageCounts.REGULAR, accent: false },
                { key: "BOWLS_CFP", label: "NCAA Bowls & CFP", count: stageCounts.BOWLS_CFP, accent: true },
                { key: "PLAYOFFS", label: "NFL Playoffs", count: stageCounts.PLAYOFFS, accent: true }
            ]);

    const stageTabsHTML = `
        <div class="ledger-stage-tabs" role="tablist" aria-label="Ledger Season Stage Tabs">
            ${fbStageTabs.map(t => `
                <button type="button" class="faq-subtab ledger-stage-tab ${selectedStage === t.key ? "active" : ""}" role="tab" aria-selected="${selectedStage === t.key ? "true" : "false"}" onclick="window.setLedgerStageTab('${t.key}', event)">
                    <span>${t.label}</span>
                    <span class="faq-subtab-count ${t.accent ? "is-accent" : ""}">${t.count}</span>
                </button>
            `).join("")}
        </div>
    `;

    const stageTitleMap = {
        BOWLS_CFP: "NCAA BOWLS & CFP OVERALL",
        PLAYOFFS: "NFL PLAYOFFS OVERALL",
        REGULAR: `REGULAR SEASON OVERALL · ${activeBookTag}`
    };
    const isStageFiltered = (selectedStage !== "ALL");
    const prodOverallStripHTML = `
        ${stageTabsHTML}
        <div class="engine-overall-strip ${selectedScope === "PROD_OVERALL" ? "active" : ""}" onclick="window.toggleProdOverallStrip()" title="Click to toggle all 8 Vault Cards between Active Week (${activeWeekLabel}) and Production Engine Overall (W${PROD_ENGINE_MIN_WEEK}+)">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                <span class="badge ${selectedStage === "BOWLS_CFP" || selectedStage === "PLAYOFFS" ? "b-gold" : (AppState.leagueFilter === "ALL" ? "b-cyan" : "b-smash")}">${isStageFiltered ? `${stageTitleMap[selectedStage]} (${activeEngTag} · SMASH ONLY)` : `PRODUCTION ENGINE OVERALL · ${activeBookTag} (W${PROD_ENGINE_MIN_WEEK}+ · ${activeEngTag} · SMASH ONLY)`}</span>
                <span class="mono" style="font-size:11px; color:var(--text-2);">${selectedStage === "BOWLS_CFP" ? "Full 2026–27 Bowl & CFP Season · Click tab to switch stage" : (selectedStage === "PLAYOFFS" ? "Wild Card → Super Bowl · Click tab to switch stage" : (selectedScope === "PROD_OVERALL" ? `Viewing Full W${PROD_ENGINE_MIN_WEEK}+ · Click for Active Week` : `Viewing ${selectedScope === "CURRENT" ? activeWeekLabel : selectedScope} · Click for W${PROD_ENGINE_MIN_WEEK}+ Overall`))}</span>
            </div>
            ${(!isStageFiltered && AppState.leagueFilter === "ALL") ? `
                <div class="eos-split-rows">
                    <div class="eos-split-row">
                        <span class="badge b-smash" style="cursor:pointer;" title="Switch Ledger to NCAAF only" onclick="window.setLeagueFilter('NCAA', event)">NCAAF SOLO</span>
                        ${renderProdMetricsRow(prodOverallByLeague.NCAA)}
                    </div>
                    <div class="eos-split-row">
                        <span class="badge b-muted" style="cursor:pointer;" title="Switch Ledger to NFL only" onclick="window.setLeagueFilter('NFL', event)">NFL SOLO</span>
                        ${renderProdMetricsRow(prodOverallByLeague.NFL)}
                    </div>
                </div>
            ` : renderProdMetricsRow(isStageFiltered ? stageOverall : prodOverall)}
        </div>
    `;

    const ledgerFilterBarHTML = `
        <div class="ledger-filter-bar">
            <div class="chip-group">
                <button type="button" class="chip ${AppState.leagueFilter === "NFL" ? "active" : ""}" onclick="window.setLeagueFilter('NFL', event)">NFL</button>
                <button type="button" class="chip ${AppState.leagueFilter === "NCAA" ? "active-smash" : ""}" onclick="window.setLeagueFilter('NCAA', event)">NCAAF</button>
                <button type="button" class="chip ${AppState.leagueFilter === "ALL" ? "active-weather" : ""}" onclick="window.setLeagueFilter('ALL', event)">All FB</button>
                ${AppState.leagueFilter !== "NFL" ? `<button type="button" class="chip ${AppState.ncaaTop25Only ? "active-gold" : ""}" onclick="window.toggleNcaaTop25Filter()" title="Toggle between All FBS / Bowls and Top-25 Ranked NCAAF Only">${AppState.ncaaTop25Only ? "Top-25 Only" : "All FBS &amp; Bowls"}</button>` : ""}
                <span class="chip-divider"></span>
                <select class="search-select" onchange="window.setLedgerWeekFilter(this.value)">
                    <option value="CURRENT" ${selectedScope === "CURRENT" ? "selected" : ""}>${activeWeekLabel} (Active Week)</option>
                    <option value="PROD_OVERALL" ${selectedScope === "PROD_OVERALL" ? "selected" : ""}>Production Engine Overall (W${PROD_ENGINE_MIN_WEEK}+)</option>
                    <option value="CURRENT_ENGINE" ${selectedScope === "CURRENT_ENGINE" ? "selected" : ""}>Current Locked Engine Only (${activeEngTag})</option>
                    ${prodWeeks.map(wk => `<option value="${wk}" ${selectedScope === wk ? "selected" : ""}>${wk}</option>`).join("")}
                    <option value="LEGACY_BETA" ${selectedScope === "LEGACY_BETA" ? "selected" : ""}>Legacy Beta Archive (W10–W${PROD_ENGINE_MIN_WEEK - 1})</option>
                    <option value="ALL_TIME" ${selectedScope === "ALL_TIME" ? "selected" : ""}>All-Time (Incl. Beta)</option>
                    ${betaWeeks.map(wk => `<option value="${wk}" ${selectedScope === wk ? "selected" : ""}>${wk} (Beta)</option>`).join("")}
                </select>
                <span class="chip-divider"></span>
                <button type="button" class="chip ${AppState.ledgerOutcomeFilter === "ALL" ? "active" : ""}" onclick="window.setLedgerOutcomeFilter('ALL')">All Outcomes</button>
                <button type="button" class="chip ${AppState.ledgerOutcomeFilter === "HIT" ? "active-smash" : ""}" onclick="window.setLedgerOutcomeFilter('HIT')">Hits</button>
                <button type="button" class="chip ${AppState.ledgerOutcomeFilter === "BLUE_BALLS" ? "active-weather" : ""}" onclick="window.setLedgerOutcomeFilter('BLUE_BALLS')">Blue Balls</button>
                <button type="button" class="chip ${AppState.ledgerOutcomeFilter === "MISS" ? "active-red" : ""}" onclick="window.setLedgerOutcomeFilter('MISS')">Misses</button>
            </div>
            <div class="chip-group">
                <button type="button" class="chip ${AppState.ledgerMarketFilter === "ALL" ? "active" : ""}" onclick="window.setLedgerMarketFilter('ALL')">All Markets</button>
                <button type="button" class="chip ${AppState.ledgerMarketFilter === "SPREAD" ? "active" : ""}" onclick="window.setLedgerMarketFilter('SPREAD')">Spread</button>
                <button type="button" class="chip ${AppState.ledgerMarketFilter === "TOTAL" ? "active" : ""}" onclick="window.setLedgerMarketFilter('TOTAL')">Total</button>
                <button type="button" class="chip ${AppState.ledgerMarketFilter === "ML" ? "active" : ""}" onclick="window.setLedgerMarketFilter('ML')">ML</button>
                <input type="text" class="search-input" placeholder="Filter team..." value="${AppState.ledgerSearchQuery || ""}" oninput="window.setLedgerSearchQuery(this.value)" />
            </div>
        </div>
    `;

    container.innerHTML = `
        ${prodOverallStripHTML}
        ${ledgerFilterBarHTML}
        <div class="vault-grid">
            <div class="vault-tile ${AppState.activeLedgerVault === (isPorkysCard ? "porkys_5pack" : "flagship_5pack") ? "active" : ""}" onclick="window.toggleLedgerVault('${isPorkysCard ? "porkys_5pack" : "flagship_5pack"}', event)">
                <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
                    <span class="mono" style="font-size:10.5px; font-weight:800; color:${isPorkysCard ? "var(--red)" : "var(--gold)"};">${isPorkysCard ? "PORKY'S 6-PACK" : "FLAGSHIP 6-PACK"}</span>
                    <button type="button" class="chip" style="padding:2px 7px; font-size:10px;" onclick="window.toggleLedgerFivePackView(event)">${isPorkysCard ? "Flagship" : "Porky's"}</button>
                </div>
                <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; margin-top:8px;">
                    <span class="mono" style="font-size:13.5px; font-weight:800;">${isPorkysCard ? `Core 3: ${fmtBucketObj(activePorkysCore)}` : fmtBucketObj(activeFpBucket)}</span>
                    ${isPorkysCard ? porkyWeekSelect : fpWeekSelect}
                </div>
                <div style="font-size:11px; color:var(--text-2); margin-top:4px;">
                    ${isPorkysCard ? `Flex 3: <strong>${fmtBucketObj(activePorkysFlex)}</strong>` : `Ménage à Trois: <strong>${fmtBucketObj(activeMenageBucket)}</strong>`}
                </div>
            </div>

            <div class="vault-tile ${AppState.activeLedgerVault === "overall_smash" ? "active" : ""}" onclick="window.toggleLedgerVault('overall_smash', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--emerald);">OFFICIAL SMASH (&ge;+10.0% EV)</div>
                <div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0;">${fmtBucket("overall_smash")}</div>
                <div style="font-size:11px; color:var(--text-2); line-height:1.45;">
                    Spreads: <strong>${fmtBucket("spread_smash")}</strong><br>
                    Totals: <strong>${fmtBucket("total_smash")}</strong>
                </div>
            </div>

            <div class="vault-tile ${AppState.activeLedgerVault === "all_tease" ? "active" : ""}" onclick="window.toggleLedgerVault('all_tease', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--blue);">ALL TEASE, NO SQUEEZE</div>
                <div class="mono" style="font-size:15px; font-weight:800; margin:7px 0 4px 0;">${buckets.all_tease.total} Coin-Flips Skipped</div>
                <div style="font-size:11px; color:var(--text-2);">Skipped Raw: ${teasePct.toFixed(1)}% (${teasePct < 52.4 ? "Below 52.4% BE — Good Skip" : "Tight Buffer"})</div>
            </div>

            <div class="vault-tile ${AppState.activeLedgerVault === "grenades_dodged" ? "active" : ""}" onclick="window.toggleLedgerVault('grenades_dodged', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--red);">GRENADES DODGED (&le;-19% EV)</div>
                <div class="mono" style="font-size:15px; font-weight:800; margin:7px 0 4px 0; color:${dodgeColor};">${nDodged} / ${nTrapsTotal} Dodged (${dodgePct.toFixed(1)}%)</div>
                <div style="font-size:11px; color:var(--text-2);">PASS traps (&le;-19% EV) that failed to cover</div>
            </div>

            <div class="vault-tile ${AppState.activeLedgerVault === "floors_ceilings" ? "active" : ""}" onclick="window.toggleLedgerVault('floors_ceilings', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--cyan);">2-KEY / SAFE ALTS &amp; WONG</div>
                ${showBallsDeep
                    ? `<div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0; color:var(--cyan);">${fmtBucket("safe_floors")}</div>
                       <div style="font-size:11px; color:var(--text-2); line-height:1.45;">
                           Wong Teasers: <strong>${fmtBucket("wong_teasers")}</strong><br>
                           Ceilings (+&phi;): <strong>${fmtBucket("ceilings")}</strong>
                       </div>`
                    : `<div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0; color:var(--gold);">Balls Deep Locked</div>
                       <div style="font-size:11px; color:var(--text-2);">Click to unlock 2-Key Alt &amp; Wong Teaser receipts</div>`
                }
            </div>

            <div class="vault-tile ${AppState.activeLedgerVault === "tip_vs_bd" ? "active" : ""}" onclick="window.toggleLedgerVault('tip_vs_bd', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--emerald);">TIP RAW vs. BALLS DEEP LIFT</div>
                ${showBallsDeep
                    ? `<div class="mono" style="font-size:15px; font-weight:800; margin:7px 0 4px 0; color:${roiLiftColor};">${roiLift >= 0 ? "+" : ""}${roiLift.toFixed(1)}% Net ROI Lift</div>
                       <div style="font-size:11px; color:var(--text-2); line-height:1.45;">
                           Tip Raw (-110): <strong>${fmtBucket("tip_all")}</strong> (${tipRoiPct >= 0 ? "+" : ""}${tipRoiPct.toFixed(1)}% ROI)<br>
                           2-Key/Safe: <strong>${floorPct.toFixed(1)}%</strong> (${floorRoiPct >= 0 ? "+" : ""}${floorRoiPct.toFixed(1)}% ROI · ${execLift >= 0 ? "+" : ""}${execLift}% Win)
                       </div>`
                    : `<div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0;">${fmtBucket("tip_all")}</div>
                       <div style="font-size:11px; color:var(--gold);">Click to unlock Balls Deep Execution Lift</div>`
                }
            </div>

            <div class="vault-tile ${AppState.activeLedgerVault === "ml_winners" ? "active" : ""}" onclick="window.toggleLedgerVault('ml_winners', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--gold);">ML WINNERS &amp; RAW DOGS</div>
                <div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0; color:var(--emerald);">
                    ${buckets.ml_winners.total ? `${buckets.ml_winners.hits}W - ${buckets.ml_winners.misses}L (${((buckets.ml_winners.hits / buckets.ml_winners.total) * 100).toFixed(1)}%)` : "0W - 0L (0.0%)"}
                </div>
                <div style="font-size:11px; color:var(--text-2);">
                    ${showBallsDeep
                        ? `Raw Dogs: <strong style="color:var(--gold);">${buckets.ml_upsets.hits}W - ${buckets.ml_upsets.misses}L</strong>`
                        : `Straight-Up Record · ${renderLockSpanHTML("Raw Dogs [LOCKED]")}`
                    }
                </div>
            </div>
            <div class="vault-tile ${AppState.activeLedgerVault === "divergences" ? "active" : ""}" onclick="window.toggleLedgerVault('divergences', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--gold);">DIVERGENCES (QUARANTINED)</div>
                <div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0;">${fmtBucket("divergences")}</div>
                <div style="font-size:11px; color:var(--text-2); line-height:1.45;">
                    Spreads: <strong>${fmtBucket("spread_div")}</strong><br>
                    Totals: <strong>${fmtBucket("total_div")}</strong>
                </div>
            </div>
        </div>

        ${activeVaultHTML}

        <div class="section-head" style="margin-top:8px;">
            <span class="mono" style="font-size:12px; font-weight:800; color:var(--text-1);">ACTIVE WEEK // UPCOMING &amp; IN-PLAY CLOSING LINES (${upcomingRowsArr.length})</span>
            <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                <button type="button" class="chip" style="font-size:11px;" onclick="window.syncEspnLiveScores(true)">Sync Live ESPN Scores</button>
                ${AppState.leagueFilter !== "NFL" ? `<button type="button" class="chip" style="font-size:11px;" onclick="window.toggleLedgerAllCompleted(event)">
                    ${AppState.leagueFilter === "NCAA"
                        ? (AppState.ledgerShowAllCompleted ? "Showing ALL FBS &amp; Bowls" : "Top-25 NCAAF Only")
                        : (AppState.ledgerShowAllCompleted ? "Showing ALL FBS + NFL" : "Top-25 NCAAF + NFL Only")}
                </button>` : ""}
            </div>
        </div>

        <div class="table-box">
            <table class="pf-table">
                <thead>
                    <tr>
                        <th>Matchup &amp; Status</th><th>Market</th><th>Official Pick</th><th>Vegas</th><th>Tip Closing</th><th>Balls Deep</th><th>Result</th>
                    </tr>
                </thead>
                <tbody>
                    ${upcomingRowsArr.sort((a, b) => (a.sortOrderKey - b.sortOrderKey) || (a.commMs - b.commMs)).map(x => x.rowHTML).join("") || `<tr><td colspan="7" style="text-align:center; color:var(--text-2); padding:18px;">No upcoming current-week closing lines pending.</td></tr>`}
                </tbody>
            </table>
        </div>
    `;
}

// ==========================================
// SLIM LIVE WIRE BOTTOM TICKER
// ==========================================
function renderLiveBottomTicker() {
    const track = document.getElementById("dixpix-live-wire-track");
    if (!track) return;

    const tickerItems = AppState.filters.nfl
        ? [`<span style="color:var(--emerald); font-weight:800;">FINAL: LAC 23 - BAL 20</span> <span style="color:var(--text-1);">[BAL +6.5 HIT (+27.6% EV) · O 44.5 BB (-1.5)]</span>`]
        : [];

    AppState.processedGames.filter(g => g.isCurrentWeek).forEach(g => {
        const espnMatch = getEspnScoreMatch(g.league, g.matchup, g.awayFullName, g.homeFullName);
        const topSpread = AppState.processedProps
            .filter(p => p.gameId === g.gameId && p.marketType === "spread")
            .sort(compareModelSideFirst)[0];
        if (!topSpread) return;

        const pickTag = `${topSpread.shortTitle} (${topSpread.tipEvPct > 0 ? "+" : ""}${topSpread.tipEvPct.toFixed(1)}% EV)`;
        const tierCol = getTierColor(topSpread.tipBadge);

        if (espnMatch && espnMatch.state === "in") {
            const lst = evalLiveProjectionStatus(espnMatch, pickToLiveOpts(topSpread, "football"));
            tickerItems.push(`<span style="color:${lst.color}; font-weight:800;">${lst.dot} LIVE (${espnMatch.shortDetail || "IN-PLAY"}): ${espnMatch.scoreStr}</span> <span style="color:${tierCol};">[${pickTag}]</span>`);
        } else if (espnMatch && espnMatch.state === "post") {
            tickerItems.push(`<span style="color:var(--emerald); font-weight:800;">FINAL: ${espnMatch.scoreStr}</span> <span style="color:${tierCol};">[${pickTag}]</span>`);
        } else {
            const badgeStr = topSpread.tipBadge === "SMASH" ? "SMASH" : (topSpread.tipBadge === "PASS" ? "PASS" : "TEASE");
            tickerItems.push(`<span style="color:var(--cyan); font-weight:700;">${g.kickoffShort}: ${g.matchup}</span> <span style="color:${tierCol};">[${badgeStr}: ${pickTag}]</span>`);
        }
    });

    const sep = `<span style="color:var(--border-strong); margin:0 16px;">//</span>`;
    const joined = tickerItems.join(sep);
    const nextHtml = `<span>${joined}</span>${sep}<span>${joined}</span>`;
    if (track.dataset.lastHtml === nextHtml) return;
    track.dataset.lastHtml = nextHtml;
    const durSec = Math.max(20, Math.min(180, tickerItems.length * 10));
    track.style.animationDuration = `${durSec}s`;
    track.innerHTML = nextHtml;
}
// ==============================================================================
// ISOLATED MEN'S COLLEGE BASKETBALL (NCAAB) UI & RESEARCH CONTROLLER (v268.7)
//   - 100% ISOLATED FROM FOOTBALL (Zero shared state, zero changes to football math/UI)
//   - Synced 1:1 with math_engine.js (v335 DixPixNcaabEngine) & hoops_data.json
//   - M12: Live-Ball Steals + Rim-Protection Blocks + Dead-Ball TOs + 2H FT Closer
//   - M13: Sacred Geometry Glass Control (Offensive + Defensive Rebounds OReb%/DReb%) + Havoc
//   - Location Sync: Unordered ESPN MBB Venue/Score Lookup + Neutral-Site Net Elevation Delta
// ==============================================================================
const HOOPS_POWER_CONFS = new Set(["ACC", "BIG 10", "BIG TEN", "B1G", "BIG 12", "B12", "SEC", "BIG EAST", "BE"]);
const HOOPS_DIV_CAP_TOP25 = 6.5;
const HOOPS_DIV_CAP_UNRANKED = 8.5;
const HOOPS_DIV_CAP_TOTAL = 8.0;
const HOOPS_BLOWOUT_CAP = 22.5;
const HOOPS_BLUE_BALLS_MARGIN = 3.0;

const HoopsState = {
    rawPayload: null,
    lastDataHash: "",
    feedStatus: "loading",         // "loading" | "ready" | "missing"
    scopeFilter: "ALL",            // "ALL" | "TOP25" | "POWER5"
    marketFilter: "ALL",           // "ALL" | "spread" | "total" | "moneyline"
    smashOnly: false,
    p1EliteOnly: false,
    tierAOnly: false,
    x5Only: false,
    rawDogOnly: false,
    badgeFilter: "ALL",
    arenaEdgeOnly: false,
    searchQuery: "",
    sortOrder: "tipoff",           // "tipoff" | "ev" | "prob" | "arena"
    selectedPropKey: null,
    daVinciScripts: {},            // { [gameId]: { anchor: "dixpix"|"vegas", spreadDelta: 0.0, totalDelta: 0.0 } }
    daVinciSlipProps: {},          // ISOLATED DaVinci simulated Hoops prop legs ONLY
    selectedParlayLegs: new Set(),
    safeFloorParlayLegs: new Set(),
    processedGames: [],
    processedProps: [],
    flagshipFivePack: [],
    porkysFivePack: [],
    ledgerDateFilter: "SEASON_OVERALL",
    ledgerStageTab: "ALL",         // "ALL" | "REGULAR" | "CONF_TOURNEY" | "MARCH_MADNESS"
    ledgerOutcomeFilter: "ALL",
    ledgerMarketFilter: "ALL",
    ledgerSearchQuery: "",
    activeLedgerVault: "flagship_5pack",
    ledgerFivePackView: "flagship",
    selectedFivePackDate: "ALL",
    selectedPorkysDate: "ALL",
    espnScoreCache: {
        lastFetchMs: 0,
        gamesByKey: {},
        eventsList: []
    },
    pollingStarted: false
};

// Snapshot original Football chrome labels on first load so switching Football <-> Hoops restores 100% verbatim
const _FOOTBALL_CHROME_SNAPSHOT = {
    captured: false,
    weatherNav: "Weather Lab",
    mobWeatherIco: "",
    mobWeatherLbl: "Weather",
    davinciMsg: "",
    weatherTitle: "",
    weatherSub: "",
    ledgerSub: "",
    modulesTitle: "",
    modulesSub: "",
    compendiumHeadHTML: "",
    moduleGuideHTML: ""
};

function captureFootballChromeOnce() {
    if (_FOOTBALL_CHROME_SNAPSHOT.captured) return;
    _FOOTBALL_CHROME_SNAPSHOT.captured = true;
    const g = (id) => document.getElementById(id);
    if (g("davinci-bar-msg")) _FOOTBALL_CHROME_SNAPSHOT.davinciMsg = g("davinci-bar-msg").innerHTML;
    if (g("weather-section-title")) _FOOTBALL_CHROME_SNAPSHOT.weatherTitle = g("weather-section-title").innerHTML;
    if (g("weather-section-sub")) _FOOTBALL_CHROME_SNAPSHOT.weatherSub = g("weather-section-sub").innerHTML;
    if (g("ledger-section-sub")) _FOOTBALL_CHROME_SNAPSHOT.ledgerSub = g("ledger-section-sub").innerHTML;
    if (g("modules-section-title")) _FOOTBALL_CHROME_SNAPSHOT.modulesTitle = g("modules-section-title").innerHTML;
    if (g("modules-section-sub")) _FOOTBALL_CHROME_SNAPSHOT.modulesSub = g("modules-section-sub").innerHTML;
    if (g("compendium-table-head")) _FOOTBALL_CHROME_SNAPSHOT.compendiumHeadHTML = g("compendium-table-head").innerHTML;
    if (g("module-reader-guide")) _FOOTBALL_CHROME_SNAPSHOT.moduleGuideHTML = g("module-reader-guide").innerHTML;
}

function applySportChrome(sport) {
    captureFootballChromeOnce();
    const isHoops = (sport === "ncaab");
    if (document.body) document.body.setAttribute("data-sport", isHoops ? "ncaab" : "football");
    const g = (id) => document.getElementById(id);

    syncSportSwitcherUI();

    const fbBar = g("picks-filter-bar");
    const cbbBar = g("hoops-filter-bar");
    const onPicks = (AppState.activeView === "picks");
    if (fbBar) fbBar.style.display = (!isHoops && onPicks) ? "flex" : "none";
    if (cbbBar) cbbBar.style.display = (isHoops && onPicks) ? "flex" : "none";

    if (g("nav-weather-btn")) g("nav-weather-btn").textContent = isHoops ? "Arena & Altitude" : _FOOTBALL_CHROME_SNAPSHOT.weatherNav;
    if (g("mob-weather-ico")) g("mob-weather-ico").textContent = isHoops ? "" : _FOOTBALL_CHROME_SNAPSHOT.mobWeatherIco;
    if (g("mob-weather-lbl")) g("mob-weather-lbl").textContent = isHoops ? "Arenas" : _FOOTBALL_CHROME_SNAPSHOT.mobWeatherLbl;

    if (g("davinci-bar-msg")) {
        g("davinci-bar-msg").innerHTML = isHoops
            ? "DAVINCI HARDWOOD SIMULATOR ACTIVE — Select any CBB matchup to bend Margin (&plusmn;25 pts) &amp; Pace/Total (&plusmn;25 pts) in the Research Inspector"
            : _FOOTBALL_CHROME_SNAPSHOT.davinciMsg;
    }
    if (g("weather-section-title")) {
        g("weather-section-title").innerHTML = isHoops
            ? "Arena, Sightline &amp; 10-Zone Altitude Lab (Men's CBB)"
            : _FOOTBALL_CHROME_SNAPSHOT.weatherTitle;
    }
    if (g("weather-section-sub")) {
        g("weather-section-sub").innerHTML = isHoops
            ? "Location-synced venue elevation, indoor air density (&rho;), ball PSI elevation calibration, MTE ballroom/dome sightlines (&Delta;eFG%), and neutral-site net altitude deltas."
            : _FOOTBALL_CHROME_SNAPSHOT.weatherSub;
    }
    if (g("ledger-section-sub")) {
        g("ledger-section-sub").innerHTML = isHoops
            ? "Men's CBB closing lines lock automatically at tip-off and grade live against ESPN MBB final scores (SMASH &ge; +10.0% EV)."
            : _FOOTBALL_CHROME_SNAPSHOT.ledgerSub;
    }
    if (g("modules-section-title")) {
        g("modules-section-title").innerHTML = isHoops
            ? "13-Module Hardwood Fibonacci Compendium (&Sigma;F = 76)"
            : _FOOTBALL_CHROME_SNAPSHOT.modulesTitle;
    }
    if (g("modules-section-sub")) {
        g("modules-section-sub").innerHTML = isHoops
            ? "Men's CBB module telemetry — M12 Steals + Blocks + 2H FT Closer, M13 Offensive &amp; Defensive Rebounds (OReb%/DReb%) + M_rise, and Home ATS Cover (P_agg)."
            : _FOOTBALL_CHROME_SNAPSHOT.modulesSub;
    }
    if (g("compendium-table-head")) {
        g("compendium-table-head").innerHTML = isHoops
            ? `<tr>
                <th>Matchup &amp; Synced Venue</th>
                <th>M7 Arena &rho; / Sightline</th>
                <th>M8 MTE / Travel</th>
                <th>M11 10-Zone + Bench</th>
                <th>M12 Stl &middot; Blk &middot; FT</th>
                <th>M13 Glass (OReb/DReb) &amp; M_rise</th>
                <th>Home Master (&Omega;_fib)</th>
                <th>Home ATS Cover (P_agg)</th>
              </tr>`
            : _FOOTBALL_CHROME_SNAPSHOT.compendiumHeadHTML;
    }
    if (g("module-reader-guide")) {
        g("module-reader-guide").innerHTML = isHoops
            ? `
                <div class="guide-tile">
                  <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--cyan); margin-bottom:5px;">M7 ARENA PHYSICS &amp; M8 MTE/TRAVEL</div>
                  <strong>M7:</strong> Tracks exact synced venue elevation, indoor air density (<strong>&rho;</strong>), ball PSI elevation shift (&ge;4,000 ft), and sightline 3PT penalties (<strong>-2.4%</strong> MTE ballrooms, <strong>-2.8%</strong> NFL domes).<br />
                  <strong>M8:</strong> Penalizes B2B, 3-in-3 MTE legs, road miles, and eastward early tip-offs.
                </div>
                <div class="guide-tile">
                  <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--cyan); margin-bottom:5px;">M11 10-ZONE ELEVATION + BENCH STAMINA</div>
                  Compares <strong>each team's home elevation vs. the actual synced arena</strong> (even on neutral sites!), driving 1H&rarr;2H hypoxic fatigue + rotation bench depth. Zone 7+ climbs override M13 hype.
                </div>
                <div class="guide-tile">
                  <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--emerald); margin-bottom:5px;">M12 STEALS &middot; BLOCKS &middot; 2H FT CLOSER</div>
                  Combines live-ball <strong>Steals</strong> (~1.32 PPP), rim-protection <strong>Blocks</strong> (~0.82 PPP deterrence + runouts), net turnovers, and late-game <strong>Free-Throw %</strong> closing reliability (flags &lt;66% FT favorites).
                </div>
                <div class="guide-tile">
                  <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--gold); margin-bottom:5px;">M13 GLASS (OREB% / DREB%) &amp; SACRED GEO</div>
                  Powers <strong>M_rise</strong> with <strong>Offensive &amp; Defensive Rebounding</strong> (second-chance possessions + one-and-done stops) blended with defensive havoc. Feeds into Home <strong>&Omega;_fib</strong> and <strong>Home ATS P_agg</strong>.
                </div>
            `
            : _FOOTBALL_CHROME_SNAPSHOT.moduleGuideHTML;
    }

    // Update DaVinci custom count badge for active sport
    const dvBadge = g("davinci-custom-count");
    if (dvBadge) {
        const mapObj = isHoops ? HoopsState.daVinciScripts : AppState.daVinciScripts;
        const cnt = Object.values(mapObj).filter(s => s && (Math.abs(s.spreadDelta || 0) >= 0.05 || Math.abs(s.totalDelta || 0) >= 0.05)).length;
        dvBadge.textContent = `${cnt} Custom Script${cnt === 1 ? "" : "s"}`;
    }
}

// ==========================================
// LOCATION-SYNCED ESPN MBB LIVE SCORES & VENUE FEED (MULTI-DAY + ALIAS/SCHOOL MATCHER)
// ==========================================
const HOOPS_CODE_ALIASES = {
    "ILLS": "ILST", "MURS": "MUR", "COPS": "COPP", "MTS": "MSM", "MTST": "MSM",
    "GRAS": "GRAM", "NICS": "NICH", "JACS": "JKST", "CLES": "CLE", "ORES": "ORST",
    "BCU": "COOK", "BETH": "COOK", "LOYC": "LUC", "LOY": "LUC", "TA&M": "TAMU",
    "CONN": "UCONN", "STJ": "SJU", "WISC": "WIS", "MIZ": "MIZZ", "SC": "SCAR",
    "KU": "KAN", "OKLA": "OU", "BAMA": "ALA", "SFLA": "USF", "SMISS": "USM",
    "LATECH": "LT", "BOIS": "BSU", "M-OH": "MIOH", "UL": "ULL", "UMASS": "MASS",
    "NCSU": "NCST", "SAMH": "SHSU", "SHST": "SHSU", "PVAM": "PV", "MDES": "UMES",
    "NORS": "NORF", "WEBB": "GWEB", "CHATT": "UTC",
    "L-IL": "LUC", "LIL": "LUC", "LOYOLA": "LUC", "L-MD": "LOY",
    "UALR": "LR", "NCO": "UNCO", "COC": "COFC", "CHAR": "COFC",
    "GWR": "GW", "GWU": "GW", "FLOI": "FIU", "FIUP": "FIU"
};

const _HOOPS_PAREN_MAP = {
    "chi": "chicago", "il": "chicago", "ill": "chicago",
    "md": "maryland", "oh": "ohio", "fl": "florida", "fla": "florida",
    "pa": "pennsylvania", "ca": "california", "ny": "new york",
    "nc": "north carolina", "mn": "minnesota", "la": "louisiana",
    "tx": "texas", "va": "virginia", "in": "indiana", "ma": "massachusetts",
    "nj": "new jersey", "ct": "connecticut", "ga": "georgia", "sc": "south carolina"
};

const _HOOPS_SAINT_NEXT = new Set([
    "john", "johns", "joseph", "josephs", "mary", "marys", "louis", "bonaventure",
    "peter", "peters", "thomas", "francis", "stephen", "charles", "elizabeth",
    "clair", "cloud", "edward", "leo", "rose", "xavier", "martin", "anselm"
]);

const _HOOPS_STOP_TOKENS = new Set(["university", "college", "of", "the", "at", "and", "&"]);

function canonHoopsCode(raw) {
    const c = String(raw || "").trim().toUpperCase();
    return HOOPS_CODE_ALIASES[c] || c;
}

function canonHoopsName(name) {
    if (!name) return "";
    let s = String(name).toLowerCase()
        .replace(/é/g, "e").replace(/á/g, "a").replace(/ó/g, "o").replace(/í/g, "i").replace(/ú/g, "u")
        .replace(/’/g, "'")
        .replace(/\(\s*([a-z.]+)\s*\)/g, (_, p) => {
            const k = p.replace(/\./g, "").trim();
            return " " + (_HOOPS_PAREN_MAP[k] || k) + " ";
        })
        .replace(/'s\b/g, "s")
        .replace(/['.-]/g, " ")
        .replace(/[^a-z0-9&\s]+/g, " ")
        .replace(/\s+/g, " ")
        .trim();
    s = s.replace(/^loyola\s+(chi|il)\b/, "loyola chicago")
        .replace(/^loyola\s+md\b/, "loyola maryland")
        .replace(/^arkansas\s+little\s+rock\b/, "little rock")
        .replace(/^ualr\b/, "little rock")
        .replace(/^college\s+of\s+charleston\b/, "charleston")
        .replace(/^c\s+of\s+c\b/, "charleston")
        .replace(/^n\s+colorado\b/, "northern colorado")
        .replace(/^miami\s+oh\b/, "miami ohio")
        .replace(/^miami\s+fl\b/, "miami florida")
        .replace(/\bsaint\b/g, "st")
        .replace(/\bmt\b/g, "mount")
        .replace(/\bn\s+carolina\b/g, "north carolina")
        .replace(/\bs\s+carolina\b/g, "south carolina")
        .replace(/\bn\s+dakota\b/g, "north dakota")
        .replace(/\bs\s+dakota\b/g, "south dakota")
        .replace(/\bw\s+virginia\b/g, "west virginia")
        .replace(/\bcal\s+st\b/g, "cal state")
        .replace(/\ba\s+and\s+t\b/g, "a&t")
        .replace(/\ba\s+and\s+m\b/g, "a&m");
    const toks = s.split(" ").filter(Boolean);
    const out = toks.map((tk, i) => {
        if (tk === "st" && i > 0) {
            const nxt = toks[i + 1] || "";
            const prev = toks[i - 1] || "";
            if (!_HOOPS_SAINT_NEXT.has(nxt) && prev !== "mount" && prev !== "mt" && prev !== "fort" && prev !== "ft") {
                return "state";
            }
        }
        return tk;
    });
    return out.join(" ");
}

function buildHoopsNameVariants(fullName = "", shortName = "", location = "", mascot = "") {
    const out = new Set();
    [fullName, shortName, location].forEach(raw => {
        if (!raw) return;
        const cn = canonHoopsName(raw);
        if (!cn) return;
        out.add(cn);
        const toks = cn.split(" ");
        if (toks.length >= 2) out.add(toks.slice(0, -1).join(" "));
        if (toks.length >= 3) out.add(toks.slice(0, -2).join(" "));
    });
    if (fullName && mascot) {
        const re = new RegExp(`\\s+${escapeRegexChars(String(mascot).trim())}$`, "i");
        const stripped = canonHoopsName(String(fullName).trim().replace(re, ""));
        if (stripped) out.add(stripped);
    }
    out.delete("");
    return out;
}

function _hoopsNameTokens(str) {
    return new Set(canonHoopsName(str).split(" ").filter(t => t && t.length >= 2 && !_HOOPS_STOP_TOKENS.has(t)));
}

function _hoopsTeamMatchScore(qName, qCode, candVars, candCode) {
    const qc = canonHoopsCode(qCode);
    const cc = canonHoopsCode(candCode);
    if (qc && cc && qc === cc) return 1.0;
    const qVars = buildHoopsNameVariants(qName);
    for (const qv of qVars) {
        if (candVars && candVars.has(qv)) return 0.96;
    }
    const qt = _hoopsNameTokens(qName);
    if (qt.size === 0 || !candVars) return 0.0;
    let best = 0.0;
    candVars.forEach(cv => {
        const ct = new Set(cv.split(" ").filter(t => t && t.length >= 2 && !_HOOPS_STOP_TOKENS.has(t)));
        if (ct.size === 0) return;
        let inter = 0;
        qt.forEach(t => { if (ct.has(t)) inter++; });
        if (inter === 0) return;
        const sc = inter / Math.min(qt.size, ct.size);
        if (inter >= 2 || (qt.size === 1 && inter === 1 && ct.size <= 2)) {
            best = Math.max(best, sc * 0.90);
        }
    });
    return best;
}

function _ymdShiftEst(dayDelta) {
    const estMs = Date.now() - (5 * 60 * 60 * 1000) + (dayDelta * 86400000);
    const d = new Date(estMs);
    const yyyy = d.getUTCFullYear();
    const mm = String(d.getUTCMonth() + 1).padStart(2, "0");
    const dd = String(d.getUTCDate()).padStart(2, "0");
    return `${yyyy}${mm}${dd}`;
}

async function syncEspnHoopsLiveScores(force = false, fastLive = false) {
    const now = Date.now();
    const minInterval = fastLive ? (LIVE_STREAM_CACHE.SCORE_POLL_LIVE_MS - 1000) : LIVE_STREAM_CACHE.SCORE_POLL_IDLE_MS;
    if (!force && now - HoopsState.espnScoreCache.lastFetchMs < minInterval) return;
    HoopsState.espnScoreCache.lastFetchMs = now;

    const needFullBackfill = Boolean(force || !fastLive || !HoopsState.espnScoreCache.lastFullBackfillMs || (now - HoopsState.espnScoreCache.lastFullBackfillMs >= 60000));
    if (needFullBackfill) HoopsState.espnScoreCache.lastFullBackfillMs = now;

    // Fast live 15s tick hits only the single live scoreboard URL; full 3-URL yesterday/today backfill runs every 60s
    const urls = needFullBackfill ? [
        "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=400",
        `https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=400&dates=${_ymdShiftEst(-1)}`,
        `https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=400&dates=${_ymdShiftEst(0)}`
    ] : [
        "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard?groups=50&limit=400"
    ];

    const seenEvIds = new Set();
    const freshEventsList = [];
    const cache = HoopsState.espnScoreCache.gamesByKey;

    const results = await Promise.allSettled(
        urls.map(u => fetch(u, { cache: "no-store" }).then(r => (r.ok ? r.json() : null)))
    );

    results.forEach(r => {
        if (r.status !== "fulfilled" || !r.value || !Array.isArray(r.value.events)) return;
        r.value.events.forEach(ev => {
            const eid = String(ev.id || "");
            if (eid && seenEvIds.has(eid)) return;
            if (eid) seenEvIds.add(eid);

            const comp = (ev.competitions && ev.competitions[0]) || {};
            const competitors = comp.competitors || [];
            const homeObj = competitors.find(c => c.homeAway === "home");
            const awayObj = competitors.find(c => c.homeAway === "away");
            if (!homeObj || !awayObj) return;

            const hTeam = homeObj.team || {};
            const aTeam = awayObj.team || {};
            const rawHomeCode = String(hTeam.abbreviation || "").toUpperCase();
            const rawAwayCode = String(aTeam.abbreviation || "").toUpperCase();
            const homeCode = canonHoopsCode(rawHomeCode);
            const awayCode = canonHoopsCode(rawAwayCode);
            const homeScore = parseFloat(homeObj.score || "0");
            const awayScore = parseFloat(awayObj.score || "0");
            const stObj = (comp.status && comp.status.type) ? comp.status : (ev.status || {});
            const state = (stObj.type && stObj.type.state) || "pre";
            const shortDetail = (stObj.type && stObj.type.shortDetail) || "";
            const period = Number(stObj.period || 1);
            const displayClock = String(stObj.displayClock || "");
            const elapsedFrac = parseLiveElapsedFrac(period, displayClock, shortDetail, "ncaab");
            const venue = comp.venue || {};
            const addr = venue.address || {};
            const dateIso = String(comp.date || ev.date || "").slice(0, 10);

            const hVars = buildHoopsNameVariants(hTeam.displayName, hTeam.shortDisplayName, hTeam.location, hTeam.name);
            const aVars = buildHoopsNameVariants(aTeam.displayName, aTeam.shortDisplayName, aTeam.location, aTeam.name);

            const sitCbb = comp.situation || {};
            const lastPlayText = String((sitCbb.lastPlay && sitCbb.lastPlay.text) || "").trim();
            _recordCanonicalLiveScore(eid, {
                state, espnHomeScore: homeScore, espnAwayScore: awayScore,
                period, displayClock, shortDetail, elapsedFrac, source: "scoreboard"
            }, true);
            const baseObj = {
                eventId: eid,
                league: "NCAAB",
                dateIso,
                homeCode, awayCode, homeScore, awayScore, state, shortDetail,
                period, displayClock, elapsedFrac,
                lastPlayText,
                scoreStr: `${awayCode} ${awayScore} - ${homeCode} ${homeScore}`,
                neutralSite: Boolean(comp.neutralSite),
                venueName: venue.fullName || "",
                venueCity: addr.city || "",
                venueState: addr.state || "",
                indoor: venue.indoor !== undefined ? Boolean(venue.indoor) : true,
                swapped: false,
                _homeVars: hVars,
                _awayVars: aVars
            };
            const revObj = Object.assign({}, baseObj, {
                homeCode: awayCode, awayCode: homeCode,
                homeScore: awayScore, awayScore: homeScore,
                scoreStr: `${homeCode} ${homeScore} - ${awayCode} ${awayScore}`,
                swapped: true,
                _homeVars: aVars,
                _awayVars: hVars
            });

            freshEventsList.push({ baseObj, revObj });

            const aCodes = Array.from(new Set([awayCode, rawAwayCode].filter(Boolean)));
            const hCodes = Array.from(new Set([homeCode, rawHomeCode].filter(Boolean)));
            const prefixes = ["any"];
            if (dateIso) {
                prefixes.unshift(dateIso);
                const dMs = Date.parse(`${dateIso}T12:00:00Z`);
                if (!isNaN(dMs)) {
                    prefixes.push(new Date(dMs - 86400000).toISOString().slice(0, 10));
                    prefixes.push(new Date(dMs + 86400000).toISOString().slice(0, 10));
                }
            }

            prefixes.forEach(pref => {
                aCodes.forEach(ac => {
                    hCodes.forEach(hc => {
                        const kd = `${pref}|${ac}@${hc}`;
                        const kr = `${pref}|${hc}@${ac}`;
                        if (pref === dateIso || !cache[kd]) cache[kd] = baseObj;
                        if (!cache[kr]) cache[kr] = revObj;
                        if (pref === "any") {
                            cache[`${ac}@${hc}`] = baseObj;
                            if (!cache[`${hc}@${ac}`]) cache[`${hc}@${ac}`] = revObj;
                        }
                    });
                });
                aVars.forEach(av => {
                    hVars.forEach(hv => {
                        const kd = `${pref}|name:${av}__${hv}`;
                        const kr = `${pref}|name:${hv}__${av}`;
                        if (pref === dateIso || !cache[kd]) cache[kd] = baseObj;
                        if (!cache[kr]) cache[kr] = revObj;
                        if (pref === "any") {
                            cache[`name:${av}__${hv}`] = baseObj;
                            if (!cache[`name:${hv}__${av}`]) cache[`name:${hv}__${av}`] = revObj;
                        }
                    });
                });
            });
        });
    });

    if (freshEventsList.length > 0) {
        if (needFullBackfill) {
            HoopsState.espnScoreCache.eventsList = freshEventsList;
        } else {
            const byEid = new Map((HoopsState.espnScoreCache.eventsList || []).map(x => [x.baseObj.eventId, x]));
            freshEventsList.forEach(x => byEid.set(x.baseObj.eventId, x));
            HoopsState.espnScoreCache.eventsList = Array.from(byEid.values());
        }
    }

    const hasLiveHoops = (HoopsState.espnScoreCache.eventsList || []).some(x => x && x.baseObj && x.baseObj.state === "in");
    const hoopsSig = (HoopsState.espnScoreCache.eventsList || [])
        .map(x => x && x.baseObj ? `${x.baseObj.eventId}:${x.baseObj.state}:${x.baseObj.scoreStr}:${x.baseObj.shortDetail}:${x.baseObj.lastPlayText || ""}` : "")
        .join("|");
    const hoopsStateSig = (HoopsState.espnScoreCache.eventsList || [])
        .map(x => x && x.baseObj ? `${x.baseObj.eventId}:${x.baseObj.state}` : "")
        .join("|");
    const hoopsStateChanged = (hoopsStateSig !== HoopsState.espnScoreCache.lastStateSig);
    if (hoopsSig !== HoopsState.espnScoreCache.lastSig || force) {
        HoopsState.espnScoreCache.lastSig = hoopsSig;
        HoopsState.espnScoreCache.lastStateSig = hoopsStateSig;
        if (AppState.activeSport === "ncaab") {
            const winY = window.scrollY;
            if ((hoopsStateChanged || force) && hasLiveHoops && HoopsState.rawPayload && !_isUserDraggingDaVinciSlider()) {
                recalculateHoopsAndRenderAll();
            } else {
                renderHoopsPicksFeed();
                if (!patchLiveInspectorBannerInPlace("ncaab") && !_isUserDraggingDaVinciSlider()) {
                    renderHoopsPickInspector();
                }
                if (hoopsStateChanged || force) renderHoopsHistoricalLedger();
                renderHoopsLiveBottomTicker();
            }
            if (Math.abs(window.scrollY - winY) > 4) window.scrollTo(0, winY);
        }
    }
    if (hasLiveHoops && AppState.activeSport === "ncaab") {
        syncLiveOddsForActiveSport(false);
        syncSelectedLivePbp(false);
        syncAllLiveBoardScores(false);
    }
}

function getHoopsEspnMatch(awayCode, homeCode, awayFull = "", homeFull = "", dateIso = "") {
    const cache = HoopsState.espnScoreCache.gamesByKey;
    const rawAc = String(awayCode || "").trim().toUpperCase();
    const rawHc = String(homeCode || "").trim().toUpperCase();
    const ac = canonHoopsCode(rawAc);
    const hc = canonHoopsCode(rawHc);
    const dt = String(dateIso || "").slice(0, 10);
    const prefixes = dt ? [dt, "any"] : ["any"];

    const aVars = buildHoopsNameVariants(awayFull);
    const hVars = buildHoopsNameVariants(homeFull);

    for (const pref of prefixes) {
        for (const av of aVars) {
            for (const hv of hVars) {
                const hit = cache[`${pref}|name:${av}__${hv}`];
                if (hit) return _resolveFreshEspnMatch(hit);
            }
        }
        for (const ak of [ac, rawAc]) {
            for (const hk of [hc, rawHc]) {
                if (!ak || !hk) continue;
                const hit = cache[`${pref}|${ak}@${hk}`];
                if (hit) return _resolveFreshEspnMatch(hit);
            }
        }
    }

    // Token-overlap fuzzy fallback across cached ESPN MBB events
    const list = HoopsState.espnScoreCache.eventsList || [];
    if (list.length === 0 || (!awayFull && !homeFull)) return null;
    const targetMs = dt ? Date.parse(`${dt}T12:00:00Z`) : NaN;
    let best = null;
    let bestSc = 0.0;
    for (let i = 0; i < list.length; i++) {
        const { baseObj, revObj } = list[i];
        if (!isNaN(targetMs) && baseObj.dateIso) {
            const evMs = Date.parse(`${baseObj.dateIso}T12:00:00Z`);
            if (!isNaN(evMs) && Math.abs(evMs - targetMs) > 1.5 * 86400000) continue;
        }
        const sa1 = _hoopsTeamMatchScore(awayFull, awayCode, baseObj._awayVars, baseObj.awayCode);
        const sh1 = _hoopsTeamMatchScore(homeFull, homeCode, baseObj._homeVars, baseObj.homeCode);
        if (sa1 >= 0.72 && sh1 >= 0.72 && (sa1 + sh1 + 0.02) > bestSc) {
            bestSc = sa1 + sh1 + 0.02;
            best = baseObj;
        }
        const sa2 = _hoopsTeamMatchScore(awayFull, awayCode, revObj._awayVars, revObj.awayCode);
        const sh2 = _hoopsTeamMatchScore(homeFull, homeCode, revObj._homeVars, revObj.homeCode);
        if (sa2 >= 0.72 && sh2 >= 0.72 && (sa2 + sh2) > bestSc) {
            bestSc = sa2 + sh2;
            best = revObj;
        }
    }
    return _resolveFreshEspnMatch(best);
}

function isHoopsGameFinal(g) {
    if (!g) return false;
    if (g.status === "FINAL") return true;
    const dt = g.slateDate || String(g.commenceTime || g.commence_time || "").slice(0, 10);
    const m = getHoopsEspnMatch(g.awayTeam || g.away_team, g.homeTeam || g.home_team, g.awayFullName || g.away_full_name, g.homeFullName || g.home_full_name, dt);
    return Boolean(m && m.state === "post");
}

// ==========================================
// ISOLATED HOOPS DATA POLLING (./hoops_data.json)
// ==========================================
async function pollHoopsDataFeed() {
    let textData = "";
    try {
        const resp = await fetch(`./hoops_data.json?t=${Date.now()}`, { cache: "no-store" });
        if (!resp.ok) {
            HoopsState.feedStatus = "missing";
            if (AppState.activeSport === "ncaab") renderAllHoopsViews();
            return;
        }
        textData = await resp.text();
    } catch (err) {
        HoopsState.feedStatus = "missing";
        if (AppState.activeSport === "ncaab") renderAllHoopsViews();
        return;
    }

    if (textData !== HoopsState.lastDataHash) {
        try {
            HoopsState.rawPayload = JSON.parse(textData);
            HoopsState.lastDataHash = textData;
            HoopsState.feedStatus = "ready";
        } catch (parseErr) {
            console.error("DixPix hoops_data.json Parse Error:", parseErr);
            return;
        }
        recalculateHoopsAndRenderAll();
    } else if (AppState.activeSport === "ncaab") {
        renderAllHoopsViews();
    }
}

function startHoopsPollingIfNeeded() {
    if (HoopsState.pollingStarted) return;
    HoopsState.pollingStarted = true;
    pollHoopsDataFeed();
    syncEspnHoopsLiveScores(true);
    startAdaptiveLiveLoop();
    setInterval(() => {
        if (!document.hidden && AppState.activeSport === "ncaab") pollHoopsDataFeed();
    }, 60000);
}

// ==========================================
// HOOPS ARENA / ALTITUDE IMPACT & PILLS
// ==========================================
function computeHoopsArenaImpact(m7, m8, m11) {
    const zone = Number((m11 && m11.zoneNumber) || 1);
    const isAsc = !m11 || m11.direction !== "DESCENT";
    const sightPen = Number((m7 && m7.sightlineEfgDeltaPct) || 0);
    const psiShift = Number((m7 && m7.ballPsiShiftPct) || 0);
    const fatigue = Number((m8 && m8.fatigueTotalDragPts) || 0);
    const isNeu = Boolean(m7 && m7.isNeutralSite);

    let score = 2.0;
    if (zone >= 7 && isAsc) score += 5.5 + (zone - 7) * 0.6;
    else if (zone >= 7) score += 2.8;
    score += Math.min(3.2, Math.abs(sightPen) * 1.15);
    score += Math.min(2.5, Math.abs(fatigue) * 0.85);
    score = Number(Math.min(10.0, Math.max(1.0, score)).toFixed(1));

    const isEdge = (zone >= 7 || Math.abs(sightPen) >= 1.5 || Math.abs(fatigue) >= 1.2 || psiShift >= 12.0);
    let summary = "";
    if (zone >= 7 && isAsc) {
        summary = `Zone ${zone} Mountain Ascent at ${m7.venueLabel} (${m7.venueElevFeet.toLocaleString()} ft, net +${Math.abs(m11.deltaFeet).toLocaleString()} ft) triggers 2H hypoxic leg fatigue & ${psiShift}% ball-PSI air drop.`;
    } else if (Math.abs(sightPen) >= 2.0) {
        summary = `${m7.sightlineType.toUpperCase()} sightlines at ${m7.venueLabel} apply ${sightPen}% eFG 3PT backdrop drag (${fmtSigned(m7.sightlineTotalPts, 1)} pts to total).`;
    } else if (Math.abs(fatigue) >= 1.2) {
        summary = `Compressed MTE / B2B leg at ${m7.venueLabel} applies ${fmtSigned(fatigue, 1)} pts leg-fatigue drag.`;
    } else {
        summary = `${isNeu ? "Neutral court" : "Campus gym"}: ${m7.venueLabel} (${m7.venueElevFeet.toLocaleString()} ft · ρ ${m7.airDensityRho} kg/m³).`;
    }
    return { score, isEdge, summary };
}

function renderHoopsVenuePillHTML(g) {
    if (!g) return "";
    const pills = [];
    const m7 = g.m7 || {};
    const m11 = g.m11 || {};
    const m8 = g.m8 || {};
    if (m7.isNeutralSite) {
        pills.push(`<span class="weather-pill edge">Neutral${m7.sightlineType === "ballroom" ? " Ballroom" : (m7.sightlineType === "dome" ? " Dome" : "")}</span>`);
    }
    if (m11.zoneNumber >= 7) {
        if (m11.direction === "DESCENT") {
            pills.push(`<span class="weather-pill">↓-${Math.abs(m11.deltaFeet || 0).toLocaleString()}ft Z${m11.zoneNumber}</span>`);
        } else {
            pills.push(`<span class="weather-pill edge">${(m7.venueElevFeet || 0).toLocaleString()}ft Z${m11.zoneNumber}</span>`);
        }
    }
    if (m8.awayB2B || m8.homeB2B) {
        pills.push(`<span class="weather-pill freeze">B2B / MTE</span>`);
    }
    if (pills.length === 0) {
        pills.push(`<span class="weather-pill">${m7.venueLocation || m7.venueName || "Campus"}</span>`);
    }
    const tipKey = registerTipHTML(`hwx_${g.gameId}`, `
        <div class="dp-pop-head"><span>SYNCED VENUE &amp; ARENA PHYSICS</span><span>${m7.venueElevFeet ? m7.venueElevFeet.toLocaleString() + " ft" : "--"}</span></div>
        <div class="dp-pop-why">${g.arenaImpact.summary}</div>
        <div class="dp-pop-rows">
            ${_popRow("Arena", m7.venueLabel || "Campus Arena")}
            ${_popRow("Court Type", m7.isNeutralSite ? `Neutral (${m7.sightlineType})` : "Campus Home Court (3.25 HFA)")}
            ${_popRow("Indoor Air Density (ρ)", `${m7.airDensityRho} kg/m³ (PSI shift ${m7.ballPsiShiftPct}%)`)}
            ${_popRow("Sightline 3PT Mod", `${fmtSigned(m7.sightlineEfgDeltaPct, 1)}% eFG (${fmtSigned(m7.sightlineTotalPts, 1)} pts)`)}
            ${_popRow("10-Zone Net Δh", `Z${m11.zoneNumber} ${m11.direction} (${m11.deltaFeet >= 0 ? "+" : ""}${m11.deltaFeet} ft)`)}
        </div>
    `);
    return `<span class="has-tip" data-tip-key="${tipKey}" style="display:inline-flex; align-items:center; gap:5px; flex-wrap:wrap;">${pills.join(" ")}</span>`;
}

// ==========================================
// HOOPS MASTER CALCULATION PIPELINE (1:1 WITH math_engine.js v335 DixPixNcaabEngine)
// ==========================================
function isHoopsRankedGame(game) {
    const ht = (game.team_telemetry && game.team_telemetry.home) || {};
    const at = (game.team_telemetry && game.team_telemetry.away) || {};
    return Boolean((ht.poll_rank && ht.poll_rank <= 25) || (at.poll_rank && at.poll_rank <= 25) || game.is_top25);
}

function isHoopsPowerGame(game) {
    const ht = (game.team_telemetry && game.team_telemetry.home) || {};
    const at = (game.team_telemetry && game.team_telemetry.away) || {};
    const hc = String(ht.conference || game.home_conf || "").toUpperCase();
    const ac = String(at.conference || game.away_conf || "").toUpperCase();
    return HOOPS_POWER_CONFS.has(hc) || HOOPS_POWER_CONFS.has(ac) || isHoopsRankedGame(game);
}

function recalculateHoopsAndRenderAll() {
    if (!HoopsState.rawPayload || !Array.isArray(HoopsState.rawPayload.games)) {
        HoopsState.processedGames = [];
        HoopsState.processedProps = [];
        HoopsState.flagshipFivePack = [];
        HoopsState.porkysFivePack = [];
        if (AppState.activeSport === "ncaab") renderAllHoopsViews();
        return;
    }

    const mode = AppState.activeMode;
    const eng = DixPixNcaabEngine;
    HoopsState.processedGames = [];
    HoopsState.processedProps = [];

    // Deduplicate duplicate feed cards (e.g. L-IL @ FAU vs LOYC @ FAU) by canonical team pair + EST date
    const _dedupedRawGames = (() => {
        const scoreGame = (gm) => {
            const ht = (gm.team_telemetry && gm.team_telemetry.home) || {};
            const at = (gm.team_telemetry && gm.team_telemetry.away) || {};
            const ratedBoth = (Number(ht.games_played || 0) > 0 && Number(at.games_played || 0) > 0) ? 100 : 0;
            const notUnrated = gm.unrated_team_alert ? 0 : 40;
            const notDiv = (gm.v250_model && gm.v250_model.sp_tier === "DIVERGENCE") ? 0 : 30;
            const hasTime = (gm.commence_time && String(gm.commence_time).length >= 16) ? 15 : 0;
            const hasMl = (Array.isArray(gm.props_board) && gm.props_board.some(p => p.market_type === "moneyline")) ? 10 : 0;
            return ratedBoth + notUnrated + notDiv + hasTime + hasMl;
        };
        const sortedRaw = [...HoopsState.rawPayload.games].sort((a, b) => scoreGame(b) - scoreGame(a));
        const seenPairs = new Set();
        const kept = [];
        sortedRaw.forEach(gm => {
            const ac = canonHoopsCode(gm.away_team || "");
            const hc = canonHoopsCode(gm.home_team || "");
            const an = canonHoopsName(gm.away_full_name || "") || ac.toLowerCase();
            const hn = canonHoopsName(gm.home_full_name || "") || hc.toLowerCase();
            const dtEst = _hoopsEntryEstDate(gm);
            const codeSig = (ac && hc) ? `${[ac, hc].sort().join("__")}_${dtEst}` : "";
            const nameSig = `${[an, hn].sort().join("__")}_${dtEst}`;
            if ((codeSig && seenPairs.has(codeSig)) || seenPairs.has(nameSig)) return;
            if (codeSig) seenPairs.add(codeSig);
            seenPairs.add(nameSig);
            const _espnChk = getHoopsEspnMatch(ac, hc, gm.away_full_name || ac, gm.home_full_name || hc, dtEst);
            const _freezeKey = `CBB:${codeSig || nameSig}`;
            const _ledAll = (HoopsState.rawPayload.historical_ledger && HoopsState.rawPayload.historical_ledger.entries) || {};
            let _ledFallback = null;
            if (isCardLockedWindow(gm.commence_time, _espnChk, gm) && !LIVE_STREAM_CACHE.frozenCardByKey[_freezeKey]) {
                const _lEntry = Object.values(_ledAll).find(le => {
                    if (!le || le.status === "FINAL" || !le.pre_tip_snapshot || !le.pre_tip_snapshot.v250_model) return false;
                    const lac = canonHoopsCode(le.away_team || "");
                    const lhc = canonHoopsCode(le.home_team || "");
                    const ldt = _hoopsEntryEstDate(le);
                    const lcs = (lac && lhc) ? `${[lac, lhc].sort().join("__")}_${ldt}` : "";
                    return (codeSig && lcs === codeSig);
                });
                if (_lEntry && _lEntry.pre_tip_snapshot) {
                    const _sn = _lEntry.pre_tip_snapshot;
                    const _vm = _sn.v250_model || {};
                    const _vHsp = Number(_sn.vegas_home_sp !== undefined && _sn.vegas_home_sp !== null ? _sn.vegas_home_sp : (_vm.vegas_home_sp || 0));
                    const _vTot = Number(_sn.vegas_tot !== undefined && _sn.vegas_tot !== null ? _sn.vegas_tot : (_vm.vegas_tot || 144.5));
                    const _sr = _lEntry.spread_record || {};
                    const _tr = _lEntry.total_record || {};
                    const _mr = _lEntry.ml_record || {};
                    const _pH = (_vm.pick_home !== undefined) ? Boolean(_vm.pick_home) : Boolean(_sr.is_home);
                    const _spT = String(_sr.tier_badge || _vm.sp_tier || "TOO_CLOSE");
                    const _totT = String(_tr.tier_badge || _vm.tot_tier || "TOO_CLOSE");
                    const _spOpp = _spT === "DIVERGENCE" ? "DIVERGENCE" : "TOO_CLOSE";
                    const _fProps = [
                        { player: `${hc} Spread (${fmtSigned(_vHsp, 1)})`, team: hc, market_type: "spread", is_home_spread: true, is_away_player: false, base_line: _vHsp, open_line: _sn.open_home_sp ?? null, base_odds_over: -110, base_odds_under: -110, tier_badge: _pH ? _spT : _spOpp, divergence_quarantined: (_spT === "DIVERGENCE"), conv_tier: _pH ? (_vm.conv_tier || "") : "", conv_label: _pH ? (_vm.conv_label || "") : "", conv_priority: _pH ? Number(_vm.conv_priority || 0) : 0 },
                        { player: `${ac} Spread (${fmtSigned(-_vHsp, 1)})`, team: ac, market_type: "spread", is_home_spread: false, is_away_player: true, base_line: -_vHsp, open_line: (_sn.open_home_sp != null ? -Number(_sn.open_home_sp) : null), base_odds_over: -110, base_odds_under: -110, tier_badge: !_pH ? _spT : _spOpp, divergence_quarantined: (_spT === "DIVERGENCE"), conv_tier: !_pH ? (_vm.conv_tier || "") : "", conv_label: !_pH ? (_vm.conv_label || "") : "", conv_priority: !_pH ? Number(_vm.conv_priority || 0) : 0 },
                        { player: `${ac}@${hc} Total (${_vm.tot_dir || _tr.direction || "O"} ${_vTot})`, team: hc, market_type: "total", is_away_player: false, base_line: _vTot, open_line: _sn.open_tot ?? null, base_odds_over: -110, base_odds_under: -110, tier_badge: _totT, divergence_quarantined: (_totT === "DIVERGENCE"), conv_tier: _totT === "SMASH" ? "TOT_SMASH" : "", conv_label: _vm.tot_trigger_label || "", conv_priority: Number(_vm.tot_priority || 0) }
                    ];
                    if (_mr.ml_odds !== null && _mr.ml_odds !== undefined) {
                        const _mlTm = canonHoopsCode(_mr.pick_team || hc);
                        const _mlPx = Math.round(Number(_mr.ml_odds));
                        _fProps.push({ player: `${_mlTm} ML (${_mlPx > 0 ? "+" : ""}${_mlPx})`, team: _mlTm, market_type: "moneyline", is_away_player: (_mlTm !== hc), base_line: 0, base_odds_over: _mlPx, base_odds_under: -110, is_underdog: (_mlPx > 0), divergence_quarantined: (_spT === "DIVERGENCE"), tier_badge: _spT === "DIVERGENCE" ? "DIVERGENCE" : "" });
                    }
                    _ledFallback = Object.assign({}, gm, {
                        is_card_locked: true, locked_at_utc: _sn.locked_at_utc || "",
                        v250_model: _vm, props_board: _fProps
                    });
                }
            }
            kept.push(_applyBrowserCardFreeze(_freezeKey, gm, _espnChk, _ledFallback));
        });

        // LIVE CARRY-FORWARD RECOVERY: Resurrect any in-progress Men's CBB game that dropped out of rawPayload.games
        // after tip-off but is still live/non-FINAL in historical_ledger.entries with a frozen pre_tip_snapshot!
        const ledEnts = (HoopsState.rawPayload.historical_ledger && HoopsState.rawPayload.historical_ledger.entries) || {};
        const nowMs = Date.now();
        Object.keys(ledEnts).forEach(lid => {
            const e = ledEnts[lid];
            if (!e || e.status === "FINAL") return;
            const snap = e.pre_tip_snapshot;
            if (!snap || !snap.v250_model) return;
            const ac = canonHoopsCode(e.away_team || "");
            const hc = canonHoopsCode(e.home_team || "");
            const af = e.away_full_name || ac;
            const hf = e.home_full_name || hc;
            const dtEst = _hoopsEntryEstDate(e);
            const codeSig = (ac && hc) ? `${[ac, hc].sort().join("__")}_${dtEst}` : "";
            const nameSig = `${[canonHoopsName(af) || ac.toLowerCase(), canonHoopsName(hf) || hc.toLowerCase()].sort().join("__")}_${dtEst}`;
            if ((codeSig && seenPairs.has(codeSig)) || seenPairs.has(nameSig)) return;

            const commMs = e.commence_time ? Date.parse(e.commence_time) : NaN;
            const hrsSince = !isNaN(commMs) ? ((nowMs - commMs) / 3600000) : 99;
            const espnM = getHoopsEspnMatch(ac, hc, af, hf, String(e.date_label || e.commence_time || "").slice(0, 10));
            if (espnM && espnM.state === "post") return;
            const isLiveNow = Boolean(espnM && espnM.state === "in");
            if (!isLiveNow && !(hrsSince >= -0.05 && hrsSince <= 4.5)) return;

            const vm = snap.v250_model || {};
            const vHsp = Number(snap.vegas_home_sp !== undefined && snap.vegas_home_sp !== null ? snap.vegas_home_sp : (vm.vegas_home_sp || 0));
            const vTot = Number(snap.vegas_tot !== undefined && snap.vegas_tot !== null ? snap.vegas_tot : (vm.vegas_tot || 144.5));
            const oHsp = (snap.open_home_sp !== undefined) ? snap.open_home_sp : null;
            const oTot = (snap.open_tot !== undefined) ? snap.open_tot : null;
            const sr = e.spread_record || {};
            const tr = e.total_record || {};
            const mr = e.ml_record || {};
            const pickHome = (vm.pick_home !== undefined) ? Boolean(vm.pick_home) : Boolean(sr.is_home);
            const spTier = String(sr.tier_badge || vm.sp_tier || "TOO_CLOSE");
            const totTier = String(tr.tier_badge || vm.tot_tier || "TOO_CLOSE");
            const spOppB = spTier === "DIVERGENCE" ? "DIVERGENCE" : "TOO_CLOSE";

            const propsB = [
                {
                    player: `${hc} Spread (${fmtSigned(vHsp, 1)})`,
                    team: hc, market_type: "spread", is_home_spread: true, is_away_player: false,
                    base_line: vHsp, open_line: oHsp, base_odds_over: -110, base_odds_under: -110,
                    tier_badge: pickHome ? spTier : spOppB,
                    divergence_quarantined: (spTier === "DIVERGENCE"),
                    conv_tier: pickHome ? (vm.conv_tier || "") : "",
                    conv_label: pickHome ? (vm.conv_label || "") : "",
                    conv_priority: pickHome ? Number(vm.conv_priority || 0) : 0
                },
                {
                    player: `${ac} Spread (${fmtSigned(-vHsp, 1)})`,
                    team: ac, market_type: "spread", is_home_spread: false, is_away_player: true,
                    base_line: -vHsp, open_line: (oHsp !== null ? -Number(oHsp) : null), base_odds_over: -110, base_odds_under: -110,
                    tier_badge: !pickHome ? spTier : spOppB,
                    divergence_quarantined: (spTier === "DIVERGENCE"),
                    conv_tier: !pickHome ? (vm.conv_tier || "") : "",
                    conv_label: !pickHome ? (vm.conv_label || "") : "",
                    conv_priority: !pickHome ? Number(vm.conv_priority || 0) : 0
                },
                {
                    player: `${ac}@${hc} Total (${vm.tot_dir || tr.direction || "O"} ${vTot})`,
                    team: hc, market_type: "total", is_away_player: false,
                    base_line: vTot, open_line: oTot, base_odds_over: -110, base_odds_under: -110,
                    tier_badge: totTier,
                    divergence_quarantined: (totTier === "DIVERGENCE"),
                    conv_tier: totTier === "SMASH" ? "TOT_SMASH" : "",
                    conv_label: vm.tot_trigger_label || "",
                    conv_priority: Number(vm.tot_priority || 0)
                }
            ];
            if (mr.ml_odds !== null && mr.ml_odds !== undefined) {
                const mlTm = canonHoopsCode(mr.pick_team || hc);
                const mlIsH = (mlTm === hc);
                const mlPx = Math.round(Number(mr.ml_odds));
                propsB.push({
                    player: `${mlTm} ML (${mlPx > 0 ? "+" : ""}${mlPx})`,
                    team: mlTm, market_type: "moneyline", is_away_player: !mlIsH,
                    base_line: 0, base_odds_over: mlPx, base_odds_under: -110,
                    is_underdog: (mlPx > 0),
                    divergence_quarantined: (spTier === "DIVERGENCE"),
                    tier_badge: spTier === "DIVERGENCE" ? "DIVERGENCE" : ""
                });
            }
            const envL = snap.environmental_payload || {};
            const ttL = snap.team_telemetry || {};
            if (codeSig) seenPairs.add(codeSig);
            seenPairs.add(nameSig);
            kept.push({
                game_id: e.game_id || lid,
                league: "NCAAB",
                away_team: ac, home_team: hc,
                away_full_name: af, home_full_name: hf,
                unrated_team_alert: false,
                commence_time: e.commence_time || "",
                tipoff_local_hour: 19,
                neutral_site: Boolean(snap.neutral_site || e.neutral_site),
                postseason_regime: e.postseason_regime || "REGULAR",
                tournament_round: "",
                odds_source: snap.odds_source || "locked_receipt",
                open_home_sp: oHsp, open_tot: oTot,
                spread_steam_home: oHsp !== null ? Number((vHsp - Number(oHsp)).toFixed(1)) : 0,
                total_steam: oTot !== null ? Number((vTot - Number(oTot)).toFixed(1)) : 0,
                venue_name: snap.venue_name || envL.venue_name || e.venue_name || "",
                venue_city: envL.venue_city || "", venue_state: envL.venue_state || "",
                venue_elev_m: snap.venue_elev_m !== undefined ? snap.venue_elev_m : envL.elevation_m,
                sightline_type: snap.sightline_type || envL.sightline_type || "campus",
                is_top25: Boolean((ttL.home && ttL.home.poll_rank) || (ttL.away && ttL.away.poll_rank)),
                home_conf: (ttL.home && ttL.home.conference) || "",
                away_conf: (ttL.away && ttL.away.conference) || "",
                environmental_payload: envL,
                circadian_payload: snap.circadian_payload || {},
                team_telemetry: ttL,
                v250_model: vm,
                props_board: propsB,
                _restoredFromLedger: true
            });
        });
        return kept;
    })();

    _dedupedRawGames.forEach(game => {
        try {
            const awayCode = String(game.away_team || "").toUpperCase();
            const homeCode = String(game.home_team || "").toUpperCase();
            const awayFull = game.away_full_name || awayCode;
            const homeFull = game.home_full_name || homeCode;

            // Live ESPN venue/neutral cross-check so location stays synced even if odds feed lags
            const espnMatch = getHoopsEspnMatch(awayCode, homeCode, awayFull, homeFull);
            const isNeutral = Boolean(game.neutral_site || (espnMatch && espnMatch.neutralSite));
            const envPayload = Object.assign({}, game.environmental_payload || {});
            const circPayload = Object.assign({}, game.circadian_payload || {});
            const homeTel = (game.team_telemetry && game.team_telemetry.home) || {};
            const awayTel = (game.team_telemetry && game.team_telemetry.away) || {};

            const venueMeta = {
                venue_name: game.venue_name || (espnMatch && espnMatch.venueName) || envPayload.venue_name || `${homeCode} Arena`,
                venue_city: game.venue_city || (espnMatch && espnMatch.venueCity) || envPayload.venue_city || "",
                venue_state: game.venue_state || (espnMatch && espnMatch.venueState) || envPayload.venue_state || "",
                elevation_m: game.venue_elev_m !== undefined ? game.venue_elev_m : envPayload.elevation_m,
                sightline_type: game.sightline_type || envPayload.sightline_type || (isNeutral ? "neutral_arena" : "campus"),
                neutral_site: isNeutral
            };

            let vegasHomeSpread = 0.0;
            let vegasTotalLine = 144.5;
            if (Array.isArray(game.props_board)) {
                const hs = game.props_board.find(p => p.market_type === "spread" && (p.player.startsWith(`${homeCode} `) || p.is_home_spread));
                const as_ = game.props_board.find(p => p.market_type === "spread" && (p.player.startsWith(`${awayCode} `) || !p.is_home_spread));
                if (hs && hs.base_line !== undefined) vegasHomeSpread = Number(hs.base_line);
                else if (as_ && as_.base_line !== undefined) vegasHomeSpread = -Number(as_.base_line);
                const totObj = game.props_board.find(p => p.market_type === "total");
                if (totObj && totObj.base_line !== undefined) vegasTotalLine = Number(totObj.base_line);
            }

            const m7 = eng.arenaPhysics(envPayload, venueMeta);
            const m8 = eng.scheduleStrain(circPayload, game.tipoff_local_hour || 19, isNeutral);
            const m11Tip = eng.elevationAndFatigue(envPayload, circPayload, homeTel, awayTel, "tip", 0.0, isNeutral);
            const m11Bd = eng.elevationAndFatigue(envPayload, circPayload, homeTel, awayTel, "balls_deep", 0.0, isNeutral);
            const m11 = (mode === "tip") ? m11Tip : m11Bd;

            const m12Tip = eng.turnoverBlockCloser({ home: homeTel, away: awayTel }, "tip", 0.0);
            const m12Bd = eng.turnoverBlockCloser({ home: homeTel, away: awayTel }, "balls_deep", 0.0);
            const m12 = (mode === "tip") ? m12Tip : m12Bd;

            const gameWithNeutral = Object.assign({}, game, { neutral_site: isNeutral });
            const m9Base = eng.fairMargin(gameWithNeutral, m7, m8, m11Tip, m12Tip, "tip", vegasHomeSpread, 0.0);
            const m9Bd = eng.fairMargin(gameWithNeutral, m7, m8, m11Bd, m12Bd, "balls_deep", vegasHomeSpread, 0.0);
            // v274.2 UNIFIED PROJECTION LOCK: Wire Balls Deep projection directly into Tip for Men's CBB too!
            const m9 = m9Bd;
            const b3Local = (typeof eng.block3Convergence === "function")
                ? eng.block3Convergence(gameWithNeutral, vegasHomeSpread, m9Base.fairHomeSpread, vegasTotalLine, m9Base.pureTipTotal, m8, m11Bd, m12Bd)
                : { spTier: "TOO_CLOSE", convTier: "TEASE", convLabel: "", convPriority: 0, hotStreakVeto: false, isDivQ: false, pzEdgeHome: 0, isMature: false, minGp: 0, totTier: "TOO_CLOSE", totDivQ: false, totTriggerLabel: "", totPriority: 0 };
            const _vmCbb = (game && game.v250_model && typeof game.v250_model === "object") ? game.v250_model : null;
            const b3 = (_vmCbb && _vmCbb.sp_tier) ? Object.assign({}, b3Local, {
                spTier: String(_vmCbb.sp_tier || b3Local.spTier || "TOO_CLOSE"),
                convTier: String(_vmCbb.conv_tier !== undefined ? _vmCbb.conv_tier : (b3Local.convTier || "TEASE")),
                convLabel: String(_vmCbb.conv_label !== undefined ? _vmCbb.conv_label : (b3Local.convLabel || "")),
                convPriority: Number(_vmCbb.conv_priority !== undefined ? _vmCbb.conv_priority : (b3Local.convPriority || 0)),
                hotStreakVeto: Boolean(_vmCbb.hot_streak_veto !== undefined ? _vmCbb.hot_streak_veto : b3Local.hotStreakVeto),
                reverseSteamVeto: Boolean(_vmCbb.reverse_steam_veto !== undefined ? _vmCbb.reverse_steam_veto : b3Local.reverseSteamVeto),
                pzEdgeHome: Number(_vmCbb.pz_edge_home !== undefined ? _vmCbb.pz_edge_home : (b3Local.pzEdgeHome || 0)),
                isMature: Boolean(_vmCbb.is_mature !== undefined ? _vmCbb.is_mature : b3Local.isMature),
                minGp: Number(_vmCbb.min_gp !== undefined ? _vmCbb.min_gp : (b3Local.minGp || 0)),
                totTier: String(_vmCbb.tot_tier || b3Local.totTier || "TOO_CLOSE"),
                totTriggerLabel: String(_vmCbb.tot_trigger_label !== undefined ? _vmCbb.tot_trigger_label : (b3Local.totTriggerLabel || "")),
                totPriority: Number(_vmCbb.tot_priority !== undefined ? _vmCbb.tot_priority : (b3Local.totPriority || 0)),
                postseasonRegime: String(_vmCbb.postseason_regime || b3Local.postseasonRegime || "REGULAR")
            }) : b3Local;

            const rawSc = (mode === "davinci" && HoopsState.daVinciScripts[game.game_id]) || { spreadDelta: 0.0, totalDelta: 0.0 };
            const dvScript = eng.daVinciScript(m9Bd.fairHomeSpread, m9Base.pureTipTotal, rawSc.spreadDelta, rawSc.totalDelta);
            const effHomeSp = m9.fairHomeSpread;
            const pickHomeMl = (effHomeSp <= 0);
            const mlWinProb = (typeof eng.mlWinProb === "function") ? eng.mlWinProb(Math.abs(effHomeSp)) : eng.winProb(Math.abs(effHomeSp));
            const isDogMl = Boolean((pickHomeMl && vegasHomeSpread > 0) || (!pickHomeMl && vegasHomeSpread < 0));

            const isTop25 = isHoopsRankedGame(game);
            const isPower = isHoopsPowerGame(game);
            const unratedTeam = Boolean(
                game.unrated_team_alert ||
                (homeTel.games_played !== undefined && Number(homeTel.games_played) === 0) ||
                (awayTel.games_played !== undefined && Number(awayTel.games_played) === 0)
            );
            const spreadDivPts = Number(Math.abs(m9Base.fairHomeSpread - vegasHomeSpread).toFixed(2));
            const divCap = isTop25 ? HOOPS_DIV_CAP_TOP25 : HOOPS_DIV_CAP_UNRANKED;
            const spreadQuarantined = Boolean(spreadDivPts > divCap || unratedTeam);
            const arenaImpact = computeHoopsArenaImpact(m7, m8, m11Bd);
            const slateDate = String(game.commence_time || "").slice(0, 10) || "Today";

            const gameRecord = {
                gameId: game.game_id,
                league: "NCAAB",
                isCardLocked: Boolean(game.is_card_locked),
                lockedAtUtc: game.locked_at_utc || "", 
                slateDate,
                matchup: `${awayCode} @ ${homeCode}`,
                awayTeam: awayCode,
                homeTeam: homeCode,
                awayFullName: awayFull,
                homeFullName: homeFull,
                awayRank: awayTel.poll_rank || null,
                homeRank: homeTel.poll_rank || null,
                isTop25,
                isPower,
                commenceTime: game.commence_time,
                tipoffShort: formatKickoffShort(game.commence_time),
                neutralSite: isNeutral,
                postseasonRegime: String(game.postseason_regime || (game.v250_model && game.v250_model.postseason_regime) || b3.postseasonRegime || "REGULAR").toUpperCase(),
                tournamentRound: String(game.tournament_round || ""),
                venueName: m7.venueName,
                venueLabel: m7.venueLabel,
                envPayload,
                circPayload,
                homeTel,
                awayTel,
                vegasHomeSpread,
                vegasTotalLine,
                openHomeSpread: (game.open_home_sp !== undefined && game.open_home_sp !== null) ? Number(game.open_home_sp) : null,
                openTotal: (game.open_tot !== undefined && game.open_tot !== null) ? Number(game.open_tot) : null,
                spreadSteamHome: Number(game.spread_steam_home || 0),
                totalSteam: Number(game.total_steam || 0),
                oddsSource: String(game.odds_source || ""),
                m7, m8, m9Base, m9Bd, m9, m11: m11Bd, m11Active: m11, m12: m12Bd, m12Active: m12,
                m13Details: m9Bd.m13Details,
                psiBd: Number((m9Bd.fairHomeSpread - m9Base.fairHomeSpread).toFixed(2)),
                baseTelemetryTotal: m9Base.pureTipTotal,
                arenaImpact,
                spreadDivergencePts: spreadDivPts,
                spreadQuarantined,
                unratedTeam,
                whyBullets: game.why_bullets || null,
                daVinciScript: dvScript,
                v250Model: game.v250_model || null,
                block3: b3,
                mlWinnerTeam: pickHomeMl ? homeCode : awayCode,
                mlWinnerProbPct: Number((mlWinProb * 100.0).toFixed(1)),
                mlIsUpset: Boolean(isDogMl && !spreadQuarantined && !unratedTeam)
            };
            HoopsState.processedGames.push(gameRecord);

            if (Array.isArray(game.props_board)) {
                game.props_board.forEach((prop, idx) => {
                    const propKey = `cbb_${game.game_id}_${prop.market_type}_${idx}`;
                    const m1 = calcVigFreeProbability(prop.base_odds_over || -110, prop.base_odds_under || -110);
                    const vegasLine = (prop.base_line !== undefined && prop.base_line !== null) ? Number(prop.base_line) : 0;
                    const isHomeSpread = prop.market_type === "spread" && (prop.is_home_spread || (prop.player && prop.player.startsWith(`${homeCode} `)));
                    const isAwaySide = Boolean(prop.is_away_player || (prop.player && prop.player.startsWith(`${awayCode} `)));

                    let tipProj = vegasLine, bdProj = vegasLine, activeProj = vegasLine;
                    let tipProb = 0.50, bdProb = 0.50, activeProb = 0.50;
                    let safeFloorLabel = "", safeFloorOdds = -185, safeFloorWinPct = 78.0, safeFloorEvPct = 0.0, safeFloorHookNum = vegasLine, keyAltNote = "";
                    let bdAltLabel = "", bdLongerOdds = 145, bdReachProb = 0.50, totalRegime = "";

                    if (prop.market_type === "spread") {
                        bdProj = isHomeSpread ? m9Bd.fairHomeSpread : Number((-m9Bd.fairHomeSpread).toFixed(2));
                        tipProj = bdProj;
                        activeProj = bdProj;
                        tipProb = eng.winProb(vegasLine - tipProj);
                        bdProb = eng.winProb(vegasLine - bdProj);
                        activeProb = eng.winProb(vegasLine - activeProj);

                        const ladder = eng.keyAlt(vegasLine, bdProj, prop.base_odds_over || -110);
                        safeFloorHookNum = ladder.altLine;
                        safeFloorOdds = ladder.altOdds;
                        safeFloorWinPct = ladder.altProbPct;
                        safeFloorEvPct = ladder.altEvPct;
                        safeFloorLabel = ladder.altStr;
                        keyAltNote = ladder.keyLabel;

                        const ceilHook = Math.floor(vegasLine - 3.5) + 0.5;
                        bdAltLabel = `Alt ${ceilHook > 0 ? "+" : ""}${ceilHook.toFixed(1)} (+145)`;
                        bdLongerOdds = 145;
                        bdReachProb = eng.winProb(ceilHook - activeProj);
                    } else if (prop.market_type === "total") {
                        const totObj = eng.safeTotal(vegasLine, m9Base.pureTipTotal, m7, m8, m11Bd);
                        bdProj = totObj.ballsDeepTotal;
                        tipProj = bdProj;
                        totalRegime = totObj.regime;
                        activeProj = bdProj;
                        tipProb = Math.max(0.50, eng.totalWinProb(Math.abs(tipProj - vegasLine)));
                        bdProb = Math.max(0.50, eng.totalWinProb(Math.abs(bdProj - vegasLine)));
                        activeProb = Math.max(0.50, eng.totalWinProb(Math.abs(activeProj - vegasLine)));

                        safeFloorHookNum = totObj.safeLine;
                        safeFloorOdds = totObj.safeOdds;
                        safeFloorWinPct = totObj.safeProbPct;
                        safeFloorEvPct = totObj.safeEvPct;
                        safeFloorLabel = totObj.safeLabel;
                        keyAltNote = (totalRegime === "UPTEMPO_SAFE_OVER") ? "Uptempo Safe Over" : (totalRegime === "GRIND_SAFE_UNDER" ? "Grind Safe Under" : "Tip-Aligned Safe Alt");

                        const isU = activeProj < vegasLine;
                        const ceilHook = isU ? (Math.floor(vegasLine - 4.0) + 0.5) : (Math.floor(vegasLine + 4.0) + 0.5);
                        bdAltLabel = `Alt ${isU ? "U" : "O"} ${ceilHook.toFixed(1)} (+155)`;
                        bdLongerOdds = 155;
                        bdReachProb = eng.totalWinProb(isU ? (ceilHook - activeProj) : (activeProj - ceilHook));
                    } else if (prop.market_type === "moneyline") {
                        const isHomeMl = !isAwaySide;
                        bdProj = isHomeMl ? m9Bd.fairHomeSpread : Number((-m9Bd.fairHomeSpread).toFixed(2));
                        tipProj = bdProj;
                        activeProj = bdProj;
                        const mlFn = (typeof eng.mlWinProb === "function") ? (g) => eng.mlWinProb(g) : (g) => eng.winProb(g);
                        tipProb = mlFn(0.0 - tipProj);
                        bdProb = mlFn(0.0 - bdProj);
                        activeProb = mlFn(0.0 - activeProj);

                        const mlPx = Number(prop.base_odds_over || -110);
                        safeFloorOdds = mlPx;
                        safeFloorWinPct = Number((activeProb * 100.0).toFixed(1));
                        safeFloorEvPct = Number(calcExpectedValueAndKelly(activeProb, mlPx).evPercentage.toFixed(2));
                        safeFloorLabel = `ML ${mlPx > 0 ? "+" : ""}${mlPx}`;
                        keyAltNote = (mlPx > 0) ? "Hardwood Raw Dog ML" : "Straight-Up Favorite ML";
                        bdAltLabel = `${isHomeMl ? homeCode : awayCode} -4.5 (+145)`;
                        bdReachProb = eng.winProb(-4.5 - activeProj);
                    }

                    const pickTeamCode = (prop.market_type === "spread")
                        ? (isHomeSpread ? homeCode : awayCode)
                        : (prop.market_type === "moneyline" ? (isAwaySide ? awayCode : homeCode) : `${awayCode}/${homeCode}`);
                    let shortTitle = prop.player || gameRecord.matchup;
                    let lineDisplay = fmtSigned(vegasLine);
                    if (prop.market_type === "spread") {
                        shortTitle = `${pickTeamCode} ${fmtSigned(vegasLine)}`;
                        lineDisplay = fmtSigned(vegasLine);
                    } else if (prop.market_type === "total") {
                        const dirC = activeProj < vegasLine ? "U" : "O";
                        shortTitle = `${awayCode}/${homeCode} ${dirC} ${vegasLine}`;
                        lineDisplay = `${dirC} ${vegasLine}`;
                    } else if (prop.market_type === "moneyline") {
                        const px = Number(prop.base_odds_over || -110);
                        const pxStr = `${px > 0 ? "+" : ""}${px}`;
                        shortTitle = `${pickTeamCode} ML (${pxStr})`;
                        lineDisplay = `ML ${pxStr}`;
                    }

                    const baseOdds = Number(prop.base_odds_over || -110);
                    const m2Tip = calcExpectedValueAndKelly(tipProb, baseOdds);
                    const m2Bd = calcExpectedValueAndKelly(bdProb, baseOdds);
                    const m2Active = calcExpectedValueAndKelly(activeProb, baseOdds);
                    const m2Ceil = calcExpectedValueAndKelly(bdReachProb, bdLongerOdds);

                    const tipEvPct = Number(m2Tip.evPercentage.toFixed(2));
                    const activeEvPct = Number(m2Active.evPercentage.toFixed(2));
                    const totDivQuar = Boolean(prop.market_type === "total" && Math.abs(tipProj - vegasLine) > HOOPS_DIV_CAP_TOTAL);
                    const mlDivQuar = Boolean(prop.market_type === "moneyline" && (spreadQuarantined || unratedTeam || prop.divergence_quarantined));
                    const isDivQuar = Boolean(
                        unratedTeam ||
                        prop.divergence_quarantined ||
                        (prop.market_type === "spread" && spreadQuarantined) ||
                        totDivQuar ||
                        mlDivQuar
                    );

                    const isUnderdogMl = Boolean(prop.market_type === "moneyline" && (prop.is_underdog || baseOdds > 0));
                    const mlCredFloor = isUnderdogMl ? ML_DOG_SMASH_FLOOR : 0.48;
                    const minGpVal = Number(b3.minGp || 0);
                    const isRawDogSmash = Boolean(prop.market_type === "moneyline" && !isDivQuar && isUnderdogMl && activeProb >= ML_DOG_SMASH_FLOOR && baseOdds <= 260 && minGpVal >= 6 && !b3.reverseSteamVeto);
                    const isRawDogLean = Boolean(prop.market_type === "moneyline" && !isDivQuar && isUnderdogMl && activeProb >= 0.525 && activeProb < ML_DOG_SMASH_FLOOR && baseOdds <= 260 && activeEvPct >= 5.0);
                    const mlCredible = Boolean(prop.market_type !== "moneyline" || (!isDivQuar && (isUnderdogMl ? isRawDogSmash : (activeProb >= mlCredFloor && baseOdds <= 300))));
                    const isUpsetMlPick = Boolean(isRawDogSmash || isRawDogLean);

                    const isCustomDv = false;
                    const onCoreSpreadSide = (prop.market_type === "spread") && ((isHomeSpread && (vegasHomeSpread - m9Base.fairHomeSpread) >= 0) || (!isHomeSpread && (vegasHomeSpread - m9Base.fairHomeSpread) < 0));
                    const propConvTier = (prop.market_type === "spread")
                        ? (onCoreSpreadSide ? (isDivQuar ? "DIVERGENCE" : b3.convTier) : "")
                        : (prop.market_type === "total" ? (b3.totTier === "SMASH" ? "TOT_SMASH" : (b3.totReverseSteamVeto ? "REVERSE_STEAM_VETO" : "")) : "");
                    const propConvLabel = (prop.market_type === "spread")
                        ? (onCoreSpreadSide ? (isDivQuar ? `MARKET DIVERGENCE` : b3.convLabel) : "")
                        : (prop.market_type === "total" ? b3.totTriggerLabel : "");
                    const propConvPriority = (prop.market_type === "spread")
                        ? (onCoreSpreadSide && !isDivQuar && b3.spTier === "SMASH" ? Number(b3.convPriority || 0) : 0)
                        : (prop.market_type === "total" && !isDivQuar && b3.totTier === "SMASH" ? Number(b3.totPriority || 0) : 0);
                    const propHotVeto = Boolean(prop.market_type === "spread" && onCoreSpreadSide && b3.hotStreakVeto);
                    const propRevSteamVeto = Boolean(
                        (prop.market_type === "spread" && onCoreSpreadSide && b3.reverseSteamVeto) ||
                        (prop.market_type === "total" && b3.totReverseSteamVeto)
                    );

                    if (!isCustomDv && prop.market_type === "spread") {
                        if (propConvTier === "TIER_A_X7") { tipProb = Math.min(0.88, tipProb + 0.035); activeProb = Math.min(0.88, activeProb + 0.035); }
                        else if (propConvTier === "TIER_B_X10") { tipProb = Math.min(0.85, tipProb + 0.025); activeProb = Math.min(0.85, activeProb + 0.025); }
                    } else if (!isCustomDv && prop.market_type === "total" && b3.totTier === "SMASH") {
                        const tLift = (String(propConvLabel || "").includes("DOME")) ? 0.035 : 0.025;
                        tipProb = Math.min(0.86, tipProb + tLift);
                        activeProb = Math.min(0.86, activeProb + tLift);
                    }
                    const m2TipAdj = calcExpectedValueAndKelly(tipProb, baseOdds);
                    const m2ActAdj = calcExpectedValueAndKelly(activeProb, baseOdds);
                    const finalTipEvPct = Number(m2TipAdj.evPercentage.toFixed(2));
                    const finalActiveEvPct = Number(m2ActAdj.evPercentage.toFixed(2));

                    const rawTipTier = getTierFromEv(finalTipEvPct);
                    const rawActTier = getTierFromEv(finalActiveEvPct);
                    let tipBadge = isDivQuar ? "DIVERGENCE" : ((rawTipTier === "SMASH" && !(prop.market_type === "moneyline" && (isUnderdogMl ? !isRawDogSmash : (tipProb < mlCredFloor || baseOdds > 300)))) ? "SMASH" : (rawTipTier === "SMASH" ? "TOO_CLOSE" : rawTipTier));
                    let activeBadge = isDivQuar ? "DIVERGENCE" : ((rawActTier === "SMASH" && !mlCredible) ? "TOO_CLOSE" : rawActTier);

                    if (!isCustomDv && (prop.market_type === "spread" || prop.market_type === "total")) {
                        if (isDivQuar) {
                            tipBadge = "DIVERGENCE";
                            activeBadge = "DIVERGENCE";
                        } else if (prop.market_type === "spread") {
                            tipBadge = onCoreSpreadSide ? b3.spTier : (b3.spTier === "SMASH" && ["TIER_A_X7", "TIER_B_X10", "TIER_C_X1"].includes(b3.convTier) ? "PASS" : "TOO_CLOSE");
                            activeBadge = tipBadge;
                        } else if (prop.market_type === "total") {
                            tipBadge = b3.totTier;
                            activeBadge = b3.totTier;
                        }
                    }

                    HoopsState.processedProps.push({
                        propKey,
                        gameRecord,
                        gameId: game.game_id,
                        league: "NCAAB",
                        slateDate,
                        commenceTime: game.commence_time,
                        commenceMs: game.commence_time ? (new Date(game.commence_time).getTime() || 0) : 0,
                        matchup: gameRecord.matchup,
                        homeTeam: homeCode,
                        awayTeam: awayCode,
                        pickTeamCode,
                        shortTitle,
                        lineDisplay,
                        marketType: prop.market_type,
                        baseLine: vegasLine,
                        openLine: (prop.open_line !== undefined && prop.open_line !== null) ? Number(prop.open_line) : null,
                        steamForPick: (() => {
                            if (prop.open_line === undefined || prop.open_line === null) return null;
                            const ol = Number(prop.open_line);
                            if (prop.market_type === "spread") return Number((ol - vegasLine).toFixed(1));
                            if (prop.market_type === "total") {
                                const isU = activeProj < vegasLine;
                                return Number((isU ? (ol - vegasLine) : (vegasLine - ol)).toFixed(1));
                            }
                            return null;
                        })(),
                        baseOdds,
                        isHomeSpread,
                        tipProjectedMean: tipProj,
                        tipModelPct: Number((tipProb * 100.0).toFixed(2)),
                        tipEvPct: finalTipEvPct,
                        tipBadge,
                        bdProjectedMean: bdProj,
                        bdModelPct: Number((bdProb * 100.0).toFixed(2)),
                        bdEvPct: Number(m2Bd.evPercentage.toFixed(2)),
                        projectedMean: activeProj,
                        activeModelPct: Number((activeProb * 100.0).toFixed(2)),
                        activeModelProbRaw: activeProb,
                        vigFreePct: Number((m1.trueProbA * 100.0).toFixed(2)),
                        evPct: finalActiveEvPct,
                        quarterKellyPct: Number(m2ActAdj.quarterKellyStakePct.toFixed(2)),
                        isKellyCapped: Boolean(m2ActAdj.isKellyCapped),
                        tierBadge: activeBadge,
                        divergenceQuarantined: isDivQuar,
                        convTier: propConvTier,
                        convLabel: stripUiEmojis(propConvLabel),
                        convPriority: propConvPriority,
                        isTierA: (propConvTier === "TIER_A_X7"),
                        isP1Elite: (propConvTier === "TIER_A_X7" || propConvTier === "TIER_B_X10"),
                        isX5: (propConvTier === "TIER_E_X5"),
                        ...(() => {
                            const _mm = (gameRecord.postseasonRegime === "MARCH_MADNESS");
                            const _rdLow = String(gameRecord.tournamentRound || "").trim().toLowerCase();
                            const _earlyRd = ["opening round", "first four", "r64", "1st round", "first round", "r32", "2nd round", "second round"].includes(_rdLow);
                            const _isDome = String((gameRecord.m7 && gameRecord.m7.sightlineType) || "").toLowerCase() === "dome";
                            let gmTier = String(prop.gold_mine_tier || "");
                            let gmLabel = stripUiEmojis(prop.gold_mine_label || "");
                            let gmMeta = prop.gold_mine_meta || null;
                            let isGm = Boolean(prop.is_gold_mine && !isDivQuar && !propRevSteamVeto);
                            if (!isGm && !isDivQuar && !propRevSteamVeto) {
                                if (_mm && prop.market_type === "total" && activeBadge === "SMASH" && _isDome && activeProj < vegasLine && Math.abs(vegasLine - activeProj) >= 2.5) {
                                    isGm = true;
                                    gmTier = "GOLD_MINE_MARCH_DOME_UNDER";
                                } else if (_mm && _earlyRd && prop.market_type === "spread" && activeBadge === "SMASH" && (propConvTier === "TIER_A_X7" || propConvTier === "TIER_B_X10")) {
                                    isGm = true;
                                    gmTier = "GOLD_MINE_MARCH_R1_R2_P1";
                                }
                            }
                            if (isGm && gmTier && !gmLabel && GOLD_MINE_PROFILES[gmTier]) {
                                gmLabel = GOLD_MINE_PROFILES[gmTier].shortLabel;
                            }
                            if (isGm && gmTier && !gmMeta) {
                                gmMeta = resolveGoldMineMeta(gmTier, null);
                            }
                            let axTier = String(prop.apex_tier || "");
                            let axLabel = stripUiEmojis(prop.apex_label || "");
                            let axMeta = prop.apex_meta || null;
                            let axLayers = Number(prop.apex_layers || 0);
                            let isAx = Boolean(prop.is_apex_stack && !isDivQuar && !propRevSteamVeto);
                            if (!isAx && isGm) {
                                isAx = true;
                                axTier = (gmTier === "GOLD_MINE_MARCH_DOME_UNDER") ? "APEX_CBB_MARCH_DOME_UNDER" : "APEX_CBB_MARCH_R1_R2_P1";
                            }
                            if (isAx && axTier && !axLabel && APEX_STACK_PROFILES[axTier]) {
                                axLabel = APEX_STACK_PROFILES[axTier].shortLabel;
                            }
                            if (isAx && axTier && !axMeta) {
                                axMeta = resolveApexStackMeta(axTier, null);
                            }
                            if (isAx && !axLayers && axMeta) {
                                axLayers = Number(axMeta.layers || 0);
                            }
                            return {
                                isGoldMine: isGm,
                                goldMineTier: gmTier,
                                goldMineLabel: gmLabel,
                                goldMineMeta: gmMeta,
                                isApexStack: isAx,
                                apexTier: axTier,
                                apexLabel: axLabel,
                                apexMeta: axMeta,
                                apexLayers: axLayers
                            };
                        })(),
                        hotStreakVeto: propHotVeto,
                        reverseSteamVeto: propRevSteamVeto,
                        isUnderdogMl,
                        isUpsetMlPick,
                        isRawDogSmash,
                        isRawDogLean,
                        safeFloorHookNum,
                        safeFloorLabel,
                        safeFloorOdds,
                        safeFloorWinPct,
                        safeFloorEvPct,
                        keyAltNote,
                        totalRegime,
                        bdAltLabel,
                        bdAltEvPct: Number(m2Ceil.evPercentage.toFixed(2)),
                        flagshipSlot: "",
                        porkysSlot: "",
                        psiActive: gameRecord.psiBd
                    });
                });
            }
        } catch (err) {
            console.error("DixPix Hoops Game Skip:", game && game.game_id, err);
        }
    });

    // Build isolated Hoops Flagship 6-Pack & Porky's Fades by VERIFIED BLOCK 3 PRIORITY (v335 — 55.7% / +17.2u)
    const nowMs = Date.now();
    const preTipGames = HoopsState.processedGames.filter(g => {
        if (isHoopsGameFinal(g)) return false;
        const ms = g.commenceTime ? new Date(g.commenceTime).getTime() : NaN;
        return isNaN(ms) || ms > nowMs;
    });

    const bestPerGame = [];
    const trapPairs = [];
    preTipGames.forEach(g => {
        const gSpreads = g.spreadQuarantined ? [] : HoopsState.processedProps.filter(
            p => p.gameId === g.gameId && p.marketType === "spread" && !p.divergenceQuarantined && Math.abs(p.baseLine) <= HOOPS_BLOWOUT_CAP && Math.abs(p.baseOdds) < 220
        );
        const gTotals = HoopsState.processedProps.filter(
            p => p.gameId === g.gameId && p.marketType === "total" && !p.divergenceQuarantined && Math.abs(p.baseOdds) < 220
        );
        const cands = [];
        if (gSpreads.length > 0) {
            gSpreads.sort(compareModelSideFirst);
            const bestSp = gSpreads[0];
            if (bestSp.tierBadge === "SMASH" && !bestSp.reverseSteamVeto && Number(bestSp.convPriority || 0) >= 100) {
                cands.push(bestSp);
            }
            const worst = gSpreads[gSpreads.length - 1];
            if (gSpreads.length > 1 && (worst.tipEvPct <= PASS_EV_CUTOFF || ["TIER_A_X7", "TIER_B_X10", "TIER_C_X1"].includes(bestSp.convTier))) {
                trapPairs.push({ trapProp: worst, fadeProp: bestSp });
            }
        }
        if (gTotals.length > 0) {
            const bestTot = gTotals[0];
            if (bestTot.tierBadge === "SMASH" && Number(bestTot.convPriority || 0) >= 180) {
                cands.push(bestTot);
            }
        }
        if (cands.length > 0) {
            cands.sort(compareHoopsFlagship);
            bestPerGame.push(cands[0]);
        }
    });

    bestPerGame.sort(compareHoopsFlagship);
    const picked6 = [];
    const usedG = new Set();
    let spCnt = 0, totCnt = 0;
    const hasPostseasonSlate = preTipGames.some(g => g.postseasonRegime && g.postseasonRegime !== "REGULAR");
    const maxTot6p = hasPostseasonSlate ? 3 : 1;
    for (const p of bestPerGame) {
        if (picked6.length >= 6) break;
        if (usedG.has(p.gameId)) continue;
        if (p.marketType === "spread" && spCnt >= 5) continue;
        if (p.marketType === "total" && totCnt >= maxTot6p) continue;
        picked6.push(p);
        usedG.add(p.gameId);
        if (p.marketType === "spread") spCnt++; else totCnt++;
    }
    picked6.slice(0, 3).forEach((p, i) => { p.flagshipSlot = `MÉNAGE À TROIS #${i + 1}`; });
    picked6.slice(3, 6).forEach((p, i) => { p.flagshipSlot = `6-PACK FLEX #${i + 4}`; });
    HoopsState.flagshipFivePack = picked6;

    trapPairs.sort((a, b) => a.trapProp.tipEvPct - b.trapProp.tipEvPct);
    HoopsState.porkysFivePack = trapPairs.slice(0, 6).map((pair, idx) => {
        const slotLabel = idx < 3 ? `DAY-SHIFT TRAP #${idx + 1}` : `KEEP IT IN YOUR PANTS #${idx + 1}`;
        pair.trapProp.porkysSlot = slotLabel;
        return { slotLabel, isTopThreeTrap: idx < 3, trapProp: pair.trapProp, fadeProp: pair.fadeProp };
    });

    const activeProps = HoopsState.processedProps.filter(p => !isHoopsGameFinal(p.gameRecord));
    if (!HoopsState.selectedPropKey || !activeProps.some(p => p.propKey === HoopsState.selectedPropKey)) {
        HoopsState.selectedPropKey = (HoopsState.flagshipFivePack[0] && HoopsState.flagshipFivePack[0].propKey)
            || (activeProps[0] && activeProps[0].propKey)
            || null;
    }

    if (AppState.activeSport === "ncaab") {
        renderAllHoopsViews();
    }
}

function renderAllHoopsViews() {
    applySportChrome("ncaab");
    renderHoopsPicksFeed();
    renderHoopsPickInspector();
    renderHoopsFlagshipFivePack();
    renderHoopsArenaLab();
    renderHoopsCompendiumBoard();
    renderHoopsTelemetryInspector();
    renderHoopsCombinatoricsDeck();
    renderHoopsHistoricalLedger();
    renderHoopsFaqAccordion();
    renderHoopsLiveBottomTicker();
}

// ==========================================
// HOOPS VIEW 1: PICKS FEED & SPLIT RESEARCH INSPECTOR
// ==========================================
function getVisibleHoopsProps() {
    const activeGames = HoopsState.processedGames.filter(g => !isHoopsGameFinal(g));
    const pool = [];
    activeGames.forEach(g => {
        if (HoopsState.scopeFilter === "TOP25" && !g.isTop25) return;
        if (HoopsState.scopeFilter === "POWER5" && !g.isPower) return;
        const gSpreads = HoopsState.processedProps.filter(p => p.gameId === g.gameId && p.marketType === "spread").sort(compareModelSideFirst);
        const gTotals = HoopsState.processedProps.filter(p => p.gameId === g.gameId && p.marketType === "total");
        const gMls = HoopsState.processedProps.filter(p => p.gameId === g.gameId && p.marketType === "moneyline").sort((a, b) => b.activeModelPct - a.activeModelPct);
        if (gSpreads[0]) pool.push(gSpreads[0]);
        if (gTotals[0]) pool.push(gTotals[0]);
        if (gMls.length > 0) {
            if (HoopsState.marketFilter === "moneyline") gMls.forEach(m => pool.push(m));
            else pool.push(gMls[0]);
        }
    });
    const matchHoopsBadge = (p, bf) => {
        if (!bf || bf === "ALL") return true;
        if (bf === "P1_ELITE") return Boolean(p.isP1Elite);
        if (bf === "TIER_A_X7") return Boolean(p.isTierA);
        if (bf === "TIER_B_X10") return p.convTier === "TIER_B_X10";
        if (bf === "TIER_C_X1") return p.convTier === "TIER_C_X1";
        if (bf === "TIER_D_X2") return p.convTier === "TIER_D_X2";
        if (bf === "TIER_E_X5") return Boolean(p.isX5 || p.convTier === "TIER_E_X5");
        if (bf === "TOT_SMASH") return p.marketType === "total" && p.tierBadge === "SMASH";
        if (bf === "RAW_DOG") return Boolean(p.isUpsetMlPick);
        if (bf === "RAW_DOG_SMASH") return Boolean(p.isRawDogSmash);
        if (bf === "REVERSE_STEAM_VETO") return Boolean(p.reverseSteamVeto || p.convTier === "REVERSE_STEAM_VETO");
        if (bf === "HOT_STREAK_VETO") return Boolean(p.hotStreakVeto || p.convTier === "HOT_STREAK_VETO");
        if (bf === "DIVERGENCE") return Boolean(p.divergenceQuarantined || p.tierBadge === "DIVERGENCE");
        return true;
    };
    return pool.filter(p => {
        if (HoopsState.marketFilter !== "ALL" && p.marketType !== HoopsState.marketFilter) return false;
        if (HoopsState.tierAOnly && !p.isTierA) return false;
        if (HoopsState.p1EliteOnly && !p.isP1Elite) return false;
        if (HoopsState.x5Only && !(p.isX5 || p.convTier === "TIER_E_X5")) return false;
        if (HoopsState.rawDogOnly && !p.isUpsetMlPick) return false;
        if (HoopsState.badgeFilter && HoopsState.badgeFilter !== "ALL" && !matchHoopsBadge(p, HoopsState.badgeFilter)) return false;
        if (HoopsState.smashOnly && p.tierBadge !== "SMASH") return false;
        if (HoopsState.arenaEdgeOnly && !(p.gameRecord && p.gameRecord.arenaImpact && p.gameRecord.arenaImpact.isEdge)) return false;
        if (HoopsState.searchQuery) {
            const hay = `${p.matchup} ${p.shortTitle} ${p.gameRecord.homeFullName} ${p.gameRecord.awayFullName} ${p.gameRecord.venueLabel}`.toLowerCase();
            if (!hay.includes(HoopsState.searchQuery)) return false;
        }
        return true;
    });
}

function renderHoopsEliteBadgeHTML(p) {
    if (!p) return "";
    if (p.isTierA || p.convTier === "TIER_A_X7") {
        return `<span class="badge b-gold-mine">TIER A · P1 ELITE</span>`;
    }
    if (p.isP1Elite || p.convTier === "TIER_B_X10") {
        return `<span class="badge b-purple">P1 ELITE · TIER B</span>`;
    }
    return "";
}

function buildHoopsMarketCellHTML(p, labelTag, espnMatch = null) {
    if (!p) {
        return `<div class="market-cell" style="opacity:0.45; cursor:default;"><div class="mc-top"><span>${labelTag}</span></div><div class="mc-line" style="color:var(--text-3);">N/A</div><div class="mc-foot"><span style="color:var(--text-3);">--</span></div></div>`;
    }
    const isSel = (p.propKey === HoopsState.selectedPropKey);
    const inSlip = HoopsState.selectedParlayLegs.has(p.propKey);
    const col = getTierColor(p.tierBadge);
    const isMl = (p.marketType === "moneyline");
    const projTxt = isMl ? `${p.activeModelPct.toFixed(0)}% Win` : `Proj ${p.marketType === "spread" ? fmtSigned(p.projectedMean, 1) : Number(p.projectedMean).toFixed(1)}`;
    const cellTitle = isMl ? `${p.pickTeamCode} ${p.baseOdds > 0 ? "+" : ""}${p.baseOdds}` : (p.marketType === "spread" ? p.shortTitle : p.lineDisplay);
    const g = p.gameRecord;
    const liveSubHTML = renderLiveOddsSubscriptHTML(p, espnMatch, false);
    const _whyUnlockedCbb = (AppState.activeMode !== "tip");
    const _cbbWhyTop = _whyUnlockedCbb ? buildClientWhyPayload(p, "ncaab") : null;
    const _cbbWhyLeadHTML = _whyUnlockedCbb
        ? renderWhyPopupBulletsHTML(_cbbWhyTop)
        : `<div class="dp-pop-why" style="color:var(--gold); font-family:var(--font-mono); font-size:10.5px; margin-bottom:6px;">WHY THE PICK: Balls Deep [LOCKED] — switch to Balls Deep for the full plain-English read.</div>`;
    const tipKey = registerTipHTML(`hmc_${p.propKey}`, `
        <div class="dp-pop-head"><span>WHY ${p.shortTitle}?</span><span>${p.tierBadge}</span></div>
        ${_cbbWhyLeadHTML}
        <div class="dp-pop-rows" style="${_cbbWhyLeadHTML ? "" : "border-top:none; padding-top:0;"}">
            ${_popRow("Arena", g.venueLabel)}
            ${_popRow("M12 Steals / Blocks / FT", `${g.awayTeam} ${g.m12.awayStlPct}%/${g.m12.awayBlkPct}%/${g.m12.awayFtPct}% | ${g.homeTeam} ${g.m12.homeStlPct}%/${g.m12.homeBlkPct}%/${g.m12.homeFtPct}%`)}
            ${_popRow("M13 OReb% / DReb%", `${g.awayTeam} ${g.m13Details.awayOrebPct}%/${g.m13Details.awayDrebPct}% | ${g.homeTeam} ${g.m13Details.homeOrebPct}%/${g.m13Details.homeDrebPct}%`)}
            ${_popRow("Win% · EV%", p.divergenceQuarantined ? "QUARANTINED (BLIND SPOT)" : `${p.activeModelPct.toFixed(1)}% · ${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(1)}%`, col)}
        </div>
    `);

    return `
        <div class="market-cell ${isSel ? "selected" : ""}" data-tip-key="${tipKey}" onclick="window.selectPick('${p.propKey}', true)">
            <div class="mc-top">
                <span>${labelTag}</span>
                ${renderTierBadgeHTML(p.tierBadge)}
            </div>
            <div class="mc-line">${cellTitle}</div>
            ${liveSubHTML}
            <div class="mc-foot">
                <span style="color:${col}; font-weight:700;">${projTxt} · ${p.divergenceQuarantined ? "BLIND SPOT" : `${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(0)}%`}</span>
                <button type="button" class="mini-add-btn ${inSlip ? "in-slip" : ""}" onclick="window.toggleParlayLeg('${p.propKey}', event)">${inSlip ? "✓" : "+"}</button>
            </div>
        </div>
    `;
}

function renderHoopsPicksFeed() {
    const container = document.getElementById("picks-feed-list");
    if (!container) return;

    if (HoopsState.feedStatus === "missing" || !HoopsState.rawPayload) {
        container.innerHTML = `
            <div class="empty-state" style="text-align:left; padding:24px 22px;">
                <div style="display:flex; align-items:center; gap:8px; margin-bottom:8px;">
                    <span class="badge b-cbb">MEN'S CBB ENGINE READY</span>
                    <span class="badge b-cyan">v333 HARDWOOD MATH LIVE</span>
                </div>
                <div style="font-size:15px; font-weight:800; color:var(--text-1); margin-bottom:6px;">Waiting for <code>./hoops_data.json</code> Feed</div>
                <div style="color:var(--text-2); line-height:1.55;">
                    The Men's College Basketball frontend &amp; 13-Module Hardwood Math Engine (M12 Steals + Blocks + 2H FT Closer, M13 Offensive/Defensive Rebounds + M_rise, and Location-Synced Neutral/Campus Venues) are live and completely isolated from Football.<br><br>
                    Next step: deploy <strong>ncaab_core_engine.py</strong> + <strong>hoops_scraper.py</strong> to generate <code>./hoops_data.json</code> automatically. Your Football tab remains 100% untouched.
                </div>
            </div>
        `;
        return;
    }

    const visible = getVisibleHoopsProps();
    if (visible.length === 0) {
        const activeNonFinalCbb = (HoopsState.processedGames || []).filter(g => !isHoopsGameFinal(g));
        if (activeNonFinalCbb.length === 0) {
            const si = (HoopsState.rawPayload && HoopsState.rawPayload.slate_info) || {};
            const teamsRated = Number(si.teams_rated || 364);
            const lastUpd = si.last_updated ? new Date(si.last_updated).toLocaleString([], { weekday: "short", month: "short", day: "numeric", hour: "numeric", minute: "2-digit" }) : "Synced";
            const ledEntries = (HoopsState.rawPayload && HoopsState.rawPayload.historical_ledger && HoopsState.rawPayload.historical_ledger.entries) || {};
            const gradedCnt = Object.values(ledEntries).filter(e => e && e.status === "FINAL").length;
            container.innerHTML = `
                <div class="empty-state" style="text-align:left; padding:22px 20px; border-color:var(--gold-bd);">
                    <div style="display:flex; align-items:center; justify-content:space-between; gap:8px; flex-wrap:wrap; margin-bottom:10px;">
                        <div style="display:flex; align-items:center; gap:7px; flex-wrap:wrap;">
                            <span class="badge b-cbb">MEN'S CBB OFF-DAY / HOLIDAY BREAK</span>
                            <span class="badge b-cyan">${teamsRated} D-I TEAMS RATED</span>
                        </div>
                        <span class="mono" style="font-size:10.5px; color:var(--text-3);">Last Sync: ${lastUpd}</span>
                    </div>
                    <div style="font-size:15px; font-weight:800; color:var(--text-1); margin-bottom:6px;">No Men's D-I Games Scheduled on Today's Slate</div>
                    <div style="color:var(--text-2); line-height:1.55; margin-bottom:14px;">
                        Men's College Basketball is on a scheduled off-day / holiday break — zero active D-I lines are posted in the current window. The board will auto-populate on the next scheduled tip-off refresh as soon as books hang fresh lines.
                    </div>
                    <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
                        <button type="button" class="primary-btn cyan" style="width:auto; padding:8px 14px; font-size:12px;" onclick="window.setAppView('ledger')">Open Men's CBB Ledger (${gradedCnt} Graded Finals) &rarr;</button>
                        <button type="button" class="chip" style="padding:7px 12px; font-size:11.5px;" onclick="window.setActiveSport('nfl')">Switch to NFL / NCAAF Board</button>
                    </div>
                </div>
            `;
        } else {
            container.innerHTML = `<div class="empty-state">No active Men's CBB picks match the current filters (${activeNonFinalCbb.length} games hidden by active filter chips).</div>`;
        }
        return;
    }

    if (HoopsState.marketFilter === "ALL") {
        const byGame = new Map();
        visible.forEach(p => {
            if (!byGame.has(p.gameId)) byGame.set(p.gameId, { g: p.gameRecord, spreadProp: null, totalProp: null, mlProp: null, bestScore: -999, maxProb: 0 });
            const b = byGame.get(p.gameId);
            if (p.marketType === "spread" && !b.spreadProp) b.spreadProp = p;
            else if (p.marketType === "total" && !b.totalProp) b.totalProp = p;
            else if (p.marketType === "moneyline" && !b.mlProp) b.mlProp = p;
            b.bestScore = Math.max(b.bestScore, getConfidenceScore(p));
            b.maxProb = Math.max(b.maxProb, p.activeModelPct || 0);
        });
        const bundles = Array.from(byGame.values());
        if (HoopsState.sortOrder === "prob") bundles.sort((a, b) => b.maxProb - a.maxProb);
        else if (HoopsState.sortOrder === "arena") bundles.sort((a, b) => (b.g.arenaImpact.score || 0) - (a.g.arenaImpact.score || 0));
        else if (HoopsState.sortOrder === "ev") bundles.sort((a, b) => b.bestScore - a.bestScore);
        else {
            bundles.sort((a, b) => {
                const aLive = Boolean(getHoopsEspnMatch(a.g.awayTeam, a.g.homeTeam, a.g.awayFullName, a.g.homeFullName)?.state === "in") ? 0 : 1;
                const bLive = Boolean(getHoopsEspnMatch(b.g.awayTeam, b.g.homeTeam, b.g.awayFullName, b.g.homeFullName)?.state === "in") ? 0 : 1;
                if (aLive !== bLive) return aLive - bLive;
                const aMs = a.g.commenceTime ? (new Date(a.g.commenceTime).getTime() || 0) : 0;
                const bMs = b.g.commenceTime ? (new Date(b.g.commenceTime).getTime() || 0) : 0;
                return aMs !== bMs ? (aMs - bMs) : (b.bestScore - a.bestScore);
            });
        }

        container.innerHTML = bundles.map(({ g, spreadProp, totalProp, mlProp }) => {
            const espnM = getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName);
            const isLive = Boolean(espnM && espnM.state === "in");
            const isLockedPre = Boolean(!isLive && isCardLockedWindow(g.commenceTime, espnM, { is_card_locked: g.isCardLocked }));
            const preLockBadge = isLockedPre ? `<span class="badge b-muted" title="Card pre-game lines locked 3 min before tip-off">LOCKED</span>` : "";
            const hasSel = [spreadProp, totalProp, mlProp].some(p => p && p.propKey === HoopsState.selectedPropKey);
            const slotProp = [spreadProp, totalProp].find(p => p && p.flagshipSlot);
            const aRk = g.awayRank ? `#${g.awayRank} ` : "";
            const hRk = g.homeRank ? `#${g.homeRank} ` : "";
            const slotBadge = slotProp ? `<span class="badge ${slotProp.flagshipSlot.includes("MÉNAGE") ? "b-gold" : "b-cyan"}">${slotProp.flagshipSlot.replace("MÉNAGE À TROIS", "MÉNAGE").replace("5-PACK ", "").replace("6-PACK ", "")}</span>` : "";
            const hoopsAxProp = [spreadProp, totalProp].find(p => p && p.isApexStack);
            const hoopsGmProp = !hoopsAxProp ? [spreadProp, totalProp].find(p => p && p.isGoldMine) : null;
            const hoopsGmBadge = hoopsAxProp ? renderApexStackBadgeHTML(hoopsAxProp, true) : (hoopsGmProp ? renderGoldMineBadgeHTML(hoopsGmProp, true) : "");
            const eliteProp = [spreadProp, totalProp].find(p => p && p.isP1Elite);
            const eliteBadge = eliteProp ? renderHoopsEliteBadgeHTML(eliteProp) : "";
            const convProp = [spreadProp, totalProp].find(p => p && p.convLabel);
            const convBadge = convProp
                ? `<span class="badge ${(convProp.hotStreakVeto || convProp.reverseSteamVeto) ? "b-pass" : (convProp.convTier === "TIER_A_X7" ? "b-smash" : "b-cyan")}">${convProp.convLabel}</span>`
                : "";
            const rawDogBadge = (mlProp && mlProp.isUpsetMlPick)
                ? (AppState.activeMode === "tip"
                    ? `<span class="badge b-gold">${mlProp.isRawDogSmash ? "RAW DOG SMASH" : "RAW DOG LEAN"}</span>`
                    : `<span class="badge ${mlProp.isRawDogSmash ? "b-smash" : "b-gold"}">${mlProp.isRawDogSmash ? "RAW DOG SMASH" : "RAW DOG LEAN"}</span>`)
                : "";
            const _cbbTipLocked = (AppState.activeMode === "tip");
            const cbbTxnNotes = [g.awayTel && g.awayTel.txn_note ? `${g.awayTeam}: ${g.awayTel.txn_note}` : "", g.homeTel && g.homeTel.txn_note ? `${g.homeTeam}: ${g.homeTel.txn_note}` : ""].filter(Boolean);
            const cbbTxnBadge = (cbbTxnNotes.length > 0 || (g.homeTel && g.homeTel.txn_alert) || (g.awayTel && g.awayTel.txn_alert))
                ? `<span class="badge b-cyan" title="${_cbbTipLocked ? "Balls Deep Only — Unlock to view Hardwood TXN receipt" : cbbTxnNotes.join(" | ").replace(/"/g, "&quot;")}">TXN</span>`
                : "";
            const cbbRwItems = [
                ...((g.awayTel && Array.isArray(g.awayTel.rotowire_wire)) ? g.awayTel.rotowire_wire.map(r => `${g.awayTeam}: ${r.headline}`) : []),
                ...((g.homeTel && Array.isArray(g.homeTel.rotowire_wire)) ? g.homeTel.rotowire_wire.map(r => `${g.homeTeam}: ${r.headline}`) : [])
            ];
            const cbbRwBadge = cbbRwItems.length > 0
                ? (_cbbTipLocked
                    ? `<span class="badge b-gold" title="Balls Deep Only — Unlock to view live RotoWire CBB blurbs">ROTOWIRE [LOCKED]</span>`
                    : `<span class="badge b-cyan" title="${cbbRwItems.join(" | ").replace(/"/g, "&quot;")}">ROTOWIRE</span>`)
                : "";
            const cbbRosterBadge = _cbbTipLocked
                ? `<span class="badge b-gold" title="Balls Deep Only — Unlock to open 10-Man Forensic Rotation &amp; Unit Matchups">ROSTER [LOCKED]</span>`
                : `<span class="badge b-cyan" title="Open Forensic 10-Man Rotation, Unit Matchups, RotoWire &amp; Injury Wire">ROSTER</span>`;
            const customBadge = (AppState.activeMode === "davinci" && g.daVinciScript && g.daVinciScript.isCustom) ? `<span class="badge b-gold">CUSTOM</span>` : "";
            const eliteBorderStyle = eliteProp ? ` style="border-color:${eliteProp.isTierA ? "var(--gold-bd)" : "var(--purple-bd)"};"` : "";

            const primaryHoopsProp = [spreadProp, totalProp, mlProp].find(p => p && p.isP1Elite) || [spreadProp, totalProp, mlProp].find(p => p && p.tierBadge === "SMASH") || spreadProp || totalProp || mlProp;
            const hoopsHeadClick = primaryHoopsProp ? ` onclick="if(!event.target.closest('.weather-pill, .badge, button')) window.selectPick('${primaryHoopsProp.propKey}', true)" style="cursor:pointer;"` : "";
            return `
                <div class="matchup-card ${hasSel ? "selected" : ""} ${isLive ? "is-live" : ""}"${eliteBorderStyle}>
                    <div class="matchup-head"${hoopsHeadClick}>
                        <div class="matchup-title-row">
                            <span class="badge b-cbb">NCAAB</span>
                            ${g.postseasonRegime === "MARCH_MADNESS" ? `<span class="badge b-gold">${g.tournamentRound || "MARCH MADNESS"}</span>` : (g.postseasonRegime === "CONF_TOURNEY" ? `<span class="badge b-cyan">CONF TOURNEY</span>` : "")}
                            <span>${aRk}${g.awayTeam} @ ${hRk}${g.homeTeam}</span>
                            <span class="mono" style="font-size:11px; color:var(--text-2); font-weight:600;">
                                ${isLive ? renderLiveScorePillHTML(espnM, pickToLiveOpts([spreadProp, totalProp, mlProp].find(x => x && x.propKey === HoopsState.selectedPropKey) || spreadProp || totalProp || mlProp, "ncaab")) : g.tipoffShort}
                            </span>
                            ${preLockBadge}${hoopsGmBadge}${eliteBadge}${slotBadge}${convBadge}${rawDogBadge}${cbbRosterBadge}${cbbTxnBadge}${cbbRwBadge}${customBadge}
                        </div>
                        <div style="display:flex; align-items:center; gap:5px; flex-wrap:wrap;">
                            ${renderHoopsVenuePillHTML(g)}
                        </div>
                    </div>
                    ${isLive ? renderCardLivePlayStripHTML(espnM) : ""}
                    <div class="market-strip">
                        ${buildHoopsMarketCellHTML(spreadProp, "SPREAD", espnM)}
                        ${buildHoopsMarketCellHTML(totalProp, "TOTAL", espnM)}
                        ${buildHoopsMarketCellHTML(mlProp, "MONEYLINE", espnM)}
                    </div>
                </div>
            `;
        }).join("");
        return;
    }

    // Single-Market Leaderboard
    const sorted = [...visible];
    if (HoopsState.sortOrder === "prob") sorted.sort((a, b) => b.activeModelPct - a.activeModelPct);
    else if (HoopsState.sortOrder === "arena") sorted.sort((a, b) => (b.gameRecord.arenaImpact.score || 0) - (a.gameRecord.arenaImpact.score || 0));
    else if (HoopsState.sortOrder === "ev") sorted.sort((a, b) => getConfidenceScore(b) - getConfidenceScore(a));
    else sorted.sort((a, b) => {
        const aLive = Boolean(getHoopsEspnMatch(a.gameRecord.awayTeam, a.gameRecord.homeTeam, a.gameRecord.awayFullName, a.gameRecord.homeFullName, a.gameRecord.slateDate)?.state === "in") ? 0 : 1;
        const bLive = Boolean(getHoopsEspnMatch(b.gameRecord.awayTeam, b.gameRecord.homeTeam, b.gameRecord.awayFullName, b.gameRecord.homeFullName, b.gameRecord.slateDate)?.state === "in") ? 0 : 1;
        if (aLive !== bLive) return aLive - bLive;
        return (a.commenceMs - b.commenceMs) || (getConfidenceScore(b) - getConfidenceScore(a));
    });

    container.innerHTML = sorted.map(p => {
        const g = p.gameRecord;
        const isSel = (p.propKey === HoopsState.selectedPropKey);
        const inSlip = HoopsState.selectedParlayLegs.has(p.propKey);
        const col = getTierColor(p.tierBadge);
        const isMl = (p.marketType === "moneyline");
        const espnMRow = getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName, g.slateDate);
        const isLiveRow = Boolean(espnMRow && espnMRow.state === "in");
        const projDisp = isMl ? `${p.activeModelPct.toFixed(0)}% Win` : (p.marketType === "spread" ? fmtSigned(p.projectedMean, 1) : Number(p.projectedMean).toFixed(1));
        return `
            <div class="pick-row ${isSel ? "selected" : ""} ${isLiveRow ? "is-live" : ""}" onclick="window.selectPick('${p.propKey}', true)">
                <div class="pick-id-col">
                    <div class="pick-top-meta">
                        <span class="badge b-cbb">NCAAB</span>
                        <span>•</span>
                        <span>${isLiveRow ? renderLiveScorePillHTML(espnMRow, pickToLiveOpts(p, "ncaab")) : g.tipoffShort}</span>
                        <span>•</span>
                        <span>${g.venueLabel}</span>
                    </div>
                    <div class="pick-title">
                        <span>${p.shortTitle}</span>
                        ${p.isApexStack ? renderApexStackBadgeHTML(p, true) : (p.isGoldMine ? renderGoldMineBadgeHTML(p, true) : "")}
                        ${renderHoopsEliteBadgeHTML(p)}
                        ${p.convLabel ? `<span class="badge ${p.hotStreakVeto ? "b-pass" : (p.isTierA ? "b-smash" : "b-cyan")}">${p.convLabel}</span>` : ""}
                        ${renderHoopsVenuePillHTML(g)}
                    </div>
                </div>
                <div class="pick-line-col">
                    <div class="line-main">${isMl ? projDisp : `Proj ${projDisp}`}</div>
                    <div class="line-sub">${isMl ? `Imp ${p.vigFreePct.toFixed(0)}%` : `Vegas ${p.lineDisplay}`}</div>
                    ${isLiveRow ? renderLiveOddsSubscriptHTML(p, espnMRow, false) : ""}
                </div>
                <div class="prob-col">
                    <div class="prob-nums">
                        <span style="color:${col};">${p.activeModelPct.toFixed(1)}%</span>
                        <span style="font-size:10.5px; color:${col};">${p.divergenceQuarantined ? "BLIND SPOT" : `${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(1)}%`}</span>
                    </div>
                    <div class="meter-track"><div class="meter-fill" style="width:${Math.min(100, Math.max(5, p.activeModelPct))}%; background:${col};"></div></div>
                </div>
                <div style="display:flex; align-items:center; gap:8px;">
                    ${renderTierBadgeHTML(p.tierBadge)}
                    <button type="button" class="add-btn ${inSlip ? "in-slip" : ""}" onclick="window.toggleParlayLeg('${p.propKey}', event)">${inSlip ? "✓" : "+"}</button>
                </div>
            </div>
        `;
    }).join("");
}

function renderHoopsPickInspector() {
    const container = document.getElementById("pick-inspector");
    if (!container) return;

    const p = HoopsState.processedProps.find(x => x.propKey === HoopsState.selectedPropKey)
        || HoopsState.flagshipFivePack[0]
        || HoopsState.processedProps[0];

    if (!p) {
        AppState._lastRenderedInspectorKey = null;
        container.innerHTML = `<div class="empty-state" style="border:none;">Select any Men's CBB matchup to inspect Arena Physics, M12 Steals/Blocks/FT, and M13 OReb%/DReb% Glass control.</div>`;
        return;
    }
    const _sameHoopsInspKey = (AppState._lastRenderedInspectorKey === `cbb:${p.propKey}`);
    const _savedHoopsInspScroll = _sameHoopsInspKey ? _captureInspectorScrollState(container) : null;
    AppState._lastRenderedInspectorKey = `cbb:${p.propKey}`;

    const g = p.gameRecord;
    const locked = (AppState.activeMode === "tip");
    const inSlip = HoopsState.selectedParlayLegs.has(p.propKey);
    const col = getTierColor(p.tierBadge);
    const isMl = (p.marketType === "moneyline");
    const projDisp = isMl ? `${p.activeModelPct.toFixed(1)}%` : (p.marketType === "spread" ? fmtSigned(p.projectedMean, 1) : Number(p.projectedMean).toFixed(1));
    const m7 = g.m7, m8 = g.m8, m11 = g.m11, m12 = g.m12, m13 = g.m13Details;

    const tipM12Key = registerTipHTML(`h_m12_${p.propKey}`, `
        <div class="dp-pop-head"><span>M12 STEALS &middot; BLOCKS &middot; 2H FT CLOSER</span><span style="color:${m12.netM12Points >= 0 ? "var(--emerald)" : "var(--red)"};">${fmtSigned(m12.netM12Points, 2)} pts</span></div>
        <div class="dp-pop-why">Combines live-ball steals (~1.32 PPP), rim-protection blocks (~0.82 PPP deterrence + transition), net turnovers, and late-game FT% closing accuracy.</div>
        <div class="dp-pop-rows">
            ${_popRow("Steal % (Away / Home)", `${m12.awayStlPct}% / ${m12.homeStlPct}% (${fmtSigned(m12.netStealsPts, 2)} pts)`)}
            ${_popRow("Block % (Away / Home)", `${m12.awayBlkPct}% / ${m12.homeBlkPct}% (${fmtSigned(m12.netBlocksPts, 2)} pts)`)}
            ${_popRow("FT % (Away / Home)", `${m12.awayFtPct}% / ${m12.homeFtPct}% (${fmtSigned(m12.netFtCloserPts, 2)} pts)`)}
        </div>
    `);
    const tipM13Key = registerTipHTML(`h_m13_${p.propKey}`, `
        <div class="dp-pop-head"><span>M13 GLASS (OREB% / DREB%) &amp; M_RISE</span><span style="color:var(--gold);">${m13.mRiseMultiplier.toFixed(3)}x</span></div>
        <div class="dp-pop-why">Measures extra-possession offensive rebounding and one-and-done defensive rebounding blended with defensive disruption to price live spoilers &amp; trap chalk.</div>
        <div class="dp-pop-rows">
            ${_popRow("OReb % (Away / Home)", `${m13.awayOrebPct}% / ${m13.homeOrebPct}%`)}
            ${_popRow("DReb % (Away / Home)", `${m13.awayDrebPct}% / ${m13.homeDrebPct}%`)}
            ${_popRow("Net Glass Edge (Home)", `${fmtSigned(m13.netGlassHomePts, 2)} pts`)}
            ${_popRow("Underdog Glass / Havoc", `${m13.glassRatio}x Glass · ${m13.dogHavocRatio}x Havoc`)}
        </div>
    `);

    const signalBars = [
        { label: "M9 Ridge Core", val: Math.min(96, Math.max(15, p.tipModelPct)), txt: `${p.tipModelPct.toFixed(1)}%`, color: getTierColor(p.tipBadge), tipKey: "" },
        { label: "M7 Arena/Alt", val: Math.min(96, Math.max(12, g.arenaImpact.score * 10)), txt: `${g.arenaImpact.score.toFixed(1)}/10`, color: g.arenaImpact.isEdge ? "var(--cyan)" : "var(--text-2)", tipKey: "" },
        { label: "M12 Stl/Blk/FT", val: Math.min(96, Math.max(15, 50 + m12.netM12Points * 18)), txt: `${fmtSigned(m12.netM12Points, 2)}`, color: m12.netM12Points >= 0 ? "var(--emerald)" : "var(--red)", tipKey: tipM12Key },
        { label: "M13 Glass/Reb", val: Math.min(96, Math.max(15, 50 + m13.netGlassHomePts * 20)), txt: `${fmtSigned(m13.netGlassHomePts, 2)}`, color: m13.netGlassHomePts >= 0 ? "var(--gold)" : "var(--cyan)", tipKey: tipM13Key }
    ];

    const sc = g.daVinciScript;
    const kellyStr = p.quarterKellyPct > 0 ? `f*: ${p.quarterKellyPct}%${p.isKellyCapped ? " (4% CAP)" : ""}` : "0% Kelly";

    container.innerHTML = `
        <div class="insp-head">
            <div>
                <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap; margin-bottom:4px;">
                    <span class="badge b-cbb">NCAAB</span>
                    ${g.postseasonRegime === "MARCH_MADNESS" ? `<span class="badge b-gold">${g.tournamentRound || "MARCH MADNESS"} MODE</span>` : (g.postseasonRegime === "CONF_TOURNEY" ? `<span class="badge b-cyan">CONF TOURNEY MODE</span>` : "")}
                    <span class="mono" style="font-size:11px; color:var(--text-2);">${g.matchup} • ${g.tipoffShort}</span>
                    ${p.flagshipSlot ? `<span class="badge ${p.flagshipSlot.includes("MÉNAGE") ? "b-gold" : "b-cyan"}">${p.flagshipSlot}</span>` : ""}
                </div>
                <div style="font-size:18px; font-weight:800; display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                    <span>${p.shortTitle}</span>
                    <span id="insp-tier-badge-wrap">${renderTierBadgeHTML(p.tierBadge)}</span>
                    ${p.isApexStack ? renderApexStackBadgeHTML(p, true) : (p.isGoldMine ? renderGoldMineBadgeHTML(p, true) : "")}
                    ${renderHoopsEliteBadgeHTML(p)}
                </div>
            </div>
            <button type="button" class="chip mobile-close-btn" onclick="window.closeMobileInspector()">✕</button>
        </div>

        <div class="insp-body">
            <!-- DAVINCI HARDWOOD DUAL-SLIDER STUDIO (TOP OF CARD IN DAVINCI MODE) -->
            ${AppState.activeMode === "davinci" ? renderDaVinciStudioHTML(g, "ncaab") : ""}
            <div id="insp-live-banner-slot">${renderLiveInspectorBannerHTML(getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName, g.slateDate), pickToLiveOpts(p, "ncaab"))}</div>
            ${p.isApexStack ? `
                    <div class="dp-insp-callout is-apex">
                        <div class="dp-insp-callout-head mono">
                            <span>APEX STACK CALLOUT</span>
                            <span>[APEX STACK]</span>
                        </div>
                        <div class="dp-insp-callout-body" style="margin-bottom:5px;">Highest-conviction DixPix tier — fires when multiple independent hardwood signals align cleanly on standard straight lines.</div>
                        <div class="dp-insp-callout-proof mono" style="color:var(--emerald);">Overall Hit Rate: 78.9% Straight</div>
                    </div>
                ` : (p.isGoldMine ? `
                    <div class="dp-insp-callout is-gold-mine">
                        <div class="dp-insp-callout-head mono">
                            <span>GOLD MINE CALLOUT</span>
                            <span>[GOLD MINE]</span>
                        </div>
                        <div class="dp-insp-callout-body" style="margin-bottom:5px;">Ultra-selective situational tier reserved for rare, historically dominant straight-line hardwood spots.</div>
                        <div class="dp-insp-callout-proof mono" style="color:var(--emerald);">Overall Hit Rate: 83.3% Straight</div>
                    </div>
                ` : "")}
            ${p.convLabel ? `<div class="guardrail-alert ${(p.hotStreakVeto || p.reverseSteamVeto) ? "hard" : "warn"}" style="${p.isTierA ? "border-color:var(--gold-bd); background:var(--gold-bg); color:var(--gold);" : (p.isP1Elite ? "border-color:var(--purple-bd); background:var(--purple-bg); color:var(--purple);" : (p.tierBadge === "SMASH" ? "border-color:var(--emerald-bd); background:var(--emerald-bg); color:var(--emerald);" : ""))}">${p.isTierA ? "TIER A · P1 ELITE — " : (p.isP1Elite ? "P1 ELITE · TIER B — " : "")}${p.convLabel}${p.isTierA ? " · Tightened X7 (>=1.5pt, <=12.5)" : (p.isP1Elite ? " · Tightened X10 (>=1.5pt, <=6.5)" : "")}</div>` : ""}
            ${(() => {
                const hasStarInj = (Math.abs(Number((g.homeTel && g.homeTel.star_injury_delta) || 0)) >= 0.1 || Math.abs(Number((g.awayTel && g.awayTel.star_injury_delta) || 0)) >= 0.1);
                const hasTxn = Boolean((g.homeTel && g.homeTel.txn_alert) || (g.awayTel && g.awayTel.txn_alert));
                const hRwCbb = [
                    ...((g.awayTel && Array.isArray(g.awayTel.rotowire_wire)) ? g.awayTel.rotowire_wire.map(r => Object.assign({ team: g.awayTeam }, r)) : []),
                    ...((g.homeTel && Array.isArray(g.homeTel.rotowire_wire)) ? g.homeTel.rotowire_wire.map(r => Object.assign({ team: g.homeTeam }, r)) : [])
                ];
                if (!hasStarInj && !hasTxn && hRwCbb.length === 0) return "";
                if (locked) {
                    return `<div class="guardrail-alert warn" style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; cursor:pointer;" onclick="window.unlockBallsDeepMode(event)"><span><strong>HARDWOOD ROSTER &amp; ROTOWIRE RECEIPT [LOCKED]:</strong> Unlock Balls Deep for live RotoWire blurbs, active Starting 5 &amp; TXN deltas.</span><span style="color:var(--gold); font-weight:800; white-space:nowrap;">Unlock &rarr;</span></div>`;
                }
                const out = [];
                if (hRwCbb.length > 0) {
                    const rwTxt = hRwCbb.slice(0, 4).map(r => `${r.team}: [${r.status || "WIRE"}] ${r.headline}`).join(" | ");
                    out.push(`<div class="guardrail-alert warn" style="border-color:var(--cyan-bd); color:var(--cyan);">ROTOWIRE WIRE (BALLS DEEP): ${_bcpEsc(rwTxt)}</div>`);
                }
                if (hasStarInj) {
                    const notes = [];
                    if (g.awayTel && Math.abs(Number(g.awayTel.star_injury_delta || 0)) >= 0.1) notes.push(`${g.awayTeam}: ${g.awayTel.star_injury_note || fmtSigned(g.awayTel.star_injury_delta, 2) + " pts"}`);
                    if (g.homeTel && Math.abs(Number(g.homeTel.star_injury_delta || 0)) >= 0.1) notes.push(`${g.homeTeam}: ${g.homeTel.star_injury_note || fmtSigned(g.homeTel.star_injury_delta, 2) + " pts"}`);
                    out.push(`<div class="guardrail-alert warn">NET-REPLACEMENT INJURY (k=0.2391 Fib): ${notes.join(" | ")}</div>`);
                }
                if (hasTxn) {
                    const txNotes = [g.awayTel && g.awayTel.txn_note ? `${g.awayTeam}: ${g.awayTel.txn_note}` : "", g.homeTel && g.homeTel.txn_note ? `${g.homeTeam}: ${g.homeTel.txn_note}` : ""].filter(Boolean);
                    out.push(`<div class="guardrail-alert warn" style="border-color:var(--cyan-bd); color:var(--cyan);">ROSTER TXN WIRE: ${txNotes.join(" | ")}</div>`);
                }
                return out.join("");
            })()}
            ${g.unratedTeam
                ? `<div class="guardrail-alert hard">UNRATED TEAM BLIND SPOT — One team has 0 rated D-I games on file. Spread, Total &amp; Moneyline are quarantined from SMASH, 6-Pack &amp; Raw Dogs.</div>`
                : (g.spreadQuarantined ? `<div class="guardrail-alert warn">MARKET DIVERGENCE (${g.spreadDivergencePts} pts) — Quarantined from SMASH, 6-Pack, ML &amp; Ceilings. Check late tip-off injury wire.</div>` : "")
            }
            ${(m12.homeFtWarning || m12.awayFtWarning) ? (() => {
                const tm = m12.homeFtWarning ? g.homeTeam : g.awayTeam;
                const cft = m12.homeFtWarning ? m12.homeClutchFtPct : m12.awayClutchFtPct;
                const sft = m12.homeFtWarning ? m12.homeFtPct : m12.awayFtPct;
                const statLbl = (cft < 66.0) ? `${cft}% Clutch FT` : `${sft}% Season FT`;
                return `<div class="guardrail-alert warn">M12 FT CLOSER ALERT: ${tm} (${statLbl}) vulnerable to late intentional fouling.</div>`;
            })() : ""}

            <div class="stat-trio">
                <div class="stat-box">
                    <div class="stat-k">${isMl ? "Vegas ML" : "Vegas Line"}</div>
                    <div class="stat-v">${p.lineDisplay}</div>
                    <div id="insp-live-odds-sub-slot">${renderLiveOddsSubscriptHTML(p, getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName, g.slateDate), true)}</div>
                    ${(!isMl && p.openLine !== null) ? (() => {
                        const openStr = (p.marketType === "spread") ? fmtSigned(p.openLine, 1) : Number(p.openLine).toFixed(1);
                        const st = Number(p.steamForPick || 0);
                        const stTag = Math.abs(st) >= 0.5
                            ? ` · <span style="color:${st > 0 ? "var(--emerald)" : "var(--gold)"}; font-weight:700;">${st > 0 ? "+" : ""}${st.toFixed(1)}</span>`
                            : "";
                        return `<div class="mono" style="font-size:10px; color:var(--text-3); margin-top:2px;">Open ${openStr}${stTag}</div>`;
                    })() : ""}
                </div>
                <div class="stat-box">
                    <div class="stat-k">${isMl ? "DixPix Win %" : "DixPix Proj"}</div>
                    <div class="stat-v" id="insp-proj-val" style="color:${col};">${projDisp}</div>
                </div>
                <div class="stat-box">
                    <div class="stat-k">Model EV</div>
                    <div class="stat-v" id="insp-ev-val" style="color:${col};">${p.divergenceQuarantined ? "BLIND SPOT" : `${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(1)}%`}</div>
                </div>
            </div>

            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; padding:9px 12px; border-radius:var(--r-sm); background:var(--bg-input); border:1px solid ${g.mlIsUpset && !locked ? "var(--gold-bd)" : "var(--border)"}; font-family:var(--font-mono); font-size:11.5px;">
                <span id="insp-ml-winner-txt">Outright Winner: <strong style="color:var(--text-1);">${g.mlWinnerTeam}</strong> (${g.mlWinnerProbPct}%) · Poss ${g.m9Base.projectedPossessions}</span>
                ${g.mlIsUpset ? (locked ? renderLockSpanHTML("Raw Dog [LOCKED]") : `<span class="badge b-gold">RAW DOG</span>`) : `<span style="color:var(--text-3); font-size:10.5px;">HFA ${g.m9Base.hfaApplied}</span>`}
            </div>

            <!-- ZERO-WEIGHT WHY THE PICK RECEIPTS -->
            ${renderWhyPickBoxHTML(p, "ncaab")}
            ${renderForensicLineupReceiptCardHTML(g, true, { collapsibleOpen: true })}

            <!-- LOCATION-SYNCED ARENA, SIGHTLINE & ALTITUDE MOAT -->
            <div class="weather-edge-box">
                <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
                    <span style="font-weight:800; font-size:12.5px; color:var(--cyan);">Synced Arena &amp; Altitude Edge</span>
                    <span class="mono" style="font-size:11px; color:var(--text-2);">${m7.isNeutralSite ? "Neutral Site" : "Campus Gym"}</span>
                </div>
                <p style="font-size:12px; color:var(--text-2); margin-top:6px;">${g.arenaImpact.summary}</p>
                <div class="weather-grid">
                    <div class="w-metric">
                        <div class="w-metric-k">LOCATION / ELEV</div>
                        <div class="w-metric-v">${m7.venueLocation || m7.venueName} (${m7.venueElevFeet.toLocaleString()} ft)</div>
                    </div>
                    <div class="w-metric">
                        <div class="w-metric-k">AIR &rho; / BALL PSI</div>
                        <div class="w-metric-v">${m7.airDensityRho} kg/m³ · PSI ${m7.ballPsiShiftPct}%</div>
                    </div>
                    <div class="w-metric">
                        <div class="w-metric-k">SIGHTLINE 3PT MOD</div>
                        <div class="w-metric-v">${fmtSigned(m7.sightlineEfgDeltaPct, 1)}% eFG (${fmtSigned(m7.sightlineTotalPts, 1)} pts)</div>
                    </div>
                    <div class="w-metric">
                        <div class="w-metric-k">10-ZONE NET ALT</div>
                        <div class="w-metric-v" style="color:${m11.zoneNumber >= 7 ? "var(--gold)" : "var(--text-1)"};">${locked ? `${m7.venueElevM}m` : `Z${m11.zoneNumber} ${m11.direction} (${m11.deltaFeet >= 0 ? "+" : ""}${m11.deltaFeet} ft)`}</div>
                    </div>
                </div>
            </div>

            <!-- SIGNAL DRIVERS -->
            <div class="chart-box">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span style="font-weight:700; font-size:12.5px;">Hardwood Signal Drivers</span>
                    <span class="mono" id="insp-sig-meta" style="font-size:11px; color:var(--text-3);">Win ${p.activeModelPct.toFixed(1)}% · ${kellyStr}</span>
                </div>
                <div class="bar-chart">
                    ${signalBars.map(b => `
                        <div class="bar-row ${b.tipKey ? "has-tip" : ""}" ${b.tipKey ? `data-tip-key="${b.tipKey}" data-tip-tap="1"` : ""}>
                            <span style="color:var(--text-2);">${b.label}${b.tipKey ? `<span class="tip-hint">ⓘ</span>` : ""}</span>
                            <div class="bar-track"><div class="bar-fill" style="width:${b.val}%; background:${b.color};"></div></div>
                            <span style="text-align:right; font-weight:700; color:${b.color};">${b.txt}</span>
                        </div>
                    `).join("")}
                </div>
            </div>

            ${locked ? `
                <div class="bd-panel locked">
                    <div class="mono" style="font-size:11px; font-weight:800; color:var(--gold); margin-bottom:5px;">BALLS DEEP HARDWOOD LOCKED</div>
                    <div style="font-size:12px; color:var(--text-2); margin-bottom:12px;">
                        Unlock Foul-Cluster Safe Cushion Alts, Regime Safe Totals, M12 Steals/Blocks/FT, M13 OReb%/DReb% Glass &amp; Ceiling (+&phi;).
                    </div>
                    <button type="button" class="primary-btn gold" onclick="window.unlockBallsDeepMode(event)">Unlock Balls Deep Mode</button>
                </div>
            ` : `
                <div class="bd-panel">
                    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:6px;">
                        <span style="font-weight:800; font-size:12.5px; color:var(--emerald);">Balls Deep Hardwood Execution</span>
                        <span class="mono" style="font-size:10.5px; color:var(--text-2);">M11–13 Overlay: <strong>${fmtSigned(g.psiBd, 2)} pts</strong></span>
                    </div>
                    <div class="exec-row">
                        <span style="color:var(--cyan);">${p.keyAltNote || "Hardwood Safe Cushion"}</span>
                        <span style="text-align:right;"><strong>${p.safeFloorLabel}</strong> · ${p.safeFloorWinPct}%</span>
                    </div>
                    <div class="exec-row">
                        <span style="color:var(--emerald);">PBP Clutch FT% (Last 5m)</span>
                        <strong style="text-align:right;">${g.awayTeam} ${m12.awayClutchFtPct || m12.awayFtPct}% vs ${g.homeTeam} ${m12.homeClutchFtPct || m12.homeFtPct}% (${fmtSigned(m12.clutchFtEdgeHome || 0, 2)})</strong>
                    </div>
                    <div class="exec-row">
                        <span style="color:var(--cyan);">Def Style &amp; Press/Zone</span>
                        <strong style="text-align:right;">${g.awayTeam} ${g.awayTel.def_style || "BAL"} vs ${g.homeTeam} ${g.homeTel.def_style || "BAL"} (${fmtSigned((g.block3 && g.block3.pzEdgeHome) || 0, 2)})</strong>
                    </div>
                    <div class="exec-row">
                        <span style="color:var(--emerald);">M12 Stl/Blk/FT Edge</span>
                        <strong style="text-align:right;">Stl ${fmtSigned(m12.netStealsPts, 1)} · Blk ${fmtSigned(m12.netBlocksPts, 1)} · FT ${fmtSigned(m12.netFtCloserPts, 1)}</strong>
                    </div>
                    <div class="exec-row">
                        <span style="color:var(--gold);">M13 Glass (OReb/DReb)</span>
                        <strong style="text-align:right;">${g.awayTeam} ${m13.awayOrebPct}/${m13.awayDrebPct}% vs ${g.homeTeam} ${m13.homeOrebPct}/${m13.homeDrebPct}%</strong>
                    </div>
                    <div class="exec-row">
                        <span style="color:var(--gold);">Ceiling (+&phi;)</span>
                        ${p.divergenceQuarantined ? `<strong style="color:var(--gold);">Quarantined</strong>` : `<strong>${p.bdAltLabel} (${p.bdAltEvPct > 0 ? "+" : ""}${p.bdAltEvPct.toFixed(1)}% EV)</strong>`}
                    </div>
                </div>
            `}

            <div class="ql-deeplink-bar">
                <button type="button" class="chip active-weather" style="flex:1; justify-content:center; font-size:10.5px;" onclick="if(window.DixPixQuantLab) window.DixPixQuantLab.openGameIn('decision_inspector', '${g.gameId}', '${p.marketType}', 'ACTIVE')">Decision Inspector</button>
                <button type="button" class="chip" style="flex:1; justify-content:center; font-size:10.5px;" onclick="if(window.DixPixQuantLab) window.DixPixQuantLab.openGameIn('prob_explorer', '${g.gameId}', '${p.marketType}', 'ACTIVE')">Prob Explorer</button>
                <button type="button" class="chip" style="flex:1; justify-content:center; font-size:10.5px;" onclick="if(window.DixPixQuantLab) window.DixPixQuantLab.openGameIn('scenario_lab', '${g.gameId}', '${p.marketType}', 'ACTIVE')">Scenario Lab</button>
            </div>

            <button type="button" class="primary-btn ${inSlip ? "cyan" : ""}" onclick="window.toggleParlayLeg('${p.propKey}', event)">
                ${inSlip ? "✓ In Hoops Slip (Click to Remove)" : "+ Add to Hoops Bet Slip"}
            </button>
        </div>
    `;
    if (_savedHoopsInspScroll) _restoreInspectorScrollState(container, _savedHoopsInspScroll);
}

// ==========================================
// HOOPS VIEW 2: FLAGSHIP 5-PACK & PORKY'S FADES
// ==========================================
function renderHoopsFlagshipFivePack() {
    const container = document.getElementById("flagship-five-pack-container");
    if (!container) return;
    const locked = (AppState.activeMode === "tip");
    const isPorkys = (AppState.fivePackView === "porkys");

    if (!isPorkys) {
        if (HoopsState.flagshipFivePack.length === 0) {
            container.innerHTML = `<div class="empty-state">No pre-tip Men's CBB Flagship 6-Pack plays loaded yet (waiting for <code>hoops_data.json</code>).</div>`;
            return;
        }
        container.innerHTML = HoopsState.flagshipFivePack.map(p => {
            const inSlip = HoopsState.selectedParlayLegs.has(p.propKey);
            const col = getTierColor(p.tierBadge);
            const projDisp = p.marketType === "spread" ? fmtSigned(p.projectedMean, 1) : Number(p.projectedMean).toFixed(1);
            return `
                <div class="clean-card" style="display:flex; justify-content:space-between; align-items:center; gap:14px; flex-wrap:wrap; cursor:pointer;" onclick="window.setAppView('picks'); window.selectPick('${p.propKey}', true);">
                    <div style="flex:1; min-width:240px;">
                        <div style="display:flex; align-items:center; gap:7px; flex-wrap:wrap; margin-bottom:6px;">
                            <span class="badge ${p.flagshipSlot.includes("MÉNAGE") ? "b-gold" : "b-cyan"}">${p.flagshipSlot}</span>
                            <span class="badge b-cbb">NCAAB</span>
                            <span class="mono" style="font-size:11px; color:var(--text-3);">${p.matchup} • ${p.gameRecord.tipoffShort}</span>
                            ${renderHoopsVenuePillHTML(p.gameRecord)}
                        </div>
                        <div style="font-size:15.5px; font-weight:800; display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                            <span>${p.shortTitle}</span>${renderTierBadgeHTML(p.tierBadge)}${renderHoopsEliteBadgeHTML(p)}${p.convLabel ? `<span class="badge ${p.isTierA ? "b-smash" : "b-cyan"}">${p.convLabel}</span>` : ""}
                        </div>
                        <div class="mono" style="font-size:11.5px; color:var(--text-2); margin-top:5px;">
                            Proj <strong style="color:${col};">${projDisp}</strong> · Win <strong style="color:${col};">${p.activeModelPct.toFixed(1)}%</strong> (${p.evPct > 0 ? "+" : ""}${p.evPct.toFixed(1)}% EV)
                        </div>
                        <div class="mono" style="font-size:11px; margin-top:6px;">
                            ${locked ? renderLockSpanHTML("Unlock Balls Deep for Foul-Cluster Safe Cushion & Ceiling (+φ)") : `<span style="color:var(--cyan);">${p.safeFloorLabel} (${p.safeFloorWinPct}%)</span> · <span style="color:var(--gold);">${p.bdAltLabel}</span>`}
                        </div>
                    </div>
                    <button type="button" class="add-btn ${inSlip ? "in-slip" : ""}" onclick="window.toggleParlayLeg('${p.propKey}', event)">${inSlip ? "✓" : "+"}</button>
                </div>
            `;
        }).join("");
        return;
    }

    if (HoopsState.porkysFivePack.length === 0) {
        container.innerHTML = `<div class="empty-state">No Men's CBB &le;-19.0% EV public traps flagged on today's board yet.</div>`;
        return;
    }
    container.innerHTML = HoopsState.porkysFivePack.map(item => {
        const trap = item.trapProp, fade = item.fadeProp;
        const inSlip = HoopsState.selectedParlayLegs.has(fade.propKey);
        return `
            <div class="clean-card">
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">
                    <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                        <span class="badge b-pass">${item.slotLabel}</span>
                        <span class="badge b-cbb">NCAAB</span>
                        <span class="mono" style="font-size:11px; color:var(--text-3);">${fade.matchup}</span>
                        ${renderHoopsVenuePillHTML(fade.gameRecord)}
                    </div>
                    <button type="button" class="add-btn ${inSlip ? "in-slip" : ""}" onclick="window.toggleParlayLeg('${fade.propKey}', event)">${inSlip ? "✓" : "+"}</button>
                </div>
                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:10px;">
                    <div style="padding:10px 12px; border-radius:8px; background:var(--red-bg); border:1px solid var(--red-bd);">
                        <div class="mono" style="font-size:10px; font-weight:800; color:var(--red);">PUBLIC CHALK TRAP (PASS)</div>
                        <div style="font-weight:800; font-size:14px; margin-top:3px;">${trap.shortTitle}</div>
                        <div class="mono" style="font-size:11.5px; color:var(--red); margin-top:2px;">Proj ${fmtSigned(trap.tipProjectedMean, 1)} · Win ${trap.tipModelPct.toFixed(1)}% (${trap.tipEvPct.toFixed(1)}% EV)</div>
                    </div>
                    <div style="padding:10px 12px; border-radius:8px; background:var(--cyan-bg); border:1px solid var(--cyan-bd);">
                        <div class="mono" style="font-size:10px; font-weight:800; color:var(--cyan);">COUNTER-STRIKE SAFE CUSHION FADE</div>
                        <div style="font-weight:800; font-size:14px; margin-top:3px;">${locked ? `${fade.shortTitle} · ${renderLockSpanHTML("Floor [LOCKED]")}` : `${fade.pickTeamCode} ${fade.safeFloorLabel}`}</div>
                        <div class="mono" style="font-size:11.5px; color:var(--cyan); margin-top:2px;">${locked ? `Straight Fade Win: ${fade.tipModelPct.toFixed(1)}%` : `Floor Win ${fade.safeFloorWinPct}% · Base ${fade.lineDisplay}`}</div>
                    </div>
                </div>
            </div>
        `;
    }).join("");
}

// ==========================================
// HOOPS VIEW 3: ARENA, SIGHTLINE & 10-ZONE ALTITUDE LAB
// ==========================================
function renderHoopsArenaLab() {
    const grid = document.getElementById("weather-lab-grid");
    const tbl = document.getElementById("biolab-container");
    const games = HoopsState.processedGames.filter(g => !isHoopsGameFinal(g));
    const locked = (AppState.activeMode === "tip");

    if (grid) {
        if (games.length === 0) {
            grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;">No active Men's CBB arenas loaded yet.</div>`;
        } else {
            const sorted = [...games].sort((a, b) => (b.arenaImpact.score || 0) - (a.arenaImpact.score || 0));
            grid.innerHTML = sorted.map(g => `
                <div class="clean-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:8px;">
                        <div>
                            <span class="mono" style="font-size:10.5px; color:var(--text-3);">NCAAB · ${g.tipoffShort} · ${g.m7.isNeutralSite ? "NEUTRAL" : "CAMPUS"}</span>
                            <div style="font-size:16px; font-weight:800;">${g.matchup}</div>
                        </div>
                        ${renderHoopsVenuePillHTML(g)}
                    </div>
                    <p style="font-size:12px; color:var(--text-2); margin-bottom:10px;">${g.arenaImpact.summary}</p>
                    <div class="weather-grid">
                        <div class="w-metric"><div class="w-metric-k">SYNCED VENUE</div><div class="w-metric-v">${g.m7.venueLabel}</div></div>
                        <div class="w-metric"><div class="w-metric-k">AIR &rho; / BALL PSI</div><div class="w-metric-v">${g.m7.airDensityRho} · ${g.m7.ballPsiShiftPct}% PSI</div></div>
                        <div class="w-metric"><div class="w-metric-k">SIGHTLINE &Delta;eFG%</div><div class="w-metric-v">${fmtSigned(g.m7.sightlineEfgDeltaPct, 1)}% (${fmtSigned(g.m7.sightlineTotalPts, 1)} pts)</div></div>
                        <div class="w-metric"><div class="w-metric-k">10-ZONE NET ALT</div><div class="w-metric-v" style="color:${g.m11.zoneNumber >= 7 ? "var(--gold)" : "var(--cyan)"};">${locked ? `${g.m7.venueElevFeet.toLocaleString()} ft` : `Z${g.m11.zoneNumber} ${g.m11.direction} (${g.m11.psiElevPts} pts)`}</div></div>
                    </div>
                </div>
            `).join("");
        }
    }

    if (tbl) {
        tbl.innerHTML = `
            <table class="pf-table">
                <thead>
                    <tr>
                        <th>Matchup</th><th>Synced Arena &amp; Site</th><th>Elev (ft) / Net &Delta;h</th><th>Indoor &rho;</th>
                        <th>Ball PSI Shift</th><th>Sightline &Delta;eFG%</th><th>1H&rarr;2H Curve</th><th>M11 &Psi;_elev / Bench</th>
                    </tr>
                </thead>
                <tbody>
                    ${games.map(g => `
                        <tr>
                            <td><strong>${g.matchup}</strong></td>
                            <td>${g.m7.venueLabel}<br><small style="color:var(--text-3);">${g.m7.isNeutralSite ? "Neutral (" + g.m7.sightlineType + ")" : "Campus Home"}</small></td>
                            <td>${g.m7.venueElevFeet.toLocaleString()} ft<br><small style="color:var(--text-2);">Net ${g.m11.deltaFeet >= 0 ? "+" : ""}${g.m11.deltaFeet} ft (Z${g.m11.zoneNumber})</small></td>
                            <td>${g.m7.airDensityRho}</td>
                            <td>${g.m7.ballPsiShiftPct}%</td>
                            <td>${fmtSigned(g.m7.sightlineEfgDeltaPct, 1)}%</td>
                            <td>${locked ? renderLockSpanHTML("LOCKED") : g.m11.halfCurve.join(" → ")}</td>
                            <td>${locked ? renderLockSpanHTML("LOCKED") : `&Psi;: ${g.m11.psiElevPts} · Bench ${g.m11.benchFatigueHomePts}`}</td>
                        </tr>
                    `).join("") || `<tr><td colspan="8" style="text-align:center; padding:18px; color:var(--text-2);">No active Men's CBB arenas loaded.</td></tr>`}
                </tbody>
            </table>
        `;
    }
}

// ==========================================
// HOOPS VIEW 5: 13-MODULE HARDWOOD COMPENDIUM & TELEMETRY + DOSSIER
// ==========================================
function renderHoopsCompendiumBoard() {
    const tbody = document.getElementById("compendium-board-body");
    if (!tbody) return;
    const games = HoopsState.processedGames;
    if (games.length === 0) {
        tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; color:var(--text-2); padding:20px;">No active Men's CBB matchups loaded yet.</td></tr>`;
        return;
    }
    const locked = (AppState.activeMode === "tip");
    tbody.innerHTML = games.map(g => {
        if (locked) {
            return `
                <tr class="clickable-row" onclick="window.openModuleDossier('hoops_live', '${g.gameId}')">
                    <td><strong>${g.matchup}</strong> ↗<br><small style="color:var(--text-3);">${g.m7.venueLabel} · ${g.mlWinnerTeam} ${g.mlWinnerProbPct}%</small></td>
                    <td colspan="7" onclick="window.unlockBallsDeepMode(event)">${renderLockSpanHTML("Unlock Balls Deep for M7–M13 Hardwood Compendium (M12 Blocks/Steals/FT & M13 OReb/DReb Glass) →")}</td>
                </tr>
            `;
        }
        const m7 = g.m7, m8 = g.m8, m11 = g.m11, m12 = g.m12, m13 = g.m13Details;
        const fib = calcMasterFibonacciAggregate({
            m1: (g.vegasHomeSpread - g.m9Base.fairHomeSpread) * 0.08,
            m5: 0,
            m7: (1.204 - m7.airDensityRho) * 2.5 + (m7.sightlineEfgDeltaPct * 0.08),
            m6: 0, m10: 0,
            m12: m12.netM12Points * 0.18,
            m2: 0, m3: 0,
            m11: (-m11.psiElevPts - m11.benchFatigueHomePts) * 0.25,
            m4: 0,
            m8: m8.netStrainIndex * 0.12
        }, 13, 0.618, m13.mRiseMultiplier);
        const probCol = fib.liveAdjustedProb >= 52.4 ? "var(--emerald)" : "var(--red)";

        return `
            <tr class="clickable-row" onclick="window.openModuleDossier('hoops_live', '${g.gameId}')">
                <td><strong>${g.matchup}</strong> ↗<br><small style="color:var(--text-3);">${g.m7.venueLabel}</small><br><small style="color:var(--gold); font-weight:700;">${g.mlWinnerTeam} ML ${g.mlWinnerProbPct}%</small></td>
                <td>${m7.airDensityRho}<br><small style="color:var(--text-2);">${fmtSigned(m7.sightlineEfgDeltaPct, 1)}% eFG</small></td>
                <td style="color:${m8.netStrainIndex > 0.8 ? "var(--red)" : "var(--text-1)"};">CSI ${m8.circadianStrainIndex}${m8.awayB2B ? "<br><small style='color:var(--gold);'>B2B</small>" : ""}</td>
                <td style="color:var(--cyan); font-weight:700;">Z${m11.zoneNumber} ${m11.direction.slice(0,4)} (${m11.psiElevPts})<br><small style="color:var(--text-2);">Bench ${m11.homeBenchPct}%/${m11.awayBenchPct}%</small></td>
                <td style="color:${m12.netM12Points >= 0 ? "var(--emerald)" : "var(--red)"}; font-weight:700;">${fmtSigned(m12.netM12Points, 2)} pts<br><small style="color:var(--text-2);">Blk ${fmtSigned(m12.netBlocksPts, 1)} · Stl ${fmtSigned(m12.netStealsPts, 1)} · FT ${fmtSigned(m12.netFtCloserPts, 1)}</small></td>
                <td style="color:${m13.netGlassHomePts >= 0 ? "var(--emerald)" : "var(--red)"}; font-weight:700;">${m13.mRiseMultiplier.toFixed(3)}x (${fmtSigned(m13.netGlassHomePts, 2)} Glass)<br><small style="color:var(--text-2);">OReb ${m13.homeOrebPct}%/${m13.awayOrebPct}% · DReb ${m13.homeDrebPct}%/${m13.awayDrebPct}%</small></td>
                <td style="font-weight:700; color:${fib.omegaFibScore >= 0 ? "var(--emerald)" : "var(--red)"};">${fmtSigned(fib.omegaFibScore, 4)}</td>
                <td style="font-weight:800; color:${probCol};">${fib.liveAdjustedProb.toFixed(1)}%</td>
            </tr>
        `;
    }).join("");
}

function renderHoopsTelemetryInspector() {
    const container = document.getElementById("telemetry-container");
    if (!container) return;
    const games = HoopsState.processedGames;
    if (games.length === 0) {
        container.innerHTML = `<div class="empty-state" style="border:none;">No active Men's CBB telemetry loaded.</div>`;
        return;
    }
    const showBd = (AppState.activeMode !== "tip");
    container.innerHTML = `
        <table class="pf-table">
            <thead>
                <tr><th>Matchup</th><th>Synced Arena</th><th>Proj Poss</th><th>M12 Stl/Blk/FT</th><th>M13 OReb/DReb</th><th>M11–13 Overlay</th><th>Fair Home Spread (M9)</th></tr>
            </thead>
            <tbody>
                ${games.map(g => `
                    <tr class="clickable-row" onclick="window.openModuleDossier('hoops_live', '${g.gameId}')">
                        <td><strong>${g.matchup}</strong> ↗</td>
                        <td>${g.m7.venueLabel}</td>
                        <td>${g.m9Base.projectedPossessions}</td>
                        <td style="color:${g.m12.netM12Points >= 0 ? "var(--emerald)" : "var(--red)"};">${fmtSigned(g.m12.netM12Points, 2)} pts</td>
                        <td style="color:${g.m13Details.netGlassHomePts >= 0 ? "var(--emerald)" : "var(--red)"};">${fmtSigned(g.m13Details.netGlassHomePts, 2)} pts</td>
                        <td>${showBd ? `<span style="color:var(--gold); font-weight:700;">${fmtSigned(g.psiBd, 2)} pts</span>` : renderLockSpanHTML("LOCKED")}</td>
                        <td><strong>${g.homeTeam} ${fmtSigned(g.m9.fairHomeSpread, 1)}</strong> (Vegas ${fmtSigned(g.vegasHomeSpread, 1)})</td>
                    </tr>
                `).join("")}
            </tbody>
        </table>
    `;
}

function openHoopsModuleDossier(kind, id) {
    AppState.activeDossier = { kind, id };
    const drawer = document.getElementById("dossier-drawer");
    const bd = document.getElementById("drawer-backdrop");
    const titleEl = document.getElementById("dossier-drawer-title");
    const subEl = document.getElementById("dossier-drawer-sub");
    const bodyEl = document.getElementById("dossier-drawer-body");
    const footEl = document.getElementById("dossier-drawer-foot");
    if (!drawer || !bodyEl) return;

    const g = HoopsState.processedGames.find(x => x.gameId === id);
    const locked = (AppState.activeMode === "tip");
    if (kind === "hoops_live" && g) {
        const m7 = g.m7, m8 = g.m8, m11 = g.m11, m12 = g.m12, m13 = g.m13Details;
        if (titleEl) titleEl.textContent = `${g.matchup} — 13-Module Hardwood Dossier`;
        if (subEl) subEl.textContent = `NCAAB · ${m7.venueLabel} · HOME-TEAM ATS FRAME`;
        const _hoopsTopSp = (HoopsState.processedProps || []).find(p => p.gameId === g.gameId && p.marketType === "spread")
            || (HoopsState.processedProps || []).find(p => p.gameId === g.gameId);
        const _hoopsDossWhyHTML = _hoopsTopSp ? `<div style="margin-bottom:10px;">${renderWhyPickBoxHTML(_hoopsTopSp, "ncaab")}</div>` : "";
        const _hoopsDossLineupHTML = `<div style="margin-bottom:10px;">${renderForensicLineupReceiptCardHTML(g, true, { defaultOpen: true })}</div>`;
        bodyEl.innerHTML = `
            ${_hoopsDossWhyHTML}
            ${_hoopsDossLineupHTML}
            <div class="stat-trio">
                <div class="stat-box"><div class="stat-k">Home Fair (Tip)</div><div class="stat-v">${g.homeTeam} ${fmtSigned(g.m9Base.fairHomeSpread, 1)}</div></div>
                <div class="stat-box"><div class="stat-k">Home Fair (BD)</div><div class="stat-v" style="color:${locked ? "var(--gold)" : "var(--cyan)"};">${locked ? renderLockSpanHTML("LOCKED BD") : `${g.homeTeam} ${fmtSigned(g.m9Bd.fairHomeSpread, 1)}`}</div></div>
                <div class="stat-box"><div class="stat-k">Fair Total</div><div class="stat-v">${g.baseTelemetryTotal}</div></div>
            </div>
            <div class="dossier-tier-card">
                <div class="dossier-tier-head"><span>TIER 1 — CORE &amp; ARENA PHYSICS (WT 34)</span><span>M1 · M5 · M7</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M1 Vegas Closing</span><span class="dossier-mod-v">${g.homeTeam} ${fmtSigned(g.vegasHomeSpread, 1)} · O/U ${g.vegasTotalLine}</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M7 Synced Arena</span><span class="dossier-mod-v">${m7.venueLabel} (${m7.isNeutralSite ? "Neutral" : "Campus"})</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M7 Air &rho; &amp; Ball PSI</span><span class="dossier-mod-v">${m7.airDensityRho} kg/m³ · ${m7.ballPsiShiftPct}% PSI shift (${m7.venueElevFeet.toLocaleString()} ft)</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M7 Sightline 3PT Mod</span><span class="dossier-mod-v">${m7.sightlineType} (${fmtSigned(m7.sightlineEfgDeltaPct, 1)}% eFG / ${fmtSigned(m7.sightlineTotalPts, 1)} pts)</span></div>
            </div>
            <div class="dossier-tier-card">
                <div class="dossier-tier-head"><span>TIER 2 — STEALS, BLOCKS &amp; 2H FT CLOSER (WT 21)</span><span>M6 · M10 · M12</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M12 Live-Ball Steal %</span><span class="dossier-mod-v">${g.awayTeam} ${m12.awayStlPct}% vs ${g.homeTeam} ${m12.homeStlPct}% (${fmtSigned(m12.netStealsPts, 2)} pts)</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M12 Rim-Protection Block %</span><span class="dossier-mod-v">${g.awayTeam} ${m12.awayBlkPct}% vs ${g.homeTeam} ${m12.homeBlkPct}% (${fmtSigned(m12.netBlocksPts, 2)} pts)</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M12 2H Free-Throw Closer</span><span class="dossier-mod-v">${g.awayTeam} ${m12.awayFtPct}% vs ${g.homeTeam} ${m12.homeFtPct}% (${fmtSigned(m12.netFtCloserPts, 2)} pts)</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M12 Net Closer Edge (Home)</span><span class="dossier-mod-v" style="color:${locked ? "var(--gold)" : (m12.netM12Points >= 0 ? "var(--emerald)" : "var(--red)")};">${locked ? renderLockSpanHTML() : `${fmtSigned(m12.netM12Points, 2)} pts`}</span></div>
            </div>
            <div class="dossier-tier-card">
                <div class="dossier-tier-head"><span>TIER 3 — SIZING, ALTITUDE &amp; BENCH (WT 13)</span><span>M2 · M3 · M11</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M2 Quarter-Kelly Cap</span><span class="dossier-mod-v">4.0% Hard Single-Bet Ceiling</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M3 Foul-Cluster Cushion</span><span class="dossier-mod-v">${locked ? renderLockSpanHTML() : "Hardwood +4.5 Safe Cushion (No Football Wong)"}</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M11 10-Zone Net Elevation</span><span class="dossier-mod-v">${locked ? renderLockSpanHTML() : `Z${m11.zoneNumber} ${m11.direction} (Net ${m11.deltaFeet >= 0 ? "+" : ""}${m11.deltaFeet} ft · Ψ ${m11.psiElevPts} pts)`}</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M11 Bench Depth (Min %)</span><span class="dossier-mod-v">${locked ? renderLockSpanHTML() : `${g.awayTeam} ${m11.awayBenchPct}% vs ${g.homeTeam} ${m11.homeBenchPct}% (${fmtSigned(m11.benchFatigueHomePts, 2)} pts)`}</span></div>
            </div>
            <div class="dossier-tier-card">
                <div class="dossier-tier-head"><span>TIER 4, M9 HUB &amp; M13 GLASS (OREB/DREB)</span><span>M4 · M8 · M9 · M13</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M8 MTE / Travel Strain</span><span class="dossier-mod-v">${m8.awayTravelMiles} mi · CSI ${m8.circadianStrainIndex} · B2B ${m8.awayB2B || m8.homeB2B ? "YES" : "No"}</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M9 Pace &amp; HFA</span><span class="dossier-mod-v">${g.m9Base.projectedPossessions} poss · HFA ${g.m9Base.hfaApplied} pts</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M13 Offensive Rebound %</span><span class="dossier-mod-v">${g.awayTeam} ${m13.awayOrebPct}% vs ${g.homeTeam} ${m13.homeOrebPct}%</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M13 Defensive Rebound %</span><span class="dossier-mod-v">${g.awayTeam} ${m13.awayDrebPct}% vs ${g.homeTeam} ${m13.homeDrebPct}%</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M13 Glass + Havoc M_rise</span><span class="dossier-mod-v">${locked ? renderLockSpanHTML() : `${m13.mRiseMultiplier.toFixed(3)}x · Glass ${fmtSigned(m13.netGlassHomePts, 2)} pts (${m13.glassRatio}x)`}</span></div>
            </div>
        `;
        if (footEl) footEl.innerHTML = `<button type="button" class="primary-btn cyan" onclick="window.closeModuleDossier()">Close Hardwood Dossier</button>`;
        drawer.classList.add("open");
        if (bd) bd.classList.add("open");
        return;
    }

    // Men's CBB Ledger Pre-Tip Receipt Replay (1:1 parity with Football Ledger Dossier)
    const ledgerEntries = (HoopsState.rawPayload && HoopsState.rawPayload.historical_ledger && HoopsState.rawPayload.historical_ledger.entries) || {};
    const entry = ledgerEntries[id];
    if (!entry) return;

    const dtIso = entry.date_label || String(entry.commence_time || "").slice(0, 10);
    const espnM = getHoopsEspnMatch(entry.away_team, entry.home_team, entry.away_full_name, entry.home_full_name, dtIso);
    const scoreTxt = entry.final_score || (espnM && espnM.state === "post" ? `${entry.away_team} ${espnM.awayScore} - ${entry.home_team} ${espnM.homeScore}` : (espnM && espnM.state === "in" ? `LIVE: ${espnM.scoreStr}` : (entry.status || "LOCKED")));
    const snap = entry.pre_tip_snapshot || null;
    const sr = entry.spread_record;
    const tr = entry.total_record;
    const mr = entry.ml_record;

    if (titleEl) titleEl.textContent = `${entry.matchup || id} — Pre-Tip Hardwood Receipt`;
    if (subEl) subEl.textContent = `NCAAB · ${dtIso} · ${scoreTxt}${snap && snap.locked_at_utc ? ` · LOCKED ${snap.locked_at_utc}` : ""}`;

    const summaryHTML = `
        <div class="dossier-tier-card" style="border-color:var(--emerald-bd);">
            <div class="dossier-tier-head" style="color:var(--emerald);"><span>LOCKED CLOSING RECEIPT &amp; GRADE</span><span>${scoreTxt}</span></div>
            ${sr ? `<div class="dossier-mod-row"><span class="dossier-mod-k">Spread: ${sr.pick_label || ""}</span><span class="dossier-mod-v">Proj ${sr.tip_proj} (${sr.tip_ev_pct > 0 ? "+" : ""}${sr.tip_ev_pct}%) · ${sr.result_tip || "PENDING"}${sr.clv_pts !== null && sr.clv_pts !== undefined ? ` · ${sr.clv_pts > 0 ? "+" : ""}${Number(sr.clv_pts).toFixed(1)} CLV` : ""}</span></div>` : ""}
            ${sr && sr.safe_floor_label ? `<div class="dossier-mod-row"><span class="dossier-mod-k">Safe Cushion / Ceiling</span><span class="dossier-mod-v">${sr.safe_floor_label} (${sr.result_floor || "PENDING"}) · Ceil (${sr.result_ceiling || "PENDING"})</span></div>` : ""}
            ${tr ? `<div class="dossier-mod-row"><span class="dossier-mod-k">Total: ${tr.pick_label || ""}</span><span class="dossier-mod-v">Proj ${tr.tip_proj} (${tr.tip_ev_pct > 0 ? "+" : ""}${tr.tip_ev_pct}%) · ${tr.result_tip || "PENDING"}${tr.clv_pts !== null && tr.clv_pts !== undefined ? ` · ${tr.clv_pts > 0 ? "+" : ""}${Number(tr.clv_pts).toFixed(1)} CLV` : ""}</span></div>` : ""}
            ${mr ? `<div class="dossier-mod-row"><span class="dossier-mod-k">ML Winner: ${mr.pick_team} ML</span><span class="dossier-mod-v">${Number(mr.tip_win_pct || 50).toFixed(1)}% · ${mr.result_tip || "PENDING"}</span></div>` : ""}
            <div class="dossier-mod-row"><span class="dossier-mod-k">Provenance / Engine</span><span class="dossier-mod-v" style="color:${entry.lock_integrity === "POST_START_LOCK_FLAG" ? "var(--red)" : "var(--cyan)"};">${entry.lock_integrity || "VERIFIED"} · ${entry.engine_version || (snap && snap.engine_version) || "LEGACY"}</span></div>
        </div>
    `;

    let snapDetailHTML = "";
    if (snap && snap.team_telemetry && snap.team_telemetry.home && snap.team_telemetry.away) {
        const ht = snap.team_telemetry.home;
        const at = snap.team_telemetry.away;
        const vm = snap.v250_model || {};
        const _hSnapGLike = {
            league: "NCAAB",
            awayTeam: entry.away_team || "AWAY",
            homeTeam: entry.home_team || "HOME",
            awayTel: at,
            homeTel: ht,
            v250Model: vm
        };
        const _hSnapDvHTML = renderLedgerReceiptDaVinciHTML(entry, snap, "ncaab", id);
        const _hSnapLineupHTML = `<div style="margin-bottom:10px;">${renderForensicLineupReceiptCardHTML(_hSnapGLike, true, { defaultOpen: true, title: "FROZEN PRE-TIP STARTING 5 & ROTATION RECEIPT" })}</div>`;
        snapDetailHTML = _hSnapDvHTML + _hSnapLineupHTML + `
            <div class="dossier-tier-card">
                <div class="dossier-tier-head"><span>PRE-TIP ARENA &amp; MARKET SNAPSHOT</span><span>${snap.odds_source || "SYNCED"}</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">Arena &amp; Site</span><span class="dossier-mod-v">${snap.venue_name || entry.venue_name || "Campus"} (${snap.neutral_site ? "Neutral" : "Campus"}) · ${Math.round((snap.venue_elev_m || 0) * 3.28084).toLocaleString()} ft</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">Open → Lock Spread</span><span class="dossier-mod-v">${snap.open_home_sp !== null && snap.open_home_sp !== undefined ? fmtSigned(snap.open_home_sp, 1) : "--"} → ${fmtSigned(snap.vegas_home_sp || 0, 1)}</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">Open → Lock Total</span><span class="dossier-mod-v">${snap.open_tot !== null && snap.open_tot !== undefined ? snap.open_tot : "--"} → ${snap.vegas_tot || "--"}</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">Net Rating (Away / Home)</span><span class="dossier-mod-v">${entry.away_team} ${fmtSigned(at.net_rtg || 0, 1)} vs ${entry.home_team} ${fmtSigned(ht.net_rtg || 0, 1)}</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M12 Stl / Blk / FT%</span><span class="dossier-mod-v">${entry.away_team} ${at.stl_pct}/${at.blk_pct}/${at.ft_pct}% | ${entry.home_team} ${ht.stl_pct}/${ht.blk_pct}/${ht.ft_pct}%</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">M13 Glass (OReb / DReb)</span><span class="dossier-mod-v">${entry.away_team} ${at.oreb_pct}/${at.dreb_pct}% | ${entry.home_team} ${ht.oreb_pct}/${ht.dreb_pct}%</span></div>
                ${vm.conv_label ? `<div class="dossier-mod-row"><span class="dossier-mod-k">Block 3 Convergence</span><span class="dossier-mod-v" style="color:var(--gold);">${vm.conv_label}</span></div>` : ""}
            </div>
        `;
    } else if (snap) {
        snapDetailHTML = `
            <div class="dossier-tier-card">
                <div class="dossier-tier-head"><span>PRE-TIP SNAPSHOT METADATA</span><span>${snap.odds_source || "LOCKED"}</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">Arena &amp; Site</span><span class="dossier-mod-v">${snap.venue_name || entry.venue_name || "Campus"} (${snap.neutral_site ? "Neutral" : "Campus"})</span></div>
                <div class="dossier-mod-row"><span class="dossier-mod-k">Locked Home Spread / O/U</span><span class="dossier-mod-v">${entry.home_team} ${fmtSigned(snap.vegas_home_sp || 0, 1)} · O/U ${snap.vegas_tot || "--"}</span></div>
            </div>
        `;
    }

    bodyEl.innerHTML = summaryHTML + snapDetailHTML;
    if (footEl) footEl.innerHTML = `<div style="display:flex; gap:8px;"><button type="button" class="primary-btn gold" style="flex:2;" onclick="window.closeModuleDossier(); if(window.DixPixQuantLab) window.DixPixQuantLab.openGameIn('decision_inspector', '${id}', 'spread', 'LEDGER');">Forensic Decision Inspector</button><button type="button" class="chip" style="flex:1; justify-content:center;" onclick="window.closeModuleDossier()">Close</button></div>`;
    drawer.classList.add("open");
    if (bd) bd.classList.add("open");
}

// ==========================================
// HOOPS VIEW 4: ISOLATED MEN'S CBB HISTORICAL LEDGER (1:1 PARITY WITH FOOTBALL + LIVE BROWSER ESPN AUTO-GRADER)
// ==========================================
function _parseHoopsScoreStr(scoreStr) {
    if (typeof scoreStr !== "string" || !scoreStr) return null;
    const m = scoreStr.match(/\s(\d+)\s*-\s*[A-Za-z0-9()&.\-]+\s+(\d+)/);
    if (m) return { awayScore: Number(m[1]), homeScore: Number(m[2]) };
    return null;
}

function _hoopsEntryEstDate(ent) {
    const rawTime = ent && (ent.commence_time || ent.commenceTime);
    if (rawTime) {
        const ms = Date.parse(rawTime);
        if (!isNaN(ms)) {
            const est = new Date(ms - (5 * 60 * 60 * 1000));
            return est.toISOString().slice(0, 10);
        }
    }
    return (ent && ent.date_label) || "Today";
}

function renderHoopsHistoricalLedger() {
    const container = document.getElementById("ledger-container");
    if (!container) return;

    if (Date.now() - HoopsState.espnScoreCache.lastFetchMs >= 60000) {
        syncEspnHoopsLiveScores();
    }

    const ledgerObj = (HoopsState.rawPayload && HoopsState.rawPayload.historical_ledger) || {};
    const rawEntries = ledgerObj.entries || {};
    const entryKeys = Object.keys(rawEntries);
    const activeGames = HoopsState.processedGames || [];

    if (entryKeys.length === 0 && activeGames.length === 0) {
        container.innerHTML = `
            <div class="empty-state" style="padding:28px 18px;">
                <div style="font-weight:800; color:#d69658; margin-bottom:6px;">Men's CBB Living Ledger Initialized</div>
                <div>Graded Men's College Basketball receipts from <code>hoops_data.json</code> will automatically lock at tip-off and populate all Vaults here—completely isolated from your Football W14+ Ledger.</div>
            </div>
        `;
        return;
    }

    const showBd = (AppState.activeMode !== "tip");
    const eng = (typeof DixPixNcaabEngine !== "undefined") ? DixPixNcaabEngine : null;

    const renderGradeBadge = (res, missBy = 0) => {
        if (res === "HIT") return `<span class="badge b-smash">HIT</span>`;
        if (res === "BLUE_BALLS") return `<span class="badge b-blue">BB${missBy > 0 ? ` (-${missBy})` : ""}</span>`;
        if (res === "MISS") return `<span class="badge b-pass">MISS</span>`;
        if (res === "PUSH") return `<span class="badge b-muted">PUSH</span>`;
        return `<span class="badge b-cyan">PENDING</span>`;
    };

    const makeB = () => ({ hits: 0, misses: 0, blueBalls: 0, total: 0 });
    const tallyObj = (obj, r) => {
        if (r !== "HIT" && r !== "MISS" && r !== "BLUE_BALLS") return;
        obj.total += 1;
        if (r === "HIT") obj.hits += 1;
        else if (r === "BLUE_BALLS") obj.blueBalls += 1;
        else obj.misses += 1;
    };

    // Determine available EST slate dates across entries + active games
    const allDatesSet = new Set();
    entryKeys.forEach(k => { const d = _hoopsEntryEstDate(rawEntries[k]); if (d) allDatesSet.add(d); });
    activeGames.forEach(g => { const d = _hoopsEntryEstDate(g); if (d) allDatesSet.add(d); });
    const sortedDates = Array.from(allDatesSet).sort((a, b) => (a < b ? 1 : (a > b ? -1 : 0)));
    const latestDate = sortedDates[0] || new Date(Date.now() - 5 * 3600000).toISOString().slice(0, 10);

    const classifyHoopsEntryStage = (obj, dtEstStr = "") => {
        const snap = (obj && obj.pre_tip_snapshot) || {};
        const regRaw = String(
            (obj && (obj.postseason_regime || obj.postseasonRegime)) ||
            snap.postseason_regime ||
            (obj && obj.spread_record && obj.spread_record.postseason_regime) ||
            ""
        ).toUpperCase().trim();
        if (regRaw === "MARCH_MADNESS") return "MARCH_MADNESS";
        if (regRaw === "CONF_TOURNEY") return "CONF_TOURNEY";

        const hl = String(
            (obj && (obj.tournament_round || obj.tournamentRound || obj.headline || obj.notes || "")) + " " +
            (snap.tournament_round || snap.headline || "")
        ).toLowerCase();
        if (/\bnit\b|national invitation|\bcbi\b|crown|\bcit\b|basketball classic/.test(hl)) return "REGULAR";
        if (/ncaa.*championship|march madness|first four|opening round|sweet 16|sweet sixteen|elite 8|elite eight|final four|national championship|\br64\b|\br32\b/.test(hl)) return "MARCH_MADNESS";
        if (/conf.*tourney|conference tournament|championship.*tournament/.test(hl) && !/ncaa/.test(hl)) return "CONF_TOURNEY";

        const ds = String(dtEstStr || (obj && (obj.date_label || obj.slateDate || obj.commence_time || obj.commenceTime)) || "").slice(0, 10);
        if (ds.length >= 10 && ds[4] === "-" && ds[7] === "-") {
            const mo = parseInt(ds.slice(5, 7), 10) || 0;
            const dy = parseInt(ds.slice(8, 10), 10) || 0;
            const stNum = Number((obj && (obj.season_type || obj.seasonType)) || snap.season_type || 2);
            const isNeutral = Boolean((obj && (obj.neutral_site || obj.neutralSite)) || snap.neutral_site);
            if (((mo === 3 && dy >= 16) || (mo === 4 && dy <= 12)) && (stNum === 3 || isNeutral)) return "MARCH_MADNESS";
            if ((mo === 3 && dy >= 1 && dy <= 15) && (stNum === 3 || isNeutral)) return "CONF_TOURNEY";
        }
        return "REGULAR";
    };

    const selectedScope = HoopsState.ledgerDateFilter || "SEASON_OVERALL";
    const selectedStage = HoopsState.ledgerStageTab || "ALL";
    const matchesStage = (stageKey) => (selectedStage === "ALL" || stageKey === selectedStage);
    const HOOPS_TIGHT_ERA_START = "2026-12-20";
    const matchesScope = (dtLabel, stageKey = "REGULAR") => {
        if (!matchesStage(stageKey)) return false;
        if (selectedScope === "CURRENT_ENGINE") return String(dtLabel || "") >= HOOPS_TIGHT_ERA_START;
        if (selectedStage === "CONF_TOURNEY" || selectedStage === "MARCH_MADNESS") {
            if (selectedScope === "SEASON_OVERALL" || selectedScope === "ALL" || selectedScope === "LATEST") return true;
            return dtLabel === selectedScope;
        }
        if (selectedScope === "SEASON_OVERALL" || selectedScope === "ALL") return true;
        if (selectedScope === "LATEST") return dtLabel === latestDate;
        return dtLabel === selectedScope;
    };
    let cbbTipNetUnits = 0.0, cbbFloorNetUnits = 0.0;
    const hoopsStageCounts = { ALL: 0, REGULAR: 0, CONF_TOURNEY: 0, MARCH_MADNESS: 0 };
    const hoopsStageOverall = {
        spread: makeB(), safeCushion: makeB(),
        total: makeB(), safeTotal: makeB(),
        p1Elite: makeB(), ml: makeB(), mlUpsets: makeB(),
        clvSum: 0, clvN: 0
    };

    const buckets = {
        flagship_5pack: makeB(), menage_a_trois: makeB(),
        porkys_5pack: makeB(), porkys_core3: makeB(), porkys_flex2: makeB(),
        p1_elite: makeB(), tier_a: makeB(),
        overall_smash: makeB(), spread_smash: makeB(), total_smash: makeB(),
        all_tease: makeB(),
        champagne_room: { dodged: 0, total: 0 },
        safe_floors: makeB(), ceilings: makeB(),
        tip_all: makeB(), balls_deep_all: makeB(),
        ml_winners: makeB(), ml_upsets: makeB()
    };
    const seasonOverall = {
        spread: makeB(), safeCushion: makeB(),
        total: makeB(), safeTotal: makeB(),
        p1Elite: makeB(), ml: makeB(), mlUpsets: makeB(),
        clvSum: 0, clvN: 0
    };
    let scopedClvSum = 0, scopedClvN = 0;

    const fivePackByDate = {};
    const ensureFpDate = (dt) => {
        if (!fivePackByDate[dt]) fivePackByDate[dt] = { hits: 0, misses: 0, blueBalls: 0, total: 0, menage: makeB(), rows: [] };
        return fivePackByDate[dt];
    };
    const porkysByDate = {};
    const ensurePorkysDate = (dt) => {
        if (!porkysByDate[dt]) porkysByDate[dt] = { hits: 0, misses: 0, blueBalls: 0, total: 0, core3: makeB(), flex2: makeB(), rows: [] };
        return porkysByDate[dt];
    };

    const vaultRows = {
        flagship_5pack: [], porkys_5pack: [], p1_elite: [], overall_smash: [],
        all_tease: [], grenades_dodged: [], floors_ceilings: [], tip_vs_bd: [], ml_winners: []
    };

    const buildStandardRow = (archId, dtLabel, matchup, statusLabel, type, slot, pickLabel, tier, eliteTag, clvTag, vegasLine, baseOdds, tipColor, fmtTipProj, tipWinPct, tipEvPct, bdColor, fmtBdProj, bdWinPct, bdEvPct, safeFloorLabel, safeFloorWinPct, bdAltLabel, gradedTip, missByPts) => `
        <tr class="clickable-row" title="Click to replay Pre-Tip Hardwood Receipt" onclick="window.openModuleDossier('hoops_ledger', '${archId}', event)">
            <td><span style="color:#d69658; font-size:10px; font-weight:800;">${dtLabel}</span><br><strong>${matchup}</strong><br><span style="font-size:11px;">${statusLabel}</span></td>
            <td>${type}${slot ? `<br><span class="badge ${slot.includes("MÉNAGE") ? "b-gold" : "b-cyan"}" style="margin-top:3px;">${slot}</span>` : ""}</td>
            <td><strong>${pickLabel}</strong> ${renderTierBadgeHTML(tier)}${eliteTag}${clvTag}</td>
            <td>${vegasLine} (${baseOdds > 0 ? "+" : ""}${baseOdds})</td>
            <td style="color:${tipColor};">Proj <strong>${fmtTipProj}</strong> (${tipWinPct}% · ${tipEvPct > 0 ? "+" : ""}${tipEvPct}%)</td>
            <td>${showBd
                ? `<span style="color:${bdColor};">Proj <strong>${fmtBdProj}</strong> (${bdWinPct}% · ${bdEvPct > 0 ? "+" : ""}${bdEvPct}%)<br><small style="color:var(--cyan);">${safeFloorLabel} (${safeFloorWinPct}%)</small> · <small style="color:var(--gold);">${bdAltLabel}</small></span>`
                : renderLockSpanHTML("Balls Deep [LOCKED]")
            }</td>
            <td>${renderGradeBadge(gradedTip, missByPts)}</td>
        </tr>
    `;

    const buildFloorCeilingRow = (archId, dtLabel, matchup, statusLabel, type, pickLabel, vegasLine, safeFloorLabel, safeFloorWinPct, gradedFloor, floorMissBy, bdAltLabel, gradedCeiling, ceilingMissBy) => `
        <tr class="clickable-row" title="Click to replay Pre-Tip Hardwood Receipt" onclick="window.openModuleDossier('hoops_ledger', '${archId}', event)">
            <td><span style="color:#d69658; font-size:10px; font-weight:800;">${dtLabel}</span><br><strong>${matchup}</strong><br><span style="font-size:11px;">${statusLabel}</span></td>
            <td>${type}</td>
            <td><strong>${pickLabel}</strong><br><small style="color:var(--text-3);">Base: ${vegasLine}</small></td>
            <td style="color:var(--cyan); font-weight:700;">${safeFloorLabel}<br><small style="color:var(--text-2);">Win Prob: ${safeFloorWinPct}%</small></td>
            <td>${renderGradeBadge(gradedFloor, floorMissBy)}</td>
            <td style="color:var(--gold); font-weight:700;">${bdAltLabel}</td>
            <td>${renderGradeBadge(gradedCeiling, ceilingMissBy)}</td>
        </tr>
    `;

    const buildPorkysRow = (archId, dtLabel, matchup, statusLabel, slotLabel, isCore3, trapLabel, trapLine, trapProj, trapEvPct, fadeTeam, safeFloorLabel, safeFloorWinPct, fadeBaseLine, gradedFloor, floorMissBy, gradedStraight, straightMissBy) => `
        <tr class="clickable-row" title="Click to replay Pre-Tip Hardwood Receipt" onclick="window.openModuleDossier('hoops_ledger', '${archId}', event)">
            <td><span style="color:var(--red); font-size:10px; font-weight:800;">${dtLabel}</span><br><strong>${matchup}</strong><br><span style="font-size:11px;">${statusLabel}</span></td>
            <td><span class="badge b-pass">${slotLabel}</span><br><small style="color:var(--text-3);">${isCore3 ? "3-PICK CORE" : "3-PICK FLEX"}</small></td>
            <td><strong style="color:var(--red);">${trapLabel}</strong><br><small style="color:var(--text-3);">Line ${fmtSigned(trapLine, 1)} · Proj ${trapProj} (${trapEvPct}%)</small></td>
            <td style="color:var(--cyan); font-weight:700;">${showBd ? `${fadeTeam} ${safeFloorLabel}<br><small style="color:var(--text-2);">Base ${fmtSigned(fadeBaseLine, 1)} · ${safeFloorWinPct}%</small>` : renderLockSpanHTML("Floor [LOCKED]")}</td>
            <td>${showBd ? renderGradeBadge(gradedFloor, floorMissBy) : renderLockSpanHTML("LOCKED")}</td>
            <td>${renderGradeBadge(gradedStraight, straightMissBy)}</td>
        </tr>
    `;

    // Deduplicate entries by canonical pair + EST date (prioritizing FINAL > LOCKED > newer)
    const sortedKeys = [...entryKeys].sort((a, b) => {
        const ea = rawEntries[a] || {}, eb = rawEntries[b] || {};
        const rank = (e) => (e.status === "FINAL" ? 3 : (e.is_locked ? 2 : 1));
        const rDiff = rank(eb) - rank(ea);
        if (rDiff !== 0) return rDiff;
        const ta = Date.parse(ea.commence_time || "") || 0;
        const tb = Date.parse(eb.commence_time || "") || 0;
        return tb - ta;
    });

    const seenPairKeys = new Set();
    const upcomingRows = [];
    const nowMs = Date.now();

    sortedKeys.forEach(eid => {
        const e = rawEntries[eid];
        if (!e) return;
        const dtEst = _hoopsEntryEstDate(e);
        const dtUtc = e.date_label || String(e.commence_time || "").slice(0, 10);
        const ac = canonHoopsCode(e.away_team || "");
        const hc = canonHoopsCode(e.home_team || "");
        const pairSig = `${[canonHoopsName(e.away_full_name) || ac, canonHoopsName(e.home_full_name) || hc].sort().join("__")}_${dtEst}`;
        if (seenPairKeys.has(pairSig)) return;
        seenPairKeys.add(pairSig);

        const espnM = getHoopsEspnMatch(e.away_team, e.home_team, e.away_full_name, e.home_full_name, dtUtc || dtEst);
        const isFinal = (e.status === "FINAL") || Boolean(espnM && espnM.state === "post");
        const isLive = Boolean(!isFinal && espnM && espnM.state === "in");
        const commMs = e.commence_time ? Date.parse(e.commence_time) : NaN;
        const isStartedClock = (!isNaN(commMs) && nowMs >= commMs);
        const isLocked = Boolean(e.is_locked || isFinal || isLive || isStartedClock);

        const parsedScores = (espnM && espnM.state === "post" && !isNaN(espnM.homeScore) && !isNaN(espnM.awayScore))
            ? { awayScore: Number(espnM.awayScore), homeScore: Number(espnM.homeScore) }
            : _parseHoopsScoreStr(e.final_score);

        const displayMatchup = e.matchup || `${e.away_team} @ ${e.home_team}`;
        const scoreStr = e.final_score || (parsedScores ? `${e.away_team} ${parsedScores.awayScore} - ${e.home_team} ${parsedScores.homeScore}` : (espnM ? espnM.scoreStr : ""));
        const statusLabel = isFinal
            ? `<span style="color:var(--emerald); font-weight:700;">${scoreStr || "FINAL"}</span>`
            : (isLive
                ? `<span style="color:var(--red); font-weight:700;">${espnM.shortDetail || "LIVE"} (${espnM.scoreStr})</span>`
                : (isLocked
                    ? `<span style="color:var(--gold); font-weight:700;">LOCKED (${formatKickoffShort(e.commence_time)})</span>`
                    : `<span style="color:var(--text-3);">${formatKickoffShort(e.commence_time)}</span>`));

        const eStage = classifyHoopsEntryStage(e, dtEst);
        if (isFinal) {
            hoopsStageCounts.ALL += 1;
            if (hoopsStageCounts[eStage] !== undefined) hoopsStageCounts[eStage] += 1;
        }
        const inScope = matchesScope(dtEst, eStage);

        // 1. Non-Final entries -> Upcoming & In-Play Closing Lines table (visible immediately!)
        if (!isFinal) {
            if (!inScope) return;
            const sortOrderKey = isLive ? 0 : (isLocked ? 1 : 2);
            [{ type: "SPREAD", rec: e.spread_record }, { type: "TOTAL", rec: e.total_record }]
                .filter(x => x.rec)
                .forEach(({ type, rec }) => {
                    const isSp = (type === "SPREAD");
                    const vLine = Number(rec.vegas_line !== undefined ? rec.vegas_line : 0);
                    const tipProj = Number(rec.tip_proj !== undefined ? rec.tip_proj : vLine);
                    const tipWin = Number(rec.tip_win_pct !== undefined ? rec.tip_win_pct : 50).toFixed(1);
                    const tipEv = Number(rec.tip_ev_pct !== undefined ? rec.tip_ev_pct : 0);
                    const tier = rec.tier_badge || getTierFromEv(tipEv);
                    const isTierA = Boolean(rec.is_tier_a || rec.conv_tier === "TIER_A_X7");
                    const isP1 = Boolean(rec.is_p1_elite || isTierA || rec.conv_tier === "TIER_B_X10");
                    const eliteTag = isTierA ? ` <span class="badge b-gold">TIER A</span>` : (isP1 ? ` <span class="badge b-purple">P1 ELITE</span>` : "");
                    const bdProj = Number(rec.bd_proj !== undefined ? rec.bd_proj : tipProj);
                    const bdWin = Number(rec.bd_win_pct !== undefined ? rec.bd_win_pct : tipWin).toFixed(1);
                    const bdEv = Number(rec.bd_ev_pct !== undefined ? rec.bd_ev_pct : tipEv);
                    const sfLabel = rec.safe_floor_label || (isSp ? `Alt ${fmtSigned(vLine + 4.5, 1)} (-185)` : `Alt ${rec.direction || "O"} ${vLine} (-175)`);
                    const sfWin = Number(rec.safe_floor_win_pct || 76.0).toFixed(1);
                    const ceilLbl = rec.bd_alt_label || (isSp ? `Alt ${fmtSigned(Math.floor(vLine - 3.5) + 0.5, 1)} (+145)` : `Alt ${rec.direction || "O"} ${vLine} (+155)`);
                    const isHomeSpRow = isSp && ((rec.is_home !== undefined) ? Boolean(rec.is_home) : (canonHoopsCode(rec.pick_team || "") === canonHoopsCode(e.home_team || "")));
                    const isUnderRow = !isSp && (String(rec.direction || (tipProj < vLine ? "U" : "O")).toUpperCase() === "U");
                    const rowStatusLabel = isLive
                        ? renderLiveScorePillHTML(espnM, { marketType: isSp ? "spread" : "total", isHomePick: isHomeSpRow, vegasLine: vLine, projLine: tipProj, isUnder: isUnderRow, sport: "ncaab" }, true)
                        : statusLabel;
                    const rowHTML = buildStandardRow(
                        eid, dtEst, displayMatchup, rowStatusLabel, type, rec.flagship_slot || "",
                        rec.pick_label || displayMatchup, tier, eliteTag, "",
                        isSp ? fmtSigned(vLine, 1) : vLine, Number(rec.odds || -110),
                        getTierColor(tier), isSp ? fmtSigned(tipProj, 1) : tipProj.toFixed(1), tipWin, tipEv.toFixed(1),
                        getTierColor(getTierFromEv(bdEv)), isSp ? fmtSigned(bdProj, 1) : bdProj.toFixed(1), bdWin, bdEv.toFixed(1),
                        sfLabel, sfWin, ceilLbl, "PENDING", 0
                    );
                    upcomingRows.push({ sortOrderKey, commMs: isNaN(commMs) ? 9e15 : commMs, rowHTML });
                });
            return;
        }

        // 2. FINAL entries (either stamped FINAL in JSON OR graded LIVE via ESPN MBB!)
        const sr = e.spread_record;
        const tr = e.total_record;
        const mr = e.ml_record;

        // Grenades Dodged Audit
        if (inScope && sr) {
            const isH = (sr.is_home !== undefined) ? Boolean(sr.is_home) : (sr.pick_team === e.home_team);
            const fadeWp = Number(sr.tip_win_pct !== undefined ? sr.tip_win_pct : 50) / 100.0;
            const oppWp = Math.max(0.01, Math.min(0.99, 1.0 - fadeWp));
            const derivedTrapEv = Number((((oppWp * (100.0 / 110.0)) - (1.0 - oppWp)) * 100.0).toFixed(2));
            const trapEvNum = (e.trap_tip_ev_pct !== null && e.trap_tip_ev_pct !== undefined) ? Number(e.trap_tip_ev_pct) : derivedTrapEv;

            if (e.trap_avoided || trapEvNum <= PASS_EV_CUTOFF) {
                const trapLine = -Number(sr.vegas_line || 0);
                const trapTeam = isH ? e.away_team : e.home_team;
                const trapLbl = e.trap_pick_label || `${trapTeam} ${fmtSigned(trapLine, 1)}`;
                let dodged = Boolean(e.trap_avoided);
                let evaluated = dodged;
                if (!dodged && parsedScores) {
                    const trapRes = gradeSpreadPick(!isH, trapLine, parsedScores.homeScore, parsedScores.awayScore).outcome;
                    evaluated = true;
                    dodged = (trapRes !== "HIT");
                } else if (!dodged && sr.result_tip && ["HIT", "MISS", "BLUE_BALLS", "PUSH"].includes(sr.result_tip)) {
                    evaluated = true;
                    dodged = (sr.result_tip === "HIT" || sr.result_tip === "PUSH");
                }
                if (evaluated) {
                    buckets.champagne_room.total += 1;
                    if (dodged) {
                        buckets.champagne_room.dodged += 1;
                        vaultRows.grenades_dodged.push(`
                            <tr class="clickable-row" onclick="window.openModuleDossier('hoops_ledger', '${eid}', event)">
                                <td><span style="color:#d69658; font-size:10px; font-weight:800;">${dtEst}</span><br><strong>${displayMatchup}</strong><br>${statusLabel}</td>
                                <td><span class="badge b-pass">PASS TRAP</span></td>
                                <td style="color:var(--red);"><strong>${trapLbl}</strong></td>
                                <td>${fmtSigned(trapLine, 1)} (-110)</td>
                                <td style="color:var(--red);">${trapEvNum.toFixed(1)}% EV</td>
                                <td style="color:var(--emerald);">${sr.pick_label || sr.pick_team}</td>
                                <td><span class="badge b-smash">DODGED</span></td>
                            </tr>
                        `);
                    }
                }
            }
        }

        // Porky's 5-Pack Audit (explicit porkys_record OR derived from trap_pick_label)
        const pr = e.porkys_record || (e.trap_pick_label && sr ? {
            porkys_slot: "DAY-SHIFT TRAP",
            is_core_three: true,
            trap_label: e.trap_pick_label,
            trap_line: e.trap_vegas_line !== null && e.trap_vegas_line !== undefined ? e.trap_vegas_line : -Number(sr.vegas_line || 0),
            trap_proj: Number((-Number(sr.tip_proj || 0)).toFixed(1)),
            trap_ev_pct: e.trap_tip_ev_pct || -20.0,
            fade_team: sr.pick_team,
            fade_is_home: sr.is_home,
            fade_line: sr.vegas_line,
            safe_floor_hook: sr.safe_floor_line !== undefined ? sr.safe_floor_line : (Number(sr.vegas_line || 0) + 4.5),
            safe_floor_label: sr.safe_floor_label || `Alt ${fmtSigned(Number(sr.vegas_line || 0) + 4.5, 1)} (-185)`,
            safe_floor_win_pct: sr.safe_floor_win_pct || 78.0,
            result_floor: "PENDING",
            result_straight: "PENDING"
        } : null);

        if (inScope && pr && sr) {
            const isHFade = (pr.fade_is_home !== undefined) ? Boolean(pr.fade_is_home) : ((sr.is_home !== undefined) ? Boolean(sr.is_home) : pr.fade_team === e.home_team);
            const fLine = Number(pr.fade_line !== undefined ? pr.fade_line : sr.vegas_line);
            const fHook = Number(pr.safe_floor_hook !== undefined ? pr.safe_floor_hook : (sr.safe_floor_line !== undefined ? sr.safe_floor_line : (fLine + 4.5)));
            let pFloorRes = pr.result_floor || "PENDING", pFloorMiss = Number(pr.floor_miss_by || 0);
            let pStrRes = pr.result_straight || "PENDING", pStrMiss = Number(pr.straight_miss_by || 0);
            if (parsedScores && (pFloorRes === "PENDING" || pStrRes === "PENDING")) {
                const fl = gradeSpreadPick(isHFade, fHook, parsedScores.homeScore, parsedScores.awayScore);
                const st = gradeSpreadPick(isHFade, fLine, parsedScores.homeScore, parsedScores.awayScore);
                if (pFloorRes === "PENDING") { pFloorRes = fl.outcome; pFloorMiss = fl.missBy; }
                if (pStrRes === "PENDING") { pStrRes = st.outcome; pStrMiss = st.missBy; }
            }
            const isCore3 = (pr.is_core_three !== undefined) ? Boolean(pr.is_core_three) : String(pr.porkys_slot || "").toUpperCase().includes("DAY-SHIFT");
            const pRow = buildPorkysRow(
                eid, dtEst, displayMatchup, statusLabel, pr.porkys_slot || "DAY-SHIFT TRAP", isCore3,
                pr.trap_label, pr.trap_line, pr.trap_proj !== undefined ? pr.trap_proj : "--",
                Number(pr.trap_ev_pct || -20).toFixed(1), pr.fade_team || sr.pick_team,
                pr.safe_floor_label || `Alt ${fmtSigned(fHook, 1)} (-185)`, Number(pr.safe_floor_win_pct || 78).toFixed(1),
                fLine, pFloorRes, pFloorMiss, pStrRes, pStrMiss
            );
            const pDt = ensurePorkysDate(dtEst);
            if (["HIT", "MISS", "BLUE_BALLS"].includes(pFloorRes)) {
                tallyObj(buckets.porkys_5pack, pFloorRes);
                tallyObj(isCore3 ? buckets.porkys_core3 : buckets.porkys_flex2, pFloorRes);
                tallyObj(pDt, pFloorRes);
                tallyObj(isCore3 ? pDt.core3 : pDt.flex2, pFloorRes);
            }
            pDt.rows.push(pRow);
            vaultRows.porkys_5pack.push({ dtLabel: dtEst, rowHTML: pRow });
        }

        // Straight-Up ML Winners & Raw Dogs Audit
        if (mr) {
            let mlRes = mr.result_tip || "PENDING";
            if (parsedScores && (mlRes === "PENDING" || !mlRes)) {
                if (parsedScores.homeScore === parsedScores.awayScore) mlRes = "PUSH";
                else {
                    const actualWin = (parsedScores.homeScore > parsedScores.awayScore) ? e.home_team : e.away_team;
                    mlRes = (canonHoopsCode(mr.pick_team) === canonHoopsCode(actualWin)) ? "HIT" : "MISS";
                }
            }
            if (mlRes === "HIT" || mlRes === "MISS") {
                const isRawDog = Boolean(mr.is_underdog || mr.is_upset_pick || (mr.ml_odds !== null && mr.ml_odds !== undefined && Number(mr.ml_odds) > 0));
                tallyObj(seasonOverall.ml, mlRes);
                if (isRawDog) tallyObj(seasonOverall.mlUpsets, mlRes);
                if (matchesStage(eStage)) {
                    tallyObj(hoopsStageOverall.ml, mlRes);
                    if (isRawDog) tallyObj(hoopsStageOverall.mlUpsets, mlRes);
                }
                if (inScope) {
                    tallyObj(buckets.ml_winners, mlRes);
                    if (isRawDog) tallyObj(buckets.ml_upsets, mlRes);
                    const oddsTxt = (mr.ml_odds !== null && mr.ml_odds !== undefined) ? `${Number(mr.ml_odds) > 0 ? "+" : ""}${mr.ml_odds}` : (isRawDog ? "Vegas Dog" : "Vegas Fav");
                    const spotPill = isRawDog
                        ? (showBd ? `<span class="badge b-gold">RAW DOG</span>` : renderLockSpanHTML("Raw Dog [LOCKED]"))
                        : `<span class="badge b-muted">FAV</span>`;
                    vaultRows.ml_winners.push(`
                        <tr class="clickable-row" onclick="window.openModuleDossier('hoops_ledger', '${eid}', event)">
                            <td><span style="color:#d69658; font-size:10px; font-weight:800;">${dtEst}</span><br><strong>${displayMatchup}</strong><br>${statusLabel}</td>
                            <td>${spotPill}</td>
                            <td><strong>${mr.pick_team} ML</strong></td>
                            <td>${oddsTxt}</td>
                            <td>Win ${Number(mr.tip_win_pct || 50).toFixed(1)}%</td>
                            <td>${mlRes === "HIT" ? `<span class="badge b-smash">WIN</span>` : `<span class="badge b-pass">LOSS</span>`}</td>
                        </tr>
                    `);
                }
            }
        }

        // Spread + Total Records
        [{ type: "SPREAD", rec: sr }, { type: "TOTAL", rec: tr }]
            .filter(x => x.rec)
            .forEach(({ type, rec }) => {
                const isSp = (type === "SPREAD");
                const vLine = Number(rec.vegas_line !== undefined ? rec.vegas_line : 0);
                const baseOdds = Number(rec.odds || -110);
                const tipProj = Number(rec.tip_proj !== undefined ? rec.tip_proj : vLine);
                const tipWinPct = Number(rec.tip_win_pct !== undefined ? rec.tip_win_pct : 50);
                const tipEvPct = Number(rec.tip_ev_pct !== undefined ? rec.tip_ev_pct : 0);
                const tier = rec.tier_badge || getTierFromEv(tipEvPct);
                const isTease = (tier === "TOO_CLOSE");
                const isExcluded = (tier === "TOO_CLOSE" || tier === "DIVERGENCE");
                const isTierA = Boolean(rec.is_tier_a || rec.conv_tier === "TIER_A_X7");
                const isP1 = Boolean(rec.is_p1_elite || isTierA || rec.conv_tier === "TIER_B_X10");
                const eliteTag = isTierA ? ` <span class="badge b-gold">TIER A</span>` : (isP1 ? ` <span class="badge b-purple">P1 ELITE</span>` : "");

                const dirChar = !isSp ? (rec.direction || (tipProj < vLine ? "U" : "O")) : "";
                const isHomeSp = isSp && ((rec.is_home !== undefined) ? Boolean(rec.is_home) : (canonHoopsCode(rec.pick_team) === hc));

                const bdProj = Number(rec.bd_proj !== undefined ? rec.bd_proj : tipProj);
                const bdWinPct = Number(rec.bd_win_pct !== undefined ? rec.bd_win_pct : tipWinPct);
                const bdEvPct = Number(rec.bd_ev_pct !== undefined ? rec.bd_ev_pct : tipEvPct);

                const floorHook = (rec.safe_floor_line !== undefined && rec.safe_floor_line !== null)
                    ? Number(rec.safe_floor_line)
                    : (isSp ? (Math.floor(vLine + 4.5) + 0.5) : (dirChar === "U" ? Math.floor(vLine + 5.0) + 0.5 : Math.floor(vLine - 5.0) + 0.5));
                const ceilHook = (rec.ceiling_line !== undefined && rec.ceiling_line !== null)
                    ? Number(rec.ceiling_line)
                    : (isSp ? (Math.floor(vLine - 3.5) + 0.5) : (dirChar === "U" ? Math.floor(vLine - 4.0) + 0.5 : Math.floor(vLine + 4.0) + 0.5));
                const safeFloorLabel = rec.safe_floor_label || (isSp ? `Alt ${fmtSigned(floorHook, 1)} (-185)` : `Alt ${dirChar} ${floorHook.toFixed(1)} (-175)`);
                const safeFloorWinPct = Number(rec.safe_floor_win_pct || 76.0).toFixed(1);
                const bdAltLabel = rec.bd_alt_label || (isSp ? `Alt ${fmtSigned(ceilHook, 1)} (+145)` : `Alt ${dirChar} ${ceilHook.toFixed(1)} (+155)`);

                let gradedTip = rec.result_tip || "PENDING";
                let gradedBd = rec.result_bd || gradedTip;
                let missByPts = Number(rec.miss_by_pts || 0);
                let gradedFloor = rec.result_floor || "PENDING";
                let floorMissBy = Number(rec.floor_miss_by || 0);
                let gradedCeil = rec.result_ceiling || "PENDING";
                let ceilMissBy = Number(rec.ceiling_miss_by || 0);

                // Live browser-side grading against ESPN MBB final score if scraper hasn't stamped it yet!
                if (parsedScores) {
                    const liveTip = isSp
                        ? gradeSpreadPick(isHomeSp, vLine, parsedScores.homeScore, parsedScores.awayScore)
                        : gradeTotalByDirection(dirChar, vLine, parsedScores.homeScore, parsedScores.awayScore);
                    const liveFl = isSp
                        ? gradeSpreadPick(isHomeSp, floorHook, parsedScores.homeScore, parsedScores.awayScore)
                        : gradeTotalByDirection(dirChar, floorHook, parsedScores.homeScore, parsedScores.awayScore);
                    const liveCe = isSp
                        ? gradeSpreadPick(isHomeSp, ceilHook, parsedScores.homeScore, parsedScores.awayScore)
                        : gradeTotalByDirection(dirChar, ceilHook, parsedScores.homeScore, parsedScores.awayScore);
                    if (gradedTip === "PENDING" || !gradedTip) { gradedTip = liveTip.outcome; missByPts = liveTip.missBy; }
                    if (gradedBd === "PENDING" || !gradedBd) gradedBd = liveTip.outcome;
                    if (gradedFloor === "PENDING" || !gradedFloor) { gradedFloor = liveFl.outcome; floorMissBy = liveFl.missBy; }
                    if (gradedCeil === "PENDING" || !gradedCeil) { gradedCeil = liveCe.outcome; ceilMissBy = liveCe.missBy; }
                }

                if (!["HIT", "MISS", "BLUE_BALLS", "PUSH"].includes(gradedTip)) return;

                let clvVal = (rec.clv_pts !== undefined && rec.clv_pts !== null && !isNaN(Number(rec.clv_pts))) ? Number(rec.clv_pts) : null;
                if (clvVal === null || Math.abs(clvVal) < 0.001) {
                    const refLn = (rec.posted_line !== undefined && rec.posted_line !== null) ? Number(rec.posted_line) : ((rec.open_line !== undefined && rec.open_line !== null) ? Number(rec.open_line) : null);
                    const clsLn = (rec.closing_line !== undefined && rec.closing_line !== null) ? Number(rec.closing_line) : (rec.vegas_line !== undefined && rec.vegas_line !== null ? Number(rec.vegas_line) : null);
                    if (refLn !== null && clsLn !== null && !isNaN(refLn) && !isNaN(clsLn) && Math.abs(refLn - clsLn) >= 0.05) {
                        clvVal = isSp
                            ? Number((refLn - clsLn).toFixed(1))
                            : Number((dirChar === "U" ? (refLn - clsLn) : (clsLn - refLn)).toFixed(1));
                    }
                }
                const clvTag = (clvVal !== null)
                    ? `<br><small style="color:${clvVal > 0 ? "var(--emerald)" : (clvVal < 0 ? "var(--red)" : "var(--text-3)")}; font-weight:700;">${clvVal > 0 ? "+" : ""}${clvVal.toFixed(1)} CLV${rec.closing_line !== null && rec.closing_line !== undefined ? ` (Close ${isSp ? fmtSigned(rec.closing_line, 1) : rec.closing_line})` : ""}</small>`
                    : "";

                // Always update Season Overall & Stage Overall rolling strips (Teases & Blind-Spot Divergences omitted)
                if (!isExcluded) {
                    if (isSp) {
                        if (gradedTip !== "PUSH") tallyObj(seasonOverall.spread, gradedTip);
                        if (gradedFloor && gradedFloor !== "PUSH") tallyObj(seasonOverall.safeCushion, gradedFloor);
                    } else {
                        if (gradedTip !== "PUSH") tallyObj(seasonOverall.total, gradedTip);
                        if (gradedFloor && gradedFloor !== "PUSH") tallyObj(seasonOverall.safeTotal, gradedFloor);
                    }
                    if (isP1 && gradedTip !== "PUSH") tallyObj(seasonOverall.p1Elite, gradedTip);
                    if (clvVal !== null) { seasonOverall.clvSum += clvVal; seasonOverall.clvN += 1; }
                    if (matchesStage(eStage)) {
                        if (isSp) {
                            if (gradedTip !== "PUSH") tallyObj(hoopsStageOverall.spread, gradedTip);
                            if (gradedFloor && gradedFloor !== "PUSH") tallyObj(hoopsStageOverall.safeCushion, gradedFloor);
                        } else {
                            if (gradedTip !== "PUSH") tallyObj(hoopsStageOverall.total, gradedTip);
                            if (gradedFloor && gradedFloor !== "PUSH") tallyObj(hoopsStageOverall.safeTotal, gradedFloor);
                        }
                        if (isP1 && gradedTip !== "PUSH") tallyObj(hoopsStageOverall.p1Elite, gradedTip);
                        if (clvVal !== null) { hoopsStageOverall.clvSum += clvVal; hoopsStageOverall.clvN += 1; }
                    }
                }

                if (!inScope) return;
                if (clvVal !== null && !isExcluded) { scopedClvSum += clvVal; scopedClvN += 1; }

                const rowHTML = buildStandardRow(
                    eid, dtEst, displayMatchup, statusLabel, type, rec.flagship_slot || "",
                    rec.pick_label || displayMatchup, tier, eliteTag, clvTag,
                    isSp ? fmtSigned(vLine, 1) : vLine, baseOdds,
                    getTierColor(tier), isSp ? fmtSigned(tipProj, 1) : tipProj.toFixed(1), tipWinPct.toFixed(1), tipEvPct.toFixed(1),
                    getTierColor(getTierFromEv(bdEvPct)), isSp ? fmtSigned(bdProj, 1) : bdProj.toFixed(1), bdWinPct.toFixed(1), bdEvPct.toFixed(1),
                    safeFloorLabel, safeFloorWinPct, bdAltLabel, gradedTip, missByPts
                );

                if (!isExcluded) {
                    if (gradedTip !== "PUSH") {
                        tallyObj(buckets.tip_all, gradedTip);
                        tallyObj(buckets.balls_deep_all, gradedBd);
                        const cbbTipOddsUse = (Math.abs(baseOdds) >= 100 && Math.abs(baseOdds) < 220) ? baseOdds : -110;
                        cbbTipNetUnits += calcFlatUnitProfit(gradedTip, cbbTipOddsUse);
                        if (gradedFloor && gradedFloor !== "PUSH") {
                            tallyObj(buckets.safe_floors, gradedFloor);
                            const cbbFloorOddsUse = parseAltOddsFromLabel(safeFloorLabel, isSp ? -185 : -175);
                            cbbFloorNetUnits += calcFlatUnitProfit(gradedFloor, cbbFloorOddsUse);
                        }
                        if (gradedCeil && gradedCeil !== "PUSH") tallyObj(buckets.ceilings, gradedCeil);
                    }
                    vaultRows.tip_vs_bd.push(rowHTML);
                    vaultRows.floors_ceilings.push(buildFloorCeilingRow(
                        eid, dtEst, displayMatchup, statusLabel, type, rec.pick_label || displayMatchup,
                        isSp ? fmtSigned(vLine, 1) : vLine, safeFloorLabel, safeFloorWinPct,
                        gradedFloor, floorMissBy, bdAltLabel, gradedCeil, ceilMissBy
                    ));
                }
                if (isP1) {
                    if (gradedTip !== "PUSH") {
                        tallyObj(buckets.p1_elite, gradedTip);
                        if (isTierA) tallyObj(buckets.tier_a, gradedTip);
                    }
                    vaultRows.p1_elite.push(rowHTML);
                }
                if (rec.flagship_slot) {
                    if (gradedTip !== "PUSH") {
                        tallyObj(buckets.flagship_5pack, gradedTip);
                        if (rec.flagship_slot.includes("MÉNAGE")) tallyObj(buckets.menage_a_trois, gradedTip);
                    }
                    const dtObj = ensureFpDate(dtEst);
                    if (gradedTip !== "PUSH") {
                        tallyObj(dtObj, gradedTip);
                        if (rec.flagship_slot.includes("MÉNAGE")) tallyObj(dtObj.menage, gradedTip);
                    }
                    dtObj.rows.push(rowHTML);
                    vaultRows.flagship_5pack.push({ dtLabel: dtEst, rowHTML });
                }
                if (tier === "SMASH") {
                    if (gradedTip !== "PUSH") {
                        tallyObj(buckets.overall_smash, gradedTip);
                        tallyObj(isSp ? buckets.spread_smash : buckets.total_smash, gradedTip);
                    }
                    vaultRows.overall_smash.push(rowHTML);
                } else if (tier === "TOO_CLOSE") {
                    if (gradedTip !== "PUSH") tallyObj(buckets.all_tease, gradedTip);
                    vaultRows.all_tease.push(rowHTML);
                }
            });
    });

    // 3. Also include any active processedGames not yet present in rawEntries
    activeGames.forEach(g => {
        const dtEst = _hoopsEntryEstDate(g);
        const gStage = classifyHoopsEntryStage(g, dtEst);
        if (!matchesScope(dtEst, gStage)) return;
        const pairSig = `${[canonHoopsName(g.awayFullName) || canonHoopsCode(g.awayTeam), canonHoopsName(g.homeFullName) || canonHoopsCode(g.homeTeam)].sort().join("__")}_${dtEst}`;
        if (seenPairKeys.has(pairSig)) return;
        seenPairKeys.add(pairSig);

        const espnM = getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName, g.slateDate);
        const isLive = Boolean(espnM && espnM.state === "in");
        const statusLabel = isLive
            ? `<span style="color:var(--red); font-weight:700;">${espnM.shortDetail || "LIVE"} (${espnM.scoreStr})</span>`
            : `<span style="color:var(--text-3);">${g.tipoffShort}</span>`;
        const gSp = HoopsState.processedProps.filter(p => p.gameId === g.gameId && p.marketType === "spread").sort(compareModelSideFirst)[0];
        const gTot = HoopsState.processedProps.filter(p => p.gameId === g.gameId && p.marketType === "total")[0];
        const commMs = g.commenceTime ? Date.parse(g.commenceTime) : 9e15;

        [gSp, gTot].filter(Boolean).forEach(p => {
            const isSp = (p.marketType === "spread");
            const tier = p.divergenceQuarantined ? "DIVERGENCE" : (p.tipBadge || getTierFromEv(p.tipEvPct));
            const eliteTag = p.isTierA ? ` <span class="badge b-gold">TIER A</span>` : (p.isP1Elite ? ` <span class="badge b-purple">P1 ELITE</span>` : "");
            const rowStatusLabel = isLive ? renderLiveScorePillHTML(espnM, pickToLiveOpts(p, "ncaab"), true) : statusLabel;
            const rowHTML = buildStandardRow(
                g.gameId, dtEst, g.matchup, rowStatusLabel, isSp ? "SPREAD" : "TOTAL", p.flagshipSlot || "",
                p.shortTitle, tier, eliteTag, "",
                isSp ? fmtSigned(p.baseLine, 1) : p.baseLine, p.baseOdds,
                getTierColor(tier), isSp ? fmtSigned(p.tipProjectedMean, 1) : Number(p.tipProjectedMean).toFixed(1), p.tipModelPct.toFixed(1), p.tipEvPct.toFixed(1),
                getTierColor(getTierFromEv(p.bdEvPct)), isSp ? fmtSigned(p.bdProjectedMean, 1) : Number(p.bdProjectedMean).toFixed(1), p.bdModelPct.toFixed(1), p.bdEvPct.toFixed(1),
                p.safeFloorLabel, p.safeFloorWinPct, p.bdAltLabel, "PENDING", 0
            );
            upcomingRows.push({ sortOrderKey: isLive ? 0 : 2, commMs: isNaN(commMs) ? 9e15 : commMs, rowHTML });
        });
    });

    upcomingRows.sort((a, b) => (a.sortOrderKey - b.sortOrderKey) || (a.commMs - b.commMs));

    const fmtBucketObj = (x) => {
        if (!x || !x.total) return "0W - 0L - 0BB (0.0%)";
        return `${x.hits}W - ${x.misses}L - <span style="color:var(--blue);">${x.blueBalls}BB</span> (${((x.hits / x.total) * 100).toFixed(1)}%)`;
    };
    const fmtBucket = (k) => fmtBucketObj(buckets[k]);
    const fmtPctShort = (x) => (x && x.total) ? `${x.hits}/${x.total} (${((x.hits / x.total) * 100).toFixed(1)}%)` : "0/0 (0.0%)";

    const fpDates = Object.keys(fivePackByDate).sort((a, b) => (a < b ? 1 : -1));
    if (HoopsState.selectedFivePackDate !== "ALL" && !fivePackByDate[HoopsState.selectedFivePackDate]) HoopsState.selectedFivePackDate = "ALL";
    const activeFpB = HoopsState.selectedFivePackDate === "ALL" ? buckets.flagship_5pack : fivePackByDate[HoopsState.selectedFivePackDate];
    const activeMenageB = HoopsState.selectedFivePackDate === "ALL" ? buckets.menage_a_trois : fivePackByDate[HoopsState.selectedFivePackDate].menage;

    const porkyDates = Object.keys(porkysByDate).sort((a, b) => (a < b ? 1 : -1));
    if (HoopsState.selectedPorkysDate !== "ALL" && !porkysByDate[HoopsState.selectedPorkysDate]) HoopsState.selectedPorkysDate = "ALL";
    const activePorkysCore = HoopsState.selectedPorkysDate === "ALL" ? buckets.porkys_core3 : porkysByDate[HoopsState.selectedPorkysDate].core3;
    const activePorkysFlex = HoopsState.selectedPorkysDate === "ALL" ? buckets.porkys_flex2 : porkysByDate[HoopsState.selectedPorkysDate].flex2;

    const fpDateSelect = `
        <select class="search-select" style="padding:2px 6px; font-size:10.5px;" onchange="window.setHoopsFivePackVaultDate(this.value, event)" onclick="event.stopPropagation()">
            <option value="ALL" ${HoopsState.selectedFivePackDate === "ALL" ? "selected" : ""}>All (${buckets.flagship_5pack.hits}/${buckets.flagship_5pack.total})</option>
            ${fpDates.map(d => `<option value="${d}" ${HoopsState.selectedFivePackDate === d ? "selected" : ""}>${d} (${fivePackByDate[d].hits}/${fivePackByDate[d].total})</option>`).join("")}
        </select>
    `;
    const porkyDateSelect = `
        <select class="search-select" style="padding:2px 6px; font-size:10.5px;" onchange="window.setHoopsPorkysVaultDate(this.value, event)" onclick="event.stopPropagation()">
            <option value="ALL" ${HoopsState.selectedPorkysDate === "ALL" ? "selected" : ""}>All (${buckets.porkys_5pack.hits}/${buckets.porkys_5pack.total})</option>
            ${porkyDates.map(d => `<option value="${d}" ${HoopsState.selectedPorkysDate === d ? "selected" : ""}>${d} (${porkysByDate[d].hits}/${porkysByDate[d].total})</option>`).join("")}
        </select>
    `;

    const isPorkysCard = (HoopsState.ledgerFivePackView === "porkys");
    const teasePct = buckets.all_tease.total > 0 ? ((buckets.all_tease.hits / buckets.all_tease.total) * 100) : 0;
    const tipPct = buckets.tip_all.total > 0 ? ((buckets.tip_all.hits / buckets.tip_all.total) * 100) : 0;
    const floorPct = buckets.safe_floors.total > 0 ? ((buckets.safe_floors.hits / buckets.safe_floors.total) * 100) : 0;
    const execLift = Number((floorPct - tipPct).toFixed(1));
    const cbbTipRoiPct = buckets.tip_all.total > 0 ? Number(((cbbTipNetUnits / buckets.tip_all.total) * 100).toFixed(1)) : 0.0;
    const cbbFloorRoiPct = buckets.safe_floors.total > 0 ? Number(((cbbFloorNetUnits / buckets.safe_floors.total) * 100).toFixed(1)) : 0.0;
    const cbbRoiLift = Number((cbbFloorRoiPct - cbbTipRoiPct).toFixed(1));
    const cbbRoiColor = (cbbFloorRoiPct >= 0 || (cbbRoiLift > 0 && cbbFloorRoiPct > -2.0)) ? "var(--emerald)" : (cbbRoiLift < 0 && cbbFloorRoiPct < -5.0 ? "var(--red)" : "var(--gold)");
    const nDodged = buckets.champagne_room.dodged || 0;
    const nCbbTrapsTotal = buckets.champagne_room.total || 0;
    const cbbDodgePct = nCbbTrapsTotal > 0 ? Number(((nDodged / nCbbTrapsTotal) * 100).toFixed(1)) : 0.0;
    const cbbDodgeColor = nCbbTrapsTotal === 0 ? "var(--text-2)" : (cbbDodgePct >= 52.4 ? "var(--emerald)" : (cbbDodgePct >= 48.0 ? "var(--gold)" : "var(--red)"));

    // Filter helper matching Football's exact filter behavior
    const filterRowHTML = (rawStr) => {
        if (!rawStr) return false;
        const txt = rawStr.toLowerCase();
        if (HoopsState.ledgerOutcomeFilter === "HIT" && !txt.includes(">hit<") && !txt.includes(">win<") && !txt.includes(">dodged<")) return false;
        if (HoopsState.ledgerOutcomeFilter === "BLUE_BALLS" && !txt.includes(">bb")) return false;
        if (HoopsState.ledgerOutcomeFilter === "MISS" && !txt.includes(">miss<") && !txt.includes(">loss<")) return false;
        if (HoopsState.ledgerMarketFilter === "SPREAD" && !txt.includes("<td>spread") && !txt.includes("pass trap")) return false;
        if (HoopsState.ledgerMarketFilter === "TOTAL" && !txt.includes("<td>total")) return false;
        if (HoopsState.ledgerMarketFilter === "ML" && !txt.includes(" ml")) return false;
        if (HoopsState.ledgerSearchQuery && !txt.includes(HoopsState.ledgerSearchQuery)) return false;
        return true;
    };

    const hasActiveRowFilter = (HoopsState.ledgerOutcomeFilter !== "ALL" || HoopsState.ledgerMarketFilter !== "ALL" || Boolean(HoopsState.ledgerSearchQuery));

    // Active Vault Drawer (identical structure to Football!)
    let activeVaultHTML = "";
    if (HoopsState.activeLedgerVault) {
        let title = "", rowsList = [];
        let colsHead = `<tr><th>Date &amp; Final</th><th>Market</th><th>Official Pick</th><th>Vegas</th><th>Tip Closing</th><th>Balls Deep</th><th>Result</th></tr>`;

        if (HoopsState.activeLedgerVault === "flagship_5pack") {
            title = `HOOPS FLAGSHIP 6-PACK VAULT (${HoopsState.selectedFivePackDate})`;
            rowsList = vaultRows.flagship_5pack.filter(x => HoopsState.selectedFivePackDate === "ALL" || x.dtLabel === HoopsState.selectedFivePackDate).map(x => x.rowHTML);
        } else if (HoopsState.activeLedgerVault === "porkys_5pack") {
            title = `HOOPS PORKY'S 6-PACK FADES VAULT (${HoopsState.selectedPorkysDate})`;
            colsHead = `<tr><th>Date &amp; Final</th><th>Slot</th><th>Public Trap</th><th>Safe Cushion Fade</th><th>Floor Result</th><th>Straight Fade</th></tr>`;
            rowsList = vaultRows.porkys_5pack.filter(x => HoopsState.selectedPorkysDate === "ALL" || x.dtLabel === HoopsState.selectedPorkysDate).map(x => x.rowHTML);
        } else if (HoopsState.activeLedgerVault === "p1_elite") {
            title = `P1 ELITE & TIER A (X7) CONVERGENCE VAULT`;
            rowsList = vaultRows.p1_elite;
        } else if (HoopsState.activeLedgerVault === "overall_smash") {
            title = `OFFICIAL SMASH VAULT (≥+10.0% EV)`;
            rowsList = vaultRows.overall_smash;
        } else if (HoopsState.activeLedgerVault === "all_tease") {
            title = `ALL TEASE, NO SQUEEZE (NO-BET QUARANTINE)`;
            rowsList = vaultRows.all_tease;
        } else if (HoopsState.activeLedgerVault === "grenades_dodged") {
            title = `GRENADES DODGED VAULT (≤-19.0% EV TRAPS AVOIDED)`;
            rowsList = vaultRows.grenades_dodged;
        } else if (HoopsState.activeLedgerVault === "floors_ceilings") {
            title = `SAFE CUSHION ALTS & CEILINGS (+φ) · TEASES OMITTED`;
            colsHead = `<tr><th>Date &amp; Final</th><th>Market</th><th>Base Pick</th><th>Safe Cushion</th><th>Floor Result</th><th>Ceiling (+φ)</th><th>Ceiling Result</th></tr>`;
            rowsList = vaultRows.floors_ceilings;
        } else if (HoopsState.activeLedgerVault === "tip_vs_bd") {
            title = `TIP RAW vs. BALLS DEEP MASTER ARCHIVE (TEASES OMITTED)`;
            rowsList = vaultRows.tip_vs_bd;
        } else if (HoopsState.activeLedgerVault === "ml_winners") {
            title = `STRAIGHT-UP ML WINNERS & RAW DOGS VAULT`;
            colsHead = `<tr><th>Date &amp; Final</th><th>Spot</th><th>Projected ML Winner</th><th>ML Price</th><th>Model Win %</th><th>Result</th></tr>`;
            rowsList = vaultRows.ml_winners;
        }

        const displayRows = hasActiveRowFilter ? rowsList.filter(filterRowHTML) : rowsList;
        const clvBadge = scopedClvN > 0
            ? `<span class="badge ${(scopedClvSum / scopedClvN) >= 0 ? "b-smash" : "b-pass"}">AVG CLV: ${(scopedClvSum / scopedClvN) >= 0 ? "+" : ""}${(scopedClvSum / scopedClvN).toFixed(2)} pts (${scopedClvN}g)</span>`
            : "";

        activeVaultHTML = `
            <div class="vault-drawer">
                <div class="vault-drawer-head">
                    <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                        <span class="mono" style="font-size:12px; font-weight:800; color:var(--text-1);">${title} (${displayRows.length})</span>
                        ${clvBadge}
                    </div>
                    <button type="button" class="chip" style="padding:3px 9px; font-size:11px;" onclick="window.toggleHoopsLedgerVault('${HoopsState.activeLedgerVault}', event)">Close ▲</button>
                </div>
                <div class="table-box" style="border:none; border-radius:0;">
                    <table class="pf-table">
                        <thead>${colsHead}</thead>
                        <tbody>${displayRows.join("") || `<tr><td colspan="7" style="text-align:center; color:var(--text-2); padding:18px;">${hasActiveRowFilter ? "No graded receipts match the active Ledger filters." : "Completed Men's CBB games grade live via ESPN and move into this vault automatically once FINAL."}</td></tr>`}</tbody>
                    </table>
                </div>
            </div>
        `;
    }

    // Filter upcoming rows by Market & Team search (leave Outcome filter for completed receipts)
    const visibleUpcomingRows = upcomingRows
        .map(x => x.rowHTML)
        .filter(rowStr => {
            const txt = rowStr.toLowerCase();
            if (HoopsState.ledgerMarketFilter === "SPREAD" && !txt.includes("<td>spread")) return false;
            if (HoopsState.ledgerMarketFilter === "TOTAL" && !txt.includes("<td>total")) return false;
            if (HoopsState.ledgerMarketFilter === "ML") return false;
            if (HoopsState.ledgerSearchQuery && !txt.includes(HoopsState.ledgerSearchQuery)) return false;
            return true;
        });

    const hoopsStageTabs = [
        { key: "ALL", label: "All Season", count: hoopsStageCounts.ALL, accent: false },
        { key: "REGULAR", label: "Regular Season", count: hoopsStageCounts.REGULAR, accent: false },
        { key: "CONF_TOURNEY", label: "Conf Tourneys", count: hoopsStageCounts.CONF_TOURNEY, accent: true },
        { key: "MARCH_MADNESS", label: "March Madness", count: hoopsStageCounts.MARCH_MADNESS, accent: true }
    ];
    const hoopsStageTabsHTML = `
        <div class="ledger-stage-tabs" role="tablist" aria-label="Men's CBB Ledger Stage Tabs">
            ${hoopsStageTabs.map(t => `
                <button type="button" class="faq-subtab ledger-stage-tab ${selectedStage === t.key ? "active" : ""}" role="tab" aria-selected="${selectedStage === t.key ? "true" : "false"}" onclick="window.setHoopsLedgerStageTab('${t.key}', event)">
                    <span>${t.label}</span>
                    <span class="faq-subtab-count ${t.accent ? "is-accent" : ""}">${t.count}</span>
                </button>
            `).join("")}
        </div>
    `;

    const activeOverall = (selectedStage === "ALL") ? seasonOverall : hoopsStageOverall;
    const overallClvPill = activeOverall.clvN > 0
        ? `<span class="eos-pill" title="Avg Posted/Open-to-Close CLV across ${activeOverall.clvN} receipts"><span style="color:var(--text-3);">CLV</span> <strong style="color:${(activeOverall.clvSum / activeOverall.clvN) >= 0 ? "var(--emerald)" : "var(--red)"};">${(activeOverall.clvSum / activeOverall.clvN) >= 0 ? "+" : ""}${(activeOverall.clvSum / activeOverall.clvN).toFixed(2)} (${activeOverall.clvN}g)</strong></span>`
        : "";
    const hoopsStageTitleMap = {
        ALL: "MEN'S CBB ENGINE OVERALL (v337.4 · TEASES OMITTED)",
        REGULAR: "MEN'S CBB REGULAR SEASON OVERALL (v337.4 · TEASES OMITTED)",
        CONF_TOURNEY: "CONFERENCE TOURNAMENTS OVERALL (v337.4 · TEASES OMITTED)",
        MARCH_MADNESS: "MARCH MADNESS OVERALL (v337.4 · TEASES OMITTED)"
    };
    const hoopsStageSub = selectedStage === "CONF_TOURNEY"
        ? "All Conference Tournament games · Click tab to switch stage"
        : (selectedStage === "MARCH_MADNESS"
            ? "Opening Round / First Four → National Championship · Click tab to switch stage"
            : (selectedScope === "SEASON_OVERALL" ? `Viewing Full Season · Click for ${latestDate}` : `Viewing ${selectedScope === "LATEST" ? latestDate : selectedScope} · Click for Full Season`));

    const overallStripHTML = `
        ${hoopsStageTabsHTML}
        <div class="engine-overall-strip ${selectedScope === "SEASON_OVERALL" ? "active" : ""}" onclick="window.toggleHoopsOverallStrip()" title="Click to toggle all Vault Cards between Latest Date (${latestDate}) and Season Overall">
            <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;">
                <span class="badge ${selectedStage === "MARCH_MADNESS" ? "b-gold" : (selectedStage === "CONF_TOURNEY" ? "b-cyan" : "b-smash")}">${hoopsStageTitleMap[selectedStage] || hoopsStageTitleMap.ALL}</span>
                <span class="mono" style="font-size:11px; color:var(--text-2);">${hoopsStageSub}</span>
            </div>
            <div class="eos-metrics">
                <span class="eos-pill"><span style="color:var(--text-3);">Spread</span> <strong style="color:var(--text-1);">${fmtPctShort(activeOverall.spread)}</strong></span>
                <span class="eos-pill"><span style="color:var(--cyan);">Cushion</span> <strong style="color:var(--cyan);">${fmtPctShort(activeOverall.safeCushion)}</strong></span>
                <span class="eos-pill"><span style="color:var(--text-3);">Totals</span> <strong style="color:var(--emerald);">${fmtPctShort(activeOverall.total)}</strong></span>
                <span class="eos-pill"><span style="color:var(--purple);">P1 Elite</span> <strong style="color:var(--purple);">${fmtPctShort(activeOverall.p1Elite)}</strong></span>
                <span class="eos-pill"><span style="color:var(--gold);">ML</span> <strong style="color:var(--gold);">${fmtPctShort(activeOverall.ml)}</strong></span>
                ${overallClvPill}
            </div>
        </div>
    `;

    const filterBarHTML = `
        <div class="ledger-filter-bar">
            <div class="chip-group">
                <select class="search-select" onchange="window.setHoopsLedgerDateFilter(this.value)">
                    <option value="SEASON_OVERALL" ${selectedScope === "SEASON_OVERALL" ? "selected" : ""}>Season Overall (All Dates)</option>
                    <option value="CURRENT_ENGINE" ${selectedScope === "CURRENT_ENGINE" ? "selected" : ""}>Tightened Block 3 Era (Dec 20+)</option>
                    <option value="LATEST" ${selectedScope === "LATEST" ? "selected" : ""}>Latest Slate (${latestDate})</option>
                    ${sortedDates.map(d => `<option value="${d}" ${selectedScope === d ? "selected" : ""}>${d}</option>`).join("")}
                </select>
                <span class="chip-divider"></span>
                <button type="button" class="chip ${HoopsState.ledgerOutcomeFilter === "ALL" ? "active" : ""}" onclick="window.setHoopsLedgerOutcomeFilter('ALL')">All Outcomes</button>
                <button type="button" class="chip ${HoopsState.ledgerOutcomeFilter === "HIT" ? "active-smash" : ""}" onclick="window.setHoopsLedgerOutcomeFilter('HIT')">Hits</button>
                <button type="button" class="chip ${HoopsState.ledgerOutcomeFilter === "BLUE_BALLS" ? "active-weather" : ""}" onclick="window.setHoopsLedgerOutcomeFilter('BLUE_BALLS')">Blue Balls</button>
                <button type="button" class="chip ${HoopsState.ledgerOutcomeFilter === "MISS" ? "active-red" : ""}" onclick="window.setHoopsLedgerOutcomeFilter('MISS')">Misses</button>
            </div>
            <div class="chip-group">
                <button type="button" class="chip ${HoopsState.ledgerMarketFilter === "ALL" ? "active" : ""}" onclick="window.setHoopsLedgerMarketFilter('ALL')">All Markets</button>
                <button type="button" class="chip ${HoopsState.ledgerMarketFilter === "SPREAD" ? "active" : ""}" onclick="window.setHoopsLedgerMarketFilter('SPREAD')">Spread</button>
                <button type="button" class="chip ${HoopsState.ledgerMarketFilter === "TOTAL" ? "active" : ""}" onclick="window.setHoopsLedgerMarketFilter('TOTAL')">Total</button>
                <button type="button" class="chip ${HoopsState.ledgerMarketFilter === "ML" ? "active" : ""}" onclick="window.setHoopsLedgerMarketFilter('ML')">ML</button>
                <input type="text" class="search-input" placeholder="Filter team..." value="${HoopsState.ledgerSearchQuery || ""}" oninput="window.setHoopsLedgerSearchQuery(this.value)" />
            </div>
        </div>
    `;

    container.innerHTML = `
        ${overallStripHTML}
        ${filterBarHTML}
        <div class="vault-grid">
            <div class="vault-tile ${HoopsState.activeLedgerVault === (isPorkysCard ? "porkys_5pack" : "flagship_5pack") ? "active" : ""}" onclick="window.toggleHoopsLedgerVault('${isPorkysCard ? "porkys_5pack" : "flagship_5pack"}', event)">
                <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
                    <span class="mono" style="font-size:10.5px; font-weight:800; color:${isPorkysCard ? "var(--red)" : "var(--gold)"};">${isPorkysCard ? "PORKY'S 6-PACK" : "HOOPS 6-PACK"}</span>
                    <button type="button" class="chip" style="padding:2px 7px; font-size:10px;" onclick="window.toggleHoopsLedgerFivePackView(event)">${isPorkysCard ? "Flagship" : "Porky's"}</button>
                </div>
                <div style="display:flex; justify-content:space-between; align-items:center; gap:6px; margin-top:8px;">
                    <span class="mono" style="font-size:13.5px; font-weight:800;">${isPorkysCard ? `Core 3: ${fmtBucketObj(activePorkysCore)}` : fmtBucketObj(activeFpB)}</span>
                    ${isPorkysCard ? porkyDateSelect : fpDateSelect}
                </div>
                <div style="font-size:11px; color:var(--text-2); margin-top:4px;">
                    ${isPorkysCard ? `Flex 3: <strong>${fmtBucketObj(activePorkysFlex)}</strong>` : `Ménage à Trois: <strong>${fmtBucketObj(activeMenageB)}</strong>`}
                </div>
            </div>

            <div class="vault-tile ${HoopsState.activeLedgerVault === "p1_elite" ? "active" : ""}" onclick="window.toggleHoopsLedgerVault('p1_elite', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--purple);">P1 ELITE &amp; TIER A</div>
                <div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0;">${fmtBucket("p1_elite")}</div>
                <div style="font-size:11px; color:var(--text-2);">Tier A (X7): <strong>${fmtBucket("tier_a")}</strong></div>
            </div>

            <div class="vault-tile ${HoopsState.activeLedgerVault === "overall_smash" ? "active" : ""}" onclick="window.toggleHoopsLedgerVault('overall_smash', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--emerald);">OFFICIAL SMASH (&ge;+10.0% EV)</div>
                <div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0;">${fmtBucket("overall_smash")}</div>
                <div style="font-size:11px; color:var(--text-2); line-height:1.45;">
                    Spreads: <strong>${fmtBucket("spread_smash")}</strong><br>
                    Totals: <strong>${fmtBucket("total_smash")}</strong>
                </div>
            </div>

            <div class="vault-tile ${HoopsState.activeLedgerVault === "all_tease" ? "active" : ""}" onclick="window.toggleHoopsLedgerVault('all_tease', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--blue);">ALL TEASE, NO SQUEEZE</div>
                <div class="mono" style="font-size:15px; font-weight:800; margin:7px 0 4px 0;">${buckets.all_tease.total} Coin-Flips Skipped</div>
                <div style="font-size:11px; color:var(--text-2);">Skipped Raw: ${teasePct.toFixed(1)}% (${teasePct < 52.4 ? "Below 52.4% BE — Good Skip" : "Tight Buffer"})</div>
            </div>

            <div class="vault-tile ${HoopsState.activeLedgerVault === "grenades_dodged" ? "active" : ""}" onclick="window.toggleHoopsLedgerVault('grenades_dodged', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--red);">GRENADES DODGED (&le;-19% EV)</div>
                <div class="mono" style="font-size:15px; font-weight:800; margin:7px 0 4px 0; color:${cbbDodgeColor};">${nDodged} / ${nCbbTrapsTotal} Dodged (${cbbDodgePct.toFixed(1)}%)</div>
                <div style="font-size:11px; color:var(--text-2);">PASS traps (&le;-19% EV) that failed to cover</div>
            </div>

            <div class="vault-tile ${HoopsState.activeLedgerVault === "floors_ceilings" ? "active" : ""}" onclick="window.toggleHoopsLedgerVault('floors_ceilings', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--cyan);">SAFE CUSHION &amp; CEILINGS</div>
                ${showBd
                    ? `<div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0; color:var(--cyan);">${fmtBucket("safe_floors")}</div>
                       <div style="font-size:11px; color:var(--text-2); line-height:1.45;">
                           Ceilings (+&phi;): <strong>${fmtBucket("ceilings")}</strong>
                       </div>`
                    : `<div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0; color:var(--gold);">Balls Deep Locked</div>
                       <div style="font-size:11px; color:var(--text-2);">Click to unlock Safe Cushion &amp; Ceiling receipts</div>`
                }
            </div>

            <div class="vault-tile ${HoopsState.activeLedgerVault === "tip_vs_bd" ? "active" : ""}" onclick="window.toggleHoopsLedgerVault('tip_vs_bd', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--emerald);">TIP RAW vs. BALLS DEEP LIFT</div>
                ${showBd
                    ? `<div class="mono" style="font-size:15px; font-weight:800; margin:7px 0 4px 0; color:${cbbRoiColor};">${cbbRoiLift >= 0 ? "+" : ""}${cbbRoiLift.toFixed(1)}% Net ROI Lift</div>
                       <div style="font-size:11px; color:var(--text-2); line-height:1.45;">
                           Tip Raw (-110): <strong>${fmtBucket("tip_all")}</strong> (${cbbTipRoiPct >= 0 ? "+" : ""}${cbbTipRoiPct.toFixed(1)}% ROI)<br>
                           Cushion: <strong>${floorPct.toFixed(1)}%</strong> (${cbbFloorRoiPct >= 0 ? "+" : ""}${cbbFloorRoiPct.toFixed(1)}% ROI · ${execLift >= 0 ? "+" : ""}${execLift}% Win)
                       </div>`
                    : `<div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0;">${fmtBucket("tip_all")}</div>
                       <div style="font-size:11px; color:var(--gold);">Click to unlock Balls Deep Execution Lift</div>`
                }
            </div>

            <div class="vault-tile ${HoopsState.activeLedgerVault === "ml_winners" ? "active" : ""}" onclick="window.toggleHoopsLedgerVault('ml_winners', event)">
                <div class="mono" style="font-size:10.5px; font-weight:800; color:var(--gold);">ML WINNERS &amp; RAW DOGS</div>
                <div class="mono" style="font-size:14px; font-weight:800; margin:7px 0 4px 0; color:var(--emerald);">
                    ${buckets.ml_winners.total ? `${buckets.ml_winners.hits}W - ${buckets.ml_winners.misses}L (${((buckets.ml_winners.hits / buckets.ml_winners.total) * 100).toFixed(1)}%)` : "0W - 0L (0.0%)"}
                </div>
                <div style="font-size:11px; color:var(--text-2);">
                    ${showBd
                        ? `Raw Dogs: <strong style="color:var(--gold);">${buckets.ml_upsets.hits}W - ${buckets.ml_upsets.misses}L</strong>`
                        : `Straight-Up Record · ${renderLockSpanHTML("Raw Dogs [LOCKED]")}`
                    }
                </div>
            </div>
        </div>

        ${activeVaultHTML}

        <div class="section-head" style="margin-top:8px;">
            <span class="mono" style="font-size:12px; font-weight:800; color:var(--text-1);">ACTIVE SLATE // UPCOMING &amp; IN-PLAY CLOSING LINES (${visibleUpcomingRows.length})</span>
            <button type="button" class="chip" style="font-size:11px;" onclick="syncEspnHoopsLiveScores(true)">Sync Live ESPN Scores</button>
        </div>

        <div class="table-box">
            <table class="pf-table">
                <thead>
                    <tr>
                        <th>Date &amp; Status</th><th>Market</th><th>Official Pick</th><th>Vegas</th><th>Tip Closing</th><th>Balls Deep</th><th>Result</th>
                    </tr>
                </thead>
                <tbody>
                    ${visibleUpcomingRows.join("") || `<tr><td colspan="7" style="text-align:center; color:var(--text-2); padding:18px;">No upcoming or in-play Men's CBB closing lines pending for this filter.</td></tr>`}
                </tbody>
            </table>
        </div>
    `;
}

// ==========================================
// HOOPS BET SLIP, FAQ & LIVE WIRE TICKER
// ==========================================
function renderHoopsCombinatoricsDeck() {
    const countBadge = document.getElementById("slip-count-badge");
    const mobCount = document.getElementById("mob-slip-n");
    const triggerBtn = document.getElementById("slip-trigger-btn");
    const modeSub = document.getElementById("slip-mode-sub");
    const body = document.getElementById("slip-drawer-body");
    const foot = document.getElementById("slip-drawer-foot");

    const sel = HoopsState.processedProps.filter(p => HoopsState.selectedParlayLegs.has(p.propKey));
    const dvSimHoopsCnt = (AppState.activeMode === "davinci") ? Object.keys(HoopsState.daVinciSlipProps || {}).length : 0;
    const totHoopsBadgeCnt = sel.length + dvSimHoopsCnt;
    if (countBadge) countBadge.textContent = String(totHoopsBadgeCnt);
    if (mobCount) mobCount.textContent = String(totHoopsBadgeCnt);
    if (triggerBtn) triggerBtn.classList.toggle("has-legs", totHoopsBadgeCnt > 0);
    if (modeSub) modeSub.textContent = `MEN'S CBB PARLAY & ROUND ROBIN (${AppState.activeMode.toUpperCase()})`;
    if (!body || !foot) return;

    const legsPayload = sel.map(p => {
        const useFloor = HoopsState.safeFloorParlayLegs.has(p.propKey);
        return {
            americanOdds: useFloor ? (p.safeFloorOdds || -185) : (p.baseOdds || -110),
            trueProb: useFloor ? ((p.safeFloorWinPct || 76.0) / 100.0) : p.activeModelProbRaw
        };
    });
    const m10 = calcProfitBoostParlayEV(legsPayload, 1.30);
    const rrTiers = (typeof calcRoundRobinMatrix === "function") ? calcRoundRobinMatrix(legsPayload) : [];
    const locked = (AppState.activeMode === "tip");

    body.innerHTML = `
        <div class="chip-group">
            <button type="button" class="chip" onclick="window.loadFlagshipPreset(true, false, false)">Ménage (3)</button>
            <button type="button" class="chip" onclick="window.loadFlagshipPreset(false, false, false)">6-Pack</button>
            <button type="button" class="chip" onclick="${locked ? "window.unlockBallsDeepMode(event)" : "window.loadFlagshipPreset(false, true, false)"}">${locked ? "[LOCKED]" : ""} Safe Cushions</button>
            <button type="button" class="chip" onclick="window.loadPorkysPreset(event)">Porky's Fades</button>
        </div>
        ${sel.length === 0 ? `<div class="empty-state" style="padding:28px 14px;">Tap <strong>+</strong> on any Men's CBB pick to calculate Parlay, 30% Profit Boost &amp; Round Robin EV.</div>` : sel.map(p => {
            const isF = HoopsState.safeFloorParlayLegs.has(p.propKey);
            return `<div class="slip-leg-item"><div><div class="mono" style="font-size:10.5px; color:var(--text-3);">NCAAB · ${p.matchup}</div><div style="font-weight:700; font-size:13px;">${isF ? `${p.pickTeamCode} ${p.safeFloorLabel}` : p.shortTitle}</div><div class="mono" style="font-size:11px; color:var(--cyan);">Win ${isF ? p.safeFloorWinPct : p.activeModelPct.toFixed(1)}%</div></div><button type="button" class="chip" style="padding:3px 8px;" onclick="window.toggleParlayLeg('${p.propKey}', event)">✕</button></div>`;
        }).join("")}
        ${rrTiers.length > 0 ? `<div class="rr-matrix-box"><div style="color:var(--gold); font-weight:800; font-size:10.5px;">ROUND ROBIN MATRIX</div>${rrTiers.map(t => `<div style="display:flex; justify-content:space-between;"><span><strong>${t.legSize}</strong> · ${t.avgMultiplier}x (${t.avgWinProbPct}%)</span><span style="color:${getTierColor(getTierFromEv(t.expectedRoiPct))}; font-weight:800;">${t.expectedRoiPct > 0 ? "+" : ""}${t.expectedRoiPct}% EV</span></div>`).join("")}</div>` : ""}
        ${renderIsolatedDaVinciSimSlipHTML("ncaab")}
    `;
    const evCol = getTierColor(getTierFromEv(m10.evBoostPct));
    foot.innerHTML = `
        <div class="stat-trio" style="margin-bottom:10px;">
            <div class="stat-box"><div class="stat-k">Win %</div><div class="stat-v" style="font-size:14px; color:var(--cyan);">${sel.length ? m10.trueParlayProb + "%" : "0.0%"}</div></div>
            <div class="stat-box"><div class="stat-k">$10 +30%</div><div class="stat-v" style="font-size:14px; color:var(--gold);">${sel.length ? "$" + (10 * m10.dBoost).toFixed(2) : "--"}</div></div>
            <div class="stat-box"><div class="stat-k">Boost EV</div><div class="stat-v" style="font-size:14px; color:${evCol};">${sel.length ? (m10.evBoostPct > 0 ? "+" : "") + m10.evBoostPct + "%" : "0.0%"}</div></div>
        </div>
        <div style="display:flex; gap:8px;">
            <button type="button" class="chip" style="flex:1; justify-content:center;" onclick="window.clearParlaySlip(event)">Clear (${sel.length})</button>
            <button type="button" class="primary-btn cyan" style="flex:2;" onclick="window.toggleSlipDrawer(false)">Done</button>
        </div>
    `;
}

function renderHoopsFaqAccordion() {
    const el = document.getElementById("faq-accordion-list");
    if (!el) return;
    const hoopsFaqItem = {
        q: "How does the Men's College Basketball (NCAAB) 13-Module Hardwood Engine work?",
        a: "Men's CBB runs on its own isolated <strong>13-Module Hardwood Engine</strong> (<code>hoops_data.json</code> + <code>DixPixNcaabEngine</code>) so it never touches Football:<br><br>• <strong>Synced Arena Location &amp; M7 Physics:</strong> Resolves exact campus vs. neutral-site venues (MTE ballrooms, March Madness domes, mountain gyms) automatically, pricing indoor air density (&rho;), ball-PSI air drop at &ge;4,000 ft, and sightline 3PT penalties.<br>• <strong>M11 10-Zone Elevation + Bench Depth:</strong> Computes <strong>net</strong> elevation climb/drop against the actual venue (even on neutral courts!) plus rotation bench stamina.<br>• <strong>M12 Steals, Blocks &amp; 2H FT Closer:</strong> Combines live-ball steals (~1.32 PPP), rim-protection <strong>blocks</strong> (~0.82 PPP deterrence + transition sparks), net turnovers, and late-game free-throw accuracy.<br>• <strong>M13 Glass Control (OReb% &amp; DReb%) + M_rise:</strong> Uses <strong>Offensive &amp; Defensive Rebounding</strong> alongside defensive havoc to price second-chance possessions and live spoilers."
    };
    const combined = [hoopsFaqItem, ...FAG_QUESTIONS_LIST];
    const cntQ = document.getElementById("faq-q-count");
    if (cntQ) cntQ.textContent = String(combined.length);
    el.innerHTML = combined.map((item, idx) => {
        const isOpen = AppState.openFaq.has(idx);
        return `<div class="faq-item ${isOpen ? "open" : ""}"><button type="button" class="faq-q" onclick="window.toggleFaqItem(${idx})"><span>${item.q}</span><span class="faq-chev">▼</span></button><div class="faq-a">${item.a}</div></div>`;
    }).join("");
    syncFaqSubTabUI();
}

function renderHoopsLiveBottomTicker() {
    const track = document.getElementById("dixpix-live-wire-track");
    if (!track) return;
    const items = [];
    HoopsState.processedGames.slice(0, 20).forEach(g => {
        const em = getHoopsEspnMatch(g.awayTeam, g.homeTeam, g.awayFullName, g.homeFullName);
        const topSp = HoopsState.processedProps.filter(p => p.gameId === g.gameId && p.marketType === "spread").sort(compareModelSideFirst)[0];
        if (!topSp) return;
        const tag = `${topSp.shortTitle} (${topSp.tipEvPct > 0 ? "+" : ""}${topSp.tipEvPct.toFixed(1)}% EV)`;
        if (em && em.state === "in") { const lst = evalLiveProjectionStatus(em, pickToLiveOpts(topSp, "ncaab")); items.push(`<span style="color:${lst.color}; font-weight:800;">${lst.dot} LIVE (${em.shortDetail}): ${em.scoreStr}</span> <span>[${tag}]</span>`); }
        else if (em && em.state === "post") items.push(`<span style="color:var(--emerald); font-weight:800;">FINAL: ${em.scoreStr}</span> <span>[${tag}]</span>`);
        else items.push(`<span style="color:#d69658; font-weight:700;">${g.tipoffShort}: ${g.matchup} (${g.m7.venueLocation || g.m7.venueName})</span> <span style="color:${getTierColor(topSp.tipBadge)};">[${tag}]</span>`);
    });
    if (items.length === 0) {
        const waitHtml = `<span style="color:#d69658; font-weight:700;">DIXPIX MEN'S CBB ENGINE LIVE — M12 STEALS/BLOCKS/FT · M13 OREB/DREB GLASS · SYNCED ARENA LOCATIONS · WAITING FOR HOOPS_DATA.JSON</span>`;
        if (track.dataset.lastHtml !== waitHtml) {
            track.dataset.lastHtml = waitHtml;
            track.innerHTML = waitHtml;
            track.style.animationDuration = "40s";
        }
        return;
    }
    const sep = `<span style="color:var(--border-strong); margin:0 16px;">//</span>`;
    const joined = items.join(sep);
    const nextHtml = `<span>${joined}</span>${sep}<span>${joined}</span>`;
    if (track.dataset.lastHtml === nextHtml) return;
    track.dataset.lastHtml = nextHtml;
    track.style.animationDuration = `${Math.max(24, Math.min(180, items.length * 9))}s`;
    track.innerHTML = nextHtml;
}

// ==========================================
// HOOPS-SPECIFIC FILTER HANDLERS & SPORT ROUTER WRAPPERS
// ==========================================
window.setHoopsScopeFilter = function(sc) {
    HoopsState.scopeFilter = sc || "ALL";
    ["ALL", "TOP25", "POWER5"].forEach(k => {
        const el = document.getElementById(`hf-sc-${k}`);
        if (el) el.classList.toggle("active", k === HoopsState.scopeFilter);
    });
    renderHoopsPicksFeed();
};

window.setHoopsMarketFilter = function(mk) {
    HoopsState.marketFilter = mk || "ALL";
    ["ALL", "spread", "total", "moneyline"].forEach(k => {
        const el = document.getElementById(`hf-mk-${k}`);
        if (el) el.classList.toggle("active", k === HoopsState.marketFilter);
    });
    renderHoopsPicksFeed();
};

function _syncHoopsBadgeFilterUI() {
    const elP1 = document.getElementById("hf-p1elite");
    const elTA = document.getElementById("hf-tiera");
    const elX5 = document.getElementById("hf-x5");
    const elRD = document.getElementById("hf-rawdog");
    const sel = document.getElementById("hoops-badge-select");
    if (elP1) elP1.classList.toggle("active-gold", HoopsState.p1EliteOnly || HoopsState.badgeFilter === "P1_ELITE");
    if (elTA) elTA.classList.toggle("active-smash", HoopsState.tierAOnly || HoopsState.badgeFilter === "TIER_A_X7");
    if (elX5) elX5.classList.toggle("active-weather", HoopsState.x5Only || HoopsState.badgeFilter === "TIER_E_X5");
    if (elRD) elRD.classList.toggle("active-gold", HoopsState.rawDogOnly || HoopsState.badgeFilter === "RAW_DOG" || HoopsState.badgeFilter === "RAW_DOG_SMASH");
    if (sel && sel.value !== HoopsState.badgeFilter) sel.value = HoopsState.badgeFilter || "ALL";
}

window.toggleHoopsP1EliteFilter = function() {
    HoopsState.p1EliteOnly = !HoopsState.p1EliteOnly;
    if (HoopsState.p1EliteOnly) { HoopsState.tierAOnly = false; HoopsState.x5Only = false; HoopsState.rawDogOnly = false; HoopsState.badgeFilter = "ALL"; }
    _syncHoopsBadgeFilterUI();
    renderHoopsPicksFeed();
};

window.toggleHoopsTierAFilter = function() {
    HoopsState.tierAOnly = !HoopsState.tierAOnly;
    if (HoopsState.tierAOnly) { HoopsState.p1EliteOnly = false; HoopsState.x5Only = false; HoopsState.rawDogOnly = false; HoopsState.badgeFilter = "ALL"; }
    _syncHoopsBadgeFilterUI();
    renderHoopsPicksFeed();
};

window.toggleHoopsX5Filter = function() {
    HoopsState.x5Only = !HoopsState.x5Only;
    if (HoopsState.x5Only) { HoopsState.p1EliteOnly = false; HoopsState.tierAOnly = false; HoopsState.rawDogOnly = false; HoopsState.badgeFilter = "ALL"; }
    _syncHoopsBadgeFilterUI();
    renderHoopsPicksFeed();
};

window.toggleHoopsRawDogFilter = function() {
    HoopsState.rawDogOnly = !HoopsState.rawDogOnly;
    if (HoopsState.rawDogOnly) { HoopsState.p1EliteOnly = false; HoopsState.tierAOnly = false; HoopsState.x5Only = false; HoopsState.badgeFilter = "ALL"; }
    _syncHoopsBadgeFilterUI();
    renderHoopsPicksFeed();
};

window.setHoopsBadgeFilter = function(val) {
    HoopsState.badgeFilter = val || "ALL";
    if (HoopsState.badgeFilter !== "ALL") {
        HoopsState.p1EliteOnly = false;
        HoopsState.tierAOnly = false;
        HoopsState.x5Only = false;
        HoopsState.rawDogOnly = false;
    }
    _syncHoopsBadgeFilterUI();
    renderHoopsPicksFeed();
};

window.toggleHoopsSmashFilter = function() {
    HoopsState.smashOnly = !HoopsState.smashOnly;
    const el = document.getElementById("hf-smash");
    if (el) el.classList.toggle("active-smash", HoopsState.smashOnly);
    renderHoopsPicksFeed();
};

window.toggleHoopsArenaFilter = function() {
    HoopsState.arenaEdgeOnly = !HoopsState.arenaEdgeOnly;
    const el = document.getElementById("hf-arena");
    if (el) el.classList.toggle("active-weather", HoopsState.arenaEdgeOnly);
    renderHoopsPicksFeed();
};

window.setHoopsSearchFilter = function(val) {
    HoopsState.searchQuery = String(val || "").trim().toLowerCase();
    renderHoopsPicksFeed();
};

window.setHoopsSortOrder = function(val) {
    HoopsState.sortOrder = val || "tipoff";
    renderHoopsPicksFeed();
};

window.setHoopsLedgerVault = function(vKey) {
    HoopsState.activeLedgerVault = vKey;
    renderHoopsHistoricalLedger();
};

window.toggleHoopsLedgerVault = function(vaultKey, event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    if (AppState.activeMode === "tip" && (vaultKey === "floors_ceilings" || vaultKey === "tip_vs_bd")) {
        window.unlockBallsDeepMode(event);
        return;
    }
    HoopsState.activeLedgerVault = (HoopsState.activeLedgerVault === vaultKey) ? null : vaultKey;
    renderHoopsHistoricalLedger();
};

window.toggleHoopsLedgerFivePackView = function(event) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    HoopsState.ledgerFivePackView = (HoopsState.ledgerFivePackView === "flagship") ? "porkys" : "flagship";
    if (HoopsState.activeLedgerVault === "flagship_5pack" || HoopsState.activeLedgerVault === "porkys_5pack") {
        HoopsState.activeLedgerVault = (HoopsState.ledgerFivePackView === "porkys") ? "porkys_5pack" : "flagship_5pack";
    }
    renderHoopsHistoricalLedger();
};

window.setHoopsFivePackVaultDate = function(dtVal, event) {
    if (event) event.stopPropagation();
    HoopsState.selectedFivePackDate = dtVal || "ALL";
    HoopsState.ledgerFivePackView = "flagship";
    HoopsState.activeLedgerVault = "flagship_5pack";
    renderHoopsHistoricalLedger();
};

window.setHoopsPorkysVaultDate = function(dtVal, event) {
    if (event) event.stopPropagation();
    HoopsState.selectedPorkysDate = dtVal || "ALL";
    HoopsState.ledgerFivePackView = "porkys";
    HoopsState.activeLedgerVault = "porkys_5pack";
    renderHoopsHistoricalLedger();
};

window.setHoopsLedgerStageTab = function(stageKey, event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }
    const nextStage = stageKey || "ALL";
    HoopsState.ledgerStageTab = nextStage;
    if (nextStage === "CONF_TOURNEY" || nextStage === "MARCH_MADNESS") {
        HoopsState.ledgerDateFilter = "SEASON_OVERALL";
    }
    renderHoopsHistoricalLedger();
};

window.setHoopsLedgerDateFilter = function(dt) {
    HoopsState.ledgerDateFilter = dt || "SEASON_OVERALL";
    renderHoopsHistoricalLedger();
};

window.toggleHoopsOverallStrip = function() {
    HoopsState.ledgerDateFilter = (HoopsState.ledgerDateFilter === "SEASON_OVERALL") ? "LATEST" : "SEASON_OVERALL";
    renderHoopsHistoricalLedger();
};

window.setHoopsLedgerOutcomeFilter = function(out) {
    HoopsState.ledgerOutcomeFilter = out || "ALL";
    renderHoopsHistoricalLedger();
};

window.setHoopsLedgerMarketFilter = function(mk) {
    HoopsState.ledgerMarketFilter = mk || "ALL";
    renderHoopsHistoricalLedger();
};

window.setHoopsLedgerSearchQuery = function(q) {
    HoopsState.ledgerSearchQuery = String(q || "").trim().toLowerCase();
    renderHoopsHistoricalLedger();
};

window.setActiveSport = function(sportName) {
    const raw = String(sportName || "").toLowerCase();
    if (raw === "ncaab") {
        if (AppState.activeSport === "ncaab") return;
        AppState.activeSport = "ncaab";
        window.closeAllOverlays();
        applySportChrome("ncaab");
        startHoopsPollingIfNeeded();
        if (HoopsState.rawPayload) recalculateHoopsAndRenderAll();
        else renderAllHoopsViews();
        syncEspnHoopsLiveScores(false, true);
        syncSelectedLivePbp(false);
        syncLiveOddsForActiveSport(false);
        return;
    }

    const prevSport = AppState.activeSport;
    const prevLeague = AppState.leagueFilter;
    let nextLeague = AppState.leagueFilter || "NFL";
    if (raw === "nfl") nextLeague = "NFL";
    else if (raw === "ncaaf" || raw === "ncaa") nextLeague = "NCAA";
    else if (raw === "all_fb" || raw === "all") nextLeague = "ALL";

    AppState.activeSport = "football";
    AppState.leagueFilter = nextLeague;
    AppState.filters.nfl = (nextLeague === "ALL" || nextLeague === "NFL");
    AppState.filters.ncaa = (nextLeague === "ALL" || nextLeague === "NCAA");

    if (prevSport === "football" && prevLeague === nextLeague) {
        syncSportSwitcherUI();
        return;
    }

    window.closeAllOverlays();
    applySportChrome("football");
    recalculateAndRenderAll({ isSliderDrag: false });
};

// Non-invasive sport router wrappers around shared window.* handlers (100% transparent pass-through in Football mode!)
(function bindSportRouters() {
    const origSetAppView = window.setAppView;
    window.setAppView = function(viewName) {
        origSetAppView(viewName);
        applySportChrome(AppState.activeSport);
    };

    const origSetEngineMode = window.setEngineMode;
    window.setEngineMode = function(modeName) {
        if (AppState.activeSport === "ncaab") {
            AppState.activeMode = modeName;
            syncModeButtonsUI();
            recalculateHoopsAndRenderAll();
            if (modeName === "davinci") {
                const inspBody = document.querySelector("#pick-inspector .insp-body");
                if (inspBody) inspBody.scrollTop = 0;
            }
            if (AppState.activeDossier && AppState.activeDossier.kind && AppState.activeDossier.id) {
                const dDrawer = document.getElementById("dossier-drawer");
                if (dDrawer && dDrawer.classList.contains("open")) {
                    window.openModuleDossier(AppState.activeDossier.kind, AppState.activeDossier.id);
                }
            }
            return;
        }
        origSetEngineMode(modeName);
    };

    const origSelectPick = window.selectPick;
    window.selectPick = function(propKey, openMobileSheet = false) {
        if (AppState.activeSport === "ncaab") {
            HoopsState.selectedPropKey = propKey;
            renderHoopsPicksFeed();
            renderHoopsPickInspector();
            syncSelectedLivePbp(false);
            if (openMobileSheet && window.innerWidth <= 960) {
                const wrap = document.getElementById("inspector-wrap");
                const bd = document.getElementById("drawer-backdrop");
                if (wrap) wrap.classList.add("mobile-open");
                if (bd) bd.classList.add("open");
            }
            syncBodyScrollLock();
            return;
        }
        origSelectPick(propKey, openMobileSheet);
    };

    const origToggleLeg = window.toggleParlayLeg;
    window.toggleParlayLeg = function(propKey, event) {
        if (AppState.activeSport === "ncaab") {
            if (event) { event.preventDefault(); event.stopPropagation(); }
            if (HoopsState.selectedParlayLegs.has(propKey)) {
                HoopsState.selectedParlayLegs.delete(propKey);
                HoopsState.safeFloorParlayLegs.delete(propKey);
            } else {
                HoopsState.selectedParlayLegs.add(propKey);
            }
            renderHoopsPicksFeed();
            renderHoopsPickInspector();
            renderHoopsFlagshipFivePack();
            renderHoopsCombinatoricsDeck();
            return;
        }
        origToggleLeg(propKey, event);
    };

    const origLoadFp = window.loadFlagshipPreset;
    window.loadFlagshipPreset = function(onlyMenage = false, useKeyAlts = false, useWongTeaser = false) {
        if (AppState.activeSport === "ncaab") {
            HoopsState.selectedParlayLegs.clear();
            HoopsState.safeFloorParlayLegs.clear();
            HoopsState.flagshipFivePack.forEach(p => {
                if (!onlyMenage || (p.flagshipSlot && p.flagshipSlot.includes("MÉNAGE"))) {
                    HoopsState.selectedParlayLegs.add(p.propKey);
                    if (useKeyAlts) HoopsState.safeFloorParlayLegs.add(p.propKey);
                }
            });
            renderHoopsPicksFeed();
            renderHoopsPickInspector();
            renderHoopsFlagshipFivePack();
            renderHoopsCombinatoricsDeck();
            window.toggleSlipDrawer(true);
            return;
        }
        origLoadFp(onlyMenage, useKeyAlts, useWongTeaser);
    };

    const origLoadPorkys = window.loadPorkysPreset;
    window.loadPorkysPreset = function(event) {
        if (AppState.activeSport === "ncaab") {
            if (event) { event.preventDefault(); event.stopPropagation(); }
            HoopsState.selectedParlayLegs.clear();
            HoopsState.safeFloorParlayLegs.clear();
            HoopsState.porkysFivePack.forEach(item => {
                if (item.fadeProp && item.fadeProp.propKey) {
                    HoopsState.selectedParlayLegs.add(item.fadeProp.propKey);
                    HoopsState.safeFloorParlayLegs.add(item.fadeProp.propKey);
                }
            });
            renderHoopsPicksFeed();
            renderHoopsPickInspector();
            renderHoopsFlagshipFivePack();
            renderHoopsCombinatoricsDeck();
            window.toggleSlipDrawer(true);
            return;
        }
        origLoadPorkys(event);
    };

    const origClearSlip = window.clearParlaySlip;
    window.clearParlaySlip = function(event) {
        if (AppState.activeSport === "ncaab") {
            if (event) { event.preventDefault(); event.stopPropagation(); }
            HoopsState.selectedParlayLegs.clear();
            HoopsState.safeFloorParlayLegs.clear();
            renderHoopsPicksFeed();
            renderHoopsPickInspector();
            renderHoopsFlagshipFivePack();
            renderHoopsCombinatoricsDeck();
            return;
        }
        origClearSlip(event);
    };

    const origSetFivePack = window.setFivePackView;
    window.setFivePackView = function(view) {
        if (AppState.activeSport === "ncaab") {
            AppState.fivePackView = view || "main_stage";
            const mainBtn = document.getElementById("fp-tab-main");
            const porkyBtn = document.getElementById("fp-tab-porkys");
            if (mainBtn) mainBtn.classList.toggle("active", AppState.fivePackView === "main_stage");
            if (porkyBtn) porkyBtn.classList.toggle("active", AppState.fivePackView === "porkys");
            renderHoopsFlagshipFivePack();
            return;
        }
        origSetFivePack(view);
    };

    const origOpenDossier = window.openModuleDossier;
    window.openModuleDossier = function(kind, id, event) {
        if (AppState.activeSport === "ncaab" || kind === "hoops_live" || kind === "hoops_ledger") {
            if (event) { event.preventDefault(); event.stopPropagation(); }
            openHoopsModuleDossier(kind, id);
            return;
        }
        origOpenDossier(kind, id, event);
    };

    const origUpdateDv = window.updateDaVinciGameScript;
    window.updateDaVinciGameScript = function(gameId, field, rawVal) {
        if (AppState.activeSport === "ncaab") {
            if (!HoopsState.daVinciScripts[gameId]) HoopsState.daVinciScripts[gameId] = { anchor: "dixpix", spreadDelta: 0.0, totalDelta: 0.0 };
            HoopsState.daVinciScripts[gameId][field] = parseFloat(rawVal) || 0.0;
            if (!dvRafPending) {
                dvRafPending = true;
                requestAnimationFrame(() => {
                    dvRafPending = false;
                    patchDaVinciStudioCustomLive(gameId, "ncaab");
                    applySportChrome("ncaab");
                });
            }
            return;
        }
        origUpdateDv(gameId, field, rawVal);
    };

    const origCommitDv = window.commitDaVinciGameScript;
    window.commitDaVinciGameScript = function() {
        if (AppState.activeSport === "ncaab") { recalculateHoopsAndRenderAll(); return; }
        origCommitDv();
    };

    const origResetDvGame = window.resetDaVinciGameScript;
    window.resetDaVinciGameScript = function(gameId) {
        if (AppState.activeSport === "ncaab") {
            delete HoopsState.daVinciScripts[gameId];
            recalculateHoopsAndRenderAll();
            return;
        }
        origResetDvGame(gameId);
    };

    const origResetAllDv = window.resetAllDaVinciScripts;
    window.resetAllDaVinciScripts = function() {
        if (AppState.activeSport === "ncaab") {
            HoopsState.daVinciScripts = {};
            recalculateHoopsAndRenderAll();
            return;
        }
        origResetAllDv();
    };

    const origToggleFaq = window.toggleFaqItem;
    window.toggleFaqItem = function(idx) {
        if (AppState.activeSport === "ncaab") {
            if (AppState.openFaq.has(idx)) AppState.openFaq.delete(idx);
            else AppState.openFaq.add(idx);
            renderHoopsFaqAccordion();
            return;
        }
        origToggleFaq(idx);
    };
})();

// === END OF APP_CONTROLLER.JS (v275.7) ===
