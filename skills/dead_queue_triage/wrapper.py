import os
import datetime
from pathlib import Path


class DeadQueueTriage:
    def run(self, input_data):
        dead_dir = Path(input_data.get("dead_dir", "runtime/state/dead"))
        if not dead_dir.exists():
            return {"dead_count": 0}

        files = list(dead_dir.glob("*"))
        count = len(files)

        report = f"""# Dead Queue Triage
Directory: {dead_dir}
Count: {count}
Timestamp: {datetime.datetime.now()}

## Items
"""
        for f in files:
            stat = f.stat()
            mtime = datetime.datetime.fromtimestamp(stat.st_mtime)
            report += f"- {f.name} (Last Mod: {mtime})\n"

        with open("dead_queue_report.md", "w") as f:
            f.write(report)

        return {"dead_count": count}
