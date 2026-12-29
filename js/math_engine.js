/**
 * DIXPIX QUANTITATIVE ENGINE — 13-MODULE MASTER COMPENDIUM ENGINE (v338.4 — CBB CENTERED 55/45 TEMPO + OOS PLATT DAMPER + ZERO-EMOJI WIN98 PARITY + SYMMETRIC SHORT-WEEK CSI + NCAA v1.3.1 ML SLOPE (0.105) + 2.3MM/HR STORM + DIRECTIONAL KICKER RUST + TRI-ENGINE BREAD-AND-BUTTER SMASH + CBB v338.0 BLOCK 3 PARITY + NFL v252.0 k_ML=0.140 PARITY + BAROMETRIC STATION PRESSURE GUARD + SYMMETRIC NEUTRAL-SITE M11 ELEVATION + KICKER P3 FIB NET-REPLACEMENT + SPECIAL TEAMS EPA + ISOLATED MEN'S CBB [NCAAB] BLOCK 3 PBP CONVERGENCE ENGINE | M12 STEALS+BLOCKS+FT & M13 OREB/DREB GLASS + SYNCED VENUE/NEUTRAL ELEVATION | HEAVY-STORM PRECIP/WMO PARITY + LOCKED PURE-FOOTBALL CORE: NFL POSITION-UNIT MATCHUPS + T3 SR/PACE/DAMPED-SHELTERED-WIND TOTALS + NCAA ZERO-TIER RIDGE)
 * Synced 1:1 with scraper.py & v250_core_engine.py (v250.14 — 322-game 2-Year NFL + 133-game NCAA validated core)
 *  - v332 Storm Parity: Concave precip/snow curve (-min(5.0, 1.10*effP^0.65)) + WMO storm floors (-3.2/-1.8) +
 *    wet-wind synergy + warm-rain heavyGrindEnv & heavy-storm Over gatekeeper (0% change on dry/windy games)
 *  - v331 Weather Parity: Sustained-anchored effective wind (min(5.0, 0.20 * gust excess)) + canopy/bowl
 *    shelter multipliers (SEA 0.72, MIA 0.75) + smooth -4.5 max wind drag curve (0.12*w + 0.012*w^2)
 *  - PURE OG MODULES 1–9 RESTORED: 100% Independent Fair Margin (ZERO Vegas-Spread Anchoring)
 *  - Live Roster/Injury Integration (qb_replacement_delta) + Fixed opp_rz_dvoa Sign
 *  - Strict M1–M9 Firewall in Just the Tip | Full M11–M13 Physics & Sacred Geometry in Balls Deep/DaVinci
 *  - Symmetric M9 Fair Margin Fix: True full-game play volume (62.32 NFL / 68.0 NCAA), zero-safe EPA,
 *    mismatch taper >10 pts, fixed opp_rz_dvoa sign, symmetric soft cap (zero pull-to-zero, zero bloat)
 * Core Modules 1–9 Preserved | Upgraded Guardrails & Fixed M13 Architecture:
 *  - Module 2: Hard 4.0% Quarter-Kelly Single-Bet Exposure Cap
 *  - Module 4 & 5: Unified Prop Gatekeepers (TOP Rush-Att Starvation & O-Line/RB Pass-Pro Sack-Trauma)
 *  - Module 8: Charter/Tarmac Delay Shock (I_delay) weighted to Totals/Offense (damped on side spreads)
 *  - Module 9: Red-Zone TD/Kicker Finishing (Delta_RZ_fin) + 3rd-String QB TOP Redirect (Opp TT Under)
 *  - Module 11: Full 10-Zone 0.1*Fz Ascent/Descent Matrix (Psi_elev) + Hierarchy Rule #1 (M11 > M13)
 *  - Module 13: Objective Poll/Mkt-to-EPA x Defensive Havoc, Bidirectional Suppression & Coach/QB Roster Lock
 */

const GOLDEN_RATIO_PHI = 1.6180339887;
const SACRED_PHI_OVER_PI = GOLDEN_RATIO_PHI / Math.PI; // ~0.5150362
const PI_OVER_PHI_HFA = 1.9416110252;
const GOLDEN_PLAY_SCALER = 38.5145;
const LOGISTIC_K_TIGHT = GOLDEN_RATIO_PHI / (4.0 * Math.PI); // ~0.12875903
const NFL_ML_LOGISTIC_K = 0.140; // 25-yr Empirical Brier/LogLoss Optimum (5,517 real closing NFL MLs)
const SMASH_EV_THRESHOLD = 10.0; // +10.0% EV (~57.62% Win Prob at -110)
const QUARTER_KELLY_MAX_CAP_PCT = 4.0; // Hard single-bet bankroll ceiling

// Universal DixPix 61.8% Fibonacci Net-Replacement Ratio (shared 1:1 across Football Kickers & Men's CBB)
const FOOTBALL_INJ_K_OPT_B = 1.0 / (GOLDEN_RATIO_PHI * Math.PI);                                                    // 0.196726
const FOOTBALL_INJ_K_MKT = Math.pow(SACRED_PHI_OVER_PI, 2);                                                         // 0.265262
const FOOTBALL_INJ_K_FIB = FOOTBALL_INJ_K_OPT_B + (1.0 / GOLDEN_RATIO_PHI) * (FOOTBALL_INJ_K_MKT - FOOTBALL_INJ_K_OPT_B); // 0.239084
const FOOTBALL_INJ_RUST_MULT = 1.0 / GOLDEN_RATIO_PHI;                                                              // 0.618034

function calcFootballKickerNetDelta(p3Baseline, p3Active, isReturn = false, alreadyBaked = false, statusMult = 1.0, outdoorWindCold = false) {
    if (alreadyBaked) return { spreadDelta: 0.0, totalDelta: 0.0, dp: 0.0 };
    const dp = Number(p3Active || 0) - Number(p3Baseline || 0);
    let mult = FOOTBALL_INJ_K_FIB * Number(statusMult || 1.0);
    if (isReturn && dp > 0.0) mult *= FOOTBALL_INJ_RUST_MULT;
    const spreadDelta = Number((dp * mult).toFixed(2));
    const wxMult = (outdoorWindCold && spreadDelta < 0.0) ? 1.15 : 1.0;
    const totalDelta = Number((spreadDelta * wxMult).toFixed(2));
    return { spreadDelta, totalDelta, dp: Number(dp.toFixed(2)) };
}

const FIBONACCI_TIERS = {
    TIER_1: 34, // 44.74% Core Efficiency & Market Baseline Weight
    TIER_2: 21, // 27.63% High-Leverage Variance
    TIER_3: 13, // 17.11% Tempo, Bio & 10-Zone Elevation
    TIER_4: 8,  // 10.53% Friction & Circadian Schedule
    SUM_F: 76
};

// Outdoor stadiums with substantial roof canopies / deep bowls that mute 10m open-air wind (1:1 with v250_core_engine.py v250.3)
const PARTIAL_ROOF_SHELTER = {
    SEA: 0.72, // Lumen Field: cantilevered twin canopies + steep enclosed bowl walls
    MIA: 0.75  // Hard Rock Stadium: 4-sided open-air canopy shading 92% of seating
};

const PARTIAL_ROOF_COORDS = {
    SEA: { lat: 47.60, lon: -122.33, mult: 0.72 },
    MIA: { lat: 25.96, lon: -80.24, mult: 0.75 }
};

// Severe / moderate storm WMO codes synced 1:1 with v250_core_engine.py (v250.7)
const HEAVY_STORM_WMO = new Set([65, 67, 75, 82, 86, 95, 96, 99]);
const MOD_STORM_WMO   = new Set([63, 66, 73, 81, 85]);

function isHeavyStormEnv(envPayload = {}) {
    const env = envPayload || {};
    if (env.is_dome) return false;
    if (env.heavy_storm === true) return true;
    const precip = Math.max(0.0, Number(env.precipitation || env.rain || 0.0));
    const snow = Math.max(0.0, Number(env.snowfall || 0.0));
    const wc = parseInt(env.weather_code || 0, 10);
    return (precip >= 2.3 || snow >= 1.5 || HEAVY_STORM_WMO.has(wc));
}

function getStadiumShelterMult(envPayload = {}, homeCode = "") {
    const env = envPayload || {};
    if (env.is_dome) return 0.0;
    if (env.shelter_mult !== undefined && env.shelter_mult !== null && !isNaN(Number(env.shelter_mult))) {
        const s = Number(env.shelter_mult);
        if (s > 0) return Math.max(0.50, Math.min(1.00, s));
    }
    const hc = String(homeCode || env.home_code || env.home_team || "").trim().toUpperCase();
    if (hc && PARTIAL_ROOF_SHELTER[hc] !== undefined) {
        return PARTIAL_ROOF_SHELTER[hc];
    }
    if (env.lat !== undefined && env.lon !== undefined && env.lat !== null && env.lon !== null) {
        const la = Number(env.lat);
        const lo = Number(env.lon);
        if (!isNaN(la) && !isNaN(lo)) {
            const keys = Object.keys(PARTIAL_ROOF_COORDS);
            for (let i = 0; i < keys.length; i++) {
                const c = PARTIAL_ROOF_COORDS[keys[i]];
                if (Math.abs(la - c.lat) <= 0.05 && Math.abs(lo - c.lon) <= 0.05) {
                    return c.mult;
                }
            }
        }
    }
    return 1.0;
}

function computeEffectiveWind(windMph, gustsMph = 0.0, shelterMult = 1.0) {
    const w = Math.max(0.0, Number(windMph || 0.0));
    const gRaw = (gustsMph !== undefined && gustsMph !== null && gustsMph !== "") ? Number(gustsMph) : w;
    const g = Math.max(w, isNaN(gRaw) ? w : gRaw);
    const gustAdd = Math.min(5.0, 0.20 * Math.max(0.0, g - w));
    const shRaw = (shelterMult !== undefined && shelterMult !== null) ? Number(shelterMult) : 1.0;
    const sh = Math.max(0.50, Math.min(1.00, isNaN(shRaw) ? 1.0 : shRaw));
    return Number(((w + gustAdd) * sh).toFixed(1));
}

function resolveEffectiveWind(envPayload = {}, homeCode = "") {
    const env = envPayload || {};
    if (env.is_dome) return 0.0;
    // Trust server eff_wind_mph directly when produced by v250.3+ (identified by shelter_mult field)
    if (env.shelter_mult !== undefined && env.shelter_mult !== null && env.eff_wind_mph !== undefined && env.eff_wind_mph !== null && !isNaN(Number(env.eff_wind_mph))) {
        return Number(Number(env.eff_wind_mph).toFixed(1));
    }
    const w = (env.wind_mph !== undefined && env.wind_mph !== null)
        ? Number(env.wind_mph)
        : Number(env.wind_speed_mph || 0.0);
    const g = (env.wind_gusts_mph !== undefined && env.wind_gusts_mph !== null) ? Number(env.wind_gusts_mph) : w;
    const sh = getStadiumShelterMult(env, homeCode);
    return computeEffectiveWind(w, g, sh);
}

// ==========================================
// MODULE 1: IMPLIED BREAK-EVEN & VIG-FREE PROBABILITY (UNTOUCHED)
// ==========================================
function calcImpliedProbability(americanOdds) {
    if (americanOdds < 0) {
        return Math.abs(americanOdds) / (Math.abs(americanOdds) + 100);
    } else {
        return 100 / (americanOdds + 100);
    }
}

function calcVigFreeProbability(oddsA, oddsB) {
    const probA = calcImpliedProbability(oddsA);
    const probB = calcImpliedProbability(oddsB);
    const trueProbA = probA / (probA + probB);
    const trueProbB = probB / (probA + probB);
    return { impliedA: probA, impliedB: probB, trueProbA, trueProbB };
}

// ==========================================
// MODULE 2: EXPECTED VALUE & QUARTER-KELLY SIZING (PURE OG — UNTOUCHED)
// ==========================================
function americanToDecimal(americanOdds) {
    if (americanOdds > 0) {
        return (americanOdds / 100) + 1;
    } else {
        return (100 / Math.abs(americanOdds)) + 1;
    }
}

function calcExpectedValueAndKelly(modelProb, americanOdds) {
    const decimalOdds = americanToDecimal(americanOdds);
    const b = decimalOdds - 1;
    const expectedValue = (modelProb * b) - (1 - modelProb);
    const fullKelly = b > 0 ? ((modelProb * b) - (1 - modelProb)) / b : 0;
    const rawQuarterKellyPct = fullKelly > 0 ? (fullKelly * 0.25 * 100) : 0;

    const isKellyCapped = rawQuarterKellyPct > QUARTER_KELLY_MAX_CAP_PCT;
    const cappedQuarterKellyPct = isKellyCapped ? QUARTER_KELLY_MAX_CAP_PCT : rawQuarterKellyPct;

    return {
        evPercentage: expectedValue * 100,
        quarterKellyStakePct: cappedQuarterKellyPct,
        rawQuarterKellyPct: rawQuarterKellyPct,
        isKellyCapped: isKellyCapped
    };
}

// ==========================================
// MODULE 3: SPREAD POINT-BUY / SELL MARGINAL EFFICIENCY RATIO (UNTOUCHED)
// ==========================================
function calcSpreadMER(baseTrueProb, altTrueProb, baseOdds, altOdds) {
    const baseImplied = calcImpliedProbability(baseOdds);
    const altImplied = calcImpliedProbability(altOdds);
    const trueProbGain = altTrueProb - baseTrueProb;
    const juiceTax = altImplied - baseImplied;
    if (juiceTax === 0) return { merRatio: 0, isApproved: false };
    const mer = trueProbGain / juiceTax;
    return { merRatio: mer, isApproved: mer > 1.15 };
}

// ==========================================
// MODULE 4: DISCRETE COUNT PROPS (POISSON & NEGATIVE BINOMIAL — CORE UNTOUCHED)
// ==========================================
function factorial(n) {
    if (n <= 1) return 1;
    let res = 1;
    for (let i = 2; i <= n; i++) res *= i;
    return res;
}

function logGamma(z) {
    const g = 7;
    const p = [
        0.99999999999980993, 676.5203681218851, -1259.1392167224028,
        771.32342877765313, -176.61502916214059, 12.507343278686905,
        -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7
    ];
    if (z < 0.5) {
        return Math.log(Math.PI / Math.sin(Math.PI * z)) - logGamma(1 - z);
    }
    z -= 1;
    let x = p[0];
    for (let i = 1; i < g + 2; i++) x += p[i] / (z + i);
    const t = z + g + 0.5;
    return 0.5 * Math.log(2 * Math.PI) + (z + 0.5) * Math.log(t) - t + Math.log(x);
}

function calcPoissonPMF(lambda, k) {
    if (lambda <= 0 || k < 0) return 0;
    return (Math.pow(lambda, k) * Math.exp(-lambda)) / factorial(k);
}

function calcPoissonOverProb(lambda, thresholdLine) {
    const minK = Math.floor(thresholdLine) + 1;
    let cdf = 0;
    for (let k = 0; k < minK; k++) cdf += calcPoissonPMF(lambda, k);
    return Math.max(0, Math.min(1, 1 - cdf));
}

function calcNegBinPMF(mu, r, x) {
    if (mu <= 0 || r <= 0 || x < 0) return 0;
    const logComb = logGamma(x + r) - logGamma(x + 1) - logGamma(r);
    const probTerm = r * Math.log(r / (r + mu)) + x * Math.log(mu / (r + mu));
    return Math.exp(logComb + probTerm);
}

function calcNegBinOverProb(mu, r, thresholdLine) {
    const minX = Math.floor(thresholdLine) + 1;
    let cdf = 0;
    for (let x = 0; x < minX; x++) cdf += calcNegBinPMF(mu, r, x);
    return Math.max(0, Math.min(1, 1 - cdf));
}

// ==========================================
// MODULE 5: CONTINUOUS YARDAGE PROPS (GAMMA SURVIVAL — CORE UNTOUCHED)
// ==========================================
function lowerIncompleteGammaRatio(alpha, x) {
    if (x <= 0) return 0;
    const eps = 1e-10;
    const maxIter = 200;
    if (x < alpha + 1) {
        let ap = alpha;
        let sum = 1.0 / alpha;
        let del = sum;
        for (let n = 1; n <= maxIter; n++) {
            ap += 1;
            del *= x / ap;
            sum += del;
            if (Math.abs(del) < Math.abs(sum) * eps) {
                return sum * Math.exp(-x + alpha * Math.log(x) - logGamma(alpha));
            }
        }
    } else {
        let b = x + 1 - alpha;
        let c = 1 / 1e-30;
        let d = 1 / b;
        let h = d;
        for (let i = 1; i <= maxIter; i++) {
            const an = -i * (i - alpha);
            b += 2;
            d = an * d + b;
            if (Math.abs(d) < 1e-30) d = 1e-30;
            c = b + an / c;
            if (Math.abs(c) < 1e-30) c = 1e-30;
            d = 1 / d;
            const del = d * c;
            h *= del;
            if (Math.abs(del - 1.0) < eps) break;
        }
        const upperQ = h * Math.exp(-x + alpha * Math.log(x) - logGamma(alpha));
        return 1.0 - upperQ;
    }
    return 0.5;
}

function calcGammaSurvivalProb(meanMu, varianceSigma2, milestoneLine) {
    if (meanMu <= 0 || varianceSigma2 <= 0) return { alpha: 0, beta: 0, trueOverProb: 0.5, trueUnderProb: 0.5 };
    if (milestoneLine <= 0) return { alpha: 0, beta: 0, trueOverProb: 1, trueUnderProb: 0 };
    const alpha = Math.pow(meanMu, 2) / varianceSigma2;
    const beta = varianceSigma2 / meanMu;
    const scaledX = milestoneLine / beta;
    const cdf = lowerIncompleteGammaRatio(alpha, scaledX);
    const survivalProb = Math.max(0, Math.min(1, 1.0 - cdf));
    return { alpha, beta, trueOverProb: survivalProb, trueUnderProb: 1.0 - survivalProb };
}

// ==========================================
// MODULE 6: PROP ALT-LINE ARBITRAGE EFFICIENCY (UNTOUCHED)
// ==========================================
function calcPropAltMER(baseTrueProb, altTrueProb, baseOdds, altOdds) {
    const baseBE = calcImpliedProbability(baseOdds);
    const altBE = calcImpliedProbability(altOdds);
    const deltaTrueProb = Math.abs(altTrueProb - baseTrueProb);
    const deltaBE = Math.abs(altBE - baseBE);
    if (deltaBE === 0) return { merProp: 0, isAuthorized: false };
    const merProp = deltaTrueProb / deltaBE;
    return { deltaTrueProb, deltaBreakEven: deltaBE, merProp, isAuthorized: merProp > 1.15 };
}

// ==========================================
// MODULE 7: BAROMETRIC AIR DENSITY & BALLISTIC DRAG (v331 SHELTERED EFFECTIVE WIND)
// ==========================================
function stdStationPressureHpa(elevM = 0) {
    const h = Math.max(0, Number(elevM || 0));
    return Number((1013.25 * Math.pow(1.0 - (2.25577e-5 * h), 5.25588)).toFixed(2));
}

