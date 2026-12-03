#!/usr/bin/env python3
import argparse,csv,hashlib,shutil,sys
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2]);p.add_argument('--verify-only',action='store_true');a=p.parse_args();root=a.root;prov=root/'conformance/w3c/provenance/SOURCES.csv';rows=list(csv.DictReader(prov.open(encoding='utf-8')));source=root/'conformance/w3c/official/ecmascript';dest=root/'conformance/w3c/adapted/ecmascript';dest.mkdir(parents=True,exist_ok=True);ledger=[]
 for r in rows:
  src=source/(r['test_id']+'.scxml')
  if not src.is_file():raise SystemExit('missing imported assertion: '+str(src))
  data=src.read_bytes();sha=hashlib.sha256(data).hexdigest();out=dest/src.name
  if not a.verify_only:shutil.copyfile(src,out)
  elif not out.is_file() or out.read_bytes()!=data:raise SystemExit('adapted artifact differs: '+r['test_id'])
  ledger.append((r['test_id'],sha))
 (root/'conformance/w3c/provenance/SHA256SUMS').write_text(''.join('%s  official/ecmascript/%s.scxml\n'%(sha,t) for t,sha in ledger),encoding='ascii')
 return 0
if __name__=='__main__':sys.exit(main())
