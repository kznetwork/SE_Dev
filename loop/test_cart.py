import pytest

import cart


def test_empty_cart_total_is_zero_for_regular_customer():
  assert cart.final_total([], is_vip=False) == 0


def test_subtotal_sums_price_times_quantity_for_each_item():
  items = [
    {"price": 12_000, "qty": 3},
    {"price": 24_000, "qty": 1},
  ]

  assert cart.subtotal(items) == 60_000


@pytest.mark.parametrize(("price", "qty", "expected_total"), [
  (49_999, 1, 49_999),
  (25_000, 2, 45_000),
  (50_001, 1, 45_000),
])
def test_ten_percent_discount_starts_at_50_000_won(price, qty, expected_total):
  items = [{"price": price, "qty": qty}]

  assert cart.final_total(items) == expected_total


def test_vip_discount_applies_after_threshold_discount():
  items = [{"price": 60_000, "qty": 1}]

  assert cart.final_total(items, is_vip=True) == 51_300


@pytest.mark.parametrize("is_vip", [False, True], ids=["regular", "vip"])
@pytest.mark.parametrize(("items", "expected_subtotal"), [
  ([], 0),
  ([{"price": 0, "qty": 2}, {"price": 60_000, "qty": 0}], 0),
  ([{"price": 1, "qty": 1}], 1),
  ([{"price": 49_999, "qty": 1}], 49_999),
  ([{"price": 25_000, "qty": 2}], 50_000),
  ([{"price": 25_000, "qty": 2}, {"price": 1, "qty": 1}], 50_001),
])
def test_final_total_is_between_zero_and_subtotal(items, expected_subtotal, is_vip):
  total = cart.final_total(items, is_vip=is_vip)

  assert 0 <= total <= expected_subtotal


@pytest.mark.parametrize(("price", "qty"), [
  (-1_000, 1),
  (1_000, -1),
  (-1_000, -1),
])
def test_subtotal_rejects_items_with_negative_price_or_quantity(price, qty):
  items = [{"price": 5_000, "qty": 1}, {"price": price, "qty": qty}]

  with pytest.raises(ValueError):
    cart.subtotal(items)
