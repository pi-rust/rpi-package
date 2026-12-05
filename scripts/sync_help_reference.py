#!/usr/bin/env python3
"""Refresh rpi-help's offline reference corpus from public upstream Git refs."""

import argparse
from io import BytesIO
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "packages/rpi-help/skills/rpi-help/references"
REPOSITORIES = ("pi-rust", "rpi-extension", "rpi-package", "rpi-plugins", "rpi-work", "rpi-skills")
COMMON = {"LICENSE", "NOTICE", "CHANGELOG.md", "CONTRIBUTING.md", "ROADMAP.md"}


def git(checkout, *arguments):
    return subprocess.check_output(["git", "-C", str(checkout), *arguments])


def source_url(checkout, name):
    origin = git(checkout, "remote", "get-url", "origin").decode().strip()
    match = re.fullmatch(r"(?:https://github\.com/|ssh://git@github\.com/|git@github\.com:)([\w.-]+)/([\w.-]+?)(?:\.git)?/?", origin)
    if not match or match[2] != name or (name != "pi-rust" and match[1] != "pi-rust"):
        raise ValueError(f"{checkout} does not have the expected GitHub origin for {name}")
    return f"https://github.com/{match[1]}/{name}"


def include(repo, path):
    parts = path.parts
    filename = path.name
    if len(parts) == 1:
        return filename in COMMON or (filename.startswith("README") and path.suffix == ".md")
    if parts[0] == "docs":
        return path.suffix == ".md"
    if repo == "pi-rust":
        return (parts[0] == "crates" and len(parts) == 3 and filename == "README.md") or parts[:2] == (".rpi", "skills")
    if repo == "rpi-extension":
        return parts[0] in {"catalog", "skills"} or (
            parts[0] == "packages" and len(parts) == 3 and (path.suffix == ".md" or filename in COMMON)
        )
    if repo == "rpi-package":
        return parts[0] == "packages" and parts[1] != "rpi-help" and (
            filename in {"rpi-package.json", "rpi-package.catalog.json", "extensions.lock.json"}
            or (len(parts) >= 4 and parts[2] in {"instructions", "commands"} and path.suffix == ".md")
        )
    if repo == "rpi-plugins":
        return parts[0] in {"plugins", "crates"} and (
            filename in {"plugin.json", "rpi-package.json", "UPSTREAM-LICENSE", "LICENSE"}
            or (path.suffix == ".md" and (len(parts) == 3 or "resources" in parts))
        )
    if repo == "rpi-work":
        return (
            parts[:2] == ("assets", "packages")
            or (parts[0] == "apps" and len(parts) == 3 and filename == "README.md")
            or (parts[:2] == ("examples", "work-plugin") and (path.suffix == ".md" or filename == "plugin.json"))
            or (parts[0] == "crates" and filename == "README.md")
        )
    return parts[0] == "skills" and parts[1] in {"rpi", "rust", "writing"}


def write_lines(path, lines):
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def snapshot(checkout, name, output):
    url = source_url(checkout, name)
    ref = git(checkout, "rev-parse", "origin/main^{commit}").decode().strip()
    tree = git(checkout, "ls-tree", "-r", "-z", ref).decode().split("\0")
    directory = output / name
    directory.mkdir()
    files = {}
    skills = []
    for entry in filter(None, tree):
        metadata, relative = entry.split("\t", 1)
        mode, kind, blob = metadata.split()
        if kind != "blob" or mode not in {"100644", "100755"}:
            continue
        path = PurePosixPath(relative)
        if path.name == "SKILL.md":
            skills.append(relative)
        if include(name, path):
            files[relative] = blob
    if "README.md" not in files:
        raise ValueError(f"missing expected README.md for {name}")
    objects = subprocess.check_output(
        ["git", "-C", str(checkout), "cat-file", "--batch"],
        input=("\n".join(files.values()) + "\n").encode("ascii"),
    )
    with BytesIO(objects) as stream:
        for relative, expected in files.items():
            blob, kind, size = stream.readline().decode("ascii").split()
            data = stream.read(int(size))
            if (blob, kind) != (expected, "blob") or len(data) != int(size) or stream.read(1) != b"\n":
                raise ValueError(f"unexpected git object for {name}/{relative}")
            target = directory / relative
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(data)
    lines = [f"# {name} 参考资料", "", f"- [对应源码提交]({url}/tree/{ref})", f"- [上游发布记录]({url}/releases)", "", "## 离线文件", ""]
    lines.extend(f"- [{path}]({quote(path)})" for path in files)
    remote_skills = sorted(set(skills) - set(files)) if name == "rpi-skills" else []
    if remote_skills:
        lines.extend(["", "## 在线技能", ""])
        lines.extend(f"- [{path}]({url}/blob/{ref}/{quote(path)})" for path in remote_skills)
    write_lines(directory / "INDEX.md", lines)
    return url, ref, len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, default=ROOT.parent, help="parent of the upstream checkouts")
    options = parser.parse_args()
    with TemporaryDirectory(prefix="rpi-help-reference-") as temporary:
        staging = Path(temporary)
        for name in REPOSITORIES:
            checkout = ROOT if name == "rpi-package" else options.workspace / name
            url, ref, count = snapshot(checkout, name, staging)
            print(f"{name} {ref} {count} files")
        upstream = REFERENCES / "upstream"
        if upstream.exists():
            shutil.rmtree(upstream)
        shutil.copytree(staging, upstream)


if __name__ == "__main__":
    main()
