# -*- coding: utf-8 -*-
"""メンテ朝作業（オープン以降） マニュアル定義（A4縦2枚・grid レイアウト）。

①②③は写真入り。⑥〜⑧は写真を後から差し込むので空き枠のまま。
写真が揃ったら該当手順の "placeholder": True を "image": "<ファイル名>" に
差し替えて再ビルドする。画像は docs/images/morning-after-open/ に置く。

ビルド: python3 tools/build_manual.py morning-after-open
"""

MANUAL = {
    "slug": "morning-after-open",
    "title": "メンテ朝作業（オープン以降）",
    "subtitle": "オープン後に行う点検・補充",
    "author": "株式会社ウェルアップ",
    "layout": "grid",
    "image_max_height_mm": 52,
    "meta": [
        ["作業名", "メンテ朝作業（オープン以降）"],
        ["実施タイミング", "①〜⑥：オープン後でも可（目安 午前中）／⑦⑧：引継ぎ可"],
        ["様式", "A4縦 2枚"],
        ["改訂日", "2026-12-11"],
    ],
    "purpose": "オープン後に、メーター・ボイラー・備品・水質を順に点検して整える。",
    "notice": [
        "<b>①〜⑥</b>：OPEN後でも可。<b>目安は午前中</b>。",
        "<b>⑦⑧</b>：午前でなくても可。<b>引継ぎでもよい</b>。",
    ],
    "steps": [
        {
            "title": "メーターチェック",
            "lines": [
                "1F外：<b>水道</b>メーターをチェックする。",
                "屋上：<b>ガス・電気</b>メーターをチェックする。",
            ],
            "full_width": True,
            "images": [
                {"image": "01-water-meter.jpg", "caption": "水道メーター（1F外）"},
                {"image": "02-gas-meter.jpg", "caption": "ガスメーター（屋上）"},
                {"image": "03-electric-meter.jpg", "caption": "電気メーター（屋上）"},
            ],
            "image_height_mm": 80,
        },
        {
            "title": "ボイラーエラーチェック",
            "lines": [
                "ボイラー<b>2台</b>（A・B）のエラーをチェックする。",
            ],
            "image": "04-boiler.jpg",
            "image_height_mm": 72,
        },
        {
            "title": "男子浴室　補充・交換",
            "lines": [
                "シャンプー等は<b>写真のライン以下</b>で補充・交換する。",
                "サウナ除菌水もチェックし、交換する。",
            ],
            "image": "05-bath-supplies.jpg",
            "image_height_mm": 72,
            "page_break_after": True,
        },
        {
            "title": "4Fプール　水温・塩素",
            "lines": [
                "<b>現地で</b>水温と塩素を確認する。",
                "写真は水温・塩素の<b>調整場所</b>（数値は撮影時）。",
            ],
            "images": [
                {"image": "04a-pool-temp-panel.jpg", "caption": "水温：制御盤の温調器"},
                {"image": "04b-chlorine-meter.jpg", "caption": "塩素：残留塩素濃度計"},
            ],
            "image_height_mm": 52,
        },
        {
            "title": "2F女子トイレチェック",
            "lines": ["2Fの女子トイレをチェックする。"],
            "image": "06-womens-restroom.jpg",
            "image_height_mm": 52,
        },
        {
            "title": "ストックルーム",
            "lines": [
                "前日の床マットを1Fへ降ろす。",
                "フロントのバスタオル、メンテ交換用の床マットを補充する。",
            ],
            "placeholder": True,
            "image_height_mm": 46,
        },
        {
            "title": "引継可　ゴミ回収",
            "lines": [
                "<b>男子更衣室・ラウンジ・2Fジム</b>のゴミをチェックする。",
                "<b>溜まっていたら回収</b>する。",
            ],
            "placeholder": True,
            "image_height_mm": 46,
        },
        {
            "title": "引継可　1F自販機ゴミ",
            "lines": ["1F自販機のゴミをチェックする。"],
            "placeholder": True,
            "image_height_mm": 46,
        },
        {
            "title": "事務所　洗濯物",
            "lines": ["事務所の洗濯物を確認し、たたむ。"],
        },
    ],
}
