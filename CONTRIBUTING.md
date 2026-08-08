# Contributing to BetVision AI

Thank you for your interest in contributing! 🎉

## Code of Conduct

This project follows our [Code of Conduct](CODE_OF_CONDUCT.md). Please read it before participating.

## How to Contribute

### 1. Find an Issue
- Check [open issues](https://github.com/betvision/betvision-ai/issues)
- Look for `good first issue` or `help wanted` labels
- Comment on the issue to let others know you're working on it

### 2. Fork & Branch
```bash
git checkout -b feature/your-feature-name
# or: fix/your-bug-fix, docs/your-doc-update
```

### 3. Development Setup
```bash
make install    # Install all dependencies
make db-up      # Start PostgreSQL and Redis
make db-seed    # Populate with test data
make dev        # Start development servers
```

### 4. Make Changes
- Follow our [Style Guide](docs/STYLE_GUIDE.md)
- Write tests for new features
- Update documentation if needed

### 5. Test
```bash
make test         # All tests (86 tests must pass)
make lint         # Code style checks
make typecheck    # Type checking
```

### 6. Commit
```bash
git add -A
git commit -m "feat: add your feature description"
```

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/):
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation
- `test:` Tests
- `refactor:` Code restructuring
- `chore:` Build, dependencies, config

### 7. Push & Create PR
```bash
git push origin feature/your-feature-name
```
Create a Pull Request on GitHub.

## Pull Request Guidelines

- **Description**: Explain what, why, and how
- **Tests**: Include tests for new functionality
- **Screenshots**: For UI changes
- **Breaking Changes**: Highlight any breaking changes
- **Linked Issue**: Reference the related issue

## Review Process

1. Automated checks (tests, lint, typecheck) must pass
2. At least 1 code review required
3. Address review feedback
4. Squash and merge when approved

## Development Workflow

See [Developer Onboarding](docs/developer-onboarding.md) for detailed setup.

## Questions?

- **Discussions**: GitHub Discussions
- **Issues**: Bug reports and feature requests
- **Email**: dev@betvision.ai
