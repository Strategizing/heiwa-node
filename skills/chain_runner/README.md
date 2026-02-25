# Chain Runner

The "Meta-Skill" that runs other skills.

## Usage

```bash
python skills/chain_runner/wrapper.py --proposal runtime/proposals/examples/hello.proposal.yaml
```

## Logic

1. **Validation**: `repo_health_check`
2. **Cognition**: `planning`

Fails closed if validation fails.
