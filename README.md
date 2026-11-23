# kuro

Geminiなどで生成した画像を、LINE Creators Market のスタンプ規格
(メイン画像 240x240 / 一覧タブ画像 96x74 / スタンプ本体 370x320以内、
すべて透過PNG・1ファイル1MB以内) に変換し、そのままZIPにまとめるCLIツールです。

## セットアップ

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

背景除去の精度を上げたい場合は、オプションでrembg (ML背景除去) を追加できます
(初回実行時に学習済みモデルをダウンロードするためネットワーク接続が必要です)。

```bash
pip install rembg
```

rembgが入っていない場合は、四隅からのフラッドフィルによる単色背景除去に自動で
フォールバックします(白背景など単色バックの画像向け)。

## 使い方

1. Geminiで生成した画像(8〜40枚)を1つのフォルダに集める(例: `raw/`)。
2. 変換してZIPを作成する。

```bash
python -m line_sticker.cli process raw/ -o sticker_set.zip
```

主なオプション:

- `--main <path>`: メイン画像(main.png)の元にする画像を指定(省略時は先頭の画像)
- `--tab <path>`: 一覧タブ画像(tab.png)の元にする画像を指定(省略時は先頭の画像)
- `--no-bg-removal`: 背景除去をスキップ(すでに透過済みの画像を使う場合)
- `--tolerance <int>`: フォールバックの背景除去の色許容度(デフォルト30)
- `--keep-dir <dir>`: ZIPに加えて生成したPNGをディレクトリにも残す
- `--text "N:テキスト"`: N番目(入力の並び順、1始まり)のスタンプ上部に、白フチ付き
  文字を中央揃えで入れる。イラストは文字と重ならないよう自動的に縮小される。
  繰り返し指定可能。例: `--text "1:了解" --text "2:おかえり"`
- `--font <path>`: 文字に使うフォント(省略時はIPAGothicなど日本語対応フォントを自動検出)
- `--font-size <int>` / `--text-color <color>` / `--outline-color <color>` / `--outline-width <int>`:
  文字サイズ・色・フチ色・フチ太さを調整
- `--image-scale <float>`: 文字の下に収めたイラストをさらに拡大(例: `1.2` で1.2倍。
  はみ出した分は自動的に切り取られる)
- `--text-gap <int>`: 文字下端とイラスト上端の間隔(px)。詰めるほど画像を大きくできる

生成される `sticker_set.zip` の中身:

```
main.png   # 240x240
tab.png    # 96x74
01.png     # スタンプ本体(370x320以内)
02.png
...
```

このZIPはLINE Creators Studioへのアップロード前の下準備用です。実際の申請は
LINE Creators Market の画面から各画像をアップロードしてください。

## 補助スクリプト (tools/)

グリッド画像のマス分け、文字消し、白いキャラ用のセット作成、1枚だけの修正、LINE絵文字の作成用のスクリプトです。リポジトリのルートで実行します。使い方は各ファイルの先頭に書いてあります。

```bash
python tools/split_grid.py cells 3 3 sheet1.jpg sheet2.jpg --skip 5,17   # マス分け
python tools/erase_text.py cells/03.png cells/03.png                     # 文字だけ消す
python tools/build_white.py cells set.zip 0.168 cells/07.png cells/07.png  # 白背景・白いキャラ
python tools/emoji.py cells emoji.zip 8                                  # LINE絵文字
```
