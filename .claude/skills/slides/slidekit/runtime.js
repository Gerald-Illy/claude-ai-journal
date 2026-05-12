const slides = document.querySelectorAll('.slide');
const deck        = document.querySelector('.deck');
const deckWrapper = document.querySelector('.deck-wrapper');
let current = 0;

// ── PPT-like scaling: keep 1920×1080 base, letterbox/pillarbox ──
function updateSlideScale() {
  const scale = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
  document.documentElement.style.setProperty('--slide-scale', scale.toFixed(4));
}
window.addEventListener('resize', updateSlideScale);

function getCurrentStep(slide) {
  const vis = [...slide.querySelectorAll('.org-step-col:not(.hidden)')];
  return vis.length ? Math.max(...vis.map(c => +c.dataset.step)) : 0;
}
function updateTrack(slide, activeStep) {
  slide.querySelectorAll('.step-pip').forEach(p => {
    const n = +p.dataset.step;
    p.classList.toggle('done',   n < activeStep);
    p.classList.toggle('active', n === activeStep);
  });
}

function updateCardGridCols(slide) {
  var maxStep = getCurrentStep(slide);
  slide.querySelectorAll('.org-step-col[data-hide-cols]').forEach(function(col) {
    var grid = col.querySelector('.org-card-grid');
    if (!grid) return;
    var rules = col.dataset.hideCols.trim().split(/\s+/);
    var hidden = {};
    rules.forEach(function(r) {
      var parts = r.split(':');
      if (maxStep >= parseInt(parts[0])) {
        parts[1].split(',').forEach(function(c) { hidden[c] = true; });
      }
    });
    grid.querySelectorAll('[data-col]').forEach(function(cell) {
      cell.style.display = hidden[cell.dataset.col] ? 'none' : '';
    });
    var widths = [];
    grid.querySelectorAll('.gcg-header').forEach(function(h) {
      if (h.style.display !== 'none') widths.push(h.dataset.colWidth || '1fr');
    });
    grid.style.gridTemplateColumns = widths.join(' ');
  });
}

function updateFlexCols(slide) {
  var maxStep = getCurrentStep(slide);
  slide.querySelectorAll('.org-step-col[data-flex-on-step]').forEach(function(col) {
    var rules = col.dataset.flexOnStep.trim().split(/\s+/);
    var flex = col.dataset.baseFlex || '1';
    rules.forEach(function(r) {
      var parts = r.split(':');
      if (maxStep >= parseInt(parts[0])) flex = parts[1];
    });
    col.style.flex = flex;
  });
}

function advanceStep(slide) {
  const cur = getCurrentStep(slide), total = +slide.dataset.steps;
  if (cur >= total) return false;
  const nextNum = cur + 1;
  const next = slide.querySelector(`.org-step-col[data-step="${nextNum}"]`);
  if (next) {
    next.classList.remove('hidden');
    updateTrack(slide, nextNum);
    slide.querySelectorAll(`.org-step-col[data-compact-on-step="${nextNum}"]`).forEach(c => c.classList.add('compact'));
    updateCardGridCols(slide);
    updateFlexCols(slide);
    updateBreadcrumb();
  }
  return true;
}
function retreatStep(slide) {
  const cur = getCurrentStep(slide);
  if (cur <= 1) return false;
  const last = slide.querySelector(`.org-step-col[data-step="${cur}"]`);
  if (last) {
    last.classList.add('hidden');
    updateTrack(slide, cur - 1);
    slide.querySelectorAll(`.org-step-col[data-compact-on-step="${cur}"]`).forEach(c => c.classList.remove('compact'));
    updateCardGridCols(slide);
    updateFlexCols(slide);
    updateBreadcrumb();
  }
  return true;
}
function resetSteps(slide) {
  slide.querySelectorAll('.org-step-col').forEach(col => {
    col.classList.toggle('hidden', +col.dataset.step !== 1);
    col.classList.remove('compact');
  });
  updateTrack(slide, 1);
  updateCardGridCols(slide);
  updateFlexCols(slide);
}

function _applyShow(n, forward) {
  slides[current].classList.remove('active');
  current = Math.max(0, Math.min(n, slides.length - 1));
  const slide = slides[current];
  slide.classList.add('active');

  if (+slide.dataset.steps > 0) {
    if (forward) {
      resetSteps(slide);
    } else {
      slide.querySelectorAll('.org-step-col').forEach(c => {
        c.classList.remove('hidden');
        if (c.dataset.compactOnStep) c.classList.add('compact');
        else c.classList.remove('compact');
      });
      updateTrack(slide, +slide.dataset.steps);
      updateCardGridCols(slide);
      updateFlexCols(slide);
    }
  }

  const isScreensaver = slide.classList.contains('slide--screensaver');
  const wasScreensaver = deckWrapper.classList.contains('screensaver-active');
  if (isScreensaver !== wasScreensaver) {
    // Delay the deck resize until the outgoing slide has finished fading (250ms)
    setTimeout(() => deckWrapper.classList.toggle('screensaver-active', isScreensaver), 250);
  }
  updateBreadcrumb();
}

