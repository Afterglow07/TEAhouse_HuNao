(function () {
  'use strict';
  var SOURCE = 'https://www.discoverhongkong.com/tc/place-to-go/travel.guide-maxim-s-palace.html';
  var foods = [
    { name: '水晶虾饺', short: '虾饺', sub: '一笼蒸点', x: 0, y: 0 },
    { name: '干蒸烧卖', short: '烧卖', sub: '一笼蒸点', x: 50, y: 0 },
    { name: '蜜汁叉烧包', short: '叉烧包', sub: '一笼包点', x: 100, y: 0 },
    { name: '鲜虾肠粉', short: '肠粉', sub: '一碟滑点', x: 0, y: 100 },
    { name: '香煎萝卜糕', short: '萝卜糕', sub: '一碟煎点', x: 50, y: 100 },
    { name: '酥皮蛋挞', short: '蛋挞', sub: '一碟甜点', x: 100, y: 100 }
  ];
  var panel = document.getElementById('menu-panel');
  var book = panel.querySelector('.menu-book');
  var left = panel.querySelector('.book-page.left');
  var right = panel.querySelector('.book-page.right');
  var pageLabel = document.getElementById('book-page-label');
  var previous = document.getElementById('book-previous');
  var next = document.getElementById('book-next');
  var selected = 0, spread = 0, view = 'catalog', ordered = false, timer = null, turnTimer = null;

  function photo(index, extra) {
    var f = foods[index];
    return '<span class="food-photo ' + (extra || '') + '" role="img" aria-label="' + f.name + '的 AI 菜单示意图" style="--food-x:' + f.x + '%;--food-y:' + f.y + '%"></span>';
  }
  function choice(index, hero) {
    var f = foods[index];
    return '<button class="food-choice ' + (hero ? 'hero-food' : '') + '" data-food="' + index + '" aria-label="近看' + f.name + '">' + photo(index) + '<span class="food-name">' + f.name + '<small>' + f.sub + '</small></span></button>';
  }
  function source() {
    return '<a class="book-source" href="' + SOURCE + '" target="_blank" rel="noopener noreferrer">香港旅发局 · 美心皇宫 ↗</a>';
  }
  function render() {
    var f = foods[selected];
    previous.disabled = view === 'catalog' && spread === 0;
    next.disabled = view !== 'catalog' || spread === 1;
    if (view === 'catalog') {
      var start = spread * 3;
      left.innerHTML = '<h2>' + (spread ? '再来一碟' : '一盅两件') + '</h2><p class="book-caption">胡闹茶楼 · 图上点心可近看</p>' + choice(start, true);
      right.innerHTML = '<h3>' + (spread ? '煎点 · 甜点' : '蒸笼里的好味') + '</h3><p class="book-caption">翻一翻，慢慢挑。</p><div class="paired-food">' + choice(start + 1) + choice(start + 2) + '</div><div class="book-actions"><button class="book-action secondary" data-action="evidence">菜单以外，还有怎样的点法？</button></div>';
      left.dataset.page = spread ? '三' : '一'; right.dataset.page = spread ? '四' : '二';
      pageLabel.textContent = spread ? '煎点与甜点 · 3—4 页' : '蒸点与包点 · 1—2 页';
    } else if (view === 'dish') {
      left.innerHTML = '<h2>' + f.name + '</h2><p class="book-caption">先看图，再点一份。</p><div class="hero-food">' + photo(selected) + '</div>';
      right.innerHTML = '<h3>给这一桌添一味</h3><p class="book-caption">桌号 08 · 菜单点单体验</p><div class="book-order"><strong>' + f.short + '　1 份</strong>' + (ordered ? '<span class="ink-mark">已记单</span>' : '<p class="book-body">选好后，把这一份交给茶楼。</p>') + '</div><p class="book-body" role="status">' + (ordered ? '这一回，你先看菜单上的图，再把选择交出去。' : '点一下，看看你的选择怎样留下记录。') + '</p><div class="book-actions">' + (ordered ? '<button class="book-action" data-action="trolley">放下菜单，去推车边选虾饺</button><button class="book-action secondary" data-action="evidence">这两种点法有什么不同？</button>' : '<button class="book-action" data-action="order">请给我上一份</button>') + '<button class="book-action secondary" data-action="catalog">继续翻菜单</button></div>';
      left.dataset.page = '近看'; right.dataset.page = '点单'; pageLabel.textContent = f.name + ' · 桌边小体验';
    } else {
      left.innerHTML = '<h2>点心也会走到身边</h2><p class="book-caption">先在菜单上挑，再试试推车边的选择。</p><div class="hero-food">' + photo(selected) + '</div><p class="book-body">同一份' + f.short + '，换一种点法。</p>';
      right.innerHTML = '<h3>两种点法，今天仍可并存</h3><p class="book-body">香港旅发局介绍：大会堂美心皇宫平日提供单点菜单，周末还有由推车送上的点心。</p><p class="book-body">这条线索让我们比较“先看图选点心”和“看着推车挑点心”。它没有证明所有茶楼都依次经历同一种变化。</p>' + source() + '<details class="book-evidence"><summary>继续问：推车点心已经消失了吗？</summary><p>这份资料仍介绍该店的周末推车点心。传统点法可以留在当下；具体做法还要看店铺与时段。</p></details><div class="book-actions"><button class="book-action" data-action="trolley">合上菜单，到推车边选虾饺</button><button class="book-action secondary" data-action="catalog">回到图文菜单</button></div>';
      left.dataset.page = '线索'; right.dataset.page = '依据'; pageLabel.textContent = '同一桌 · 另一种点法';
    }
  }
  function show(nextView, turn) {
    clearTimeout(turnTimer);
    book.classList.remove('turning');
    view = nextView;
    if (turn && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      void book.offsetWidth; book.classList.add('turning');
      turnTimer = setTimeout(function () { render(); book.classList.remove('turning'); }, 260);
    } else render();
  }
  function changePage(direction) {
    if (view !== 'catalog') { show('catalog', true); return; }
    var target = Math.max(0, Math.min(1, spread + direction));
    if (target !== spread) { spread = target; show('catalog', true); }
  }
  previous.addEventListener('click', function () { changePage(-1); });
  next.addEventListener('click', function () { changePage(1); });
  panel.addEventListener('click', function (e) {
    var food = e.target.closest('[data-food]');
    if (food) { selected = Number(food.dataset.food); ordered = false; show('dish', true); return; }
    var action = e.target.closest('[data-action]');
    if (!action) return;
    switch (action.dataset.action) {
      case 'order': ordered = true; render(); break;
      case 'catalog': show('catalog', true); break;
      case 'evidence': show('evidence', true); break;
      case 'trolley': selected = 0; document.dispatchEvent(new CustomEvent('teahouse:trolley', { detail: { selected: selected, name: foods[selected].name } })); break;
    }
  });
  document.addEventListener('keydown', function (e) {
    if (!panel.classList.contains('show')) return;
    if (e.code === 'ArrowLeft') { changePage(-1); e.preventDefault(); }
    if (e.code === 'ArrowRight') { changePage(1); e.preventDefault(); }
  });
  // A horizontal swipe turns a paper leaf; ordinary taps still select a pictured dish.
  var touchX = null, touchY = null;
  book.addEventListener('touchstart', function (e) { if (e.touches.length === 1) { touchX = e.touches[0].clientX; touchY = e.touches[0].clientY; } }, { passive: true });
  book.addEventListener('touchend', function (e) {
    if (touchX === null || !e.changedTouches.length) return;
    var dx = e.changedTouches[0].clientX - touchX, dy = e.changedTouches[0].clientY - touchY;
    touchX = null;
    if (Math.abs(dx) > 65 && Math.abs(dx) > Math.abs(dy) * 1.5) changePage(dx < 0 ? 1 : -1);
  }, { passive: true });
  window.TeaMenuBook = {
    open: function () {
      clearTimeout(timer); clearTimeout(turnTimer); book.classList.remove('is-open', 'turning');
      render();
      timer = setTimeout(function () { book.classList.add('is-open'); }, 180);
    },
    close: function () { clearTimeout(timer); clearTimeout(turnTimer); book.classList.remove('is-open', 'turning'); },
    showEvidence: function () { view = 'evidence'; },
    photo: photo,
    get selection() { return { index: selected, name: foods[selected].name }; }
  };
  render();
})();
