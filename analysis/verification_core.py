"""Standard library replay of the arithmetic and probability reference."""
import math
from inputs import M,E,rows

def prob(r):
    # Integral of cos(theta)^8 from asin(|r|) to pi/2 by parts.
    def area(a):
        v=math.pi/2-a
        for k in (2,4,6,8):
            v=((k-1)*v-math.sin(a)*math.cos(a)**(k-1))/k
        return v
    return area(math.asin(abs(r)))/area(0)

def aggregate(table,corr):
    assert [v['measure'] for v in table]==M==[z['measure'] for z in corr]
    for t,z,e in zip(table,corr,E):
        n,x,y,a,b,c=[int(t[k]) for k in 'n sx sy sxx syy sxy'.split()]
        xx,yy,xy=n*a-x*x,n*b-y*y,n*c-x*y
        assert n==11 and xx>0 and yy>0
        assert (xx,yy,xy)==tuple(int(t[k]) for k in ('XX','YY','XY'))
        r=xy/math.sqrt(xx*yy)
        assert abs(r-float(z['r']))<1e-11 and abs(prob(r)-float(z['p']))<1e-11
        assert abs(r-float(e['reported_r']))>.01
        assert all(float(z['paper_'+s])==float(e['reported_'+s]) for s in 'rp')

def main():
    aggregate(rows('results/moments.csv'),rows('results/correlations.csv'))
    perm={r['measure']:r for r in rows('results/endpoint_permutation.csv')}
    assert set(perm)==set(M)
    for r in rows('results/permutation.csv'):
        assert all(v==perm[r['measure']][k] for k,v in r.items())
    for r in perm.values():
        assert int(r['all_assignments'])==math.factorial(11)
        assert abs(int(r['extreme'])/math.factorial(11)-float(r['p']))<1e-11
    assert sum(int(x['agrees']) for x in rows('results/table3.csv'))==82
    assert max(int(v['per_task_signs']) for v in rows('results/labels.csv'))==1
    print('Seven correlations, trigonometric tail probabilities and permutation tallies checked from aggregates.')
if __name__=='__main__':main()
