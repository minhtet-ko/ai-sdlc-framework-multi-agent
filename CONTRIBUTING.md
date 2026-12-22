# Contributing

Contributions are accepted under the [Apache 2.0 license](LICENSE). Preserve upstream attribution in [NOTICE](NOTICE) and [CONTRIBUTORS.md](CONTRIBUTORS.md). This fork is based on pangon/ai-sdlc-framework v1.0.0.

Use a focused branch and describe behavior, migration impact and evidence in your review. Keep project state templates pristine. Run `python3 tests/check_framework.py`, `python3 -m unittest discover -s tests -p 'test_*.py'`, and `git diff --check` when the checks are available. Structural checks do not replace live client and migration tests. See [FRAMEWORK.md](FRAMEWORK.md) for ownership and [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) for planned verification.
