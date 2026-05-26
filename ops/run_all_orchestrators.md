# Run Auto Tool Generation For All Courses

```bash
cd /Applications/noam/UniversityAI

python3 -m courses.operating_systems.tools.auto_pipeline.orchestrator operating_systems
python3 -m courses.computational_models.tools.auto_pipeline.orchestrator computational_models
python3 -m courses.advanced_programming.tools.auto_pipeline.orchestrator advanced_programming
python3 -m courses.regression.tools.auto_pipeline.orchestrator regression
```

Then verify generated outputs:

```bash
find courses/operating_systems/tools/generated -type f | sort
find courses/computational_models/tools/generated -type f | sort
find courses/advanced_programming/tools/generated -type f | sort
find courses/regression/tools/generated -type f | sort
```
