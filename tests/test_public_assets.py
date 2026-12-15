import csv, hashlib, unittest, wave
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

class PublicAssetsTest(unittest.TestCase):
    def test_original_audio_catalog(self):
        base = ROOT / 'audio/original-sfx'
        with (base / 'CATALOG.csv').open(newline='') as stream:
            catalog = list(csv.DictReader(stream))
        self.assertEqual(len(catalog), 63)
        self.assertEqual(len({r['sha256'] for r in catalog}), 63)
        self.assertEqual({p.relative_to(base).as_posix() for p in base.rglob('*.wav')},
                         {r['relative_path'] for r in catalog})
        for row in catalog:
            path = base / row['relative_path']
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), row['sha256'])
            with wave.open(str(path)) as sample:
                self.assertEqual((sample.getnchannels(), sample.getsampwidth(), sample.getframerate()), (1, 2, 48000))
                self.assertEqual(len(sample.readframes(sample.getnframes())), sample.getnframes()*2)
                self.assertAlmostEqual(sample.getnframes()/48000, float(row['duration_seconds']), delta=0.000500001)

    def test_portable_template_files(self):
        settings = sorted(ROOT.glob('templates/Edit/**/*.setting'))
        self.assertEqual(len(settings), 9)
        settings += list(ROOT.glob('captions/resolve/Edit/**/*.setting'))
        self.assertEqual(len(settings), 10)
        for path in settings:
            s = path.read_text()
            for tok in ('/Volumes/', '/Users/', 'file://', 'Loader {', '/tmp/'):
                self.assertNotIn(tok, s, str(path))
