"""Builds the summary table from the results folder. Usage: python3 summarize.py results"""
import glob, json, os, re, sys

d = sys.argv[1]
rows = []
for p in sorted(glob.glob(os.path.join(d, "peak_*.txt"))):
    tag = os.path.basename(p)[5:-4]                       # e.g. 1.5b_3072MB
    model, ram = tag.split("_")
    kv = dict(l.strip().split("=", 1) for l in open(p) if "=" in l)
    mem = open(os.path.join(d, f"meminfo_before_{tag}.txt")).read() if os.path.exists(os.path.join(d, f"meminfo_before_{tag}.txt")) else ""
    avail = re.search(r"MemAvailable:\s+(\d+)", mem)
    ok = False
    bj = os.path.join(d, f"bench_{tag}.json")
    try:
        ok = len(json.load(open(bj))) > 0
    except Exception:
        pass
    lmk = os.path.join(d, f"lmk_{tag}.txt")
    killed = os.path.exists(lmk) and re.search(r"kill", open(lmk).read(), re.I) is not None
    peak = int(kv.get("peak_kb", 0) or 0) / 1024 / 1024
    rows.append((float(model[:-1]), model, int(ram[:-2]), avail and int(avail.group(1)) / 1024 / 1024,
                 peak, kv.get("exit_code", "?"), ok, killed))

print("## Small phone memory test (emulator: MEMORY only, speed not valid)\n")
print("| Model | Phone RAM | Free before run | Peak model memory | Finished 4,096-token test? | Exit code | Low-memory kill seen |")
print("|---|---|---|---|---|---|---|")
for _, m, ram, av, pk, ec, ok, kl in sorted(rows):
    print(f"| qwen2.5:{m} | {ram / 1024:.0f} GB | {av:.2f} GB |" if av else f"| qwen2.5:{m} | {ram / 1024:.0f} GB | ? |", end="")
    print(f" {pk:.2f} GB | {'YES' if ok else 'NO'} | {ec} | {'yes' if kl else 'no'} |")
