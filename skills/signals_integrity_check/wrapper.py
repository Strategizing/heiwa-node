import json
import os
from pathlib import Path


class SignalsIntegrityCheck:
    def run(self, input_data):
        signals_file = Path(
            input_data.get("signals_file", "runtime/signals/signals.jsonl")
        )
        if not signals_file.exists():
            return {"status": "MISSING_FILE", "valid_lines": 0}

        valid_count = 0
        invalid_count = 0
        errors = []

        with open(signals_file, "r") as f:
            for i, line in enumerate(f):
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    # Basic schema check
                    required = ["ts", "event"]
                    if not all(k in data for k in required):
                        invalid_count += 1
                        if len(errors) < 5:
                            errors.append(f"Line {i+1}: Missing fields")
                    else:
                        valid_count += 1
                except json.JSONDecodeError:
                    invalid_count += 1
                    if len(errors) < 5:
                        errors.append(f"Line {i+1}: Invalid JSON")

        size_mb = signals_file.stat().st_size / (1024 * 1024)

        # Write report
        report = f"""# Signals Integrity Report
File: {signals_file}
Size: {size_mb:.2f} MB
Valid Lines: {valid_count}
Invalid Lines: {invalid_count}

## Errors (Top 5)
"""
        for e in errors:
            report += f"- {e}\n"

        with open("signals_integrity_report.md", "w") as f:
            f.write(report)

        return {
            "status": "PASS" if invalid_count == 0 else "WARN",
            "valid_lines": valid_count,
            "invalid_lines": invalid_count,
            "file_size_mb": size_mb,
        }
