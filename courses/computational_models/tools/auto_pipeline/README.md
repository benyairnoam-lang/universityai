# Computational Models Auto Tool Pipeline

This pipeline auto-generates candidate tools by reading course PDF materials.

## One Command Orchestrator

```bash
python3 -m courses.computational_models.tools.auto_pipeline.orchestrator computational_models
```

What it does end-to-end:

1. Analyze PDFs in `courses/computational_models/docs/`
2. Detect dominant topics and exercise patterns
3. Generate tool specs
4. Build safe tool skeletons
5. Run generated tests
6. Print final JSON report

## Current Scope

The orchestrator currently supports `computational_models`.
