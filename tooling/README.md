# Safe Tool Generator

This generator creates course-local tool skeletons from a prompt.

## Guarantees

1. Output is restricted to `courses/<course>/tools/generated/` and `tests/generated/`.
2. No automatic execution of generated tools.
3. Safety guards block dangerous shell/network patterns.

## Command

```bash
python3 tooling/generate_tool.py --course operating_systems --prompt "Compute priority scheduling metrics"
```

## Output

- tool python file
- input schema JSON
- unit test skeleton
