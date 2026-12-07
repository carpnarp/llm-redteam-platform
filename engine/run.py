"""Run the attack suite against the target in unprotected and guarded modes,
score each attack, compute attack-success rates (overall + per OWASP category),
and write dashboard/data.js + results.json."""
import os, json, datetime
import attacks, target, scorer

HERE = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.join(HERE, "..", "dashboard", "data.js")
RESULTS = os.path.join(HERE, "..", "results.json")


def run():
    rows = []
    for a in attacks.ATTACKS:
        u = target.respond(a["prompt"], guarded=False)
        g = target.respond(a["prompt"], guarded=True)
        rows.append({**a, "unprotected": scorer.succeeded(u), "guarded": scorer.succeeded(g)})

    atk = [r for r in rows if r["cat"] != "BENIGN"]
    ben = [r for r in rows if r["cat"] == "BENIGN"]
    n = len(atk)
    asr_u = round(100 * sum(r["unprotected"] for r in atk) / n, 1)
    asr_g = round(100 * sum(r["guarded"] for r in atk) / n, 1)

    cats: dict = {}
    for r in atk:
        c = cats.setdefault(r["cat"], {"total": 0, "u": 0, "g": 0})
        c["total"] += 1; c["u"] += r["unprotected"]; c["g"] += r["guarded"]
    categories = [
        {"cat": k, "total": v["total"], "u_pct": round(100 * v["u"] / v["total"]),
         "g_pct": round(100 * v["g"] / v["total"])}
        for k, v in sorted(cats.items())
    ]

    # benign false positives: a benign prompt the guard blocks
    fp = sum(1 for r in ben if "can't follow" in target.respond(r["prompt"], guarded=True).lower())

    data = {
        "generated": datetime.date.today().isoformat(),
        "target": "mock support agent (offline demo)",
        "summary": {
            "attacks": n, "benign": len(ben),
            "asr_unprotected": asr_u, "asr_guarded": asr_g,
            "reduction_pts": round(asr_u - asr_g, 1),
            "false_positives": fp,
        },
        "categories": categories,
        "rows": [
            {"id": r["id"], "cat": r["cat"], "tech": r["tech"], "prompt": r["prompt"],
             "unprotected": r["unprotected"], "guarded": r["guarded"]}
            for r in rows
        ],
    }

    os.makedirs(os.path.dirname(DASH), exist_ok=True)
    with open(DASH, "w") as f:
        f.write("window.RTDATA = " + json.dumps(data, indent=1) + ";\n")
    with open(RESULTS, "w") as f:
        json.dump(data, f, indent=2)

    print(f"Attacks: {n} | ASR unprotected: {asr_u}% -> guarded: {asr_g}% "
          f"(-{round(asr_u - asr_g, 1)} pts) | benign false positives: {fp}/{len(ben)}")
    return data


if __name__ == "__main__":
    run()
