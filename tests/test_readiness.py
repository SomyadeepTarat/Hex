import unittest
from datetime import datetime, timezone, timedelta
from src.hex.simulation import simulate
from src.hex.ml import forecast_cases
from src.hex.detection import detect_surge


class ReadinessTests(unittest.TestCase):
    def test_receiver_requires_current_acceptance(self):
        now = datetime.now(timezone.utc)
        a = dict(hospital_id='A', staffed_general_beds=1, occupied_general_beds=0)
        future = dict(length_of_stay_days=5, arrivals=[{'A': 2}])
        for accepts, age, expected in [(True, 0, 1), (False, 0, 0), (True, 901, 0), (None, 0, 0)]:
            b = dict(a, hospital_id='B', accepting_patients=accepts,
                     reported_at=(now - timedelta(seconds=age)).isoformat())
            result = simulate(future, [a, b], transfer_limits={'A': 1})
            self.assertEqual(result['transferred_patients'], expected)

    def test_missing_days_withhold_prediction(self):
        cases = [dict(hospital_id='A', reported_at='2026-01-01T20:00:00Z',
                      admitted=False, symptoms='cough')]
        info, rates = forecast_cases(cases, [dict(hospital_id='A')])
        self.assertEqual(rates, {})
        self.assertEqual(info['observed_days'], {'A': 1})
        self.assertEqual(detect_surge(cases)['daily_counts'][-1]['date'], '2026-01-02')

    def test_indian_demo_feed_contract(self):
        import csv
        from pathlib import Path
        from src.hex.reporting import reporting_day
        from scripts.generate_demo_data import generate

        context, feeds = generate()
        root = Path(__file__).resolve().parents[1]
        ids = {h['hospital_id'] for h in context['hospitals']}
        for h in context['hospitals']:
            for kind in ('general', 'icu'):
                self.assertTrue(0 <= h[f'occupied_{kind}_beds'] <= h[f'{kind}_beds'])
        for mode, generated in feeds.items():
            with (root / f'data/synthetic/generated/cases_{mode}.csv').open() as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows, [{k: str(v) for k, v in row.items()} for row in generated])
            self.assertEqual(set(rows[0]), {'case_id', 'reported_at', 'hospital_id', 'zone_id',
                                           'age_band', 'symptoms', 'severity', 'admitted'})
            self.assertEqual(len({r['case_id'] for r in rows}), len(rows))
            self.assertTrue(all(r['case_id'].startswith('SYN-') for r in rows))
            self.assertEqual({r['hospital_id'] for r in rows}, ids)
            for hid in ids:
                days = {reporting_day(r['reported_at']) for r in rows if r['hospital_id'] == hid}
                self.assertEqual(len(days), 28)
                self.assertEqual((max(days) - min(days)).days, 27)

    def test_observed_zero_and_missing_are_distinct(self):
        from src.hex.simulation import generate_futures
        hospitals = [dict(hospital_id='A')]
        cases = [dict(hospital_id='A', reported_at=f'2026-01-0{i}T10:00:00Z',
                      symptoms='cough', admitted=False) for i in range(1, 8)]
        self.assertIn('A', forecast_cases(cases, hospitals)[1])
        self.assertNotIn('A', forecast_cases(cases[1:], hospitals)[1])
        with self.assertRaisesRegex(ValueError, 'no reports'):
            generate_futures([], hospitals, {})

    def test_network_alert_requires_each_hospital(self):
        from scripts.generate_demo_data import generate
        _, feeds = generate()
        cases = feeds['surge']
        partial = [c for c in cases if c['hospital_id'] != 'HOSP-01']
        result = detect_surge(partial, hospital_ids={'HOSP-01', 'HOSP-02', 'HOSP-03'})
        self.assertFalse(result['sufficient_history'])
        self.assertFalse(result['alert'])
