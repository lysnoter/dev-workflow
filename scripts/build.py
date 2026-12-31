#!/usr/bin/env python3
"""dev-workflow 静态技能装配器（仅依赖 Python 3 标准库，零外部依赖）。

流水线：flows/*.yaml + atoms/*.md ──▶ 元数据校验（含 prevents:） ──▶ dist/<skill>/SKILL.md

用法：
  python3 scripts/build.py          # 装配全部技能到 dist/
  python3 scripts/build.py --check  # 本仓 verify：校验元数据合法性与 dist/ 同步状态
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ATOMS_DIR = ROOT / "atoms"
FLOWS_DIR = ROOT / "flows"
DIST_DIR = ROOT / "dist"
LOCAL_SKILLS_DIR = ROOT / ".agents" / "skills"

# 每个 atoms/*.md 首行必须声明 id 与 prevents（遵循规则可删除元原则）
ATOM_HEADER_RE = re.compile(
    r"^<!--\s*atom:\s*(?P<id>[a-z0-9-]+)\s*\|\s*prevents:\s*(?P<prevents>.+?)\s*-->$"
)
REQUIRED_FLOW_FIELDS = ("name", "description", "atoms")
ALLOWED_FLOW_FIELDS = (
    "name",
    "description",
    "intro",
    "atoms",
    "disable-model-invocation",
    "scope",
)
VALID_SCOPES = ("dist", "local")


@dataclass(frozen=True)
class FlowManifest:
    """解析并校验通过后的单份入口编排清单（对应 flows/*.yaml）。"""

    name: str
    description: str
    atoms: tuple[str, ...]
    intro: str = ""
    disable_model_invocation: bool = False
    scope: str = "dist"
    source_file: str = ""


def _read_block_scalar(lines: list[str], start: int) -> tuple[str, int]:
    """读取 `key: |` 后的多行缩进块（2 空格缩进），返回 (文本, 下一行索引)。"""
    block_lines: list[str] = []
    idx = start
    while idx < len(lines):
        line = lines[idx]
        if line.startswith("  "):
            block_lines.append(line[2:])
            idx += 1
        elif line.strip() == "":
            block_lines.append("")
            idx += 1
        else:
            break
    return "\n".join(block_lines).strip(), idx


def _read_string_list(lines: list[str], start: int) -> tuple[list[str], int]:
    """读取 `key:` 后的 `- item` 列表（忽略空行与注释），返回 (列表, 下一行索引)。"""
    items: list[str] = []
    idx = start
    while idx < len(lines):
        stripped = lines[idx].strip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue
        if stripped.startswith("- "):
            items.append(stripped[2:].strip())
            idx += 1
        else:
            break
    return items, idx


def _parse_optional_bool(raw: object, *, field: str, source_name: str) -> bool:
    """严格解析可选布尔字符串（仅接受 true/false），防止拼写错误静默降级。"""
    if raw is None:
        return False
    if not isinstance(raw, str) or raw.lower() not in ("true", "false"):
        raise ValueError(
            f"{source_name}: '{field}' must be 'true' or 'false', got {raw!r}"
        )
    return raw.lower() == "true"


def _unquote_scalar(value: str) -> str:
    """仅剥离首尾成对引号，避免误截断值内部末尾自带的引号。"""
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
        return value[1:-1]
    return value


def parse_flow_yaml(path: Path) -> FlowManifest:
    """手写解析最小 YAML 子集并校验必填字段（不引入 PyYAML 以守住零外部依赖红线）。"""
    raw_fields: dict[str, object] = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = 0

    while idx < len(lines):
        raw_line = lines[idx]
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            idx += 1
            continue
        if ":" not in raw_line:
            raise ValueError(
                f"{path.name}:{idx + 1}: expected 'key: value', got {raw_line!r}"
            )

        key, rest = (part.strip() for part in raw_line.split(":", 1))
        if key not in ALLOWED_FLOW_FIELDS:
            raise ValueError(
                f"{path.name}:{idx + 1}: unknown field '{key}' "
                f"(allowed: {', '.join(ALLOWED_FLOW_FIELDS)})"
            )
        if key in raw_fields:
            raise ValueError(f"{path.name}:{idx + 1}: duplicate field '{key}'")
        if rest == "|":
            raw_fields[key], idx = _read_block_scalar(lines, idx + 1)
        elif rest == "":
            raw_fields[key], idx = _read_string_list(lines, idx + 1)
        else:
            raw_fields[key] = _unquote_scalar(rest)
            idx += 1

    for field in REQUIRED_FLOW_FIELDS:
        if not raw_fields.get(field):
            raise ValueError(f"{path.name}: missing required field '{field}'")

    name = raw_fields["name"]
    description = raw_fields["description"]
    intro = raw_fields.get("intro", "")
    atom_ids = raw_fields["atoms"]

    if not isinstance(name, str):
        raise ValueError(f"{path.name}: 'name' must be a string")
    if name != path.stem:
        raise ValueError(
            f"{path.name}: 'name' ({name!r}) must match filename stem ({path.stem!r})"
        )
    if not isinstance(description, str):
        raise ValueError(f"{path.name}: 'description' must be a string")
    if not isinstance(intro, str):
        raise ValueError(f"{path.name}: 'intro' must be a string")
    if not isinstance(atom_ids, list):
        raise ValueError(f"{path.name}: 'atoms' must be a list")

    disable_model_invocation = _parse_optional_bool(
        raw_fields.get("disable-model-invocation"),
        field="disable-model-invocation",
        source_name=path.name,
    )

    # scope=local 用于仅当前仓库自举的私有技能，输出到 .agents/skills/ 而不污染对外 dist/
    raw_scope = raw_fields.get("scope", "dist")
    if not isinstance(raw_scope, str) or raw_scope not in VALID_SCOPES:
        raise ValueError(
            f"{path.name}: 'scope' must be one of {VALID_SCOPES}, got {raw_scope!r}"
        )

    return FlowManifest(
        name=name,
        description=description,
        atoms=tuple(str(atom_id) for atom_id in atom_ids),
        intro=intro.strip(),
        disable_model_invocation=disable_model_invocation,
        scope=raw_scope,
        source_file=path.name,
    )


def load_atom(atom_id: str) -> str:
    """加载原子积木并校验 prevents 元数据头、文件名一致性与非空正文，返回正文。"""
    atom_path = ATOMS_DIR / f"{atom_id}.md"
    if not atom_path.is_file():
        raise FileNotFoundError(f"Atom not found: {atom_path}")

    lines = atom_path.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError(f"{atom_path.name}: file is empty")

    match = ATOM_HEADER_RE.match(lines[0].strip())
    if not match:
        raise ValueError(
            f"{atom_path.name}: first line must be "
            f"'<!-- atom: {atom_id} | prevents: ... -->'"
        )
    if match.group("id") != atom_id:
        raise ValueError(
            f"{atom_path.name}: header atom id '{match.group('id')}' "
            f"does not match filename '{atom_id}'"
        )

    body = "\n".join(lines[1:]).strip()
    if not body:
        raise ValueError(f"{atom_path.name}: atom body is empty")
    return body


def _yaml_quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _render_frontmatter(manifest: FlowManifest) -> list[str]:
    """渲染 YAML frontmatter；仅在为真时输出可选开关以保持产物精简兼容。"""
    lines = [
        "---",
        f"name: {manifest.name}",
        f"description: {_yaml_quote(manifest.description)}",
    ]
    if manifest.disable_model_invocation:
        lines.append("disable-model-invocation: true")
    lines.append("---")
    return lines


def render_skill(flow_path: Path) -> tuple[FlowManifest, str]:
    """将 flow 清单与其引用的全部原子积木静态拼接为完整 SKILL.md 文本。"""
    manifest = parse_flow_yaml(flow_path)

    sections: list[str] = [
        *_render_frontmatter(manifest),
        "",
        f"<!-- AUTO-GENERATED by scripts/build.py from flows/{manifest.source_file}. "
        f"Do not edit directly; modify atoms/ or flows/ and re-run build.py. -->",
        "",
        f"# {manifest.name}",
    ]

    if manifest.intro:
        sections.extend(["", manifest.intro])

    for atom_id in manifest.atoms:
        sections.extend(["", "---", "", load_atom(atom_id)])

    return manifest, "\n".join(sections).rstrip() + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build dev-workflow skills.")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Check that generated skills are up to date without writing files.",
    )
    args = parser.parse_args(argv)

    flow_files = sorted(FLOWS_DIR.glob("*.yaml"))
    if not flow_files:
        print("No flow manifests found in flows/", file=sys.stderr)
        return 1

    out_of_sync: list[str] = []
    used_atoms: set[str] = set()
    declared_dist_skills: set[str] = set()
    for flow_path in flow_files:
        manifest, expected_content = render_skill(flow_path)
        used_atoms.update(manifest.atoms)
        if manifest.scope == "dist":
            declared_dist_skills.add(manifest.name)
        expected_bytes = expected_content.encode("utf-8")
        output_root = LOCAL_SKILLS_DIR if manifest.scope == "local" else DIST_DIR
        target = output_root / manifest.name / "SKILL.md"

        if args.check:
            # 逐字节比对（UTF-8 + LF）：同时拦截“源码改动忘重跑构建”和“手改 dist/（含换行符漂移）”
            current_bytes = target.read_bytes() if target.is_file() else None
            if current_bytes != expected_bytes:
                out_of_sync.append(str(target.relative_to(ROOT)))
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(expected_bytes)
            line_count = len(expected_content.splitlines())
            print(f"built {target.relative_to(ROOT)} ({line_count} lines)")

    # 校验全量 atoms/*.md 的 prevents 元数据，并拦截未被任何 flow 引用的孤儿积木
    unused_atoms = sorted({p.stem for p in ATOMS_DIR.glob("*.md")} - used_atoms)
    for atom_id in unused_atoms:
        load_atom(atom_id)

    # 拦截 dist/ 下已从 flows/*.yaml 移除的残留技能目录（忽略普通文件与隐藏目录，不触碰 .agents/skills/ 本地软链）
    actual_dist_dirs = (
        {
            p.name
            for p in DIST_DIR.iterdir()
            if p.is_dir() and not p.name.startswith(".")
        }
        if DIST_DIR.is_dir()
        else set()
    )
    orphan_dist_dirs = sorted(actual_dist_dirs - declared_dist_skills)

    has_error = False
    if unused_atoms:
        print("Unused atoms:", ", ".join(unused_atoms), file=sys.stderr)
        has_error = True

    if orphan_dist_dirs:
        print("Orphan dist dirs:", ", ".join(orphan_dist_dirs), file=sys.stderr)
        has_error = True

    if args.check and out_of_sync:
        print("Out of sync:", ", ".join(out_of_sync), file=sys.stderr)
        has_error = True

    if has_error:
        return 1

    if args.check:
        print(f"All {len(flow_files)} generated skills are up to date.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
