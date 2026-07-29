# Contributing

Thanks for your interest in **Pred_sys_sKy**.

## Ways to help

- Bug reports with clear reproduction steps
- Documentation fixes and clearer local setup notes
- Tests for the Python pipeline or web smoke paths
- Ideas for better sample data (public / synthetic only)

## Development setup

Follow the **Quick start** in [README.md](README.md). Primary target is **local** (Python CLI + optional Next.js host).

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python -m pytest tests/ -q
```

Frontend (optional):

```bash
cd web && npm ci && npm run dev:host
```

## Pull requests

1. Fork under your account, branch from `main`
2. Keep changes focused (one concern per PR when possible)
3. Do not commit secrets, large generated reports, or `node_modules` / `.venv`
4. Prefer public or synthetic data only
5. Update docs when behavior changes

## Code of conduct

Please read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Harassment or bad-faith contributions will be rejected. For security issues, see [SECURITY.md](SECURITY.md).

## License

By contributing, you agree that your contributions are licensed under the MIT License (see [LICENSE](LICENSE)).