function calcBarometricBallistics(envPayload) {
    const env = envPayload || {};
    if (env.is_dome) {
        return {
            airDensityRho: 1.204,
            dragForceFd: 0,
            fgRangeShiftYards: 1.15,
            deepPassShiftYards: 0.75,
            passGameModifierYards: 2.52,
            effectiveWindMph: 0.0,
            shelterMult: 0.0
        };
    }
    const Rd = 287.058, Rv = 461.495, rho0 = 1.225;
    const T = env.temp_kelvin !== undefined
        ? env.temp_kelvin
        : (env.temperature_f !== undefined ? ((env.temperature_f - 32) * 5 / 9) + 273.15 : 288.15);

    const elevM = Math.max(0, Number(env.elevation_m || 0));
    const stdP = stdStationPressureHpa(elevM);
    let pHpa = (env.pressure_hpa !== undefined && env.pressure_hpa !== null && !isNaN(Number(env.pressure_hpa)))
        ? Number(env.pressure_hpa)
        : stdP;
    // Guard against sea-level MSL pressure leaks (1013.25 hPa) at elevated outdoor stadiums (>=250m)
    if (elevM >= 250 && (Math.abs(pHpa - 1013.25) < 0.15 || pHpa > (stdP + 60.0))) {
        pHpa = stdP;
    }
    const pTotalPa = pHpa * 100;
    const pvPa = (env.vapor_pressure || 10.0) * 100;
    const pdPa = Math.max(0, pTotalPa - pvPa);
    const rho = (pdPa / (Rd * T)) + (pvPa / (Rv * T));

    const vRel = 27.0, Cd = 0.055, areaCross = 0.024;
    const dragForceFd = 0.5 * rho * Math.pow(vRel, 2) * Cd * areaCross;

    const shelterMult = getStadiumShelterMult(env);
    const windSpeed = resolveEffectiveWind(env);
    const windType = env.wind_direction_head_cross || "cross";
    let wHead = 0, wCross = 0;
    if (windType === "head") wHead = windSpeed;
    else if (windType === "tail") wHead = -windSpeed;
    else wCross = windSpeed;

    const fgRangeShift = -0.45 * ((rho - rho0) / 0.01) - (0.38 * wHead) - (0.22 * Math.abs(wCross));
    const deepPassShift = fgRangeShift * 0.65;
    const passGameMod = -1.20 * ((rho - rho0) / 0.01) - (Math.max(0, windSpeed - 10) * 1.50);

    return {
        airDensityRho: Number(rho.toFixed(4)),
        dragForceFd: Number(dragForceFd.toFixed(4)),
        fgRangeShiftYards: Number(fgRangeShift.toFixed(2)),
        deepPassShiftYards: Number(deepPassShift.toFixed(2)),
        passGameModifierYards: Number(passGameMod.toFixed(2)),
        effectiveWindMph: windSpeed,
        shelterMult: shelterMult
    };
}

// ==========================================
// MODULE 8: CIRCADIAN FATIGUE & REST STRAIN (PURE OG — UNTOUCHED)
// ==========================================
function calcCircadianStrain(circPayload, kickoffLocalHour) {
    const tzShift = circPayload.away_tz_shift || 0;
    const absTz = Math.abs(tzShift);
    const omegaDir = tzShift > 0 ? 1.35 : (tzShift < 0 ? 0.85 : 1.0);
    const travelMiles = circPayload.away_travel_miles || 0;
    const restDelta = circPayload.rest_differential_days || 0;
    const mnfShortFlag = circPayload.short_week_flag ? (restDelta > 0 ? 0.50 : 0.25) : 0.0;
    const dAccl = circPayload.acclimation_days || 1;

    const bodyClockKickoff = (kickoffLocalHour || 13) - tzShift;
    const troughPenalty = absTz > 0 ? Math.max(0, 13 - bodyClockKickoff) : 0;

    const alpha = 0.45, gamma = 0.35, beta = 0.30;
    const phiCirc = alpha * (absTz * omegaDir * Math.exp(-gamma * dAccl)) + (beta * troughPenalty);
    const csi = (0.40 * absTz * omegaDir) + (0.35 * (travelMiles / 1000)) - (0.50 * restDelta) + mnfShortFlag;

    return {
        phiCircadianPenalty: Number(phiCirc.toFixed(3)),
        circadianStrainIndex: Number(csi.toFixed(3)),
        bodyClockKickoffHour: bodyClockKickoff,
        absTzShift: absTz,
        charterDelayShock: 0.0,
        delaySideDampedPts: 0.0,
        delayTotalDragPts: 0.0
    };
}

// MODULE 11.2: 10-ZONE 0.1*Fz FIBONACCI ELEVATION MATRIX (PSI_ELEV) + SYMMETRIC NEUTRAL-SITE PHYSICS + M11 > M13 OVERRIDE
function calcTenZoneElevationMatrix(envPayload, circPayload = {}, mode = "tip", intensitySlider = 0.0, isNeutralSite = null) {
    const env = envPayload || {};
    const circ = circPayload || {};
    const hVenueM = Number(env.elevation_m || 0);
    const hAwayM = (circ.away_elev_m !== undefined && circ.away_elev_m !== null) ? Number(circ.away_elev_m) : 150;
    const isNeutral = (isNeutralSite !== null && isNeutralSite !== undefined)
        ? Boolean(isNeutralSite)
        : Boolean(circ.neutral_site || env.neutral_site);
    const hHomeM = (circ.home_elev_m !== undefined && circ.home_elev_m !== null)
        ? Number(circ.home_elev_m)
        : (isNeutral ? 150 : hVenueM);

    const venueElevFeet = hVenueM * 3.28084;
    const awayElevFeet = hAwayM * 3.28084;
    const homeElevFeet = hHomeM * 3.28084;
    const awayDeltaFeet = (hVenueM - hAwayM) * 3.28084;
    const homeDeltaFeet = isNeutral ? ((hVenueM - hHomeM) * 3.28084) : 0.0;
    const restDelta = (circ.rest_differential_days !== undefined) ? Number(circ.rest_differential_days) : 0;

    const zones = [
        { maxFt: 100,   wz: 0.1, ascPt: -0.03, descPt: -0.01 },
        { maxFt: 200,   wz: 0.2, ascPt: -0.06, descPt: -0.02 },
        { maxFt: 300,   wz: 0.3, ascPt: -0.10, descPt: -0.03 },
        { maxFt: 500,   wz: 0.5, ascPt: -0.16, descPt: -0.05 },
        { maxFt: 800,   wz: 0.8, ascPt: -0.26, descPt: -0.09 },
        { maxFt: 1300,  wz: 1.3, ascPt: -0.42, descPt: -0.14 },
        { maxFt: 2100,  wz: 2.1, ascPt: -0.68, descPt: -0.23 },
        { maxFt: 3400,  wz: 3.4, ascPt: -1.10, descPt: -0.37 },
        { maxFt: 5500,  wz: 5.5, ascPt: -1.78, descPt: -0.60 },
        { maxFt: 99999, wz: 8.9, ascPt: -2.88, descPt: -0.97 }
    ];

    function lookupZone(absFt) {
        for (let i = 0; i < zones.length; i++) {
            if (absFt <= zones[i].maxFt) return { zone: zones[i], index: i + 1 };
        }
        return { zone: zones[zones.length - 1], index: zones.length };
    }

    // Mode Firewall: 0.0 in "tip", 1.0 in "balls_deep", continuous slider scaling in "davinci"
    const modeScale = (mode === "tip")
        ? 0.0
        : (mode === "balls_deep"
            ? 1.0
            : Math.max(0.15, 1.0 + (intensitySlider * (FIBONACCI_TIERS.TIER_3 / FIBONACCI_TIERS.SUM_F))));

    if (!isNeutral) {
        const deltaHFeet = awayDeltaFeet;
        const zObj = lookupZone(Math.abs(deltaHFeet));
        const activeZone = zObj.zone;
        const zoneIndex = zObj.index;
        const isAscent = deltaHFeet >= 0;
        const qCurve = isAscent ? [0.382, 0.618, 1.618, 1.618] : [1.618, 1.000, 0.618, 0.382];
        const rawBasePt = isAscent ? activeZone.ascPt : activeZone.descPt;

        // Report-Calibrated High-Altitude Ascent Amplification (Zone 7+ or 6000+ ft mountain venues like Laramie/Air Force)
        const highAltMult = (isAscent && zoneIndex >= 7)
            ? (venueElevFeet >= 6000 ? GOLDEN_RATIO_PHI : 1.382)
            : 1.0;
        const baseNetPt = rawBasePt * highAltMult;
        const psiElevPts = Number((baseNetPt * modeScale).toFixed(3));
        const rawPsiElevPts = Number(baseNetPt.toFixed(3));

        const hypoxicOverrideM13 = Boolean(isAscent && restDelta <= 0 && (zoneIndex >= 7 || (venueElevFeet >= 6000 && deltaHFeet >= 1000)));
        let elevationTotalDragPts = 0.0;
        if (isAscent && zoneIndex >= 7) {
            elevationTotalDragPts = Number(Math.max(-3.8, -(0.70 * activeZone.wz) - (venueElevFeet >= 6500 ? 0.85 : 0.0)).toFixed(2));
        } else if (isAscent && venueElevFeet >= 5000 && deltaHFeet >= 500) {
            elevationTotalDragPts = Number((-0.55 * activeZone.wz).toFixed(2));
        }

        return {
            zoneNumber: zoneIndex,
            spreadZoneNumber: zoneIndex,
            wzWeight: activeZone.wz,
            deltaFeet: Math.round(deltaHFeet),
            awayDeltaFeet: Math.round(awayDeltaFeet),
            homeDeltaFeet: 0,
            venueElevFeet: Math.round(venueElevFeet),
            awayElevFeet: Math.round(awayElevFeet),
            homeElevFeet: Math.round(venueElevFeet),
            bothClimbing: false,
            direction: isAscent ? "ASCENT" : "DESCENT",
            qCurve,
            psiElevPts,
            rawPsiElevPts,
            hypoxicOverrideM13,
            hypoxicHomeOverrideM13: false,
            elevationTotalDragPts
        };
    }

    // Neutral-site symmetric M11 physics (1:1 with v250_core_engine.py v250.14):
    //   - Spread impact uses net climb differential (awayClimb - homeClimb) — NEVER zeroes out mountain vs sea-level bowls!
    //   - Total & 4Q stamina drag use max(awayClimb, homeClimb) so dual-climb neutral bowls (e.g. Sun Bowl 3,901 ft) keep 4Q hypoxia drag!
    const awayClimb = Math.max(0.0, awayDeltaFeet);
    const homeClimb = Math.max(0.0, homeDeltaFeet);
    const maxClimb = Math.max(awayClimb, homeClimb);
    const bothClimbing = Boolean(awayClimb >= 1300.0 && homeClimb >= 1300.0);

    let spreadDeltaFeet, spObj, climbObj, baseNetPt;
    if (maxClimb > 0.0) {
        spreadDeltaFeet = awayClimb - homeClimb;
        spObj = lookupZone(Math.abs(spreadDeltaFeet));
        const spMult = (spObj.index >= 7) ? (venueElevFeet >= 6000 ? GOLDEN_RATIO_PHI : 1.382) : 1.0;
        const magPt = spObj.zone.ascPt * spMult;
        baseNetPt = (spreadDeltaFeet >= 0.0) ? magPt : -magPt;
        climbObj = lookupZone(maxClimb);
    } else {
        spreadDeltaFeet = awayDeltaFeet - homeDeltaFeet;
        spObj = lookupZone(Math.abs(spreadDeltaFeet));
        baseNetPt = (spreadDeltaFeet <= 0.0) ? spObj.zone.descPt : -spObj.zone.descPt;
        climbObj = spObj;
    }

    const activeObj = (maxClimb > 0.0) ? climbObj : spObj;
    const isAscent = maxClimb > 0.0;
    const qCurve = isAscent ? [0.382, 0.618, 1.618, 1.618] : [1.618, 1.000, 0.618, 0.382];
    const psiElevPts = Number((baseNetPt * modeScale).toFixed(3));
    const rawPsiElevPts = Number(baseNetPt.toFixed(3));

    const hypoxicOverrideM13 = Boolean(spreadDeltaFeet >= 1300.0 && restDelta <= 0 && (spObj.index >= 7 || (venueElevFeet >= 6000 && spreadDeltaFeet >= 1000)));
    const hypoxicHomeOverrideM13 = Boolean(spreadDeltaFeet <= -1300.0 && restDelta >= 0 && (spObj.index >= 7 || (venueElevFeet >= 6000 && Math.abs(spreadDeltaFeet) >= 1000)));

    let elevationTotalDragPts = 0.0;
    if (maxClimb > 0.0 && climbObj.index >= 7) {
        elevationTotalDragPts = Number(Math.max(-3.8, -(0.70 * climbObj.zone.wz) - (venueElevFeet >= 6500 ? 0.85 : 0.0)).toFixed(2));
    } else if (maxClimb >= 500.0 && venueElevFeet >= 5000) {
        elevationTotalDragPts = Number((-0.55 * climbObj.zone.wz).toFixed(2));
    }

    return {
        zoneNumber: activeObj.index,
        spreadZoneNumber: spObj.index,
        wzWeight: activeObj.zone.wz,
        deltaFeet: Math.round(spreadDeltaFeet),
        awayDeltaFeet: Math.round(awayDeltaFeet),
        homeDeltaFeet: Math.round(homeDeltaFeet),
        venueElevFeet: Math.round(venueElevFeet),
        awayElevFeet: Math.round(awayElevFeet),
        homeElevFeet: Math.round(homeElevFeet),
        bothClimbing,
        direction: bothClimbing ? "DUAL ASCENT" : (isAscent ? "ASCENT" : "DESCENT"),
        qCurve,
        psiElevPts,
        rawPsiElevPts,
        hypoxicOverrideM13,
        hypoxicHomeOverrideM13,
        elevationTotalDragPts
    };
}
// ==========================================
// MODULE 13: FIXED SACRED GEOMETRY "RISE TO THE OCCASION" & INVERSE FAVORITE TRAP (M_RISE)
// Objective Poll/Market-to-EPA Divergence x Defensive Havoc + Coach/QB Lock + M11 > M13 Override
// ==========================================
function calcSacredGeometryRise(gameData, vegasHomeSpread = 0, rawHomeSpread = 0, elevMatrix = null, league = "NFL") {
    const home = (gameData.team_telemetry && gameData.team_telemetry.home) || {};
    const away = (gameData.team_telemetry && gameData.team_telemetry.away) || {};

    const homeIsUnderdog = vegasHomeSpread > 0;
    const dogTel = homeIsUnderdog ? home : away;
    const favTel = homeIsUnderdog ? away : home;

    // 1. Objective Poll/Market-to-EPA Efficiency Divergence (N_scale = 25 NCAA / 16 NFL)
    const nScale = (league === "NCAA") ? 25.0 : 16.0;
    let normDivergence = 0;
    const favPollOrMktRank = (favTel.poll_rank !== undefined && favTel.poll_rank !== null)
        ? Number(favTel.poll_rank)
        : ((favTel.market_rank !== undefined && favTel.market_rank !== null) ? Number(favTel.market_rank) : null);

    const dogStreak = Number(dogTel.active_win_streak || 0);
    const favStreak = Number(favTel.active_win_streak || 0);

    if (favTel.epa_rank !== undefined && favTel.epa_rank !== null && favPollOrMktRank !== null) {
        normDivergence = Math.max(-1.35, Math.min(1.35, (Number(favTel.epa_rank) - favPollOrMktRank) / nScale));
    } else {
        // Report-Calibrated Unranked / NFL Momentum & Home-Dog Spot (zero double-counting of FPI spread gap)
        const streakDiff = Math.max(-4, Math.min(5, dogStreak - favStreak));
        normDivergence = Math.max(-1.10, Math.min(1.35, (0.22 * streakDiff) + (homeIsUnderdog ? 0.35 : 0.0)));
    }

    // 2. Objective Underdog Defensive Havoc Multiplier (Havoc_def,dog / Havoc_league)
    const havocLeague = (league === "NCAA") ? 0.162 : 0.148;
    let dogHavocRatio = 1.0;
    if (dogTel.def_havoc_rate !== undefined && dogTel.def_havoc_rate !== null) {
        dogHavocRatio = Math.max(0.55, Math.min(1.45, Number(dogTel.def_havoc_rate) / havocLeague));
    } else {
        dogHavocRatio = Math.max(
            0.75,
            Math.min(1.35, 1.0 - (dogTel.opp_rz_dvoa || 0) + (((dogTel.closing_rank_pct || 0.5) - 0.5) * 0.45))
        );
    }

    // Passive Dog Filter: Suppress fake spoiler boosts for passive / traded-away-defense underdogs
    const passiveDogDampener = (dogHavocRatio < 0.85 && normDivergence > 0 && dogStreak < 3) ? 0.35 : 1.0;

    // 3. Venue & Schedule Spot Scalar (I_venue/spot: 1.25x primetime/night, 1.382x lookahead/hangover)
    let spotScalar = 1.0;
    if (gameData.spot_scalar !== undefined) {
        spotScalar = Number(gameData.spot_scalar);
    } else if (gameData.lookahead_trap || gameData.hangover_spot) {
        spotScalar = 1.382;
    } else if (gameData.is_primetime || gameData.is_night_game || Number(gameData.kickoff_local_hour || 13) >= 19) {
        spotScalar = 1.25;
    }

    let deltaContext = Math.max(-1.618, Math.min(1.618, normDivergence * dogHavocRatio * passiveDogDampener * spotScalar));

    // 4. Live Coach / QB Roster-Sync Lock
    let coachSyncBlocked = false;
    if (dogTel.coach_roster_verified === false || dogTel.hc_changed === true || gameData.stale_coach_tag === true) {
        if (deltaContext > 0) {
            deltaContext = 0.0;
            coachSyncBlocked = true;
        }
    }

    // 5. Hierarchy Rule #1 (Physiology Beats Emotion — M11 > M13)
    let m11OverrideApplied = false;
    const dogUnilateralHypoxia = Boolean(
        elevMatrix && (
            (!homeIsUnderdog && elevMatrix.hypoxicOverrideM13) ||
            (homeIsUnderdog && elevMatrix.hypoxicHomeOverrideM13)
        )
    );
    if (dogUnilateralHypoxia && deltaContext > 0) {
        deltaContext = 0.0;
        m11OverrideApplied = true;
    }

    // 6. Sacred Geometry Bidirectional Multiplier: M_rise = 1.0 +/- (phi/pi) * (Fn/76) * deltaContext
    const Fn = Math.abs(vegasHomeSpread) <= 7.5 ? FIBONACCI_TIERS.TIER_1 : FIBONACCI_TIERS.TIER_2;
    const mRiseDelta = SACRED_PHI_OVER_PI * (Fn / FIBONACCI_TIERS.SUM_F) * deltaContext;

    const mRiseDog = 1.0 + mRiseDelta;
    const mRiseFav = 1.0 - mRiseDelta;

    const propMeanMultDog = Number((1.0 + (0.382 * mRiseDelta)).toFixed(4));
    const propMeanMultFav = Number((1.0 - (0.382 * mRiseDelta)).toFixed(4));
    const tdLambdaMultDog = Number(mRiseDog.toFixed(4));
    const tdLambdaMultFav = Number(mRiseFav.toFixed(4));

    // Soft-bounded M13 spread adjustment (only active in Balls Deep / DaVinci)
    const riseHomeSpreadAdj = (homeIsUnderdog ? -1 : 1) * (mRiseDelta * 3.5);

    return {
        mRiseMultiplier: Number(mRiseDog.toFixed(4)),
        mRiseDog: Number(mRiseDog.toFixed(4)),
        mRiseFav: Number(mRiseFav.toFixed(4)),
        mRiseSignedHomeDelta: Number((homeIsUnderdog ? mRiseDelta : -mRiseDelta).toFixed(4)),
        deltaContext: Number(deltaContext.toFixed(3)),
        dogHavocRatio: Number(dogHavocRatio.toFixed(3)),
        riseHomeSpreadAdj: Number(riseHomeSpreadAdj.toFixed(2)),
        propMeanMultDog,
        propMeanMultFav,
        tdLambdaMultDog,
        tdLambdaMultFav,
        m11OverrideApplied,
        coachSyncBlocked
    };
}