function show(n, forward = true) {
  _applyShow(n, forward);
}

/* ── Slide picker ────────────────────────────────────────── */
const hiddenSlides = new Set();

function findNextVisible(from, forward) {
  const total = slides.length;
  for (let i = 1; i < total; i++) {
    const n = forward ? (from + i) % total : (from - i + total) % total;
    if (!hiddenSlides.has(n)) return n;
  }
  return null;
}

function buildSlidePicker() {
  const picker = document.getElementById('slidePicker');
  if (!picker) return;

  // Read nav labels from breadcrumb (already in DOM)
  const navLabels = {};
  document.querySelectorAll('.bc-slide[data-slide]').forEach(el => {
    navLabels[+el.dataset.slide] = el.textContent.trim();
  });

  const header = document.createElement('div');
  header.className = 'slide-picker-header';
  header.innerHTML = '<span>Slides</span><span class="slide-picker-showall" id="pickerShowAll" onclick="resetAllSlides(event)">Show all</span>';
  picker.appendChild(header);
  slides.forEach(function(slide, i) {
    const title = navLabels[i] || ('Slide ' + (i + 1));
    const item = document.createElement('div');
    item.className = 'slide-picker-item is-visible';
    item.dataset.slideIdx = i;
    item.innerHTML =
      '<div class="slide-picker-check"></div>' +
      '<span class="slide-picker-num">' + (i + 1) + '</span>' +
      '<span class="slide-picker-label">' + title + '</span>';
    // Checkbox only: toggle visibility
    item.querySelector('.slide-picker-check').addEventListener('click', function(e) {
      e.stopPropagation();
      toggleSlideVisibility(i);
    });
    // Rest of row: navigate to slide + close picker
    item.addEventListener('click', function() {
      show(i, true);
      picker.classList.remove('open');
      const btn = document.getElementById('bcMenuBtn');
      if (btn) btn.classList.remove('active');
    });
    picker.appendChild(item);
  });
}

function refreshPickerItems() {
  document.querySelectorAll('.slide-picker-item[data-slide-idx]').forEach(function(item) {
    const i = +item.dataset.slideIdx;
    item.classList.toggle('is-visible', !hiddenSlides.has(i));
    item.classList.toggle('is-current', i === current);
  });
  const showAllBtn = document.getElementById('pickerShowAll');
  if (showAllBtn) showAllBtn.style.display = hiddenSlides.size > 0 ? '' : 'none';
}

function toggleSlidePicker(e) {
  e.stopPropagation();
  const picker = document.getElementById('slidePicker');
  const btn = document.getElementById('bcMenuBtn');
  if (!picker || !btn) return;
  const isOpen = picker.classList.contains('open');
  picker.classList.toggle('open', !isOpen);
  btn.classList.toggle('active', !isOpen);
  if (!isOpen) refreshPickerItems();
}

function toggleSlideVisibility(idx) {
  if (hiddenSlides.has(idx)) {
    hiddenSlides.delete(idx);
  } else {
    if (hiddenSlides.size >= slides.length - 1) return;
    hiddenSlides.add(idx);
    if (idx === current) {
      const next = findNextVisible(current, true);
      if (next !== null) show(next, true);
    }
  }
  refreshPickerItems();
  updateBreadcrumb();
}

function resetAllSlides(e) {
  if (e) e.stopPropagation();
  hiddenSlides.clear();
  refreshPickerItems();
  updateBreadcrumb();
}

document.addEventListener('click', function() {
  const picker = document.getElementById('slidePicker');
  const btn = document.getElementById('bcMenuBtn');
  if (picker && picker.classList.contains('open')) {
    picker.classList.remove('open');
    if (btn) btn.classList.remove('active');
  }
});

function handleNext() {
  const s = slides[current];
  if (+s.dataset.steps > 0 && advanceStep(s)) return;
  const next = findNextVisible(current, true);
  if (next !== null) show(next, true);
}
function handlePrev() {
  const s = slides[current];
  if (+s.dataset.steps > 0 && retreatStep(s)) return;
  const prev = findNextVisible(current, false);
  if (prev !== null) show(prev, false);
}

