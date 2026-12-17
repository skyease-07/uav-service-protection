"""Check selected manuscript estimates against the extracted S3-S5 records."""
import csv, json, sys
from pathlib import Path
from statistics import mean
from collections import defaultdict

if not __debug__:
    raise SystemExit('Run with assertions enabled')
root = Path(sys.argv[1]).resolve()
paths = {39:'S3/evidence', 40:'S4/evidence',
         42:'S5/step42_batch_20261216/evidence', 44:'S5/step44_statistics_20261217'}
def load(step, table):
    with (root/paths[step]/(table+'.csv')).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def check(actual, expected, places=3):
    assert abs(actual-expected)<=.500001*10**(-places), (actual,expected)

def avg(rows,key):
    return mean(float(r[key]) for r in rows)

methods = [r for r in load(39,'methods') if r['method'] in ('G','I','M','B','U')]
assert len(methods)==len({(r['seed'],r['buffer_s'],r['method']) for r in methods})==75
assert all(r['status']=='OPTIMAL' and float(r['lower'])==float(r['W']) for r in methods)
summary={r['seed']:r for r in load(39,'summary') if r['buffer_s']=='8'}
assert [[int(summary[s][k]) for k in ('WSR','M','I','U')] for s in ('0','2')]==[[76,8,8,8],[114,94,94,68]]
ex2={(r['method'],r['id']):r for r in load(39,'schedules') if r['buffer_s']=='8' and r['seed']=='0'}
pair=json.loads((root/paths[39]/'witness.json').read_text(encoding='utf8'))['rows']
assert len(pair)==12 and sum(r['delay_sec']*float(ex2['WSR',r['id']]['weight']) for r in pair)==66
assert ex2['I','F008']['layers']=='1111' and ex2['I','F008']['speed']=='metered'
assert [r['layers'] for r in pair if r['id'] in ('F001','F008')]==[[1,1,2,2],[2,2,2,2]]
print('EX2: 75 optimal records; two-flight W=66, schedule I W=8; seed 002 verified')

tr=load(40,'trajectory')
by={}
for m,p50,improved,last in [('UR',26,23,76),('WSR',23,22,73)]:
    rows=[r for r in tr if r['method']==m]
    by[m]={r['seed']:r for r in rows}
    caps=[r for r in rows if r['group']=='cap']
    assert len(rows)==len(by[m])==80 and len(caps)==23 and all(int(r['passes'])==50 for r in caps)
    assert sum(int(r['passes'])==50 for r in rows)==p50
    assert sum(float(r['W50'])>float(r['Wend']) for r in rows)==improved and max(int(r['stop']) for r in rows)==last
    if m=='WSR':
        check(avg(caps,'extra_time'),.272)
        check(avg(rows,'extra_time'),.078)
        check((avg(rows,'D50')-avg(rows,'Dend'))/100,.369)
u,w=by['UR'],by['WSR']
assert u.keys()==w.keys()
for k,expected in [('W50',.751),('Wend',.726)]:
    check(mean(100*(1-float(w[s][k])/float(u[s][k])) for s in u),expected)
check((avg(u.values(),'D50')-avg(w.values(),'D50'))/100,3.458)
print('Stopping: UR/WSR 26/23 ran pass 50; 23/23 capped; reduction 0.751% to 0.726%')

groups=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
for r in load(40,'runs'):
    if r['block']=='wall':
        label={'single_merge':'Merge','layered20':'20 nodes','layered40':'40 nodes'}[r['layout']]
        groups[label+' / '+r['n']][r['seed']][r['method']].append(r)
