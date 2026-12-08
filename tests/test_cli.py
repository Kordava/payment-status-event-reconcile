"""Verify payment-status-event-reconcile through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('replayed and late', {'events': [{'id': 'p1', 'status': 'accepted'}, {'id': 'p2', 'status': 'paid'}, {'id': 'p2', 'status': 'paid'}, {'id': 'p3', 'status': 'accepted'}]}, {'status': 'paid', 'confirmations': 1, 'journal': [{'event': 'p1', 'status': 'accepted', 'effect': 'applied'}, {'event': 'p2', 'status': 'paid', 'effect': 'applied'}, {'event': 'p2', 'status': 'paid', 'effect': 'duplicate'}, {'event': 'p3', 'status': 'accepted', 'effect': 'late'}]}, None), ('another paid ID', {'events': [{'id': 'p1', 'status': 'accepted'}, {'id': 'p2', 'status': 'paid'}, {'id': 'p4', 'status': 'paid'}]}, {'status': 'paid', 'confirmations': 1, 'journal': [{'event': 'p1', 'status': 'accepted', 'effect': 'applied'}, {'event': 'p2', 'status': 'paid', 'effect': 'applied'}, {'event': 'p4', 'status': 'paid', 'effect': 'duplicate'}]}, None), ('event ID collision', {'events': [{'id': 'p1', 'status': 'accepted'}, {'id': 'p2', 'status': 'paid'}, {'id': 'p2', 'status': 'paid'}, {'id': 'p3', 'status': 'accepted'}, {'id': 'p2', 'status': 'accepted'}]}, None, 'conflicting event ID: p2')]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["payment-status-event-reconcile", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
