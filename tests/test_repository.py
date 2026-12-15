"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------
def test_get_item_returns_expected_fields(sample_db):
    item = repository.get_item(sample_db, 2)
    assert item is not None
    assert item["category"] == "水壺"
    assert item["location"] == "餐廳"
    assert item["status"] == "待認領"
    assert item["claimer"] is None


def test_find_items_by_category(sample_db):
    items = repository.find_items(sample_db, category="雨傘")
    assert [it["id"] for it in items] == [1, 3]


def test_mark_claimed_updates_status(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    item = repository.get_item(sample_db, 1)
    assert item["status"] == "已認領"
    assert item["claimer"] == "王小明"


# ---------------- 第二輪：邊界與錯誤情況 ----------------
# 同一件物品不可重複認領，且認領不存在的編號應回傳 False
def test_mark_claimed_twice_or_nonexistent_fails(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    assert repository.mark_claimed(sample_db, 1, "李小華") is False
    assert repository.mark_claimed(sample_db, 99, "王小明") is False
    # 確認認領人仍是第一位認領者，沒有被覆蓋
    assert repository.get_item(sample_db, 1)["claimer"] == "王小明"


# 已被認領的物品，預設查詢時不應該再出現
def test_find_items_excludes_claimed_items(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    items = repository.find_items(sample_db, category="雨傘")
    assert [it["id"] for it in items] == [3]


# 同時指定類別與地點查詢，必須兩者都符合才回傳
def test_find_items_by_category_and_location(sample_db):
    items = repository.find_items(sample_db, category="雨傘", location="教室")
    assert [it["id"] for it in items] == [3]

    empty_items = repository.find_items(sample_db, category="雨傘", location="餐廳")
    assert empty_items == []


# 統計特定認領人的認領件數（有認領 vs 沒認領過）
def test_count_claimed_by(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    repository.mark_claimed(sample_db, 3, "王小明")
    assert repository.count_claimed_by(sample_db, "王小明") == 2
    assert repository.count_claimed_by(sample_db, "沒認領過的人") == 0
    
# 統計表應列出所有類別（包含沒有物品的類別），並正確計算總件數、待認領與已認領數量
def test_category_stats_includes_empty_categories_and_counts(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    stats = {row["類別"]: row for row in repository.category_stats(sample_db)}

    # 沒有物品的類別（如「鑰匙」）仍必須存在，且數量皆為 0（抓 LEFT JOIN 改成 JOIN 的錯誤）
    assert "鑰匙" in stats
    assert stats["鑰匙"] == {"類別": "鑰匙", "總件數": 0, "待認領": 0, "已認領": 0}

    # 有物品且部分已認領的類別（「雨傘」共 2 件：1 件已認領、1 件待認領）
    assert stats["雨傘"] == {"類別": "雨傘", "總件數": 2, "待認領": 1, "已認領": 1}

    # W12 第一輪
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["已認領"] == 1
    assert stats["雨傘"]["待認領"] == 1
    # W12 第二輪
@pytest.mark.parametrize("location, expected_ids", [
    ("圖書館", [1]),
    ("教室", [3]),
    ("操場", []),
])
def test_w12_find_items_by_location(sample_db, location, expected_ids):
    items = repository.find_items(sample_db, None, location)
    assert [it["id"] for it in items] == expected_ids

    # -------------- W14 第一輪 --------------
def test_w14_stats_has_raincoat(sample_db):
    names = [s["類別"] for s in repository.category_stats(sample_db)]
    assert "雨衣" in names