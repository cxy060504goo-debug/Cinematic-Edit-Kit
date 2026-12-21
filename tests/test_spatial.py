import unittest, sys, json, tempfile
from pathlib import Path
repo=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(repo/"skills/cinematic-edit/scripts"))
from cut import plan

class Scenes(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)

    def job(self,name):
        data=json.loads((repo/"examples"/(name+".json")).read_text(encoding="utf8"))
        for filename in (data["shots"][0]["file"],data["music"]):
            (self.base/filename).touch()
        return data

    def compile(self,data):
        f=self.base/"job.json"
        f.write_text(json.dumps(data))
        return plan(f)

    def test_all_examples(self):
        for name in ("reactor","medusa","relief","ocean","atlas","solar"):
            with self.subTest(layout=name):
                data=self.compile(self.job(name))
                self.assertEqual(data["shots"][0]["last"],192)
                self.assertEqual(data["layout"],name)

    def test_invalid_format(self):
        data=self.job("relief")
        data["size"]=[540,960]
        with self.assertRaises(ValueError): self.compile(data)

    def test_still(self):
        data=self.job("reactor")
        data["shots"][0]["still"]=True
        with self.assertRaises(ValueError): self.compile(data)

    def test_multishot_rejected(self):
        data=self.job("medusa")
        data["shots"]*=2
        with self.assertRaises(ValueError): self.compile(data)

