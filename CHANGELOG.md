# Changelog

All notable changes to `edit-reel` are documented in this file.

## [1.1.1] - 2026-12-30

### Changed
- **GitHub Actions CI**: Enabled `edit-reel --version` and `python -m unittest discover -s tests -v` in `.github/workflows/ci.yml` across Python 3.10, 3.11, and 3.12.
- **Version Metadata**: Bumped package, CLI, and documentation versions to `1.1.1`.

## [1.1.0] - 2026-12-30

### Added
- **CLI Environment Doctor (`--doctor`)**: Validates Python version, `ffmpeg`/`ffprobe`, core Python packages, bundled MediaPipe model, SFX directory, and optional `yt-dlp` / `hyperframes` tooling.
- **SRT Subtitle Export (`--export-srt`)**: Generates UTF-8 `.srt` sidecar subtitle files alongside rendered reels (or during `--plan-only` runs), breaking cues cleanly on punctuation, pauses, word limits, and duration.
- **Plan-Only Mode (`--plan-only`)**: Runs dead-air/stumble cutting, word alignment, and storyboard beat mapping and prints a beat summary table without rendering the final MP4.
- **Version Flag (`--version`)**: Prints `edit-reel 1.1.0` directly from the CLI.
- **3D Pop-Out Speaker Card & Editorial Visuals**: Added `--design {paper,classic-paper,glass}`, `--speaker-style {auto,popout,cutout}`, `--subtitle-style {editorial,bold-stroke}`, and `--no-hook-stamp` alongside trend curve plots (`draw_editorial_trend_curve`), archival Georgia Serif quote sheets (`draw_highlighted_excerpt_sheet`), layered stack plates, benchmark bars, label sliders, and full-canvas 2-column comparison layouts.
- **Automated Unit Tests**: Added `tests/test_v1_1_core.py` covering SRT formatting/export, CLI flags, editorial motion primitives, and storyboard overlap checks.
- **Optional Free Secondary Tools**: Added `yt-dlp` reference downloader (`scripts/download_ref.py`) and `HyperFrames` secondary glass card renderer (`scripts/hyperframes_engine.py`).
- **Descriptive Exports & Summary Files**: Automatically exports titled MP4 filenames plus per-reel and cumulative `*_summary_and_titles.txt` deliverables.

### Improved
- **Script-Guided Forced Alignment**: Tightened acoustic word alignment for mixed-script Latin/Arabic transcripts, broken hyphen/percent fragments, and short merged spans.
- **Transparent Audio Mastering**: Refined the vocal chain (`highpass=f=75,lowpass=f=14000,afftdn=nr=10:nf=-52:tn=1:gs=5`, `-11.5 LUFS`) to reduce room hiss without watery phase artifacts.
- **Trend Curve Badge Layout**: Dynamically sizes corner metric badges to fit both headline numbers and sub-labels with generous horizontal padding.

### Fixed
- **Unlocked Multilingual `--lang` CLI Flag**: Removed the restrictive `choices=["en", "darija", "ary"]` constraint from `scripts/pipeline.py` so any ISO language code (e.g., `es`, `fr`, `de`, `ar`, `zh`, `hi`, `pt`, `ja`, `it`, `ru`, `ko`) works cleanly from the command line.

## [1.0.0] - 2026-10-25

### Added
- Initial stable release of the autonomous local-first short-form video editing pipeline featuring dead-air/stumble cutting, Faster-Whisper forced alignment, MediaPipe person segmentation, the tactile "Paper & Objects" aesthetic, 6-point self-review quality gate, and agent skill packaging for Claude Code, Cursor, Codex, and Google Antigravity.
