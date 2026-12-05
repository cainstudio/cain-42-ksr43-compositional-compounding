#!/usr/bin/env python3
"""KSR-43 offline verifier. Imports no CAIN code."""
from __future__ import annotations
import hashlib, json, math, statistics
from pathlib import Path

ART = Path(__file__).resolve().parent


def sha(b): return hashlib.sha256(b).hexdigest()
def merkle(files):
    layer = [hashlib.sha256(b"\x00" + f"{k}:{v}".encode()).digest() for k, v in sorted(files.items())]
    while len(layer) > 1:
        layer = [hashlib.sha256(b"\x01" + layer[i] + (layer[i + 1] if i + 1 < len(layer) else b"")).digest()
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


def paired(a, c):
    d = [x - y for x, y in zip(a, c)]
    n = len(d); m = statistics.mean(d)
    sd = statistics.stdev(d) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n > 1 else float("inf")
    p = 0.5 * math.erfc((m / se) / math.sqrt(2)) if se else 1.0
    return {"n": n, "mean_diff": round(m, 6),
            "ci95": [round(m - 1.96 * se, 6), round(m + 1.96 * se, 6)],
            "mde80": round(2.8 * se, 6), "p_one_sided": round(p, 8)}


def status(st):
    if st["mde80"] > 0.05: return "UNDERPOWERED"
    if st["mean_diff"] >= 0.05 and st["p_one_sided"] < 0.05: return "CONFIRMED"
    if st["mean_diff"] <= -0.05 and st["p_one_sided"] < 0.05: return "NEGATIVE"
    return "INCONCLUSIVE"


def main():
    checks = []
    def ok(name, cond, detail=""):
        checks.append((name, bool(cond), detail))

    man = json.loads((ART / "KSR43_MANIFEST.json").read_text())
    bad = [n for n, h in man["files"].items()
           if not (ART / n).exists() or sha((ART / n).read_bytes()) != h]
    ok("manifest hashes", not bad, str(bad))
    ok("merkle root", merkle(man["files"]) == man["merkle_root"])

    d = json.loads((ART / "KSR43_RESPONSE_ROUTER_CHAIN.json").read_text())
    rep = json.loads((ART / "KSR43_MISSION_REPORT.json").read_text())
    gates = {g["gate"]: g["status"] for g in json.loads(
        (ART / "KSR43_GATES.json").read_text())["gates"]}

    for g in (1, 2, 3):
        rows = [r for r in d["rows"] if r["gen"] == g]
        a = [x for r in rows for x in r["chain_scores"]]
        c = [x for r in rows for x in r["parent_scores"]]
        st = paired(a, c)
        rep_st = d["descendant_vs_ancestor"][f"G{g}_vs_G{g-1}"]
        ok(f"G{g}_vs_G{g-1} n", st["n"] == 384, str(st["n"]))
        ok(f"G{g}_vs_G{g-1} mean", abs(st["mean_diff"] - rep_st["mean_diff"]) < 1e-6)
        ok(f"G{g}_vs_G{g-1} status", status(st) == rep_st["status"],
           f"{status(st)} vs {rep_st['status']}")

    ok("G4 PASS", gates["G4_RECURSIVE_IMPROVEMENT"] == "PASS")
    ok("G5b PASS", gates["G5B_COMPOUNDING"] == "PASS")
    ok("G7 blocked", gates["G7_INDEPENDENT_REPRODUCTION"] == "BLOCKED")
    ok("final chain > best fixed", rep["final_chain"] > rep["final_best_fixed"])
    ok("no Level E claim", "LEVEL E: NOT ESTABLISHED" in (ART / "KSR43_FINAL_REPORT.md").read_text())
    ok("external reproduction none", rep["external_reproduction"] == "NONE")

    # tamper test
    rows = json.loads(json.dumps(d["rows"]))
    for r in rows:
        if r["gen"] == 2:
            r["chain_scores"][0] += 1.0
            break
    a = [x for r in rows if r["gen"] == 2 for x in r["chain_scores"]]
    c = [x for r in rows if r["gen"] == 2 for x in r["parent_scores"]]
    ok("tamper changes G2 mean", paired(a, c)["mean_diff"] != d["descendant_vs_ancestor"]["G2_vs_G1"]["mean_diff"])

    passed = sum(1 for _, c, _ in checks if c)
    for name, c, detail in checks:
        print(("PASS " if c else "FAIL ") + name + ("  " + detail if detail and not c else ""))
    print(f"KSR-43 offline verification: {passed}/{len(checks)} checks passed")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
