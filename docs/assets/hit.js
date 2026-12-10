// 件数だけを数える（ページ表示と、商品へのリンクのクリック）。IP・Cookie・端末IDは使わない。
// 送り先は ustoolstudio.com の集計（無料Webツールと同じ仕組み）。キーは p_<商品>__gh_<道具名>（置き場所が gh_ で始まるのでこちらの分と区別できる）。
(function () {
  var API = "https://ustoolstudio.com/api/hit";
  function send(body) {
    try {
      fetch(API, { method: "POST", mode: "no-cors", body: JSON.stringify(body), keepalive: true, headers: { "Content-Type": "text/plain" } });
    } catch (e) {}
  }
  send({ e: "v", p: location.pathname.replace(/[^a-z0-9\-\/]/g, "").slice(0, 80) || "/" });
  document.addEventListener("click", function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest("a[data-k]") : null;
    if (a) send({ e: "a", k: a.getAttribute("data-k").slice(0, 40) });
  });
})();
