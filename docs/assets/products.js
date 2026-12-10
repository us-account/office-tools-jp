// products.json から、道具ごとの「次の困りごと」に合う商品を1〜2個出す。
// 使い方: <div id="next" data-tool="vba2gas" data-tags="migration,fix" data-max="2"></div>
window.UsToolProducts = (function () {
  var cache = null;
  function base() { return document.querySelector('script[src*="assets/products.js"]').src.replace(/assets\/products\.js.*$/, ""); }
  function load() { return cache || (cache = fetch(base() + "products.json?d=" + new Date().toISOString().slice(0, 10)).then(function (r) { return r.json(); })); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  // 業務以外（趣味・生活）の物を1つだけ、表示のたびに入れ替えて出す（会長 12/11）。
  function life(d, tool, utm) {
    var l = d.products.filter(function (p) { return p.tags.indexOf("life") >= 0; });
    if (!l.length) return "";
    var p = l[Math.floor(Math.random() * l.length)];
    var url = p.url + (p.url.indexOf("?") < 0 ? "?" : "&") + utm;
    return '<p class="life">ほかにも作っています：<a data-k="' + esc("p_" + p.k + "__gh_" + tool) + '" href="' + esc(url) + '" target="_blank" rel="noopener">' + esc(p.title) + "</a>（" + esc(p.where) + "）</p>";
  }
  function render(el, tool, keys, heading) {
    return load().then(function (d) {
      var byK = {}; d.products.forEach(function (p) { byK[p.k] = p; });
      var items = keys.map(function (k) { return byK[k]; }).filter(Boolean);
      if (!items.length) { el.innerHTML = ""; return; }
      var utm = "utm_source=github&utm_medium=tool&utm_campaign=" + tool;
      el.innerHTML = '<div class="next-box"><strong>' + esc(heading || "次はこれが役に立つかもしれません") + '</strong>（Us.Toolの商品）<ul>' +
        items.map(function (p) {
          var url = p.url + (p.url.indexOf("?") < 0 ? "?" : "&") + utm;
          return '<li><a data-k="' + esc("p_" + p.k + "__gh_" + tool) + '" href="' + esc(url) + '" target="_blank" rel="noopener">' + esc(p.title) + "</a>（" + esc(p.where) + "）— " + esc(p.for) + "</li>";
        }).join("") + '</ul>' + life(d, tool, utm) + '<a data-k="' + esc("p_list__gh_" + tool) + '" href="https://ustoolstudio.com/tools/products/?' + utm + '" target="_blank" rel="noopener">Us.Toolの商品一覧</a></div>';
    });
  }
  return { load: load, render: render };
})();
