import hashlib, json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from master import master

@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'FFmpeg required')
class MasterTests(unittest.TestCase):
    def test_tone_export_and_original_preserved(self):
        with tempfile.TemporaryDirectory() as t:
            src=Path(t)/'test.wav'; dst=Path(t)/'result.wav'; subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','sine=frequency=440:duration=6','-metadata','comment=synthetic test tone','-c:a','pcm_s16le',str(src)],check=True)
            original=hashlib.sha256(src.read_bytes()).hexdigest(); rep=master(src,dst)
            self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(),original)
            self.assertEqual(rep['source_sha256'],original); self.assertEqual(rep['original_metadata']['comment'],'synthetic test tone')
            self.assertAlmostEqual(rep['measured_output']['lufs'],-14,delta=0.5); self.assertLessEqual(rep['measured_output']['true_peak_dbtp'],-0.9)
            self.assertEqual(json.loads(dst.with_suffix('.wav.provenance.json').read_text())['output_sha256'],hashlib.sha256(dst.read_bytes()).hexdigest())
            with self.assertRaises(FileExistsError): master(src,dst)
    def test_silence_refused(self):
        with tempfile.TemporaryDirectory() as t:
            src=Path(t)/'silence.wav'; dst=Path(t)/'out.wav'; subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-t','2',str(src)],check=True)
            with self.assertRaises(ValueError): master(src,dst)
            self.assertFalse(dst.exists())
if __name__=='__main__': unittest.main()

@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'FFmpeg required')
class StemTests(unittest.TestCase):
    def test_aligned_test_tones(self):
        from stem_mix import remix
        with tempfile.TemporaryDirectory() as t:
            paths=[Path(t)/x for x in ('source.wav','v.wav','a.wav')]
            for p in paths:
                subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','sine=frequency=440:duration=6','-c:a','pcm_s16le',str(p)],check=True)
            dst=Path(t)/'remix.wav'; report=remix(*paths,dst,shelf_db=-1.5)
            self.assertTrue(dst.is_file()); self.assertNotEqual(report['working_mix_sha256'],report['source_sha256'])
