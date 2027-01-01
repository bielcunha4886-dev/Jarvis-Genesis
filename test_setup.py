import unittest,tempfile,pathlib,zipfile,hashlib,threading
from setup_engine import extract_safe,digest,download
class SetupTests(unittest.TestCase):
 def test_zip(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);z=p/'a.zip'
   with zipfile.ZipFile(z,'w') as f:f.writestr('../escape','x')
   with self.assertRaises(RuntimeError):extract_safe(z,p/'out')
 def test_digest(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'a';p.write_bytes(b'abc');self.assertEqual(digest(p),hashlib.sha256(b'abc').hexdigest())
 def test_cached_download(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);(p/'a').write_bytes(b'abc');self.assertEqual(download(dict(name='a',sha=hashlib.sha256(b'abc').hexdigest()),p,threading.Event(),lambda *a:None),p/'a')
