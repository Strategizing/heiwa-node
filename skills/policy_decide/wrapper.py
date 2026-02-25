import yaml
import json
import os
from pathlib import Path


class PolicyDecide:
    def __init__(self):
        pass

    def run(self, input_data):
        proposal = input_data.get("proposal", {})
        policy_path = input_data.get("policy_path")

        if not policy_path or not os.path.exists(policy_path):
            return {
                "decision": "BLOCKED",
                "reason": f"Policy file not found: {policy_path}",
                "priority": "P0",
            }

        try:
            with open(policy_path, "r") as f:
                policy = yaml.safe_load(f)
        except Exception as e:
            return {
                "decision": "BLOCKED",
                "reason": f"Failed to parse policy: {e}",
                "priority": "P0",
            }

        # Helper for conditions
        def check_condition(cond, p):
            # Very basic eval for v0.1
            # Supports:
            # - skill == 'x'
            # - mode == 'x'
            # - proposal_id contains 'x'
            # - payload_contains 'x'

            skill = p.get("skill", "")
            execution = p.get("execution", {})
            mode = (
                execution.get("mode", "preview")
                if isinstance(execution, dict)
                else "preview"
            )
            pid = p.get("proposal_id", "")
            payload_str = json.dumps(p)

            if "skill == " in cond:
                target = cond.split("skill == ")[1].strip("'").strip('"')
                return skill == target

            if "mode == " in cond:
                target = cond.split("mode == ")[1].strip("'").strip('"')
                return mode == target

            if "proposal_id contains " in cond:
                target = cond.split("contains ")[1].strip("'").strip('"')
                return target in pid

            if "payload_contains " in cond:
                target = cond.split("contains ")[1].strip("'").strip('"')
                return target in payload_str

            if " AND " in cond:
                parts = cond.split(" AND ")
                return all(check_condition(part.strip(), p) for part in parts)

            if " OR " in cond:
                parts = cond.split(" OR ")
                return any(check_condition(part.strip(), p) for part in parts)

            return False

        # Evaluate Rules
        for rule in policy.get("rules", []):
            if check_condition(rule["condition"], proposal):
                return {
                    "decision": rule["lane"],
                    "reason": rule.get("reason", "Rule matched"),
                    "priority": rule.get(
                        "priority", policy.get("default_priority", "P2")
                    ),
                }

        # Default
        return {
            "decision": policy.get("default_lane", "REVIEW"),
            "reason": "Default policy applied",
            "priority": policy.get("default_priority", "P2"),
        }
