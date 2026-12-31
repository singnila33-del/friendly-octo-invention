from pathlib import Path
from tempfile import TemporaryDirectory
import repair
with TemporaryDirectory() as folder:
 repair.path=Path(folder)/'test.jsonl'
 def test(code,*args): assert repair.main(*args)==code,args
 test(0,'check')
 test(0,'fail','S1','a')
 test(1,'check')
 test(0,'fail','S1','b')
 test(2,'pass','S1','a','b','c')
 test(0,'study','S1','a','b','c','d','e')
 test(1,'check')
 test(0,'pass','S1','a','b','c')
 test(0,'check')
 test(0,'fail','S1','again')
 test(2,'pass','S1','a','b','c')
 test(0,'regress','S2','new')
 test(1,'check')
