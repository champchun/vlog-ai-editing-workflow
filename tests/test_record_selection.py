import unittest
from engine.record_selection import parse

PLAN={'sources':[{'label':'V01','tier':'RECOMMEND'},{'label':'V02','tier':'SKIP'},{'label':'P01','tier':'OPTIONAL'}]}

class ParseTest(unittest.TestCase):
    def test_marks_override_and_defaults_follow_recommendation(self):
        marks,notes=parse('選片計畫 rev1\nV02: B-roll\nP01: 不要',PLAN)
        self.assertEqual(marks,{'V01':'A','V02':'B','P01':'X'})
        self.assertEqual(notes,{})

    def test_note_is_kept_and_unknown_source_rejected(self):
        self.assertEqual(parse('V01: 只要 3-12 秒',PLAN)[1],{'V01':'只要 3-12 秒'})
        with self.assertRaises(ValueError):
            parse('V09: A-roll',PLAN)

if __name__=='__main__':unittest.main()
