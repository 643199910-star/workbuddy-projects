#!/usr/bin/env python3
"""仓库自检：语法编译 + 规范检查 + git 状态。标准库实现，无需 pytest。

用法:
    python repo_check.py            # 全量检查
    python repo_check.py --test     # 自检（验证本脚本自身可用）
    python repo_check.py --json     # JSON 输出（供机器消费）
"""
import argparse
import ast
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_DOCS = ["README.md", ".gitignore"]
SKIP_DIRS = {".git", "__pycache__", "_scratch", "node_modules"}


def compile_python_files():
    """编译所有 Python 文件，返回 (ok_count, errors)。"""
    ok, errors = 0, []
    for path in ROOT.rglob("*.py"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        try:
            source = path.read_text(encoding="utf-8")
            ast.parse(source, filename=str(path))
            ok += 1
        except (SyntaxError, UnicodeDecodeError) as exc:
            errors.append(f"{path.relative_to(ROOT)}: {exc}")
    return ok, errors


def check_docs():
    """检查必备文档，返回缺失列表。"""
    return [doc for doc in REQUIRED_DOCS if not (ROOT / doc).exists()]


def check_gitignore():
    """检查 .gitignore 是否排除隐私与大文件。"""
    gi = ROOT / ".gitignore"
    if not gi.exists():
        return ["缺少 .gitignore"]
    content = gi.read_text(encoding="utf-8")
    needed = [".workbuddy/", "jincheng-photos/", "*.glb"]
    return [item for item in needed if item not in content]


def git_state():
    """返回 git 状态概要。"""
    try:
        branch = subprocess.check_output(
            ["git", "branch", "--show-current"], cwd=ROOT,
            stderr=subprocess.DEVNULL, text=True
        ).strip()
        status = subprocess.check_output(
            ["git", "status", "--porcelain"], cwd=ROOT,
            stderr=subprocess.DEVNULL, text=True
        ).strip()
        return {"branch": branch, "clean": not status, "changes": len(status.splitlines())}
    except (subprocess.CalledProcessError, FileNotFoundError):
        return {"branch": None, "clean": None, "changes": None}


def run_checks():
    py_ok, py_errors = compile_python_files()
    missing_docs = check_docs()
    gi_missing = check_gitignore()
    gstate = git_state()
    passed = not py_errors and not missing_docs and not gi_missing
    return {
        "passed": passed,
        "python_files_ok": py_ok,
        "python_errors": py_errors,
        "missing_docs": missing_docs,
        "gitignore_missing_rules": gi_missing,
        "git": gstate,
    }


def self_test():
    """自检：验证本脚本核心函数可用。"""
    checks = {
        "ROOT 存在": ROOT.exists(),
        "能解析自身": _can_parse(Path(__file__)),
        "run_checks 可调用": isinstance(run_checks(), dict),
        "git_state 结构正确": isinstance(git_state(), dict),
    }
    for name, ok in checks.items():
        print(f"  [{'OK' if ok else 'X'}] {name}")
    return all(checks.values())


def _can_parse(path):
    try:
        ast.parse(path.read_text(encoding="utf-8"))
        return True
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser(description="仓库自检")
    ap.add_argument("--test", action="store_true", help="自检脚本自身")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    args = ap.parse_args()

    if args.test:
        ok = self_test()
        print("自检结果:", "通过" if ok else "失败")
        return 0 if ok else 1

    result = run_checks()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"仓库自检: {ROOT}")
        print(f"  Python 文件语法通过: {result['python_files_ok']}")
        if result["python_errors"]:
            for err in result["python_errors"]:
                print(f"    [X] {err}")
        print(f"  必备文档缺失: {result['missing_docs'] or '无'}")
        print(f"  .gitignore 缺规则: {result['gitignore_missing_rules'] or '无'}")
        g = result["git"]
        print(f"  git 分支: {g['branch']}  干净: {g['clean']}  变更数: {g['changes']}")
        print("结论:", "通过 ✓" if result["passed"] else "有问题 ✗")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
