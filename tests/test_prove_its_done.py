"""The added prove-its-done skill must stay a distinct completion gate."""
import importlib.util
import io
import json
from pathlib import Path
import unittest
import zipfile

SPEC = importlib.util.spec_from_file_location("bundle", Path(__file__).resolve().parents[1] / "scripts/build_bundle.py")
bundle = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bundle)

ROOT = bundle.ROOT
SKILL = "plugins/prove-its-done/skills/prove-its-done/SKILL.md"
README = "plugins/prove-its-done/README.md"
REQUIRED_PHRASES = (
    "success measure",
    "one small, reviewable diff",
    "cold-start",
    "hypotheses",
    "Prove at least one check can fail",
    "production",
    "real outcomes",
    "must-fix",
    "should-fix",
    "ok-to-ship",
    "UNVERIFIED",
    "evidence table",
)
SEARCH_PHRASES = (
    "says done but did not test",
    "verify its work",
    "verify changes before commit",
    "false success",
)


class ProveItsDoneSkill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generated = bundle.prepare((ROOT / bundle.SOURCE_FILE).read_bytes())
        cls.skill = cls.generated[SKILL].decode("utf-8")
        cls.readme = cls.generated[README].decode("utf-8")
        cls.provenance = json.loads(cls.generated["PROVENANCE.json"])

    def test_skill_is_registered_as_an_added_mit_product(self):
        products = {p["id"]: p for p in self.provenance["products"]}
        self.assertIn("prove-its-done", products)
        self.assertEqual(products["prove-its-done"]["license"], "MIT")
        self.assertEqual(products["prove-its-done"]["skillNames"], ["prove-its-done"])
        self.assertEqual(self.provenance["extraProducts"], ["prove-its-done"])
        self.assertEqual(self.provenance["sourceProductCount"], 67)
        self.assertEqual(self.provenance["productCount"], 68)
        self.assertEqual(self.provenance["registeredWorkflowCount"], 75)
        self.assertTrue((ROOT / "products/prove-its-done.zip").is_file())
        self.assertIn("desktop/prove-its-done.zip", self.generated)

    def test_skill_encodes_the_completion_gate(self):
        fields = bundle.frontmatter_fields(self.generated[SKILL])
        bundle.validate_skill(fields.get("name"), fields.get("description"), "prove-its-done")
        self.assertEqual(fields.get("name"), "prove-its-done")
        self.assertEqual(fields.get("license"), "MIT")
        for phrase in REQUIRED_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.skill)
        for phrase in SEARCH_PHRASES:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, fields["description"])
        self.assertIn("fail-loud", self.skill)
        self.assertIn("pr-review", self.skill)
        self.assertIn("| Claim | Check run | Output or proof | Status |", self.skill)
        self.assertNotIn("\u2014", self.skill)

    def test_plugin_readme_installs_on_claude_code_codex_and_gemini(self):
        self.assertIn("plain `claude`", self.readme)
        self.assertNotIn("dangerously-skip-permissions", self.readme)
        self.assertNotIn("\u2014", self.readme)
        self.assertIn("/plugin install apex-prove-its-done@apex-skills-free", self.readme)
        self.assertIn("~/.agents/skills/", self.readme)
        self.assertIn("~/.gemini/skills/", self.readme)
        self.assertIn("Codex", self.readme)
        self.assertIn("Gemini CLI", self.readme)
        self.assertGreaterEqual(len(self.readme.split()), 40)

    def test_desktop_zip_and_all_in_one_copy_include_the_skill(self):
        with zipfile.ZipFile(io.BytesIO(self.generated["desktop/prove-its-done.zip"])) as archive:
            names = archive.namelist()
            self.assertIn("prove-its-done/SKILL.md", names)
            self.assertIn("prove-its-done/LICENSE", names)
            self.assertEqual(archive.read("prove-its-done/SKILL.md"), self.generated[SKILL])
        bundled = self.generated["marketplace-bundle/apex-skills/skills/prove-its-done/SKILL.md"]
        self.assertEqual(bundled, self.generated[SKILL])

    def test_original_source_bundle_is_unchanged(self):
        self.assertEqual(bundle.digest((ROOT / bundle.SOURCE_FILE).read_bytes()), bundle.SOURCE_SHA256)
        self.assertEqual(bundle.SOURCE_PRODUCT_COUNT, 67)


if __name__ == "__main__":
    unittest.main()
