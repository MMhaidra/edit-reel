"""Core unit tests for edit-reel v1.1.0."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from motion_library import paper_objects as V
from scripts.pipeline import VERSION, export_srt_subtitles, format_srt_timestamp
from scripts.storyboard_planner import (
    build_false_needs_storyboard,
    build_tokenomics_storyboard,
)


def _has_nonzero_alpha(img: Image.Image) -> bool:
    alpha = img.getchannel("A")
    extrema = alpha.getextrema()
    return bool(extrema and extrema[1] > 0)


class TestV11Core(unittest.TestCase):
    def test_format_srt_timestamp(self):
        self.assertEqual(format_srt_timestamp(0.0), "00:00:00,000")
        self.assertEqual(format_srt_timestamp(65.432), "00:01:05,432")
        self.assertEqual(format_srt_timestamp(-3.5), "00:00:00,000")

    def test_export_srt_subtitles_en_and_ar(self):
        sample = {
            "words": [
                {"word": "Hello", "start": 0.0, "end": 0.4},
                {"word": "world.", "start": 0.45, "end": 0.9},
                {"word": "مرحبا", "start": 1.8, "end": 2.3},
                {"word": "بكم", "start": 2.35, "end": 2.7},
                {"word": "في", "start": 2.75, "end": 2.95},
                {"word": "edit-reel", "start": 3.0, "end": 3.5},
            ]
        }
        with tempfile.TemporaryDirectory() as tmp:
            t_path = Path(tmp) / "transcript.json"
            s_path = Path(tmp) / "out.srt"
            t_path.write_text(json.dumps(sample, ensure_ascii=False), encoding="utf-8")

            count = export_srt_subtitles(t_path, s_path)
            self.assertEqual(count, 2)

            content = s_path.read_text(encoding="utf-8")
            self.assertIn("1\n00:00:00,000 --> 00:00:00,900\nHello world.", content)
            self.assertIn("2\n00:00:01,800 --> 00:00:03,500\nمرحبا بكم في edit-reel", content)

    def test_pipeline_cli_flags(self):
        ver = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "pipeline.py"), "--version"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn(VERSION, ver.stdout + ver.stderr)

        hlp = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts" / "pipeline.py"), "--help"],
            capture_output=True,
            text=True,
            check=True,
        )
        out = hlp.stdout + hlp.stderr
        for flag in ("--doctor", "--export-srt", "--plan-only"):
            self.assertIn(flag, out)

    def test_editorial_motion_primitives_render(self):
        # 1. Provenance eyebrow
        c1 = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        V.draw_provenance_eyebrow(c1, "Source: Test Study (2026)")
        self.assertTrue(_has_nonzero_alpha(c1))

        # 2. Editorial trend curve
        c2 = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        V.draw_editorial_trend_curve(
            c2,
            title_text="Index Trajectory",
            bench_label="Baseline (1.00x)",
            start_label="JAN",
            end_label="OCT",
            norm_points=[0.8, 0.6, 0.4, 0.25],
            metric_big="-62%",
            metric_sub="-50% WEIGHTED AVG",
            el=2.0,
        )
        self.assertTrue(_has_nonzero_alpha(c2))

        # 3. Archival serif quote excerpt sheet
        c3 = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        V.draw_highlighted_excerpt_sheet(
            c3,
            doc_title="THE COAL QUESTION (1865)",
            text_lines=[
                "Greater efficiency lowers cost",
                "and expands total consumption.",
            ],
            highlights=[("efficiency", 0.5)],
            cur_t=1.2,
            el=1.2,
        )
        self.assertTrue(_has_nonzero_alpha(c3))

        # 4. Full-canvas 2-column compare
        c4 = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        V.draw_full_compare_columns(
            c4,
            left_cfg={
                "header": "Commodity",
                "big_title": "TOKENS",
                "subtitle": "Falling Margin",
                "items": [{"text": "-62% PRICE", "at": 0.2}],
            },
            right_cfg={
                "header": "Bottleneck",
                "top_label": "Smart Routers",
                "mid_label": "Execution",
                "bot_big": "$6.60+",
                "bot_sub": "GPU Term Rental",
            },
            el=2.0,
        )
        self.assertTrue(_has_nonzero_alpha(c4))

    def test_storyboard_planners_valid(self):
        synth_tok = [
            {"word": "Token", "start": 10.0, "end": 10.4},
            {"word": "prices", "start": 10.5, "end": 11.0},
            {"word": "fell", "start": 25.0, "end": 25.4},
            {"word": "router", "start": 50.0, "end": 50.5},
            {"word": "GPU", "start": 75.0, "end": 75.4},
            {"word": "Jevons", "start": 105.0, "end": 105.6},
            {"word": "bottleneck", "start": 130.0, "end": 130.7},
        ]
        synth_fn = [
            {"word": "Marcuse", "start": 12.0, "end": 12.6},
            {"word": "false", "start": 28.0, "end": 28.4},
            {"word": "Brickman", "start": 55.0, "end": 55.6},
            {"word": "Kasser", "start": 85.0, "end": 85.6},
            {"word": "needs", "start": 115.0, "end": 115.5},
        ]
        for cues in (
            build_tokenomics_storyboard(synth_tok, 160.0, lang="en"),
            build_false_needs_storyboard(synth_fn, 140.0, lang="en"),
        ):
            self.assertGreater(len(cues), 0)
            ordered = sorted(cues, key=lambda c: float(c["start_time"]))
            for idx, cue in enumerate(ordered):
                st = float(cue["start_time"])
                et = float(cue["end_time"])
                self.assertLess(st, et)
                if idx > 0:
                    prev_et = float(ordered[idx - 1]["end_time"])
                    self.assertLessEqual(prev_et, st + 1e-6)

    def test_font_fallback_nonexistent(self):
        font = V._load_font_fallback(["/nonexistent/font.ttf"], 24)
        self.assertIsNotNone(font)


if __name__ == "__main__":
    unittest.main()
