"""Immutable inputs and output conventions. No person-level results are released."""
import csv,hashlib,os,math
from pathlib import Path
from fractions import Fraction as Q

if not __debug__: raise RuntimeError('Assertions must be enabled')
HASH='12e5319b4c31b07854dcf3688103b7fcffd8bac5cf0a1234049d2900f2adff3e'
def rows(path):
    with open(path,encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
E=rows('data/endpoints.csv')
T=rows('data/table3.csv')
M=[e['measure'] for e in E]
Z=['ZSOUNDQUALITY','ZDIFFICULTY']
TRAITS=['AGE','SEX','MBAR','IGCIP','AID']
COLS=['PARTICIPANT',*TRAITS,'CONDITION',*M,*Z]
def check(data):
    assert len(data)==72 and all(list(r)==COLS for r in data)
    out={(int(x['PARTICIPANT']),int(x['CONDITION'])):x for x in data}
    assert set(out)=={(p,c) for p in range(1,13) for c in range(1,7)}
    for p in range(1,13):
        for t in TRAITS:
            assert len({out[p,c][t] for c in range(1,7)})==1, t
    for x in data:
        assert all(math.isfinite(float(x[v])) for v in COLS)
        assert 1<=int(x['IGCIP'])<=4 and 0<=float(x['VOWELS'])<=100 and 0<=float(x['CONS'])<=100
        for v in M[5:]: assert 0<=float(x[v])<=10
    assert max(range(1,13),key=lambda p:float(out[p,1]['AID']))==12
    return out

def load():
    path=Path(os.environ['BERG_CSV'])
    assert hashlib.sha256(path.read_bytes()).hexdigest()==HASH,'Different CSV version'
    return check(rows(path))
def write(name,heads,records):
    def fmt(v):
        if isinstance(v,float):
            assert math.isfinite(v)
            return format(v,'.12g') if abs(v)>1e-14 else ('0' if abs(v)==0 else format(v,'.8g'))
        return v
    Path('results').mkdir(exist_ok=True)
    with open('results/'+name+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        h=heads.split()
        w.writerow(h)
        for line in records:
            assert len(line)==len(h),(name,line)
            w.writerow(map(fmt,line))
def moments(d,m):
    scale={'SRT':1,'BKBSIN':10,'VOWELS':100,'CONS':100,'QSMD':100,'SOUNDQUALITY':1,'DIFFICULTY':1}[m]
    pairs=[]
    for p in range(1,12):
        b,a,i=(Q(d[p,c][m])*scale for c in [1,5,6])
        x,y=b-a,i-b
        assert x.denominator==y.denominator==1
        pairs.append((int(x),int(y)))
    return scale,pairs
