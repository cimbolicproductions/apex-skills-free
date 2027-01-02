"""Archive boundaries and tamper detection matter for distributing agent files."""
import importlib.util
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import tempfile
import unittest
import zipfile

SPEC = importlib.util.spec_from_file_location("bundle", Path(__file__).resolve().parents[1] / "scripts/build_bundle.py")
bundle = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bundle)


def archive(entries):
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as z:
        for name, content in entries:
            z.writestr(name, content)
    return output.getvalue()


class BundleSafety(unittest.TestCase):
    def test_escapes_rejected_on_every_platform(self):
        for name in ("../secret", "a/../../secret", "/absolute", "C:\\absolute", "a\\..\\secret", "a:stream", "a/CON.md", "a/./b", "a//b", "a. /file", "a/file."):
            with self.subTest(name=name), self.assertRaises(ValueError):
                bundle.read_archive(archive([(name, b"x")]))
        # Python's ZIP writer truncates NUL names before serialization.
        with self.assertRaises(ValueError):
            bundle.safe_member("a/\x00b")

    def test_legacy_separator_preserves_bytes(self):
        self.assertEqual(bundle.read_archive(archive([("references\\source.md", b"\xef\xbb\xbfunchanged\r\n")])), {"references/source.md": b"\xef\xbb\xbfunchanged\r\n"})

    def test_case_insensitive_collisions_rejected(self):
        with self.assertRaises(ValueError):
            bundle.read_archive(archive([("SKILL.md", b"a"), ("skill.md", b"b")]))

    def test_symlinks_rejected(self):
        info = zipfile.ZipInfo("link")
        info.create_system = 3
        info.external_attr = (stat.S_IFLNK | 0o777) << 16
        with self.assertRaises(ValueError):
            bundle.read_archive(archive([(info, b"../outside")]))

    def test_source_replacement_rejected(self):
        with self.assertRaisesRegex(ValueError, "digest"):
            bundle.prepare(archive([("MANIFEST.json", b"{}")] ))

    def test_changed_payload_and_unlisted_payload_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            expected = {"plugins/example/payload/SKILL.md": b"original"}
            bundle.write_generated(root, expected)
            (root / "plugins/example/payload/SKILL.md").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "Changed file"):
                bundle.verify_tree(root, expected)
            (root / "plugins/example/payload/SKILL.md").write_bytes(b"original")
            (root / "plugins/example/payload/private.txt").write_bytes(b"unexpected")
            with self.assertRaisesRegex(ValueError, "Unlisted file"):
                bundle.verify_tree(root, expected)

    def test_release_excludes_operational_state_and_is_deterministic(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "package"
            root.mkdir()
            generated = bundle.prepare((bundle.ROOT / bundle.SOURCE_FILE).read_bytes())
            bundle.write_generated(root, generated)
            for name in ("README.md", "START-HERE.md", "LICENSE.md", "LICENSE-NOTICE.md", "licenses/MIT.txt", "licenses/APEX-PERSONAL-COMMERCIAL.md", "AGENTS.md", ".gitignore", ".gitattributes", "scripts/build_bundle.py", "tests/test_bundle_safety.py", "tests/test_prove_its_done.py"):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"public")
            (root / "README.md").write_bytes(b"public")
            (root / ".env").write_bytes(b"private")
            (root / "qa").mkdir()
            (root / "qa/internal.json").write_bytes(b"internal")
            (root / "scripts/private.env").write_bytes(b"private")
            target = root.parent / "release.zip"
            first = bundle.make_zip(root, target)
            self.assertEqual(first, bundle.make_zip(root, target))
            with zipfile.ZipFile(target) as z:
                self.assertIn("apex-skills-free/README.md", z.namelist())
                self.assertNotIn("apex-skills-free/.env", z.namelist())
                self.assertNotIn("apex-skills-free/qa/internal.json", z.namelist())
                self.assertNotIn("apex-skills-free/scripts/private.env", z.namelist())
                self.assertEqual(z.namelist(), sorted(z.namelist()))


