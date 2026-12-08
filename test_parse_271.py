import unittest

from parse_271 import parse, safe, status

with open("sample_response.271") as handle:
    SAMPLE = handle.read()


class ParseTests(unittest.TestCase):
    def test_sample_statuses(self):
        rows = parse(SAMPLE)
        self.assertEqual([r["status"] for r in rows],
                         ["ACTIVE", "INACTIVE", "REJECTED"])
        self.assertEqual(rows[0]["plan"], "SAMPLE PLAN A")
        self.assertEqual(rows[2]["reject_codes"], "75")

    def test_conflicting_or_pending_needs_review(self):
        self.assertEqual(status({"1", "6"}, []), "REVIEW")
        self.assertEqual(status({"5"}, []), "REVIEW")

    def test_other_service_types_do_not_decide_status(self):
        text = SAMPLE.replace("EB*6**30~", "EB*6**88~")
        self.assertEqual(parse(text)[1]["status"], "UNKNOWN")

    def test_payer_level_rejection(self):
        head = SAMPLE.split("ST*271")[0]
        text = head + ("ST*271*0001~HL*1**20*1~AAA*N**42*C~SE*4*0001~"
                       "GE*1*1~IEA*1*000000001~")
        self.assertEqual(parse(text)[0]["status"], "REJECTED")

    def test_formula_is_escaped(self):
        self.assertEqual(safe("=1+1"), "'=1+1")

    def test_bad_file(self):
        with self.assertRaises(ValueError):
            parse("hello")


if __name__ == "__main__":
    unittest.main()
