"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("【登記】 |【雨傘】「圖書館。", "我在圖書館撿到一把雨傘", "action", "登記"),
    ("認領|未知|未知", "我要認領3號", "item_id", 3),
    ("查詢|耳機|教室", "有人撿到耳機嗎", "category", "耳機"),
    ("查詢|耳機|月球", "在月球撿到耳機", "location", "未知"),
])
def test_parse_reply_round1(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected

# ---------------- 第二輪：邊界與錯誤情況 ----------------
@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "", "action", "未知"),
    ("   ", "有人撿到雨傘嗎", "action", "未知"),
    ("登記", "我在餐廳撿到水壺", "action", "登記"),
    ("查詢|水壺|操場", "", "category", "水壺"),
    ("認領|未知|未知", "我要認領abc號", "item_id", None),
    ("查詢|雨傘或耳機|圖書館", "我在圖書館找東西", "category", "雨傘"),
])
def test_parse_reply_round2(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected

# ---------------- W12 第⼀輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我要認領３號", "我要認領3號"),
    ("認領１２號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected

# ---------------- W12 第⼆輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("0", "0"),
    ("2026年", "2026年"),
    ("abc", "abc"),
])
def test_w12_to_halfwidth_more(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected

# ------------- W14 第一輪 -------------
@pytest.mark.parametrize("text, expected", [
    ("我在圖書館撿到一把傘", "登記|雨傘|圖書館"),
    ("有人撿到學生卡嗎", "查詢|學生證|未知"),
    ("我在餐廳撿到一把雨傘", "登記|雨傘|餐廳"),
])
def test_w14_keyword_alias(text, expected):
    assert ai_parser.make_keyword_ask()(text) == expected