import unittest
from datetime import date
from main import prepare
class TestChecklist(unittest.TestCase):
    def test_due(self):
        r=prepare([{"id":"1","title":"Brief","due":"2027-01-01"},
                   {"id":"2","title":"Done","due":"2027-01-01","done":True}],3,date(2027,1,2))
        self.assertEqual(r["overdue_ids"],["1"])
        self.assertEqual(r["requests"][0]["method"],"createTask")
        self.assertEqual(r["requests"][0]["params"]["project_id"],3)
        self.assertEqual(len(r["requests"]),1)
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            prepare([{"id":"1","title":"A","due":"2027-01-01"}]*2,1,date.today())
    def test_bad_date(self):
        with self.assertRaises(ValueError):
            prepare([{"id":"1","title":"A","due":"bad"}],1,date.today())
if __name__=="__main__": unittest.main()
