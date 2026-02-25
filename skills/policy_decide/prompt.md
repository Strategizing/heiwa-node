# Policy Decide Skill

This skill evaluates a proposal against defined rules to ensure safety and assign priority.

## Input

- `proposal`: The parsed proposal YAML content.
- `policy_path`: Path to the policy YAML file.

## Logic

1. Load policy YAML.
2. Evaluate rules in order.
3. First matching rule dictates lane/priority.
4. If no match, use defaults.

## Output

JSON object with:

- `decision`: SAFE, REVIEW, or BLOCKED.
- `reason`: Explanation of the decision.
- `priority`: P0-P3.
