#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Repository and CLI smoke tests for free-lunch-weibo-audit.

Run: python -m unittest discover -s tests -v
Needs Pillow and PyYAML (pip install -r requirements-dev.txt).
"""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image
import yaml

ROOT = Path(__file__).resolve().parents[1]
STD = ROOT / "free-lunch-weibo-audit"
FAST = ROOT / "free-lunch-weibo-audit-fast"
SHARED_REFS = [
    "evidence-sheet.md",
    "ingredient-aliases.md",
    "issues.md",
    "publicity-standards.md",
    "recognition-cases.md",
]
SHARED_SCRIPTS = [
    "evidence_sheet.py",
    "pair_compare.py",
    "weibo_grab.py",
    "weibo_login.py",
]


def read_frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"missing frontmatter: {path}"
    _, fm, _ = text.split("---", 2)
    data = yaml.safe_load(fm)
    assert isinstance(data, dict)
    return data


class FreeLunchRepoTest(unittest.TestCase):
    def test_skill_frontmatter(self):
        for skill_dir in (STD, FAST):
            fm = read_frontmatter(skill_dir / "SKILL.md")
            self.assertEqual(fm.get("name"), skill_dir.name)
            self.assertEqual(fm.get("license"), "MIT")
            description = str(fm.get("description", ""))
            self.assertTrue(description.strip())
            self.assertLessEqual(len(description), 1024)
            compatibility = str(fm.get("compatibility", ""))
            self.assertLessEqual(len(compatibility), 500)

    def test_shared_references_and_scripts_are_identical(self):
        for name in SHARED_REFS:
            a = (STD / "references" / name).read_bytes()
            b = (FAST / "references" / name).read_bytes()
            self.assertEqual(a, b, f"shared reference differs: {name}")
        for name in SHARED_SCRIPTS:
            a = (STD / "scripts" / name).read_bytes()
            b = (FAST / "scripts" / name).read_bytes()
            self.assertEqual(a, b, f"shared script differs: {name}")

    def test_marketplace_manifest(self):
        manifest = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertIn("description", manifest["metadata"])
        skills = manifest["plugins"][0]["skills"]
        self.assertEqual(sorted(skills), ["./free-lunch-weibo-audit", "./free-lunch-weibo-audit-fast"])
        for rel in skills:
            self.assertTrue((ROOT / rel / "SKILL.md").is_file())

    def test_docs_have_no_project_version_strings(self):
        for rel in ("README.md", "README.zh-CN.md", "docs/index.html", ".claude-plugin/marketplace.json"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            with self.subTest(file=rel):
                self.assertNotRegex(text, r"\b(?:v)?\d+\.\d+\.\d+(?:\.\d+)?\b")

    def test_python_syntax_and_no_personal_paths(self):
        for py in list(STD.rglob("*.py")) + list(FAST.rglob("*.py")) + list((ROOT / "tests").rglob("*.py")):
            compile(py.read_text(encoding="utf-8"), str(py), "exec")
        for path in list(STD.rglob("*")) + list(FAST.rglob("*")):
            if path.is_file() and path.suffix in {".py", ".md", ".json"}:
                text = path.read_text(encoding="utf-8", errors="ignore")
                self.assertNotIn("C:\\Users\\", text, f"personal path in {path}")
                self.assertNotRegex(text, r"(?i)\b(api[_-]?key|secret|password)\s*[:=]\s*['\"][^'\"]{8,}")

    def test_help_and_missing_config_are_friendly(self):
        scripts = [
            STD / "scripts" / "evidence_sheet.py",
            STD / "scripts" / "pair_compare.py",
            STD / "scripts" / "weibo_grab.py",
            STD / "scripts" / "weibo_login.py",
            FAST / "scripts" / "audit_pipeline.py",
            FAST / "scripts" / "report_gen.py",
        ]
        for script in scripts:
            result = subprocess.run([sys.executable, str(script), "--help"],
                                    capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, f"{script.name}: {result.stderr}")
            self.assertIn("usage", result.stdout.lower())
        missing = ROOT / "__missing__.json"
        result = subprocess.run(
            [sys.executable, str(STD / "scripts" / "evidence_sheet.py"), str(missing)],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("无法读取配置", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_evidence_sheet_and_pair_compare_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmpd = Path(tmp)
            Image.new("RGB", (600, 400), "white").save(tmpd / "sample.png")
            sheet_cfg = {
                "title": "测试",
                "out": "sheet.jpg",
                "items": [{
                    "image": "sample.png",
                    "label": "样本",
                    "crop": [0.1, 0.1, 0.9, 0.9],
                    "zoom_factor": 1.5,
                }],
                "summary": {"big": "0", "lines": ["合成测试"]},
            }
            cfg = tmpd / "sheet.json"
            cfg.write_text(json.dumps(sheet_cfg, ensure_ascii=False), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(STD / "scripts" / "evidence_sheet.py"), str(cfg), "--out", "custom.jpg"],
                capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertGreater((tmpd / "custom.jpg").stat().st_size, 1000)

            pair_cfg = {
                "title": "对照测试",
                "out": "pair.jpg",
                "rows": [{
                    "image": "sample.png",
                    "label": "样本",
                    "left": [0.0, 0.0, 0.5, 1.0],
                    "right": [0.5, 0.0, 1.0, 1.0],
                }],
            }
            pcfg = tmpd / "pair.json"
            pcfg.write_text(json.dumps(pair_cfg, ensure_ascii=False), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(STD / "scripts" / "pair_compare.py"), str(pcfg)],
                capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertGreater((tmpd / "pair.jpg").stat().st_size, 1000)

    def test_relative_readme_links_exist(self):
        for md in [ROOT / "README.md", ROOT / "README.zh-CN.md", ROOT / "examples" / "README.md"]:
            text = md.read_text(encoding="utf-8")
            in_fence = False
            for line in text.splitlines():
                if line.strip().startswith("```"):
                    in_fence = not in_fence
                    continue
                if in_fence:
                    continue
                for target in re.findall(r"\]\(([^)]+)\)", line):
                    target = target.split("#", 1)[0].strip()
                    if not target or target.startswith(("http://", "https://", "mailto:")):
                        continue
                    self.assertTrue((md.parent / target).exists(), f"{md.name}: broken link {target}")


if __name__ == "__main__":
    unittest.main()