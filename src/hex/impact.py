"""Exhaustive, equally weighted demo requests. No patient searches are used."""
from statistics import mean
from .care_matching import SPECIALTIES, RESOURCES, match_care


def benchmark(hospitals, now):
    requests = [(['cough'], None, []), (['stomach_pain'], None, [])]
    requests.extend(([], s, []) for s in sorted(SPECIALTIES))
    requests.extend(([], None, [r]) for r in sorted(RESOURCES))
    total = nearest = matched = redirected = 0
    extra = []
    for zone in sorted({h['zone_id'] for h in hospitals}):
        for tags, specialty, resources in requests:
            needs = dict(symptom_tags=tags, requested_specialty=specialty,
                         requested_resources=resources, emergency=False, clarification=None)
            result = match_care(needs, zone, hospitals, now)
            options = result['alternatives']
            if any(h['distance_km'] is None for h in options):
                continue
            closest = min(options, key=lambda h: (h['distance_km'], h['hospital_id']))
            total += 1
            nearest += int(closest['eligible'])
            chosen = result['suggested_facility']
            if chosen and chosen['eligible']:
                matched += 1
                redirected += int(not closest['eligible'])
                extra.append(chosen['distance_km'] - closest['distance_km'])
    return dict(total=total, nearest=nearest, matched=matched, redirected=redirected,
                unmatched=total-matched, extra_km=mean(extra) if extra else None)
