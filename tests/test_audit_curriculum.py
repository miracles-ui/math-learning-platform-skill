"""Behavior tests using synthetic data; no real curriculum or student records."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'math-learning-platform/scripts/audit_curriculum.py'
SPEC = importlib.util.spec_from_file_location('audit_curriculum', SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class CurriculumAuditTests(unittest.TestCase):
    def setUp(self):
        self.curriculum = json.loads((ROOT / 'examples/curriculum.json').read_text(encoding='utf-8'))
        self.sources = json.loads((ROOT / 'examples/sources.json').read_text(encoding='utf-8'))

    def test_shared_concept_counts_once_globally(self):
        report = MODULE.audit(self.curriculum, self.sources)
        self.assertEqual(report['errors'], [])
        self.assertEqual(report['warnings'], [])
        self.assertEqual(report['unique_topic_count'], 2)
        self.assertEqual(report['course_counts'], {'course-a': {'textbook': 2}, 'course-b': {'textbook': 1}})
        self.assertTrue(report['structure_only'])

    def test_duplicate_concept_is_rejected(self):
        self.curriculum['topics'].append(copy.deepcopy(self.curriculum['topics'][0]))
        self.assertTrue(any('duplicate topic IDs' in e for e in MODULE.audit(self.curriculum, self.sources)['errors']))

    def test_unknown_source_is_rejected(self):
        self.curriculum['topics'][0]['mapping']['course-a']['sourceIds'] = ['missing-source']
        self.assertTrue(any('unknown source' in e for e in MODULE.audit(self.curriculum, self.sources)['errors']))

    def test_missing_forward_and_reverse_mappings_are_reported(self):
        self.curriculum['topics'][0]['mapping']['course-a']['sections'] = ['A.2']
        errors = MODULE.audit(self.curriculum, self.sources)['errors']
        self.assertTrue(any('reverse mapping missing' in e for e in errors))
        self.assertTrue(any('forward mapping missing' in e for e in errors))

    def test_unknown_topic_in_coverage_is_rejected(self):
        self.sources['sectionCoverage']['course-a'][0]['topicIds'].append('missing-topic')
        self.assertTrue(any('unknown topic' in e for e in MODULE.audit(self.curriculum, self.sources)['errors']))

    def test_mixed_optional_objective_warns_without_changing_count(self):
        self.curriculum['topics'][0]['mapping']['course-a']['optionalSections'] = ['A.extra']
        report = MODULE.audit(self.curriculum, self.sources)
        self.assertEqual(report['errors'], [])
        self.assertTrue(any('required and optional' in w for w in report['warnings']))
        self.assertEqual(report['unique_topic_count'], 2)

    def test_cli_exit_codes_and_read_only_behavior(self):
        with tempfile.TemporaryDirectory() as folder:
            curriculum = Path(folder) / 'curriculum.json'
            sources = Path(folder) / 'sources.json'
            sources.write_text(json.dumps(self.sources), encoding='utf-8')
            for expected, content in [(0, json.dumps(self.curriculum)), (1, '{"topics": []}'), (2, '{')]:
                curriculum.write_text(content, encoding='utf-8')
                before = (curriculum.read_bytes(), sources.read_bytes())
                run = subprocess.run([sys.executable, str(SCRIPT), '--curriculum', str(curriculum), '--sources', str(sources)], capture_output=True, text=True)
                self.assertEqual(run.returncode, expected, run.stderr)
                self.assertEqual(before, (curriculum.read_bytes(), sources.read_bytes()))
                payload = json.loads(run.stderr if expected == 2 else run.stdout)
                self.assertIn('input_error' if expected == 2 else 'structure_only', payload)


if __name__ == '__main__':
    unittest.main()
