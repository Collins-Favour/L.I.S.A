# GitHub Repository Template for LISA

This file documents the recommended GitHub repository setup for LISA.

---

## ✅ Required Files

- ✅ [README.md](README.md) - Main project documentation
- ✅ [LICENSE](LICENSE) - MIT License
- ✅ [CONTRIBUTING.md](CONTRIBUTING.md) - Contribution guidelines
- ✅ [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) - Community standards
- ✅ [.gitignore](.gitignore) - Git ignore patterns
- ✅ [CHANGELOG.md](CHANGELOG.md) - Version history
- ✅ [docs/REPOSITORY_SETUP.md](docs/REPOSITORY_SETUP.md) - Setup instructions

---

## 📝 GitHub Repository Settings

### General Settings

**Repository name:**
```
lisa
```

**Description:**
```
🎤 LISA - Advanced Voice Assistant. Production-grade Python voice assistant with continuous listening, system control, and intelligent intent routing.
```

**Website (optional):**
```
https://yourusername.github.io/lisa
```

**Topics (tags):**
```
voice-assistant python ai voice-recognition tts automation windows
```

---

## 🔒 Access Control

### Who can push?
- Maintainers only by default
- Configure branch protection rules

### Branch Protection Rules

Apply to: `main` branch

Enable:
- ✅ Require pull request reviews before merging
- ✅ Dismiss stale pull request approvals
- ✅ Require branches to be up to date before merging
- ✅ Require status checks to pass before merging
- ✅ Require conversation resolution before merging

---

## 🔄 GitHub Actions Workflows

### Suggested CI/CD Workflows

**`.github/workflows/tests.yml`:**
```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: windows-latest
    strategy:
      matrix:
        python-version: ['3.8', '3.10', '3.12']
    
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest pytest-cov
    - name: Run tests
      run: python -m pytest --cov=lisa tests/
    - name: Run test suite
      run: python NEW_test_suite.py
```

**`.github/workflows/lint.yml`:**
```yaml
name: Linting

on: [push, pull_request]

jobs:
  lint:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install flake8 black pylint
    - name: Format check with black
      run: black --check lisa/
    - name: Lint with flake8
      run: flake8 lisa/ --max-line-length=100
    - name: Lint with pylint
      run: pylint lisa/ --fail-under=7.0
```

---

## 📋 Labels Configuration

Create these labels for issue management:

| Label | Color | Description |
|-------|-------|-------------|
| `bug` | `d73a4a` | Something isn't working |
| `enhancement` | `a2eeef` | New feature or request |
| `documentation` | `0075ca` | Improvements or additions to documentation |
| `good first issue` | `7057ff` | Good for newcomers |
| `help wanted` | `008672` | Extra attention is needed |
| `question` | `d876e3` | Further information is requested |
| `wontfix` | `ffffff` | This will not be worked on |
| `priority-high` | `ff0000` | Urgent/critical |
| `priority-low` | `cccccc` | Low priority |
| `type-ui` | `1d76db` | Related to UI/UX |
| `type-voice` | `ffc700` | Related to voice/audio |
| `type-config` | `ff69b4` | Related to configuration |

---

## 🔗 Links & Resources

### Profile Links
- GitHub: https://github.com/yourusername/lisa
- Website/Docs: (optional)
- Discord/Community: (optional)

### Important Files
- [Repository Setup](docs/REPOSITORY_SETUP.md)
- [Contributing Guide](CONTRIBUTING.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Changelog](CHANGELOG.md)

---

## 📱 Social Media & Badges

### README Badges

```markdown
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://github.com/yourusername/lisa/workflows/Tests/badge.svg)](https://github.com/yourusername/lisa/actions)
[![Linting](https://github.com/yourusername/lisa/workflows/Linting/badge.svg)](https://github.com/yourusername/lisa/actions)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
```

---

## 🚀 Initial GitHub Setup Steps

1. **Create repository** on GitHub
   - Initialize with README, LICENSE, .gitignore
   - Set main as default branch

2. **Add collaborators**
   - Go to Settings → Collaborators → Add people

3. **Configure branch protection**
   - Settings → Branches → Add rule for `main`

4. **Set up labels**
   - Issues → Labels → Create custom labels

5. **Enable features**
   - Issues: Enable
   - Discussions: Enable (optional, for community)
   - Wiki: Disable (documentation in docs/)
   - Projects: Enable (optional, for project management)

6. **Add files**
   - Upload all documentation files
   - Configure GitHub Actions workflows

7. **Configure GitHub Pages** (optional)
   - Settings → Pages → Deploy from `docs/` or `gh-pages` branch

---

## 📚 Additional Resources

- [GitHub Docs](https://docs.github.com)
- [GitHub Community Forum](https://github.community)
- [Best README Template](https://github.com/othneildrew/Best-README-Template)

---

**Version:** 1.0  
**Last Updated:** June 2, 2026
