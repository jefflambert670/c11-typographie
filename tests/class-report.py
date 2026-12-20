"""Exercise the real PDF reader and aggregation, with fictional reports only."""
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'outils/bilan-classe'))
from analyse import Entry, ReportError, aggregate, markdown, parse_report


class ClassReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = parse_report(Path('/tmp/c11-rapport-abreviations.pdf').read_bytes())

    def test_real_pdf_and_counts(self):
        result = aggregate([self.report])
        first = result['questions'][0]
        self.assertEqual((first['question'], first['JA'], first['essais']), ('E1', 1, 2))
        self.assertEqual(sum(q['J'] for q in result['questions']), 6)
        self.assertEqual(sum(q['JA'] for q in result['questions']), 4)
        self.assertEqual(sum(q['AR'] for q in result['questions']), 1)
        self.assertEqual(sum(q['NE'] for q in result['questions']), 51)
        self.assertEqual(len(result['questions']), 62)

    def test_latest_export_and_duplicates(self):
        updated = replace(self.report, date=self.report.date + timedelta(seconds=2), rows=dict(self.report.rows))
        updated.rows['E1'] = Entry('J', 3, 0, 1)
        result = aggregate([updated, self.report, self.report])
        self.assertEqual((result['rapports'], result['doublons']), (1, 2))
        self.assertEqual(result['questions'][0]['J'], 1)

    def test_same_time_conflict(self):
        conflict = replace(self.report, rows=dict(self.report.rows))
        conflict.rows['E1'] = Entry('J', 3, 0, 1)
        with self.assertRaises(ReportError):
            aggregate([self.report, conflict])

    def test_no_identifiers_in_output(self):
        report = replace(self.report, dossier='SENTINELLE_IDENTIFIANTE')
        text = markdown(aggregate([report]))
        self.assertNotIn(report.dossier, text)
        self.assertNotIn('Élève fictif', text)
        self.assertNotIn(str(report.date), text)
        self.assertIn('s.o.', text)  # Unattempted questions never get a zero success rate.

    def test_invalid_pdf_safe_message(self):
        with self.assertRaises(ReportError) as raised:
            parse_report(b'%PDF- identite_a_ne_pas_afficher')
        self.assertNotIn('identite_a_ne_pas_afficher', str(raised.exception))


if __name__ == '__main__':
    unittest.main()
