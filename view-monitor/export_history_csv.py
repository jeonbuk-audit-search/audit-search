#!/usr/bin/env python3
"""Export both historic 4-tool and current 5-tool snapshots as explicit-basis CSV."""
import csv
import json
import sys
from pathlib import Path

def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: export_history_csv.py history.json output.csv")
    source, dest = map(Path, sys.argv[1:])
    history = json.loads(source.read_text(encoding="utf-8"))
    items = history["items"]
    ids = [item["id"] for item in items]
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", encoding="utf-8-sig", newline="") as file:
        w = csv.writer(file)
        w.writerow(["확인시각(KST)"] + [it["name"] for it in items] + ["합계", "집계 기준", "상태", "수집 방식", "오류"])
        for rec in history["records"]:
            vals = [rec.get("counts", {}).get(k) for k in ids]
            is_ok = rec.get("status") == "ok"
            complete_legacy = all(isinstance(v, int) for v in vals[:4])
            basis = sum(isinstance(v, int) for v in vals) if is_ok and complete_legacy else 0
            if basis not in (4, 5):
                basis = 0
            total = sum(v for v in vals if isinstance(v, int)) if basis else ""
            w.writerow([
                rec.get("timestamp", ""), *vals,
                total, f"{basis}개" if basis else "",
                rec.get("status", ""), rec.get("source", ""),
                " / ".join(str(err) for err in rec.get("errors", []))
            ])
    print("Exported", len(history["records"]), "records to", dest)

if __name__ == "__main__":
    main()
