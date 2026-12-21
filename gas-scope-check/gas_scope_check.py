#!/usr/bin/env python3
"""GASの権限（スコープ）・トリガー 一覧

Google Apps Script（.gs）のコードを渡すと、実行の時に許可画面で聞かれる権限と、
仕掛けてあるトリガー（onEdit・時間で動く物など）を一覧にし、よくあるつまずきを指摘します。

使い方:
    python gas_scope_check.py コード.gs
    python gas_scope_check.py コード.gs --manifest appsscript.json
    python gas_scope_check.py コード.gs --json

標準ライブラリだけで動きます（Python 3.8 以上）。ブラウザ版（docs/gas-scope-check/check.js）と同じ判定です。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "https://www.googleapis.com/auth/"
A = re.ASCII


def load_rules(path: Path = HERE / "rules.json") -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def full(s: str) -> str:
    return s if s.startswith("https://") else BASE + s


def mask(src: str) -> str:
    """コメントと文字列の中身を空白にする（位置と改行は保つ）"""
    out, st, q, i, n = [], "code", "", 0, len(src)
    while i < n:
        c = src[i]
        nx = src[i + 1] if i + 1 < n else ""
        blank = "\n" if c == "\n" else " "
        if st == "code":
            if c == "/" and nx == "/":
                st = "line"; out.append("  "); i += 1
            elif c == "/" and nx == "*":
                st = "block"; out.append("  "); i += 1
            elif c in "'\"`":
                st = "str"; q = c; out.append(c)
            else:
                out.append(c)
        elif st == "line":
            if c == "\n":
                st = "code"; out.append("\n")
            else:
                out.append(" ")
        elif st == "block":
            if c == "*" and nx == "/":
                st = "code"; out.append("  "); i += 1
            else:
                out.append(blank)
        else:
            if c == "\\" and i + 1 < n:
                out.append(" " + ("\n" if nx == "\n" else " ")); i += 1
            elif c == q:
                st = "code"; out.append(c)
            else:
                out.append(blank)
        i += 1
    return "".join(out)


def line_of(s: str, pos: int) -> int:
    return s.count("\n", 0, pos) + 1


def lines_of(m: str, rx: str) -> list:
    ls = []
    for x in re.finditer(rx, m, A):
        ln = line_of(m, x.start())
        if ln not in ls:
            ls.append(ln)
    return ls


def functions(m: str) -> dict:
    fs = {}
    for x in re.finditer(r"\bfunction\s+([A-Za-z_$][\w$]*)\s*\(", m, A):
        op = m.find("{", x.end())
        if op < 0:
            continue
        d, j = 0, op
        while j < len(m):
            if m[j] == "{":
                d += 1
            elif m[j] == "}":
                d -= 1
                if d == 0:
                    break
            j += 1
        fs[x.group(1)] = {"start": x.start(), "body": m[op + 1:j]}
    return fs


def reach(name: str, fs: dict) -> list:
    seen, todo = [name], [name]
    while todo:
        b = fs[todo.pop()]["body"]
        for k in fs:
            if k in seen:
                continue
            if re.search(r"(^|[^\w$.])" + re.escape(k) + r"\s*\(", b, A):
                seen.append(k); todo.append(k)
    return seen


def parse_triggers(src: str, m: str, fs: dict, R: dict) -> list:
    out = []
    for x in re.finditer(r"\bScriptApp\.newTrigger\s*\(", m, A):
        after = x.end()
        am = re.match(r"\s*['\"`]([\w$]+)['\"`]", src[after:], A)
        handler = am.group(1) if am else ""
        end_c = m.find(".create(", after)
        nt = re.search(r"\bScriptApp\.newTrigger\s*\(", m[after:], A)
        limit = after + nt.start() if nt else len(m)
        has_create = 0 <= end_c < limit
        stop = end_c if has_create else min(limit, after + 400)
        chain = re.sub(r"\s+", "", m[after:stop])
        chain_src = re.sub(r"\s+", "", src[after:stop])
        t = {"kind": "install", "handler": handler, "line": line_of(m, x.start()), "event": "", "detail": "", "issues": []}
        ev = re.search(r"\.(onEdit|onChange|onFormSubmit|onOpen|onEventUpdated)\(", chain)
        if re.search(r"\.timeBased\(", chain):
            t["event"] = "time"
            parts = []
            for y in re.finditer(r"\.(everyMinutes|everyHours|everyDays|everyWeeks|atHour|nearMinute|onWeekDay|onMonthDay|at|after|atDate|inTimezone)\(([^)]*)\)", chain_src):
                parts.append(y.group(1) + "(" + re.sub(r"^ScriptApp\.WeekDay\.", "", y.group(2)) + ")")
            t["detail"] = " ".join(parts)
            em = re.search(r"\.everyMinutes\((\d+)\)", chain_src)
            if em and int(em.group(1)) not in R["minutes"]:
                t["issues"].append({"level": "ng", "code": "minutes", "msg": f"everyMinutes は 1・5・10・15・30 のどれかしか使えない（{em.group(1)} は作る時にエラー）"})
            if re.search(r"\.(atHour|nearMinute)\(", chain) and not re.search(r"\.(everyDays|everyWeeks)\(", chain):
                t["issues"].append({"level": "ng", "code": "freq", "msg": "atHour・nearMinute を使う時は everyDays か everyWeeks で頻度を決める必要がある"})
        elif ev:
            t["event"] = ev.group(1)
            s2 = re.search(r"\.for(Spreadsheet|Form|Document|UserCalendar)\(", chain)
            t["detail"] = "for" + s2.group(1) if s2 else ""
        if not has_create:
            t["issues"].append({"level": "ng", "code": "nocreate", "msg": ".create() が無いので、このトリガーは作られない"})
        if handler and handler not in fs:
            t["issues"].append({"level": "ng", "code": "nohandler", "msg": f"動かす関数「{handler}」がこのコードに無い（名前の打ち間違い？）"})
        if handler and t["event"] and t["event"] != "time" and handler == t["event"] and handler in R["simple"]:
            t["issues"].append({"level": "check", "code": "twice", "msg": f"関数名が「{handler}」なので単純トリガーとしても動き、1回の操作で2回動く。関数名を変える"})
        out.append(t)
    return out


def check(src: str, manifest_text: str, R: dict) -> dict:
    m = mask(src)
    only_current = bool(re.search(r"@OnlyCurrentDoc\b", src)) and not re.search(r"@NotOnlyCurrentDoc\b", src)
    fs = functions(m)
    scopes = []
    for s in R["services"]:
        ls = lines_of(m, s["re"])
        if not ls:
            continue
        scope, advice, level, alt = s["scope"], "", s["level"], ""
        if s.get("current"):
            other = bool(re.search(s["other"], m, A))
            if not other:
                alt = full(s["current"])
            if only_current and not other:
                scope = s["current"]
            elif not only_current and not other:
                advice = "開いているファイルだけを使うなら、コードの先頭に /** @OnlyCurrentDoc */ と書くと「このファイルだけ」の権限に狭まる"
        if s["id"] == "drive" and not re.search(R["driveWrite"], m, A):
            advice = "読むだけに見える。appsscript.json の oauthScopes に drive.readonly を書くと「見るだけ」に狭められる"
        if s["id"] == "gmail":
            calls = [c.split(".")[1] for c in re.findall(r"\bGmailApp\.\w+", m, A)]
            if calls and all(c == "sendEmail" for c in calls):
                advice = "送るだけなら MailApp.sendEmail に変えると、Gmail全体ではなく「メールを送る」だけの権限で済む"
        if scope.endswith(".currentonly"):
            level = "narrow"
        scopes.append({"id": s["id"], "scope": full(scope), "what": "このファイルだけを見る・編集する" if scope.endswith(".currentonly") else s["what"],
                       "level": level, "lines": ls, "advice": advice, "alt": alt})
    issues = []
    if re.search(R["advanced"], m, A):
        issues.append({"level": "check", "code": "advanced", "msg": "高度なサービス（Drive. や Sheets. など）を使っている。その権限は上の表に出ず、@OnlyCurrentDoc でも狭まらない"})

    triggers = []
    svc = {s["id"]: s for s in R["services"]}
    for name in R["simple"]:
        if name not in fs:
            continue
        t = {"kind": "simple", "handler": name, "line": line_of(m, fs[name]["start"]), "event": name, "detail": "", "issues": []}
        if name not in ("doGet", "doPost"):
            used = []
            for f in reach(name, fs):
                b = fs[f]["body"]
                for i in R["notInSimple"]:
                    if i not in used and re.search(svc[i]["re"], b, A):
                        used.append(i)
                if "otherfile" not in used and re.search(r"\b(SpreadsheetApp|DocumentApp|SlidesApp|FormApp)\.(openById|openByUrl|open)\(", b, A):
                    used.append("otherfile")
            if used:
                names = "・".join("ほかのファイルを開く" if u == "otherfile" else svc[u]["name"] for u in used)
                t["issues"].append({"level": "ng", "code": "auth:" + ",".join(used),
                                    "msg": f"単純トリガーは許可が要る処理を使えず止まる（{names}）。関数名を変えて、インストール型トリガーにする"})
        triggers.append(t)
    inst = parse_triggers(src, m, fs, R)
    triggers += inst
    if inst and not re.search(r"\b(getProjectTriggers|getUserTriggers|deleteTrigger)\b", m, A):
        issues.append({"level": "check", "code": "dup", "msg": "トリガーを作るコードに、今あるトリガーを確かめる・消す処理が無い。2回実行すると同じトリガーが2つになり、2回ずつ動く"})

    manifest = None
    if manifest_text and manifest_text.strip():
        try:
            manifest = json.loads(manifest_text)
        except ValueError:
            issues.append({"level": "ng", "code": "json", "msg": "appsscript.json を読めなかった（JSON の形が崩れている）"})
    if isinstance(manifest, dict) and isinstance(manifest.get("oauthScopes"), list):
        have = manifest["oauthScopes"]
        broader = {"drive.readonly": ["drive"], "calendar.readonly": ["calendar"]}

        def covers(need, h):
            if h == need:
                return True
            n = need.replace(BASE, "")
            if n.endswith(".currentonly") and h == BASE + n.replace(".currentonly", ""):
                return True
            return any(h == BASE + b for b in broader.get(n, []))

        for s in scopes:
            need = s["scope"]
            if s["id"] == "drive" and BASE + "drive.readonly" in have and s["advice"]:
                need = BASE + "drive.readonly"
            if not any(covers(need, h) or (s["alt"] and h == s["alt"]) for h in have):
                issues.append({"level": "ng", "code": "missing:" + need.replace(BASE, ""), "msg": f"appsscript.json の oauthScopes に {need} が無い。実行すると権限のエラーで止まる"})
        for h in have:
            if not any(covers(s["scope"], h) or covers(h, s["scope"]) or h == s["alt"] or (s["id"] == "drive" and h == BASE + "drive.readonly") for s in scopes):
                issues.append({"level": "check", "code": "extra:" + h.replace(BASE, ""), "msg": f"oauthScopes の {h} は、このコードでは使っていないように見える（消すと許可画面が短くなる）"})
    return {"scopes": scopes, "triggers": triggers, "issues": issues, "onlyCurrent": only_current}


def brief(r: dict) -> dict:
    return {
        "scopes": [s["level"] + ":" + s["scope"].replace(BASE, "") + ("+" if s["advice"] else "") for s in r["scopes"]],
        "triggers": [":".join([t["kind"], t["handler"], t["event"]] + [i["code"] for i in t["issues"]]) for t in r["triggers"]],
        "issues": [i["code"] for i in r["issues"]],
    }


LV = {"restricted": "とても広い", "normal": "ふつう", "narrow": "このファイルだけ", "ng": "直す", "check": "要確認"}
EV = {"time": "時間", "onEdit": "編集した時", "onChange": "変更した時", "onFormSubmit": "フォーム送信時", "onOpen": "開いた時",
      "onEventUpdated": "予定が変わった時", "onSelectionChange": "選んだセルが変わった時", "onInstall": "アドオンを入れた時",
      "doGet": "Webアプリを開いた時", "doPost": "Webアプリに送られた時"}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="GASの権限（スコープ）・トリガー 一覧")
    ap.add_argument("code", help=".gs / .js のファイル")
    ap.add_argument("--manifest", help="appsscript.json（あれば oauthScopes と比べる）")
    ap.add_argument("--json", action="store_true", help="結果を JSON で出す")
    a = ap.parse_args(argv)
    src = Path(a.code).read_text(encoding="utf-8")
    man = Path(a.manifest).read_text(encoding="utf-8") if a.manifest else ""
    r = check(src, man, load_rules())
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return 0
    print("■ 許可画面で聞かれる権限")
    if not r["scopes"]:
        print("  なし（許可は聞かれない）")
    for s in r["scopes"]:
        print(f"  [{LV[s['level']]}] {s['what']}  {s['scope']}  （{','.join(map(str, s['lines']))}行目）")
        if s["advice"]:
            print(f"      → {s['advice']}")
    print("■ トリガー")
    if not r["triggers"]:
        print("  なし")
    for t in r["triggers"]:
        kind = "単純" if t["kind"] == "simple" else "インストール型"
        print(f"  {kind}: {t['handler'] or '（関数名が読めない）'} ／ {EV.get(t['event'], t['event'] or '不明')} {t['detail']} （{t['line']}行目）")
        for i in t["issues"]:
            print(f"      [{LV[i['level']]}] {i['msg']}")
    if r["issues"]:
        print("■ ほかに")
        for i in r["issues"]:
            print(f"  [{LV[i['level']]}] {i['msg']}")
    return 1 if any(i["level"] == "ng" for t in r["triggers"] for i in t["issues"]) or any(i["level"] == "ng" for i in r["issues"]) else 0


if __name__ == "__main__":
    sys.exit(main())
