import yaml
import json
import os
import datetime
import hashlib
from pathlib import Path


class ProposalGenerate:
    def __init__(self):
        pass

    def run(self, input_data):
        policy_path = input_data.get("policy_path")
        state_root = Path(input_data.get("state_root", "runtime"))

        if not policy_path or not os.path.exists(policy_path):
            return {
                "generated_count": 0,
                "generated_ids": [],
                "error": "Policy not found",
            }

        with open(policy_path, "r") as f:
            policy = yaml.safe_load(f)

        generated_ids = []

        # Helper: Check condition
        def check_trigger(trigger):
            t_type = trigger.get("type")
            path = state_root / trigger.get("path", "").replace("runtime/", "")
            # Note: Input policy paths include "runtime/", so we strip or join carefully.
            # Best to use absolute path provided in input or relative to CWD.
            # If path starts with runtime, and state_root is runtime, we might double up.
            # Let's assume policy paths are relative to CWD, and input[state_root] is just context.
            # Re-eval: The user runs this from root. state_root is passed as kwarg but usually CWD.
            # Let's rely on path existence.

            target_path = Path(trigger.get("path"))

            if not target_path.exists() and t_type != "file_count":
                # If file count checks a dir that doesn't exist, count is 0.
                return False

            if t_type == "file_count":
                if not target_path.exists():
                    return False
                count = len(list(target_path.glob(trigger.get("pattern", "*"))))
                return count >= trigger.get("threshold", 1)

            if t_type == "file_size":
                if not target_path.exists():
                    return False
                # Size in MB
                size_mb = target_path.stat().st_size / (1024 * 1024)
                return size_mb >= trigger.get("threshold_mb", 1)

            return False

        # Iterate triggers
        for trigger in policy.get("triggers", []):
            if check_trigger(trigger):
                # Generate
                template_name = trigger.get("template")
                template = policy.get("templates", {}).get(template_name)

                if not template:
                    print(f"Template {template_name} not found.")
                    continue

                # ID Generation
                today = datetime.datetime.now().strftime("%Y_%m_%d")
                t_hash = hashlib.md5(trigger["name"].encode()).hexdigest()[:8]
                proposal_id = f"PRO_GEN_{today}_{t_hash}"

                # Check duplicate
                queue_dir = Path("runtime/state/queue")
                processed_dir = Path("runtime/state/processed")
                held_dir = Path("runtime/state/held")

                exists = False
                for d in [queue_dir, processed_dir, held_dir]:
                    if (d / f"{proposal_id}.proposal.yaml").exists():
                        exists = True
                        break

                if not exists:
                    # Write
                    proposal = template.copy()
                    proposal["proposal_id"] = proposal_id
                    proposal["generated_by"] = "brain_loop"
                    proposal["trigger"] = trigger["name"]

                    queue_dir.mkdir(parents=True, exist_ok=True)
                    out_path = queue_dir / f"{proposal_id}.proposal.yaml"
                    with open(out_path, "w") as f:
                        yaml.dump(proposal, f)

                    generated_ids.append(proposal_id)
                    print(f"Generated {proposal_id} ({trigger['name']})")

        return {"generated_count": len(generated_ids), "generated_ids": generated_ids}
