import argparse


def shipping_fee(order_amount: int) -> int:
  """Return the shipping fee in won for an order amount in won."""
  if type(order_amount) is not int:
    raise TypeError("order_amount must be an integer")
  if order_amount < 0:
    raise ValueError("order_amount must be nonnegative")
  if order_amount >= 50_000:
    return 0
  return 3_000


def main() -> None:
  parser = argparse.ArgumentParser(description="Calculate the shipping fee in won.")
  parser.add_argument("order_amount", type=int, help="Order amount in won")
  args = parser.parse_args()

  try:
    fee = shipping_fee(args.order_amount)
  except ValueError as error:
    parser.error(str(error))
  print(fee)


if __name__ == "__main__":
  main()