// ==========================================
// MODULE 9: PURE OG FULL-GAME FAIR MARGIN (100% INDEPENDENT OF VEGAS LINE)
// ==========================================
function calcFullGameFairMargin(gameData, phiCirc, psiCoupled11_12 = 0, mode = "tip", vegasHomeSpread = null, psiElev = 0, elevMatrix = null, intensitySlider = 0.0) {
    const hfaBase = gameData.hfa_base !== undefined ? gameData.hfa_base : PI_OVER_PHI_HFA;
    const home = (gameData.team_telemetry && gameData.team_telemetry.home) || {};
    const away = (gameData.team_telemetry && gameData.team_telemetry.away) || {};
    const league = gameData.league || "NFL";

    const homeEpa = Number(home.net_epa_per_play || 0);
    const awayEpa = Number(away.net_epa_per_play || 0);
    const epaDiff = awayEpa - homeEpa;
    const deltaTOReg = (away.turnover_reg_delta || 0) - (home.turnover_reg_delta || 0);

    // Back-to-Our-Roots ΔQB-ONLY Injury Filter (Zero non-QB IR double-counting!)
    const awayQbDelta = getVerifiedQbDelta(away);
    const homeQbDelta = getVerifiedQbDelta(home);
    const injurySpreadDiff = awayQbDelta - homeQbDelta;

    // Module 9 Red-Zone TD Finishing & Road Kicker Reliability Coefficient (Delta_RZ_fin)
    // Fixed Sign: negative opp_rz_dvoa = stronger defense (good home RZ defense moves home spread negative)
    let deltaRzFin = ((home.opp_rz_dvoa || 0) - (away.opp_rz_dvoa || 0)) * 4.0;
    if (away.rz_td_pct_off !== undefined && home.rz_td_pct_def !== undefined) {
        const nRzProj = Number(away.rz_trips_proj || 3.2);
        const fgAcc = (away.fg_pct_u45 !== undefined) ? Number(away.fg_pct_u45) : 0.84;
        const fgBaseline = (league === "NCAA") ? 0.82 : 0.88;
        const awayRzScore = nRzProj * ((4.0 * (Number(away.rz_td_pct_off) - Number(home.rz_td_pct_def))) + (3.0 * (fgAcc - fgBaseline)));
        const homeRzScore = (home.rz_td_pct_off !== undefined && away.rz_td_pct_def !== undefined)
            ? Number(home.rz_trips_proj || 3.2) * (4.0 * (Number(home.rz_td_pct_off) - Number(away.rz_td_pct_def)))
            : 0;
        deltaRzFin = Math.max(-2.8, Math.min(2.8, awayRzScore - homeRzScore));
    }

    // Hierarchy Rule #2: 3rd-String QB Time-of-Possession Feedback Loop
    const homeIsThirdString = Boolean((home.qb_depth && home.qb_depth >= 3) || home.is_third_string_qb);
    const awayIsThirdString = Boolean((away.qb_depth && away.qb_depth >= 3) || away.is_third_string_qb);
    const thirdStringQbAlert = Boolean(
        (homeIsThirdString && awayEpa >= 0.0) ||
        (awayIsThirdString && homeEpa >= 0.0)
    );
    const thirdStringTeam = homeIsThirdString ? (gameData.home_team || "HOME") : (awayIsThirdString ? (gameData.away_team || "AWAY") : null);

    // v331 LOCKED PURE-FOOTBALL CORE FAIR SPREAD (1:1 parity with scraper.py v250.4 & v250_core_engine.py v250.3)
    // Uses locked v250_model.fair_home_sp (NFL Position-Unit Matchups + Rest + Wind Compression | NCAA Zero-Tier Ridge)
    // when present in data.json, falling back cleanly to the legacy EPA formula for archived pre-v250 ledger replays.
    const epaPoints = GOLDEN_PLAY_SCALER * epaDiff;
    const dampedToReg = 0.50 * deltaTOReg;
    const awayOlPen = away.lt_or_rb_pass_pro_out ? -0.50 : 0.0;
    const homeOlPen = home.lt_or_rb_pass_pro_out ? -0.50 : 0.0;
    const olSpreadDiff = awayOlPen - homeOlPen;
    const kickerSpreadDiff = Number(away.kicker_delta_pts || 0) - Number(home.kicker_delta_pts || 0);
    const legacyTipHomeSpread = epaPoints + dampedToReg + injurySpreadDiff + kickerSpreadDiff + olSpreadDiff - hfaBase - phiCirc;
    const v250FairHome = (gameData && gameData.v250_model && gameData.v250_model.fair_home_sp !== undefined && gameData.v250_model.fair_home_sp !== null)
        ? Number(gameData.v250_model.fair_home_sp)
        : ((home && home.v250_fair_home_spread !== undefined && home.v250_fair_home_spread !== null)
            ? Number(home.v250_fair_home_spread)
            : null);
    const pureOgTipHomeSpread = (v250FairHome !== null && !isNaN(v250FairHome)) ? v250FairHome : legacyTipHomeSpread;

    // Strict Mode Firewall: "tip" returns PURE OG M1–M9 untouched
    const activePsi = (mode === "tip") ? 0 : psiCoupled11_12;
    const activeElev = (mode === "tip") ? 0 : psiElev;

    let m13 = {
        mRiseMultiplier: 1.0,
        mRiseDog: 1.0,
        mRiseFav: 1.0,
        mRiseSignedHomeDelta: 0.0,
        deltaContext: 0.0,
        dogHavocRatio: 1.0,
        riseHomeSpreadAdj: 0.0,
        m11OverrideApplied: false,
        coachSyncBlocked: false
    };

    const hasVegasRef = (vegasHomeSpread !== null && vegasHomeSpread !== undefined && !isNaN(vegasHomeSpread));
    const refVegas = hasVegasRef ? Number(vegasHomeSpread) : pureOgTipHomeSpread;

    m13 = calcSacredGeometryRise(gameData, refVegas, pureOgTipHomeSpread, elevMatrix, league);
    const m13FlowScale = (mode === "davinci")
        ? Math.max(0.0, 1.0 + (intensitySlider * (FIBONACCI_TIERS.TIER_2 / FIBONACCI_TIERS.SUM_F)))
        : 1.0;
    const activeRiseAdj = (mode === "tip") ? 0.0 : (m13.riseHomeSpreadAdj * m13FlowScale);

    // Final Fair Spread:
    //  - "tip": 100% Pure Untouched OG M1–M9
    //  - "balls_deep" / "davinci": Pure Additive M11–M13 + ΔQB Enhancement on top of OG Tip (ZERO Vegas anchoring, NEVER overrules Tip!)
    let fairHomeSpread = pureOgTipHomeSpread;
    if (mode !== "tip") {
        // v325: Verified QB injury shock now lives cleanly in Tip (zero double-counting in Balls Deep!)
        const isHypoxicHome = Boolean(elevMatrix && elevMatrix.hypoxicOverrideM13);
        const effPsi = activePsi * ((isHypoxicHome && activePsi > 0) ? 0.25 : 0.65);
        const rawOverlay = effPsi + activeElev + activeRiseAdj;
        const cappedOverlay = Math.max(-3.5, Math.min(3.5, rawOverlay));
        let candidateBd = pureOgTipHomeSpread + cappedOverlay;

        // STRICT NO-OVERRULE GUARDRAIL: Balls Deep enhances or tempers Just the Tip — NEVER flips across Vegas onto the opposite team!
        const tipEdge = pureOgTipHomeSpread - refVegas;
        if (hasVegasRef && tipEdge !== 0) {
            const bdEdge = candidateBd - refVegas;
            if (Math.sign(bdEdge) !== Math.sign(tipEdge)) {
                candidateBd = refVegas + (Math.sign(tipEdge) * Math.min(0.25, Math.abs(tipEdge)));
            }
        }
        fairHomeSpread = candidateBd;
    }

    // DaVinci Continuous Flow Spread Escalator
    if (mode === "davinci" && intensitySlider !== 0) {
        const edgeVsVegas = fairHomeSpread - refVegas;
        const flowDir = edgeVsVegas !== 0 ? Math.sign(edgeVsVegas) : -1;
        const davinciSpreadFlow = flowDir * intensitySlider * (FIBONACCI_TIERS.TIER_2 / FIBONACCI_TIERS.SUM_F) * GOLDEN_RATIO_PHI * 1.85;
        fairHomeSpread += davinciSpreadFlow;
    }

    return {
        fairHomeSpread: Number(fairHomeSpread.toFixed(2)),
        rawTelemetrySpread: Number(pureOgTipHomeSpread.toFixed(2)),
        epaContribution: Number(epaPoints.toFixed(2)),
        deltaRzFin: Number(deltaRzFin.toFixed(2)),
        injurySpreadDiff: Number(injurySpreadDiff.toFixed(2)),
        activeCoupledOverlay: Number(activePsi.toFixed(3)),
        mRiseMultiplier: m13.mRiseMultiplier,
        m13Details: m13,
        thirdStringQbAlert,
        thirdStringTeam
    };
}

// ==========================================
// UNIFIED PROP & TOTAL GATEKEEPERS (FIXES #1, #3 & #4)
// Enforces M4 TOP Rush-Att Starvation, M5 O-Line/RB Sack-Trauma, M9 3rd-String QB Loop & M11 Zone 8-10 Cap
// ==========================================
function evaluatePropGatekeepers(prop, gameContext = {}) {
    const market = (prop.market_type || "").toLowerCase();
    const label = (prop.player || "").toLowerCase();
    const baseMu = Number(prop.projected_mean_mu || prop.base_line || 0);
    const vegasTeamSpread = Number(prop.team_spread !== undefined ? prop.team_spread : (gameContext.playerTeamSpread || 0));
    const isRoadPlayer = Boolean(prop.is_away_player || gameContext.isRoadPlayer);
    const elevMatrix = gameContext.elevMatrix || null;

    const flags = [];
    let blocked = false;
    let action = "ALLOW";
    let adjustedMu = baseMu;

    // 1. Module 4 Gatekeeper: Time-of-Possession Rush-Attempt Starvation on >= 10-pt Underdogs
    const isRushAttProp = (
        market.includes("rush_att") || market.includes("carries") ||
        label.includes("rush att") || label.includes("carries")
    );
    if (isRushAttProp && vegasTeamSpread >= 10.0) {
        blocked = true;
        action = "PASS";
        flags.push("M4 TOP STARVATION: Rush Att Over banned on >=10pt Underdog");
    }

    // 2. Module 5 Gatekeeper: Trench / Pass-Pro Sack-Trauma on Raw QB Passing Yards Overs
    const isPassYdsProp = (
        market.includes("pass_yds") || market.includes("passing_yards") ||
        (label.includes("pass") && label.includes("yd"))
    );
    const passProCompromised = Boolean(
        prop.lt_or_rb_pass_pro_out ||
        (gameContext.teamTelemetry && gameContext.teamTelemetry.lt_or_rb_pass_pro_out)
    );
    const oppPassRushRank = Number(
        prop.opp_pass_rush_rank ||
        (gameContext.oppTelemetry && gameContext.oppTelemetry.pass_rush_rank) ||
        99
    );
    if (isPassYdsProp && passProCompromised && oppPassRushRank <= 10) {
        adjustedMu = Math.max(0, Number((baseMu - 18.0).toFixed(1)));
        blocked = true;
        action = "PIVOT_SAFE_FLOOR";
        flags.push("M5 SACK-TRAUMA (-18 yds): LT/RB Pass-Pro Out vs Top-10 Rush -> Pivot to Quick-Outlet / Safe Floor");
    }

    // 3. Module 9 Hierarchy Rule #2: 3rd-String QB TOP Avalanche Redirect on Full-Game Unders
    if (market === "total" && gameContext.thirdStringQbAlert && gameContext.isUnderLean) {
        blocked = true;
        action = "PIVOT_TEAM_TOTAL_UNDER";
        flags.push(`M9 3RD-STRING QB TOP LOOP (${gameContext.thirdStringTeam || "3rd-String QB"}): Pivot Full-Game Under -> Opp Team Total Under`);
    }

    // 4. Module 11 Zone 8–10 Hypoxic Ascent Dampener on Road Base Passing/Total Overs
    if (isRoadPlayer && elevMatrix && elevMatrix.hypoxicOverrideM13 && (isPassYdsProp || market.includes("total_yds"))) {
        adjustedMu = Number((adjustedMu * 0.94).toFixed(1));
        flags.push(`M11 ZONE ${elevMatrix.zoneNumber} HYPOXIA (-6% Base Cap): Prefer Safe Floor (-2φ)`);
    }

    return {
        blocked,
        action,
        adjustedMu,
        flags
    };
}

function calcPointGapWinProb(pointGap) {
    const prob = 1.0 / (1.0 + Math.exp(-LOGISTIC_K_TIGHT * pointGap));
    return Math.max(0.01, Math.min(0.99, prob));
}

// ==========================================
// BACK-TO-OUR-ROOTS ΔQB-ONLY GUARDRAIL (ELIMINATES NON-QB IR DOUBLE-COUNTING)
// ==========================================
function getVerifiedQbDelta(teamTel) {
    if (!teamTel) return 0.0;
    const raw = Number(teamTel.qb_replacement_delta || 0);
    if (raw === 0) return 0.0;
    // If injuries_summary is present, verify an actual QB is listed; otherwise ignore legacy non-QB IR sums
    if (Array.isArray(teamTel.injuries_summary) && teamTel.injuries_summary.length > 0) {
        const hasQbOut = teamTel.injuries_summary.some(s => String(s).toUpperCase().includes("(QB,"));
        if (!hasQbOut) return 0.0;
    }
    return Number(Math.max(-4.0, Math.min(0.0, raw)).toFixed(2));
}

// ==========================================
// MODULE 3 UPGRADE: FULL-BOARD KEY-NUMBER ALT-BUY + 1-DEV SAFER WONG TEASER ENGINE (v316)
// Favorites (clear margin):  -2.5 (#3), -6.5 (#7), -9.5 (#10), -12.5 (#13/#14), -16.5 (#17), -20.5 (#21)
// Underdogs (catch margin):  +3.5 (#3), +7.5 (#7), +10.5 (#10), +13.5/+14.5 (#13/#14), +17.5 (#17), +21.5 (#21)
// Tier-2 (1-Dev Safer):      Evaluates exact 6-pt Wong Teasers (-7.5..-8.5 -> -1.5..-2.5; +1.5..+2.5 -> +7.5..+8.5)
//                            and multi-key 6-pt/7-pt teaser jumps without paying -320 standalone alt juice!
// ==========================================
function _getInfiniteKeyNumbers(minK = -105, maxK = 105) {
    // Generates the infinite football scoring key-number ladder:
    // ..., -28, -24, -21, -17, -14, -10, -7, -3, 0, 3, 7, 10, 14, 17, 21, 24, 28, ...
    // (alternating +3 / +4 scoring increments: 7*n and +/-(7*n + 3) in perpetuity)
    const keySet = new Set([0]);
    for (let n = 0; ; n++) {
        const k7 = 7 * n;
        const k3 = 7 * n + 3;
        if (k7 > maxK && k3 > maxK) break;
        if (k7 <= maxK) {
            keySet.add(k7);
            keySet.add(-k7);
        }
        if (k3 <= maxK) {
            keySet.add(k3);
            keySet.add(-k3);
        }
    }
    return Array.from(keySet).filter(k => k >= minK && k <= maxK).sort((a, b) => a - b);
}

const _PERPETUAL_KEY_NUMBERS = _getInfiniteKeyNumbers(-105, 105);

function _calcKeyMassBonus(lo, hi) {
    // Sums historical probability mass across ALL key numbers crossed in [lo, hi) in perpetuity.
    // Because a push is NOT a win (blue balls), crossing a whole key number at lo (lo <= k < hi) earns full mass credit.
    const coreWeights = {
        0: 0.015,
        3: 0.045,
        7: 0.035,
        10: 0.025,
        13: 0.016,
        14: 0.022,
        17: 0.020,
        21: 0.014
    };
    const maxNeeded = Math.max(105, Math.ceil(Math.max(Math.abs(lo), Math.abs(hi))) + 14);
    const baseKeys = maxNeeded <= 105 ? _PERPETUAL_KEY_NUMBERS : _getInfiniteKeyNumbers(-maxNeeded, maxNeeded);
    const checkSet = new Set(baseKeys);
    checkSet.add(-13);
    checkSet.add(13);
    const checkKeys = Array.from(checkSet).sort((a, b) => a - b);

    let bonus = 0.0;
    let count = 0;
    for (let i = 0; i < checkKeys.length; i++) {
        const kn = checkKeys[i];
        if ((lo - 1e-9) <= kn && kn < (hi - 1e-9)) {
            const absK = Math.abs(kn);
            const w = coreWeights[absK] !== undefined ? coreWeights[absK] : 0.010;
            bonus += w;
            if (absK !== 13) count += 1;
        }
    }
    return { bonus, count };
}

