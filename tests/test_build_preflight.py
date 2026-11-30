import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "build_preflight", ROOT / "platform/deployment/build_preflight.py"
)
preflight = importlib.util.module_from_spec(spec)
spec.loader.exec_module(preflight)


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


class BuildPreflightTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(
            (ROOT / "platform/environments/enterprise-reference-build.example.json").read_text()
        )
        self.manifest["tenant_id"] = "11111111-1111-4111-8111-111111111111"
        self.manifest["capacity"].update(id="22222222-2222-4222-8222-222222222222", region="test")
        self.manifest["workspace"]["name"] = "wksp_Zava_EnterpriseReference_Master_Build"
        self.manifest["lakehouse"]["name"] = "test_lakehouse"
        owner = "33333333-3333-4333-8333-333333333333"
        operator = "44444444-4444-4444-8444-444444444444"
        self.manifest.update(owner_id=owner, operator_id=operator, approval_reference="review/1")
        self.manifest["workspace_assignments"] = [
            {"principal_id": owner, "role": "Admin"},
            {"principal_id": operator, "role": "Admin"},
        ]
        self.manifest["capacity_assignments"] = [{"principal_id": operator, "role": "Contributor"}]
        commit = git("rev-parse", "HEAD").decode().strip()
        source = self.manifest["source"]
        source.update(commit=commit, review_reference="review/2")
        for key, path in (("config", "README.md"), ("hierarchy", "contracts/README.md"),
                          ("name_catalog", "platform/README.md")):
            source[key] = {"path": path, "sha256": hashlib.sha256(git("show", f"{commit}:{path}")).hexdigest()}

    def test_valid_and_unresolved_example(self):
        preflight.validate(self.manifest)
        example = json.loads((ROOT / "platform/environments/enterprise-reference-build.example.json").read_text())
        with self.assertRaises(preflight.Invalid):
            preflight.validate(example)

    def test_invalid_assignments_and_targets(self):
        cases = []
        bad = copy.deepcopy(self.manifest)
        bad["workspace_assignments"].append(bad["workspace_assignments"][0])
        cases.append(bad)
        bad = copy.deepcopy(self.manifest)
        bad["workspace_assignments"][1]["role"] = "Viewer"
        cases.append(bad)
        bad = copy.deepcopy(self.manifest)
        bad["capacity_assignments"] = []
        cases.append(bad)
        bad = copy.deepcopy(self.manifest)
        bad["lakehouse"]["name"] = bad["workspace"]["name"].upper()
        cases.append(bad)
        bad = copy.deepcopy(self.manifest)
        bad["capacity"]["id"] = None
        cases.append(bad)
        for bad in cases:
            with self.subTest(bad=bad), self.assertRaises(preflight.Invalid):
                preflight.validate(bad)

    def test_revision_and_artifacts(self):
        for field, value in (("commit", "HEAD"), ("commit", "0" * 40),
                             ("generator_version", "2.0"), ("config_schema", True)):
            bad = copy.deepcopy(self.manifest)
            bad["source"][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(preflight.Invalid):
                preflight.validate(bad)
        for key, field, value in (("config", "sha256", "0" * 64),
                                  ("hierarchy", "path", "../README.md"),
                                  ("name_catalog", "path", "README.md"),
                                  ("config", "path", "contracts")):
            bad = copy.deepcopy(self.manifest)
            bad["source"][key][field] = value
            with self.subTest(key=key, field=field), self.assertRaises(preflight.Invalid):
                preflight.validate(bad)

    def test_defaults_and_unknown_fields(self):
        for key, value in (("seed", True), ("households", 21), ("local_policy_cap", 101)):
            bad = copy.deepcopy(self.manifest)
            bad["fixture"][key] = value
            with self.subTest(key=key), self.assertRaises(preflight.Invalid):
                preflight.validate(bad)
        self.manifest["token"] = "not-allowed"
        with self.assertRaises(preflight.Invalid):
            preflight.validate(self.manifest)

    def test_duplicate_json_key_and_dry_run_block(self):
        with self.assertRaises(preflight.Invalid):
            json.loads('{"tenant_id": 1, "tenant_id": 2}', object_pairs_hook=preflight.pairs)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_text(json.dumps(self.manifest))
            result = subprocess.run(
                ["python3", str(ROOT / "platform/deployment/build_preflight.py"), str(path), "--dry-run"],
                capture_output=True, text=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("live identity", result.stderr)


if __name__ == "__main__":
    unittest.main()
