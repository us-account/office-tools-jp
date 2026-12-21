// 見本：申込シートに行が増えたら担当にメールし、毎朝まとめを送る
function onEdit(e) {
  const sh = e.range.getSheet();
  if (sh.getName() !== '申込') return;
  notify(sh.getLastRow());   // ← 単純トリガーからメールは送れない
}

function notify(row) {
  GmailApp.sendEmail('tantou@example.com', '新しい申込', row + '行目に申込があります');
}

function setup() {
  ScriptApp.newTrigger('dailyReport').timeBased().atHour(8).create();
  ScriptApp.newTrigger('dailyReprot').timeBased().everyMinutes(20).create();
}

function dailyReport() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const files = DriveApp.getFilesByName('まとめ');
  const res = UrlFetchApp.fetch('https://example.com/api');
  MailApp.sendEmail('boss@example.com', '毎朝のまとめ', ss.getName());
}
