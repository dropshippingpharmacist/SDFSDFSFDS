/* PRNTR Signals: one plan, every market ($97 / month, $970 / year, $1,800 lifetime; owner 2026-12-08) and the Whop checkout pop-up (Whop Elements), used by index.html#pricing.
   Owner 2026-12-07: Crypto $49.99 / Crypto + Stocks $89.99 / All Markets $129 a month, or by the
   2 weeks or the week (each shorter plan costs more per day). Any element with data-sig="<plan key>" opens the
   checkout for that plan. Plan ids come from PRNTR.signalsPlans (config.js, wins) or the bot's /api/public/plans
   (it makes them in Whop). A button whose plan doesn't exist yet is hidden. Older plans (the $147 ladder, $199)
   are no longer shown; members who have them keep them. */
(function () {
  var LADDER = {
    sig_crypto_month_4999: { label: 'Crypto · $49.99 / month' },
    sig_crypto_2wk_2999:   { label: 'Crypto · $29.99 / 2 weeks' },
    sig_crypto_week_1799:  { label: 'Crypto · $17.99 / week' },
    sig_cs_month_8999:     { label: 'Crypto + Stocks · $89.99 / month' },
    sig_cs_2wk_5399:       { label: 'Crypto + Stocks · $53.99 / 2 weeks' },
    sig_cs_week_3199:      { label: 'Crypto + Stocks · $31.99 / week' },
    sig_all_month_129:     { label: 'All Markets · $129 / month' },
    sig_all_2wk_7799:      { label: 'All Markets · $77.99 / 2 weeks' },
    sig_all_week_4599:     { label: 'All Markets · $45.99 / week' },
    // owner 2026-12-08: one plan, every market (the only plans the site shows now)
    sig_one_month_97:      { label: 'All Markets · $97 / month' },
    sig_one_year_970:      { label: 'All Markets · $970 / year' },
    sig_one_life_1800:     { label: 'All Markets · $1,800 lifetime' }
  };
  // owner 2026-12-08: the first card is one market of the buyer's choice, all at the Crypto prices. A market shows in
  // the picker only once the bot has made its plans (on that market's own Whop product, so the Discord role matches).
  var MKTS = { crypto: 'Crypto', stocks: 'Stocks', indices: 'Indices', metals: 'Metals', commodities: 'Commodities' };
  var TERMS = { month: ['$49.99 / month', '4999'], '2wk': ['$29.99 / 2 weeks', '2999'], week: ['$17.99 / week', '1799'] };
  Object.keys(MKTS).forEach(function (m) {
    if (m === 'crypto') return;
    Object.keys(TERMS).forEach(function (t) {
      LADDER['sig_' + m + '_' + t + '_' + TERMS[t][1]] = { label: MKTS[m] + ' · ' + TERMS[t][0] };
    });
  });
  var buttons = [].slice.call(document.querySelectorAll('[data-sig]'));
  if (!buttons.length) return;
  var plans = {}, own = (window.PRNTR && PRNTR.signalsPlans) || {};

  var card = document.getElementById('oneMarket');
  function pickMarket(m) {
    if (!card) return;
    [].forEach.call(card.querySelectorAll('[data-sig]'), function (b) {
      b.setAttribute('data-sig', b.getAttribute('data-sig').replace(/^sig_[a-z]+_/, 'sig_' + m + '_'));
    });
    [].forEach.call(card.querySelectorAll('[data-mkt]'), function (b) {
      b.setAttribute('aria-checked', String(b.getAttribute('data-mkt') === m));
    });
    [].forEach.call(card.querySelectorAll('[data-ch]'), function (li) {
      var on = li.getAttribute('data-ch') === m, lock = li.querySelector('i');
      li.className = on ? 'on' : 'off';
      if (on && lock) lock.remove();
      if (!on && !lock) li.insertAdjacentHTML('beforeend', '<i aria-label="not included">locked</i>');
    });
    card.querySelector('[data-mkt-name]').textContent = MKTS[m];
    card.querySelector('[data-mkt-perk]').textContent = MKTS[m] + ' signals';
    apply();
  }
  function apply() {
    if (card) {                                                   // the market picker: only markets on sale
      var live = 0;
      [].forEach.call(card.querySelectorAll('[data-mkt]'), function (b) {
        var ok = b.getAttribute('data-mkt') === 'crypto' || !!plans['sig_' + b.getAttribute('data-mkt') + '_month_4999'];
        b.hidden = !ok; live += ok ? 1 : 0;
      });
      card.querySelector('.mkt-pick').hidden = live < 2;
    }
    buttons.forEach(function (b) {
      var li = b.closest('.sig-opt') || b;
      li.hidden = !plans[b.getAttribute('data-sig')];
    });
    [].forEach.call(document.querySelectorAll('.sig-more'), function (m) {
      m.hidden = !m.querySelector('.sig-opt:not([hidden])');
    });
    [].forEach.call(document.querySelectorAll('.sig-tier'), function (c) {      // no plan on this card yet
      var soon = c.querySelector('.sig-soon');
      if (soon) soon.hidden = !!c.querySelector('[data-sig]:not([hidden]), .sig-opt:not([hidden])');
    });
  }
  Object.keys(own).forEach(function (k) { if (own[k]) plans[k] = String(own[k]).trim(); });
  var t0 = setTimeout(apply, 6000);
  fetch('https://excellentnqtct-va.onrender.com/api/public/plans').then(function (r) { return r.json(); })
    .then(function (d) {
      clearTimeout(t0);
      Object.keys(LADDER).forEach(function (k) { if (!plans[k] && d && d[k] && d[k].plan) plans[k] = d[k].plan; });
      apply();
    })
    .catch(function () { clearTimeout(t0); apply(); });

  var modal = document.createElement('div');
  modal.id = 'whopModal';
  modal.style.cssText = 'position:fixed;inset:0;z-index:1000;background:rgba(5,6,14,.82);backdrop-filter:blur(4px);' +
    'display:none;align-items:flex-start;justify-content:center;overflow-y:auto;padding:max(16px,env(safe-area-inset-top)) 12px 24px';
  modal.innerHTML =
    '<div role="dialog" aria-modal="true" aria-label="Checkout" style="position:relative;width:100%;max-width:520px;background:#fff;' +
    'border-radius:20px;padding:56px 12px 12px;margin:auto 0;box-shadow:0 20px 60px rgba(0,0,0,.5)">' +
    '<button type="button" id="whopClose" aria-label="Close checkout" style="position:absolute;top:8px;right:10px;border:0;' +
    'background:#eef0f4;color:#111;width:34px;height:34px;border-radius:50%;font-size:20px;line-height:1;cursor:pointer">×</button>' +
    '<div id="whopTitle" style="position:absolute;top:10px;left:16px;right:54px;min-height:34px;display:flex;align-items:center;font:700 14px/1.25 system-ui,sans-serif;color:#111;overflow-wrap:anywhere"></div>' +
    '<div id="whopCheckout" style="min-height:420px"></div>' +
    '<p id="whopFallback" hidden style="font:14px system-ui,sans-serif;color:#333;text-align:center;margin:12px 0 4px">' +
    'Checkout didn\'t load. <a id="whopFallbackLink" href="#" target="_blank" rel="noopener">Open it on Whop</a></p></div>';
  document.body.appendChild(modal);

  var current = '';
  function fallback(plan) {
    document.getElementById('whopFallbackLink').href = 'https://whop.com/checkout/' + plan;
    document.getElementById('whopFallback').hidden = false;
  }
  function loadScript(cb, plan) {
    if (window.WhopElements) return cb();
    var sc = document.createElement('script');
    sc.src = 'https://cdn.whop.com/elements/amber/elements.js'; sc.setAttribute('data-whop-elements', '');
    sc.onload = cb; sc.onerror = function () { fallback(plan); }; document.head.appendChild(sc);
  }
  function close() { modal.style.display = 'none'; document.body.style.overflow = ''; }
  function open(k) {
    var plan = plans[k];
    if (!plan) return;
    document.getElementById('whopTitle').textContent = 'PRNTR Signals · ' + LADDER[k].label;
    modal.style.display = 'flex'; document.body.style.overflow = 'hidden';
    if (current === plan) return;
    current = plan;
    var box = document.getElementById('whopCheckout');
    box.innerHTML = '<div id="whopMount"></div>';
    document.getElementById('whopFallback').hidden = true;
    var timer = setTimeout(function () { if (!box.querySelector('iframe')) fallback(plan); }, 12000);
    loadScript(function () {
      try {
        var checkout = window.WhopElements().checkout.create({
          plan: plan,
          metadata: { src: (function () { try { return localStorage.getItem('prntr_src') || ''; } catch (x) { return ''; } })() },
          returnUrl: location.origin + '/signals-welcome.html',
          onComplete: function (c) { if (c && c.result === 'payment') { location.href = 'signals-welcome.html?status=succeeded'; } },
          onLoadingChange: function (s) { if (s && s.loading === false) clearTimeout(timer); }
        });
        checkout.create('checkout').mount('#whopMount');
      } catch (err) { clearTimeout(timer); fallback(plan); }
    }, plan);
  }
  if (card) [].forEach.call(card.querySelectorAll('[data-mkt]'), function (b) {
    b.addEventListener('click', function () { pickMarket(b.getAttribute('data-mkt')); });
  });
  buttons.forEach(function (b) {
    b.addEventListener('click', function (e) { e.preventDefault(); open(b.getAttribute('data-sig')); });
  });
  document.getElementById('whopClose').addEventListener('click', close);
  modal.addEventListener('click', function (e) { if (e.target === modal) close(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && modal.style.display !== 'none') close(); });
})();
