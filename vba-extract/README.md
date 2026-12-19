# Excelマクロ（VBA）取り出し｜開かず・実行せずにコードを全部出す

![](../docs/assets/og/vba-extract.png)

.xlsm を入れるだけで、マクロを開かず・実行せずに、VBAのコードを全モジュール分取り出します。
前任者のマクロを読みたい・GASに移したい方へ。**無料・登録なし・ファイルを入れるだけ**（どこにも送りません）。

- 手作業の時: VBE を開き、モジュールを1つずつ右クリックで「ファイルのエクスポート」
- 使った後: ファイルを入れると、全モジュールのコードがまとめて出る

✔ 信頼の設定を変えなくてよい  
✔ Excelの無いPC・Macでも動く  
✔ そのまま移行チェッカーへ送れる  
- ブラウザで使う: https://us-account.github.io/office-tools-jp/vba-extract/
- コマンドで使う（Python 3.8 以上・標準ライブラリだけ）:

```sh
python vba_extract.py Book1.xlsm              # 全モジュールを画面に出す
python vba_extract.py Book1.xlsm -o modules/  # .bas / .cls に分けて保存
python ../vba-to-gas-checker/vba2gas_check.py modules/   # 続けてGASへの移行チェック
```

対応: .xlsm / .xlam / .xlsb（中の vbaProject.bin）、.xls（OLE形式）、vbaProject.bin。
形式は Microsoft の [MS-CFB]（複合ファイル）と [MS-OVBA]（VBAの保存形式・圧縮）に従って、標準ライブラリだけで読んでいます。
テストでは、自作した見本ファイルから取り出した結果が oletools（olevba）と一致することを確かめています。
ファイル自体にパスワードがかかった物は読めません。フォームの画面（.frx）は取り出しません。

## 取り出したマクロをGASに移すなら

VBA→GASの書き換え、6分の壁、つまずき20例を1冊にまとめています:
[Excelマクロ（VBA）をGoogleスプレッドシート（GAS）に移す実務ガイド（Zenn・500円）](https://zenn.dev/us_tool/books/vba-to-gas-guide?utm_source=github&utm_medium=readme&utm_campaign=vbaextract)
／ 書き換えを頼みたい: [GAS・Excelマクロを修正します（ココナラ）](https://coconala.com/services/4463980)
