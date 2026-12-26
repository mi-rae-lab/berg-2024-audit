"""Input failures, ordering, exact arithmetic and cross-method controls."""
from inputs import check,load,rows,M,moments
import os,tempfile
from pathlib import Path
from audit import reference
from verification_core import aggregate

def rejects(fn):
    try:fn()
    except (AssertionError,ValueError,KeyError):return
    raise AssertionError('Bad control accepted')

d=load()
records=list(d.values())
assert check(records[::-1])==d
assert reference(check(records[25:]+records[:25]))==reference(d)
renamed=check([{**x,'PARTICIPANT':str(12-int(x['PARTICIPANT']))} if int(x['PARTICIPANT'])<12 else x for x in records])
assert all(abs(v-reference_value)<1e-10 for (k,v),reference_value in zip(reference(d).items(),reference(renamed).values()))
rejects(lambda:check(records[1:]))
rejects(lambda:check([records[1]]+records[1:]))
for k,v in [('AID','9999'),('SRT','NaN'),('VOWELS','101'),('CONDITION','9'),('extra','1')]:
    rejects(lambda:check([{**records[0],k:v}]+records[1:]))
orig=os.environ['BERG_CSV']
with tempfile.TemporaryDirectory() as temp:
    p=Path(temp)/'changed.csv'
    p.write_bytes(Path(orig).read_bytes()+b'\n')
    os.environ['BERG_CSV']=str(p)
    rejects(load)
os.environ['BERG_CSV']=orig
corr=rows('results/correlations.csv')
table=rows('results/moments.csv')
for k,v in [('r','-.76'),('p','.006'),('measure','SRT')]:
    bad=[{**x,k:v} if x['measure']=='BKBSIN' else x for x in corr]
    rejects(lambda:aggregate(table,bad))
rejects(lambda:aggregate([{**table[0],'sx':'0'}]+table[1:],corr))
print('Order, retained-person relabeling, eight input challenges and four altered-result challenges passed.')
