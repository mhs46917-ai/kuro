# kuro — 設備業務マニュアル集

現場写真と手順テキストから、同じ体裁の業務マニュアル（Markdown + 印刷用PDF）を生成するリポジトリ。

## 構成

| パス | 役割 |
| --- | --- |
| `manuals/<slug>.py` | マニュアル1件分のデータ（タイトル・頻度・手順文・画像名）。**編集するのはここだけ** |
| `docs/images/<slug>/` | その マニュアルの写真（連番JPEG） |
| `docs/<タイトル>.md` / `.pdf` | 生成物。手で編集しない（次回ビルドで上書きされる） |
| `tools/build_manual.py` | 定義 → Markdown + PDF を生成 |
| `tools/prepare_images.py` | 写真を縮小・連番化して `docs/images/<slug>/` に配置 |
| `tools/new_manual.py` | 新規マニュアルの定義雛形を作る |
| `tools/manual_builder.py` | レイアウト本体（配色・組版はここに集約） |
| `tools/jp_font.py` | 日本語フォントのOS別自動検出 |
| `tools/annotate_image.py` | 写真に番号マーカーと引き出し線を焼き込む（全体図の説明用） |
| `tools/redraw_display.py` | 計器の7セグメント数値をマニュアル記載値に描き直す |
| `tools/make_board_template.py` | ホワイトボード用の記録枠を生成（`--width/--height/--rows`） |

## 新しいマニュアルを作るときの手順

1. `python3 tools/new_manual.py "<タイトル>" --slug <英数字slug> --steps <手順数>`
2. `python3 tools/prepare_images.py <slug> <写真フォルダ>`
   - 写真はスマホ原寸のままでよい。幅1400px・JPEG品質82に縮小され `01.jpg` から連番で並ぶ
   - 並び順はファイル名順。撮影順にしたいときは `--by-time`
3. `manuals/<slug>.py` の各手順に `title` と `lines`（説明文の配列、1要素＝1段落）を書く
4. `python3 tools/build_manual.py <slug>` で `docs/` に Markdown と PDF が出る
5. 生成物を確認してコミットする

## レイアウトの使い分け

定義ファイルの `layout` で決まる。

- **省略（既定）** — 手順が多い作業マニュアル。1手順＝左に説明文・右に写真。
  `steps` に手順を並べる（例：`manuals/pool_hair_catcher.py`）
  - `image` の代わりに `images`（`{"image":…, "caption":…}` の配列）を書くと、
    説明文が全幅になり写真が横並びになる。開・閉など2つの状態を見比べさせたいときに使う
  - 手順ごとに `image_height_mm` を書くと、その手順だけ写真の大きさを変えられる
    （既定はマニュアル全体の `image_max_height_mm`、さらに既定は62）
  - ページの詰まり具合は写真の高さで決まる。数mm変えると改ページ位置が動くので、
    生成後に必ずページ割りを確認する（例：`manuals/winter_heat_exchanger.py` は76mm/84mmで3ページ）
- **`"grid"`** — 短い手順をA4 1枚に収める。手順を2列のカード（見出し・説明文・写真）に並べる。
  `steps` は既定レイアウトと同じ書き方（例：`manuals/haircatcher_sampling.py`）
  - 列数は `grid_columns`（既定2）。写真の大きさは `image_max_height_mm`（手順ごとの上書きも可）
  - 1枚に収まるかは写真の高さで決まる。**見出しが2行に折り返すと行が高くなって1枚に入らない**ので、
    手順名は短くする。生成後に必ずページ数を確認する（例：採水手順は62mmで1枚、66mmで2枚）
  - 写真を後から差し込む手順は `"image"` の代わりに `"placeholder": True` と書くと、
    その大きさの空き枠が入る。写真が揃ったら `"image": "<ファイル名>"` に差し替えて再ビルドする
    （例：`manuals/morning_maintenance.py`）
  - `image` の代わりに `images`（`{"image":…, "caption":…}` の配列）を書くと、1枚のカードの中に
    写真が横並びで入る。3枚を並べるなら `"full_width": True` で行を専有させる
    （例：`manuals/morning_after_open.py` のメーターチェック）
  - `full_width` を付けた手順は単独の行になり、次の手順から新しい行が始まる
  - 手順に `"column": 1`（左）/ `2`（右）を書くと、列ごとに**独立して上から積む**。
    行の高さに引きずられないので、短いカードの直下に次のカードが来て余白ができない。
    そのページの手順にひとつでも `column` があれば列積みになるので、全手順に書くこと。
    番号が縦に読めるよう、左列に①②③、右列に④⑤…と振る（例：`manuals/morning_maintenance.py`）
  - 空き枠は既定で4:3の形。`"placeholder_full": True` を付けると幅いっぱいに指定の高さまで
    伸びる。写真を複数枚貼る手順で縦に広い枠を取りたいときに使う
  - **ビルドが `LayoutError` で失敗すると古いPDFが残る**。高さを探すときは、PDFを消してから
    ビルドし、終了コードを確認すること（古いPDFのページ数を読んで誤判定した）
  - `images` に `"stack": True` を足すと、写真を**縦に積む**（既定は横並び）。縦長の写真を縮めずに
    載せたいときに使う。写真ごとに `"height_mm"` で高さを指定できる（例：`manuals/morning_maintenance.py` の⑤）
  - 縦積みは1枚あたりが大きくなる分、同じ列の他の手順を押し出す。**ある手順の写真を大きくしたら、
    同じ列の写真を何mm縮めたかも比べる**こと（④を54→50mmに縮めて⑤の2枚を元の大きさに保った）
  - 余白が足りないとき、全体の `image_max_height_mm` を下げると**写真入りの手順まで縮む**。
    写真待ちの空き枠にだけ手順ごとの `image_height_mm` を書いて小さくし、写真入りの寸法は
    PDFの画像寸法を測って前の版と比べる（`pypdfium2` の `get_bounds()` で測れる）
  - 写真が多い手順は `images` に `"per_row": 3` を足すと、3枚ずつ折り返して並ぶ（最後の段が
    足りなくても幅は揃う）。1枚あたり約24×32mmになるので、位置が分かればよい写真向け。
    キャプションは写真から読めるラベルだけにする（例：`manuals/morning_maintenance.py` の③）
  - `image` も `placeholder` も無い手順は写真欄なしのカードになる
  - `"page_break_after": True` を手順に書くと、そこでページを分けられる
    （例：`manuals/morning_maintenance.py` は⑤の後で切って5手順ずつ）
  - 行にカードが1枚しか残らないときは、そのカードが**全幅に広がる**。余白を作らないため
  - `notice`（文字列の配列）を書くと、手順の前に紺枠の案内ボックスが入る。
    時間帯や担当の区分など、危険ではない前提を示すときに使う（`safety` の赤枠と使い分ける）
