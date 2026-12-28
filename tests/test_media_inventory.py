import unittest
from engine.media_inventory import timestamp_evidence

class TimeTests(unittest.TestCase):
    def test_utc_conversion_crosses_day(self):
        r=timestamp_evidence('2026-11-21T20:00:00Z','Asia/Taipei')
        self.assertEqual(r['display'],'2026-11-22T04:00:00+08:00')
    def test_naive_not_assumed_utc(self):
        self.assertEqual(timestamp_evidence('2026-11-22T11:00:00','Asia/Taipei')['status'],'TIMEZONE_UNKNOWN')
    def test_missing_not_folder_date(self):
        self.assertEqual(timestamp_evidence(None,'Asia/Taipei')['status'],'UNKNOWN')
    def test_bad_date(self):
        self.assertEqual(timestamp_evidence('bad','Asia/Taipei')['status'],'INVALID')

class InventoryTests(unittest.TestCase):
    def test_escape_symlink_is_reported_not_read(self):
        import tempfile,json
        from pathlib import Path
        from engine.media_inventory import scan
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)/'project';(root/'media').mkdir(parents=True)
            (root/'project.json').write_text(json.dumps({'source_directory':'media','timezone':'Asia/Taipei','project_id':'test'}))
            outside=Path(td)/'private.txt';outside.write_text('private')
            (root/'media'/'escape.mp4').symlink_to(outside)
            result=scan(root,root/'output')
            self.assertEqual(result['sources'],[])
            self.assertEqual(len(result['errors']),1)
    def test_existing_revision_not_overwritten(self):
        import tempfile
        from pathlib import Path
        from engine.media_inventory import scan
        with tempfile.TemporaryDirectory() as td:
            output=Path(td)/'old';output.mkdir();(output/'approved.json').write_text('unchanged')
            with self.assertRaises(FileExistsError):scan(td,output)
            self.assertEqual((output/'approved.json').read_text(),'unchanged')
