import unittest

from shipping import shipping_fee


class ShippingFeeTests(unittest.TestCase):
    def test_standard_fee(self):
        self.assertEqual(shipping_fee(0), 3_000)
        self.assertEqual(shipping_fee(49_999), 3_000)

    def test_negative_amount(self):
        with self.assertRaises(ValueError):
            shipping_fee(-1)

    def test_non_integer_amount(self):
        for amount in (49_999.5, "50000", True):
            with self.subTest(amount=amount):
                with self.assertRaises(TypeError):
                    shipping_fee(amount)
