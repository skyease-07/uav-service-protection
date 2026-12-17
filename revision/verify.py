"""Extract into a fresh directory, or reanalyse a previously extracted copy."""
from pathlib import Path
import hashlib, os, sys, subprocess, zipfile

HERE = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit('Run with assertions enabled')
mode, directory, *extra = sys.argv[1:]
root = Path(directory).resolve()
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[key] = '1'

def verify(manifest):
    for line in manifest.read_text(encoding='utf-8').splitlines():
        digest, name = line.split('  ', 1)
        assert hashlib.sha256((manifest.parent / name).read_bytes()).hexdigest() == digest, name

def run(folder, *args):
    subprocess.run([sys.executable, '-B', '-X', 'utf8', *args], cwd=folder, check=True)

def compare(folder, scripts, files):
    import pandas as pd
    read = lambda path: pd.read_csv(path, float_precision='round_trip')
    before = {path: read(path) for path in files}
    for script in scripts:
        run(folder, script)
    for path, ref in before.items():
        pd.testing.assert_frame_equal(ref, read(path), check_exact=False, rtol=1e-10, atol=1e-8)
        print('Matched', path.name, len(ref))

if mode == 'extract':
    verify(HERE / 'SHA256SUMS.txt')
    root.mkdir(parents=True, exist_ok=False)
    for line in (HERE / 'SHA256SUMS.txt').read_text().splitlines():
        p = HERE / line.split('  ')[1]
        dest = root / p.stem.split('-')[0]
        with zipfile.ZipFile(p) as z:
            z.extractall(dest)
        verify(dest / ('SHA256SUMS-' + p.stem + '.txt'))
        print('Verified', p.name)
elif mode == 'S2':
    s = root / mode
    compare(s, ['analysis/flights.py','analysis/metrics.py','analysis/summary.py'],
            [s/'results'/(n+'.csv') for n in ['gates','predictions','replay_summary','scenario_shares']])
    run(s, HERE / 'timing_check.py')
elif mode == 'timing':
    import gzip, json
    s = root / 'S2'
    def witnesses():
        with gzip.open(s/'results/timing_issues.jsonl.gz', 'rt', encoding='utf8') as f:
            return [json.loads(line) for line in f]
    archived = witnesses()
    compare(s, ['analysis/timing.py', 'analysis/timing_summary.py'],
            [s/'results'/('timing'+n+'.csv') for n in ('','_batches','_summary','_contrasts')])
    assert len(archived) == 1913 and archived == witnesses(), 'Timing witnesses differ'
    print('Matched', len(archived), 'pair records')
elif mode == 'estimates':
    run(root, HERE / 'estimates.py', root)
elif mode == 'S3':
    import csv
    s = root / mode
    run(s, 'experiment/audit.py', 'results', 'checked')
    for name in ('summary.csv','methods.csv','schedules.csv'):
        def rows(folder):
            with (s/folder/name).open(encoding='utf-8-sig', newline='') as f:
                return list(csv.DictReader(f))
        original = rows('evidence')
        assert original == rows('checked'), name
        print('Matched', name, len(original))
elif mode == 'S4':
    s = root / mode
    compare(s, ['experiment/audit.py','experiment/analyze.py'],
            [s/'evidence'/(n+'.csv') for n in ['runs','summary','paired','stopping']])
elif mode in ('S5','solve'):
    s = root / 'S5'
    d = s / 'step44_statistics_20261217'
    sys.path.insert(0, str(s / 'step43_sensitivity_20261217'))
    import common as c
    b = c.b
    if mode == 'solve':
        for name in extra or [next(iter(b.cases))]:
            rec = b.record(name,c.token)
            flights,net,types = b.load(rec['case'])
            T,_ = b.ss.prepare(flights,net,types)
            initial,failed,_ = b.ss.construct(flights,net,T)
            assert not failed
            for m in c.methods:
                events = []
                plan,z = b.ss.improve(initial,net,T,m,failed,events.append)
                orig = rec['runs'][m]
                assert b.fm.signature(plan) == orig['signature'] and b.weighted(plan) == orig['W']
                assert z['initial_signature'] == rec['runs']['SPC']['signature']
                print(name,m,orig['W'],len(events))
    else:
        e = c.C / 'evidence'
        compare(d,['baseline.py','tables.py','variants.py','resample.py'],
                [d/(n+'.csv') for n in ('baseline','guard','variant_pairs','intervals')] +
                [e/(n+'.csv') for n in ('threshold','replay_scene','variants','variant_guard')])
else:
    raise SystemExit('Use extract, S2, timing, S3, S4, S5, estimates or solve followed by a directory')
print(mode, 'PASS')
