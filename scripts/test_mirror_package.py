import json
import os
from pathlib import Path
from subprocess import CompletedProcess
import tempfile
import unittest
from unittest.mock import patch

from mirror_package import Mirror, checksum, release_assets, verify_files


class ReleaseTests(unittest.TestCase):
    tag = "rpi-devflow-v0.1.0"

    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.manifest = {"schema_version": 1, "name": "rpi-devflow", "version": "0.1.0"}
        self.zip = self.root / "rpi-devflow-0.1.0.zip"
        self.zip.write_bytes(b"original")
        self.manifest.update(asset=self.zip.name, bytes=8, sha256=checksum(self.zip))

    def assets(self):
        (self.root / "release.json").write_text(json.dumps(self.manifest))
        return {p.name: {"name": p.name, "state": "uploaded", "size": p.stat().st_size,
                         "digest": f"sha256:{checksum(p)}"} for p in self.root.iterdir()}

    def test_universal_zip_precedes_manifest(self):
        release = {"tag_name": self.tag, "draft": False, "prerelease": False,
                   "assets": list(self.assets().values())}
        assets = release_assets(self.tag, release)
        self.assertEqual(verify_files(self.tag, assets, self.root), [self.zip.name, "release.json"])

    def test_per_target_archives_precede_manifest(self):
        record = {k: self.manifest.pop(k) for k in ("asset", "bytes", "sha256")}
        self.zip.unlink()
        self.manifest["targets"] = {}
        for target in ("aarch64-apple-darwin", "x86_64-pc-windows-msvc"):
            name = f"rpi-devflow-0.1.0-{target}.zip"
            (self.root / name).write_bytes(b"original")
            self.manifest["targets"][target] = dict(record, asset=name)
        order = verify_files(self.tag, self.assets(), self.root)
        self.assertEqual(len(order), 3)
        self.assertEqual(order[-1], "release.json")

    def test_rejects_draft_unverified_assets_and_paths(self):
        release = {"tag_name": self.tag, "draft": False, "prerelease": False,
                   "assets": list(self.assets().values())}
        for change in ({"draft": True}, {"prerelease": True}, {"tag_name": "other-v1.0.1"}):
            with self.assertRaises(ValueError):
                release_assets(self.tag, dict(release, **change))
        for change in ({"digest": None}, {"name": "../malicious.zip"}, {"state": "new"}):
            with self.assertRaises(ValueError):
                release_assets(self.tag, dict(release, assets=[dict(a, **change) for a in release["assets"]]))

    def test_rejects_tampering_and_wrong_tag(self):
        original = self.assets()
        self.zip.write_bytes(b"modified")
        with self.assertRaisesRegex(ValueError, "GitHub"):
            verify_files(self.tag, original, self.root)
        with self.assertRaisesRegex(ValueError, "manifest"):
            verify_files(self.tag, self.assets(), self.root)
        with self.assertRaisesRegex(ValueError, "tag"):
            verify_files("other-v0.1.0", self.assets(), self.root)

    @patch.dict(os.environ, RPI_RUSTFS_BUCKET="test", RPI_RUSTFS_ACCESS_KEY="test",
                RPI_RUSTFS_SECRET_KEY="test", RPI_RUSTFS_ENDPOINT="https://store.test",
                RPI_CDN_BASE_URL="https://cdn.test")
    def exercise_upload(self, stored=None, public=b"original"):
        def run(args, **kwargs):
            if "put-object" in args:
                self.assertIn("--if-none-match", args)
                self.assertIn(f"rpi-package/releases/{self.tag}/{self.zip.name}", args)
                return CompletedProcess(args, int(stored is not None), stderr="PreconditionFailed")
            if "get-object" in args:
                Path(args[-1]).write_bytes(stored)
            else:
                self.assertEqual(args[-1], f"https://cdn.test/rpi-package/releases/{self.tag}/{self.zip.name}")
                Path(args[args.index("--output") + 1]).write_bytes(public)
        with patch("mirror_package.subprocess.run", side_effect=run):
            Mirror().publish(self.tag, self.zip)

    def test_upload_and_repeat(self):
        self.exercise_upload()
        self.exercise_upload(stored=b"original")

    def test_immutable_and_public_readback(self):
        with self.assertRaisesRegex(ValueError, "overwrite"):
            self.exercise_upload(stored=b"different")
        with self.assertRaisesRegex(ValueError, "Public CDN"):
            self.exercise_upload(public=b"damaged")
