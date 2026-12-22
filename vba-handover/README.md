# VBA引き継ぎ書メーカー（試作）

![](../docs/assets/og/vba-handover.png)

- ブラウザで使う: https://us-account.github.io/office-tools-jp/vba-handover/
- ファイル1枚で手元でも使えます: [docs/vba-handover/index.html](../docs/vba-handover/index.html) を保存してダブルクリック

Excel のマクロ付きファイルから VBA を読み出し、引き継ぎ用の一覧（Markdown / CSV）を作る 1 ファイルの HTML です。
**ファイルはブラウザの外に出ません。** 読み出しも解析もすべてページ内の JavaScript で行います。

## 使い方

1. `index.html` をダブルクリックして、Chrome / Edge / Firefox / Safari（新しめの版）で開く。インターネット接続は要りません。
2. 「ここにファイルをドロップ、またはクリックして選ぶ」に .xlsm / .xlsb / .xls（.xlam / .xltm / vbaProject.bin も可）を入れる。
3. 画面に次の表が出る。
   1. モジュール一覧（標準・クラス・シート/ブック・ユーザーフォーム、行数、Option Explicit の有無、シートの表示名）
   2. プロシージャ一覧（Sub / Function / Property Get・Let・Set、Public / Private、引数、戻り値、開始行、行数、直前のコメント）
   3. 呼び出し関係（簡易判定）と、呼び出し元が見つからないもの
   4. 外部参照のヒント（Workbooks.Open、パス、ファイル名、シート名、CreateObject、Shell、Windows API、URL、DB接続、Environ、SendKeys など）
   5. コードに出てくるシート名と、そのシートがブックにあるか
   6. 参照設定（ライブラリとそのパス）
   7. ボタン・図形・リボンに登録されたマクロ
   8. ソース（行番号つき）
4. 「引き継ぎ書を保存（Markdown）」で `<元のファイル名>_引き継ぎ書.md` を保存。冒頭に、引き継ぐ人が書き込む記入欄（用途、実行タイミング、入力・出力先など）が付きます。「ソース全文を付録に入れる」にチェックすると全ソースも入ります。
5. CSV ボタンで表ごとに CSV（UTF-8 BOM 付き。Excel でそのまま開ける）を保存。
6. 文字化けするときは「文字コード」を切り替える（通常は自動で合う）。

## 通信しないことについて

- ページに Content-Security-Policy（`default-src 'none'; connect-src 'none'` など）を入れているので、ブラウザが外部への読み込み・送信を止めます。
- 外部ライブラリ・CDN・Web フォントは使っていません。
- ZIP の展開はブラウザ標準の `DecompressionStream('deflate-raw')`、CFB（複合ファイル）の読み取り、MS-OVBA の圧縮展開、dir / PROJECT ストリームの読み取り、VBA の簡易解析はすべて自前実装です。
- マクロは実行しません（ソースを文字として読むだけ）。

## 判定のしかた（目安）

- **モジュールの種類**: PROJECT ストリームの `Module=` / `Class=` / `Document=` / `BaseClass=` を優先し、無ければ dir ストリームの種類と `VB_Base` 属性で判断します。
- **行番号・行数**: VBA エディタと同じく `Attribute ...` 行を除いて数えます。
- **公開範囲**: Public / Private を書いていないものは「Public (省略)」と表示します。
- **印**
  - 「マクロ一覧に出る」: 標準モジュールの引数なし Public Sub（`Option Private Module` のモジュールは除く）
  - 「ボタン等」: 図形の `macro`、フォームコントロールの `FmlaMacro`、リボン(customUI)の `onAction` に登録されている
  - 「イベント」: シート・ブック・フォーム・クラスの `名前_名前` 形式の Sub と `Auto_Open` / `Auto_Close`（推定）
  - 「呼び出し元なし」: 本文からも文字列からも呼ばれていない
- **呼び出し関係**: コメントと文字列を外した本文に、他のプロシージャ名が識別子として出てくるかを見ます。`obj.名前` の形は、`obj` がそのモジュール名か、`Dim obj As クラス名` と宣言されたときだけ数えます。`Application.Run "Module2.名前"` のように文字列で書かれた名前も「文字列で指定」として拾います。
- **パスワード**: `Password` / `Protect` などを含む行の文字列は「****」に置き換えて表示・保存します（ソース表示とソース付録はそのまま）。

## できないこと・注意

- **呼び出し関係は簡易判定**です。同名の変数やローカル変数、別オブジェクトの同名メソッドを誤って拾うことがあり、変数経由・`CallByName`・`With` ブロック内の `.名前`・クラスのイベント経由の呼び出しは見落とします。
- **セルの数式から使われるユーザー定義関数**や、他ブックから呼ばれるマクロは「呼び出し元なし」になります。
- ソースが消されて p-code だけ残っているファイル（いわゆる VBA ストンピング）は、ソースを読めません（モジュール一覧の備考にエラーを出します）。p-code の解読はしません。
- **読み取りパスワード付き（暗号化）のブック**は読めません。Excel でパスワードを外したコピーを作ってから使ってください。VBA プロジェクトの表示パスワード（VBE のロック）は、ソースの読み出しには影響しないことが多いです。
- ZIP64（4GB 超など）、暗号化 ZIP、deflate 以外の圧縮方式の ZIP は読めません。
- シート名の照合: .xlsm は `xl/workbook.xml`、.xlsb は `xl/workbook.bin`、.xls は Workbook ストリームの BoundSheet レコードから取ります。シートの表示名と `Sheet1` などのコード名の対応は **.xlsm のみ**です。
- ボタンの検出は .xlsm/.xlsb の `xl/drawings`・`xl/ctrlProps`・`customUI` 内の XML/VML だけです。.xls のボタン、ActiveX コントロールのイベント対応、ユーザーフォーム上のコントロール一覧は出しません。
- 外部参照のヒントは正規表現による拾い出しです。文字列を変数で組み立てたパスなどは拾えません。
- 1 度に 1 ファイルです。Word / PowerPoint / Access のマクロは対象外です（.doc 等も VBA 部分は読める可能性がありますが未確認）。
- 文字コードは dir ストリームのコードページ（日本語版 Excel なら 932 = Shift_JIS）に従います。

## 確認した範囲（2026-12-12）

- Chromium（Playwright、ヘッドレス）で、自作のテスト用 .xlsm / .xlsb / .xls / vbaProject.bin と、XlsxWriter のリポジトリにある Excel 作成の `vbaProject.bin` を使った .xlsm を読み込み、表・Markdown・CSV が出ること、外部への通信が 0 件であることを確認しました。
- 自作のテスト用ファイルは、別実装の oletools（olevba 0.60.2）でも同じモジュールとソースが読めることを確認しました。
- **実際の業務ファイル、Excel で保存した .xlsb / .xls、64 ビット版 Office のファイル、Edge / Firefox / Safari での動作は未確認です。**

## ライセンス

MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

外部ライブラリは埋め込んでいないため、ほかのライセンス表記はありません。仕様は Microsoft の公開仕様 [MS-CFB] と [MS-OVBA] を参考にしました。
