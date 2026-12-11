# Lars audit, 2026-12-11: how Lars takes a trade vs what the bot does

Two passes, four reviewers. Pass 1: the mentorship notes and all 214 graded calls against the code. Pass 2: an
independent check of every code claim under the live settings, and an end-to-end read of every source pass 1 skipped.
Nothing here was replayed: trade counts are read from what Lars cites, not measured. Line numbers are of commit 7602d2e.

# Draft audit claims: where tct-nq-bot differs from how Lars trades (to be verified)

Live server settings (confirmed from the boot log 2026-12-11): MIN_RR=3 TCT_MIN_RR=3 EQ_SWITCH_RR=3 TCT_RB_MAX_RR=10
POI_STRICT=1 NO_NYOP_TARGET=1 LARS_DISPLACEMENT=1 LARS_RULES=1 FIB_DEEP_EQ=1 HOLD_TO_TARGET=1 HOLD_BE_AT_R=1
HOLD_PARTIAL_AT_R=3 NYOP_HTF_OK=0 BIAS_SWEEP_OK=0 DAY_EXT_FIX=0 RETEST_NEW_EXT=0 RB_BODY_1=0 RB_BODY_2=0.15 SMT_1M=1
STOP_WIDEN_PTS=10 TP_PULL_PTS=10(default) LIVE_TRADE_MODELS=ALL MIN_STOP_PTS=2.75 RB_REENTRY=0 LARS_BE=0 VWAP_LIMIT=0;
everything else is the Config default. Silver Bullet lanes are out of scope.

## Claims (C = code contradicts Lars)
C1  NO_NYOP_TARGET returns None for any setup whose target / minimum target is the NYOP, and for model NYOP
    (strategy.py ~2063-2065 in _rbr, ~2504 / ~2537 in _koc). Lars: NYOP is a normal target (20 of 108 RIGHT calls; 13 of
    25 pre-10:00), the NYOP scalp is a taught model. Not a target in PB4 or once taken.
C2  POI_STRICT (_poi_strict_ok ~1074-1093, applied ~1644) drops LIQ (swept session extreme), ORIGIN, fresh-RB and NYOP
    zones. Lars: "taking London highs = POI"; a liquidity sweep is a POI on its own.
C3  LIQ zones cover only session / day extremes (~1558-1570), not intraday equal highs/lows or HTF swing sweeps.
C4  smt2 ("double SMT") = pivot SMT + latest 15m SMT (~1598; smt.py htf_smt). Lars: two SMTs off a significant pivot on
    the same low timeframe. smt1_no_override (on under LARS_RULES, ~430) makes the strong form mandatory at five gates
    (~1628, 1648, 1816, 1856, 1882). Lars: SMT is confluence at a real POI (cited in 34 of 108 RIGHT calls); required
    only counter-context, for a 1m RB at an HTF POI, for an FVG-only POI, with no NQ POI, at a lesser level, 4th attempt.
C5  NYOP scalp gate (~1811-1821, against-bias branch ~1826-1849) needs SMT or ES-at-POI, then strong SMT. Lars needs: POI
    + NYOP untaken on the far side + ES has not taken its NYOP first + before 10:00. No SMT cited in 18 of 25 pre-10:00
    RIGHT calls.
C6  1m RB at a 15m+ RB needs SMT, then strong SMT (~1646-1651). Lars: needs a quality single-candle RB (or use the 3m RB
    of the same pivot); the mentorship says 1m "never at an HTF POI without SMT" (sources conflict?).
C7  second_rb is true only after the bot's own loss (self.last_loss, ~1662-1667). Lars takes the second RB whenever the
    first failed (front-ran the POI, stop-hunt spike), not lower in the same POI after a stop, not a late retest.
