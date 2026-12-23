import unittest,json
from pathlib import Path
from types import SimpleNamespace as N

class Tests(unittest.TestCase):
    def setUp(self):
        self.time=0
        self.docs=[json.loads(Path(x+".json").read_text()) for x in ("repositories","repos")]
        self.code=200
        ident=lambda f:f
        gl=N(vm=N(UserError=ValueError),message=N(sender_address="demo"),public=N(write=ident,view=ident),
             contract=N(Contract=object),eq_principle=N(strict_eq=lambda f:f()),nondet=N(web=N(get=self.fetch)))
        env=dict(gl=gl,TreeMap=dict)
        src=Path("HandoffProof.py").read_text()
        exec(src.replace("import genlayer as gl","").replace("from genlayer.storage import TreeMap",""),env)
        env["now"]=lambda:self.time
        self.c=env["HandoffProof"]()
        self.c.heads={}
        self.c.history={}
        self.base=self.c.register("a","1506676291","999")
    def fetch(self,url,headers):
        d=self.docs[0 if "/repositories/" in url else 1]
        self.assertIn(url.split("github.com/")[1],["repositories/1506676291","repos/"+self.docs[0]["full_name"]])
        return N(status=self.code,body=json.dumps(d).encode())
    def owner(self,n):
        for d in self.docs:
            d.update(owner=dict(id=n,login="user"+str(n)),full_name="user"+str(n)+"/new")
    def step(self):
        self.time+=300
        return self.c.review("demo-a")["status"]
    def test_real(self):self.assertEqual(self.step(),"UNCHANGED")
    def test_rename(self):
        self.owner(79586131)
        self.assertEqual(self.step(),"RENAMED")
    def test_transfer(self):
        self.owner(999)
        self.assertEqual(self.step(),"TARGET_SEEN")
        self.assertEqual(self.step(),"CONFIRMED")
        self.owner(111)
        self.assertEqual(self.step(),"OTHER_OWNER")
        self.assertEqual(self.c.get_case("demo-a","2")["status"],"CONFIRMED")
        self.assertEqual(self.c.get_case("demo-a","0"),self.base)
    def test_gap(self):
        self.owner(999)
        self.step()
        self.code=403
        self.assertEqual(self.step(),"INSUFFICIENT")
        self.code=200
        self.assertEqual(self.step(),"TARGET_SEEN")
    def test_replacement(self):
        self.docs[1]["id"]=99
        self.assertEqual(self.step(),"INSUFFICIENT")
    def test_disagreement(self):
        self.docs[1]["owner"]["id"]=999
        self.assertEqual(self.step(),"INSUFFICIENT")
    def test_same(self):
        with self.assertRaises(ValueError):self.c.register("b","1506676291","79586131")
    def test_early(self):
        self.time=299
        with self.assertRaises(ValueError):self.c.review("demo-a")
    def test_duplicate(self):
        with self.assertRaises(ValueError):self.c.register("a","1506676291","555")
