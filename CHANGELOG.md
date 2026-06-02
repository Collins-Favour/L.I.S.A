# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [2.0.0] - 2026-06-02

### Added
- Complete rewrite with modular architecture
- Session management and conversation history
- Comprehensive logging system
- Test suite with 4 core tests
- Desktop GUI with PyQt5
- Voice command documentation
- Production deployment guide

### Changed
- New intent routing system
- Improved female voice priority (4-tier selection)
- Non-blocking TTS with queue-based architecture
- Enhanced error handling and recovery

### Removed
- Old monolithic architecture
- Deprecated command handlers

### Fixed
- TTS queue overflow issues
- Wake word false positives
- Microphone feedback loop

---

## [1.5.0] - 2026-05-15

### Added
- Basic weather integration
- News feed support
- App launching system
- Calculator voice commands

### Fixed
- Speech recognition timeout handling
- Voice output stuttering

---

## [1.0.0] - 2026-04-01

### Added
- Initial release
- Wake word detection
- Basic voice commands
- Text-to-speech output

---

## Format Guidelines

When adding new entries:

```markdown
## [VERSION] - YYYY-MM-DD

### Added
- New features with descriptions

### Changed
- Changes in existing functionality

### Deprecated
- Soon-to-be removed features

### Removed
- Removed features

### Fixed
- Bug fixes

### Security
- Security vulnerability fixes
```

---

**Note:** Versions follow [Semantic Versioning](https://semver.org/):
- **MAJOR** version for incompatible API changes
- **MINOR** version for backward-compatible functionality additions
- **PATCH** version for backward-compatible bug fixes
