#!/usr/bin/env python3
"""ESCXML Stage 80 W3C SCXML generated-test harness."""
import argparse, csv, json, os, subprocess, sys, time, xml.etree.ElementTree as ET
from pathlib import Path

VERDICTS={"pass","fail","skip","error"}

def load_registry(path):
    with path.open(newline="",encoding="utf-8") as f:
        rows=list(csv.DictReader(f))
    required={"test_id","executable","expected_exit","profile","responsibility"}
    if not rows or not required.issubset(rows[0]): raise ValueError("registry requires: "+",".join(sorted(required)))
    seen=set()
    for r in rows:
        if not r["test_id"] or r["test_id"] in seen: raise ValueError("empty or duplicate test_id: "+r["test_id"])
        seen.add(r["test_id"])
        int(r["expected_exit"])
    return rows

def run_one(row,root,timeout,dry):
    start=time.monotonic(); exe=(root/row["executable"]).resolve()
    base={"test_id":row["test_id"],"profile":row["profile"],"responsibility":row["responsibility"],"command":str(exe)}
    if dry: return dict(base,verdict="skip",duration_ms=0,exit_code=None,stdout="",stderr="",reason="dry-run")
    if not exe.is_file(): return dict(base,verdict="skip",duration_ms=0,exit_code=None,stdout="",stderr="",reason="generated executable not found")
    try:
        p=subprocess.run([str(exe)],cwd=str(root),capture_output=True,text=True,timeout=timeout,check=False)
        expected=int(row["expected_exit"]); verdict="pass" if p.returncode==expected else "fail"
        return dict(base,verdict=verdict,duration_ms=int((time.monotonic()-start)*1000),exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr,reason="" if verdict=="pass" else "expected exit %d"%expected)
    except subprocess.TimeoutExpired as e:
        return dict(base,verdict="error",duration_ms=int((time.monotonic()-start)*1000),exit_code=None,stdout=e.stdout or "",stderr=e.stderr or "",reason="timeout")
    except OSError as e:
        return dict(base,verdict="error",duration_ms=int((time.monotonic()-start)*1000),exit_code=None,stdout="",stderr="",reason=str(e))

def write_junit(path,results):
    suite=ET.Element("testsuite",name="ESCXML W3C SCXML",tests=str(len(results)),failures=str(sum(r["verdict"]=="fail" for r in results)),errors=str(sum(r["verdict"]=="error" for r in results)),skipped=str(sum(r["verdict"]=="skip" for r in results)),time="%.3f"%(sum(r["duration_ms"] for r in results)/1000.0))
    for r in results:
        case=ET.SubElement(suite,"testcase",name="W3C "+r["test_id"],classname="w3c."+r["profile"],time="%.3f"%(r["duration_ms"]/1000.0))
        if r["verdict"]=="fail": ET.SubElement(case,"failure",message=r["reason"]).text=r["stderr"]
        elif r["verdict"]=="error": ET.SubElement(case,"error",message=r["reason"]).text=r["stderr"]
        elif r["verdict"]=="skip": ET.SubElement(case,"skipped",message=r["reason"])
        ET.SubElement(case,"system-out").text=r["stdout"]; ET.SubElement(case,"system-err").text=r["stderr"]
    path.parent.mkdir(parents=True,exist_ok=True); ET.ElementTree(suite).write(path,encoding="utf-8",xml_declaration=True)

def main(argv=None):
    p=argparse.ArgumentParser(); p.add_argument("--registry",required=True,type=Path); p.add_argument("--root",type=Path); p.add_argument("--test"); p.add_argument("--profile"); p.add_argument("--timeout",type=float,default=10.0); p.add_argument("--json",type=Path); p.add_argument("--junit",type=Path); p.add_argument("--dry-run",action="store_true"); a=p.parse_args(argv)
    root=(a.root or a.registry.parent).resolve(); rows=load_registry(a.registry)
    if a.test: rows=[r for r in rows if r["test_id"]==a.test]
    if a.profile: rows=[r for r in rows if r["profile"]==a.profile]
    if not rows: print("No W3C tests selected",file=sys.stderr); return 2
    results=[run_one(r,root,a.timeout,a.dry_run) for r in rows]
    summary={v:sum(r["verdict"]==v for r in results) for v in sorted(VERDICTS)}; report={"schema":1,"summary":summary,"results":results}
    if a.json: a.json.parent.mkdir(parents=True,exist_ok=True); a.json.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    if a.junit: write_junit(a.junit,results)
    for r in results: print("%-5s W3C %s (%d ms)%s"%(r["verdict"].upper(),r["test_id"],r["duration_ms"],(" - "+r["reason"]) if r["reason"] else ""))
    print("Summary: pass={pass} fail={fail} skip={skip} error={error}".format(**summary))
    return 1 if summary["fail"] or summary["error"] else 0
if __name__=="__main__": sys.exit(main())