function bcNav(slideIdx, stepNum) {
  show(slideIdx, true);
  if (stepNum > 1) {
    const slide = slides[current];
    for (let s = 2; s <= stepNum; s++) {
      const col = slide.querySelector(`.org-step-col[data-step="${s}"]`);
      if (col) col.classList.remove('hidden');
      slide.querySelectorAll(`.org-step-col[data-compact-on-step="${s}"]`).forEach(c => c.classList.add('compact'));
    }
    updateTrack(slide, stepNum);
    updateCardGridCols(slide);
    updateFlexCols(slide);
    updateBreadcrumb();
  }
}

function updateBreadcrumb() {
  const si = current;
  const slide = slides[si];
  const stepNum = (slide && +slide.dataset.steps > 0) ? getCurrentStep(slide) : 0;

  const allItems = Array.from(document.querySelectorAll('.bc-slide, .bc-step'));

  // Determine active index in the flat list
  let activeIdx = -1;
  allItems.forEach((el, i) => {
    const esi = +el.dataset.slide;
    const est = el.dataset.step ? +el.dataset.step : 0;
    const isSlide = el.classList.contains('bc-slide');
    const isActive = isSlide ? (esi === si) : (esi === si && est === stepNum);
    if (isActive) activeIdx = i;
  });

  const doneCount = activeIdx; // number of items before active

  allItems.forEach((el, i) => {
    const esi = +el.dataset.slide;
    const est = el.dataset.step ? +el.dataset.step : 0;
    const isSlide = el.classList.contains('bc-slide');
    el.classList.remove('done', 'active', 'future');

    let state;
    if (isSlide) {
      state = esi < si ? 'done' : esi === si ? 'active' : 'future';
    } else {
      if (esi < si) state = 'done';
      else if (esi === si) state = est < stepNum ? 'done' : est === stepNum ? 'active' : 'future';
      else state = 'future';
    }
    el.classList.add(state);
    el.classList.toggle('bc-hidden-slide', hiddenSlides.has(esi));

    // Comet tail: closest to active = brightest, furthest = dimmest
    if (state === 'done' && doneCount > 0) {
      const dist = activeIdx - i; // 1 = immediately left of active
      const opacity = 0.85 - (dist - 1) / Math.max(doneCount - 1, 1) * 0.65;
      el.style.setProperty('--tail-opacity', Math.max(0.18, opacity).toFixed(2));
    } else {
      el.style.removeProperty('--tail-opacity');
    }
  });

  // Hide step-groups and separators adjacent to hidden slides
  const nav = document.querySelector('.breadcrumb-nav');
  if (nav) {
    const children = Array.from(nav.children);
    children.forEach(el => {
      if (el.classList.contains('bc-step-group')) {
        const stepEl = el.querySelector('.bc-step');
        const si = stepEl ? +stepEl.dataset.slide : -1;
        el.classList.toggle('bc-hidden-slide', hiddenSlides.has(si));
      }
    });
    children.forEach((el, i) => {
      if (!el.classList.contains('bc-sep')) return;
      const prev = children.slice(0, i).reverse().find(e => !e.classList.contains('bc-arrow') && !e.classList.contains('bc-sep'));
      const next = children.slice(i + 1).find(e => !e.classList.contains('bc-arrow') && !e.classList.contains('bc-sep'));
      const prevHidden = prev && prev.classList.contains('bc-hidden-slide');
      const nextHidden = next && next.classList.contains('bc-hidden-slide');
      el.style.display = (prevHidden || nextHidden) ? 'none' : '';
    });
  }

  const activeEl = document.querySelector('.bc-step.active') || document.querySelector('.bc-slide.active');
  if (activeEl) activeEl.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });

  // Progress fill: extend background to right edge of active item
  const bcEl = document.querySelector('.breadcrumb');
  if (bcEl && activeEl) {
    const bcRect = bcEl.getBoundingClientRect();
    const elRect = activeEl.getBoundingClientRect();
    const fillPct = ((elRect.right - bcRect.left) / bcRect.width * 100).toFixed(1);
    bcEl.style.setProperty('--bc-fill', fillPct + '%');
  } else if (bcEl) {
    bcEl.style.setProperty('--bc-fill', '0%');
  }

  // Update GitHub action links for current slide
  if (window.__slidekit) {
    var sk = window.__slidekit;
    var file = sk.slideFiles[si] || '';
    var filePath = sk.slidesPath ? sk.slidesPath + '/' + file : file;
    var editLink = document.getElementById('bcEditLink');
    var issueLink = document.getElementById('bcIssueLink');
    if (editLink) {
      editLink.href = sk.repoUrl + '/edit/main/' + filePath;
    }
    if (issueLink) {
      var slideTitle = (slides[si] && slides[si].querySelector('.slide-heading, .title-heading'))
        ? slides[si].querySelector('.slide-heading, .title-heading').textContent.trim()
        : file;
      issueLink.href = sk.repoUrl + '/issues/new?title=' +
        encodeURIComponent('Feedback: ' + slideTitle) +
        '&body=' + encodeURIComponent('**Slide:** `' + file + '`\n\n---\n\n');
    }
  }
}

