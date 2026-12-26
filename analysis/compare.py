"""Cross-implementation comparisons in a disposable working tree."""
import math,os,subprocess,tempfile
from pathlib import Path
from audit import reference
from inputs import rows,load,E,M,T
def equal(a,b):
    assert math.isclose(float(a),float(b),rel_tol=1e-9,abs_tol=1e-10),(a,b)

def run():
    d=load()
    ref=reference(d)
    with tempfile.TemporaryDirectory() as t:
        bridge=Path(t)/'aggregate.csv'
        proc=subprocess.run(['Rscript','analysis/independent.R'],env=dict(os.environ,BERG_BRIDGE=str(bridge)),
                            check=True,stderr=subprocess.STDOUT,stdout=subprocess.PIPE,text=True)
        print(proc.stdout.strip())
        r=rows(bridge)
        assert len(ref)==len(r)==302 and set(ref)=={v['key'] for v in r}
        for v in r:equal(v['value'],ref[v['key']])
    assert len(rows('results/r.csv'))==151
    cross=rows('results/r_checks.csv')
    assert len(cross)==106
    for z in cross:
        key=z['key']
        k=key.split('.')
        equal(z['computed'],ref[key])
        if k[0]=='table':
            equal(z['printed'],T[int(k[2])-1][k[3]].split()[int(k[4]=='sd')])
        else:
            e=E[M.index(k[2].lstrip('Z'))] if not k[2].startswith('pooled') else dict(reported_r='-.33',reported_p='.001')
            equal(z['printed'],e['reported_'+k[3]])
    models={(q['measure'],q['code'],q['fit']):q for q in rows('results/models.csv')}
    printed={(q['measure'],q['term']):q['beta'] for q in rows('data/coefficients.csv') if q['term'].isdigit()}
    assert len(printed)==24
    n=0
    for z in rows('results/r_models.csv'):
        key=z['measure'],z['condition']
        if key in printed:equal(printed[key],z['published'])
        else:assert z['published']=='NA'
        for tag,rtag in [('additive','additive'),('combined','centered')]:
            a=models.pop((*key,tag))
            equal(a['beta'],z[rtag])
            if tag=='combined':assert (z['centered_interior']=='TRUE')==(a['boundary']=='0')
            if a['boundary']=='1':continue
            for prop in ('se','df','p'):equal(a[prop],z[rtag+'_'+prop])
            n+=1
    assert n==65 and not models
    print('Python and R agree for all 302 estimates, 106 printed entries, 24 printed contrasts, 70 model contrasts and 65 interior SE/df/p triples.')
if __name__=='__main__':run()