function calcKeyNumberAltSpread(baseLine, modelFairLine, baseOdds = -110, logisticK = LOGISTIC_K_TIGHT) {
    // MODULE 3 UPGRADE (v323): 2-KEY-RUNG LADDER IN PERPETUITY (VARIANCE OF 2) + ALWAYS-ON WONG TEASER.
    // Every spread buys across STRICTLY TWO full football key-number rungs in perpetuity
    // (e.g. -20.5 -> -12.5, -14.5 -> -9.5, -8.5 -> -2.5, +2.5 -> +7.5, +5.5 -> +10.5, +13.5 -> +17.5),
    // and ALWAYS pairs an active 6-pt (-120) or 7-pt (-135) Wong Teaser on every spread.
    const line = Number(baseLine || 0);
    const fair = Number(modelFairLine !== undefined ? modelFairLine : line);
    const bo = Number(baseOdds || -110) || -110;
    const probAtK = (gap) => Math.max(0.01, Math.min(0.99, 1.0 / (1.0 + Math.exp(-logisticK * gap))));
    const baseProb = probAtK(line - fair);

    const maxBound = Math.max(105, Math.ceil(Math.abs(line)) + 28);
    const keys = maxBound <= 105 ? _PERPETUAL_KEY_NUMBERS : _getInfiniteKeyNumbers(-maxBound, maxBound);
    const above = keys.filter(k => k >= line - 1e-9);
    const k1 = above[0];
    const k2 = above[1];

    // Clear k2 cleanly with a .5 hook (never push); when k2 == -14, also clear -13 -> -12.5!
    const altLine = (k2 === -14) ? -12.5 : Number((k2 + 0.5).toFixed(1));
    const ptsBought = Number((altLine - line).toFixed(1));
    let altOdds = -295;
    if (ptsBought <= 4.0) altOdds = -185;
    else if (ptsBought <= 5.0) altOdds = -210;
    else if (ptsBought <= 6.0) altOdds = -235;
    else if (ptsBought <= 7.0) altOdds = -265;

    const k1Lbl = k1 !== 0 ? `#${Math.abs(k1)}` : "#0";
    const k2Lbl = (k2 === -14) ? "#13/#14" : (k2 !== 0 ? `#${Math.abs(k2)}` : "#0");
    const fmtAlt = `${altLine > 0 ? '+' : ''}${altLine.toFixed(1)}`;
    const keyLabel = `2-Key Buy (${k1Lbl}/${k2Lbl} -> ${fmtAlt})`;

    const km1 = _calcKeyMassBonus(Math.min(line, altLine), Math.max(line, altLine));
    const altProb = Math.min(0.96, Math.max(0.05, probAtK(altLine - fair) + km1.bonus));
    const beBase = calcImpliedProbability(bo);
    const beAlt = calcImpliedProbability(altOdds);
    const dTax = Math.max(0.01, beAlt - beBase);
    const merRatio = (altLine !== line) ? Number(((altProb - baseProb) / dTax).toFixed(2)) : 1.0;
    const evObj = calcExpectedValueAndKelly(altProb, altOdds);

    // ALWAYS-ON WONG TEASER: 6-pt (-120) if it crosses >=2 keys without landing on a push; else 7-pt (-135)
    const t6 = Number((line + 6.0).toFixed(1));
    const crossed6 = keys.filter(k => (line - 1e-9) <= k && k < (t6 - 1e-9));
    const landsOnKey6 = keys.some(k => Math.abs(t6 - k) < 1e-9);
    let tier2Line, tier2Mode, tPtsStr;
    if (crossed6.length >= 2 && !landsOnKey6) {
        tier2Line = t6;
        tier2Mode = "WONG_6PT";
        tPtsStr = "6-pt";
    } else {
        tier2Line = Number((line + 7.0).toFixed(1));
        tier2Mode = "WONG_7PT";
        tPtsStr = "7-pt";
    }

    const km2 = _calcKeyMassBonus(Math.min(line, tier2Line), Math.max(line, tier2Line));
    const t2Prob = Math.min(0.96, Math.max(0.05, probAtK(tier2Line - fair) + km2.bonus));
    const tier2ProbPct = Number((t2Prob * 100).toFixed(1));
    const t2TicketDec = americanToDecimal(tier2Mode === "WONG_7PT" ? -135 : -120);
    const tier2EvPct = Number((((t2Prob * t2Prob) * t2TicketDec - 1.0) * 100.0).toFixed(2));
    const onModelSide = (line - fair) >= -0.25;
    // Wong Teaser ALWAYS plays on the model's favored side!
    const tier2Approved = Boolean(onModelSide);
    const fmtT2 = `${tier2Line > 0 ? '+' : ''}${tier2Line.toFixed(1)}`;
    const tier2Note = `Wong ${tPtsStr} Teaser (${fmtT2} crosses ${km2.count} keys)`;
    const tier2Label = `WONG TEASER (${fmtT2} via ${tPtsStr} • ${tier2ProbPct}% Win • ${tier2EvPct > 0 ? '+' : ''}${tier2EvPct}% 2L EV)`;

    return {
        altLine: Number(altLine.toFixed(1)),
        altOdds,
        altProb,
        altProbPct: Number((altProb * 100).toFixed(1)),
        merRatio,
        isMerApproved: merRatio >= 1.15,
        altEvPct: Number(evObj.evPercentage.toFixed(2)),
        keyLabel,
        altStr: `Alt ${fmtAlt} (${altOdds})`,
        tier2Line,
        tier2Mode,
        tier2Note,
        tier2ProbPct,
        tier2EvPct,
        tier2Approved,
        tier2Label
    };
}

// ==========================================
// BACK-TO-OUR-ROOTS REGIME SAFE TOTALS ENGINE (v331 — SYNCED WITH DAMPED & SHELTERED EFFECTIVE WIND)
//   - Inflated / Dome Shootouts -> Drop DOWN 4–5 pts to Safe Alt OVER (-175 / -180)
//   - Grind-Fests / Cold / Wind / Backup QB / Zone 7+ Altitude -> Buy UP 4 pts to Safe Alt UNDER (-175)
//   - Neutral Mid-Range -> TIP_ALIGNED_SAFE
// ==========================================
function calcReportCalibratedTotal(vegasTotal, ogTipTotal, envPayload = {}, circPayload = {}, elevMatrix = null, gameLeague = "NFL", hasBackupQb = false) {
    const vTot = Number(vegasTotal || ogTipTotal || 45.0);
    const isDome = Boolean(envPayload && envPayload.is_dome);
    const tempF = isDome ? 72.0 : Number(envPayload.temperature_f !== undefined ? envPayload.temperature_f : 58.0);
    const absTz = Math.abs(Number((circPayload && circPayload.away_tz_shift) || 0));
    const elevZone = (elevMatrix && elevMatrix.zoneNumber) ? Number(elevMatrix.zoneNumber) : 1;
    const elevTotDrag = (elevMatrix && elevMatrix.elevationTotalDragPts) ? Number(elevMatrix.elevationTotalDragPts) : 0.0;

    const ballistics = calcBarometricBallistics(envPayload || {});
    const rho = ballistics.airDensityRho || 1.225;

    const effWind = isDome ? 0.0 : resolveEffectiveWind(envPayload || {});
    const tipTot = Number(ogTipTotal !== undefined && ogTipTotal !== null ? ogTipTotal : vTot);
    // v325+: M7 weather/cold/wind/active-QB drag now live inside Tip; Balls Deep adds ONLY M8 TZ + M11 Elevation hypoxia!
    const coldDrag = 0.0;
    const windDrag = 0.0;
    const tzDrag = absTz >= 3 ? -1.35 : (absTz === 2 ? -0.60 : 0.0);
    const envAdj = Math.max(-3.0, Math.min(1.5, tzDrag + elevTotDrag));

    // STRICT NO-OVERRULE GUARDRAIL: Balls Deep enhances or tempers Just the Tip's Total — NEVER flips O <-> U!
    const tipDir = (tipTot < vTot) ? "U" : "O";
    const safeDir = tipDir;
    let fairTotal = tipTot + envAdj;
    if (tipDir === "U") {
        fairTotal = Math.min(vTot - 0.2, fairTotal);
    } else {
        fairTotal = Math.max(vTot + 0.2, fairTotal);
    }

    const shootoutThresh = (gameLeague === "NCAA") ? 58.5 : 49.5;
    const domeShootoutThresh = (gameLeague === "NCAA") ? 54.5 : 46.5;
    const grindThresh = (gameLeague === "NCAA") ? 44.5 : 41.5;
    const weatherGrindThresh = (gameLeague === "NCAA") ? 52.5 : 48.5;
    const precipMm = isDome ? 0.0 : Math.max(0.0, Number(envPayload.precipitation || envPayload.rain || 0.0));
    const snowCm = isDome ? 0.0 : Math.max(0.0, Number(envPayload.snowfall || 0.0));
    const wCode = isDome ? 0 : parseInt(envPayload.weather_code || 0, 10);
    const heavyPrecip = (!isDome) && (precipMm >= 2.3 || snowCm >= 1.0 || HEAVY_STORM_WMO.has(wCode) || Boolean(envPayload.heavy_storm));
    const heavyGrindEnv = (!isDome && (tempF <= 42.0 || effWind >= 12.0 || rho >= 1.250 || elevZone >= 7 || heavyPrecip)) || Boolean(hasBackupQb);

    let regime = "TIP_ALIGNED_SAFE";
    if (tipDir === "O" && !heavyPrecip && (vTot >= shootoutThresh || (isDome && vTot >= domeShootoutThresh && !hasBackupQb))) {
        regime = "SHOOTOUT_SAFE_OVER";
    } else if (tipDir === "U" && (vTot <= grindThresh || (vTot <= weatherGrindThresh && heavyGrindEnv))) {
        regime = "GRIND_SAFE_UNDER";
    }

    const kTotSlope = (gameLeague === "NCAA") ? (LOGISTIC_K_TIGHT * 0.786) : LOGISTIC_K_TIGHT;
    const totWinProb = (gap) => Math.max(0.01, Math.min(0.99, 1.0 / (1.0 + Math.exp(-kTotSlope * gap))));

    const safeLine = (safeDir === "U") ? (Math.floor(vTot + 4.0) + 0.5) : (Math.floor(vTot - 4.0) + 0.5);
    const safeOdds = -175;
    const safeEdge = (safeDir === "U") ? (safeLine - fairTotal) : (fairTotal - safeLine);
    const confirmBonus = (regime !== "TIP_ALIGNED_SAFE") ? 0.03 : 0.0;
    const safeProb = Math.min(0.94, Math.max(0.55, totWinProb(safeEdge) + confirmBonus));

    const safeEvObj = calcExpectedValueAndKelly(safeProb, safeOdds);
    return {
        regime,
        ballsDeepTotal: Number(fairTotal.toFixed(1)),
        safeDir,
        safeLine: Number(safeLine.toFixed(1)),
        safeOdds,
        safeProb,
        safeProbPct: Number((safeProb * 100).toFixed(1)),
        safeEvPct: Number(safeEvObj.evPercentage.toFixed(2)),
        safeLabel: `Alt ${safeDir} ${safeLine.toFixed(1)} (${safeOdds})`,
        coldDrag: Number(coldDrag.toFixed(2)),
        windDrag: Number(windDrag.toFixed(2)),
        tzDrag: Number(tzDrag.toFixed(2)),
        elevTotDrag: Number(elevTotDrag.toFixed(2)),
        effLean: Number((tipTot - vTot).toFixed(2))
    };
}

// ==========================================
// MODULE 10: 30% PROFIT BOOST PARLAY & ROUND ROBIN COMBINATORICS (UNTOUCHED)
// ==========================================
function calcProfitBoostParlayEV(legsArray, boostMultiplier = 1.30) {
    if (!legsArray || legsArray.length === 0) {
        return { dRaw: 1, dBoost: 1, trueParlayProb: 0, evBoostPct: 0 };
    }
    let dRaw = 1.0, pTrueParlay = 1.0;
    for (let i = 0; i < legsArray.length; i++) {
        const dec = americanToDecimal(legsArray[i].americanOdds);
        dRaw *= dec;
        pTrueParlay *= legsArray[i].trueProb;
    }
    const dBoost = 1.0 + (boostMultiplier * (dRaw - 1.0));
    const evBoost = (pTrueParlay * dBoost) - 1.0;
    return {
        dRaw: Number(dRaw.toFixed(3)),
        dBoost: Number(dBoost.toFixed(3)),
        trueParlayProb: Number((pTrueParlay * 100).toFixed(2)),
        evBoostPct: Number((evBoost * 100).toFixed(2))
    };
}

function calcRoundRobinMatrix(legsArray) {
    const n = legsArray ? legsArray.length : 0;
    if (n < 2) return [];

    function getCombinations(arr, k) {
        if (k === 1) return arr.map(el => [el]);
        const combs = [];
        for (let i = 0; i <= arr.length - k; i++) {
            const head = arr[i];
            const tailCombs = getCombinations(arr.slice(i + 1), k - 1);
            tailCombs.forEach(tc => combs.push([head, ...tc]));
        }
        return combs;
    }

    const tiers = [];
    const maxK = Math.min(n, 4);
    for (let k = 2; k <= maxK; k++) {
        const combos = getCombinations(legsArray, k);
        let totalEv = 0, avgMult = 0, avgProb = 0;
        combos.forEach(c => {
            const res = calcProfitBoostParlayEV(c, 1.0);
            totalEv += res.evBoostPct;
            avgMult += res.dRaw;
            avgProb += res.trueParlayProb;
        });
        const count = combos.length;
        tiers.push({
            legSize: `${k}-Leg Round Robin (${count}x)`,
            ticketCount: count,
            avgMultiplier: Number((avgMult / count).toFixed(2)),
            avgWinProbPct: Number((avgProb / count).toFixed(2)),
            expectedRoiPct: Number((totalEv / count).toFixed(2))
        });
    }
    return tiers;
}

// ==========================================
// MODULE 11.1: BIOPHYSICAL MASS DENSITY & CLOSING MULTIPLIERS (UNTOUCHED)
// ==========================================
function calcBiophysicalMassLoad(envPayload, homeTelemetry, playerMassKg = 95.0, fH2O = 0.62, mode = "balls_deep", intensitySlider = 0.0) {
    const h = envPayload.elevation_m || 0;
    const Re = 6371000, gSea = 9.80665;
    const gAlt = gSea * Math.pow(Re / (Re + h), 2);
    const deltaG = gAlt - gSea;

    const rhoH2O = 997.0, rhoLean = 1100.0;
    const fLean = 1.0 - fH2O - 0.015;
    const traceSum = (0.00006 / 7874) + (0.0005 / 1738) + (0.012 / 1550) + (0.002 / 862) + (0.0015 / 968);
    const ballistics = calcBarometricBallistics(envPayload);
    const rhoAirH = ballistics.airDensityRho;

    const invBaseDensity = (fH2O / rhoH2O) + (fLean / rhoLean) + traceSum;
    const rhoPlayerH = (1.0 / invBaseDensity) - rhoAirH;
    const rhoPlayer0 = (1.0 / invBaseDensity) - 1.225;

    const deltaFgBio = playerMassKg * (fH2O + 0.014) * deltaG;
    const pO2RatioDrop = 1.0 - Math.exp(-h / 8500);
    const hypoxicTerm = 1.45 * pO2RatioDrop;

    const phiBioRaw = (100.0 * (deltaFgBio / (playerMassKg * gSea))) +
                      (10.0 * ((rhoPlayerH / rhoPlayer0) - 1.0)) +
                      (2.5 * hypoxicTerm);

    const rankPct = homeTelemetry.closing_rank_pct || 0.5;
    const winStreak = homeTelemetry.active_win_streak || 0;
    let closingMultiplier = 0.382;

    if (mode === "balls_deep" || mode === "unsolicited") {
        closingMultiplier = (rankPct >= 0.53) ? 0.786 : 0.618;
    } else if (mode === "davinci") {
        const baseDavinci = (rankPct >= 0.53 && winStreak >= 2) ? 1.618 : ((rankPct >= 0.53) ? 1.0 : 0.618);
        closingMultiplier = Number((baseDavinci * (1.0 + (intensitySlider * (13 / 76)))).toFixed(3));
    }

    const phiBioAdjusted = phiBioRaw * closingMultiplier;
    return {
        rhoPlayerDensity: Number(rhoPlayerH.toFixed(2)),
        localGravityG: Number(gAlt.toFixed(5)),
        closingMultiplier,
        phiBioScore: Number(phiBioAdjusted.toFixed(4))
    };
}

// ==========================================
// MODULE 12: TURNOVER VALUE & EXPECTED POINTS MATRIX (UNTOUCHED)
// ==========================================
function calcTurnoverEPAMatrix(teamTelemetry, league = "NFL", mode = "balls_deep", intensitySlider = 0.0) {
    const N = (league === "NCAA") ? 138 : 32;
    const homeRankPct = teamTelemetry.home.closing_rank_pct !== undefined
        ? teamTelemetry.home.closing_rank_pct
        : 1.0 - (((teamTelemetry.home.closing_rank || 16) - 1) / (N - 1));
    const awayRankPct = teamTelemetry.away.closing_rank_pct !== undefined
        ? teamTelemetry.away.closing_rank_pct
        : 1.0 - (((teamTelemetry.away.closing_rank || 16) - 1) / (N - 1));

    let home4QWeight = 0.382, away4QWeight = 0.382;
    if (mode === "balls_deep" || mode === "unsolicited") {
        home4QWeight = homeRankPct >= 0.53 ? 0.786 : 0.618;
        away4QWeight = awayRankPct >= 0.53 ? 0.786 : 0.618;
    } else if (mode === "davinci") {
        const sliderScale = 1.0 + (intensitySlider * (21 / 76));
        home4QWeight = (homeRankPct >= 0.53 ? 1.618 : 0.618) * sliderScale;
        away4QWeight = (awayRankPct >= 0.53 ? 1.618 : 0.618) * sliderScale;
    }

    const baseEPConv = 3.85;
    const homeOppRzFactor = 1.0 - (teamTelemetry.away.opp_rz_dvoa || 0);
    const awayOppRzFactor = 1.0 - (teamTelemetry.home.opp_rz_dvoa || 0);

    const homeTovEPA = baseEPConv * homeOppRzFactor * ((0.382 * homeRankPct) + (home4QWeight * homeRankPct));
    const awayTovEPA = baseEPConv * awayOppRzFactor * ((0.382 * awayRankPct) + (away4QWeight * awayRankPct));
    const netTovEPADiff = homeTovEPA - awayTovEPA;

    return {
        homeRankPercentile: Number(homeRankPct.toFixed(3)),
        awayRankPercentile: Number(awayRankPct.toFixed(3)),
        homeTovEPA: Number(homeTovEPA.toFixed(3)),
        awayTovEPA: Number(awayTovEPA.toFixed(3)),
        netTurnoverEPA: Number(netTovEPADiff.toFixed(3))
    };
}

// ==========================================
// COUPLED MODULE 11 & 12 ROOTED INTERACTION (PSI_11,12 — UNTOUCHED)
// ==========================================
function calcCoupledInteractionPsi(phiBio, epaTov, intensitySlider = 0.0) {
    const sumVal = phiBio + epaTov;
    const sign = sumVal > 0 ? 1 : (sumVal < 0 ? -1 : 0);
    const rootProduct = Math.sqrt(Math.abs(phiBio * epaTov));
    const scalar = 1.0 + (intensitySlider * (13 / 76));
    return Number((sign * rootProduct * scalar).toFixed(4));
}

// ==========================================
// MASTER EQUATION: AGGREGATE FIBONACCI PROBABILITY (UNTOUCHED)
// ==========================================
function calcMasterFibonacciAggregate(moduleScores, fibLookupFn = 13, intensitySlider = 0, mRiseMultiplier = 1.0) {
    const m = moduleScores;
    const tier1 = FIBONACCI_TIERS.TIER_1 * ((m.m1 || 0) + (m.m5 || 0) + (m.m7 || 0));
    const tier2 = FIBONACCI_TIERS.TIER_2 * ((m.m6 || 0) + (m.m10 || 0) + (m.m12 || 0));
    const tier3 = FIBONACCI_TIERS.TIER_3 * ((m.m2 || 0) + (m.m3 || 0) + (m.m11 || 0));
    const tier4 = FIBONACCI_TIERS.TIER_4 * ((m.m4 || 0) + (m.m8 || 0));

    const omegaFib = (tier1 + tier2 + tier3 + tier4) / FIBONACCI_TIERS.SUM_F;
    const omegaFibRise = omegaFib * mRiseMultiplier;
    const baseLogisticProb = 1.0 / (1.0 + Math.exp(-GOLDEN_RATIO_PHI * omegaFibRise));
    const volatilityMultiplier = 1.0 + ((fibLookupFn / FIBONACCI_TIERS.SUM_F) * intensitySlider);
    const pAgg = Math.max(0.01, Math.min(0.99, baseLogisticProb * volatilityMultiplier));

    return {
        omegaFibScore: Number(omegaFibRise.toFixed(4)),
        lockedObjectiveProb: Number((baseLogisticProb * 100).toFixed(2)),
        liveAdjustedProb: Number((pAgg * 100).toFixed(2))
    };
}

