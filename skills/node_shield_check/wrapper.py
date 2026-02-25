
import os
import sys
import subprocess
from pathlib import Path

class NodeShieldCheck:
    def run(self, context):
        workspace_root = Path(os.getcwd())
        runtime_root = workspace_root / "runtime"
        
        failures = []
        
        # 1. Directory Check
        required_dirs = ["inbox", "runs", "state", "signals"]
        for d in required_dirs:
            if not (runtime_root / d).exists():
                failures.append({"code": "MISSING_RUNTIME", "message": f"Missing runtime/{d}"})
        
        # 2. Load Listener Allowlist
        allowlist_path = workspace_root / "policies" / "allowed_listeners.txt"
        allowed_listeners = set()
        if allowlist_path.exists():
            with open(allowlist_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        allowed_listeners.add(line)
        
        # 3. Port Check (Linux ss)
        try:
            result = subprocess.run(["ss", "-tuln"], capture_output=True, text=True)
            print("--- NETWORK SCAN ---")
            print(result.stdout)
            
            for line in result.stdout.split('\n'):
                if "LISTEN" not in line and "UNCONN" not in line:
                    continue
                parts = line.split()
                if len(parts) > 4:
                    local_addr = parts[4]
                    # Check for global listeners
                    is_global = (
                        local_addr.startswith("*") or 
                        local_addr.startswith("0.0.0.0") or 
                        local_addr.startswith("[::]")
                    )
                    
                    if is_global and local_addr not in allowed_listeners:
                        failures.append({"code": "OPEN_PORTS", "message": f"Unlisted listener: {local_addr}"})
                         
        except Exception as e:
            print(f"Port check error: {e}")
            failures.append({"code": "CHECK_ERROR", "message": str(e)})

        if failures:
            return {"status": "FAIL", "failures": failures}
             
        return {
            "status": "PASS",
            "summary": "Shield checks passed (No unlisted listeners, Runtime OK)."
        }