C8  _koc (~2373-2535): (a) needs manipulation on an earlier candle and one displacement candle straddling the open with a
    60% body; Lars: displacement is a leg, can be the same candle as the manipulation in a POI. (b) fires only on the
    displacement candle's close; Lars enters the KO-line retest 10-50 minutes later. (c) "untaken highs/lows beyond"
    blocks on any curve point (~2491-2500); Lars only on equal/triple highs or a key level just beyond the stop.
    (d) no FVG entry, no ES-led KO.
C9  LARS_DISPLACEMENT (larsdisp.py 9-19, 93-98; strategy ~2434-2455): does not place KO (RBR) / any RBR within 3 pts of an
    open, waits up to 30 candles for a displacement; stop forced to 1 pt beyond the 1m displacement candle. Lars: an RB at
    the key open is the priority entry (limit at RB start/EQ, stop beyond the RB); tiny 1m candle -> 3m open, 10-15 pts.
C10 PB3 / PB4 block of non-key-open trades lasts all session (~1857). Lars: first hour only.
C11 T6 (tradable ~1180-1183) requires a real POI and SMT for every TCT-family trade. Lars: SMT is confluence for TCT v1/v2.
C12 require_poi / POI_STRICT return None regardless of SMT (~1635, 1644). Lars: double strong SMT, or ES at an HQ POI +
    SMT, can replace the NQ POI.
C13 ko_block_min=10 removes every non-KOC setup 09:50-10:00 (~1447, 1520). Lars: only when price is not at a POI.
C14 Management: hold mode (book.py ~613-628, backtest.py ~99) skips be_px, LARS_BE, KO_BE and the trail; BE at 1R and half
    off at 3R. Lars: BE when first local liquidity / minimum target / NYOP trades, on a close through the KO, or ~6R;
    partial or BE ~10R; trail on a reconfirmation RB; exit on SMT against.
C15 Hold mode sets news handling to None for a resting limit and skips de-risk (book.py ~694-695, 613), and skips the
    "opposing POI reached before the fill cancels the limit" rule (~704). Lars does both.
C16 RB_BODY_1=0 makes every 1RBC "strong", so NL_WEAK_1M and the 0.5-0.618 fib test never bite (rb.py 89-103). Lars skips
    weak 1m RBs.
C17 Dead POIs: Lars = ~90% consumed, front-run then revisited, already tapped; a gap is a POI only at a reversal pivot.
    Code: an HTF RB is spent only by a close into the wick (structure.py ~64); every unfilled gap is a POI (~865-867).
C18 curve_against (~1617-1633): single SMT with OB/SD/LIQ blocked. Lars shorts under equal highs; blocks only when a key
    level (NYOP, daily KO, range extreme) sits just beyond the stop or ES is still driving at it.
C19 fast-move guard (~2053-2057, _fast_move ~1095-1111) blocks a 1m / single-candle RB after a fast run unless second RB or
    (double SMT and HTF RB). Lars's best trades sit at the end of fast runs.
C20 MIN_RR=3 / EQ_SWITCH_RR=3: Lars aims ~5R, moves to the EQ under 4R, lowest taken 4.2R in lessons, but 9 RIGHT calls
    are 2.7-4.95R. max_stop 30 (40 HTF): he took 32-66 pt stops in fast tape, calls 48 "too big for me".
C21 NYOP doji: levels.py:31 treats c == o as bullish; Lars: doji -> use the 3m.
C22 TCT_RB_MAX_RR=10 drops the opposite range point above 10R; Lars targets the opposite range point (16-22R) in lessons,
    first liquidity ~5R in the live week.

# Second audit, code pass (every claim checked against the code under the live settings; nothing was run)

Live settings as the code resolves them: LARS_RULES=1 turns on smt1_no_override, block_against_htf_smt, counter_smt,
fast_move_guard, nl_weak_1m, nl_day_eq 0.10, nl_against_dol, nl_both_ko, the fm_* rules, min_block 4, entry_end 13:00,
done_after 12:00, smt_exit_t4, max_target_skip_rr 5, ko_block_min 10 (strategy.py 402-437). Hold mode on. All models
traded, every day. LARS_REJECT = es_first, chop, pre_ko, nyop_done.

