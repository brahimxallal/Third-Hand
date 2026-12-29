import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


class ClockNoteTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("cscript"), "Windows Script Host is unavailable")
    def test_first_quickest_and_last(self):
        source = (Path(__file__).resolve().parents[1] / "camera.js").read_text(encoding="utf-8")
        start = source.index("function note(asked, pc) {")
        end = source.index("// The PC answers over a WebSocket", start)
        note = source[start:end]
        setup = "var samples=[]; var now=0; var performance={now:function(){return now;}};\n"
        trial = 'now=1010; note(1000,1); now=2004; note(2000,2); now=4008; note(4000,3);'
        trial += 'if(samples.length!==3 || samples[0][0]!==1005 || samples[1][0]!==2002 || samples[2][0]!==4004) throw new Error("same bucket");'
        trial += 'now=5008; note(5000,4); if(samples.length!==6 || samples[3][0]!==5004) throw new Error("new bucket");'
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory) / "note.js"
            script.write_text(setup + note + "\n" + trial, encoding="ascii")
            result = subprocess.run(["cscript", "//nologo", "//E:jscript", str(script)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)