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
  // どこから来たか（種類名だけ数える。URL・検索語は送らない）。同じサイト内の移動は数えない。
  function source() {
    var q = /[?&]utm_source=([^&#]*)/.exec(location.search);
    if (q) {
      var u = "";
      try { u = decodeURIComponent(q[1]); } catch (e) { u = q[1]; }
      return ("u_" + u.toLowerCase().replace(/[^a-z0-9_]/g, "_")).slice(0, 40);
    }
    var h = "";
    try { h = new URL(document.referrer).hostname; } catch (e) {}
    if (!h) return "direct";
    if (h === location.hostname) return "";
    var m = [["google", "google"], ["bing", "bing"], ["yahoo", "yahoo"], ["duckduckgo", "ddg"], ["chatgpt", "chatgpt"], ["openai", "chatgpt"], ["perplexity", "perplexity"], ["zenn.dev", "zenn"], ["qiita.com", "qiita"], ["note.com", "note"], ["threads", "threads"], ["instagram", "instagram"], ["t.co", "x"], ["x.com", "x"], ["twitter", "x"], ["facebook", "facebook"], ["github", "github"], ["booth.pm", "booth"], ["coconala", "coconala"], ["ustoolstudio.com", "ustool"], ["hatena", "hatena"], ["tsukurulog", "tsukurulog"]];
    // 「.」を含む物はドメインとして末尾一致（microsoft.com を t.co と数えない）、それ以外は名前の一部で見る。
    for (var i = 0; i < m.length; i++) {
      var d = m[i][0];
      if (d.indexOf(".") >= 0 ? (h === d || h.slice(-d.length - 1) === "." + d) : h.indexOf(d) >= 0) return m[i][1];
    }
    return "other";
  }
  var s = source();
  if (s) send({ e: "r", s: s });
  document.addEventListener("click", function (ev) {
    var a = ev.target && ev.target.closest ? ev.target.closest("a[data-k]") : null;
    if (a) send({ e: "a", k: a.getAttribute("data-k").slice(0, 40) });
  });
})();
