# -*- coding: utf-8 -*-
"""メンテ朝作業（男性オープン前） マニュアル定義（A4縦2枚・grid レイアウト）。

手順⑦は写真を後から差し込むため、空き枠だけ確保してある。
写真が用意できたら docs/images/morning-maintenance/ に置き、各手順の
"placeholder": True を "image": "<ファイル名>" に差し替えて再ビルドする。

ビルド: python3 tools/build_manual.py morning-maintenance
"""

MANUAL = {
    "slug": "morning-maintenance",
    "title": "メンテ朝作業（男性オープン前）",
    "subtitle": "オープン前の巡回・点検手順",
    "author": "株式会社ウェルアップ",
    "layout": "grid",
    "image_max_height_mm": 34,
    "meta": [
        ["作業名", "メンテ朝作業（男性オープン前）"],
        ["実施タイミング", "男性浴室オープン前"],
        ["様式", "A4縦 2枚"],
        ["改訂日", "2026-12-10"],
    ],
    "purpose": "男性浴室のオープン前に、館内の設備・備品を順に点検して整える。",
    "steps": [
        {
            "title": "1F外　駐輪場チェーン開",
            "lines": ["駐輪場のチェーンを開ける。"],
            "column": 1,
        },
        {
            "title": "事務所　サウナ・照明・空調",
            "lines": [
                "男女サウナを<b>ON</b>にする。",
                "照明・エアコンを確認する。",
            ],
            "images": [
                {"image": "02a-sauna-panel.jpg", "caption": "サウナ操作盤"},
                {"image": "02b-aircon-lighting.jpg", "caption": "空調・照明パネル"},
            ],
            "image_height_mm": 54,
            "column": 1,
        },
        {
            "title": "※冬季　暖房・換気",
            "lines": [
                "<b>冬季のみ実施。</b>4F事務所：プールエアコン<b>ON</b>",
                "5F機械室：換気扇2台<b>OFF</b>／4F機械室：水温チェック",
                "3-4Fプール通路：ヒーター<b>ON</b>",
            ],
            "images": [
                {"image": "03a-fan-control.jpg", "caption": "ファンコントロール"},
                {"image": "03b-machine-room-door.jpg", "caption": "プール機械室"},
                {"image": "03c-exhaust-fan-panel.jpg", "caption": "有圧扇制御盤"},
                {"image": "03d-corridor-heater.jpg", "caption": "ヒーターのスイッチ"},
                {"image": "03e-machine-room-panel.jpg", "caption": "機械室の操作パネル"},
            ],
            "per_row": 3,
            "image_height_mm": 33,
            "column": 1,
        },
        {
            "title": "3F機械　ヘアキャッチャー清掃",
            "lines": ["内風呂のヘアキャッチャーを清掃する。"],
            "image": "04-haircatcher.jpg",
            "image_height_mm": 50,
            "column": 2,
        },
        {
            "title": "2Fジム・AURAスタジオ",
            "lines": [
                "ジムエリアの照明を<b>ON</b>にする。",
                "AURAスタジオ：ヒーター<b>ON</b>確認、加湿器<b>ON</b>",
                "温度・湿度をチェックする。",
            ],
            "images": [
                {"image": "05a-gym-lighting-panel.jpg", "caption": "ジム照明スイッチ", "height_mm": 50},
                {"image": "05b-aura-breaker.jpg", "caption": "AURAスタジオ分電盤", "height_mm": 60},
            ],
            "stack": True,
            "page_break_after": True,
            "image_height_mm": 60,
            "column": 2,
        },
        {
            "title": "黒タオル設置・固形塩素投入",
            "lines": [
                "黒タオルを設置する（水素水サーバー2、男女洗面台各3）。",
                "男女水風呂に<b>固形塩素</b>を投入する。",
            ],
            "images": [
                {"image": "06a-hydrogen-server.jpg", "caption": "水素水サーバー"},
                {"image": "06b-washstand.jpg", "caption": "洗面台"},
            ],
            "keep_height": True,
            "image_height_mm": 77,
            "column": 1,
        },
        {
            "title": "男女浴室　お湯出し・補充",
            "lines": [
                "男女浴室の洗面台・シャワーのお湯を出す。",
                "ティッシュ等を補充する。",
            ],
            "images": [
                {"image": "07a-bath-washing-area.jpg", "caption": "浴室（洗い場・シャワー）", "height_mm": 46},
                {"image": "07b-washstand.jpg", "caption": "洗面台（ティッシュ等）", "height_mm": 50},
            ],
            "stack": True,
            "column": 1,
        },
        {
            "title": "男女内湯　塩素測定",
            "lines": ["男女内湯の<b>塩素を測定</b>し、ピッチを変更する。"],
            "image": "08-pitch.jpg",
            "image_height_mm": 80,
            "column": 2,
        },
        {
            "title": "女子浴室　補充",
            "lines": [
                "シャンプー等は<b>写真のライン以下</b>で補充・交換する。",
                "サウナ除菌水を補充する（<b>7割以下で交換</b>）。",
            ],
            "image": "09-bath-supplies.jpg",
            "image_height_mm": 80,
            "column": 2,
        },
        {
            "title": "女子更衣室　ゴミチェック",
            "lines": ["女子更衣室のゴミをチェックする。"],
            "column": 2,
        },
    ],
}
