# Contributing to duwatch

Thank you for your interest in contributing to duwatch! This document provides guidelines for contributing to the project.

## Development Setup

1. Fork and clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/duwatch.git
cd duwatch
```

2. Create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install in development mode:

```bash
pip install -e ".[dev]"
```

## Running Tests

Run all tests:

```bash
pytest
```

Run with coverage report:

```bash
pytest --cov=duwatch --cov-report=term-missing
```

Run specific test file:

```bash
pytest tests/test_scanner.py
```

Run specific test:

```bash
pytest tests/test_scanner.py::test_scan_directory
```

## Code Style

duwatch uses **ruff** for linting and formatting.

Check code style:

```bash
ruff check src/
```

Auto-fix issues:

```bash
ruff check --fix src/
```

Format code:

```bash
ruff format src/
```

Configuration is in `pyproject.toml`:
- Line length: 100 characters
- Python target: 3.9+

## Pull Request Process

1. Create a new branch for your feature or bugfix:

```bash
git checkout -b feature/your-feature-name
# or
git checkout -b fix/your-bugfix-name
```

2. Make your changes and ensure tests pass:

```bash
pytest
ruff check --fix src/
ruff format src/
```

3. Commit your changes with a clear message:

```bash
git commit -m "feat: add new feature"
# or
git commit -m "fix: resolve issue with scanner"
```

4. Push to your fork:

```bash
git push origin feature/your-feature-name
```

5. Open a pull request on GitHub.

### Pull Request Guidelines

- Write a descriptive title and summary
- Reference any related issues
- Ensure all tests pass
- Add tests for new functionality
- Update documentation if needed
- Keep changes focused and minimal

## Development Guidelines

### Testing

- Aim for 80%+ test coverage
- Write unit tests for each module
- Use descriptive test names
- Mock external dependencies (filesystem, database)

### Code Organization

- Keep functions small and focused
- Use type annotations
- Add docstrings for public functions
- Follow PEP 8 conventions

### Documentation

- Update README for user-facing changes
- Update `docs/usage.md` for command changes
- Add examples for new features

## Issue Reporting

Bug reports and feature requests are welcome! Please use the GitHub issue templates:

- Bug report: `.github/ISSUE_TEMPLATE/bug_report.md`
- Feature request: `.github/ISSUE_TEMPLATE/feature_request.md`

## License

By contributing to duwatch, you agree that your contributions will be licensed under the MIT License.
