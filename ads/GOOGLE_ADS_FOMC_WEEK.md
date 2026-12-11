# Google Ads: FOMC week (NQ + ETH long + ETH short)

There are four ads, and each comes in two sizes. 9:16 runs on YouTube Shorts and Demand Gen; 16:9 runs on in-stream and Demand Gen. The videos are silent: record your voiceover to the timings below. Every ad sends people to **prntru.com/learn.html?src=gads**.

| Ad | Length | What it shows |
|---|---|---|
| A · FOMC week | ~36 s | All three trades (the main ad) |
| B · NQ | ~20 s | The NQ short, Dec 10 |
| C · ETH long | ~20 s | The ETH long from the hidden order block, Dec 9 |
| D · ETH short | ~20 s | The ETH short, Dec 10 |

The trades are real and come from the bot's own records:

| Trade | Entry → exit | Times (UTC) | Result |
|---|---|---|---|
| NQ short, 1m | 26,932.25 → 26,641.75 | 15:01 → 15:11, Dec 10 | +3.61R |
| ETH long, 15m (BEST2) | 1,416.42 → 1,504.14 | 04:29 → 14:46, Dec 9 | +5.92R |
| ETH short, 30m (BEST2) | 1,473.26 → 1,445.68 | 14:04 → 15:07, Dec 10 | +1.53R |

**FOMC timing.** The Fed decision was Dec 9 at 2 PM ET. The ETH long hit its target before the announcement, and the ETH short and the NQ trade came the next day. So say **"FOMC week"** or **"the day after FOMC."** Never say "we traded the announcement."

---

## Voiceover scripts

Speak calmly and plainly, like you are teaching. Don't hype. The words are written to pass review, so keep to them.

### A · FOMC week (~36 s)

| Time | On screen | You say |
|---|---|---|
| 0:00–0:03 | "FOMC week. Three setups. One plan." | "FOMC week. Three setups, and every one was planned the same way." |
| 0:03–0:12.5 | NQ replay | "NQ futures. Entry, stop and target written down before the order went in. Ten minutes later, target." |
| 0:12.5–0:22.5 | ETH long replay | "ETH, the night before the Fed. A hidden order block inside the third tap of the range. Limit order at the block, stop just beyond it." |
| 0:22.5–0:32 | ETH short replay | "The day after, the other side. Same process: entry, stop, target, then wait." |
| 0:32–0:36.5 | End card, prntru.com | "I teach this method step by step. Get the free trade plan at prntru.com." |

### B · NQ (~20 s)

| Time | You say |
|---|---|
| 0:00–0:02.5 | "Ten minutes on NQ. Here's what the chart showed." |
| 0:02.5–0:15.5 | "One-minute chart, the ten AM window. I don't chase. The entry, the stop and the target are set before the order goes in. Price comes to the level, and the plan does the rest." |
| 0:15.5–0:20 | "Learn to read the range. The free trade plan is at prntru.com." |

### C · ETH long (~20 s)

| Time | You say |
|---|---|
| 0:00–0:02.5 | "This is the block that held." |
| 0:02.5–0:15.5 | "ETH on the fifteen-minute chart. The range has three taps, and inside the third there's a hidden order block. That's where the limit order sits, with the stop just past the block, so if I'm wrong, I'm wrong small." |
| 0:15.5–0:20 | "I teach how to find these. Get the free trade plan at prntru.com." |

### D · ETH short (~20 s)

| Time | You say |
|---|---|
| 0:00–0:02.5 | "The day after FOMC." |
| 0:02.5–0:15.5 | "Same plan, the other side. Thirty-minute chart, limit entry, the stop planned first. No guessing, no chasing the candle." |
| 0:15.5–0:20 | "Learn the method. Free trade plan at prntru.com." |

---

## Ad text (inside the character limits)

**Headlines (30 characters max):**
- Learn to Read the Range
- Free Trade Plan for Traders
- Plan Entry, Stop, Target
- NQ and Crypto Education
- The PRNTR Trade Plan
- Stop Chasing Candles

**Long headline (90 max):** "Learn the range method: plan the entry, stop and target before you trade. Free plan."

**Descriptions (90 max):**
- "Free trading education: position size, stop placement and three chart examples explained."
- "Education only. Trading involves risk of loss. Get the free PRNTR trade plan."

**Call to action:** "Learn more" or "Sign up". Don't use "Buy now"; the conversion is the free plan signup.

---

## What gets trading ads rejected (and what these ads avoid)

- **No dollar P&L, no account screenshots, no "I made $X."** Google's misrepresentation policy treats these as income claims. The ads and the landing page show charts and the method only.
- **No leverage numbers** (20x, 50x), **no "passive income"**, **no "the bot trades for you"**, **no "guaranteed"**, **no win-rate claims.**
- **No "signals" offer in the ad.** Selling trade signals, or anything that looks like automated trading or managing money, is a financial product, and Google may require certification or verification for it. The ad sells **education** (the free plan, then the course).
- **Crypto.** Ads that teach about crypto are generally allowed. Ads for exchanges, wallets or "buy this coin" need Google certification. Don't link BloFin, Bitunix or any exchange referral from the landing page.
- **The disclaimer stays on screen the whole time:** "Education only. Not financial advice. Trading involves risk of loss." The end card adds: "Selected examples. Not every trade wins."

I can't promise Google approves any ad. Reviews depend on your country and account history, and financial ads sometimes get the "Limited" status. These ads stay on the safe side of the published policies. If one gets disapproved, send me the exact reason and I'll fix that part.

## The website

**Why a separate page.** The home page (index.html) shows P&L screenshots, dollar totals, leverage numbers and exchange referral links. Sending conversion ads there risks a "Misrepresentation" or "Unreliable claims" suspension. The ad page is `learn.html`:

- It has no link to the home page. Its only links are the free-plan form, the course page, the application, Terms and Privacy.
- It has no dollar P&L, no leverage numbers and no exchange links.
- It shows the three trades as chart examples, with the note "Selected examples… not every trade wins."
- It states clearly what you are: education, no money management, no personal advice. The full risk disclosure is in the footer.
- The free-plan form is the conversion (a "Lead" goal). When someone signs up, it sends Google Ads a conversion, once you paste your tag id and label into `config.js` under `googleAds`. Until then, no Google tag loads.

**What you should do too:**
1. In Google Ads, set the final URL to `https://prntru.com/learn.html?src=gads`. Turn **off** automatically created assets and "final URL expansion," so Google doesn't send people to the home page.
2. Fill in the advertiser verification Google asks for, using your real business name.
3. Leave the home page as it is for organic traffic. Before you ever point ads at it, remove the P&L screenshots, dollar totals, leverage numbers and exchange referral links, or move them behind the application.
