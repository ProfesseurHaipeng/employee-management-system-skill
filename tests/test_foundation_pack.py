from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "build-employee-management-systems" / "scripts"


class FoundationPackTests(unittest.TestCase):
    def run_script(self, name: str, *args: object) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPTS / name), *(str(arg) for arg in args)],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )

    def generate(self, target: Path, *args: object) -> None:
        result = self.run_script("generate_foundation_pack.py", target, *args)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_default_pack_passes_validation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "pack"
            self.generate(target, "--name", "People Operations", "--timezone", "Asia/Shanghai")
            checked = self.run_script("validate_foundation_pack.py", target, "--json")
            self.assertEqual(checked.returncode, 0, checked.stdout)
            report = json.loads(checked.stdout)
            self.assertEqual(report["status"], "pass")
            self.assertEqual(report["summary"]["modules"], 9)
            self.assertGreaterEqual(report["summary"]["permission_rules"], 20)
            self.assertGreaterEqual(report["summary"]["audit_events"], 10)
            self.assertEqual(report["summary"]["experience_workflows"], 6)

    def test_openai_pack_uses_human_review_and_no_storage(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "pack"
            self.generate(target, "--tenant-mode", "multi", "--ai-provider", "openai")
            blueprint = json.loads((target / "system-blueprint.json").read_text(encoding="utf-8"))
            self.assertTrue(blueprint["ai"]["enabled"])
            self.assertFalse(blueprint["ai"]["store"])
            self.assertTrue(blueprint["ai"]["human_review_required"])
            self.assertTrue(blueprint["ai"]["ordinary_authorization_required"])
            checked = self.run_script("validate_foundation_pack.py", target)
            self.assertEqual(checked.returncode, 0, checked.stdout)

    def test_refuses_nonempty_output_without_force(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "pack"
            target.mkdir()
            marker = target / "keep.txt"
            marker.write_text("preserve", encoding="utf-8")
            generated = self.run_script("generate_foundation_pack.py", target)
            self.assertNotEqual(generated.returncode, 0)
            self.assertEqual(marker.read_text(encoding="utf-8"), "preserve")

    def test_validator_rejects_missing_module_and_wildcard_permission(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "pack"
            self.generate(target)
            blueprint_path = target / "system-blueprint.json"
            blueprint = json.loads(blueprint_path.read_text(encoding="utf-8"))
            blueprint["modules"] = [item for item in blueprint["modules"] if item["id"] != "authorization"]
            blueprint_path.write_text(json.dumps(blueprint), encoding="utf-8")

            matrix_path = target / "permissions-matrix.csv"
            with matrix_path.open(encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            rows[0]["data_scope"] = "*"
            with matrix_path.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)

            checked = self.run_script("validate_foundation_pack.py", target, "--json")
            self.assertEqual(checked.returncode, 1, checked.stdout)
            codes = {item["code"] for item in json.loads(checked.stdout)["findings"]}
            self.assertIn("MODULE_MISSING", codes)
            self.assertIn("PERMISSION_WILDCARD", codes)

    def test_validator_rejects_embedded_secret(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "pack"
            self.generate(target, "--ai-provider", "custom")
            blueprint_path = target / "system-blueprint.json"
            blueprint = json.loads(blueprint_path.read_text(encoding="utf-8"))
            blueprint["ai"]["credential_value"] = "api_key=abcdefghijklmnop123456"
            blueprint_path.write_text(json.dumps(blueprint), encoding="utf-8")
            checked = self.run_script("validate_foundation_pack.py", target, "--json")
            self.assertEqual(checked.returncode, 1, checked.stdout)
            self.assertIn("SECRET_DETECTED", {item["code"] for item in json.loads(checked.stdout)["findings"]})

    def test_validator_rejects_missing_critical_product_flow(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "pack"
            self.generate(target)
            blueprint_path = target / "system-blueprint.json"
            blueprint = json.loads(blueprint_path.read_text(encoding="utf-8"))
            del blueprint["experience_contract"]["critical_workflows"]["leave_request_and_decision"]
            blueprint_path.write_text(json.dumps(blueprint), encoding="utf-8")
            checked = self.run_script("validate_foundation_pack.py", target, "--json")
            self.assertEqual(checked.returncode, 1, checked.stdout)
            self.assertIn("EXPERIENCE_WORKFLOW_MISSING", {item["code"] for item in json.loads(checked.stdout)["findings"]})


if __name__ == "__main__":
    unittest.main()