class AppCompatibility(unittest.TestCase):
    """The Claude apps refuse skills that break these rules, so the build must too."""

    @classmethod
    def setUpClass(cls):
        cls.generated = bundle.prepare((bundle.ROOT / bundle.SOURCE_FILE).read_bytes())
        cls.provenance = json.loads(cls.generated["PROVENANCE.json"])

    def test_every_skill_meets_app_rules(self):
        skills = [p for p in self.generated if re.fullmatch(r"plugins/[^/]+/skills/[^/]+/SKILL\.md", p)]
        self.assertEqual(len(skills), 75)
        for path in skills:
            with self.subTest(path=path):
                fields = bundle.frontmatter_fields(self.generated[path])
                bundle.validate_skill(fields.get("name"), fields.get("description"), PurePosixPath(path).parent.name)

    def test_metadata_rules_reject_what_the_apps_reject(self):
        too_long = "x" * (bundle.DESCRIPTION_LIMIT + 1)
        for name, description in (("claude-helper", "ok"), ("anthropic-tools", "ok"), ("Bad-Name", "ok"), ("a--b", "ok"), ("-ab", "ok"), ("ab-", "ok"), ("a" * 65, "ok"), ("ok", ""), ("ok", too_long), ("ok", "use <instructions> here")):
            with self.subTest(name=name, description=description[:20]), self.assertRaises(ValueError):
                bundle.validate_skill(name, description, name)
        with self.assertRaises(ValueError):
            bundle.validate_skill("ok", "Fine description.", "payload")
        bundle.validate_skill("ok-name", "Fine description.", "ok-name")

    def test_install_copies_change_only_frontmatter_and_listed_fixes(self):
        originals = {}
        for product in self.provenance["products"]:
            data = self.generated[product["artifactPath"]]
            originals[product["id"]] = bundle.read_archive(data) if product["artifactPath"].endswith(".zip") else {product["filename"]: data}
        changed = 0
        for payload in self.provenance["payloads"]:
            source = originals[payload["productId"]][payload["sourceMember"]]
            installed = self.generated[payload["path"]]
            self.assertEqual(bundle.digest(source), payload["sourceSha256"])
            if payload["change"] == "none":
                self.assertEqual(installed, source, payload["path"])
                continue
            changed += 1
            if payload["change"] == "frontmatter-added":
                self.assertIsNone(bundle.frontmatter_fields(source))
                self.assertEqual(bundle.split_frontmatter(installed)[1], b"\n" + source)
            elif payload["change"] == "install-step-fixed":
                old, new = bundle.CONTENT_FIXES[(payload["productId"], payload["sourceMember"])]
                self.assertEqual(installed, source.replace(old, new))
                self.assertNotIn(b"dangerously-skip-permissions", installed)
            else:
                self.assertEqual(bundle.split_frontmatter(installed)[1], bundle.split_frontmatter(source)[1])
        self.assertEqual(changed, 23)

    def test_no_install_copy_tells_users_to_skip_approvals(self):
        for path, content in self.generated.items():
            if path.startswith(("plugins/", "desktop/")):
                with self.subTest(path=path):
                    self.assertNotIn(b"dangerously-skip-permissions", content)

    def test_desktop_zips_hold_one_skill_folder(self):
        archives = self.provenance["desktopArchives"]
        self.assertEqual(len(archives), 75)
        plugin_paths = {p["id"]: p["pluginPath"] for p in self.provenance["products"]}
        for entry in archives:
            name = entry["skill"]
            with self.subTest(skill=name), zipfile.ZipFile(io.BytesIO(self.generated[entry["path"]])) as z:
                names = z.namelist()
                self.assertEqual(names, sorted(names))
                self.assertTrue(all(n.startswith(name + "/") for n in names))
                self.assertIn(f"{name}/SKILL.md", names)
                self.assertIn(f"{name}/LICENSE", names)
                for info in z.infolist():
                    self.assertEqual(info.compress_type, zipfile.ZIP_STORED)
                    self.assertEqual(info.date_time, bundle.ZIP_DATE)
                    relative = info.filename[len(name) + 1:]
                    installed = self.generated.get(f"{plugin_paths[entry['productId']]}/skills/{name}/{relative}")
                    if installed is None:
                        self.assertEqual(relative, "LICENSE")
                    else:
                        self.assertEqual(z.read(info), installed)

    def test_plugins_use_the_default_skills_folder(self):
        market = json.loads(self.generated[".claude-plugin/marketplace.json"])
        self.assertEqual(len(market["plugins"]), bundle.PRODUCT_COUNT + 1)
        for plugin in market["plugins"]:
            base = plugin["source"].removeprefix("./")
            manifest = json.loads(self.generated[f"{base}/.claude-plugin/plugin.json"])
            self.assertEqual(manifest["name"], plugin["name"])
            self.assertNotIn("skills", manifest)
            self.assertNotIn("—", manifest["description"])
            self.assertTrue(any(p.startswith(f"{base}/skills/") for p in self.generated))

    def test_all_in_one_plugin_copies_installed_skill_bytes(self):
        market = json.loads(self.generated[".claude-plugin/marketplace.json"])
        entry = market["plugins"][-1]
        self.assertEqual(entry["name"], "apex-skills")
        prefix = entry["source"].removeprefix("./") + "/"
        source_skills = {
            path.split("/", 2)[2]: content
            for path, content in self.generated.items()
            if path.startswith("plugins/") and path.split("/", 2)[2].startswith("skills/")
        }
        bundle_skills = {
            path.removeprefix(prefix): content
            for path, content in self.generated.items()
            if path.startswith(prefix + "skills/")
        }
        self.assertEqual(bundle_skills, source_skills)
        self.assertEqual(sum(path.count("/") == 2 and path.endswith("/SKILL.md") for path in bundle_skills), 75)

    def test_each_directory_plugin_has_a_readable_listing_and_license(self):
        market = json.loads(self.generated[".claude-plugin/marketplace.json"])
        for plugin in market["plugins"]:
            base = plugin["source"].removeprefix("./")
            with self.subTest(plugin=plugin["name"]):
                readme = self.generated[f"{base}/README.md"].decode("utf-8")
                prose = re.sub(r"```.*?```", "", readme, flags=re.S)
                self.assertGreaterEqual(len(prose.split()), 40)
                self.assertTrue(self.generated[f"{base}/LICENSE"])
                for link in re.findall(r"\]\(([^)]+)\)", readme):
                    if "://" not in link and not link.startswith("#"):
                        self.assertIn(f"{base}/{link}", self.generated)



