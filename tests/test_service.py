"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest

import service


# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize(
    "category, location, expected_ok",
    [
        ("雨傘", "圖書館", True),
        ("飛機", "圖書館", False),
        ("雨傘", None, False),
        ("雨傘", "月球", False),
    ],
)
def test_report_found_cases(db, category, location, expected_ok):
    result = service.report_found(db, category, location)
    assert result["ok"] is expected_ok


def test_claim_none_id_fails(sample_db):
    result = service.claim(sample_db, None, "王小明")
    assert result["ok"] is False


def test_search_umbrella_returns_two(sample_db):
    result = service.search(sample_db, "雨傘", None)
    assert result["ok"] is True
    assert len(result["data"]["items"]) == 2

# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 第二輪：同一人認領第 3 件應失敗（抓 P-S1）
def test_claim_limit_at_most_two_per_person(db):
    id1 = service.report_found(db, "雨傘", "圖書館")["data"]["id"]
    id2 = service.report_found(db, "水壺", "餐廳")["data"]["id"]
    id3 = service.report_found(db, "耳機", "教室")["data"]["id"]

    assert service.claim(db, id1, "王小明")["ok"] is True
    assert service.claim(db, id2, "王小明")["ok"] is True
    assert service.claim(db, id3, "王小明")["ok"] is False


# 第二輪：描述超過 50 字應失敗（抓 P-S2）
def test_report_description_over_50_chars_fails(db):
    desc_51 = "藍" * 51
    result = service.report_found(db, "雨傘", "圖書館", desc_51)
    assert result["ok"] is False



# ---------------- W12 第⼀輪 ----------------
def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3


# ---------------- W12 第⼆輪 ----------------
@pytest.mark.parametrize("claim_ids, expected", [
    ([], 3),
    ([1], 2),
    ([1, 2], 1),
])
def test_w12_count_waiting_after_claims(sample_db, claim_ids, expected):
    for item_id in claim_ids:
        service.claim(sample_db, item_id, "⼩明")
    assert service.count_waiting(sample_db) == expected


# ---------------- W14 第一輪 ----------------
def test_w14_report_message_has_office_hours(db):
    result = service.report_found(db, "雨傘", "圖書館")
    assert result["ok"] is True
    assert "9:00" in result["message"]