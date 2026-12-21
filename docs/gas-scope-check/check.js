// GASの権限（スコープ）・トリガー 一覧（ブラウザ版とテストで共用）。規則は rules.json。
// Python 版（gas-scope-check/gas_scope_check.py）と同じ判定にそろえている。
(function (root) {
  const BASE = "https://www.googleapis.com/auth/";
  const full = s => (s.startsWith("https://") ? s : BASE + s);

  // コメントと文字列の中身を空白にする（位置と改行は保つ）
  function mask(src) {
    let out = "", st = "code", q = "";
    for (let i = 0; i < src.length; i++) {
      const c = src[i], n = src[i + 1];
      const blank = c === "\n" ? "\n" : " ";
      if (st === "code") {
        if (c === "/" && n === "/") { st = "line"; out += "  "; i++; }
        else if (c === "/" && n === "*") { st = "block"; out += "  "; i++; }
        else if (c === "'" || c === '"' || c === "`") { st = "str"; q = c; out += c; }
        else out += c;
      } else if (st === "line") {
        if (c === "\n") { st = "code"; out += "\n"; } else out += " ";
      } else if (st === "block") {
        if (c === "*" && n === "/") { st = "code"; out += "  "; i++; } else out += blank;
      } else {
        if (c === "\\" && i + 1 < src.length) { out += " " + (n === "\n" ? "\n" : " "); i++; }
        else if (c === q) { st = "code"; out += c; }
        else out += blank;
      }
    }
    return out;
  }

  const lineOf = (s, pos) => s.slice(0, pos).split("\n").length;

  function linesOf(m, re) {
    const r = new RegExp(re, "g"), ls = [];
    let x;
    while ((x = r.exec(m))) { const l = lineOf(m, x.index); if (!ls.includes(l)) ls.push(l); if (x[0] === "") r.lastIndex++; }
    return ls;
  }

  // 関数名 → 本文（{ } の中）
  function functions(m) {
    const fs = {}, re = /\bfunction\s+([A-Za-z_$][\w$]*)\s*\(/g;
    let x;
    while ((x = re.exec(m))) {
      const open = m.indexOf("{", x.index + x[0].length);
      if (open < 0) continue;
      let d = 0, j = open;
      for (; j < m.length; j++) { if (m[j] === "{") d++; else if (m[j] === "}") { d--; if (d === 0) break; } }
      fs[x[1]] = { start: x.index, body: m.slice(open + 1, j) };
    }
    return fs;
  }

  // 本文から呼ばれている（このコードの）関数を、たどれるだけたどる
  function reach(name, fs) {
    const seen = [name], todo = [name];
    while (todo.length) {
      const b = fs[todo.pop()].body;
      for (const k of Object.keys(fs)) {
        if (seen.includes(k)) continue;
        if (new RegExp("(^|[^\\w$.])" + k.replace(/\$/g, "\\$") + "\\s*\\(").test(b)) { seen.push(k); todo.push(k); }
      }
    }
    return seen;
  }

  function parseTriggers(src, m, fs, R) {
    const out = [], re = /\bScriptApp\.newTrigger\s*\(/g;
    let x;
    while ((x = re.exec(m))) {
      const after = x.index + x[0].length;
      const am = /^\s*['"`]([\w$]+)['"`]/.exec(src.slice(after));
      const handler = am ? am[1] : "";
      const endC = m.indexOf(".create(", after);
      const nextT = m.slice(after).search(/\bScriptApp\.newTrigger\s*\(/);
      const limit = nextT < 0 ? m.length : after + nextT;
      const hasCreate = endC >= 0 && endC < limit;
      const chain = m.slice(after, hasCreate ? endC : Math.min(limit, after + 400)).replace(/\s+/g, "");
      const chainSrc = src.slice(after, hasCreate ? endC : Math.min(limit, after + 400)).replace(/\s+/g, "");
      const t = { kind: "install", handler: handler, line: lineOf(m, x.index), event: "", detail: "", issues: [] };
      const ev = /\.(onEdit|onChange|onFormSubmit|onOpen|onEventUpdated)\(/.exec(chain);
      if (/\.timeBased\(/.test(chain)) {
        t.event = "time";
        const parts = [];
        let y;
        const ty = /\.(everyMinutes|everyHours|everyDays|everyWeeks|atHour|nearMinute|onWeekDay|onMonthDay|at|after|atDate|inTimezone)\(([^)]*)\)/g;
        while ((y = ty.exec(chainSrc))) parts.push(y[1] + "(" + y[2].replace(/^ScriptApp\.WeekDay\./, "") + ")");
        t.detail = parts.join(" ");
        const em = /\.everyMinutes\((\d+)\)/.exec(chainSrc);
        if (em && !R.minutes.includes(Number(em[1]))) t.issues.push({ level: "ng", code: "minutes", msg: "everyMinutes は 1・5・10・15・30 のどれかしか使えない（" + em[1] + " は作る時にエラー）" });
        if (/\.(atHour|nearMinute)\(/.test(chain) && !/\.(everyDays|everyWeeks)\(/.test(chain)) t.issues.push({ level: "ng", code: "freq", msg: "atHour・nearMinute を使う時は everyDays か everyWeeks で頻度を決める必要がある" });
      } else if (ev) {
        t.event = ev[1];
        const src2 = /\.for(Spreadsheet|Form|Document|UserCalendar)\(/.exec(chain);
        t.detail = src2 ? "for" + src2[1] : "";
      }
      if (!hasCreate) t.issues.push({ level: "ng", code: "nocreate", msg: ".create() が無いので、このトリガーは作られない" });
      if (handler && !fs[handler]) t.issues.push({ level: "ng", code: "nohandler", msg: "動かす関数「" + handler + "」がこのコードに無い（名前の打ち間違い？）" });
      if (handler && t.event && t.event !== "time" && handler === t.event && R.simple.includes(handler)) t.issues.push({ level: "check", code: "twice", msg: "関数名が「" + handler + "」なので単純トリガーとしても動き、1回の操作で2回動く。関数名を変える" });
      out.push(t);
    }
    return out;
  }

  function check(src, manifestText, R) {
    const m = mask(src);
    const onlyCurrent = /@OnlyCurrentDoc\b/.test(src) && !/@NotOnlyCurrentDoc\b/.test(src);
    const fs = functions(m);
    const scopes = [];
    for (const s of R.services) {
      const ls = linesOf(m, s.re);
      if (!ls.length) continue;
      let scope = s.scope, advice = "", level = s.level, alt = "";
      if (s.current) {
        const other = new RegExp(s.other).test(m);
        if (!other) alt = full(s.current);
        if (onlyCurrent && !other) scope = s.current;
        else if (!onlyCurrent && !other) advice = "開いているファイルだけを使うなら、コードの先頭に /** @OnlyCurrentDoc */ と書くと「このファイルだけ」の権限に狭まる";
      }
      if (s.id === "drive" && !new RegExp(R.driveWrite).test(m)) advice = "読むだけに見える。appsscript.json の oauthScopes に drive.readonly を書くと「見るだけ」に狭められる";
      if (s.id === "gmail") {
        const calls = (m.match(/\bGmailApp\.(\w+)/g) || []).map(c => c.split(".")[1]);
        if (calls.length && calls.every(c => c === "sendEmail")) advice = "送るだけなら MailApp.sendEmail に変えると、Gmail全体ではなく「メールを送る」だけの権限で済む";
      }
      if (scope.endsWith(".currentonly")) level = "narrow";
      scopes.push({ id: s.id, scope: full(scope), what: scope.endsWith(".currentonly") ? "このファイルだけを見る・編集する" : s.what, level: level, lines: ls, advice: advice, alt: alt });
    }
    const issues = [];
    if (new RegExp(R.advanced).test(m)) issues.push({ level: "check", code: "advanced", msg: "高度なサービス（Drive. や Sheets. など）を使っている。その権限は上の表に出ず、@OnlyCurrentDoc でも狭まらない" });

    // トリガー
    const triggers = [];
    const svc = {};
    R.services.forEach(s => { svc[s.id] = s; });
    for (const name of R.simple) {
      if (!fs[name]) continue;
      const t = { kind: "simple", handler: name, line: lineOf(m, fs[name].start), event: name, detail: "", issues: [] };
      if (name !== "doGet" && name !== "doPost") {
        const used = [];
        for (const f of reach(name, fs)) {
          const b = fs[f].body;
          for (const id of R.notInSimple) if (!used.includes(id) && new RegExp(svc[id].re).test(b)) used.push(id);
          if (!used.includes("otherfile") && /\b(SpreadsheetApp|DocumentApp|SlidesApp|FormApp)\.(openById|openByUrl|open)\(/.test(b)) used.push("otherfile");
        }
        if (used.length) t.issues.push({ level: "ng", code: "auth:" + used.join(","), msg: "単純トリガーは許可が要る処理を使えず止まる（" + used.map(u => u === "otherfile" ? "ほかのファイルを開く" : svc[u].name).join("・") + "）。関数名を変えて、インストール型トリガーにする" });
      }
      triggers.push(t);
    }
    const inst = parseTriggers(src, m, fs, R);
    triggers.push(...inst);
    if (inst.length && !/\b(getProjectTriggers|getUserTriggers|deleteTrigger)\b/.test(m)) issues.push({ level: "check", code: "dup", msg: "トリガーを作るコードに、今あるトリガーを確かめる・消す処理が無い。2回実行すると同じトリガーが2つになり、2回ずつ動く" });

    // appsscript.json と比べる
    let manifest = null;
    if (manifestText && manifestText.trim()) {
      try { manifest = JSON.parse(manifestText); } catch (e) { issues.push({ level: "ng", code: "json", msg: "appsscript.json を読めなかった（JSON の形が崩れている）" }); }
    }
    if (manifest && Array.isArray(manifest.oauthScopes)) {
      const have = manifest.oauthScopes;
      const broader = { "drive.readonly": ["drive"], "calendar.readonly": ["calendar"] };
      const covers = (need, h) => {
        if (h === need) return true;
        const n = need.replace(BASE, "");
        if (n.endsWith(".currentonly") && h === BASE + n.replace(".currentonly", "")) return true;
        return (broader[n] || []).some(b => h === BASE + b);
      };
      for (const s of scopes) {
        let need = s.scope;
        if (s.id === "drive" && have.includes(BASE + "drive.readonly") && s.advice) need = BASE + "drive.readonly";
        if (!have.some(h => covers(need, h) || (s.alt && h === s.alt))) issues.push({ level: "ng", code: "missing:" + need.replace(BASE, ""), msg: "appsscript.json の oauthScopes に " + need + " が無い。実行すると権限のエラーで止まる" });
      }
      for (const h of have) {
        if (!scopes.some(s => covers(s.scope, h) || covers(h, s.scope) || h === s.alt || (s.id === "drive" && h === BASE + "drive.readonly"))) issues.push({ level: "check", code: "extra:" + h.replace(BASE, ""), msg: "oauthScopes の " + h + " は、このコードでは使っていないように見える（消すと許可画面が短くなる）" });
      }
    }
    return { scopes: scopes, triggers: triggers, issues: issues, onlyCurrent: onlyCurrent };
  }

  // テスト用の短い形
  function brief(r) {
    return {
      scopes: r.scopes.map(s => s.level + ":" + s.scope.replace(BASE, "") + (s.advice ? "+" : "")),
      triggers: r.triggers.map(t => [t.kind, t.handler, t.event].concat(t.issues.map(i => i.code)).join(":")),
      issues: r.issues.map(i => i.code)
    };
  }

  const api = { mask: mask, check: check, brief: brief };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.GasScopeCheck = api;
})(this);