document.addEventListener('keydown', e => {
  if (e.key === 'ArrowRight' || e.key === 'ArrowDown' || e.key === ' ') { e.preventDefault(); handleNext(); }
  if (e.key === 'ArrowLeft'  || e.key === 'ArrowUp')                     { e.preventDefault(); handlePrev(); }
});

/* ── Edge click zones with hover arrow icons ─────────────── */
(function () {
  const ZONE_W = 64; /* px — width of each clickable edge strip */

  function makeZone(side) {
    const z = document.createElement('div');
    z.style.cssText = [
      'position:fixed',
      side === 'left' ? 'left:0' : 'right:0',
      'top:0',
      'width:' + ZONE_W + 'px',
      'height:calc(100% - 34px)',
      'z-index:8888',
      'display:flex',
      'align-items:center',
      'justify-content:center',
      'cursor:pointer',
      'opacity:0',
      'transition:opacity 0.2s ease',
      'pointer-events:auto',
    ].join(';');

    const arrow = document.createElement('div');
    arrow.textContent = side === 'left' ? '‹' : '›';
    arrow.style.cssText = [
      'font-size:28px',
      'line-height:1',
      'color:rgba(255,255,255,0.75)',
      'background:rgba(255,255,255,0.08)',
      'border-radius:50%',
      'width:40px',
      'height:40px',
      'display:flex',
      'align-items:center',
      'justify-content:center',
      'backdrop-filter:blur(4px)',
      'user-select:none',
    ].join(';');

    z.appendChild(arrow);
    document.body.appendChild(z);

    z.addEventListener('mouseenter', () => { z.style.opacity = '1'; });
    z.addEventListener('mouseleave', () => { z.style.opacity = '0'; });
    z.addEventListener('click', () => { side === 'left' ? handlePrev() : handleNext(); });
    return z;
  }

  makeZone('left');
  makeZone('right');
})();

/* ── Card focus mode ─────────────────────────────────────── */
const CARD_SEL = '.content-card, .milestone-card, .person-card, .org-step-col';
const CARD_PARENT = new Map([
  ['content-card',  '.content-card-grid'],
  ['milestone-card','.milestone-cards'],
  ['person-card',   '.org-people'],
  ['org-step-col',  '.org-canvas'],
]);

document.addEventListener('click', e => {
  const card = e.target.closest(CARD_SEL);
  if (!card) return;
  e.stopPropagation();

  /* find matching parent selector */
  const cls = [...card.classList].find(c => CARD_PARENT.has(c));
  if (!cls) return;
  const container = card.closest(CARD_PARENT.get(cls));
  if (!container) return;

  const alreadyFocused = card.classList.contains('card-focused');
  container.querySelectorAll('.card-focused').forEach(c => c.classList.remove('card-focused'));
  container.classList.remove('has-focus');

  if (!alreadyFocused) {
    card.classList.add('card-focused');
    container.classList.add('has-focus');
  }
});
/* Escape clears focus */
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    document.querySelectorAll('.card-focused').forEach(c => c.classList.remove('card-focused'));
    document.querySelectorAll('.content-card-grid.has-focus').forEach(g => g.classList.remove('has-focus'));
  }
});

/* ── Touch / swipe support ───────────────────────────────── */
let _tx = null, _ty = null, _tt = null;
document.addEventListener('touchstart', e => {
  _tx = e.touches[0].clientX;
  _ty = e.touches[0].clientY;
  _tt = Date.now();
}, { passive: true });
document.addEventListener('touchend', e => {
  if (_tx === null) return;
  const dx = e.changedTouches[0].clientX - _tx;
  const dy = e.changedTouches[0].clientY - _ty;
  const dt = Date.now() - _tt;
  if (dt < 500 && Math.abs(dx) > Math.abs(dy) && Math.abs(dx) > 40) {
    dx < 0 ? handleNext() : handlePrev();
  }
  _tx = null; _ty = null;
}, { passive: true });

updateSlideScale();
buildSlidePicker();
show(0, true);
