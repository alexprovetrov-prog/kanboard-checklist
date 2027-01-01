import unittest
from datetime import date
from main import prepare

class DedupTests(unittest.TestCase):
    def test_skip_snapshot_and_new_duplicates(self):
        tasks = [{"id":"a","title":" Brief ","due":"2027-01-01"},
                 {"id":"b","title":"New","due":"2027-01-02"},
                 {"id":"c","title":"new","due":"2027-01-02"}]
        result = prepare(tasks, 1, date(2027,1,3), [{"title":"brief","due":"2027-01-01"}])
        self.assertEqual(result["skipped_ids"], ["a","c"])
        self.assertEqual(result["overdue_ids"], ["b"])
        self.assertEqual(len(result["requests"]), 1)
    def test_invalid_snapshot(self):
        with self.assertRaises(ValueError):
            prepare([], 1, date.today(), {})
    def test_different_date_kept(self):
        result = prepare([{"id":"a","title":"Brief","due":"2027-01-02"}], 1, date.today(),
                         [{"title":"Brief","due":"2027-01-01"}])
        self.assertEqual(len(result["requests"]), 1)

if __name__ == "__main__":
    unittest.main()
