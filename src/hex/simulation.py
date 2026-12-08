"""Seeded scenario generation and general-bed queue simulation, standard library only."""
import random
from datetime import datetime, timezone
from .reporting import reporting_day
from .care_matching import age_state
from math import exp
from .facility_recommendation import records

def generate_futures(cases, hospitals, settings):
    count, horizon = settings.get('scenario_count', 100), settings.get('horizon_days', 14)
    if type(count) is not int or not 1 <= count <= 500 or type(horizon) is not int or not 1 <= horizon <= 60:
        raise ValueError('scenario_count must be 1..500 and horizon_days 1..60')
    rng = random.Random(settings.get('seed', 42))
    hospitals = records(hospitals)
    dated = [(reporting_day(c['reported_at']), c) for c in cases]
    end = max((day for day, _ in dated), default=None)
    rates = {}
    for hospital in hospitals:
        hid = hospital['hospital_id']
        rows = [(day, c) for day, c in dated if c['hospital_id'] == hid and (end-day).days < 7]
        days = len({day for day, _ in rows})
        if not days and hid not in settings.get('admission_rates', {}):
            raise ValueError(f'{hid} has no reports in the latest seven days. Restore reporting before planning.')
        if days:
            rates[hid] = sum(str(c['admitted']).lower() == 'true' for _, c in rows) / days
    rates.update(settings.get('admission_rates', {}))
    futures = []
    for index in range(count):
        growth, los = rng.uniform(-0.02, 0.12), rng.uniform(4, 8)
        arrivals = [{hid: int(max(0, rng.gauss(rate * exp(growth * day), (rate * exp(growth * day) + 1) ** .5))) for hid, rate in rates.items()} for day in range(horizon)]
        futures.append(dict(scenario_id=index, growth_rate=growth, length_of_stay_days=los, arrivals=arrivals))
    return futures

def simulate(future, statuses, extra_beds=None, transfer_limits=None, *, as_of=None):
    statuses = records(statuses)
    extra_beds, transfer_limits = extra_beds or {}, transfer_limits or {}
    capacity, occupancy = {}, {}
    for status in statuses:
        hid = status['hospital_id']
        staffed, occupied = status['staffed_general_beds'], status['occupied_general_beds']
        if type(staffed) is not int or type(occupied) is not int or not 0 <= occupied <= staffed:
            raise ValueError('Simulation requires valid reported staffed capacity and occupancy')
        capacity[hid] = staffed + extra_beds.get(hid, 0)
        occupancy[hid] = float(occupied)
    now = as_of or datetime.now(timezone.utc)
    receivers = {s["hospital_id"] for s in statuses if s.get("accepting_patients") in (True, 1)
                 and age_state(s.get("reported_at"), now) == "current"}
    backlog = {hid: 0.0 for hid in capacity}
    unmet, transfers, daily = 0.0, 0.0, []
    for arrivals in future['arrivals']:
        demand = {hid: occupancy[hid] * (1 - 1 / future['length_of_stay_days']) + backlog[hid] + arrivals.get(hid, 0) for hid in capacity}
        for sender in sorted(capacity):
            remaining = min(max(0, demand[sender] - capacity[sender]), transfer_limits.get(sender, 0))
            for receiver in sorted(capacity):
                if receiver == sender or receiver not in receivers:
                    continue
                moved = min(remaining, max(0, capacity[receiver] - demand[receiver]))
                demand[sender] -= moved
                demand[receiver] += moved
                remaining -= moved
                transfers += moved
        backlog = {hid: max(0, demand[hid] - capacity[hid]) for hid in capacity}
        occupancy = {hid: min(demand[hid], capacity[hid]) for hid in capacity}
        unmet += sum(backlog.values())
        daily.append(dict(occupancy=dict(occupancy), unmet_demand=dict(backlog)))
    return dict(unmet_bed_days=unmet, transferred_patients=transfers, daily=daily)
