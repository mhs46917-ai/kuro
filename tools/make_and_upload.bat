@echo off
chcp 65001 >nul
rem 使い方: リポジトリ(kuro)のフォルダで実行
rem   tools\make_and_upload.bat "C:\...\スタンプ画像" 0.7
rem 1) PC内で画像加工  2) stamps\line_stamp_70 に出力  3) GitHub にアップ(push)
setlocal
set SRC=%~1
set SCALE=%~2
if "%SRC%"=="" (echo 画像フォルダを指定してください & exit /b 1)
if "%SCALE%"=="" set SCALE=0.7
python tools\make_line_stamps.py --src "%SRC%" --out stamps --scale %SCALE% || exit /b 1
git add stamps
git commit -m "Update LINE stamps (scale %SCALE%)"
git push
echo.
echo アップ完了。スマホのClaudeで「プレビューを公開して」と送るとページで見られます。
endlocal
