#!/usr/bin/env python3
"""Mirror the exact assets of a published Agent Package release to RustFS."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import urlsplit

from build_package import PACKAGE_NAME, VERSION


def checksum(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def validate_tag(tag):
    if not re.fullmatch(rf"{PACKAGE_NAME.pattern}-v{VERSION.pattern}", tag):
        raise ValueError("Expected <package>-v<version>")


def release_assets(tag, release):
    validate_tag(tag)
    if release["tag_name"] != tag or release["draft"] or release["prerelease"]:
        raise ValueError("Expected the published stable release matching the requested tag")
    assets = {}
    for asset in release["assets"]:
        name = asset["name"]
        if (name in assets or asset["state"] != "uploaded" or asset["size"] <= 0
                or not re.fullmatch(r"release\.json|[a-zA-Z0-9][a-zA-Z0-9_.-]*\.zip", name)
                or not re.fullmatch(r"sha256:[a-f0-9]{64}", asset.get("digest") or "")):
            raise ValueError("Unexpected release asset or missing GitHub SHA-256")
        assets[name] = asset
    if "release.json" not in assets or len(assets) < 2:
        raise ValueError("Release needs a manifest and at least one ZIP")
    return assets


def verify_files(tag, assets, root):
    for name, asset in assets.items():
        path = root / name
        if path.stat().st_size != asset["size"] or f"sha256:{checksum(path)}" != asset["digest"]:
            raise ValueError(f"GitHub digest or size mismatch for {name}")
    manifest = json.loads((root / "release.json").read_bytes())
    name, version = manifest["name"], manifest["version"]
    if (manifest["schema_version"] != 1 or not PACKAGE_NAME.fullmatch(name)
            or not VERSION.fullmatch(version) or f"{name}-v{version}" != tag):
        raise ValueError("Package name or version does not match the tag")
    targets = manifest.get("targets", {"": manifest})
    archives = set()
    for target, record in targets.items():
        expected = f"{name}-{version}" + (f"-{target}" if target else "") + ".zip"
        asset = assets.get(expected)
        if (not asset or record["asset"] != expected or record["bytes"] != asset["size"]
                or f"sha256:{record['sha256']}" != asset["digest"]):
            raise ValueError(f"Package manifest does not match {expected}")
        archives.add(expected)
    if archives != set(assets) - {"release.json"}:
        raise ValueError("Package archive set does not match the manifest")
    return sorted(archives) + ["release.json"]


def check_url(url, schemes):
    parsed = urlsplit(url)
    if (parsed.scheme not in schemes or not parsed.hostname or parsed.username is not None
            or any(c.isspace() or c in "\\?#" for c in url)):
        raise ValueError("Invalid storage or CDN URL")
    return url.rstrip("/")


class Mirror:
    def __init__(self):
        endpoint = check_url(os.environ["RPI_RUSTFS_ENDPOINT"], {"https", "http"})
        self.bucket = os.environ["RPI_RUSTFS_BUCKET"]
        self.base = check_url(os.environ.get("RPI_CDN_BASE_URL") or "https://assets.bigfisharc.cn", {"https"})
        self.aws = ["aws", "--endpoint-url", endpoint, "--region", "us-east-1", "s3api"]
        self.env = dict(os.environ, AWS_ACCESS_KEY_ID=os.environ["RPI_RUSTFS_ACCESS_KEY"],
                        AWS_SECRET_ACCESS_KEY=os.environ["RPI_RUSTFS_SECRET_KEY"],
                        AWS_REQUEST_CHECKSUM_CALCULATION="when_required", AWS_EC2_METADATA_DISABLED="true",
                        AWS_PAGER="", AWS_RETRY_MODE="standard", AWS_MAX_ATTEMPTS="6")

    def publish(self, tag, path):
        key = f"rpi-package/releases/{tag}/{path.name}"
        location = ["--bucket", self.bucket, "--key", key]
        digest = checksum(path)
        # Conditional writes keep published versions immutable, even on concurrent runs.
        result = subprocess.run([
            *self.aws, "put-object", *location, "--body", str(path), "--if-none-match", "*",
            "--metadata", f"sha256={digest}", "--cache-control", "public,max-age=31536000,immutable",
            "--content-type", "application/json" if path.name == "release.json" else "application/zip",
        ], env=self.env, capture_output=True, text=True)
        if result.returncode and not re.search(r"PreconditionFailed|\(412\)", result.stderr):
            raise RuntimeError(f"RustFS upload failed for {key}: {result.stderr.strip()}")
        # An existing key is fine only if it contains exactly the same bytes.
        readback = path.parent / "readback"
        if result.returncode:
            subprocess.run([*self.aws, "get-object", *location, str(readback)], env=self.env,
                           stdout=subprocess.DEVNULL, check=True)
            if checksum(readback) != digest:
                raise ValueError(f"Refusing to overwrite a different published object: {key}")
        subprocess.run([
            "curl", "--fail", "--silent", "--show-error", "--location", "--proto", "=https",
            "--proto-redir", "=https", "--retry", "6", "--retry-all-errors", "--connect-timeout", "10",
            "--max-time", "300", "--output", str(readback), f"{self.base}/{key}",
        ], check=True)
        if checksum(readback) != digest:
            raise ValueError(f"Public CDN checksum mismatch for {key}")
        print(f"Verified {key} sha256={digest}", flush=True)


def mirror(repo, tag):
    validate_tag(tag)
    release = json.loads(subprocess.check_output(["gh", "api", f"repos/{repo}/releases/tags/{tag}"]))
    assets = release_assets(tag, release)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        subprocess.run(["gh", "release", "download", tag, "--repo", repo, "--dir", directory], check=True)
        order = verify_files(tag, assets, root)
        destination = Mirror()
        for name in order:
            destination.publish(tag, root / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag")
    options = parser.parse_args()
    mirror(os.environ["GITHUB_REPOSITORY"], options.tag)
