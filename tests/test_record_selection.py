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

SEG={'sources':[{'label':'V01','tier':'RECOMMEND'},{'label':'P01','tier':'SKIP'}],
     'candidates':[{'label':'V01','candidate_id':'V01-1','start':0,'end':5},{'label':'V01','candidate_id':'V01-2','start':8,'end':12}]}

class SegmentTest(unittest.TestCase):
    def test_each_segment_is_marked_separately(self):
        self.assertEqual(parse('V01-2: 不要\nP01: A-roll',SEG)[0],{'V01-1':'A','V01-2':'X','P01':'A'})

    def test_whole_video_line_covers_segments_and_segment_line_wins(self):
        self.assertEqual(parse('V01-2: A-roll\nV01: B-roll',SEG)[0],{'V01-1':'B','V01-2':'A','P01':'X'})
        with self.assertRaises(ValueError):
            parse('V01-3: A-roll',SEG)

if __name__=='__main__':unittest.main()
