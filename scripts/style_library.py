#!/usr/bin/env python3
"""List, inspect, validate, and safely update the knowledge-card style library."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any


SKILL_ROOT = Path(__file__).resolve(strict=True).parents[1]
LIBRARY_DIRECTORY = SKILL_ROOT / "references"
DEFAULT_LIBRARY = LIBRARY_DIRECTORY / "style-library.json"


def resolve_library_path() -> Path:
    """Return the one bundled library path after rejecting symlink escapes."""
    try:
        root = SKILL_ROOT.resolve(strict=True)
        if LIBRARY_DIRECTORY.is_symlink():
            raise ValueError("风格库目录不能是符号链接")
        directory = LIBRARY_DIRECTORY.resolve(strict=True)
        if directory.parent != root:
            raise ValueError("风格库目录必须位于当前 Skill 内")
        if DEFAULT_LIBRARY.is_symlink():
            raise ValueError("风格库文件不能是符号链接")
        library = DEFAULT_LIBRARY.resolve(strict=True)
    except FileNotFoundError as exc:
        raise ValueError("Skill 内置风格库路径不存在") from exc
    if library.parent != directory or not library.is_file():
        raise ValueError("风格库必须是 Skill 内 references 目录中的普通文件")
    return library


def load_library(path: Path) -> list[dict[str, Any]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"风格库不存在：{path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"风格库不是有效 JSON：{exc}") from exc
    if not isinstance(data, list):
        raise ValueError("风格库顶层必须是 JSON 数组")
    return data


def validate_entries(entries: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    seen: dict[str, int] = {}
    for index, item in enumerate(entries, start=1):
        if not isinstance(item, dict):
            errors.append(f"第 {index} 项不是对象")
            continue
        name = item.get("prompt_name")
        prompt = item.get("prompt_content")
        if not isinstance(name, str) or not name.strip():
            errors.append(f"第 {index} 项缺少非空 prompt_name")
        else:
            key = name.strip().casefold()
            if key in seen:
                errors.append(f"风格名重复：{name}（第 {seen[key]}、{index} 项）")
            seen[key] = index
        if not isinstance(prompt, str) or not prompt.strip():
            errors.append(f"第 {index} 项缺少非空 prompt_content")
        analysis = item.get("style_analysis")
        if analysis is not None and not isinstance(analysis, dict):
            errors.append(f"第 {index} 项 style_analysis 必须是对象")
    return errors


def save_library(path: Path, entries: list[dict[str, Any]]) -> None:
    allowed_path = resolve_library_path()
    if path != allowed_path:
        raise ValueError("拒绝写入 Skill 内置风格库之外的路径")
    handle, temp_name = tempfile.mkstemp(prefix="style-library-", suffix=".json", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            json.dump(entries, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
        os.replace(temp_name, path)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise


def find_index(entries: list[dict[str, Any]], name: str) -> int | None:
    key = name.strip().casefold()
    for index, item in enumerate(entries):
        current = item.get("prompt_name")
        if isinstance(current, str) and current.strip().casefold() == key:
            return index
    return None


def parse_analysis(raw: str | None) -> dict[str, Any] | None:
    if raw is None:
        return None
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"--analysis-json 不是有效 JSON：{exc}") from exc
    if not isinstance(value, dict):
        raise ValueError("--analysis-json 顶层必须是对象")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="列出风格名称")
    list_parser.add_argument("--json", action="store_true", help="输出完整 JSON")

    get_parser = subparsers.add_parser("get", help="按名称读取一种风格")
    get_parser.add_argument("name")

    subparsers.add_parser("validate", help="校验风格库结构和重名")

    add_parser = subparsers.add_parser("add", help="追加或明确替换一种风格")
    add_parser.add_argument("--name", required=True)
    add_parser.add_argument("--prompt", required=True)
    add_parser.add_argument("--analysis-json")
    add_parser.add_argument("--replace", action="store_true", help="允许覆盖同名风格")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    try:
        library_path = resolve_library_path()
        entries = load_library(library_path)
        initial_errors = validate_entries(entries)
        if initial_errors:
            raise ValueError("风格库校验失败：\n- " + "\n- ".join(initial_errors))

        if args.command == "list":
            if args.json:
                print(json.dumps(entries, ensure_ascii=False, indent=2))
            else:
                for number, item in enumerate(entries, start=1):
                    print(f"{number}. {item['prompt_name']}")
                print(f"共 {len(entries)} 种风格")
            return 0

        if args.command == "get":
            index = find_index(entries, args.name)
            if index is None:
                print(f"未找到风格：{args.name}", file=sys.stderr)
                return 2
            print(json.dumps(entries[index], ensure_ascii=False, indent=2))
            return 0

        if args.command == "validate":
            print(f"校验通过：{len(entries)} 种风格，名称无重复，字段有效")
            return 0

        if args.command == "add":
            name = args.name.strip()
            prompt = args.prompt.strip()
            if not name or not prompt:
                raise ValueError("--name 和 --prompt 不能为空")
            entry: dict[str, Any] = {
                "prompt_name": name,
                "prompt_content": prompt,
            }
            analysis = parse_analysis(args.analysis_json)
            if analysis is not None:
                entry["style_analysis"] = analysis
            index = find_index(entries, name)
            if index is not None and not args.replace:
                print(f"同名风格已存在：{name}。如需覆盖，请明确使用 --replace。", file=sys.stderr)
                return 3
            if index is None:
                entries.append(entry)
                action = "已新增"
            else:
                entries[index] = entry
                action = "已替换"
            final_errors = validate_entries(entries)
            if final_errors:
                raise ValueError("写入前校验失败：\n- " + "\n- ".join(final_errors))
            save_library(library_path, entries)
            print(f"{action}风格：{name}；当前共 {len(entries)} 种风格")
            return 0

        parser.error("未知命令")
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