// ==========================================
// SHARED M7 SMOOTH KICKOFF WIND & HEAVY-STORM TOTAL ENGINE (v332 — 1:1 PARITY WITH v250_core_engine.py v250.7)
//   - Sustained-anchored effective wind + canopy/bowl shelter (SEA 0.72, MIA 0.75) + capped -4.5 wind drag
//   - Smooth concave precip/snow curve (-min(5.0, 1.10*effP^0.65)) + WMO storm floor (-3.2/-1.8) + wet-wind synergy
//   - Honors locked v250_fair_total (NFL T3_SR_Pace_SmoothWind | NCAA Ridge Scoring + Pace + Smooth Wind)
// ==========================================
function calcM7WeatherTotalDrag(envPayload = {}, gameLeague = "NFL", activeQbOutCnt = 0, isLateSeason = false) {
    const env = envPayload || {};
    const isDome = Boolean(env.is_dome);
    const qbDrag = -1.65 * Number(activeQbOutCnt || 0);

    if (isDome) {
        return Number((0.85 + qbDrag).toFixed(2));
    }

    if (env.shelter_mult !== undefined && env.shelter_mult !== null && env.smooth_wind_drag !== undefined && env.smooth_wind_drag !== null && !isNaN(Number(env.smooth_wind_drag))) {
        return Number(Math.max(-9.5, Math.min(1.5, Number(env.smooth_wind_drag) + qbDrag)).toFixed(2));
    }

    const effWind = resolveEffectiveWind(env);
    const precip = Math.max(0.0, Number(env.precipitation || env.rain || 0.0));
    const snow = Math.max(0.0, Number(env.snowfall || 0.0));
    const wc = parseInt(env.weather_code || 0, 10);

    const wOver = Math.max(0.0, effWind - 7.0);
    const windDrag = -Math.min(4.5, (0.12 * wOver) + (0.012 * wOver * wOver));

    const effP = precip + (1.5 * snow);
    const pCurve = effP > 0 ? -Math.min(5.0, 1.10 * Math.pow(effP, 0.65)) : 0.0;
    const wmoFloor = HEAVY_STORM_WMO.has(wc) ? -3.2 : (MOD_STORM_WMO.has(wc) ? -1.8 : 0.0);
    const precipDrag = Math.min(pCurve, wmoFloor);
    const synergy = (effP >= 2.0 || HEAVY_STORM_WMO.has(wc))
        ? -Math.min(1.0, 0.08 * Math.max(0.0, effWind - 5.0))
        : 0.0;

    const outdoorDrag = Math.max(-7.5, windDrag + precipDrag + synergy);
    return Number(Math.max(-9.5, Math.min(1.5, outdoorDrag + qbDrag)).toFixed(2));
}

function calcIndependentTotalTip(homeTel = {}, awayTel = {}, gameLeague = "NFL", windMph = 0.0, delayTotalDragPts = 0.0, envPayload = null) {
    const totalIntercept = (gameLeague === "NCAA") ? 51.97 : 46.21;
    const maxTotCap = (gameLeague === "NCAA") ? 78.0 : 65.0;
    const delayDrag = Number(delayTotalDragPts || 0);

    // 1:1 v250.3 LOCKED TOTAL PARITY (NFL T3_SR_Pace_SmoothWind | NCAA Ridge Scoring + Pace + Smooth Kickoff Wind)
    if (homeTel && homeTel.v250_fair_total !== undefined && homeTel.v250_fair_total !== null && !isNaN(homeTel.v250_fair_total)) {
        return Number(Math.max(28.0, Math.min(maxTotCap, Number(homeTel.v250_fair_total) + delayDrag)).toFixed(1));
    }

    let wAdj;
    if (envPayload && typeof envPayload === "object") {
        const activeQbCnt = (getVerifiedQbDelta(homeTel) <= -2.0 ? 1 : 0) + (getVerifiedQbDelta(awayTel) <= -2.0 ? 1 : 0);
        wAdj = calcM7WeatherTotalDrag(envPayload, gameLeague, activeQbCnt, false);
    } else if (homeTel && homeTel.weather_total_drag !== undefined && homeTel.weather_total_drag !== null) {
        wAdj = Number(homeTel.weather_total_drag);
    } else {
        const wOver = Math.max(0.0, Number(windMph || 0) - 7.0);
        wAdj = -Math.min(4.5, (0.12 * wOver) + (0.012 * wOver * wOver));
    }

    // Live NFL T3_SR_Pace_SmoothWind fallback when o_sr/d_sr telemetry is present without precomputed v250_fair_total
    const hasT3Sr = (
        gameLeague === "NFL" &&
        homeTel.o_sr !== undefined && homeTel.d_sr !== undefined &&
        awayTel.o_sr !== undefined && awayTel.d_sr !== undefined &&
        homeTel.adj_off_ppg !== undefined && awayTel.adj_off_ppg !== undefined
    );
    if (hasT3Sr) {
        const bt = totalIntercept / 2.0;
        const scDev = (Number(homeTel.adj_off_ppg) - bt) + (Number(awayTel.adj_def_ppg) - bt)
                    + (Number(awayTel.adj_off_ppg) - bt) + (Number(homeTel.adj_def_ppg) - bt);
        const srDev = (Number(homeTel.o_sr) + Number(awayTel.d_sr) + Number(awayTel.o_sr) + Number(homeTel.d_sr)) * 85.0;
        const hPace = Number(homeTel.pace_pg || 62.5);
        const aPace = Number(awayTel.pace_pg || 62.5);
        const paceAdj = Math.max(-3.5, Math.min(3.5, (((hPace + aPace) / 2.0) / 62.5 - 1.0) * totalIntercept * 0.30));
        return Number(Math.max(32.0, Math.min(65.0, totalIntercept + 0.35 * scDev + 0.35 * srDev + paceAdj + wAdj + delayDrag)).toFixed(1));
    }

    const hasSplitEpa = (
        homeTel.off_epa_per_play !== undefined && homeTel.off_epa_per_play !== null &&
        homeTel.def_epa_per_play !== undefined && homeTel.def_epa_per_play !== null &&
        awayTel.off_epa_per_play !== undefined && awayTel.off_epa_per_play !== null &&
        awayTel.def_epa_per_play !== undefined && awayTel.def_epa_per_play !== null
    );
    let epaTotal = null;
    if (hasSplitEpa) {
        const epaSlope = (gameLeague === "NCAA") ? 28.0 : 26.0;
        epaTotal = totalIntercept + epaSlope * (
            Number(homeTel.off_epa_per_play) + Number(homeTel.def_epa_per_play) +
            Number(awayTel.off_epa_per_play) + Number(awayTel.def_epa_per_play)
        );
    }

    const hasScoring = (
        homeTel.adj_off_ppg !== undefined && homeTel.adj_off_ppg !== null &&
        homeTel.adj_def_ppg !== undefined && homeTel.adj_def_ppg !== null &&
        awayTel.adj_off_ppg !== undefined && awayTel.adj_off_ppg !== null &&
        awayTel.adj_def_ppg !== undefined && awayTel.adj_def_ppg !== null
    );
    if (hasScoring) {
        const baseTm = totalIntercept / 2.0;
        const rawScDev = (Number(homeTel.adj_off_ppg) - baseTm) + (Number(awayTel.adj_def_ppg) - baseTm)
                       + (Number(awayTel.adj_off_ppg) - baseTm) + (Number(homeTel.adj_def_ppg) - baseTm);
        const kScore = (gameLeague === "NCAA") ? 0.64 : 0.62;
        let scoreTotal = totalIntercept + (kScore * rawScDev);

        if (homeTel.pace_pg !== undefined && homeTel.pace_pg !== null && awayTel.pace_pg !== undefined && awayTel.pace_pg !== null) {
            const basePace = (gameLeague === "NCAA") ? 68.5 : 62.5;
            const paceRatio = ((Number(homeTel.pace_pg) + Number(awayTel.pace_pg)) / 2.0) / basePace;
            const paceAdj = Math.max(-4.5, Math.min(4.5, (paceRatio - 1.0) * totalIntercept * 0.35));
            scoreTotal += paceAdj;
        }

        let basePreWeather = scoreTotal;
        if (epaTotal !== null) {
            const wSc = (gameLeague === "NCAA") ? 0.70 : 0.50;
            basePreWeather = (wSc * scoreTotal) + ((1.0 - wSc) * epaTotal);
        }
        return Number(Math.max(28.0, Math.min(maxTotCap, basePreWeather + wAdj + delayDrag)).toFixed(1));
    }

    if (epaTotal !== null) {
        return Number(Math.max(28.0, Math.min(maxTotCap, epaTotal + wAdj + delayDrag)).toFixed(1));
    }

    const hasFpiOffDef = (
        homeTel.off_eff !== undefined && homeTel.off_eff !== null &&
        homeTel.def_eff !== undefined && homeTel.def_eff !== null &&
        awayTel.off_eff !== undefined && awayTel.off_eff !== null &&
        awayTel.def_eff !== undefined && awayTel.def_eff !== null
    );
    if (hasFpiOffDef) {
        const effScaler = (gameLeague === "NCAA") ? 0.16 : 0.12;
        const effDelta = effScaler * (
            (Number(homeTel.off_eff) - 50.0) + (Number(awayTel.off_eff) - 50.0) -
            (Number(homeTel.def_eff) - 50.0) - (Number(awayTel.def_eff) - 50.0)
        );
        return Number(Math.max(28.0, Math.min(78.0, totalIntercept + effDelta + wAdj + delayDrag)).toFixed(1));
    }

    const epaSum = Math.max(-0.20, Math.min(0.20, (Number(homeTel.net_epa_per_play || 0)) + (Number(awayTel.net_epa_per_play || 0))));
    const epaTotalPts = epaSum * GOLDEN_PLAY_SCALER;
    const rzTotalPts = (Number(homeTel.opp_rz_dvoa || 0) + Number(awayTel.opp_rz_dvoa || 0)) * 10.0;
    return Number(Math.max(28.0, Math.min(78.0, totalIntercept + epaTotalPts + rzTotalPts + wAdj + delayDrag)).toFixed(1));
}

// ==============================================================================
// DEDICATED DUAL-ENGINE ARCHITECTURE (v317 — SEPARATE NFL ENGINE & NCAA ENGINE)
//   - DixPixNflEngine:  62.32-play NFL volume, tight logistic spread slope (1.0x),
//                       pro weather/circadian/HFA (+1.9416), NFL key numbers & Wong 6-pt teasers.
//   - DixPixNcaaEngine: High-tempo college pace/variance (0.618x = 1/phi spread slope; 0.786x totals slope),
//                       hostile campus HFA (+2.6180), full 136-team FBS + FCS coverage,
//                       rank-differential M_rise & college key-number / teaser routing.
// ==============================================================================
const NFL_PLATT_LAMBDA_SP = 0.592;       // Layer-2 OOS Platt damper (1:1 with nfl_core_engine.py v253.6)
const NFL_PLATT_LAMBDA_TOT = 0.532;      // Layer-2 OOS Platt damper for NFL Totals (1:1 with nfl_core_engine.py v253.6)
const NCAA_PLATT_LAMBDA_SP = 0.54;       // Layer-2 OOS Platt damper (1:1 with ncaa_core_engine.py v1.3.1)
const NCAA_PLATT_LAMBDA_TOT = 0.56;      // Layer-2 OOS Platt damper for NCAA Totals (1:1 with ncaa_core_engine.py v1.3.1)

const DixPixNflEngine = {
    league: "NFL",
    hfaBase: PI_OVER_PHI_HFA,
    totalIntercept: 42.986,
    logisticK: LOGISTIC_K_TIGHT,
    mlLogisticK: NFL_ML_LOGISTIC_K,
    playScaler: GOLDEN_PLAY_SCALER,
    totalLogisticK: LOGISTIC_K_TIGHT,
    plattLambdaSp: NFL_PLATT_LAMBDA_SP,
    plattLambdaTot: NFL_PLATT_LAMBDA_TOT,
    rawWinProb(pointGap) {
        return calcPointGapWinProb(pointGap);
    },
    calibratedWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.logisticK * this.plattLambdaSp * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    winProb(pointGap) {
        return calcPointGapWinProb(pointGap);
    },
    mlWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.mlLogisticK * pointGap));
        return Math.max(0.005, Math.min(0.995, p));
    },
    rawTotalWinProb(pointGap) {
        return calcPointGapWinProb(pointGap);
    },
    calibratedTotalWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.totalLogisticK * this.plattLambdaTot * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    totalWinProb(pointGap) {
        return calcPointGapWinProb(pointGap);
    },
    keyAlt(baseLine, modelFairLine, baseOdds = -110) {
        return calcKeyNumberAltSpread(baseLine, modelFairLine, baseOdds);
    },
    safeTotal(vegasTotal, ogTipTotal, envPayload = {}, circPayload = {}, elevMatrix = null, hasBackupQb = false) {
        return calcReportCalibratedTotal(vegasTotal, ogTipTotal, envPayload, circPayload, elevMatrix, "NFL", hasBackupQb);
    },
    kickerNetDelta(p3Baseline, p3Active, isReturn = false, alreadyBaked = false, statusMult = 1.0, outdoorWindCold = false) {
        return calcFootballKickerNetDelta(p3Baseline, p3Active, isReturn, alreadyBaked, statusMult, outdoorWindCold);
    }
};

const DixPixNcaaEngine = {
    league: "NCAA",
    hfaBase: 2.6180339887,
    totalIntercept: 51.450,
    logisticK: Number((LOGISTIC_K_TIGHT * (1.0 / GOLDEN_RATIO_PHI)).toFixed(6)),
    mlLogisticK: 0.105, // 1:1 parity with ncaa_core_engine.py K_NCAA_ML = 0.105
    totalLogisticK: Number((LOGISTIC_K_TIGHT * 0.786).toFixed(6)),
    plattLambdaSp: NCAA_PLATT_LAMBDA_SP,
    plattLambdaTot: NCAA_PLATT_LAMBDA_TOT,
    playScaler: GOLDEN_PLAY_SCALER,
    rawWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.logisticK * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    calibratedWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.logisticK * this.plattLambdaSp * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    winProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.logisticK * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    mlWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.mlLogisticK * pointGap));
        return Math.max(0.005, Math.min(0.995, p));
    },
    rawTotalWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.totalLogisticK * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    calibratedTotalWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.totalLogisticK * this.plattLambdaTot * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    totalWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.totalLogisticK * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    keyAlt(baseLine, modelFairLine, baseOdds = -110) {
        const res = calcKeyNumberAltSpread(baseLine, modelFairLine, baseOdds, this.logisticK);
        return Object.assign({}, res, { engineLeague: "NCAA" });
    },
    safeTotal(vegasTotal, ogTipTotal, envPayload = {}, circPayload = {}, elevMatrix = null, hasBackupQb = false) {
        return calcReportCalibratedTotal(vegasTotal, ogTipTotal, envPayload, circPayload, elevMatrix, "NCAA", hasBackupQb);
    },
    kickerNetDelta(p3Baseline, p3Active, isReturn = false, alreadyBaked = false, statusMult = 1.0, outdoorWindCold = false) {
        return calcFootballKickerNetDelta(p3Baseline, p3Active, isReturn, alreadyBaked, statusMult, outdoorWindCold);
    }
};

function getLeagueEngine(league = "NFL") {
    const lg = String(league || "NFL").toUpperCase();
    if (lg === "NCAAB" || lg === "CBB" || lg === "MBB") return DixPixNcaabEngine;
    return (lg === "NCAA") ? DixPixNcaaEngine : DixPixNflEngine;
}

// ==============================================================================
// UPGRADE #8 (v324): EXPANSIVE DUAL-SLIDER DAVINCI GAME-SCRIPT SIMULATOR
//   - Per-Game Margin Shift (spreadDelta in [-30.0, +30.0] pts, home-spread sign)
//   - Per-Game Total / Pace Shift (totalDelta in [-20.0, +20.0] pts)
//   - Computes Simulated Implied Final Score, Outright ML Win %, and directional
//     Run / Pass / TD game-script multipliers for M4 (Poisson/NegBin) & M5 (Gamma)
//     so live player prop pulls react organically when a user flips a game script
//     (e.g., dragging a +17.5 underdog all the way to -10.5 favorite).
// ==============================================================================
function calcDaVinciGameScript(baseHomeSpread, baseTotal, spreadDelta = 0.0, totalDelta = 0.0, league = "NFL") {
    const baseSp = Number(baseHomeSpread || 0);
    const baseTot = Number(baseTotal || (league === "NCAA" ? 51.5 : 43.5));
    const sDelta = Math.max(-30.0, Math.min(30.0, Number(spreadDelta || 0)));
    const tDelta = Math.max(-20.0, Math.min(20.0, Number(totalDelta || 0)));

    const simHomeSpread = Number((baseSp + sDelta).toFixed(1));
    const simTotal = Number(Math.max(17.5, Math.min(99.5, baseTot + tDelta)).toFixed(1));

    // Implied team scores: Home = (T - S_home)/2, Away = (T + S_home)/2
    const baseHomePts = Math.max(3.0, (baseTot - baseSp) / 2.0);
    const baseAwayPts = Math.max(3.0, (baseTot + baseSp) / 2.0);
    const simHomePts = Math.max(3.0, Number(((simTotal - simHomeSpread) / 2.0).toFixed(1)));
    const simAwayPts = Math.max(3.0, Number(((simTotal + simHomeSpread) / 2.0).toFixed(1)));

    const eng = getLeagueEngine(league);
    const simHomeMlProb = (eng && typeof eng.mlWinProb === "function") ? eng.mlWinProb(0.0 - simHomeSpread) : eng.winProb(0.0 - simHomeSpread);
    const simAwayMlProb = Number((1.0 - simHomeMlProb).toFixed(4));

    // Pace & scoring ratios relative to untouched Balls Deep baseline
    const totalPaceRatio = simTotal / Math.max(20.0, baseTot);
    const homeScoreRatio = simHomePts / Math.max(6.0, baseHomePts);
    const awayScoreRatio = simAwayPts / Math.max(6.0, baseAwayPts);

    // Margin shift in team-favoring units (+ = team becomes stronger favorite / leads more)
    const homeLeadShift = -sDelta; // negative home spread = home favored
    const awayLeadShift = sDelta;

    function buildTeamScript(leadShift, scoreRatio, simTeamSpread) {
        // Leading teams bleed clock (+RB rush attempts/yards); trailing teams throw more (+QB pass att/yds, +WR rec)
        const rushAttMult = Math.max(0.55, Math.min(1.55, (1.0 + (leadShift * 0.016)) * Math.pow(totalPaceRatio, 0.45)));
        const rushYdsMult = Math.max(0.50, Math.min(1.65, (1.0 + (leadShift * 0.018)) * Math.pow(scoreRatio, 0.35)));
        const passAttMult = Math.max(0.65, Math.min(1.50, (1.0 - (leadShift * 0.012)) * Math.pow(totalPaceRatio, 0.65)));
        const passYdsMult = Math.max(0.55, Math.min(1.65, (1.0 - (leadShift * 0.008)) * Math.pow(scoreRatio, 0.45) * Math.pow(totalPaceRatio, 0.40)));
        const recMult     = Math.max(0.65, Math.min(1.55, (1.0 - (leadShift * 0.011)) * Math.pow(totalPaceRatio, 0.60)));
        const tdLambdaMult = Math.max(0.35, Math.min(2.25, scoreRatio));
        const topStarvationTriggered = (simTeamSpread >= 10.0);

        return {
            simTeamSpread: Number(simTeamSpread.toFixed(1)),
            rushAttMult: Number(rushAttMult.toFixed(4)),
            rushYdsMult: Number(rushYdsMult.toFixed(4)),
            passAttMult: Number(passAttMult.toFixed(4)),
            passYdsMult: Number(passYdsMult.toFixed(4)),
            recMult: Number(recMult.toFixed(4)),
            tdLambdaMult: Number(tdLambdaMult.toFixed(4)),
            topStarvationTriggered
        };
    }

    return {
        isCustom: (Math.abs(sDelta) >= 0.05 || Math.abs(tDelta) >= 0.05),
        spreadDelta: Number(sDelta.toFixed(1)),
        totalDelta: Number(tDelta.toFixed(1)),
        simHomeSpread,
        simAwaySpread: Number((-simHomeSpread).toFixed(1)),
        simTotal,
        simHomePts,
        simAwayPts,
        simHomeMlProb: Number(simHomeMlProb.toFixed(4)),
        simAwayMlProb,
        simHomeMlPct: Number((simHomeMlProb * 100.0).toFixed(1)),
        simAwayMlPct: Number((simAwayMlProb * 100.0).toFixed(1)),
        homeScript: buildTeamScript(homeLeadShift, homeScoreRatio, simHomeSpread),
        awayScript: buildTeamScript(awayLeadShift, awayScoreRatio, -simHomeSpread)
    };
}

