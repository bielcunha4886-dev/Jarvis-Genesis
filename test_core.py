import unittest,tempfile,pathlib,threading
from core import Memory,profile
class Tests(unittest.TestCase):
 def test_memory(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d);m=Memory(p/'a.db');i=m.new();m.add(i,'user','Olá');self.assertEqual(Memory(p/'a.db').history(i)[0]['content'],'Olá');m.rename(i,'Teste');self.assertEqual(m.chats()[0][1],'Teste');m.save_fact('Preferência');self.assertEqual(len(m.facts()),1);m.backup(p/'b.db');self.assertEqual(Memory(p/'b.db').history(i),m.history(i));m.delete(i);self.assertEqual(m.history(i),[])
 def test_profiles(self):
  self.assertEqual(profile(dict(available=8,threads=4))['size'],'1.5B');self.assertEqual(profile(dict(available=20,threads=16))['size'],'7B');self.assertRaises(RuntimeError,profile,dict(available=2,threads=4))
if __name__=='__main__':unittest.main()