limits={(r['cell'],r['test']):r for r in load(40,'paired') if r['block']=='wall' and r['reference']=='WSR'}
assert sum(map(len,groups.values()))==70
for cell,m,value,low,high,wtl in [
 ('Merge / 100','M8',204.96,-2091.04,2637.04,(13,0,17)),
 ('20 nodes / 50','M8',65,1.32,146.16,(8,1,1)),('20 nodes / 100','M8',34,-306.80,311,(7,0,3)),
 ('40 nodes / 50','M8',256.92,135.24,388.77,(10,0,0)),('40 nodes / 100','M8',379.16,201.20,587.33,(10,0,0)),
 ('40 nodes / 50','I8',286.92,157.80,421.24,(10,0,0)),('40 nodes / 100','I8',398.96,229.08,607.53,(10,0,0))]:
    diffs=[]; wins=0; ws=[]
    for batch in groups[cell].values():
        a,b=batch['WSR'],batch[m]
        assert len(a)==1 and len(b)==len({r['stream'] for r in b})==5 and len({r['W0'] for r in a+b})==1
        ws.extend(a)
        diffs.append(avg(a,'W')-avg(b,'W'))
        wins+=sum(float(r['W'])<float(a[0]['W']) for r in b)
    assert (sum(x>0 for x in diffs),diffs.count(0),sum(x<0 for x in diffs))==wtl
    check(mean(diffs),value,2)
    for k,v in [('lo',low),('hi',high),('mean_saving',value)]:check(float(limits[cell,m][k]),v,2)
    if cell.startswith('40') and m=='M8':
        large=cell.endswith('100')
        assert wins==(45 if large else 46)
        check(avg(ws,'seconds'),.133 if large else .024)
        if large:check(avg(ws,'prep'),2.104)
    print(cell,m,round(mean(diffs),2),wtl,'stream wins',wins)

variants=[r for r in load(44,'variant_pairs') if r['method']=='WSR']
for label,total,saving,pp in [('vertical075',38592.8,809.1,-.14),('vertical125',-25441,2095.8,1.43),
                              ('speed10',11545.4,2788.2,1.07),('split4',-134965.7,-5207,-2.22)]:
    rows=[r for r in variants if (r['layout'],r['variant'],r['window_s'],r['change'])==('single_merge','uniform','60',label+'-original')]
    assert len(rows)==len({r['seed'] for r in rows})==20
    for key,val,p in [('W',total,1),('saving',saving,1),('reduction_pct',pp,2)]:check(avg(rows,key),val,p)
    if label=='speed10':
        uncapped=[r for r in rows if r['either_cap']=='0']
        assert len(uncapped)==13
        check(avg(uncapped,'W_per_flight'),68.620)
    print(label,total,saving,pp)
for layout,window,count,full,subset in [('single_merge','60',17,-1349.657,-1384.466),('single_merge','600',19,-1283.617,-1275.547),
                                         ('layered20','120',20,-432.388,-432.388),('layered40','120',20,-191.410,-191.410)]:
    rows=[r for r in variants if r['layout']==layout and r['window_s']==window and r['change']=='split4-original']
    uncapped=[r for r in rows if r['either_cap']=='0']
    assert len(rows)==20 and len(uncapped)==count
    check(avg(rows,'W_per_flight'),full)
    check(avg(uncapped,'W_per_flight'),subset)
print('S5.2a: uncapped n=17,19,20,20; slowdown n=13')

cases=load(42,'T_ALL')
subset=[r for r in cases if r['layout']!='single_merge' and r['variant'] in ('length','joint','expanded')]
assert [sum(int(r[k]) for r in subset) for k in ('n','different_final','different_W')]==[120,90,88]
div=load(42,'first_divergences')
assert len(div)==len({r['case'] for r in div})==sum(int(r['different_final']) for r in cases)==134
rows=[r for r in div if r['layout']!='single_merge']
h=[float(r['horizontal_m']) for r in rows]
assert len(rows)==90 and sum(float(r['vertical_m'])>0 for r in rows)==1 and sum(bool(r['ALL']) for r in rows)==4
check(min(h),14.05,2)
check(max(h),61.07,2)
assert all(float(r['finish_sec'])<=0 and float(r['airborne_sec'])<=0 for r in rows)
delta=[int(r['ALL_W'])-int(r['T_W']) for r in rows]
assert (sum(x>0 for x in delta),sum(x<0 for x in delta),delta.count(0))==(82,6,2)
print('T/ALL: 90/120 different; ALL higher/lower/tied 82/6/2; 4 alternatives. PASS')
