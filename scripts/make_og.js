// OGP・README冒頭の画像（1200x630）を作る。型は「1秒で分かる型 A」: 2行・1行8字以内・濃い地に白と黄・Excel風の表で前→後。
// 準備: npm pack @fontsource/dela-gothic-one @fontsource/m-plus-1p を /tmp/fonts に展開（dela/ mp/）。実行: NODE_PATH=$(npm root -g) node scripts/make_og.js docs/assets/og
// 新しい道具は配列 T に1行足す。作ったら幅320pxに縮めて、2行と答えのセルが読めるか確かめる。
const {chromium}=require('playwright');const fs=require('fs');
const OUT=process.argv[2];
const CSS=`<link rel="stylesheet" href="file:///tmp/fonts/dela/package/400.css"><link rel="stylesheet" href="file:///tmp/fonts/mp/package/800.css">`;
const H="'Dela Gothic One',sans-serif", B="'M PLUS 1p',sans-serif";
const Y='#ffd84d';
// Excel風の表: 緑の帯＋列名（A,B…）＋行番号。cells は [[値,スタイル]...]
function sheet(rows,{fs=38,w}={}){
  const cols=rows[0].length, L='ABCDEFG';
  const td=(c,st='')=>`<td style="border:2px solid #c9d1dc;padding:6px 16px;white-space:nowrap;${st}">${c}</td>`;
  const head=`<tr>${td('','background:#eef2f7;width:40px')}${[...Array(cols)].map((_,j)=>td(L[j],'background:#eef2f7;color:#6b7280;text-align:center;font-size:'+(fs*0.7)+'px')).join('')}</tr>`;
  const body=rows.map((r,i)=>`<tr>${td(i+1,'background:#eef2f7;color:#6b7280;text-align:center;font-size:'+(fs*0.7)+'px')}${r.map(c=>Array.isArray(c)?td(c[0],c[1]):td(c)).join('')}</tr>`).join('');
  return `<div style="border-radius:12px;overflow:hidden;box-shadow:0 16px 44px rgba(0,0,0,.5);background:#fff"><div style="height:30px;background:#1f7a4a"></div><table style="border-collapse:collapse;font-family:${B};font-weight:800;font-size:${fs}px;color:#1d2433">${head}${body}</table></div>`;
}
const ok='background:#ffe066;outline:4px solid #e0a800;outline-offset:-4px', err='color:#d92d20', warn='color:#b54708';
const T=[
 {id:'vba-to-gas-checker',bg:'#0f2f5c',l1:'このマクロ',l2:'GASに移せる？',vis:sheet([['書き方','判定'],['Declare',['✕ 移せない',err]],['Dictionary',['○ そのまま',ok]]],{fs:36})},
 {id:'invoice-number-checker',bg:'#5b1a1a',l1:'T番号の',l2:'打ち間違い？',vis:sheet([['登録番号','判定'],['T8700110005901',['OK',ok]],['T8700110005902',['要確認',err]]],{fs:36})},
 {id:'gas-6min-splitter',bg:'#232a36',l1:'GASが',l2:'6分で止まる？',vis:sheet([['行','処理'],['2100',['✕ ここで停止',err]],['2101',['○ 1分後に続き',ok]]],{fs:36})},
 {id:'name-dedupe',bg:'#14463a',l1:'同じ取引先が',l2:'2行ある？',vis:sheet([['取引先名','判定'],['株式会社 山田商事',['同じ',ok]],['(株)山田商事 御中',['同じ',ok]]],{fs:36})},
 {id:'wareki',bg:'#3d2266',l1:'和暦と西暦',l2:'バラバラ？',vis:sheet([['入力','西暦'],['R6.4.1',['2024/04/01',ok]],['平成31.4.30',['2019/04/30',ok]]],{fs:36})},
 {id:'form-notify',bg:'#0e4a5c',l1:'フォーム回答',l2:'すぐ気づく？',vis:sheet([['回答','通知'],['山田様 至急',['○ 即メール',ok]],['佐藤様',['○ 即メール',ok]]],{fs:36})},
 {id:'excel-func-checker',bg:'#1f3d1f',l1:'この関数',l2:'スプシで動く？',vis:sheet([['Excelの関数','判定'],['TEXTSPLIT',['✕ 無い→SPLIT',err]],['XLOOKUP',['○ そのまま',ok]]],{fs:34})},
 {id:'zengin-check',bg:'#4a1d3a',tag:'無料・入れるだけ',l1:'振込データ',l2:'弾かれる？',vis:sheet([['受取人名','判定'],['ｷｮｳｺ ｼｮｳｼﾞ',['✕ ｮ→ﾖ',err]],['ﾔﾏﾀﾞ ﾀﾛｳ',['○ OK',ok]]],{fs:36})},
 {id:'zengin-make',bg:'#0b3b4f',l1:'振込ファイル',l2:'手で作ってる？',vis:sheet([['一覧の名前','全銀'],['やまだ たろう',['ﾔﾏﾀﾞ ﾀﾛｳ',ok]],['キョウコ',['ｷﾖｳｺ',ok]]],{fs:36})},
 {id:'vba-extract',bg:'#2d2a6e',tag:'無料・入れるだけ',l1:'マクロの中身',l2:'開かず見る',vis:sheet([['モジュール','取り出し'],['Module1.bas',['○ 120行',ok]],['ThisWorkbook',['○ 15行',ok]]],{fs:36})},
 {id:'gas-scope-check',bg:'#1b3a6b',l1:'GASの許可画面',l2:'なぜ全メール？',vis:sheet([['コード','権限'],['GmailApp',['✕ 全メール',err]],['MailApp',['○ 送るだけ',ok]]],{fs:36})},
 {id:'vba-handover',bg:'#3b2f1e',tag:'無料・入れるだけ',l1:'前任者のマクロ',l2:'引き継げる？',vis:sheet([['プロシージャ','呼ばれ方'],['月次集計',['ボタン',ok]],['旧処理',['✕ 呼び出し元なし',err]]],{fs:34})},
 {id:'phone-postal',bg:'#123f3a',l1:'電話番号の形',l2:'バラバラ？',vis:sheet([['名簿の電話','そろえた後'],['０３（1234）5678',['03-1234-5678',ok]],['+81 90 1234 5678',['090-1234-5678',ok]]],{fs:30})},
 {id:'repo',bg:'#6b2f00',l1:'Excelの面倒',l2:'無料で片づく',vis:sheet([['手作業','このツール'],['名寄せ',['○ 一発',ok]],['和暦→西暦',['○ 一発',ok]]],{fs:36})},
];
const page=t=>`<html><head><meta charset="utf-8">${CSS}</head><body style="margin:0;width:1200px;height:630px;background:${t.bg};color:#fff;position:relative;overflow:hidden">
 <div style="position:absolute;left:56px;top:40px;font-family:${H};font-size:104px;line-height:1.22;white-space:nowrap">${t.l1}<br><span style="color:${Y}">${t.l2}</span></div>
 <div style="position:absolute;right:50px;bottom:44px;transform:rotate(1.5deg)">${t.vis}</div>
 <div style="position:absolute;left:60px;bottom:52px;font-family:${B};font-weight:800;font-size:42px;color:${Y}">${t.tag||'無料・貼るだけ'}</div>
</body></html>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:630}});
 for(const t of T){fs.writeFileSync('/tmp/ogp/page.html',page(t));await p.goto('file:///tmp/ogp/page.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`${OUT}/${t.id}.png`});}
 await b.close();})();
