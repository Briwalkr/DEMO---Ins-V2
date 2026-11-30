import copy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
from datetime import date

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "synthetic-data" / "generators"))
sys.path.insert(0, str(ROOT / "synthetic-data" / "validation"))

from evidence import retention_evidence
from generate import build_world, main as generate_main
from identity import master_customers
from names import NAME_ROOT, NameCatalog
from storage import write_dataset
from validate import load_dataset, validate_tables
from population import exposure_years, poisson_count


class SharedWorldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((ROOT / "synthetic-data" / "configuration" / "demo.json").read_text())
        cls.config["households"] = 6
        cls.world = build_world(cls.config)

    def test_customer_master_uses_source_evidence_not_alias_names(self):
        rows = [copy.deepcopy(row) for area in ("marketing", "personal-lines", "commercial-lines")
                for row in self.world[f"sources/{area}/customers.jsonl"]]
        for row in rows:
            row["display_name"] = f"Unrelated alias {row['source_customer_id']}"
        result = master_customers(rows, "2026-02-10T07:00:00Z")
        reverse = master_customers(list(reversed(rows)), "2026-02-10T07:00:00Z")
        self.assertEqual(result, reverse)
        mapping = {(r["source_system"], r["source_customer_id"]): r["enterprise_party_id"]
                   for r in result["customer_crosswalk"]}
        self.assertEqual(mapping["MKT_CRM", "MKT_CRM-P00000001"],
                         mapping["PL_PAS", "PL_PAS-P00000001"])
        self.assertEqual(mapping["CL_PAS", "CL_PAS-P00000001"],
                         mapping["PL_PAS", "PL_PAS-P00000001"])
        self.assertNotEqual(mapping["CL_PAS", "CL_PAS-O00000001"],
                            mapping["PL_PAS", "PL_PAS-P00000001"])
        self.assertNotEqual(mapping["MKT_CRM", "MKT_CRM-NAME-CONTROL"],
                            mapping["PL_PAS", "PL_PAS-P00000001"])
        self.assertNotIn(("CL_PAS", "CL_PAS-P00000005"), mapping)
        self.assertEqual(7, len(result["identity_exceptions"]))

    def test_name_dictionaries_have_ten_thousand_distinct_usable_names_each(self):
        catalog = NameCatalog()
        for filename, (names, cumulative) in catalog.pools.items():
            with self.subTest(dictionary=filename):
                self.assertEqual(10_000, len(names))
                self.assertEqual(10_000, len({name.casefold() for name in names}))
                self.assertTrue(all(name and not name.startswith("Demo ") for name in names))
                self.assertTrue(all(a < b for a, b in zip((0, *cumulative), cumulative)))
        self.assertTrue({"Robert", "William"} <= set(catalog.pools["first_names.json"][0]))
        self.assertTrue({"Smith", "Johnson"} <= set(catalog.pools["last_names.json"][0]))

    def test_seeded_nicknames_master_without_changing_party_ids(self):
        sources = {
            source: {r["source_customer_id"]: r for r in self.world[f"sources/{area}/customers.jsonl"]}
            for source, area in (("MKT_CRM", "marketing"), ("PL_PAS", "personal-lines"),
                                 ("CL_PAS", "commercial-lines"))
        }
        catalog = NameCatalog()
        formal_names = set()
        for sequence in (2, 3):
            aliases = {source: rows[f"{source}-P{sequence:08d}"]["display_name"]
                       for source, rows in sources.items()}
            first, surname = aliases["MKT_CRM"].split(" ", 1)
            formal_names.add(first)
            self.assertEqual(3, len(set(aliases.values())))
            expected = {"Robert": {"Robert", "Rob", "Bob"},
                        "William": {"William", "Will", "Bill"}}
            self.assertEqual(expected[first], {value.split(" ", 1)[0] for value in aliases.values()})
            for source in ("PL_PAS", "CL_PAS"):
                alias, alias_surname = aliases[source].split(" ", 1)
                self.assertEqual(surname, alias_surname)
                self.assertIn(alias, catalog.families[first])
            self.assertEqual(aliases, catalog.aliases(self.config["seed"], sequence))
        self.assertEqual({"Robert", "William"}, formal_names)
        changed = build_world({**self.config, "seed": self.config["seed"] + 1})
        table = "sources/marketing/customers.jsonl"
        self.assertNotEqual(self.world[table][1:6], changed[table][1:6])
        for world in (self.world, changed):
            self.assertFalse(any(row["display_name"].startswith("Demo Person ")
                                 for area in ("marketing", "personal-lines", "commercial-lines")
                                 for row in world[f"sources/{area}/customers.jsonl"]))
        def ids(world):
            return {(r["source_system"], r["source_customer_id"]): r["enterprise_party_id"]
                    for r in world["enterprise-reference/customer_crosswalk.jsonl"]}
        self.assertEqual(ids(self.world), ids(changed))

    def test_modified_name_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            catalog = Path(directory) / "names"
            shutil.copytree(NAME_ROOT, catalog)
            (catalog / "first_names.json").write_text("[]")
            with self.assertRaisesRegex(ValueError, "Name dictionary checksum"):
                NameCatalog(catalog)

    def test_replay_scale_and_seed_preserve_fixture_and_identifiers(self):
        self.assertEqual(self.world, build_world(self.config))
        large_config = {**self.config, "households": 10, "commercial_buildings": 7}
        larger = build_world(large_config)
        self.assertEqual(15_000_000_000, sum(
            r["building_value_usd"] for r in larger["commercial-lines/buildings.jsonl"]))
        for name, key in (("enterprise-reference/policies.jsonl", "policy_number"),
                          ("enterprise-reference/master_customer.jsonl", "enterprise_party_id")):
            by_key = {r[key]: r for r in larger[name]}
            for row in self.world[name]:
                self.assertEqual(row, by_key[row[key]])
        changed = build_world({**self.config, "seed": self.config["seed"] + 1})
        original_policies = {r["policy_number"]: r for r in self.world["enterprise-reference/policies.jsonl"]}
        changed_policies = {r["policy_number"]: r for r in changed["enterprise-reference/policies.jsonl"]}
        for number in original_policies.keys() & changed_policies.keys():
            self.assertEqual(original_policies[number]["policy_key"], changed_policies[number]["policy_key"])
            self.assertEqual(original_policies[number]["enterprise_party_id"],
                             changed_policies[number]["enterprise_party_id"])
        self.assertNotEqual(self.world["claims/transactions.jsonl"], changed["claims/transactions.jsonl"])
        validate_tables(larger, large_config)

    def test_temporal_and_outcome_negative_controls(self):
        evidence = retention_evidence(self.world, self.config["as_of_date"])
        self.assertEqual(["REN-00000001", "REN-00000002"], [r["renewal_id"] for r in evidence])
        self.assertEqual(["nonrenewed", "renewed"], [r["renewal_outcome"] for r in evidence])
        self.assertEqual([], retention_evidence(self.world, "2026-03-01"))
        changed = copy.deepcopy(self.world)
        changed["claims/complaints.jsonl"][0]["recorded_at"] = "2026-09-01"
        evidence = retention_evidence(changed, self.config["as_of_date"])
        self.assertNotIn("REN-00000001", [r["renewal_id"] for r in evidence])

    def test_many_evidence_paths_do_not_duplicate_a_renewal(self):
        changed = copy.deepcopy(self.world)
        complaint = {**changed["claims/complaints.jsonl"][0], "complaint_id": "CMP-EXTRA"}
        changed["claims/complaints.jsonl"].append(complaint)
        evidence = retention_evidence(changed, self.config["as_of_date"])
        flagship = [r for r in evidence if r["renewal_id"] == "REN-00000001"]
        self.assertEqual(1, len(flagship))
        self.assertEqual(2, len(flagship[0]["evidence_edges"]))

    def test_shared_adapter_values_and_scenario_controls(self):
        report = validate_tables(self.world, self.config)
        self.assertEqual(6, report["population_summary"]["scenario_claims"])
        self.assertEqual(1, report["eligible_nonrenewal_explanations"])
        marketing = {r["customer_id"]: r for r in self.world["marketing/customer360.jsonl"]}
        self.assertFalse(marketing["MKT_CRM-P00000002"]["email_marketing_allowed"])
        self.assertTrue(marketing["MKT_CRM-P00000001"]["email_marketing_allowed"])
        no_defects = {**self.config, "include_identity_exceptions": False}
        self.assertEqual(0, validate_tables(build_world(no_defects), no_defects)["quarantined_rows"])

    def test_validation_rejects_bad_cross_domain_data(self):
        mutations = (
            ("claims/claims.jsonl", "loss_date", "2025-01-01"),
            ("adapters/actuarial/claims_transactions.csv", "PolicyNumber", "UNRELATED-POLICY"),
            ("enterprise-reference/policies.jsonl", "enterprise_party_id", "UNKNOWN-PARTY"),
            ("marketing/customer360.jsonl", "email_marketing_allowed", False),
        )
        for table, field, value in mutations:
            with self.subTest(table=table):
                changed = copy.deepcopy(self.world)
                changed[table][0][field] = value
                with self.assertRaises((ValueError, KeyError)):
                    validate_tables(changed, self.config)

    def test_invalid_configuration_fails_before_generation(self):
        for key, value in (("households", 0), ("seed", True), ("commercial_buildings", 1),
                           ("flagship_portfolio_value_usd", 100), ("as_of_date", "2026-02-01"),
                           ("include_identity_exceptions", "yes")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                build_world({**self.config, key: value})

    def test_ownership_and_claim_frequency_are_independent_of_fixtures(self):
        config = copy.deepcopy(self.config)
        config["households"] = 20
        profile = config["population_profile"]
        profile["policy_ownership_probability"] = {"HO": 0, "PA": 0, "CP": 0}
        for model in profile["claim_models"].values():
            model["annual_frequency"] = 0
        world = build_world(config)
        self.assertEqual(12, len(world["enterprise-reference/policies.jsonl"]))
        self.assertEqual(6, len(world["claims/claims.jsonl"]))
        self.assertTrue(all(c["cohort"] == "scenario" for c in world["claims/claims.jsonl"]))
        profile["policy_ownership_probability"] = {"HO": 1, "PA": 1, "CP": 1}
        world = build_world(config)
        self.assertEqual(60, len(world["enterprise-reference/policies.jsonl"]))
        self.assertEqual(6, len(world["claims/claims.jsonl"]))
        report = validate_tables(world, config)["population_summary"]
        self.assertEqual(18, report["scenario_policies"])
        self.assertTrue(all(r["observed_background_claims"] == 0 for r in report["by_lob"].values()))

    def test_observation_exposure_and_multiple_claims(self):
        config = copy.deepcopy(self.config)
        config["households"] = 20
        config["population_profile"]["policy_ownership_probability"] = {"HO": 1, "PA": 1, "CP": 1}
        for model in config["population_profile"]["claim_models"].values():
            model["annual_frequency"] = 1
        world = build_world(config)
        report = validate_tables(world, config)["population_summary"]
        days = (date.fromisoformat(config["as_of_date"]) - date.fromisoformat(config["baseline_date"])).days
        for row in report["by_lob"].values():
            self.assertAlmostEqual(14 * days / 365, row["expected_background_claims"], places=7)
        background = [c for c in world["claims/claims.jsonl"] if c["cohort"] == "background"]
        self.assertTrue(background)
        self.assertLess(len({c["policy_number"] for c in background}), 42)
        self.assertTrue(all(c["peril_code"] == "COLLISION" for c in background if "-PA-" in c["policy_number"]))
        rng = Mock()
        rng.expovariate.side_effect = [0.1, 0.2, 2.0]
        self.assertEqual(2, poisson_count(rng, 1))
        policy = {"effective_date": "2026-01-01", "expiration_date": "2027-01-01"}
        self.assertEqual(182 / 365, exposure_years(policy, "2026-07-02"))
        self.assertEqual(1, exposure_years(policy, "2028-01-01"))

    def test_local_policy_limit_is_exact_and_checked_before_population_creation(self):
        config = copy.deepcopy(self.config)
        config["households"] = 50
        config["population_profile"]["policy_ownership_probability"] = {"HO": 1, "PA": 0, "CP": 1}
        for model in config["population_profile"]["claim_models"].values():
            model["annual_frequency"] = 0
        self.assertEqual(100, len(build_world(config)["enterprise-reference/policies.jsonl"]))
        config["households"] = 51
        with patch("generate.master_customers") as master:
            with self.assertRaisesRegex(ValueError, "100 total policies.*Fabric-only"):
                build_world(config)
            master.assert_not_called()
        config["households"] = 101
        config["population_profile"]["policy_ownership_probability"] = {"HO": 0, "PA": 0, "CP": 0}
        with self.assertRaisesRegex(ValueError, "Fabric-only"):
            build_world(config)

    def test_invalid_rates_are_rejected(self):
        for bad in (-0.01, float("nan"), True):
            with self.subTest(rate=bad):
                config = copy.deepcopy(self.config)
                config["population_profile"]["claim_models"]["HO"]["annual_frequency"] = bad
                with self.assertRaisesRegex(ValueError, "frequency"):
                    build_world(config)
        config = copy.deepcopy(self.config)
        config["population_profile"]["policy_ownership_probability"]["PA"] = 1.1
        with self.assertRaisesRegex(ValueError, "probability"):
            build_world(config)

    def test_cli_rejects_large_requests_without_creating_output(self):
        config = copy.deepcopy(self.config)
        config["households"] = 51
        config["population_profile"]["policy_ownership_probability"] = {"HO": 1, "PA": 0, "CP": 1}
        with tempfile.TemporaryDirectory() as directory:
            config_path = Path(directory) / "config.json"
            config_path.write_text(json.dumps(config))
            output = Path(directory) / "must-not-be-created"
            with patch.object(sys, "argv", ["generate.py", "--config", str(config_path),
                                           "--output", str(output)]):
                with self.assertRaisesRegex(ValueError, "100 total policies.*Fabric-only"):
                    generate_main()
            self.assertFalse(output.exists())

    def test_output_inventory_replace_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "dataset"
            write_dataset(output, self.world, self.config, "1.0")
            loaded, config = load_dataset(output)
            validate_tables(loaded, config)
            before = {p.relative_to(output): p.read_bytes() for p in output.rglob("*") if p.is_file()}
            with self.assertRaisesRegex(ValueError, "not empty"):
                write_dataset(output, self.world, self.config, "1.0")
            write_dataset(output, self.world, self.config, "1.0", replace=True)
            after = {p.relative_to(output): p.read_bytes() for p in output.rglob("*") if p.is_file()}
            self.assertEqual(before, after)
            foreign = output / "do-not-overwrite.txt"
            foreign.write_text("unrelated")
            with self.assertRaisesRegex(ValueError, "unexpected"):
                write_dataset(output, self.world, self.config, "1.0", replace=True)
            foreign.unlink()
            path = output / "claims" / "claims.jsonl"
            path.write_text("{}\n")
            with self.assertRaisesRegex(ValueError, "Checksum"):
                load_dataset(output)

    def test_unowned_and_unsafe_output_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "unowned"
            output.mkdir()
            (output / "notes.txt").write_text("keep")
            with self.assertRaisesRegex(ValueError, "no generated dataset manifest"):
                write_dataset(output, self.world, self.config, "1.0", replace=True)
            with self.assertRaisesRegex(ValueError, "Unsafe"):
                write_dataset(Path(directory) / "safe", {"../escape.jsonl": []}, {}, "1.0")


if __name__ == "__main__":
    unittest.main()
