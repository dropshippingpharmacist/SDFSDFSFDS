/* PRNTR Signals checkout in a pop-up (Whop Elements). Include after config.js on any page that has a
   #signalsBuy button (and, optionally, a #sigPrice span). Shared by the DM trade-plan page. */
(function () {
  if (!document.getElementById('signalsBuy') || document.getElementById('whopModal')) return;
  var wrap = document.createElement('div');
  wrap.innerHTML = '<div id="whopModal" style="position:fixed;inset:0;z-index:1000;background:rgba(5,6,14,.82);backdrop-filter:blur(4px);\n  display:none;align-items:flex-start;justify-content:center;overflow-y:auto;padding:max(16px,env(safe-area-inset-top)) 12px 24px">\n  <div role="dialog" aria-modal="true" aria-label="Checkout" style="position:relative;width:100%;max-width:520px;background:#fff;\n    border-radius:20px;padding:44px 12px 12px;margin:auto 0;box-shadow:0 20px 60px rgba(0,0,0,.5)">\n    <button type="button" id="whopClose" aria-label="Close checkout" style="position:absolute;top:8px;right:10px;border:0;\n      background:#eef0f4;color:#111;width:34px;height:34px;border-radius:50%;font-size:20px;line-height:1;cursor:pointer">×</button>\n    <div id="whopTitle" style="position:absolute;top:14px;left:16px;font:700 14px system-ui,sans-serif;color:#111">PRNTR Signals · $197 / month</div>\n    <div id="whopCheckout" style="min-height:420px"></div>\n    <p id="whopFallback" hidden style="font:14px system-ui,sans-serif;color:#333;text-align:center;margin:12px 0 4px">\n      Checkout didn\'t load. <a id="whopFallbackLink" href="#" target="_blank" rel="noopener">Open it on Whop</a></p>\n  </div>\n</div>';
  document.body.appendChild(wrap.firstElementChild);
})();

(function () {
  var btn = document.getElementById('signalsBuy'), modal = document.getElementById('whopModal');
  if (!btn || !modal) return;
  var mounted = false;
  var PLAN = (PRNTR.signalsPlan || '').trim(), OLD = 'plan_qZhOsWsXKotvW';    // OLD = the $199/month plan
  function planId() { return PLAN; }
  function price(n) { var sp = document.getElementById('sigPrice'); if (sp) sp.textContent = '$' + n;
    document.getElementById('whopTitle').textContent = 'PRNTR Signals · $' + n + ' / month'; }
  function useOld() { if (!PLAN) { PLAN = OLD; price(199); } }
  if (!PLAN) {                                   // not in config.js yet: the $197 plan the bot made in Whop (funnelx),
    var t0 = setTimeout(useOld, 6000);           // else the existing $199 plan, shown as $199
    fetch('https://excellentnqtct-va.onrender.com/api/public/plans').then(function (r) { return r.json(); })
      .then(function (d) { clearTimeout(t0); var p = d && d.signals_month_197; if (p && p.plan) { PLAN = p.plan; price(197); } else useOld(); })
      .catch(function () { clearTimeout(t0); useOld(); });
  }
  function fallback() {
    document.getElementById('whopFallbackLink').href = 'https://whop.com/checkout/' + planId();
    document.getElementById('whopFallback').hidden = false;
  }
  function loadScript(cb) {
    if (window.WhopElements) return cb();
    var sc = document.createElement('script');
    sc.src = 'https://cdn.whop.com/elements/amber/elements.js'; sc.setAttribute('data-whop-elements', '');
    sc.onload = cb; sc.onerror = fallback; document.head.appendChild(sc);
  }
  function close() { modal.style.display = 'none'; document.body.style.overflow = ''; }
  btn.addEventListener('click', function (e) {
    e.preventDefault();
    if (!planId()) useOld();
    modal.style.display = 'flex'; document.body.style.overflow = 'hidden';
    if (mounted) return;
    var timer = setTimeout(function () { if (!document.querySelector('#whopCheckout iframe')) fallback(); }, 12000);
    loadScript(function () {
      try {
        var checkout = window.WhopElements().checkout.create({
          plan: planId(),
          metadata: { src: (function () { try { return localStorage.getItem('prntr_src') || ''; } catch (x) { return ''; } })() },
          returnUrl: location.origin + '/signals-welcome.html',
          onComplete: function (c) { if (c && c.result === 'payment') { location.href = 'signals-welcome.html?status=succeeded'; } },
          onLoadingChange: function (s) { if (s && s.loading === false) clearTimeout(timer); }
        });
        checkout.create('checkout').mount('#whopCheckout');
        mounted = true;
      } catch (err) { clearTimeout(timer); fallback(); }
    });
  });
  document.getElementById('whopClose').addEventListener('click', close);
  modal.addEventListener('click', function (e) { if (e.target === modal) close(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && modal.style.display !== 'none') close(); });
})();