| # | Verdict | Where | Correction |
|---|---|---|---|
| C1 | confirmed | strategy 2063-2065, 2536-2538 | returns None (no other target is picked); plain TCT exempt; _target drops the NYOP only in PB4 |
| C2 | partly | 1074-1093, 1643-1645 | also drops P17, FIB, 5m RB, 5m FVG, 15m+ RBs under 2 pts, mitigated OBs, the KO / MNO band unless the open is inside the block |
| C3 | confirmed | 1557-1570; levels 140-168 | Asia / London / PD / PW, news data high/low, day extreme (dead live, see below) |
| C4 | partly | 1598, 1655; smt 66-86; 1025 | 8 gates, not 5: 1628, 1650, 1693, 1816, 1851, 1879-1884, day_off 1229 and 1498; es_poi also counts as strong |
| C5 | partly | 1804-1821; 1822-1847 | no-read branch needs SMT then smt2 / es_poi; against-bias branch needs no SMT; both moot live (C1 kills model NYOP) |
| C6 | confirmed | 1648-1653 | |
| C7 | partly | 1663-1668; 791-792 | armed by a LOSS of any model (not BE / SMT exit); 45 min, same side, within 3 pts |
| C8 | partly | 2397-2412; 2491-2501 | (b) it does place a limit at the open, but it rests only 15 min; (a)(c)(d) confirmed |
| C9 | partly | larsdisp 38-150; book 387; strategy 2436-2464 | only families KO and exactly RBR; KO (RBR) watched at any distance; book busy during the watch |
| C10 | confirmed | 1857; 636-661 | exceptions: KO (RBR), PB3 with-bias + strong SMT |
| C11 | partly | 1178-1181 | watch-only, not None; plain TCT carries no POI / SMT feats, so it is NEVER traded live |
| C12 | partly | 1635, 1644, 1606-1611 | ES at its 15/30/60m RB + SMT passes; double SMT alone does not |
| C13 | confirmed | 1447, 1523 | only the MNO KOC survives 09:50-10:00 |
| C14 | partly | book 613-630; backtest 99-114 | the SMT exit is active in hold (at 1R+); counter-SMT -> BE at 0.5R |
| C15 | confirmed | book 694-695, 704, 648-661 | |
| C16 | partly | rb 103-120 | RB_REQUIRE_STRONG is on: with RB_BODY_1=0 nothing is ever "weak" |
| C17 | partly | structure 64, 256-280; strategy 866-871 | gaps need age; FVG has no pivot test |
| C18 | partly | 1617-1633, 1879 | only against the bias; then the against-bias gate needs strong SMT anyway |
| C19 | confirmed | 2053-2057, 1095-1111 | |
| C20 | partly | 2042, 2514; book 417-422 | min R:R is re-checked AFTER stop +10 / TP -10: the target must be >= 3 x stop + 40 pts |
| C21 | confirmed | levels 31 | larsreject's own nyop() does use the 3m for a doji: the two reads disagree |
| C22 | confirmed | 1737, 1966, 1980 | |

## Interactions under the live settings (dead or always-on)
1. NO_NYOP_TARGET kills the NYOP model; with ko_block_min 10 almost nothing RB-based trades 09:30-10:00 (only with-bias
   PB1 / PB2, PB3 with strong SMT, the MNO KOC). Lars: 25 of his 108 RIGHT calls are in that half hour.