class BrandVoiceSafeLaunch(unittest.TestCase):
    """No shipped product copy may tell users to start Claude with permission prompts off."""

    BAD = (b"dangerously-skip-permissions", b"bypasspermissions", b"bypass-permissions", b"bypass permissions")

    def scan(self, label, data, hits, readmes):
        if data[:2] == b"PK":
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for name in z.namelist():
                    self.scan(f"{label}!{name}", z.read(name), hits, readmes)
            return
        for bad in self.BAD:
            if bad in data.lower():
                hits.append(f"{label}: contains {bad.decode()}")
        if label.endswith("brand-voice-engine.zip!README.md"):
            readmes.append(label)
            if b"2. Open Claude Code in your terminal: `claude`" not in data:
                hits.append(f"{label}: safe launch line missing")

    def test_products_and_source_bundle_use_plain_claude_launch(self):
        root = bundle.ROOT
        hits, readmes = [], []
        for path in sorted((root / "products").iterdir()):
            self.scan(f"products/{path.name}", path.read_bytes(), hits, readmes)
        self.scan("source/Apex-Skills-Free-Bundle.zip", (root / bundle.SOURCE_FILE).read_bytes(), hits, readmes)
        self.assertEqual(hits, [])
        self.assertEqual(len(readmes), 2)

    def test_correction_record_keeps_original_hash_as_history(self):
        provenance = json.loads((bundle.ROOT / "PROVENANCE.json").read_text())
        records = [c for c in provenance["sourceCorrections"] if c["product"] == "brand-voice-engine"]
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["originalSha256"], "2f43327f190b9863474bd13be6e2b11c9f8bb31064a22c05164c652c0f570d54")
        current = (bundle.ROOT / "products/brand-voice-engine.zip").read_bytes()
        self.assertEqual(records[0]["correctedSha256"], bundle.digest(current))


if __name__ == "__main__":
    unittest.main()
