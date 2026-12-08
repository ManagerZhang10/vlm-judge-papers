/* 工作页面通用交互：左侧目录高亮 + 悬停出图按住空格看原图 + 大图（大图里同样按空格）。
   约定：目录 <nav class="toc"> 里的 a[href="#id"]；出图 <img class="out" data-raw="原图URL" data-full="出图大图" data-raw-full="原图大图">。 */
(function () {
  var L = [].slice.call(document.querySelectorAll('nav.toc a')),
      S = [].slice.call(document.querySelectorAll('.wrap section[id], .wrap h3[id]'));
  function spy() { var c = S[0]; S.forEach(function (s) { if (s.getBoundingClientRect().top < 120) c = s; });
    L.forEach(function (a) { a.classList.toggle('on', !!c && a.getAttribute('href') === '#' + c.id); }); }
  addEventListener('scroll', spy, { passive: true }); spy();

  var lb = document.createElement('div'); lb.id = 'lb'; lb.hidden = true; lb.innerHTML = '<img><div></div>';
  document.body.appendChild(lb); var li = lb.querySelector('img'), lt = lb.querySelector('div'), hover = null;
  lb.onclick = function () { lb.hidden = true; };
  document.addEventListener('click', function (e) { var im = e.target.closest && e.target.closest('img.out,img.src');
    if (!im) return; var out = im.classList.contains('out');
    lb.dataset.fin = out ? (im.dataset.full || im.src) : ''; lb.dataset.raw = out ? (im.dataset.rawFull || im.dataset.raw || '') : '';
    li.src = out ? lb.dataset.fin : (im.dataset.full || im.src);
    lt.textContent = out ? '出图（按住空格看原图，Esc 或点击关闭）' : '原图（Esc 或点击关闭）'; lb.hidden = false; });
  document.addEventListener('mouseover', function (e) { hover = e.target.closest ? e.target.closest('img.out') : null; });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { lb.hidden = true; return; }
    if (e.code !== 'Space' || e.target.closest('input,textarea')) return;
    if (!lb.hidden && lb.dataset.raw) { e.preventDefault(); li.src = lb.dataset.raw; lt.textContent = '原图（松开空格回到出图）'; return; }
    if (hover && hover.dataset.raw) { e.preventDefault(); if (!hover.dataset.o) { hover.dataset.o = hover.src; hover.src = hover.dataset.raw; } } });
  document.addEventListener('keyup', function (e) { if (e.code !== 'Space') return;
    if (!lb.hidden && lb.dataset.fin) { li.src = lb.dataset.fin; lt.textContent = '出图（按住空格看原图，Esc 或点击关闭）'; return; }
    if (hover && hover.dataset.o) { hover.src = hover.dataset.o; delete hover.dataset.o; } });
})();
