# kuro

## 画像加工のルール
- 画像の加工(背景切り抜き・リサイズ・文字消し・ZIP化など)はクラウド環境(このセッションのコンテナ)では実行しない。PC内で行う。
- PCでの実行: リポジトリのフォルダで `tools\make_and_upload.bat "画像フォルダ" 0.7`
  - `tools/make_line_stamps.py` で加工し、`stamps/line_stamp_<サイズ>/` に出力して GitHub に push する。
  - 出力: ZIP、`zip_contents/`(PNG)、`ファイル一覧.txt`、`preview.html`(スマホ用プレビュー)。
- クラウドのセッションで行うのは、push された出力をそのまま使って、スマホで見られるプレビューページ(claude.ai のアーティファクト)を公開することだけ。画像の中身は変えない。
- LINEスタンプの現在のサイズ: 70%(`--scale 0.7`)。
