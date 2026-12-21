import json, sys, tempfile, unittest
from pathlib import Path
base=Path(__file__).resolve().parents[1]/"skills/cinematic-edit"
sys.path.insert(0,str(base/"scripts"))
from cut import plan, mux

class Timeline(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.f=Path(tmp.name)/"plan.json"
        self.data=json.loads((base/"assets/demo.json").read_text())
    def compile(self):
        self.f.write_text(json.dumps(self.data))
        return plan(self.f)["shots"]
    def test_rounding(self):
        self.data.update(shots=[dict(style="object",duration=.17)]*100,transition=0)
        shots=self.compile()
        self.assertEqual(shots[-1]["last"],408)
        self.assertTrue(all(a["last"]+1==b["first"] for a,b in zip(shots,shots[1:])))
    def test_independent_motion(self):
        a=self.compile()
        self.data["motion"]=0
        self.assertEqual(self.compile(),a)
        self.assertEqual(a[1]["blend"],12)
    def test_missing_source(self):
        self.data["shots"][0].update(style="screen",file="missing.mov")
        with self.assertRaises(FileNotFoundError): self.compile()
    def test_relative_paths(self):
        self.f.with_name("测试.png").touch()
        self.data["shots"][0].update(style="screen",file="测试.png",still=True)
        self.assertTrue(Path(self.compile()[0]["file"]).is_absolute())
    def test_bad_transition(self):
        self.data["transition"]=4
        with self.assertRaises(ValueError): self.compile()
    def test_missing_frame(self):
        shots=self.compile()
        self.f.with_name("timeline.json").write_text(json.dumps(dict(shots=shots)))
        with self.assertRaises(RuntimeError): mux(self.f.parent)
    def test_font(self):
        self.data["shots"][0]["title"]="光"
        with self.assertRaises(ValueError): self.compile()
    def test_bad_size(self):
        self.data["size"]=[721,1280]
        with self.assertRaises(ValueError): self.compile()


