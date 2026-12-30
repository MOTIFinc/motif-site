// MOTIF 共通の動き:スマホのメニュー/スクロールに合わせた控えめな表示/ヘッダーの線
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---- トップを開いたときの演出:ロゴの着地点(ヘッダーのロゴ)を測る/1回見たら出さない/タップで飛ばす/終わったら消す ----
  var intro = document.querySelector('.opening');
  if (intro) {
    if (getComputedStyle(intro).display === 'none') { intro.remove(); }
    else {
      try { localStorage.setItem('motif-intro', '1'); } catch (e) {}   // 同じブラウザで2回目からは出さない
      var il = intro.querySelector('.intro-logo'), hl = document.querySelector('.site-header .logo-img');
      var measure = function () {
        if (!il || !hl) return;
        var a = il.getBoundingClientRect(), b = hl.getBoundingClientRect();
        if (!a.height || !b.height) return;
        // アニメーション中の変形を含まない元の位置で測るため、offset系で中心を出す
        var ax = a.left + a.width / 2, ay = a.top + a.height / 2;
        var bx = b.left + b.width / 2, by = b.top + b.height / 2;
        il.style.setProperty('--tx', (bx - ax) + 'px');
        il.style.setProperty('--ty', (by - ay) + 'px');
        il.style.setProperty('--s', (b.height / a.height).toFixed(4));
      };
      if (il && il.complete) measure(); else if (il) il.addEventListener('load', measure);
      intro.addEventListener('click', function () { measure(); intro.classList.add('skip'); document.documentElement.classList.add('intro-skipped'); });
      il && il.addEventListener('animationend', function (e) { if (e.animationName === 'intro-to-header') intro.remove(); });
    }
  }

  // ---- スマホのメニュー ----
  var btn = document.querySelector('.menu-btn');
  var menu = document.getElementById('site-menu');
  function setMenu(open) {
    if (!btn || !menu) return;
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.setAttribute('aria-label', open ? 'メニューを閉じる' : 'メニューを開く');
    document.documentElement.classList.toggle('menu-open', open);
    if (open) { menu.hidden = false; void menu.offsetWidth; menu.classList.add('is-open'); }
    else { menu.classList.remove('is-open'); setTimeout(function () { if (!menu.classList.contains('is-open')) menu.hidden = true; }, reduce ? 0 : 560); }
  }
  if (btn && menu) {
    btn.addEventListener('click', function () { setMenu(btn.getAttribute('aria-expanded') !== 'true'); });
    menu.addEventListener('click', function (e) {
      var a = e.target.closest('a'); if (!a) return;
      // 別のページへ行くリンク(CONTACTなど):黒い幕のまま移ると一瞬暗転するので、幕を上げきってから移る
      if (a.pathname !== location.pathname && !e.metaKey && !e.ctrlKey) {
        e.preventDefault(); setMenu(false);
        setTimeout(function () { location.href = a.href; }, reduce ? 0 : 420);
        return;
      }
      setMenu(false);
    });
    // 戻るボタンでページに戻ったとき、メニューが開いたまま残らないように
    window.addEventListener('pageshow', function (e) { if (e.persisted) setMenu(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
    window.addEventListener('resize', function () { if (window.innerWidth > 760) setMenu(false); });
  }

  // ---- メールアドレス:HTMLには書かず、表示するときに組み立てる(アドレスを集めて回るロボット対策) ----
  Array.prototype.forEach.call(document.querySelectorAll('.js-mail'), function (a) {
    var addr = a.getAttribute('data-u') + '@' + a.getAttribute('data-d');
    a.textContent = addr; a.href = 'mailto:' + addr;
  });

  // ---- 事例の動画:スマホで自動再生が止められても、見えたら再生する ----
  // 画面に入ったら再生、出たら一時停止(電池の節約)。自動再生が拒否された端末では、最初に画面に触れた時点で再生する。
  var vids = Array.prototype.slice.call(document.querySelectorAll('video[autoplay]'));
  if (vids.length) {
    var tryPlay = function (v) { v.muted = true; v.playsInline = true; var p = v.play(); if (p && p.catch) p.catch(function () {}); };
    if ('IntersectionObserver' in window) {
      var vio = new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting) tryPlay(e.target); else e.target.pause(); });
      }, { threshold: 0.15 });
      vids.forEach(function (v) { vio.observe(v); });
    } else { vids.forEach(tryPlay); }
    var unlock = function () {
      vids.forEach(function (v) { var r = v.getBoundingClientRect(); if (r.bottom > 0 && r.top < window.innerHeight) tryPlay(v); });
    };
    ['touchstart', 'click', 'scroll'].forEach(function (ev) { window.addEventListener(ev, unlock, { passive: true, once: true }); });
  }

  // ---- ヘッダー:少しスクロールしたら下に細い線 ----
  var header = document.querySelector('.site-header');
  function onScroll() { if (header) header.classList.toggle('is-scrolled', window.scrollY > (window.__mtop || 0) + 8); }   // トップは上にメンバーの入口の分だけ余白がある
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // ---- スクロールで、要素が少しだけ浮かび上がる ----
  var targets = [
    '.hero-text > *', '.label', '.col-left > *', '.block h2', '.block .body', '.block .r-body', '.cities',
    '.item', '.venn-mini', '.venn-circle', '.diagram-note', '.tl-row', '.logo-item', '.clients > .r-note',
    '.cases > .wrap > *', '.case-index', '.case-main', '.case-head', '.case-dl', '.case-pair > *',
    '.more > .r-note', '.more-item', '.contact > *', '.field', '.form .btn'
  ].join(',');
  var els = Array.prototype.slice.call(document.querySelectorAll(targets));
  if (reduce || !('IntersectionObserver' in window)) return;
  els.forEach(function (el) {
    el.classList.add('rv');
    // 同じ並びの要素は、少しずつ時間をずらす(最大4つ分)
    var sib = Array.prototype.indexOf.call(el.parentNode.children, el);
    el.style.transitionDelay = (Math.min(sib, 4) * 80) + 'ms';
  });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -10% 0px', threshold: 0.01 });
  els.forEach(function (el) { io.observe(el); });
})();
