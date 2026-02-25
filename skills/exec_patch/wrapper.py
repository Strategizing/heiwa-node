import os
import sys
import json
import difflib
import subprocess
import shutil
import tempfile
from pathlib import Path

# Limits
MAX_EDITS = 20
MAX_BYTES_PER_EDIT = 50_000
MAX_TOTAL_BYTES = 200_000
MAX_FILE_BYTES = 2_000_000
MAX_DIFF_BYTES = 300_000
BINARY_CHECK_BYTES = 8192


class ExecPatch:
    def run(self, context):
        inputs = context.get("inputs", {})
        run_id = inputs.get("run_id", "UNKNOWN")
        proposal = inputs.get("proposal", {})
        proposal_id = proposal.get("proposal_id", "UNKNOWN")
        edits = inputs.get("edits", [])
        test_command = inputs.get("test_command")

        execution_config = proposal.get("execution", {})
        mode = execution_config.get("mode", "preview")
        approval_token = execution_config.get("approval_token")

        # 1. Path Safety Check
        ALLOWED_PREFIXES = ["docs/", "skills/", "cli/scripts/", "packages/", "services/"]
        FORBIDDEN_PREFIXES = ["runtime/", ".git/", "policies/"]

        if len(edits) > MAX_EDITS:
            return {
                "status": "FAIL",
                "failures": [
                    {"code": "TOO_MANY_EDITS", "message": f"Edits exceeded {MAX_EDITS}"}
                ],
            }

        # 2. Edit size limits
        total_bytes = 0
        for edit in edits:
            path = edit.get("file")
            content = edit.get("content", "")
            content_bytes = len(content.encode("utf-8"))

            if content_bytes > MAX_BYTES_PER_EDIT:
                return {
                    "status": "FAIL",
                    "failures": [
                        {
                            "code": "EDIT_TOO_LARGE",
                            "message": f"Edit for {path} is {content_bytes} bytes (max {MAX_BYTES_PER_EDIT})",
                        }
                    ],
                }

            total_bytes += content_bytes

            if any(path.startswith(p) for p in FORBIDDEN_PREFIXES):
                return {
                    "status": "FAIL",
                    "failures": [
                        {
                            "code": "PATH_FORBIDDEN",
                            "message": f"Path {path} is forbidden",
                        }
                    ],
                }
            if not any(path.startswith(p) for p in ALLOWED_PREFIXES):
                return {
                    "status": "FAIL",
                    "failures": [
                        {
                            "code": "PATH_VIOLATION",
                            "message": f"Path {path} not in allowed prefixes",
                        }
                    ],
                }

        if total_bytes > MAX_TOTAL_BYTES:
            return {
                "status": "FAIL",
                "failures": [
                    {
                        "code": "TOTAL_EDIT_TOO_LARGE",
                        "message": f"Total edit size {total_bytes} bytes (max {MAX_TOTAL_BYTES})",
                    }
                ],
            }

        # 3. File size and binary check
        for edit in edits:
            file_path = Path(edit["file"])
            if file_path.exists():
                file_size = file_path.stat().st_size
                if file_size > MAX_FILE_BYTES:
                    return {
                        "status": "FAIL",
                        "failures": [
                            {
                                "code": "FILE_TOO_LARGE",
                                "message": f"File {file_path} is {file_size} bytes (max {MAX_FILE_BYTES})",
                            }
                        ],
                    }

                # Binary check
                with open(file_path, "rb") as f:
                    chunk = f.read(BINARY_CHECK_BYTES)
                    if b"\x00" in chunk:
                        return {
                            "status": "FAIL",
                            "failures": [
                                {
                                    "code": "BINARY_FILE_NOT_ALLOWED",
                                    "message": f"File {file_path} appears to be binary",
                                }
                            ],
                        }

        # 4. Command Allowlist Check
        if test_command:
            allowlist_path = Path(os.getcwd()) / "policies" / "allowed_commands.txt"
            allowed_commands = set()
            if allowlist_path.exists():
                with open(allowlist_path, "r") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#"):
                            allowed_commands.add(line)

            if test_command not in allowed_commands:
                return {
                    "status": "FAIL",
                    "failures": [
                        {
                            "code": "COMMAND_NOT_ALLOWED",
                            "message": f"Command '{test_command}' not in allowlist",
                        }
                    ],
                }

        # 5. Mode-specific Logic
        if mode == "preview":
            return self.preview_mode(edits, run_id, proposal_id)
        elif mode == "apply":
            return self.apply_mode(
                edits, run_id, proposal_id, approval_token, test_command
            )
        else:
            return {
                "status": "FAIL",
                "failures": [
                    {"code": "INVALID_MODE", "message": f"Unknown mode: {mode}"}
                ],
            }

    def preview_mode(self, edits, run_id, proposal_id):
        """Generate unified diff without modifying working tree."""
        print(f"Preview Mode: Generating unified diff for {len(edits)} edits...")

        all_diffs = []

        for edit in edits:
            file_path = Path(edit["file"])
            op_type = edit.get("type", "append")
            content = edit.get("content", "")

            # Read original
            if file_path.exists():
                with open(file_path, "r") as f:
                    original = f.read()
            else:
                original = ""

            # Simulate edit
            if op_type == "append":
                modified = original + content
            elif op_type == "overwrite":
                modified = content
            else:
                modified = original

            # Generate unified diff
            diff = difflib.unified_diff(
                original.splitlines(keepends=True),
                modified.splitlines(keepends=True),
                fromfile=f"a/{file_path.as_posix()}",
                tofile=f"b/{file_path.as_posix()}",
                n=3,
            )
            diff_text = "".join(diff)
            all_diffs.append(diff_text)

        full_diff = "\n".join(all_diffs)

        # Check diff size
        if len(full_diff.encode("utf-8")) > MAX_DIFF_BYTES:
            return {
                "status": "FAIL",
                "failures": [
                    {
                        "code": "DIFF_TOO_LARGE",
                        "message": f"Generated diff exceeds {MAX_DIFF_BYTES} bytes",
                    }
                ],
            }

        report_content = f"""# Execution Preview for {run_id}

## Status: AWAITING_APPROVAL
Mode: Preview (No changes applied)

## Proposed Edits
{json.dumps(edits, indent=2)}

## Generated Unified Diff
```diff
{full_diff}
```

## Next Steps
To apply these changes, create approval token file:
  runtime/state/approvals/{proposal_id}.token
Then resubmit proposal with:
  execution:
    mode: apply
    approval_token: <token_content>
"""

        return {
            "status": "PASS",
            "summary": "AWAITING_APPROVAL - Preview generated",
            "report_content": report_content,
            "preview_diff": full_diff,
            "artifacts": [],
        }

    def apply_mode(self, edits, run_id, proposal_id, approval_token, test_command):
        """Apply edits with approval token verification."""
        print(f"Apply Mode: Checking approval for {proposal_id}...")

        # Check approval token
        approvals_dir = Path(os.getcwd()) / "runtime" / "state" / "approvals"
        consumed_dir = approvals_dir / "consumed"
        consumed_dir.mkdir(parents=True, exist_ok=True)
        token_file = approvals_dir / f"{proposal_id}.token"

        if not token_file.exists():
            return {
                "status": "FAIL",
                "failures": [
                    {
                        "code": "TOKEN_MISSING",
                        "message": f"No approval token found at {token_file}",
                    }
                ],
            }

        with open(token_file, "r") as f:
            stored_token = f.read().strip()

        if approval_token != stored_token:
            return {
                "status": "FAIL",
                "failures": [
                    {
                        "code": "TOKEN_MISMATCH",
                        "message": "Approval token does not match",
                    }
                ],
            }

        print("Approval verified. Proceeding with apply...")

        # Git Clean Check
        git_check_before = subprocess.run(
            ["git", "status", "--porcelain"], capture_output=True, text=True
        )
        if git_check_before.stdout.strip():
            return {
                "status": "FAIL",
                "failures": [
                    {"code": "GIT_DIRTY", "message": "Repo has uncommitted changes"}
                ],
            }

        # Apply Edits
        backups = {}
        applied_ops = []

        try:
            for edit in edits:
                file_path = Path(edit["file"])
                if not file_path.parent.exists():
                    file_path.parent.mkdir(parents=True, exist_ok=True)

                # Backup
                if file_path.exists():
                    with open(file_path, "r") as f:
                        backups[str(file_path)] = f.read()

                # Operation
                op_type = edit.get("type", "append")
                content = edit.get("content", "")

                if op_type == "append":
                    with open(file_path, "a") as f:
                        f.write(content)
                elif op_type == "overwrite":
                    with open(file_path, "w") as f:
                        f.write(content)

                applied_ops.append(str(file_path))
                print(f"Applied {op_type} to {file_path}")

            # Run test command if specified
            test_result = None
            if test_command:
                print(f"Running test: {test_command}")
                test_result = subprocess.run(
                    test_command, shell=True, capture_output=True, text=True
                )
                if test_result.returncode != 0:
                    print("Test failed. Reverting...")
                    for path, original_content in backups.items():
                        with open(path, "w") as f:
                            f.write(original_content)
                    return {
                        "status": "FAIL",
                        "failures": [
                            {
                                "code": "TEST_FAILED",
                                "message": test_result.stderr or test_result.stdout,
                            }
                        ],
                    }

            # Verification
            diff_proc = subprocess.run(
                ["git", "diff", "--stat"], capture_output=True, text=True
            )
            git_check_after = subprocess.run(
                ["git", "status", "--porcelain"], capture_output=True, text=True
            )

        except Exception as e:
            for path, original_content in backups.items():
                with open(path, "w") as f:
                    f.write(original_content)
            return {
                "status": "FAIL",
                "failures": [{"code": "PATCH_ERROR", "message": str(e)}],
            }

        # Move token to consumed (audit trail)
        shutil.move(str(token_file), str(consumed_dir / token_file.name))

        report_content = f"""# Execution Report for {run_id}

## Status: PASS
Mode: Apply
Files changed: {len(applied_ops)}

## Operations
{json.dumps(edits, indent=2)}

## Verification
Git Clean (Before): PASS
Git Status (After):
{git_check_after.stdout}

Git Diff Stat:
{diff_proc.stdout}

## Test Results
{f"Command: {test_command}" if test_command else "No test command specified"}
{f"Exit Code: {test_result.returncode}" if test_result else ""}
"""

        return {
            "status": "PASS",
            "summary": f"Applied {len(edits)} edits successfully",
            "report_content": report_content,
            "artifacts": [],
        }
