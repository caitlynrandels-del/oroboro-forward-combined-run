#!/usr/bin/env python3
"""oro job: forward combined run (inverse S* + wall stuck candidates on the 3D ecosystem). Run with:
   launcher/oro python launcher/jobs/forward        (ORO_STAGES = comma list)
Stages: preflight, runs, analyze, charts, midi, docs, guard, zip, pred_preflight, pred_runs, pred_analyze, pred_docs, zip_final.
Speculative modeling only; no clinical claims."""
import os, sys, subprocess, time, json, glob, datetime, platform, zipfile
from zoneinfo import ZoneInfo
JOB = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(JOB, "..", "..", "..")); CODE = os.path.join(ROOT, "code")
LOGS = os.path.join(ROOT, "launcher", "logs"); os.makedirs(LOGS, exist_ok=True); TZ = ZoneInfo("America/Chicago")
def now(): return datetime.datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S %Z")
MAN = os.path.join(LOGS, "forward_manifest.json"); man = json.load(open(MAN)) if os.path.exists(MAN) else dict(stages=[])
def say(msg): print(f"[oro-job forward {now()}] {msg}", flush=True)
def run(stage, args):
    lf = os.path.join(LOGS, f"forward_{stage}.log"); t0 = time.time(); st = now(); say(f"stage {stage}: python3 {' '.join(args)}")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    with open(lf, "a") as f:
        f.write(f"\n===== {now()} python3 {' '.join(args)} (cwd {CODE})\n"); f.flush()
        p = subprocess.Popen(["python3", "-u", "-B"] + args, cwd=CODE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
        for line in p.stdout:
            f.write(line); f.flush()
            if any(t in line for t in ("DONE", "PREFLIGHT", "PASS", "FAIL", "seeds/type", "Error", "Traceback", "written", "unchanged")): print("    " + line.rstrip(), flush=True)
        rc = p.wait()
    rec = dict(stage=stage, cmd=args, rc=rc, start_ct=st, seconds=round(time.time() - t0), end_ct=now(), log=os.path.relpath(lf, ROOT)); man["stages"].append(rec)
    json.dump(man, open(MAN, "w"), indent=1)
    if rc != 0: say(f"stage {stage} FAILED rc={rc}; see {lf}"); sys.exit(rc)
    say(f"stage {stage} ok ({rec['seconds']} s)")
def guard():
    after = os.path.join(ROOT, "provenance", "protected_hash_after.json")
    run("guard_hash", ["hash_dirs.py", after])
    b = json.load(open(os.path.join(ROOT, "provenance", "protected_hash_before.json"))); a = json.load(open(after))
    same = {d: b[d] == a.get(d) for d in b}; ok = all(same.values())
    json.dump(dict(unchanged=ok, per_dir=same, checked_ct=now(), note="sha256 over every file (relative path + bytes), __pycache__ excluded"), open(os.path.join(ROOT, "provenance", "originals_unchanged_check.json"), "w"), indent=1)
    say(f"protected folders unchanged={ok}")
    if not ok: sys.exit(3)
def make_zip(out, slim, cap_mb=None):
    n = 0
    with zipfile.ZipFile(out + ".tmp", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(glob.glob(ROOT + "/**/*", recursive=True)):
            r = os.path.relpath(f, ROOT)
            if os.path.isdir(f) or "__pycache__" in r: continue
            if slim and (r.startswith("data/runs/") or r.endswith((".pkl", ".gz")) or r.startswith("sources/pubmed_search_raw")): continue
            z.write(f, "forward-combined-run/" + r); n += 1
    os.replace(out + ".tmp", out); mb = os.path.getsize(out) / 1e6; say(f"zip written {out} files={n} size={mb:.1f} MB")
    if cap_mb and mb >= cap_mb: say(f"zip >= {cap_mb} MB"); sys.exit(4)
if __name__ == "__main__":
    st = os.environ.get("ORO_STAGES", "preflight,runs").split(",")
    man.setdefault("invocations", []).append(dict(start_ct=now(), stages=st, argv=sys.argv, cwd=os.getcwd(), python=sys.version.split()[0], platform=platform.platform()))
    json.dump(man, open(MAN, "w"), indent=1)
    say(f"start; root={ROOT}; stages={st}")
    if "preflight" in st:
        run("preflight", ["preflight_forward.py"])
        if "PASS" not in open(os.path.join(ROOT, "data", "preflight_status.txt")).readline(): say("preflight did not pass; stopping"); sys.exit(2)
    if "runs" in st: run("runs", ["run_forward.py"])
    if "analyze" in st: run("analyze", ["analyze_forward.py"])
    if "midi" in st: run("midi", ["midi_forward.py"])
    if "charts" in st: run("charts", ["charts_forward.py"])
    if "docs" in st: run("docs", ["make_docs_forward.py"])
    if "guard" in st: guard()
    if "zip" in st:
        make_zip("/workspace/forward-combined-run-results.zip", slim=False)
        make_zip("/workspace/forward-combined-run-summary.zip", slim=True, cap_mb=20)
    if "pred_preflight" in st:
        run("pred_preflight", ["preflight_predator.py"])
        if "PASS" not in open(os.path.join(ROOT, "data", "preflight_predator_status.txt")).readline(): say("predator preflight did not pass; stopping"); sys.exit(2)
    if "pred_runs" in st: run("pred_runs", ["run_predator.py"])
    if "pred_analyze" in st: run("pred_analyze", ["analyze_predator.py"])
    if "pred_docs" in st: run("pred_docs", ["make_docs_forward.py"])
    if "zip_final" in st:
        make_zip("/workspace/forward-combined-run-results.zip", slim=False)
        make_zip("/workspace/forward-combined-run-summary.zip", slim=True, cap_mb=20)
    say("job finished")
