import unittest
from src.hex.strategies import compare_strategies
from src.hex.impact import benchmark


class ImpactTests(unittest.TestCase):
    def test_paired_means_and_zero_baseline(self):
        futures = [dict(arrivals=[{'A': n}], length_of_stay_days=5) for n in (1, 3)]
        status = [dict(hospital_id='A', staffed_general_beds=1, occupied_general_beds=0)]
        limits = [dict(hospital_id='A', max_additional_staffed_beds=1)]
        best = compare_strategies(futures, status, limits, 10)[0]
        self.assertEqual(best['mean_peak'], .5)
        self.assertEqual(best['mean_overload_days'], .5)
        self.assertEqual(best['forecast'][0]['mean_unmet'], .5)
        self.assertEqual(best['reduction_pct'], 50)
        self.assertIsNone(compare_strategies(futures[:1], status, limits, 10)[0]['reduction_pct'])

    def test_navigation_is_repeatable_and_can_abstain(self):
        now = '2026-01-01T00:00:00Z'
        hospitals = [dict(hospital_id=f'HOSP-0{i}', name=str(i), zone_id='ZONE-03',
                          staffed_general_beds=5, occupied_general_beds=1,
                          accepting_patients=i == 2, reported_at=now,
                          services=['general','respiratory']) for i in (1, 2, 3)]
        result = benchmark(hospitals, now)
        self.assertEqual(result, benchmark(list(reversed(hospitals)), now))
        self.assertGreater(result['redirected'], 0)
        self.assertGreater(result['extra_km'], 0)
        expired = benchmark(hospitals, '2026-01-02T00:00:00Z')
        self.assertEqual(expired['unmatched'], expired['total'])
        self.assertIsNone(expired['extra_km'])
