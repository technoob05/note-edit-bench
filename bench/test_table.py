"""Metadata-only regression tests; no audio or model runs."""
import contextlib
import io
import json
import unittest
from pathlib import Path
from unittest import mock

import table


class TableInputs(unittest.TestCase):
    def setUp(self):
        self.root = Path("/synthetic")
        self.cases = [dict(name="fixture_" + m, mix=m, kind="fixture", piece=0)
                      for m in ("own", "band", "drums")]
        self.rows = [dict(system="nothing", name=c["name"], mute=0) for c in self.cases]

    @contextlib.contextmanager
    def fixture(self, files):
        cases_path = self.root / "data/cases.json"
        result_paths = [self.root / "results" / name for name in files]
        contents = {cases_path: json.dumps(self.cases)}
        contents.update({path: json.dumps(value) for path, value in zip(result_paths, files.values())})
        with mock.patch.object(table, "D", self.root / "data"), \
             mock.patch.object(table, "R", self.root), \
             mock.patch.object(Path, "glob", return_value=result_paths), \
             mock.patch.object(Path, "read_text", lambda path: contents[path]), \
             mock.patch.object(Path, "write_text") as write, \
             mock.patch.object(table, "boot", return_value=[0, 0]), \
             contextlib.redirect_stdout(io.StringIO()):
            yield write

    def reject(self, files, message):
        with self.fixture(files) as write, self.assertRaisesRegex(ValueError, message):
            try:
                table.main([])
            finally:
                write.assert_not_called()

    def test_manifest_pair_coverage(self):
        # Enumerate every nonempty subset of the three mixes. A full result
        # system for a defective manifest must not bypass the pairing gate.
        original = self.cases[:]
        for bits in range(1, 8):
            with self.subTest(bits=bits):
                self.cases = [c for i, c in enumerate(original) if bits & (1 << i)]
                rows = [dict(system="nothing", name=c["name"], mute=0) for c in self.cases]
                if bits == 7:
                    with self.fixture({"local.json": rows}) as write:
                        table.main([])
                    write.assert_called_once()
                else:
                    self.reject({"local.json": rows}, "incomplete case pair")

    def test_manifest_pair_suffix_and_metadata_must_match(self):
        for field, value in (("piece", 1), ("kind", "other"), ("mix", "own"), ("name", "wrong")):
            with self.subTest(field=field):
                original = self.cases
                self.cases = [*original[:2], dict(original[2], **{field: value})]
                rows = [dict(system="nothing", name=c["name"], mute=0) for c in self.cases]
                try:
                    self.reject({"local.json": rows}, "case pair|mix suffix")
                finally:
                    self.cases = original

    def test_duplicate_case_id(self):
        self.cases.append(dict(self.cases[0]))
        self.reject({"local.json": self.rows}, "duplicate case fixture_own")

    def test_duplicate_result_cannot_replace_a_score(self):
        extra = dict(self.rows[0], mute=99)
        self.reject({"local.json": self.rows, "z_duplicate.json": [extra]}, "duplicate result nothing/fixture_own")

    def test_unknown_case(self):
        self.reject({"local.json": self.rows + [dict(self.rows[0], name="unknown")]}, "unknown case")

    def test_missing_case_and_metric(self):
        self.reject({"local.json": self.rows[:-1]}, "missing 1 case")
        self.rows[0]["up2_spec"] = 2
        self.reject({"local.json": self.rows}, "incomplete up2_spec coverage")

    def test_nonfinite_and_missing_scores(self):
        for value in (float("nan"), float("inf"), "3", True):
            with self.subTest(value=value):
                self.rows[0]["mute"] = value
                self.reject({"local.json": self.rows}, "invalid mute score")
        del self.rows[0]["mute"]
        self.reject({"local.json": self.rows}, "missing mute score")

    def test_no_result_rows_and_wrong_json_shape(self):
        self.reject({"local.json": []}, "no result rows")
        self.reject({"local.json": {"rows": self.rows}}, "expected an array of objects")

    def test_valid_complete_system_without_optional_edit(self):
        with self.fixture({"local.json": self.rows, "table.json": {"previous": "ignored"}}) as write:
            table.main([])
        values = json.loads(write.call_args.args[0])
        self.assertEqual(values, {"nothing|mute|" + m: [0, [0, 0], 1] for m in ("own", "band", "drums")})


if __name__ == "__main__":
    unittest.main()
