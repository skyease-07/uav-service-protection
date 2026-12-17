from pathlib import Path
from statistics import mean, median
from math import ceil
import csv

base = Path.cwd()
with (base / 'results/gates.csv').open(encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 364 and all(r['status'] == 'ok' for r in rows)
with (base / 'results/timing_check.csv').open('w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['m','m/s','cal','test','model','MAE_s','under','max_under_s'])
    for length in (100,60):
        sample = [r for r in rows if int(r['length']) == length]
        cal = [r for r in sample if r['date'] < '2019-07-15']
        test = [r for r in sample if r['date'] >= '2019-07-15']
        assert len(cal) == 121 and len(test) == 61 and len(set(r['flight'] for r in sample)) == 182
        assert all((r['split'] == 'cal') == (r in cal) for r in sample)
        speeds = sorted(set(float(r['speed']) for r in cal))
        for speed in [None]+speeds:
            errors = {key: [] for key in ('continuous','grid','calibrated','calibrated grid')}
            for r in test:
                v = float(r['speed'])
                if speed and v != speed:
                    continue
                t = length/v
                obs = float(r['t2']) - float(r['t1'])
                q = median((float(a['t2'])-float(a['t1'])) / t for a in cal if float(a['speed'])==v)
                for key, pred in zip(errors, (t, 2*ceil(t/2), t*q, 2*ceil(t*q/2))):
                    errors[key].append(obs-pred)
            for key, e in errors.items():
                result = [length, speed or 'all', sum(not speed or float(a['speed'])==speed for a in cal), len(e), key, round(mean(map(abs,e)),6), sum(x>0 for x in e), round(max(0,max(e)),6)]
                w.writerow(result)
                if not speed or length==100 and key=='grid':
                    print(result)