- **`"sheet"`** — 現場に貼る1枚もの。1ページ＝1面（表面・裏面）で、写真を大きく中央に置く。
  `steps` ではなく `pages` に面ごとの内容を書く（例：`manuals/lisena_startup.py`）

`sheet` の 1ページ分のキー：`side`（面の名前）、`title`、`highlight`（紺の強調枠）、
`lead`（リード文）、`steps`（`text` と任意の `image`）、`image`（面全体で1枚のとき）、
`image_height_mm`（写真の高さ。既定78）、`notes`（赤い注意枠）。手順番号は面ごとに1から振り直す。

## 文章を書くときの約束

- 1手順の説明は**3行以内**。4行を超えるとPDFで写真とのバランスが崩れる
- `sheet` レイアウトは貼り紙なので**1手順1行**。読む側は立ったまま見る
- 強調は `<b>…</b>` で囲む（PDFでは太字、Markdownでは `**…**` になる）
- 操作対象は盤面やバルブの**表示そのままの名称**で書く（例：「底引 運転」「常時開」）
- 「〜する」で止める常体。敬体は使わない
- 危険を伴う操作は手順本文ではなく `safety` に書く

## PDFの軽量化

PDFに埋め込む写真は、紙の上の大きさに対して**200dpi**まで自動で縮める（元の写真ファイルは変えない）。
写真を紙の大きさそのままで埋め込むと数MBになるため。位置・大きさ・ページ数は変わらない。
環境変数 `MANUAL_IMAGE_DPI` で変えられる（`0` なら縮めない）。
例：オープン前 4,043KB→505KB、オープン以降 2,751KB→446KB。

## 画像についての約束

- リポジトリに入れるのは縮小後のJPEGのみ。原寸写真（10MB超）はコミットしない
- 丸印などの書き込みは写真側に入れておく（PDF生成時には加工しない）
- 引きの写真は該当箇所にトリミングする。印刷すると丸印やラベルが読めなくなるため
- 全体図の「どこが何か」は `tools/annotate_image.py` で番号マーカーだけ焼き込み、
  その説明文は手順の `lines` に書く（画像に凡例を焼き込むと印刷時に小さくて読めない）
- 画像の過不足は `tools/build_manual.py` 実行時に警告が出る

## 既存マニュアルの修正

`manuals/<slug>.py` を直して `python3 tools/build_manual.py <slug>` を再実行する。
`docs/` 配下の `.md` / `.pdf` を直接編集しても次回ビルドで消える。

## 環境

```
pip install -r requirements.txt   # pillow, reportlab
```

日本語フォントはOSごとに自動検出する（Windows: メイリオ/游ゴシック、macOS: ヒラギノ、
Linux: IPAゴシック/Noto）。見つからない場合や別のフォントを使いたい場合は環境変数で指定する。

```
MANUAL_FONT=/path/to/font.ttf python3 tools/build_manual.py <slug>
```

なお Linux の IPAゴシックには太字がないため、`<b>` が太く見えないことがある。
Windows（メイリオ／游ゴシック）と macOS（ヒラギノ）では太字になる。
