"""Check the published aggregates without the score file or third-party packages."""
from pathlib import Path
from math import comb, isclose
import csv

if not __debug__:
    raise RuntimeError('Enable assertions.')
base=Path('integrity/results')
def rows(name,**keys):
    with (base/(name+'.csv')).open() as f:
        return [r for r in csv.DictReader(f) if all(r[k]==str(v) for k,v in keys.items())]


def get(name,**keys):
    row,=rows(name,**keys)
    return row


def matches(v,w):
    assert isclose(float(v),float(w),abs_tol=1e-10,rel_tol=1e-9),(v,w)


expected=dict(bkb_sensitivity=96,calibration=204,ceiling=40,changes=14,covariance=168,
              denominators=480,digits=14,generative=816,grid=2352,grid_bkb=6,grid_controls=11,
              grid_summary=420,grid_trials=48,impact=44,matches=40,precision=9,
              precision_test=6,qsmd=12,randomization=80,sprite=168,staircase=80,standardization=2)
assert {p.stem for p in base.glob('*.csv')}==set(expected)
for name,count in expected.items():
    table=rows(name)
    assert len(table)==count and all(None not in r and None not in r.values() for r in table)
assert all(int(r['mismatches'])==0 for r in rows('grid_controls'))
for r in rows('digits'):
    assert sum(int(r['d'+str(i)]) for i in range(10))==6*int(r['n'])
for r in rows('matches'):
    assert int(r['exact'])==0 and int(r['max_equal'])<int(r['length'])
    if r['panel']=='all_rows':
        assert int(r['comparisons'])==comb(6*int(r['n']),2)
for r in rows('grid_summary'):
    if r['measure']=='ALL':
        part=rows('grid_summary',n=r['n'],grid=r['grid'],rule=r['rule'],divisor=r['divisor'])
        assert len(part)==8
        for col in list(r)[5:]:
            assert sum(int(a[col]) for a in part)==2*int(r[col])
for r in rows('sprite'):
    assert (r['found']=='1')==(r['joint'] in ('unique','multiple'))
    if r['found']=='1':
        s=int(r['synthetic_sum_ticks'])
        q=int(r['synthetic_sum_squares_ticks'])
        assert (s-q)%2==0 and s*s<=int(r['n'])*q
for n in [11,12]:
    for scale,count in [('SNR50',1 if n==11 else 0),('CI_loss',224 if n==11 else 422)]:
        assert int(get('grid_bkb',n=n,grid=scale)['multisets'])==count
    for m,num in [('VOWELS',36),('CONS',60)]:
        agg=get('grid_summary',n=n,measure=m,grid='trials_'+str(num),rule='nearest',divisor='sample')
        alt=rows('grid_trials',n=n,measure=m,trials=num)
        assert int(agg['mean'])==sum(int(a['mean_exact_scores']) for a in alt)
    for opportunities in [50,62]:
        row=get('ceiling',n=n,measure='BKBSIN',scale='SNR50',opportunities=opportunities,
                concentration='homogeneous')
        matches(row['conditional_ge_landmark'],n*comb(opportunities,5)/comb(n*opportunities,5))
    for r in rows('randomization',n=n):
        if r['statistic'].endswith('_r') and r['outcome']=='joint':
            values=rows('covariance',n=n,level=r['statistic'][:-2])
            assert len(values)==21
            matches(r['observed'],sum(float(x['pearson']) for x in values)/21)
        if r['statistic']=='profile_r':
            sims=rows('generative',n=n,measure=r['outcome'],metric='listener_fraction')
            for s in sims:
                matches(s['observed'],(1+5*float(r['observed']))/6)
    with open('results/correlations.csv') as f:
        for row in csv.DictReader(f):
            matches(row['r' if n==11 else 'r12'],get('impact',n=n,measure=row['measure'],scenario='unchanged')['r'])
for r in rows('generative'):
    for t in ['le','ge']:
        v=float(r[t])
        matches(v,int(r['hits_'+t])/int(r['draws']))
        assert float(r[t+'_lo95_all'])<=float(r[t+'_lo95'])<=v<=float(r[t+'_hi95'])<=float(r[t+'_hi95_all'])
holm=0
for i,r in enumerate(sorted(rows('randomization'),key=lambda r:float(r['p_two']))):
    lo,hi,d=map(int,[r['lower_hits'],r['upper_hits'],r['draws']])
    assert lo+hi>=d and d==19999
    p=min(1,2*(min(lo,hi)+1)/(d+1))
    holm=min(1,max(holm,(80-i)*p))
    matches(r['p_two'],p)
    matches(r['holm80'],holm)
print('Integrity aggregates checked. 22 tables, 80 randomization tests, 816 simulated summaries.')
