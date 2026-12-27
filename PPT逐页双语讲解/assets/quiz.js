/* 识图专项 · 自测模式 + 图种筛选 + 页内搜索 */
(function () {
  var cards = [].slice.call(document.querySelectorAll('.qcard'));
  var secs = [].slice.call(document.querySelectorAll('.qdeck-sec'));
  var input = document.getElementById('qq');
  var stat = document.getElementById('qstat');
  var modeBtn = document.getElementById('modebtn');
  var typeBar = document.getElementById('typebar');
  var total = cards.length;
  var curType = '';

  if (!total) return;

  function matchType(raw, sel) {
    if (!sel) return true;
    var toks = (raw || '').split('|');
    if (sel.indexOf('+') > -1) {
      var need = sel.split('+').map(function (x) {
        return x === '平' ? '平面' : x === '立' ? '立面' : x === '剖' ? '剖面' : x;
      });
      return need.every(function (n) { return toks.indexOf(n) > -1; });
    }
    return toks.indexOf(sel) > -1;
  }

  function apply() {
    var q = (input && input.value || '').trim().toLowerCase();
    var n = 0;
    cards.forEach(function (c) {
      var hitQ = !q || c.textContent.toLowerCase().indexOf(q) > -1;
      var hitT = matchType(c.getAttribute('data-types') || '', curType);
      var show = hitQ && hitT;
      c.style.display = show ? '' : 'none';
      if (show) n++;
    });
    secs.forEach(function (s) {
      var any = s.querySelector('.qcard:not([style*="none"])');
      // fallback: explicit check (some browsers normalize the inline style)
      if (!any) {
        any = [].slice.call(s.querySelectorAll('.qcard')).some(function (c) { return c.style.display !== 'none'; });
      }
      s.style.display = any ? '' : 'none';
    });
    if (stat) {
      stat.textContent = (q || curType)
        ? ('显示 ' + n + ' / ' + total + ' 题')
        : ('共 ' + total + ' 题 · 先看图，后核对');
    }
  }

  /* ---- 自测模式：遮住答案，点卡片核对 ---- */
  if (modeBtn) {
    modeBtn.addEventListener('click', function (e) {
      e.preventDefault();
      var on = document.body.classList.toggle('quizmode');
      modeBtn.textContent = on ? '自测模式：开（点此关闭）' : '自测模式：关（点此开启）';
      if (!on) {
        cards.forEach(function (c) { c.classList.remove('revealed'); });
      }
    });
    document.addEventListener('click', function (e) {
      if (!document.body.classList.contains('quizmode')) return;
      var t = e.target;
      var ans = t && t.closest ? t.closest('.answers') : null;
      if (!ans) return;
      var card = ans.closest('.qcard');
      if (card && !card.classList.contains('revealed')) {
        e.preventDefault();
        card.classList.add('revealed');
      }
    });
  }

  /* ---- 图种筛选 ---- */
  if (typeBar) {
    typeBar.addEventListener('click', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('a[data-type]') : null;
      if (!a) return;
      e.preventDefault();
      curType = a.getAttribute('data-type') || '';
      [].slice.call(typeBar.querySelectorAll('a')).forEach(function (x) {
        x.classList.toggle('on', x === a);
      });
      apply();
    });
  }

  /* ---- 搜索 ---- */
  if (input) {
    var timer = null;
    input.addEventListener('input', function () {
      clearTimeout(timer);
      timer = setTimeout(apply, 80);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === '/' && document.activeElement !== input) {
        e.preventDefault();
        input.focus();
      }
      if (e.key === 'Escape' && document.activeElement === input) {
        input.value = '';
        apply();
        input.blur();
      }
    });
  }

  apply();
})();
