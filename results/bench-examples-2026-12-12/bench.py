#!/usr/bin/env python3
"""TLC against tla-mc on seven tlaplus/Examples models: the 2026-10-07 harness (../bench-examples-2026-10-07/bench.py)
without the other Rust checkers. Sequential runs, wall time per run, distinct-state count and verdict parsed from each
checker's output; raw logs kept.

Usage: WORK=DIR TLAMC=/path/to/tla-mc bench.py OUT.jsonl [spec-filter]
WORK holds Examples/ and CommunityModules/ (checkouts), tla2tools-1.8.0.jar, CommunityModules-deps.jar and TLAPS.tla;
the logs, generated crates and their target directories go there too."""
import json, os, re, shutil, subprocess, sys, time

B = os.environ["WORK"]
EX = f"{B}/Examples/specifications"
CM = f"{B}/CommunityModules/modules"
TLC_CP = f"{B}/tla2tools-1.8.0.jar"
# TLC with the latest CommunityModules, only for the specs that use them
TLC_CP_CM = f"{B}/tla2tools-1.8.0.jar:{B}/CommunityModules-deps.jar"
NEEDS_CM = {"EWD998PCal", "MCbtree"}
NEEDS_TLAPS = {"MCBakery"}  # TLC needs TLAPS.tla on its library path; tla-mc skips proofs
TLAMC = os.environ["TLAMC"]  # a release build of this repo
LOGS = f"{B}/logs"
TIMEOUT = 600
os.makedirs(LOGS, exist_ok=True)

SPECS = [  # dir, module, cfg, distinct states recorded in the Examples manifest
    ("SlushProtocol", "Slush", "SlushSmall", 274678),
    ("ewd998", "EWD998PCal", "EWD998PCal", 321370),
    ("btree", "MCbtree", "MCbtree", 374727),
    ("CoffeeCan", "CoffeeCan", "CoffeeCan1000Beans", 501500),
    ("Bakery-Boulangerie", "MCBakery", "MCBakery", 655200),
    ("lamport_mutex", "MCLamportMutex", "MCLamportMutex", 724274),
    ("transaction_commit", "PaxosCommit", "PaxosCommit", 1321761),
]


def run(tag, cmd, cwd, env=None):
    log = f"{LOGS}/{tag}.log"
    t0 = time.monotonic()
    try:
        p = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=TIMEOUT,
                           env={**os.environ, **(env or {})})
        out, rc = p.stdout.decode(errors="replace"), p.returncode
    except subprocess.TimeoutExpired as e:
        out, rc = (e.stdout or b"").decode(errors="replace") + "\n[TIMEOUT]", "timeout"
    wall = time.monotonic() - t0
    open(log, "w").write(" ".join(cmd).replace(B, "$WORK") + "\n\n" + out)
    m = re.findall(r"([\d,]+) distinct states found", out)
    distinct = int(m[-1].replace(",", "")) if m else None
    if re.search(r"No error has been found", out) and rc == 0:
        verdict = "holds"
    elif re.search(r"(?i)is violated|invariant .* violated", out):
        verdict = "violated"
    elif rc == "timeout":
        verdict = "timeout"
    else:
        verdict = "error"
    return {"wall": round(wall, 2), "distinct": distinct, "verdict": verdict, "rc": rc, "log": os.path.basename(log),
            "tail": out.strip().splitlines()[-1][:160] if out.strip() else "", "load1": round(os.getloadavg()[0], 2)}


def main():
    outp, filt = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "")
    for d, mod, cfg, want in SPECS:
        if filt and filt not in cfg:
            continue
        cwd = f"{EX}/{d}"
        rows = []
        md = f"{B}/md"
        # tla-mc generated checker: compile once (timed), run below
        gen, gt = f"{B}/gen/{cfg}", f"{B}/gt/{cfg}"
        shutil.rmtree(gen, ignore_errors=True)
        shutil.rmtree(gt, ignore_errors=True)
        t0 = time.monotonic()
        g = subprocess.run([TLAMC, "-lib", CM, "-codegen", gen, "-config", f"{cfg}.cfg", f"{mod}.tla"], cwd=cwd,
                           capture_output=True)
        b = subprocess.run(["cargo", "build", "--release", "-q"], cwd=gen, capture_output=True,
                           env={**os.environ, "CARGO_TARGET_DIR": gt}) if g.returncode == 0 else None
        compile_s = round(time.monotonic() - t0, 1)
        gbin = None
        if b is not None and b.returncode == 0:
            gbin = [f"{gt}/release/{x}" for x in os.listdir(f"{gt}/release") if x.startswith("tlcgen-") and not x.endswith(".d")][0]
        rows.append({"checker": "tla-mc compile", "workers": 0, "wall": compile_s,
                     "verdict": "ok" if gbin else "error", "distinct": None,
                     "tail": "" if gbin else (g.stderr.decode()[-300:] + (b.stderr.decode()[-300:] if b else ""))})
        for w in (1, 8):
            shutil.rmtree(md, ignore_errors=True)
            java = ["java", "-XX:+UseParallelGC"] + ([f"-DTLA-Library={B}"] if cfg in NEEDS_TLAPS else [])
            rows.append({"checker": "TLC", "workers": w, **run(f"{cfg}-tlc-w{w}",
                java + ["-cp", TLC_CP_CM if cfg in NEEDS_CM else TLC_CP, "tlc2.TLC", "-workers", str(w), "-metadir", md,
                        "-config", f"{cfg}.cfg", f"{mod}.tla"], cwd)})
            shutil.rmtree(md, ignore_errors=True)
            rows.append({"checker": "tla-mc interp", "workers": w, **run(f"{cfg}-tlamc-w{w}",
                [TLAMC, "-lib", CM, "-workers", str(w), "-checkpoint", "0", "-metadir", md, "-config", f"{cfg}.cfg", f"{mod}.tla"], cwd)})
            shutil.rmtree(md, ignore_errors=True)
            if gbin:
                rows.append({"checker": "tla-mc compiled", "workers": w, **run(f"{cfg}-tlamcgen-w{w}",
                    [gbin, "-lib", CM, "-workers", str(w), "-checkpoint", "0", "-metadir", md, "-config", f"{cfg}.cfg", f"{mod}.tla"], cwd)})
                shutil.rmtree(md, ignore_errors=True)
        with open(outp, "a") as f:
            for r in rows:
                r.update({"spec": cfg, "want": want})
                f.write(json.dumps(r) + "\n")
                print(f"{cfg:20} {r['checker']:16} w{r['workers']} {r['wall']:>8}s {str(r.get('distinct')):>10} "
                      f"(want {want}) {r['verdict']:9} load {r.get('load1', '')} {r.get('tail','')[:60]}", flush=True)


main()
