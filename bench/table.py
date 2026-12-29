import json, math, sys
import numpy as np
from score import D, R, boot

METRICS = ("mute", "mute_spec", "by_mute", "up2_spec", "by_up2")


def read_array(path):
    values = json.loads(path.read_text())
    if not isinstance(values, list) or any(not isinstance(v, dict) for v in values):
        raise ValueError(f"{path}: expected an array of objects")
    return values


def read_inputs(cases_path, results_dir):
    """Do not let the summary hide overwritten or missing experimental rows."""
    cases = {}
    for c in read_array(cases_path):
        n = c.get("name")
        if not isinstance(n, str) or not n or c.get("mix") not in ("own", "band", "drums") or "piece" not in c or "kind" not in c:
            raise ValueError(f"{cases_path}: invalid case metadata")
        if n in cases:
            raise ValueError(f"{cases_path}: duplicate case {n}")
        cases[n] = c
    if not cases:
        raise ValueError(f"{cases_path}: no cases")

    # The table computes paired own-to-drums differences. A complete result
    # system is not enough if the case manifest itself has lost a mix or
    # assigned a counterpart to a different piece/kind.
    for name, case in cases.items():
        suffix = "_" + case["mix"]
        if not name.endswith(suffix) or len(name) == len(suffix):
            raise ValueError(f"{cases_path}: case {name} does not match mix suffix {suffix}")
        pair = name[:-len(suffix)]
        for mix in ("own", "band", "drums"):
            counterpart = cases.get(f"{pair}_{mix}")
            if counterpart is None:
                raise ValueError(f"{cases_path}: incomplete case pair {pair}, missing {mix}")
            if (counterpart["mix"], counterpart["piece"], counterpart["kind"]) != (mix, case["piece"], case["kind"]):
                raise ValueError(f"{cases_path}: inconsistent case pair {pair}, {mix}")

    rows, seen, by_system = [], {}, {}
    for path in sorted(results_dir.glob("*.json")):
        if path.name == "table.json":
            continue
        for row in read_array(path):
            system, name = row.get("system"), row.get("name")
            if not isinstance(system, str) or not system or not isinstance(name, str) or name not in cases:
                raise ValueError(f"{path}: invalid system or unknown case {name!r}")
            key = (system, name)
            if key in seen:
                raise ValueError(f"{path}: duplicate result {system}/{name} (also in {seen[key]})")
            if "mute" not in row:
                raise ValueError(f"{path}: missing mute score for {system}/{name}")
            for k in METRICS:
                if k in row and (type(row[k]) not in (int, float) or not math.isfinite(row[k])):
                    raise ValueError(f"{path}: invalid {k} score for {system}/{name}")
            seen[key] = path
            by_system.setdefault(system, {})[name] = row
            rows.append(row)
    if not rows:
        raise ValueError(f"{results_dir}: no result rows")
    for system, q in by_system.items():
        missing = cases.keys() - q.keys()
        if missing:
            raise ValueError(f"{system}: missing {len(missing)} case(s), e.g. {min(missing)}")
        for k in METRICS:
            measured = sum(k in row for row in q.values())
            # Some systems/variants do not attempt an edit at all, e.g. mask
            # has no up2 score. But a reported metric needs the full case set.
            if measured and measured != len(cases):
                raise ValueError(f"{system}: incomplete {k} coverage ({measured}/{len(cases)})")
    return cases, rows


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    V = args[0] if args else ""
    C, rows = read_inputs(D / f"cases{V}.json", R / f"results{V}")
    T = {}
    for s in dict.fromkeys(r["system"] for r in rows):
        q = {r["name"]: r for r in rows if r["system"] == s}
        for k in METRICS:
            line = []
            for m in ("own", "band", "drums"):
                n = [a for a in C if C[a]["mix"] == m and k in q.get(a, {})]
                if not n:
                    continue
                v = np.array([q[a][k] for a in n])
                p = np.array([C[a]["piece"] for a in n])
                T[f"{s}|{k}|{m}"] = [round(float(np.median(v)), 1), boot(v, p), len(v)]
                line.append(f"{m} {np.median(v):6.1f} {boot(v, p)} n={len(v)}")
            if line:
                print(f"{s:15s}{k:10s}", " | ".join(line))
        if s in ("nothing", "oracle"):
            continue
        a = [n for n in C if C[n]["mix"] == "own" and n in q]
        d = np.array([q[n]["mute"] - q[n[:-3] + "drums"]["mute"] for n in a])
        T[f"{s}|drop"] = [round(float(np.median(d)), 1), boot(d, np.array([C[n]["piece"] for n in a]))]
        print(f"{s:15s}drop own to drums", T[f"{s}|drop"], "missed", sum(q[n].get("hit") is False for n in q))
        for kind in dict.fromkeys(c["kind"] for c in C.values()):
            T[f"{s}|{kind}"] = round(float(np.median([q[n]["mute"] for n in q if C[n]["mix"] == "drums" and C[n]["kind"] == kind])), 1)
        print(" " * 15 + "in drums mix:", {k: T[f"{s}|{k}"] for k in dict.fromkeys(c["kind"] for c in C.values())})
    (R / f"results{V}/table.json").write_text(json.dumps(T, indent=1))


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        sys.exit(str(e))