2. RB_BODY_1=0 + RB_REQUIRE_STRONG=1: the weak-1m rule, the 0.5-0.618 quality test and London's strong-RB test are dead.
3. MIN_RR=3 with the 10-pt buffers is a much higher real floor for small stops (10-pt stop -> the raw target must be 7R).
4. T6 makes plain TCT always watch-only.
5. ko_block_min 10 makes larsreject pre_ko dead. 6. entry_end 13:00 makes the late double-SMT rule dead.
7. DAY_EXT_FIX=0 makes "day high / low swept" dead; POI_STRICT makes every LIQ POI non-qualifying.
8. Hold mode: be_px, the NYOP breakeven, KO_BE, BE at 6R, the trail, the opposing-POI cancel and the news pull are dead.
9. The against-bias NYOP scalp can only fire in PB1. 10. LARS_DISPLACEMENT removes the KOC's 3m stop for tiny candles.

## Active gates the 22 claims missed
15m SMT against (1862, 2214); against the expectation needs strong SMT / TCT (1875-1885); middle 40-60% of the day range
without double SMT (1898); block under 4 pts, stop under 2.75 or over 30 (1893, 2042); retracement RB under the 0.5 fib
(1916-1924); retest pauses (1670-1696); ATH shorts (1768); opening gap on the stop side (2048); counter-SMT within 1R
(2060; backtest 101-112 cancels the limit); with-bias before 10:00 needs PB1 / PB2 (1822-1848); expectation failed ends the
side (1476-1502); no worse-price re-entry for 15 min after a win (1236-1241); KOC: 2419, 2424, 2428, 2431, 2476, 2484,
2510; TCT vs PO3 / parent extreme (1754, 2262-2270); limit pulled 13:00, cancelled halfway to target, flat 14:00, no scan
after 12:00 at +4R (backtest 88-148); 3 trades / 2 losses a day (book 165).

# Second audit, sources pass (all of lars_discussion D1-D6, lars_charts Ch1a/1b/2/3/4, CP week transcript, Lars's 46-trade LOG, FM rule check RC)

Verdict on the "Lars:" half of each claim in claims.md.