function applyDaVinciScriptToProp(baseMeanMu, marketType = "", isAwayPlayer = false, scriptObj = null) {
    const mu = Number(baseMeanMu || 0);
    if (!scriptObj || !scriptObj.isCustom || mu <= 0) {
        return { adjustedMu: mu, multiplier: 1.0, topStarvationTriggered: false };
    }
    const ts = isAwayPlayer ? scriptObj.awayScript : scriptObj.homeScript;
    const mk = String(marketType || "").toLowerCase();
    let mult = 1.0;

    if (mk.includes("rush_att") || mk.includes("carries")) {
        mult = ts.rushAttMult;
    } else if (mk.includes("rush")) {
        mult = ts.rushYdsMult;
    } else if (mk.includes("pass_att") || mk.includes("completions")) {
        mult = ts.passAttMult;
    } else if (mk.includes("pass")) {
        mult = ts.passYdsMult;
    } else if (mk.includes("rec")) {
        mult = ts.recMult;
    } else if (mk.includes("td") || mk.includes("touchdown") || mk.includes("anytime")) {
        mult = ts.tdLambdaMult;
    } else {
        mult = (ts.rushYdsMult + ts.passYdsMult) / 2.0;
    }

    return {
        adjustedMu: Number(Math.max(0.1, mu * mult).toFixed(2)),
        multiplier: Number(mult.toFixed(4)),
        topStarvationTriggered: Boolean(ts.topStarvationTriggered && (mk.includes("rush_att") || mk.includes("carries")))
    };
}

// ==============================================================================
// ISOLATED MEN'S COLLEGE BASKETBALL (NCAAB) — 13-MODULE HARDWOOD & BLOCK 3 CONVERGENCE ENGINE (v335)
//   - ZERO SHARED MUTABLE STATE WITH FOOTBALL (NFL / NCAA FBS 100% UNTOUCHED ABOVE)
//   - Validated across 2,419 out-of-sample D-I games (Early 2027 · Conf 2026 · March 2026)
//   - Layer 1: Clean D-I Flat-Decay Ridge Core (HFA 3.0 / Neutral 0.0) + T1 Asymmetric Box Tempo (65% Slow)
//   - Layer 2: Verified Block 3 Convergence Gatekeeper (X7 Fade Hot-3W + Clutch FT | X10 Tight Closer + Press/Zone |
//              X1 Mature Fade Hot | X2 Rest/B2B/Altitude | X5 Mature Press/Zone | Mature Slow-Grind & Zone-7 Unders)
// ==============================================================================
const NCAAB_HFA_BASE = 3.00;
const NCAAB_TOTAL_INTERCEPT = 144.5;
const NCAAB_SPREAD_LOGISTIC_K = 0.088; // Empirically calibrated against 2,419 D-I closing spreads
const NCAAB_ML_LOGISTIC_K = 0.140;     // Exact Brier/LogLoss minimum (0.18820 / 0.55193) across 2,419 D-I games
const NCAAB_TOTAL_LOGISTIC_K = 0.082;  // Empirically calibrated against 2,419 D-I closing totals
const NCAAB_PLATT_LAMBDA_SP = 0.618;   // Layer-2 OOS Platt damper (1/phi; matches ncaab_core_engine.py v338.2)
const NCAAB_PLATT_LAMBDA_TOT = 0.550;  // Layer-2 OOS Platt damper for CBB Totals (matches ncaab_core_engine.py v338.2)
const NCAAB_PACE_DIFF_MEAN = 3.8;      // D-I mean |home_pace - away_pace| for zero-mean centered 55/45 tempo
const NCAAB_DIV_CAP_TOP25_SP = 6.5;
const NCAAB_DIV_CAP_UNRANKED_SP = 8.5;
const NCAAB_DIV_CAP_TOTAL = 8.0;
const NCAAB_BLOWOUT_CAP = 22.5;

// Net-Replacement Injury & Return Constants (61.8% Fibonacci blend between 1/(phi*pi) and (phi/pi)^2)
const NCAAB_INJ_K_OPT_B = 1.0 / (GOLDEN_RATIO_PHI * Math.PI);                                                 // 0.196726
const NCAAB_INJ_K_MKT = Math.pow(SACRED_PHI_OVER_PI, 2);                                                      // 0.265262
const NCAAB_INJ_K_FIB = NCAAB_INJ_K_OPT_B + (1.0 / GOLDEN_RATIO_PHI) * (NCAAB_INJ_K_MKT - NCAAB_INJ_K_OPT_B); // 0.239084
const NCAAB_INJ_RUST_MULT = 1.0 / GOLDEN_RATIO_PHI;                                                           // 0.618034
const NCAAB_INJ_TOT_MULT = SACRED_PHI_OVER_PI;                                                                // 0.515036
const NCAAB_REV_STEAM_SPREAD_VETO = -2.0;
const NCAAB_REV_STEAM_TOTAL_VETO = -2.5;

function calcNcaabNetReplacementDelta(p3Out, p3Next = 5.0, isReturn = false, alreadyBaked = false) {
    if (alreadyBaked) return { spreadDelta: 0.0, totalDelta: 0.0 };
    const dp = Math.max(0.0, Number(p3Out || 0) - Number(p3Next || 0));
    const raw = isReturn
        ? (dp * NCAAB_INJ_K_FIB * NCAAB_INJ_RUST_MULT)
        : -(dp * NCAAB_INJ_K_FIB);
    const spreadDelta = Number(Math.max(-6.5, Math.min(4.0, raw)).toFixed(2));
    const totalDelta = Number((spreadDelta * NCAAB_INJ_TOT_MULT).toFixed(2));
    return { spreadDelta, totalDelta };
}

const NCAAB_SIGHTLINE_EFG_PENALTY = {
    campus: 0.0,
    neutral_arena: -0.8,
    ballroom: -2.4,
    dome: -2.8
};

// ==========================================
// NCAAB MODULE 7: INDOOR ARENA AIR DENSITY, BALL PSI ELEVATION & SIGHTLINE PHYSICS
// ==========================================
function calcNcaabArenaPhysics(envPayload = {}, venueMeta = {}) {
    const env = envPayload || {};
    const vm = venueMeta || {};
    const elevM = Number(env.elevation_m !== undefined ? env.elevation_m : (vm.elevation_m || 150));
    const elevFt = Math.round(elevM * 3.28084);

    const pHpa = env.pressure_hpa !== undefined && env.pressure_hpa !== null
        ? Number(env.pressure_hpa)
        : (1013.25 * Math.pow(1.0 - (2.25577e-5 * Math.max(0, elevM)), 5.25588));
    const tempK = 294.26;
    const Rd = 287.058;
    const rho = (pHpa * 100.0) / (Rd * tempK);

    const rawSight = String(env.sightline_type || vm.sightline_type || (vm.neutral_site ? "neutral_arena" : "campus")).toLowerCase();
    const sightlineType = (NCAAB_SIGHTLINE_EFG_PENALTY[rawSight] !== undefined) ? rawSight : "campus";
    const sightlineEfgDeltaPct = (env.sightline_efg_delta_pct !== undefined && env.sightline_efg_delta_pct !== null)
        ? Number(env.sightline_efg_delta_pct)
        : NCAAB_SIGHTLINE_EFG_PENALTY[sightlineType];

    const airRatioDrop = Math.max(0.0, (1.204 - rho) / 1.204);
    const ballPsiShiftPct = Number((airRatioDrop * 100.0).toFixed(2));
    const sightlineTotalPts = Number((sightlineEfgDeltaPct * 1.45).toFixed(2));

    const venueName = vm.venue_name || env.venue_name || "Campus Arena";
    const venueCity = vm.venue_city || env.venue_city || "";
    const venueState = vm.venue_state || env.venue_state || "";
    const venueLoc = [venueCity, venueState].filter(Boolean).join(", ");

    return {
        airDensityRho: Number(rho.toFixed(4)),
        pressureHpa: Number(pHpa.toFixed(1)),
        venueElevM: Math.round(elevM),
        venueElevFeet: elevFt,
        sightlineType,
        sightlineEfgDeltaPct: Number(sightlineEfgDeltaPct.toFixed(2)),
        sightlineTotalPts,
        ballPsiShiftPct,
        isNeutralSite: Boolean(vm.neutral_site || env.neutral_site),
        venueName,
        venueLocation: venueLoc,
        venueLabel: venueLoc ? `${venueName} (${venueLoc})` : venueName
    };
}

// ==========================================
// NCAAB MODULE 8: MTE COMPRESSION, B2B / 3-IN-3, TRAVEL & BODY-CLOCK TIP STRAIN
// ==========================================
function calcNcaabScheduleStrain(circPayload = {}, tipoffLocalHour = 19, isNeutralSite = false) {
    const c = circPayload || {};
    const awayTz = Number(c.away_tz_shift || 0);
    const homeTz = isNeutralSite ? Number(c.home_tz_shift || 0) : 0;
    const awayMiles = Number(c.away_travel_miles || 0);
    const homeMiles = isNeutralSite ? Number(c.home_travel_miles || 0) : 0;

    const awayB2B = Boolean(c.away_is_b2b || c.short_week_flag);
    const homeB2B = Boolean(c.home_is_b2b);
    const awayG4 = Number(c.away_games_in_4_days || (awayB2B ? 2 : 1));
    const homeG4 = Number(c.home_games_in_4_days || (homeB2B ? 2 : 1));
    const restDelta = Number(c.rest_differential_days || 0);

    function sideStrain(tz, miles, isB2b, g4) {
        const absTz = Math.abs(tz);
        const dirMult = tz > 0 ? 1.30 : (tz < 0 ? 0.85 : 1.0);
        const bodyHour = (tipoffLocalHour || 19) - tz;
        const earlyTrough = (absTz > 0 && bodyHour < 12.5) ? (12.5 - bodyHour) * 0.25 : 0.0;
        const mteLoad = (g4 >= 3 ? 1.35 : (isB2b ? 0.85 : 0.0));
        const travelLoad = (0.32 * absTz * dirMult) + (0.28 * (miles / 1000.0)) + earlyTrough;
        return travelLoad + mteLoad;
    }

    const awayStrain = sideStrain(awayTz, awayMiles, awayB2B, awayG4);
    const homeStrain = isNeutralSite ? sideStrain(homeTz, homeMiles, homeB2B, homeG4) : (homeG4 >= 3 ? 1.35 : (homeB2B ? 0.85 : 0.0));
    const netStrain = awayStrain - homeStrain - (0.28 * Math.max(-3, Math.min(3, -restDelta)));
    const phiCirc = Math.max(-1.75, Math.min(1.75, netStrain * 0.42));
    const fatigueTotalDrag = Number(Math.max(-4.5, -0.85 * ((awayB2B ? 1 : 0) + (homeB2B ? 1 : 0)) - 0.90 * ((awayG4 >= 3 ? 1 : 0) + (homeG4 >= 3 ? 1 : 0))).toFixed(2));

    return {
        phiCircadianPenalty: Number(phiCirc.toFixed(3)),
        circadianStrainIndex: Number(awayStrain.toFixed(3)),
        netStrainIndex: Number(netStrain.toFixed(3)),
        awayB2B,
        homeB2B,
        awayGamesIn4: awayG4,
        homeGamesIn4: homeG4,
        restDelta,
        fatigueTotalDragPts: fatigueTotalDrag,
        awayTravelMiles: Math.round(awayMiles),
        awayTzShift: awayTz
    };
}

// ==========================================
// NCAAB MODULE 11: 10-ZONE ELEVATION (NEUTRAL-SITE NET SYNC) + BENCH / ROTATION STAMINA
// ==========================================
function calcNcaabElevationAndFatigue(envPayload = {}, circPayload = {}, homeTel = {}, awayTel = {}, mode = "tip", intensitySlider = 0.0, isNeutralSite = false) {
    const env = envPayload || {};
    const c = circPayload || {};
    const venueElevM = Number(env.elevation_m || 150);
    const awayHomeElevM = (c.away_elev_m !== undefined && c.away_elev_m !== null) ? Number(c.away_elev_m) : 150;
    const homeHomeElevM = isNeutralSite
        ? ((c.home_elev_m !== undefined && c.home_elev_m !== null) ? Number(c.home_elev_m) : 150)
        : venueElevM;

    const awayDeltaFt = (venueElevM - awayHomeElevM) * 3.28084;
    const homeDeltaFt = (venueElevM - homeHomeElevM) * 3.28084;
    const netDeltaFt = awayDeltaFt - homeDeltaFt;
    const absFeet = Math.abs(netDeltaFt);
    const venueElevFt = venueElevM * 3.28084;

    const zones = [
        { maxFt: 100,   wz: 0.1, ascPt: -0.02, descPt: -0.01 },
        { maxFt: 200,   wz: 0.2, ascPt: -0.05, descPt: -0.02 },
        { maxFt: 300,   wz: 0.3, ascPt: -0.09, descPt: -0.03 },
        { maxFt: 500,   wz: 0.5, ascPt: -0.15, descPt: -0.05 },
        { maxFt: 800,   wz: 0.8, ascPt: -0.25, descPt: -0.08 },
        { maxFt: 1300,  wz: 1.3, ascPt: -0.42, descPt: -0.14 },
        { maxFt: 2100,  wz: 2.1, ascPt: -0.72, descPt: -0.24 },
        { maxFt: 3400,  wz: 3.4, ascPt: -1.18, descPt: -0.39 },
        { maxFt: 5500,  wz: 5.5, ascPt: -1.85, descPt: -0.62 },
        { maxFt: 99999, wz: 8.9, ascPt: -2.80, descPt: -0.95 }
    ];

    let activeZone = zones[0];
    let zoneIndex = 1;
    for (let i = 0; i < zones.length; i++) {
        if (absFeet <= zones[i].maxFt) {
            activeZone = zones[i];
            zoneIndex = i + 1;
            break;
        }
    }

    const isAscent = netDeltaFt >= 0;
    const halfCurve = isAscent ? [0.382, 1.618] : [1.618, 0.382];
    const highAltMult = (isAscent && zoneIndex >= 7 && venueElevFt >= 4200)
        ? (venueElevFt >= 6000 ? GOLDEN_RATIO_PHI : 1.382)
        : 1.0;
    const rawElevPts = (isAscent ? activeZone.ascPt : activeZone.descPt) * highAltMult;

    const hBench = Number((homeTel && homeTel.bench_min_pct !== undefined) ? homeTel.bench_min_pct : 31.0);
    const aBench = Number((awayTel && awayTel.bench_min_pct !== undefined) ? awayTel.bench_min_pct : 31.0);
    const benchFatigueHomePts = Math.max(-1.10, Math.min(1.10, -((hBench - aBench) * 0.055) * (zoneIndex >= 7 ? 1.35 : 1.0)));

    const modeScale = (mode === "tip")
        ? 0.0
        : (mode === "balls_deep"
            ? 1.0
            : Math.max(0.15, 1.0 + (intensitySlider * (FIBONACCI_TIERS.TIER_3 / FIBONACCI_TIERS.SUM_F))));

    const psiElevPts = Number((rawElevPts * modeScale).toFixed(3));
    const benchPtsActive = Number((benchFatigueHomePts * modeScale).toFixed(3));
    const restDelta = Number(c.rest_differential_days || 0);
    const isZone7Ascent = Boolean(isAscent && venueElevFt >= 4200 && netDeltaFt >= 1500);
    const hypoxicOverrideM13 = Boolean(isAscent && restDelta <= 0 && (zoneIndex >= 7 || isZone7Ascent));

    let elevTotalDrag = 0.0;
    if (venueElevFt >= 4200 && Math.max(awayDeltaFt, homeDeltaFt) >= 1500) {
        elevTotalDrag = Number(Math.max(-4.5, -0.55 * activeZone.wz - (venueElevFt >= 6000 ? 0.90 : 0.0)).toFixed(2));
    }

    return {
        zoneNumber: zoneIndex,
        wzWeight: activeZone.wz,
        deltaFeet: Math.round(netDeltaFt),
        awayDeltaFeet: Math.round(awayDeltaFt),
        homeDeltaFeet: Math.round(homeDeltaFt),
        venueElevFeet: Math.round(venueElevFt),
        direction: isAscent ? "ASCENT" : "DESCENT",
        isZone7Ascent,
        halfCurve,
        psiElevPts,
        rawPsiElevPts: Number(rawElevPts.toFixed(3)),
        benchFatigueHomePts: benchPtsActive,
        homeBenchPct: Number(hBench.toFixed(1)),
        awayBenchPct: Number(aBench.toFixed(1)),
        hypoxicOverrideM13,
        elevationTotalDragPts: elevTotalDrag
    };
}

