(function(){
  'use strict';
  var root = document.documentElement;
  var reduceMQ = window.matchMedia('(prefers-reduced-motion: reduce)');
  var hoverMQ = window.matchMedia('(hover: hover) and (pointer: fine)');
  var PROJECTS = window.__TAMU_PROJECTS__ || {};
  var BASE = window.__TAMU_BASE__ || '';
  var PLAY_ICON = '<svg viewBox="0 0 9 10" aria-hidden="true"><path d="M0 0l9 5-9 5z" fill="currentColor"/></svg>';

  /* ---------- Copy email buttons ---------- */
  document.querySelectorAll('[data-copy-email]').forEach(function(btn){
    btn.addEventListener('click', function(){
      var text = btn.getAttribute('data-copy-email') || 'bryankim@tamu.edu';
      var lbl = btn.querySelector('span') || btn;
      var orig = lbl.textContent;
      function ok(){ lbl.textContent = 'Copied!'; setTimeout(function(){ lbl.textContent = orig; }, 2000); }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(ok, ok);
      else ok();
    });
  });

  /* ---------- Showcase filters ---------- */
  var filterBtns = document.querySelectorAll('.filter-btn');
  var cards = document.querySelectorAll('.cabinet[data-cats]');
  if (filterBtns.length && cards.length) {
    function applyFilter(f){
      filterBtns.forEach(function(b){ b.setAttribute('aria-pressed', String(b.dataset.filter === f)); });
      cards.forEach(function(c){
        var cats = (c.dataset.cats || '').split(',');
        c.hidden = f !== 'all' && cats.indexOf(f) === -1;
      });
    }
    filterBtns.forEach(function(b){ b.addEventListener('click', function(){ applyFilter(b.dataset.filter); }); });
    var qTrack = new URLSearchParams(location.search).get('track');
    if (qTrack && document.querySelector('.filter-btn[data-filter="' + qTrack + '"]')) applyFilter(qTrack);
  }

  /* ---------- Hover clips on showcase cards ---------- */
  document.querySelectorAll('.cabinet').forEach(function(card){
    var v = card.querySelector('video'); if (!v) return;
    card.addEventListener('pointerenter', function(){
      if (!hoverMQ.matches || reduceMQ.matches) return;
      if (!v.src && v.dataset.src) {
        v.addEventListener('loadeddata', function(){ if (card.matches(':hover')) v.classList.add('ready'); }, {once:true});
        v.src = v.dataset.src;
      } else if (v.readyState >= 2) v.classList.add('ready');
      var pr = v.play(); if (pr && pr.catch) pr.catch(function(){});
    });
    card.addEventListener('pointerleave', function(){
      v.classList.remove('ready'); v.pause();
      try { v.currentTime = 0; } catch (e) {}
    });
  });

  /* ---------- Home reactive reel ---------- */
  var reel = document.getElementById('reel');
  var stage = document.getElementById('hero-stage');
  var reelSync = function(){};
  if (reel) {
    var track = document.getElementById('reel-track'),
        reelLine = document.getElementById('reel-line'),
        reelToggle = document.getElementById('reel-toggle'),
        reelPrev = document.getElementById('reel-prev'),
        reelNext = document.getElementById('reel-next');
    var rSlides = Array.prototype.slice.call(track.children),
        rStops = Array.prototype.slice.call(reelLine.querySelectorAll('.stop'));
    function ringCopy(src){
      var li = src.cloneNode(true);
      li.classList.add('clone'); li.setAttribute('aria-hidden','true');
      var b = li.querySelector('.reel-open'), d = document.createElement('div');
      d.className = 'reel-open'; d.innerHTML = b.innerHTML; b.replaceWith(d);
      var v = li.querySelector('video'); if (v) v.remove();
      var im = li.querySelector('img'); if (im) im.loading = 'eager';
      return li;
    }
    var ringHead = ringCopy(rSlides[rSlides.length - 1]), ringTail = ringCopy(rSlides[0]);
    track.insertBefore(ringHead, track.firstChild); track.appendChild(ringTail);
    var DWELL = 6800;
    var R = {i:-1, playing:!reduceMQ.matches, rotate:!reduceMQ.matches, hover:false, focus:false, clock:null, moving:false, moveTimer:0, ticking:false};
    var rFill = document.createElement('span'); rFill.className = 'line-fill'; rFill.setAttribute('aria-hidden','true');
    reelLine.appendChild(rFill);
    reel.classList.add('js');

    function dialogOpen(){ var dlg = document.getElementById('cab'); return !!(dlg && dlg.open); }
    function reelLive(){ return !dialogOpen() && !document.hidden; }
    function reelPlayClip(i){
      rSlides.forEach(function(s, k){
        var v = s.querySelector('video'); if (!v) return;
        if (k === i && reelLive() && R.playing) {
          if (!v.src && v.dataset.src) {
            v.addEventListener('loadeddata', function(){ v.classList.add('ready'); }, {once:true});
            v.src = v.dataset.src;
          }
          var p = v.play(); if (p && p.catch) p.catch(function(){});
        } else v.pause();
      });
    }
    function stopCenter(i){ var d = rStops[i].querySelector('.dot'), a = d.getBoundingClientRect(), b = reelLine.getBoundingClientRect(); return a.left + a.width / 2 - b.left; }
    function reelClock(){
      if (R.clock) { R.clock.onfinish = null; R.clock.cancel(); R.clock = null; }
      if (!R.rotate || R.i < 0 || !reelLive() || !track.clientWidth) return;
      var last = R.i === rSlides.length - 1;
      var x0 = stopCenter(R.i), x1 = last ? x0 : stopCenter(R.i + 1);
      rFill.style.left = x0 + 'px'; rFill.style.width = Math.max(0, x1 - x0) + 'px';
      rFill.style.setProperty('--c', rSlides[R.i].style.getPropertyValue('--c'));
      R.clock = rFill.animate([{transform:'scaleX(0)'},{transform:'scaleX(1)'}], {duration:DWELL, easing:'linear'});
      R.clock.onfinish = function(){ R.clock = null; reelGo((R.i + 1) % rSlides.length, true, true, last ? ringTail : null); };
      reelHold();
    }
    function reelHold(){ if (!R.clock) return; if (reelLive() && !R.hover && !R.focus) R.clock.play(); else R.clock.pause(); }
    function reelSet(i){
      if (i === R.i) return;
      R.i = i;
      var col = rSlides[i].style.getPropertyValue('--c') || '#500000';
      if (stage) stage.style.setProperty('--active-c', col);
      rSlides.forEach(function(s, k){ s.classList.toggle('on', k === i); });
      ringHead.classList.toggle('on', i === rSlides.length - 1); ringTail.classList.toggle('on', i === 0);
      rStops.forEach(function(b, k){ if (k === i) b.setAttribute('aria-current','true'); else b.removeAttribute('aria-current'); });
      reelPlayClip(i); reelClock();
    }
    function leftOf(el){ return el.offsetLeft - (track.clientWidth - el.offsetWidth) / 2; }
    function reelLeft(i){ return leftOf(rSlides[i]); }
    function reelGo(i, smooth, byClock, via){
      if (!byClock) reelRotate(false);
      R.moving = true; clearTimeout(R.moveTimer);
      R.moveTimer = setTimeout(reelSettle, 1200);
      track.scrollTo({left:leftOf(via || rSlides[i]), behavior:(smooth && !reduceMQ.matches) ? 'smooth' : 'auto'});
      reelSet(i);
    }
    function reelSettle(){
      clearTimeout(R.moveTimer); R.moving = false;
      if (R.i >= 0 && track.clientWidth && Math.abs(track.scrollLeft - reelLeft(R.i)) > 2 && reelNearestEl().classList.contains('clone')) track.scrollLeft = reelLeft(R.i);
    }
    function reelRotate(on){ R.rotate = on; reelClock(); }
    function reelPlay(on){
      R.playing = on;
      reelToggle.setAttribute('aria-pressed', String(!on));
      reelToggle.setAttribute('aria-label', on ? 'Pause the reel' : 'Play the reel');
      reelPlayClip(R.i); reelRotate(on);
    }
    function reelNearestEl(){
      var mid = track.scrollLeft + track.clientWidth / 2, best = null, bd = Infinity;
      Array.prototype.forEach.call(track.children, function(s){ var d = Math.abs(s.offsetLeft + s.offsetWidth / 2 - mid); if (d < bd) { bd = d; best = s; } });
      return best;
    }
    function reelNearest(){ var el = reelNearestEl(); return el === ringHead ? rSlides.length - 1 : el === ringTail ? 0 : rSlides.indexOf(el); }
    reelSync = function(){ if (R.i < 0) return; reelPlayClip(R.i); if (R.rotate && !R.clock && reelLive()) reelClock(); else reelHold(); };

    track.addEventListener('scroll', function(){
      if (R.ticking) return; R.ticking = true;
      requestAnimationFrame(function(){
        R.ticking = false;
        var k = reelNearest();
        if (!R.moving && k !== R.i) { reelRotate(false); reelSet(k); }
        if (!('onscrollend' in window)) { clearTimeout(R.restTimer); R.restTimer = setTimeout(reelSettle, 160); }
      });
    }, {passive:true});
    if ('onscrollend' in window) track.addEventListener('scrollend', reelSettle);
    ringHead.addEventListener('click', function(){ reelGo(rSlides.length - 1, true, false, ringHead); });
    ringTail.addEventListener('click', function(){ reelGo(0, true, false, ringTail); });
    rStops.forEach(function(b, k){ b.addEventListener('click', function(){ reelGo(k, true, false); }); });
    reelToggle.addEventListener('click', function(){ reelPlay(!R.playing); });
    if (reelPrev) reelPrev.addEventListener('click', function(){ reelGo((R.i - 1 + rSlides.length) % rSlides.length, true, false, R.i === 0 ? ringHead : null); });
    if (reelNext) reelNext.addEventListener('click', function(){ reelGo((R.i + 1) % rSlides.length, true, false, R.i === rSlides.length - 1 ? ringTail : null); });
    track.addEventListener('pointerenter', function(e){ if (e.pointerType === 'mouse') { R.hover = true; reelHold(); } });
    track.addEventListener('pointerleave', function(e){ if (e.pointerType === 'mouse') { R.hover = false; reelHold(); } });
    reel.addEventListener('focusin', function(){ R.focus = true; reelHold(); });
    reel.addEventListener('focusout', function(){ R.focus = false; reelHold(); });
    document.addEventListener('visibilitychange', reelSync);
    window.addEventListener('resize', function(){ if (R.i >= 0) { track.scrollTo({left:reelLeft(R.i), behavior:'auto'}); reelClock(); } });

    rSlides.forEach(function(s, k){
      var btn = s.querySelector('.reel-open');
      btn.addEventListener('click', function(e){
        reelRotate(false);
        if (k !== R.i && e.detail > 0 && !e.target.closest('.reel-cue')) { reelGo(k, true, false); return; }
        openCabinet(btn.dataset.open, btn);
      });
    });
    reelSet(0); track.scrollLeft = reelLeft(0); reelPlay(R.playing);
  }

  /* ---------- Cabinet modal viewer ---------- */
  var dialog = document.getElementById('cab');
  var state = {id:null, frame:null, items:[], i:0, ticking:false};
  function openCabinet(id){
    if (!dialog || !PROJECTS[id]) return;
    var p = PROJECTS[id];
    state.id = id; dropGame();
    document.getElementById('cab-title').textContent = p.title;
    document.getElementById('cab-hook').textContent = p.hook;
    document.getElementById('cab-blurb').textContent = p.words || p.blurb;
    var pageLink = document.getElementById('cab-page-link');
    if (pageLink) pageLink.href = BASE + 'projects/' + p.id + '/';
    var chips = document.getElementById('cab-chips'); chips.innerHTML = '';
    (p.collabs || []).forEach(function(c){
      var a = document.createElement('a'); a.className = 'chip'; a.href = c.url; a.textContent = 'With ' + c.name; chips.appendChild(a);
    });
    (p.tags || []).slice(0, 3).forEach(function(t){
      var sp = document.createElement('span'); sp.className = 'chip'; sp.textContent = t; chips.appendChild(sp);
    });
    dialog.style.setProperty('--c', p.color || '#500000');

    var slidesEl = document.getElementById('cab-slides'),
        stopsEl = document.getElementById('cab-stops'),
        lineRow = document.getElementById('cab-line');
    var items = [];
    if (p.game) items.push({kind:'demo', label:'Play the demo'});
    (p.media || []).forEach(function(m){ items.push(m); });
    state.items = items; state.i = 0;
    slidesEl.innerHTML = ''; stopsEl.innerHTML = '';
    items.forEach(function(it, k){
      var s = document.createElement('div');
      s.className = 'slide is-' + it.kind; s.id = 'cab-slide-' + k;
      if (it.kind === 'demo') {
        var img = document.createElement('img'); img.src = BASE + p.image; img.alt = p.alt || ''; s.appendChild(img);
      } else if (it.kind === 'clip') {
        var v = document.createElement('video');
        v.muted = true; v.loop = true; v.playsInline = true; v.preload = 'none';
        v.setAttribute('muted',''); v.setAttribute('playsinline','');
        if (it.poster) v.poster = BASE + it.poster;
        v.dataset.src = BASE + it.src;
        v.setAttribute('aria-label', it.alt || it.label);
        s.appendChild(v);
      } else if (it.kind === 'yt') {
        var b = document.createElement(window.__noEmbed ? 'a' : 'button'); b.className = 'yt';
        if (window.__noEmbed) { b.href = 'https://www.youtube.com/watch?v=' + it.id; b.target = '_blank'; b.rel = 'noopener'; }
        else b.type = 'button';
        var th = document.createElement('img'); th.src = 'https://i.ytimg.com/vi/' + it.id + '/hqdefault.jpg'; th.alt = '';
        var pl = document.createElement('span'); pl.className = 'yt-play'; pl.innerHTML = PLAY_ICON + '<span>Watch Performance Video</span>';
        b.appendChild(th); b.appendChild(pl);
        if (!window.__noEmbed) b.addEventListener('click', function(){
          var f = document.createElement('iframe');
          f.title = it.title; f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.setAttribute('allowfullscreen','');
          f.src = 'https://www.youtube-nocookie.com/embed/' + it.id + '?autoplay=1&rel=0'; f.className = 'ready';
          s.appendChild(f); b.hidden = true;
        });
        s.appendChild(b);
      }
      slidesEl.appendChild(s);
      var t = document.createElement('button');
      t.type = 'button'; t.className = 'stop'; t.setAttribute('aria-label', it.label);
      t.innerHTML = '<span class="dot" aria-hidden="true"></span>';
      t.addEventListener('click', function(){ slideGo(k); });
      stopsEl.appendChild(t);
    });
    stopsEl.style.setProperty('--n', items.length);
    lineRow.hidden = items.length < 2;
    slidesEl.scrollLeft = 0;
    if (!dialog.open) { root.classList.add('modal-open'); dialog.showModal(); }
    slideSet(0); loadGame(); reelSync();
  }
  function loadGame(){
    var p = PROJECTS[state.id], slidesEl = document.getElementById('cab-slides');
    if (!p || !p.game || !slidesEl || state.frame) return;
    var slide = slidesEl.querySelector('.is-demo'); if (!slide) return;
    var f = document.createElement('iframe');
    f.title = p.title + ' playable demo';
    f.src = BASE + p.game + '?embed';
    f.addEventListener('load', function(){ f.classList.add('ready'); });
    slide.appendChild(f); state.frame = f;
  }
  function dropGame(){ if (state.frame) { state.frame.remove(); state.frame = null; } }
  function slideSet(i){
    var items = state.items; if (!items.length) return;
    state.i = i;
    var it = items[i], p = PROJECTS[state.id], slidesEl = document.getElementById('cab-slides'), stopsEl = document.getElementById('cab-stops');
    Array.prototype.forEach.call(slidesEl.children, function(s, k){
      var on = k === i, kind = items[k].kind;
      if (kind === 'clip') {
        var v = s.querySelector('video');
        if (on) { if (!v.src) v.src = v.dataset.src; var pr = v.play(); if (pr && pr.catch) pr.catch(function(){}); }
        else { v.pause(); try { v.currentTime = 0; } catch (e) {} }
      } else if (kind === 'yt' && !on) {
        var fr = s.querySelector('iframe'); if (fr) fr.remove();
        var yb = s.querySelector('.yt'); if (yb) yb.hidden = false;
      } else if (kind === 'demo') {
        if (on) loadGame(); else dropGame();
      }
    });
    Array.prototype.forEach.call(stopsEl.children, function(t, k){
      if (k === i) t.setAttribute('aria-current','true'); else t.removeAttribute('aria-current');
    });
    document.getElementById('cab-prev').disabled = i === 0;
    document.getElementById('cab-next').disabled = i === items.length - 1;
    document.getElementById('cab-label').textContent = it.label;
    var scr = document.getElementById('cab-screen');
    if (scr) scr.classList.toggle('is-demo-active', it.kind === 'demo');
    var howto = document.getElementById('cab-howto');
    var showHow = it.kind === 'demo' && p && p.howto;
    howto.hidden = !showHow; howto.textContent = showHow ? p.howto : '';
  }
  function slideGo(i){
    var slidesEl = document.getElementById('cab-slides');
    i = Math.max(0, Math.min(state.items.length - 1, i));
    slidesEl.scrollTo({left:i * slidesEl.clientWidth, behavior:reduceMQ.matches ? 'auto' : 'smooth'});
    slideSet(i);
  }
  if (dialog) {
    document.getElementById('cab-close').addEventListener('click', function(){ dialog.close(); });
    var fsBtn = document.getElementById('cab-fs');
    if (fsBtn) fsBtn.addEventListener('click', function(){
      var sh = document.getElementById('cab-screen');
      if (document.fullscreenElement) document.exitFullscreen();
      else if (sh.requestFullscreen) sh.requestFullscreen().catch(function(){});
    });
    document.getElementById('cab-prev').addEventListener('click', function(){ slideGo(state.i - 1); });
    document.getElementById('cab-next').addEventListener('click', function(){ slideGo(state.i + 1); });
    document.getElementById('cab-slides').addEventListener('scroll', function(){
      var slidesEl = this;
      if (state.ticking) return; state.ticking = true;
      requestAnimationFrame(function(){
        state.ticking = false;
        var w = slidesEl.clientWidth; if (!w) return;
        var k = Math.round(slidesEl.scrollLeft / w);
        if (k !== state.i && k >= 0 && k < state.items.length) slideSet(k);
      });
    }, {passive:true});
    dialog.addEventListener('close', function(){
      dropGame(); document.getElementById('cab-slides').innerHTML = ''; state.items = []; state.id = null;
      root.classList.remove('modal-open'); reelSync();
    });
    dialog.addEventListener('click', function(e){ if (e.target === dialog) dialog.close(); });
    window.addEventListener('message', function(e){
      if (state.frame && e.source === state.frame.contentWindow && e.data && e.data.source === 'tamu-microgame' && e.data.type === 'escape') dialog.close();
    });
  }
  document.querySelectorAll('[data-open]').forEach(function(btn){
    if (btn.classList.contains('reel-open')) return;
    btn.addEventListener('click', function(){ openCabinet(btn.dataset.open); });
  });

  /* ---------- Dedicated project page slide switcher ---------- */
  document.querySelectorAll('[data-proj-tabs]').forEach(function(bar){
    var host = document.getElementById('proj-stage-screen');
    var tabs = bar.querySelectorAll('.proj-tab');
    var fs = document.getElementById('proj-fs');
    if (fs) fs.addEventListener('click', function(){
      if (document.fullscreenElement) document.exitFullscreen();
      else if (host.requestFullscreen) host.requestFullscreen().catch(function(){});
    });
    tabs.forEach(function(t){
      t.addEventListener('click', function(){
        tabs.forEach(function(x){ x.setAttribute('aria-selected', String(x === t)); });
        var kind = t.dataset.kind, src = t.dataset.src, title = t.dataset.title || '';
        host.innerHTML = '';
        if (kind === 'demo') {
          var f = document.createElement('iframe'); f.src = src + '?embed'; f.title = title; host.appendChild(f);
        } else if (kind === 'clip') {
          var v = document.createElement('video'); v.src = src; v.muted = true; v.loop = true; v.playsInline = true; v.autoplay = true; v.controls = true; host.appendChild(v);
        } else if (kind === 'yt') {
          var yf = document.createElement('iframe'); yf.src = 'https://www.youtube-nocookie.com/embed/' + src + '?autoplay=1&rel=0'; yf.allow = 'autoplay; fullscreen'; yf.setAttribute('allowfullscreen',''); yf.title = title; host.appendChild(yf);
        }
      });
    });
  });

  /* ---------- Backwards-compatible legacy hash links ---------- */
  if (location.hash && window.__TAMU_HOME__) {
    var parts = location.hash.replace(/^#\/?/, '').split('/');
    if (parts[1] && PROJECTS[parts[1]]) openCabinet(parts[1]);
    else if (parts[0] === 'about') location.href = 'about/';
    else if (parts[0] === 'contact') location.href = 'connect/';
    else if (parts[0] === 'showcase') location.href = 'projects/';
  }
})();
