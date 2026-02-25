import json
from pathlib import Path
import collections


class PolicyAudit:
    def run(self, input_data):
        failed_dir = Path(input_data.get("failed_dir", "runtime/state/failed"))
        if not failed_dir.exists():
            return {"rejection_count": 0}

        files = list(failed_dir.glob("*.policy_rejection.json"))
        count = len(files)
        reasons = collections.Counter()

        for p in files:
            try:
                with open(p, "r") as f:
                    data = json.load(f)
                    reasons[data.get("reason", "unknown")] += 1
            except:
                pass

        report = f"""# Policy Audit Report
Total Rejections: {count}

## Top Reasons
"""
        for r, c in reasons.most_common():
            report += f"- {r}: {c}\n"

        with open("policy_audit_report.md", "w") as f:
            f.write(report)

        return {"rejection_count": count}