// ==========================================
// NCAAB MODULE 12: STEALS, BLOCKS, TURNOVER VALUE & PBP CLUTCH FREE-THROW CLOSER MATRIX
// ==========================================
function calcNcaabTurnoverBlockCloser(teamTelemetry = {}, mode = "balls_deep", intensitySlider = 0.0) {
    const home = (teamTelemetry && teamTelemetry.home) || {};
    const away = (teamTelemetry && teamTelemetry.away) || {};

    const hStl = Number(home.stl_pct !== undefined ? home.stl_pct : 9.2);
    const aStl = Number(away.stl_pct !== undefined ? away.stl_pct : 9.2);
    const hBlk = Number(home.blk_pct !== undefined ? home.blk_pct : 9.0);
    const aBlk = Number(away.blk_pct !== undefined ? away.blk_pct : 9.0);
    const hTovNet = Number(home.net_tov_pct !== undefined ? home.net_tov_pct : 0.0);
    const aTovNet = Number(away.net_tov_pct !== undefined ? away.net_tov_pct : 0.0);

    const hFtPct = Number(home.ft_pct !== undefined ? home.ft_pct : 72.0);
    const aFtPct = Number(away.ft_pct !== undefined ? away.ft_pct : 72.0);
    const hClutchFt = Number(home.clutch_ft_pct !== undefined ? home.clutch_ft_pct : hFtPct);
    const aClutchFt = Number(away.clutch_ft_pct !== undefined ? away.clutch_ft_pct : aFtPct);
    const hCm = Number(home.clutch_margin || 0.0);
    const aCm = Number(away.clutch_margin || 0.0);
    const hCtov = Number(home.clutch_tov || 0.0);
    const aCtov = Number(away.clutch_tov || 0.0);
    const hFtr = Number(home.ftr !== undefined ? home.ftr : 32.0);
    const aFtr = Number(away.ftr !== undefined ? away.ftr : 32.0);

    const netStealsPts = ((hStl - aStl) * 0.24) + ((hTovNet - aTovNet) * 0.16);
    const netBlocksPts = (hBlk - aBlk) * 0.14;
    const ftCloserWeight = 0.11 * (1.0 + Math.max(0, ((hFtr + aFtr) / 2.0) - 30.0) * 0.015);
    const netFtCloserPts = (hFtPct - aFtPct) * ftCloserWeight;

    // PBP Clutch Free Throw Factor & Clutch Full Closer (positive favors Home)
    const clutchFtEdgeHome = Number(Math.max(-2.0, Math.min(2.0, (hClutchFt - aClutchFt) * 0.14)).toFixed(3));
    const clutchFullEdgeHome = Number(Math.max(-2.5, Math.min(2.5, clutchFtEdgeHome + ((hCm - aCm) * 0.25) + ((hCtov - aCtov) * 0.45))).toFixed(3));

    const rawNetM12 = netStealsPts + netBlocksPts + netFtCloserPts;
    const modeScale = (mode === "tip")
        ? 0.0
        : (mode === "balls_deep"
            ? 1.0
            : Math.max(0.25, 1.0 + (intensitySlider * (FIBONACCI_TIERS.TIER_2 / FIBONACCI_TIERS.SUM_F))));

    const netM12Pts = Number(Math.max(-1.75, Math.min(1.75, rawNetM12 * 0.45 * modeScale)).toFixed(3));
    const homeFtWarning = (hClutchFt < 66.0 || hFtPct < 66.0);
    const awayFtWarning = (aClutchFt < 66.0 || aFtPct < 66.0);

    return {
        homeStlPct: Number(hStl.toFixed(1)),
        awayStlPct: Number(aStl.toFixed(1)),
        homeBlkPct: Number(hBlk.toFixed(1)),
        awayBlkPct: Number(aBlk.toFixed(1)),
        homeFtPct: Number(hFtPct.toFixed(1)),
        awayFtPct: Number(aFtPct.toFixed(1)),
        homeClutchFtPct: Number(hClutchFt.toFixed(1)),
        awayClutchFtPct: Number(aClutchFt.toFixed(1)),
        clutchFtEdgeHome,
        clutchFullEdgeHome,
        netStealsPts: Number(netStealsPts.toFixed(2)),
        netBlocksPts: Number(netBlocksPts.toFixed(2)),
        netFtCloserPts: Number(netFtCloserPts.toFixed(2)),
        netM12Points: netM12Pts,
        homeFtWarning,
        awayFtWarning
    };
}

// ==========================================
// NCAAB MODULE 13: SACRED GEOMETRY GLASS (OFFENSIVE + DEFENSIVE REBOUNDS) & HAVOC OVERLAY (M_RISE)
// ==========================================
function calcNcaabSacredGeometryGlass(gameData = {}, vegasHomeSpread = 0, rawHomeSpread = 0, elevMatrix = null) {
    const home = (gameData.team_telemetry && gameData.team_telemetry.home) || {};
    const away = (gameData.team_telemetry && gameData.team_telemetry.away) || {};

    const homeIsUnderdog = vegasHomeSpread > 0;
    const dogTel = homeIsUnderdog ? home : away;
    const favTel = homeIsUnderdog ? away : home;

    let normDivergence = 0.0;
    const favPollRank = (favTel.poll_rank !== undefined && favTel.poll_rank !== null) ? Number(favTel.poll_rank) : null;
    const favPowerRank = (favTel.power_rank !== undefined && favTel.power_rank !== null) ? Number(favTel.power_rank) : null;
    const dogStreak = Number(dogTel.active_win_streak || 0);
    const favStreak = Number(favTel.active_win_streak || 0);

    if (favPollRank !== null && favPowerRank !== null) {
        normDivergence = Math.max(-1.35, Math.min(1.35, (favPowerRank - favPollRank) / 25.0));
    } else {
        const streakDiff = Math.max(-5, Math.min(5, dogStreak - favStreak));
        normDivergence = Math.max(-1.0, Math.min(1.35, (0.18 * streakDiff) + (homeIsUnderdog && !gameData.neutral_site ? 0.35 : 0.0)));
    }

    const hOreb = Number(home.oreb_pct !== undefined ? home.oreb_pct : 29.0);
    const aOreb = Number(away.oreb_pct !== undefined ? away.oreb_pct : 29.0);
    const hDreb = Number(home.dreb_pct !== undefined ? home.dreb_pct : 71.0);
    const aDreb = Number(away.dreb_pct !== undefined ? away.dreb_pct : 71.0);

    const dogOreb = homeIsUnderdog ? hOreb : aOreb;
    const dogDreb = homeIsUnderdog ? hDreb : aDreb;
    const favOreb = homeIsUnderdog ? aOreb : hOreb;
    const favDreb = homeIsUnderdog ? aDreb : hDreb;

    const netGlassHomePts = Number(Math.max(-1.85, Math.min(1.85, ((hOreb - aOreb) + (hDreb - aDreb)) * 0.11)).toFixed(2));
    const glassRatio = Number(Math.max(0.65, Math.min(1.45, (0.55 * (dogOreb / 29.0)) + (0.45 * (dogDreb / 71.0)))).toFixed(3));

    const dogStl = Number(dogTel.stl_pct !== undefined ? dogTel.stl_pct : 9.2);
    const dogBlk = Number(dogTel.blk_pct !== undefined ? dogTel.blk_pct : 9.0);
    const dogHavocRatio = Number(Math.max(0.65, Math.min(1.45, ((dogStl / 9.2) * 0.55) + ((dogBlk / 9.0) * 0.45))).toFixed(3));
    const combinedAmbushRatio = (0.62 * glassRatio) + (0.38 * dogHavocRatio);

    let spotScalar = 1.0;
    if (gameData.is_tournament || gameData.is_rivalry) spotScalar = 1.25;
    else if (homeIsUnderdog && !gameData.neutral_site && favPollRank !== null && favPollRank <= 25) spotScalar = 1.32;

    let deltaContext = Math.max(-1.618, Math.min(1.618, normDivergence * combinedAmbushRatio * spotScalar));

    let coachSyncBlocked = false;
    if (dogTel.hc_changed === true || dogTel.star_out_lock === true) {
        if (deltaContext > 0) {
            deltaContext = 0.0;
            coachSyncBlocked = true;
        }
    }

    let m11OverrideApplied = false;
    if (!homeIsUnderdog && elevMatrix && elevMatrix.hypoxicOverrideM13 && deltaContext > 0) {
        deltaContext = 0.0;
        m11OverrideApplied = true;
    }

    const Fn = Math.abs(vegasHomeSpread) <= 8.5 ? FIBONACCI_TIERS.TIER_1 : FIBONACCI_TIERS.TIER_2;
    const mRiseDelta = SACRED_PHI_OVER_PI * (Fn / FIBONACCI_TIERS.SUM_F) * deltaContext;
    const mRiseDog = 1.0 + mRiseDelta;
    const mRiseFav = 1.0 - mRiseDelta;

    const riseHomeSpreadAdj = Number(
        Math.max(-1.75, Math.min(1.75, ((homeIsUnderdog ? -1 : 1) * (mRiseDelta * 2.4)) - (netGlassHomePts * 0.40))).toFixed(2)
    );

    return {
        mRiseMultiplier: Number(mRiseDog.toFixed(4)),
        mRiseDog: Number(mRiseDog.toFixed(4)),
        mRiseFav: Number(mRiseFav.toFixed(4)),
        mRiseSignedHomeDelta: Number((homeIsUnderdog ? mRiseDelta : -mRiseDelta).toFixed(4)),
        deltaContext: Number(deltaContext.toFixed(3)),
        homeOrebPct: Number(hOreb.toFixed(1)),
        awayOrebPct: Number(aOreb.toFixed(1)),
        homeDrebPct: Number(hDreb.toFixed(1)),
        awayDrebPct: Number(aDreb.toFixed(1)),
        dogOrebPct: Number(dogOreb.toFixed(1)),
        dogDrebPct: Number(dogDreb.toFixed(1)),
        favOrebPct: Number(favOreb.toFixed(1)),
        favDrebPct: Number(favDreb.toFixed(1)),
        netGlassHomePts,
        glassRatio,
        dogHavocRatio,
        riseHomeSpreadAdj,
        m11OverrideApplied,
        coachSyncBlocked
    };
}

// ==========================================
// NCAAB LAYER 2: VERIFIED BLOCK 3 CONVERGENCE GATEKEEPER + AUTO POSTSEASON MODE (1:1 WITH ncaab_core_engine.py v336.0)
// ==========================================
function calcNcaabBlock3Convergence(gameData = {}, vegasHomeSpread = 0, fairHomeTip = 0, vegasTotal = 144.5, fairTotTip = 144.5, m8 = {}, m11 = {}, m12 = {}) {
    const home = (gameData.team_telemetry && gameData.team_telemetry.home) || {};
    const away = (gameData.team_telemetry && gameData.team_telemetry.away) || {};
    const vm = gameData.v250_model || {};
    const env = gameData.environmental_payload || {};

    const regime = String(gameData.postseason_regime || vm.postseason_regime || "REGULAR").toUpperCase();
    const isMm = (regime === "MARCH_MADNESS");
    const isCt = (regime === "CONF_TOURNEY");
    const isDome = (String(gameData.sightline_type || env.sightline_type || "").toLowerCase() === "dome");

    const isTop25 = Boolean(gameData.is_top25 || (home.poll_rank && home.poll_rank <= 25) || (away.poll_rank && away.poll_rank <= 25));
    const pickHome = (Number(vegasHomeSpread) - Number(fairHomeTip)) >= 0.0;
    const pickLine = pickHome ? Number(vegasHomeSpread) : -Number(vegasHomeSpread);
    const spGap = Number(Math.abs(Number(vegasHomeSpread) - Number(fairHomeTip)).toFixed(2));
    const divCap = isTop25 ? NCAAB_DIV_CAP_TOP25_SP : NCAAB_DIV_CAP_UNRANKED_SP;
    const isDivQ = spGap > divCap;
    const isBlowout = Math.abs(pickLine) > NCAAB_BLOWOUT_CAP;

    const minGp = Math.min(Number(home.games_played || 0), Number(away.games_played || 0));
    const isMature = (vm.is_mature !== undefined) ? Boolean(vm.is_mature) : (minGp >= 11);
    const isConfPlay = (vm.is_conf_play !== undefined) ? Boolean(vm.is_conf_play) : Boolean(home.conference && away.conference && String(home.conference) === String(away.conference));

    const hs = Number(home.signed_streak !== undefined ? home.signed_streak : (home.active_win_streak || 0));
    const as_ = Number(away.signed_streak !== undefined ? away.signed_streak : (away.active_win_streak || 0));
    const hotHome = (hs >= 3 && as_ <= 1);
    const hotAway = (as_ >= 3 && hs <= 1);
    const fightHot = (pickHome && hotAway) || ((!pickHome) && hotHome);
    const agreeHot = (pickHome && hotHome) || ((!pickHome) && hotAway);

    const aB2b = Boolean(m8.awayB2B);
    const hB2b = Boolean(m8.homeB2B);
    const aG4 = Number(m8.awayGamesIn4 || 1);
    const hG4 = Number(m8.homeGamesIn4 || 1);
    const isZ7 = Boolean(m11.isZone7Ascent);
    const physOk = (pickHome && (isZ7 || (aB2b && !hB2b) || (aG4 >= 3 && hG4 < 3))) ||
                   ((!pickHome) && ((hB2b && !aB2b) || (hG4 >= 3 && aG4 < 3)));

    const cftEdge = Number(m12.clutchFtEdgeHome || 0);
    const cfullEdge = Number(m12.clutchFullEdgeHome || 0);
    const agreeCft = (pickHome === (cftEdge >= 0.0)) && (Math.abs(cftEdge) >= 0.35);
    const agreeCfull = (pickHome === (cfullEdge >= 0.0)) && (Math.abs(cfullEdge) >= 0.45);

    let pzEdgeHome = (vm.pz_edge_home !== undefined && vm.pz_edge_home !== null) ? Number(vm.pz_edge_home) : 0.0;
    if (vm.pz_edge_home === undefined) {
        const lgSec = Number(vm.lg_sec || 17.5);
        const hS70 = lgSec + 0.70 * (Number(home.off_sec_poss || lgSec) - lgSec) + 0.30 * (Number(away.def_sec_poss || lgSec) - lgSec);
        const aS70 = lgSec + 0.70 * (Number(away.off_sec_poss || lgSec) - lgSec) + 0.30 * (Number(home.def_sec_poss || lgSec) - lgSec);
        const possClk = Math.max(56.0, Math.min(82.0, 2400.0 / Math.max(28.0, hS70 + aS70)));
        const hSt = away.is_pressure_def ? Number(home.vs_press || 0) : (away.is_zone_def ? Number(home.vs_zone || 0) : 0.0);
        const aSt = home.is_pressure_def ? Number(away.vs_press || 0) : (home.is_zone_def ? Number(away.vs_zone || 0) : 0.0);
        pzEdgeHome = Number(Math.max(-2.5, Math.min(2.5, ((hSt - aSt) * (possClk / 100.0)) * 0.45)).toFixed(3));
    }
    const agreePz = (pickHome === (pzEdgeHome >= 0.0)) && (Math.abs(pzEdgeHome) >= 0.35);
    const agreePzStrict = (pickHome === (pzEdgeHome >= 0.0)) && (Math.abs(pzEdgeHome) >= 0.40);

    const hasPricedInj = (Math.abs(Number(home.star_injury_delta || 0)) >= 0.1) || (Math.abs(Number(away.star_injury_delta || 0)) >= 0.1);
    const spSteamHome = Number(gameData.spread_steam_home || 0);
    const steamForPick = Number((pickHome ? -spSteamHome : spSteamHome).toFixed(1));
    const revSteamSpVeto = (!hasPricedInj) && (steamForPick <= NCAAB_REV_STEAM_SPREAD_VETO);

    let spTier = "TOO_CLOSE", convTier = "TEASE", convLabel = "", convPriority = 0.0, hotStreakVeto = false, reverseSteamVeto = false;
    if (isDivQ) {
        spTier = "DIVERGENCE";
        convTier = "DIVERGENCE";
        convLabel = `MARKET DIVERGENCE (${spGap.toFixed(1)} pts)`;
    } else if (isBlowout) {
        spTier = "TOO_CLOSE";
        convTier = "BLOWOUT_CAP";
    } else if (agreeHot) {
        spTier = "TOO_CLOSE";
        convTier = "HOT_STREAK_VETO";
        convLabel = "HOT-STREAK VETO (3+W Chalk)";
        hotStreakVeto = true;
    } else if (fightHot && agreeCft && (isMature || isMm || isCt) && minGp >= 9 && spGap >= 1.5 && Math.abs(Number(vegasHomeSpread)) <= 12.5) {
        spTier = "SMASH";
        convTier = "TIER_A_X7";
        convLabel = isCt ? "X7 FADE HOT + CFT (ALT +4.5)" : "X7 FADE HOT + CLUTCH FT (65.4% Conf)";
        convPriority = Number(((isCt ? 350.0 : 500.0) + spGap).toFixed(2));
    } else if (isConfPlay && isMature && spGap >= 1.5 && Math.abs(Number(vegasHomeSpread)) <= 6.5 && agreeCfull && agreePzStrict) {
        if (isCt) {
            spTier = "TOO_CLOSE";
            convTier = "CT_SPREAD_GUARD";
            convLabel = "CONF TOURNEY SPREAD GUARD";
        } else {
            spTier = "SMASH";
            convTier = "TIER_B_X10";
            convLabel = "X10 TIGHT CLOSER + PRESS/ZONE";
            convPriority = Number((400.0 + spGap).toFixed(2));
        }
    } else if (isConfPlay && isMature && agreePz && (Math.abs(pzEdgeHome) >= 0.45) && spGap >= 1.75 && !((cftEdge * (pickHome ? 1.0 : -1.0)) <= -0.35)) {
        if (isMm || isCt) {
            spTier = "TOO_CLOSE";
            convTier = "POST_STYLE_GUARD";
            convLabel = "TOURNEY STYLE GUARD (X5 OFF)";
        } else {
            spTier = "SMASH";
            convTier = "TIER_E_X5";
            convLabel = "X5 PRESS/ZONE STYLE EDGE (CONF MATURE)";
            convPriority = Number((100.0 + spGap).toFixed(2));
        }
    }

    if (spTier === "SMASH" && revSteamSpVeto) {
        spTier = "TOO_CLOSE";
        convTier = "REVERSE_STEAM_VETO";
        convLabel = `REVERSE STEAM VETO (${steamForPick > 0 ? "+" : ""}${steamForPick.toFixed(1)} pts)`;
        convPriority = 0.0;
        reverseSteamVeto = true;
    }

    const slowPace = Math.min(Number(home.pace_poss || 68.5), Number(away.pace_poss || 68.5));
    const avgPace = (Number(home.pace_poss || 68.5) + Number(away.pace_poss || 68.5)) / 2.0;
    const avgFtr = (Number(home.ftr || 32.0) + Number(away.ftr || 32.0)) / 2.0;
    const totDir = Number(fairTotTip) < Number(vegasTotal) ? "U" : "O";
    const totGap = Number(Math.abs(Number(fairTotTip) - Number(vegasTotal)).toFixed(2));
    const totDivQ = totGap > NCAAB_DIV_CAP_TOTAL;
    const totSteam = Number(gameData.total_steam || 0);
    const totSteamForPick = Number((totDir === "U" ? -totSteam : totSteam).toFixed(1));
    const revSteamTotVeto = (!hasPricedInj) && (totSteamForPick <= NCAAB_REV_STEAM_TOTAL_VETO);

    let totTier = "TOO_CLOSE", totTriggerLabel = "", totPriority = 0.0, totReverseSteamVeto = false;
    if (totDivQ) {
        totTier = "DIVERGENCE";
        totTriggerLabel = `TOTAL DIVERGENCE (${totGap.toFixed(1)} pts)`;
    } else if (isMature && totDir === "U" && isDome && totGap >= 2.5) {
        totTier = "SMASH";
        totTriggerLabel = "DOME SIGHTLINE UNDER (80% 5Yr)";
        totPriority = Number(((isCt ? 460.0 : (isMm ? 340.0 : 235.0)) + totGap).toFixed(2));
    } else if (isConfPlay && isMature && totDir === "U" && slowPace <= 65.0 && avgPace <= 68.5 && avgFtr <= 35.0 && totGap >= 3.0) {
        totTier = "SMASH";
        totTriggerLabel = "SLOW-GRIND UNDER (<=65.0)";
        totPriority = Number(((isCt ? 450.0 : (isMm ? 320.0 : 185.0)) + totGap).toFixed(2));
    } else if ((isConfPlay || isMm || isCt) && isMature && totDir === "U" && avgPace >= 71.5 && Number(vegasTotal) >= 152.5 && totGap >= 2.5) {
        totTier = "SMASH";
        totTriggerLabel = "FAST-TEMPO FADE UNDER (60% OOS)";
        totPriority = Number((((isMm || isCt) ? 310.0 : 220.0) + totGap).toFixed(2));
    } else if (isMature && totDir === "U" && isZ7 && avgPace <= 71.0 && totGap >= (isConfPlay ? 2.5 : 4.5)) {
        totTier = "SMASH";
        totTriggerLabel = "ZONE-7 MOUNTAIN UNDER";
        totPriority = Number((210.0 + totGap).toFixed(2));
    }

    if (totTier === "SMASH" && revSteamTotVeto) {
        totTier = "TOO_CLOSE";
        totTriggerLabel = `REVERSE STEAM VETO (${totSteamForPick > 0 ? "+" : ""}${totSteamForPick.toFixed(1)} tot)`;
        totPriority = 0.0;
        totReverseSteamVeto = true;
    }

    return {
        postseasonRegime: regime,
        spTier, convTier, convLabel, convPriority, hotStreakVeto, reverseSteamVeto, steamForPick,
        isDivQ, pzEdgeHome, isMature, minGp, totDir, totGap, totTier, totDivQ, totTriggerLabel, totPriority, totReverseSteamVeto
    };
}

