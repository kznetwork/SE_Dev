def subtotal(items):
  total = 0
  for item in items:
    price = item["price"]
    qty = item["qty"]
    if price < 0 or qty < 0:
      raise ValueError("가격과 수량은 0 이상이어야 합니다")
    total += price * qty
  return total


def final_total(items, is_vip=False):
  amount = subtotal(items)
  if amount >= 50_000:
    amount = amount * 90 // 100
  if is_vip:
    amount = amount * 95 // 100
  return amount
