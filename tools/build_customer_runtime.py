from __future__ import annotations

import argparse
import json
import os
import py_compile
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


EXCLUDED_DIRS = {"__pycache__", ".git", "logs", "release", "node_modules", "dist", "build", "ssl"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".log", ".bak"}


def copy_tree_filtered(src: Path, dst: Path) -> None:
    for path in src.rglob("*"):
        rel = path.relative_to(src)
        if any(part in EXCLUDED_DIRS for part in rel.parts):
            continue
        if path.is_file() and path.suffix.lower() not in EXCLUDED_SUFFIXES:
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)


def copy_nginx_runtime(src: Path, dst: Path) -> None:
    dst.mkdir(parents=True, exist_ok=True)
    for name in ("nginx.exe", "start_nginx.bat", "stop_nginx.bat", "reload_nginx.bat"):
        path = src / name
        if path.exists():
            shutil.copy2(path, dst / name)
    copy_tree_filtered(src / "conf", dst / "conf")
    for path in (dst / "conf").rglob("*.txt"):
        path.unlink()
    copy_tree_filtered(src / "html", dst / "html")


def compile_backend(src: Path, dst: Path) -> int:
    count = 0
    for path in src.rglob("*.py"):
        rel = path.relative_to(src)
        if any(part in EXCLUDED_DIRS for part in rel.parts):
            continue
        target = (dst / rel).with_suffix(".pyc")
        target.parent.mkdir(parents=True, exist_ok=True)
        py_compile.compile(str(path), cfile=str(target), doraise=True)
        count += 1

    # Compiled extension modules and non-source runtime resources are required.
    for path in src.rglob("*"):
        rel = path.relative_to(src)
        if any(part in EXCLUDED_DIRS for part in rel.parts) or not path.is_file():
            continue
        if path.suffix.lower() in {".pyd", ".json", ".txt", ".bat", ".dll"}:
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
    return count


def make_zip(root: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in root.rglob("*"):
            if path.is_file():
                archive.write(path, path.relative_to(root).as_posix())


def main() -> int:
    parser = argparse.ArgumentParser(description="Build source-free ITAC customer runtime package")
    parser.add_argument("--root", default=Path(__file__).resolve().parents[1], type=Path)
    parser.add_argument("--output", default=None, type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    output = (args.output or (root / "customer-runtime.zip")).resolve()
    staging = root / "_customer_runtime_stage"
    if staging.exists():
        shutil.rmtree(staging)
    staging.mkdir(parents=True)

    for name in ("startup.bat", "update.bat", "run_backend.bat", "requirements.txt"):
        source = root / name
        if source.exists():
            shutil.copy2(source, staging / name)

    backend_target = staging / "backend"
    compiled_count = compile_backend(root / "backend", backend_target)
    copy_nginx_runtime(root / "nginx", staging / "nginx")
    frontend_dist = root / "frontend" / "dist"
    if frontend_dist.exists():
        deployed_ai = staging / "nginx" / "html" / "ai"
        if deployed_ai.exists():
            shutil.rmtree(deployed_ai)
        copy_tree_filtered(frontend_dist, deployed_ai)
    templates = root / "uploads" / "templates"
    if templates.exists():
        copy_tree_filtered(templates, staging / "uploads" / "templates")
    watchdog = root / "tools" / "ITAC-ServiceWatchdog.ps1"
    if watchdog.exists():
        target = staging / "tools" / watchdog.name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(watchdog, target)

    version = "unknown"
    try:
        version = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"], cwd=root, text=True
        ).strip()
    except Exception:
        pass
    manifest = {
        "package_type": "itac-customer-runtime",
        "version": version,
        "python": f"{sys.version_info.major}.{sys.version_info.minor}",
        "backend_source_included": False,
        "compiled_python_files": compiled_count,
        "database": "customer-host",
    }
    (staging / "runtime.manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (staging / "release").mkdir(parents=True, exist_ok=True)
    (staging / "release" / "version.txt").write_text(
        f"runtime package: {version}\n", encoding="utf-8"
    )

    forbidden = [p for p in staging.rglob("*") if p.is_file() and p.suffix.lower() == ".py"]
    if forbidden:
        raise RuntimeError("runtime package still contains Python source: " + ", ".join(map(str, forbidden)))
    make_zip(staging, output)
    print(json.dumps({"output": str(output), "compiled": compiled_count, "sha256": _sha256(output)}, ensure_ascii=False))
    return 0


def _sha256(path: Path) -> str:
    import hashlib

    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


if __name__ == "__main__":
    raise SystemExit(main())
