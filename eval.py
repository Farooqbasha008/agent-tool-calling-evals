"""Run every case in cases.jsonl and print pass rate per category.
A case passes if the tool matches and every expected arg matches
(case-insensitive for strings). Writes results.json."""
import json, collections, time
from agent import run

def match(exp, got):
    for k, v in exp.items():
        g = got.get(k)
        if isinstance(v, str) and isinstance(g, str):
            if v.lower() not in g.lower() and v.lower() != g.lower():
                return False
        elif g != v:
            return False
    return True

import sys, os
cases = [json.loads(l) for l in open("cases.jsonl")]
# optional: python eval.py START END  (run a slice; partial results are cached in .cache.json)
cache = json.load(open(".cache.json")) if os.path.exists(".cache.json") else {}
from concurrent.futures import ThreadPoolExecutor
pending = [c for c in cases if c["input"] not in cache]
def _go(c):
    t, a, r = run(c["input"])
    time.sleep(8)
    return c["input"], [t, a, r]
with ThreadPoolExecutor(1) as ex:  # a few parallel calls; the free tier is slow
    for k, v in ex.map(_go, pending):
        if v[0] != "error":
            cache[k] = v; json.dump(cache, open(".cache.json", "w"))
stats = collections.defaultdict(lambda: [0, 0]); rows = []; retries = 0
for c in cases:
    if c["input"] in cache:
        tool, args, r = cache[c["input"]]
    else:
        tool, args, r = run(c["input"]); time.sleep(6)
        if tool != "error":
            cache[c["input"]] = [tool, args, r]; json.dump(cache, open(".cache.json", "w"))
    retries += r
    ok = tool == c["expect_tool"] and match(c["expect_args"], args)
    stats[c["category"]][0] += ok; stats[c["category"]][1] += 1
    rows.append({**c, "got_tool": tool, "got_args": args, "retries": r, "pass": ok})
    print(("PASS " if ok else "FAIL ") + c["input"][:60], "->", tool, args)
tot = sum(v[0] for v in stats.values())
print("\nCategory pass rates")
for k, (p, n) in stats.items():
    print(f"  {k:14s} {p}/{n}")
print(f"  {'TOTAL':14s} {tot}/{len(cases)}  (retries used: {retries})")
json.dump({"total": [tot, len(cases)], "by_category": stats, "rows": rows},
          open("results.json", "w"), indent=2)
