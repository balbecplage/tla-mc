#!/usr/bin/env python3
"""A second pass of the tla-mc runs in the README's table (compiled at 1 and 8 workers, interpreted at 8), with the
checkers bench.py built, to show how far one run is from the next. Usage: WORK=DIR TLAMC=BIN repeat.py OUT.jsonl"""
import json, os, re, shutil, subprocess, sys, time

B, TLAMC = os.environ["WORK"], os.environ["TLAMC"]
EX, CM, LOGS = f"{B}/Examples/specifications", f"{B}/CommunityModules/modules", f"{B}/logs-repeat"
os.makedirs(LOGS, exist_ok=True)
SPECS = [("SlushProtocol", "Slush", "SlushSmall", 274678), ("ewd998", "EWD998PCal", "EWD998PCal", 321370),
         ("btree", "MCbtree", "MCbtree", 374727), ("CoffeeCan", "CoffeeCan", "CoffeeCan1000Beans", 501500),
         ("Bakery-Boulangerie", "MCBakery", "MCBakery", 655200), ("lamport_mutex", "MCLamportMutex", "MCLamportMutex", 724274),
         ("transaction_commit", "PaxosCommit", "PaxosCommit", 1321761)]
with open(sys.argv[1], "a") as f:
    for d, mod, cfg, want in SPECS:
        gt = f"{B}/gt/{cfg}/release"
        gbin = [f"{gt}/{x}" for x in os.listdir(gt) if x.startswith("tlcgen-") and not x.endswith(".d")][0]
        for checker, exe, w in (("tla-mc compiled", gbin, 1), ("tla-mc interp", TLAMC, 8), ("tla-mc compiled", gbin, 8)):
            md = f"{B}/md"
            shutil.rmtree(md, ignore_errors=True)
            cmd = [exe, "-lib", CM, "-workers", str(w), "-checkpoint", "0", "-metadir", md, "-config", f"{cfg}.cfg", f"{mod}.tla"]
            t0 = time.monotonic()
            p = subprocess.run(cmd, cwd=f"{EX}/{d}", stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            wall = round(time.monotonic() - t0, 2)
            out = p.stdout.decode(errors="replace")
            tag = f"{cfg}-{'tlamcgen' if exe == gbin else 'tlamc'}-w{w}"
            open(f"{LOGS}/{tag}.log", "w").write(" ".join(cmd).replace(B, "$WORK") + "\n\n" + out)
            m = re.findall(r"([\d,]+) distinct states found", out)
            r = {"checker": checker, "workers": w, "wall": wall, "distinct": int(m[-1].replace(",", "")) if m else None,
                 "verdict": "holds" if "No error has been found" in out and p.returncode == 0 else "error", "rc": p.returncode,
                 "log": f"{tag}.log", "load1": round(os.getloadavg()[0], 2), "spec": cfg, "want": want}
            f.write(json.dumps(r) + "\n")
            print(f"{cfg:20} {checker:16} w{w} {wall:>7}s {r['distinct']} {r['verdict']} load {r['load1']}", flush=True)