C1 SUPPORT. NYOP is a target ("my target of the short was simply the target of the PB2", D6 12-03). Not in PB4 (CP 37:25); no NYOP play once taken in PB1/PB2 (D3 Sep 23). NYOP also targeted after 10:00 (D6 10-02). RC NL-15 said NO_NYOP_TARGET "stays off"; live has it on.
C2 SUPPORT. "taking London highs is a liquidity POI = POI" (Ch3 p3); "liquidity sweep / That POI is a must" (D4 Sep 28). ORIGIN / NYOP zones: silent.
C3 SUPPORT. HTF swing-low sweep + SMT (D4); intraday "reversal poi since we took an important point of liquidity" (CP 09:33).
C4 SUPPORT. "double SMT ... 2 SMTs from a significant pivot" (Ch3 p113), never a 15m part. SMT = confluence (Ch1a p34; trades with none CP 38:13). REQUIRED: lesser level than the planned POI (D4); FVG-only POI (CP 34:51); no POI -> double strong SMT (Ch1a p67); 4th attempt (Ch3 p112); counter-trend relief (Ch1b p116). "1m RB at HTF POI needs SMT": NOT found. Reading: pivot to pivot at the same clock times, equal highs count (CP 50:53), unconfirmed until the RB (CP 41:56), spent after the rotation (CP 26:44), obvious pivots (Ch3 p109). Self-contradiction: "two SMTs on the same pivot, not back-to-back" (Ch2 P30) vs "just two SMTs make a double SMT" (Ch3 p30).
C5 SUPPORT mostly. NYOP scalps with POI + RB only, no SMT (CP 04:04, 19:21). ES-first avoid (Ch4 p62). Extra: context matters (CP 35:55). "Before 10:00" is not a rule.
C6 SUPPORT; "never without SMT" CONTRADICTED: 1m RB at HTF POI with no SMT "I would give it a chance" (CP 39:53, 04:38). Quality: "first 1m RB is not an entry / low quality RB ... 3m was the best" (D6 10-23).
C7 SUPPORT. Second RB after front-run / spike (Ch3 p97), after own stop (CP 05:36, 20:13). "Not lower in the same POI" contradicted by his own 29-30 Apr trades (LOG 36-38, 41-42); refused Sep 28 (Ch1b p88).
C8 (a) same candle SUPPORT (CP 23:04); "leg" NOT supported: wants "a good candle body" (CP 24:02). (b) retest limit, SL below the displacement candle's low (Ch4 p17), fills 1-52 min later. (c) SUPPORT. (d) FVG entry (D6 10-02, Ch3 p25); ES-only KO "I think so yes" (Ch4 p24).
C9 MIXED. RB at the open first (CP 07:49). "3m open" stop CONTRADICTED; displacement-candle wick IS his stated default (Ch1b p120) but "too risky ... extra room" (CP 44:30); swing low 12 pts (CP 24:08).
C10 MIXED (first hour only D4; "only ... KOC" in PB4 Ch3 p75; local plays at POIs 10:08-10:37 CP 45:58).
C11 SUPPORT, but all 8 TCT(RB) rows in his LOG carry SMT.
C12 MIXED.
C13 SUPPORT: "price is at no POI right before 10am KO = wait for KO" (Ch3 p2); his LOG has entries 09:50-09:57. Against at a POI: CP 38:28.
C14 SUPPORT. SL2BE when local range low taken (D2), when NYOP taken then run to 4-6R (Ch3 p84), KO close (CP 43:54). Nothing supports BE at 1R or half at 3R; he usually cashes whole at 5-7R (CP 28:10, 40:17). 18R: take profit, no BE (CP 59:15).
C15 Limit cancel SUPPORT (CP 51:26). News de-risk SILENT.
C16 SUPPORT but quality != body size: small-body same-candle rejection is good; weak 2nd-candle confirmation "no bueno" (Ch1a p67).
C17 SUPPORT (Ch4 p33 90% covered; Ch1a p23 front-run; Ch1a p46 gaps in a pivot). Use the unmitigated part (CP 01:04).
C18 SUPPORT. C19 SUPPORT (refused only without POI / DOL: Ch1a p71, Ch3 p53).
C20 "five as a minimum" (CP 19:53), EQ switch under 5R; taken 4.11R, 3.89R, ~3.8R; 2.7R approved (Ch3 p84). Stops: LOG max 29.25; 40.5, 32.25, 66 accepted on MNQ (Ch3 p107); "38.25 super large" (CP 38:34). Smallest block 4.25; 1.75 too tiny.
C21 SUPPORT (Ch1a p25). C22 SUPPORT: range point above 10R ("rr could be 35", CP 58:03); first liquidity ~5R applies to RBR.

## Rules not in the 22 claims
1 Blind limit with no RB when RR already 5 (D3). 2 Pre-open entries (D2, fill 09:29 D3). 3 Every trade is a limit; no chasing.
4 Never shrink the stop inside the RB; wick not body; cut size instead. 5 RB = the exact pivot wick; no 2m; mid-leg RB only with KO.
6 Entry: block start if it pays 5R else EQ; big block -> EQ. 7 ES gates: ES front-ran its supply -> no limit; SMT both sides -> context wins; bullish SMT at the local low cancels a KO short.
8 PB2 invalid by timing at 10:00. 9 Session target done before 10:00 -> no KO trade; no KO in a range / without target / without POI.
10 ATH / no POI: wait for reconfirmation, no resting limit. 11 Skip the RB short if price tapped the FVG EQ before retracing to the RB.
12 Counter-context: trade the pivot, not the later retest. 13 Time: wait after the first 2.5 h; not in the final hour; close if open at NY PM; two losses end the day.
14 After cashing: no immediate re-entry higher. 15 KO measured from the candle open. 16 Confluences: round number; first confirmation after the first hour.

## Lars contradicts himself on
double SMT definition; start vs EQ; pivot vs reconfirmation; second RB lower after a stop; KO stop; KO entry; minimum R:R; stop size; time cutoff; PB4; FVG; SMT without an NQ POI.
