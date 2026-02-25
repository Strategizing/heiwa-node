
import argparse
import sys
import os
import json
import yaml
import time
import uuid
import datetime
import importlib.util
from pathlib import Path
import contextlib

# --- Configuration ---
SKILLS_DIR = Path(__file__).parent.parent
# RUNTIME_ROOT is now dynamic based on args

class ChainRunner:
    def __init__(self, proposal_path, runtime_dir="runtime"):
        self.proposal_path = Path(proposal_path)
        self.runtime_root = Path(runtime_dir).resolve()
        self.run_id = f"RUN_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.run_dir = self.runtime_root / "runs" / self.run_id
        self.results = {}
        self.status = "PENDING"
        self.proposal = None

    def setup(self):
        """Initialize run directories."""
        (self.run_dir / "inputs").mkdir(parents=True, exist_ok=True)
        (self.run_dir / "outputs").mkdir(parents=True, exist_ok=True)
        (self.run_dir / "logs").mkdir(parents=True, exist_ok=True)
        (self.run_dir / "artifacts").mkdir(parents=True, exist_ok=True)
        
        # Load Proposal
        try:
            with open(self.proposal_path, 'r') as f:
                self.proposal = yaml.safe_load(f)
            
            # Copy proposal to input
            with open(self.run_dir / "inputs" / "proposal.yaml", 'w') as f:
                yaml.dump(self.proposal, f)
                
            # Validate Proposal
            self.validate_proposal()
                
        except Exception as e:
            self.fail_chain("PROPOSAL_INVALID", str(e))
            sys.exit(1)

    def validate_proposal(self):
        required_keys = ["proposal_id", "title", "objective", "constraints", "context", "acceptance_tests", "risk_tolerance"]
        missing = [k for k in required_keys if k not in self.proposal]
        
        if missing:
            raise Exception(f"Missing required keys: {missing}")
            
        if "repo_root" not in self.proposal["context"]:
            raise Exception("Missing context.repo_root")

    def fail_chain(self, code, message):
        """Emit failure and exit."""
        self.status = "FAIL"
        summary = {
            "proposal_id": self.proposal.get("proposal_id", "UNKNOWN") if self.proposal else "UNKNOWN",
            "run_id": self.run_id,
            "status": "FAIL",
            "failure": {"code": code, "message": message},
            "steps": self.results
        }
        self.write_chain_result(summary)
        print(f"CHAIN FAILED: {code} - {message}")

    def write_skill_result(self, skill_id, result):
        """Write standard SkillResult JSON."""
        out_path = self.run_dir / "outputs" / f"{skill_id}.SkillResult.json"
        
        # Envelope mapping
        envelope = {
            "skill_id": skill_id,
            "version": "0.1.0",
            "run_id": self.run_id,
            "status": result.get("status", "FAIL"),
            "summary": result.get("summary", "Execution completed"),
            "artifacts": result.get("artifacts", []),
            "signals": result.get("signals", []),
            "metrics": result.get("metrics", {}),
            "failures": result.get("failures", [])
        }
        
        # Legacy Adaptations (Preserve behavior while moving to strict)
        if "violations_list" in result: # RepoHealthCheck
            if result["violations_count"] > 0:
                 envelope["status"] = "FAIL"
                 envelope["failures"].append({"code": "VIOLATION", "message": str(result["violations_list"])})
            else:
                 envelope["status"] = "PASS"
        
        if "plan_content" in result: # Planning
             # Plan handling logic same as before but status comes from envelope
             plan_path = self.run_dir / "artifacts" / "execution_plan.md"
             with open(plan_path, 'w') as f:
                f.write(result["plan_content"])
             envelope["artifacts"].append({
                "type": "markdown",
                "name": "execution_plan.md",
                "path": str(plan_path.relative_to(Path(os.getcwd())))
             })

        if "report_content" in result: # Exec Patch
             report_path = self.run_dir / "artifacts" / "exec_report.md"
             with open(report_path, 'w') as f:
                f.write(result["report_content"])
             envelope["artifacts"].append({
                "type": "markdown",
                "name": "exec_report.md",
                "path": str(report_path.relative_to(Path(os.getcwd())))
             })

        if skill_id not in self.results: # Record result
            self.results[skill_id] = envelope["status"]
            
        with open(out_path, 'w') as f:
            json.dump(envelope, f, indent=2)
            
        return envelope

    def write_chain_result(self, summary_data=None):
        if summary_data is None:
            summary_data = {
                "proposal_id": self.proposal.get("proposal_id"),
                "run_id": self.run_id,
                "status": self.status,
                "steps": self.results,
                "artifacts_dir": str(self.run_dir / "artifacts")
            }
        
        out_path = self.run_dir / "outputs" / "CHAIN_RESULT.json"
        with open(out_path, 'w') as f:
            json.dump(summary_data, f, indent=2)

    def load_skill_entrypoint(self, skill_name):
        skill_yaml_path = SKILLS_DIR / skill_name / "skill.yaml"
        if not skill_yaml_path.exists():
            raise Exception(f"Skill {skill_name} not found")
        
        with open(skill_yaml_path, 'r') as f:
            manifest = yaml.safe_load(f)
            
        entrypoint = manifest.get('execution', {}).get('entrypoint')
        if not entrypoint or ':' not in entrypoint:
             raise Exception(f"Invalid entrypoint in {skill_name}: {entrypoint}")
             
        module_path_rel, class_name = entrypoint.split(':')
        wrapper_path = SKILLS_DIR / skill_name / f"{module_path_rel.split('.')[0]}.py"
        
        spec = importlib.util.spec_from_file_location(f"{skill_name}_wrapper", wrapper_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        cls = getattr(module, class_name, None)
        if not cls:
            raise Exception(f"Class {class_name} not found in {wrapper_path}")
            
        return cls, manifest

    def run_wrapper(self, skill_name, inputs=None):
        print(f"Running skill: {skill_name}...")
        log_path = self.run_dir / "logs" / f"{skill_name}.log"
        
        try:
            cls, manifest = self.load_skill_entrypoint(skill_name)
            instance = cls()
            context = {"inputs": inputs if inputs else {}}
            
            with open(log_path, 'w') as log_file:
                with contextlib.redirect_stdout(log_file), contextlib.redirect_stderr(log_file):
                    result = instance.run(context)
            
            return self.write_skill_result(skill_name, result)
            
        except Exception as e:
            # Panic logging
            with open(log_path, 'a') as f: # Append in case something was written
                f.write(f"\nCRITICAL_EXEC_ERROR: {str(e)}")
            print(f"Error running {skill_name}: {e}")
            return self.write_skill_result(skill_name, {"status": "FAIL", "failures": [{"code": "EXEC_CRASH", "message": str(e)}]})

    def execute(self):
        self.setup()
        
        # 0. Start Signal (Single Writer)
        self.emit_signal("CHAIN_START", {"proposal": self.proposal.get("title", 'Unknown')})
        
        # 0.5 Shield Check (New)
        shield_res = self.run_wrapper("node_shield_check")
        if shield_res["status"] != "PASS":
            print("Shield Check Failed. Aborting chain.")
            self.status = "FAIL"
            self.write_chain_result()
            # Signal emitted at end
            sys.exit(1)

        # 1. Repo Health Check
        health_res = self.run_wrapper("repo_health_check")
        if health_res["status"] != "PASS":
            print("Audit Failed. Aborting chain.")
            self.status = "FAIL"
            # Skip logic
            self.results["planning"] = "SKIP:REPO_UNSAFE" 
            self.write_skill_result("planning", {"status": "SKIP", "summary": "Skipped due to repo health failure"})
            self.write_chain_result()
            # Signal emitted at end
            self.emit_signal("CHAIN_END", f"Chain completed with status {self.status}")
            return
            
        # 2. Planning (Hardening D: Full Proposal Input)
        plan_inputs = {
            "proposal": self.proposal 
        }
        plan_res = self.run_wrapper("planning", inputs=plan_inputs)
        
        if plan_res["status"] == "PASS":
            self.status = "PASS"
        else:
            self.status = "FAIL"
            
        # 3. Execution (Optional)
        # Check if proposal has execution enabled and we are not skipping
        if self.status == "PASS" and self.proposal.get("execution", {}).get("enabled") is True:
             print("Execution Phase Enabled.")
             exec_inputs = {
                 "run_id": self.run_id,
                 "proposal": self.proposal,
                 "edits": self.proposal.get("execution", {}).get("edits", []),
                 "patch_file": self.proposal.get("execution", {}).get("patch_file")
             }
             exec_res = self.run_wrapper("exec_patch", inputs=exec_inputs)
             
             if exec_res["status"] != "PASS":
                 self.status = "FAIL"
                 # Signal emitted at end
             else:
                 # If execution passed, we are still PASS
                 pass
        
        # 4. Final Signal (Single Writer - CHAIN_END)
        self.emit_signal("CHAIN_END", f"Chain completed with status {self.status}")
        self.write_chain_result()
        print(f"Chain Complete. Result: {self.status}")
        print(f"Run Artifacts: {self.run_dir}")
        
        if self.status != "PASS":
            sys.exit(1)

    def emit_signal(self, status, summary):
        inputs = {
            "run_id": self.run_id,
            "status": status,
            "summary": summary
        }
        self.run_wrapper("signals_local", inputs=inputs)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--proposal", required=True, help="Path to proposal file")
    parser.add_argument("--runtime-dir", default="runtime", help="Path to runtime root")
    args = parser.parse_args()
    
    runner = ChainRunner(args.proposal, args.runtime_dir)
    runner.execute()

if __name__ == "__main__":
    main()
