import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from report import build_report  # noqa: E402

C = [{"id": 1, "name": "a", "region": "N"}, {"id": 2, "name": "b", "region": "S"}]


class ReportTest(unittest.TestCase):
    def test_totals(self):
        o = [{"id": 1, "customer_id": 1, "amount": 10, "status": "paid"},
             {"id": 2, "customer_id": 2, "amount": 30, "status": "paid"}]
        self.assertEqual(build_report(o, C), [("b", "S", 30, 1), ("a", "N", 10, 1)])

    def test_unknown_customer(self):
        with self.assertRaises(KeyError):
            build_report([{"id": 1, "customer_id": 9, "amount": 1, "status": "paid"}], C)


if __name__ == "__main__":
    unittest.main()
