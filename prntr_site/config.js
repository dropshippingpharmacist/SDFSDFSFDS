/* PRNTR.AI — the only file to edit when a link changes. */
window.PRNTR = {
  calendly: "https://calendly.com/prntru/veritymonitor-demo",     // owner's own call event (PRNTR Mentorship Call, 2026-12-01)
  // Whop checkout (owner 2026-11-15; owner 2026-11-17: every tier is listed with its checkout link on index.html#pricing):
  //   NEW PRICES (owner 2026-11-19; the bot made these plans in Whop, see /api/public/plans):
  //   1-on-1 $4,997 plan_wwwM0nv4YmXiP (2x$2,647 plan_05qKhVMoSEXPL, 3x$1,797 plan_ZD7oCYBJBkeEg)
  //   group  $2,997 plan_yjBlcz4KPr25y (2x$1,597 plan_QUJqlZl29maWL, 3x$1,097 plan_1Q9vTukg8I9Oj)
  //   course   $997 plan_aavYuuldKpAHf (2x$547 plan_kuML1BzRcltD7)
  // Signals (owner 2026-11-19, back on the site): $199/month plan_qZhOsWsXKotvW · $35/week plan_37VVXYkQwQwfz · $9.99 1-day pass plan_OPmpTjZTw9J6o.
  // The older signal plans ($125 / $300 / $500 and the first $9.99 / $35 ones) stay archived in Whop.
  leadEndpoint: "https://excellentnqtct-va.onrender.com/api/lead",      // the free-guide email signups (the bot keeps the list)
  applyEndpoint: "https://excellentnqtct-va.onrender.com/api/apply",    // every application is kept by the bot (see /pipeline)
  eventEndpoint: "https://excellentnqtct-va.onrender.com/api/event",    // "call booked" (stops the book-your-call reminders)
  formEndpoint: "",                                                      // optional extra copy: Formspree / Make / Zapier webhook
  signalsPlans: {},                                                      // signals Whop plan ids by key (signals.js): normally made by the bot in Whop; set here to override, e.g. { sig_cs_month_8999: "plan_..." }
  signalsDownsell: "https://whop.com/checkout/plan_qZhOsWsXKotvW",      // $199/month signals (Whop): on index.html#pricing with the course and the mentorship (owner 2026-11-24)
  instagram: "dropshippingpharmacist",                                  // without the @
  youtube: "DrMarcusBright",                                            // YouTube handle without the @ (youtube.com/@DrMarcusBright)
  tiktok: "",                                                            // TikTok handle without the @: the TikTok link shows on index.html only when this is set
  discord: "",                                                           // the free Discord is closed (owner 2026-11-28)
  vslLanding: "https://www.youtube.com/embed/dkllBVYwXZA",              // replace with the 5-8 min "apply" video when recorded
  vslBooked: "",                                                         // the 10-15 min "before our call" video
  minBudget: 1000,                                                       // '$1,000–$3,000' and up get a call (course $997 · group $2,997 · 1-on-1 $4,997); under -> next.html
  spotsPerMonth: 5,
  // Google Ads (learn.html, the ad landing page): the tag id "AW-..." and the "Lead" conversion label from Google Ads >
  // Goals > Conversions. Empty = no Google tag loads at all.
  googleAds: { id: "", leadLabel: "" },
  // Free live training funnel: webinar.html -> webinar-bump.html -> webinar-booked.html
  webinar: {
    when: "2026-12-20T19:30:00-05:00",           // ISO time with offset; the countdown and date line read this
    label: "Sunday, December 20 · 7:30 PM ET",     // shown on the page
    bumpCheckout: "",                             // leave empty: the page uses the $27 plan the bot made in Whop (playbook_27); set a link here only to override
    room: "",                                     // the live link (Zoom / YouTube Live / StreamYard); emailed to registrants
    replay: "",                                   // embed URL of the recording (webinar-replay.html shows it for replayHours)
    vsl: "",                                      // embed URL of the 2-minute welcome video on the confirm page
    encoreHours: 48,                              // the encore replays the training this many hours after the start
    replayHours: 50                               // replay stays up this long (through the end of the encore)
  },
  showTracker: false                                                    // the public signal track record (index.html#tracker): off (owner 2026-11-19); true shows it again
};

/* WHERE THEY CAME FROM (owner 2026-11-19): the first link that brought someone here is remembered for 60 days, on any
   page, and sent with their application. Tag links with ?src=  (yt-02-ethfi, ig-bio, ig-dm, tt, x ...). With no tag,
   the site the click came from is used (youtube, instagram, tiktok, x, google ...). */
(function () {
  function clean(v) { return String(v || "").replace(/[^A-Za-z0-9_-]/g, "").slice(0, 40); }
  function guess(ref) {
    var h = ""; try { h = new URL(ref).hostname.replace(/^www\./, ""); } catch (e) { return ""; }
    if (!h || h === location.hostname.replace(/^www\./, "")) return "";
    var map = [["youtube", /youtube\.com|youtu\.be/], ["instagram", /instagram\.com|ig\.me/], ["tiktok", /tiktok\.com/],
               ["x", /(^|\.)x\.com|t\.co|twitter\.com/], ["facebook", /facebook\.com|fb\.com|m\.me/], ["google", /google\./],
               ["discord", /discord/], ["whop", /whop\.com/], ["linktree", /linktr\.ee/], ["pinterest", /pinterest\.|pin\.it/],
               ["threads", /threads\.(net|com)/], ["linkedin", /linkedin\.com|lnkd\.in/], ["snapchat", /snapchat\.com/],
               ["reddit", /reddit\.com/], ["telegram", /t\.me|telegram/], ["bing", /bing\.com/]];
    for (var i = 0; i < map.length; i++) if (map[i][1].test(h)) return map[i][0];
    return clean("ref-" + h.split(".").slice(-2, -1)[0]);
  }
  try {
    var q = new URLSearchParams(location.search), now = Date.now(), K = "prntr_src";
    var tag = clean(q.get("src") || q.get("utm_source") || "");
    var mc = (q.get("mc") || "").replace(/\D/g, "").slice(0, 25);
    var old = null; try { old = JSON.parse(localStorage.getItem(K) || "null"); } catch (e) {}
    if (old && now - old.t > 60 * 864e5) old = null;
    var src = tag || (old && old.src) || guess(document.referrer);
    if (src || mc) localStorage.setItem(K, JSON.stringify({ src: src || (old && old.src) || "", mc: mc || (old && old.mc) || "",
                                                          t: old && !tag ? old.t : now }));
    var got = JSON.parse(localStorage.getItem(K) || "null") || {};
    window.PRNTR_SOURCE = got.src || ""; window.PRNTR_MC = got.mc || "";
  } catch (e) { window.PRNTR_SOURCE = window.PRNTR_SOURCE || ""; window.PRNTR_MC = window.PRNTR_MC || ""; }
})();
