
import os
import json
import datetime
from pathlib import Path

class SignalsLocal:
    def run(self, context):
        inputs = context.get('inputs', {})
        run_id = inputs.get('run_id')
        status = inputs.get('status')
        summary = inputs.get('summary')
        
        if not run_id or not status:
            return {
                "status": "FAIL",
                "failures": [{"code": "MISSING_INPUT", "message": "run_id and status required"}]
            }

        # Paths
        runtime_root = Path(os.getcwd()) / "runtime"
        signals_dir = runtime_root / "signals"
        signals_dir.mkdir(parents=True, exist_ok=True)
        
        signal_data = {
            "timestamp": datetime.datetime.now().isoformat(),
            "run_id": run_id,
            "status": status,
            "summary": summary,
            "source": "chain_runner"
        }
        
        # 1. Append to global log
        global_log = signals_dir / "signals.jsonl"
        with open(global_log, 'a') as f:
            f.write(json.dumps(signal_data) + "\n")
            
        # 2. Write individual signal
        run_signal = signals_dir / f"{run_id}.json"
        with open(run_signal, 'w') as f:
            json.dump(signal_data, f, indent=2)
            
        return {
            "status": "PASS",
            "summary": f"Signal recorded for {run_id}",
            "artifacts": [
                {"type": "jsonl", "name": "signals.jsonl", "path": str(global_log.relative_to(Path(os.getcwd())))},
                {"type": "json", "name": f"{run_id}.json", "path": str(run_signal.relative_to(Path(os.getcwd())))}
            ]
        }