// ==========================================
// NCAAB MODULE 9: LAYER 1 PURE M0 SPREAD & T1 ASYMMETRIC TEMPO TOTAL (v335)
// ==========================================
function calcNcaabFairMargin(gameData = {}, m7 = {}, m8 = {}, m11 = {}, m12 = {}, mode = "tip", vegasHomeSpread = null, intensitySlider = 0.0) {
    const home = (gameData.team_telemetry && gameData.team_telemetry.home) || {};
    const away = (gameData.team_telemetry && gameData.team_telemetry.away) || {};
    const isNeutral = Boolean(gameData.neutral_site || (m7 && m7.isNeutralSite));
    const hfaBase = isNeutral ? 0.0 : (gameData.hfa_base !== undefined ? Number(gameData.hfa_base) : NCAAB_HFA_BASE);

    const hPace = Number(home.pace_poss !== undefined ? home.pace_poss : 68.5);
    const aPace = Number(away.pace_poss !== undefined ? away.pace_poss : 68.5);
    const lgPace = Number((gameData.v250_model && gameData.v250_model.lg_pace) || 68.5);
    const projPoss = Math.max(56.0, Math.min(82.0, hPace + aPace - lgPace));

    const hAdjO = Number(home.adj_o !== undefined ? home.adj_o : 105.5);
    const hAdjD = Number(home.adj_d !== undefined ? home.adj_d : 105.5);
    const aAdjO = Number(away.adj_o !== undefined ? away.adj_o : 105.5);
    const aAdjD = Number(away.adj_d !== undefined ? away.adj_d : 105.5);

    const netRatingDiff = (hAdjO - hAdjD) - (aAdjO - aAdjD);
    const starInjDiff = Number(away.star_injury_delta || 0) - Number(home.star_injury_delta || 0);

    // Pure Layer 1 M0 Clean Ridge Spread (Zero betting feedback, zero 3PT-luck noise)
    const legacyTipHomeSpread = Number((-(projPoss / 100.0) * netRatingDiff - hfaBase + starInjDiff).toFixed(2));
    const lockedFairHome = (gameData.v250_model && gameData.v250_model.fair_home_sp !== undefined && gameData.v250_model.fair_home_sp !== null)
        ? Number(gameData.v250_model.fair_home_sp)
        : null;
    const pureTipHomeSpread = (lockedFairHome !== null && !isNaN(lockedFairHome)) ? lockedFairHome : legacyTipHomeSpread;

    const hasVegas = (vegasHomeSpread !== null && vegasHomeSpread !== undefined && !isNaN(vegasHomeSpread));
    const refVegas = hasVegas ? Number(vegasHomeSpread) : pureTipHomeSpread;
    const m13 = calcNcaabSacredGeometryGlass(gameData, refVegas, pureTipHomeSpread, m11);

    let fairHomeSpread = pureTipHomeSpread;
    if (mode !== "tip") {
        const m11Adj = Number(m11.psiElevPts || 0) + Number(m11.benchFatigueHomePts || 0);
        const m12Adj = -Number(m12.netM12Points || 0);
        const m13Adj = Number(m13.riseHomeSpreadAdj || 0);
        const cappedOverlay = Math.max(-2.75, Math.min(2.75, m11Adj + m12Adj + m13Adj));
        let candidateBd = pureTipHomeSpread + cappedOverlay;

        const tipEdge = pureTipHomeSpread - refVegas;
        if (hasVegas && tipEdge !== 0) {
            const bdEdge = candidateBd - refVegas;
            if (Math.sign(bdEdge) !== Math.sign(tipEdge)) {
                candidateBd = refVegas + (Math.sign(tipEdge) * Math.min(0.25, Math.abs(tipEdge)));
            }
        }
        fairHomeSpread = candidateBd;
    }

    // Layer 1 T1 Centered 55/45 Box Tempo Total (v338.4 — 1:1 with ncaab_core_engine.py v338.2; kills phantom Under bias)
    const lgPpp100 = Number((gameData.v250_model && gameData.v250_model.lg_ppp100) || 105.5);
    const lockedFairTot = (gameData.v250_model && gameData.v250_model.fair_tot !== undefined && gameData.v250_model.fair_tot !== null)
        ? Number(gameData.v250_model.fair_tot)
        : null;
    const slowP = Math.min(hPace, aPace);
    const fastP = Math.max(hPace, aPace);
    const possAsym = Math.max(56.0, Math.min(82.0, (hPace + aPace - lgPace) - 0.10 * (Math.abs(fastP - slowP) - NCAAB_PACE_DIFF_MEAN)));
    const rawTotAsym = (possAsym / 100.0) * (hAdjO + aAdjD + aAdjO + hAdjD - (2.0 * lgPpp100));
    const homeInjTot = Number(home.star_injury_total_delta !== undefined ? home.star_injury_total_delta : (Number(home.star_injury_delta || 0) * NCAAB_INJ_TOT_MULT));
    const awayInjTot = Number(away.star_injury_total_delta !== undefined ? away.star_injury_total_delta : (Number(away.star_injury_delta || 0) * NCAAB_INJ_TOT_MULT));
    const pureTipTotal = (lockedFairTot !== null && !isNaN(lockedFairTot))
        ? lockedFairTot
        : Number(Math.max(108.0, Math.min(188.0, rawTotAsym + homeInjTot + awayInjTot)).toFixed(1));

    return {
        fairHomeSpread: Number(fairHomeSpread.toFixed(2)),
        rawTelemetrySpread: Number(pureTipHomeSpread.toFixed(2)),
        pureTipTotal,
        projectedPossessions: Number(projPoss.toFixed(1)),
        asymPossessions: Number(possAsym.toFixed(1)),
        slowPace: Number(slowP.toFixed(1)),
        hfaApplied: hfaBase,
        starInjuryDiff: Number(starInjDiff.toFixed(2)),
        m13Details: m13,
        mRiseMultiplier: m13.mRiseMultiplier
    };
}

// ==========================================
// NCAAB MODULE 3: FOUL-CLUSTER HOOKS & BALLS DEEP SAFE CUSHION LADDER
// ==========================================
function calcNcaabSafeSpreadLadder(baseLine, modelFairLine, baseOdds = -110) {
    const line = Number(baseLine || 0);
    const fair = Number(modelFairLine !== undefined ? modelFairLine : line);
    const bo = Number(baseOdds || -110) || -110;
    const probFn = (gap) => Math.max(0.01, Math.min(0.99, 1.0 / (1.0 + Math.exp(-NCAAB_SPREAD_LOGISTIC_K * gap))));
    const baseProb = probFn(line - fair);

    const cushionLine = Math.floor(line + 4.0) + 0.5;
    const ptsBought = Number((cushionLine - line).toFixed(1));
    const altOdds = ptsBought <= 4.0 ? -185 : -200;

    const foulClusters = [3, 4, 5, 6, 7, 8, 10];
    let clusterBonus = 0.0;
    const crossed = [];
    for (let i = 0; i < foulClusters.length; i++) {
        const fc = foulClusters[i];
        if ((line <= fc && fc < cushionLine) || (line <= -fc && -fc < cushionLine)) {
            clusterBonus += 0.015;
            crossed.push(`#${fc}`);
        }
    }
    const altProb = Math.min(0.96, Math.max(0.05, probFn(cushionLine - fair) + Math.min(0.05, clusterBonus)));
    const dTax = Math.max(0.01, calcImpliedProbability(altOdds) - calcImpliedProbability(bo));
    const merRatio = Number(((altProb - baseProb) / dTax).toFixed(2));
    const evObj = calcExpectedValueAndKelly(altProb, altOdds);
    const fmtAlt = `${cushionLine > 0 ? "+" : ""}${cushionLine.toFixed(1)}`;

    return {
        altLine: Number(cushionLine.toFixed(1)),
        altOdds,
        altProb,
        altProbPct: Number((altProb * 100.0).toFixed(1)),
        merRatio,
        isMerApproved: merRatio >= 1.15,
        altEvPct: Number(evObj.evPercentage.toFixed(2)),
        keyLabel: crossed.length > 0 ? `Foul-Cluster Cushion (${crossed.slice(0, 2).join("/")})` : "Hardwood +4.5 Cushion",
        altStr: `Alt ${fmtAlt} (${altOdds})`,
        tier2Line: null,
        tier2Mode: null,
        tier2Approved: false,
        tier2Label: ""
    };
}

// ==========================================
// NCAAB REGIME SAFE TOTALS ENGINE (SCALED FOR ~144-PT MEN'S CBB)
// ==========================================
function calcNcaabSafeTotal(vegasTotal, tipTotal, m7 = {}, m8 = {}, m11 = {}) {
    const vTot = Number(vegasTotal || tipTotal || NCAAB_TOTAL_INTERCEPT);
    const tTot = Number(tipTotal !== undefined && tipTotal !== null ? tipTotal : vTot);
    const tipDir = (tTot < vTot) ? "U" : "O";

    const elevDrag = Number((m11 && m11.elevationTotalDragPts) || 0);
    let bdTot = tTot + elevDrag;
    bdTot = (tipDir === "U") ? Math.min(vTot - 0.2, bdTot) : Math.max(vTot + 0.2, bdTot);

    const hasTightSightline = Number((m7 && m7.sightlineEfgDeltaPct) || 0) <= -1.5;
    const hasHeavyFatigue = Number((m8 && m8.fatigueTotalDragPts) || 0) <= -1.5;
    const hasHighAlt = Number((m11 && m11.zoneNumber) || 1) >= 7;

    let regime = "TIP_ALIGNED_SAFE";
    if (tipDir === "O" && vTot >= 152.5 && !hasTightSightline && !hasHeavyFatigue) {
        regime = "UPTEMPO_SAFE_OVER";
    } else if (tipDir === "U" && (vTot <= 134.5 || hasTightSightline || hasHeavyFatigue || hasHighAlt)) {
        regime = "GRIND_SAFE_UNDER";
    }

    const safeLine = (tipDir === "U") ? (Math.floor(vTot + 5.0) + 0.5) : (Math.floor(vTot - 5.0) + 0.5);
    const safeOdds = -175;
    const safeEdge = (tipDir === "U") ? (safeLine - bdTot) : (bdTot - safeLine);
    const probFn = (gap) => Math.max(0.01, Math.min(0.99, 1.0 / (1.0 + Math.exp(-NCAAB_TOTAL_LOGISTIC_K * gap))));
    const confirmBonus = (regime !== "TIP_ALIGNED_SAFE") ? 0.025 : 0.0;
    const safeProb = Math.min(0.95, Math.max(0.55, probFn(safeEdge) + confirmBonus));
    const safeEvObj = calcExpectedValueAndKelly(safeProb, safeOdds);

    return {
        regime,
        ballsDeepTotal: Number(bdTot.toFixed(1)),
        safeDir: tipDir,
        safeLine: Number(safeLine.toFixed(1)),
        safeOdds,
        safeProb,
        safeProbPct: Number((safeProb * 100.0).toFixed(1)),
        safeEvPct: Number(safeEvObj.evPercentage.toFixed(2)),
        safeLabel: `Alt ${tipDir} ${safeLine.toFixed(1)} (${safeOdds})`
    };
}

// ==========================================
// NCAAB DUAL-SLIDER DAVINCI GAME-SCRIPT SIMULATOR (±25 PT MARGIN / ±25 PT PACE-TOTAL)
// ==========================================
function calcNcaabDaVinciScript(baseHomeSpread, baseTotal, spreadDelta = 0.0, totalDelta = 0.0) {
    const baseSp = Number(baseHomeSpread || 0);
    const baseTot = Number(baseTotal || NCAAB_TOTAL_INTERCEPT);
    const sDelta = Math.max(-25.0, Math.min(25.0, Number(spreadDelta || 0)));
    const tDelta = Math.max(-25.0, Math.min(25.0, Number(totalDelta || 0)));

    const simHomeSpread = Number((baseSp + sDelta).toFixed(1));
    const simTotal = Number(Math.max(98.5, Math.min(210.5, baseTot + tDelta)).toFixed(1));
    const simHomePts = Math.max(40.0, Number(((simTotal - simHomeSpread) / 2.0).toFixed(1)));
    const simAwayPts = Math.max(40.0, Number(((simTotal + simHomeSpread) / 2.0).toFixed(1)));
    const simHomeMlProb = DixPixNcaabEngine.mlWinProb(0.0 - simHomeSpread);

    return {
        isCustom: (Math.abs(sDelta) >= 0.05 || Math.abs(tDelta) >= 0.05),
        spreadDelta: Number(sDelta.toFixed(1)),
        totalDelta: Number(tDelta.toFixed(1)),
        simHomeSpread,
        simAwaySpread: Number((-simHomeSpread).toFixed(1)),
        simTotal,
        simHomePts,
        simAwayPts,
        simHomeMlProb: Number(simHomeMlProb.toFixed(4)),
        simAwayMlProb: Number((1.0 - simHomeMlProb).toFixed(4)),
        simHomeMlPct: Number((simHomeMlProb * 100.0).toFixed(1)),
        simAwayMlPct: Number(((1.0 - simHomeMlProb) * 100.0).toFixed(1))
    };
}

const DixPixNcaabEngine = {
    league: "NCAAB",
    hfaBase: NCAAB_HFA_BASE,
    totalIntercept: NCAAB_TOTAL_INTERCEPT,
    logisticK: NCAAB_SPREAD_LOGISTIC_K,
    mlLogisticK: NCAAB_ML_LOGISTIC_K,
    totalLogisticK: NCAAB_TOTAL_LOGISTIC_K,
    plattLambdaSp: NCAAB_PLATT_LAMBDA_SP,
    plattLambdaTot: NCAAB_PLATT_LAMBDA_TOT,
    rawWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.logisticK * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    calibratedWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.logisticK * this.plattLambdaSp * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    winProb(pointGap) {
        return this.calibratedWinProb(pointGap);
    },
    mlWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.mlLogisticK * pointGap));
        return Math.max(0.005, Math.min(0.995, p));
    },
    rawTotalWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.totalLogisticK * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    calibratedTotalWinProb(pointGap) {
        const p = 1.0 / (1.0 + Math.exp(-this.totalLogisticK * this.plattLambdaTot * pointGap));
        return Math.max(0.01, Math.min(0.99, p));
    },
    totalWinProb(pointGap) {
        return this.calibratedTotalWinProb(pointGap);
    },
    arenaPhysics(envPayload, venueMeta) {
        return calcNcaabArenaPhysics(envPayload, venueMeta);
    },
    scheduleStrain(circPayload, tipHour, isNeutral) {
        return calcNcaabScheduleStrain(circPayload, tipHour, isNeutral);
    },
    elevationAndFatigue(envPayload, circPayload, homeTel, awayTel, mode, slider, isNeutral) {
        return calcNcaabElevationAndFatigue(envPayload, circPayload, homeTel, awayTel, mode, slider, isNeutral);
    },
    turnoverBlockCloser(teamTel, mode, slider) {
        return calcNcaabTurnoverBlockCloser(teamTel, mode, slider);
    },
    sacredGeometryGlass(gameData, vegasHomeSpread, rawHomeSpread, elevMatrix) {
        return calcNcaabSacredGeometryGlass(gameData, vegasHomeSpread, rawHomeSpread, elevMatrix);
    },
    block3Convergence(gameData, vegasHomeSpread, fairHomeTip, vegasTotal, fairTotTip, m8, m11, m12) {
        return calcNcaabBlock3Convergence(gameData, vegasHomeSpread, fairHomeTip, vegasTotal, fairTotTip, m8, m11, m12);
    },
    fairMargin(gameData, m7, m8, m11, m12, mode, vegasHomeSpread, slider) {
        return calcNcaabFairMargin(gameData, m7, m8, m11, m12, mode, vegasHomeSpread, slider);
    },
    keyAlt(baseLine, modelFairLine, baseOdds = -110) {
        return calcNcaabSafeSpreadLadder(baseLine, modelFairLine, baseOdds);
    },
    safeTotal(vegasTotal, tipTotal, m7, m8, m11) {
        return calcNcaabSafeTotal(vegasTotal, tipTotal, m7, m8, m11);
    },
    daVinciScript(baseHomeSpread, baseTotal, spreadDelta, totalDelta) {
        return calcNcaabDaVinciScript(baseHomeSpread, baseTotal, spreadDelta, totalDelta);
    },
    netReplacementDelta(p3Out, p3Next, isReturn, alreadyBaked) {
        return calcNcaabNetReplacementDelta(p3Out, p3Next, isReturn, alreadyBaked);
    }
};

// === END OF MATH_ENGINE.JS (v338.4) ===
