
import sys
import os
import importlib.util
from pathlib import Path
import subprocess

class RepoHealthCheck:
    def run(self, context):
        """
        Executes the repo safety check.
        """
        workspace_root = Path(os.getcwd())
        script_path = workspace_root / "scripts" / "verify_repo_safety.py"
        
        if not script_path.exists():
            print(f"Error: Script not found at {script_path}")
            return {
                "status": "FAIL",
                "violations_count": 1,
                "violations_list": [f"Safety script not found at {script_path}"]
            }
            
        # Shell out to script
        # We capture output to parse it, but we ALSO want it in the logs.
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            cwd=str(workspace_root)
        )
        
        # Print to stdout/stderr so ChainRunner captures it in logs
        print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        
        violations_list = []
        status = "PASS"
        
        if result.returncode != 0:
            status = "FAIL"
            lines = result.stdout.split('\n')
            for line in lines:
                if line.strip().startswith('❌') or "DENY_" in line:
                     violations_list.append(line.strip())

        return {
            "status": status,
            "violations_count": len(violations_list),
            "violations_list": violations_list,
            "raw_output": result.stdout
        }
