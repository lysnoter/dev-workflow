"""scripts/build.py 零外部依赖标准库单元测试（聚焦解析边界与门禁不变量）。"""

from __future__ import annotations

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import scripts.build as build


class BuildScriptTest(unittest.TestCase):
    def _run_build(self, root: Path, argv: list[str]) -> tuple[int, str, str]:
        """在隔离临时目录运行 build.main，避免污染真实仓库产物。"""
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            mock.patch.object(build, "ROOT", root),
            mock.patch.object(build, "ATOMS_DIR", root / "atoms"),
            mock.patch.object(build, "FLOWS_DIR", root / "flows"),
            mock.patch.object(build, "DIST_DIR", root / "dist"),
            mock.patch.object(build, "LOCAL_SKILLS_DIR", root / ".agents" / "skills"),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            code = build.main(argv)
        return code, stdout.getvalue(), stderr.getvalue()

    def _seed_minimal_repo(self, root: Path) -> None:
        (root / "atoms").mkdir(parents=True)
        (root / "flows").mkdir(parents=True)
        (root / "atoms" / "base.md").write_text(
            "<!-- atom: base | prevents: 缺少基线护栏 -->\n## Base\n\nRule 1.\n",
            encoding="utf-8",
        )
        (root / "flows" / "demo-dist.yaml").write_text(
            "name: demo-dist\n"
            "description: dist skill\n"
            "disable-model-invocation: true\n"
            "atoms:\n"
            "  - base\n",
            encoding="utf-8",
        )
        (root / "flows" / "demo-local.yaml").write_text(
            "name: demo-local\n"
            "description: local skill\n"
            "scope: local\n"
            "atoms:\n"
            "  - base\n",
            encoding="utf-8",
        )

    def test_build_and_check_sync_including_drift_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_minimal_repo(root)

            code, out, err = self._run_build(root, [])
            self.assertEqual(code, 0, err)
            self.assertIn("built dist/demo-dist/SKILL.md", out)
            self.assertIn("built .agents/skills/demo-local/SKILL.md", out)

            dist_skill = root / "dist" / "demo-dist" / "SKILL.md"
            self.assertIn("disable-model-invocation: true", dist_skill.read_text(encoding="utf-8"))

            code, out, err = self._run_build(root, ["--check"])
            self.assertEqual(code, 0, err)
            self.assertIn("All 2 generated skills are up to date.", out)

            # 手改 dist/ 必须被 --check 拦下
            dist_skill.write_text(dist_skill.read_text(encoding="utf-8") + "hand edit\n", encoding="utf-8")
            code, _, err = self._run_build(root, ["--check"])
            self.assertEqual(code, 1)
            self.assertIn("Out of sync: dist/demo-dist/SKILL.md", err)

    def test_flow_yaml_rejects_invalid_fields_and_mismatched_name(self) -> None:
        cases = [
            ("unknown field", "demo.yaml", "name: demo\ndescription: x\nscop: local\natoms:\n  - base\n"),
            ("duplicate field", "demo.yaml", "name: demo\ndescription: x\ndescription: y\natoms:\n  - base\n"),
            ("must match filename stem", "demo.yaml", "name: other\ndescription: x\natoms:\n  - base\n"),
            ("'scope' must be one of", "demo.yaml", "name: demo\ndescription: x\nscope: global\natoms:\n  - base\n"),
            ("must be 'true' or 'false'", "demo.yaml", "name: demo\ndescription: x\ndisable-model-invocation: yes\natoms:\n  - base\n"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for expected_msg, filename, content in cases:
                with self.subTest(expected_msg=expected_msg):
                    path = Path(tmp) / filename
                    path.write_text(content, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, expected_msg):
                        build.parse_flow_yaml(path)

    def test_unquote_scalar_only_strips_paired_outer_quotes(self) -> None:
        self.assertEqual(build._unquote_scalar('"hello"'), "hello")
        self.assertEqual(build._unquote_scalar("'hello'"), "hello")
        self.assertEqual(build._unquote_scalar('hello "world"'), 'hello "world"')
        self.assertEqual(build._unquote_scalar('a: "x"'), 'a: "x"')

    def test_atom_header_validation_and_unused_atom_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_minimal_repo(root)

            # 孤儿积木应被拦截
            (root / "atoms" / "orphan.md").write_text(
                "<!-- atom: orphan | prevents: 测试孤儿校验 -->\n## Orphan\n",
                encoding="utf-8",
            )
            code, _, err = self._run_build(root, [])
            self.assertEqual(code, 1)
            self.assertIn("Unused atoms: orphan", err)

            # 缺 prevents 元数据头应抛 ValueError
            (root / "atoms" / "orphan.md").write_text("## No Header\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "first line must be"):
                self._run_build(root, [])

            # header id 与文件名不一致应抛 ValueError
            (root / "atoms" / "orphan.md").write_text(
                "<!-- atom: wrong-id | prevents: 测试不一致 -->\n## Wrong\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "does not match filename"):
                self._run_build(root, [])

    def test_orphan_dist_dir_rejected_while_hidden_entries_and_local_symlinks_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_minimal_repo(root)
            code, _, err = self._run_build(root, [])
            self.assertEqual(code, 0, err)

            # 隐藏文件、隐藏目录与 .agents/skills/ 本地软链均不应误报
            (root / "dist" / ".DS_Store").write_bytes(b"junk")
            (root / "dist" / ".hidden-dir").mkdir()
            (root / ".agents" / "skills" / "demo-dist").symlink_to("../../dist/demo-dist")

            code, _, err = self._run_build(root, ["--check"])
            self.assertEqual(code, 0, err)

            # 多余的残留技能目录必须拦截
            (root / "dist" / "stale-skill").mkdir()
            code, _, err = self._run_build(root, ["--check"])
            self.assertEqual(code, 1)
            self.assertIn("Orphan dist dirs: stale-skill", err)


if __name__ == "__main__":
    unittest.main()
