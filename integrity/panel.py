"""Duplicate scans and conditional randomization. Run at repository root."""
from pathlib import Path
from fractions import Fraction
from itertools import combinations
import csv
import os
import sys
import numpy as np
from scipy.stats import beta
sys.path.insert(0, str(Path.cwd() / 'analysis'))
from inputs import M, E, Z, load

B = 19999
SEED = 20261226
SCALE = np.array([1, 100, 100, 10, 100, 1, 1])
ORIENT = np.array([1 if e['better']=='higher' else -1 for e in E])
C, P = 6, 7
J, K = np.triu_indices(C, 1)
U, V = np.triu_indices(P, 1)
LABELS = [*M, 'joint']
TESTS = ('digit_tie','score_tie','equal_nonzero_change','equal_residual','profile_r')
JOINT = ('near42','near7','aligned_r','between_r','residual_r')


def save(folder, name, fields, rows):
    def fmt(v):
        if isinstance(v, (float,np.floating)):
            assert np.isfinite(v)
            return format(v,'.11g')
        return v
    with (folder/(name+'.csv')).open('w',newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(fields.split())
        for r in rows:
            assert len(fields.split())==len(r)
            out.writerow(map(fmt,r))


def precise(v):
    q = Fraction(v)*100
    assert q.denominator == 1
    return int(q)


def intake(folder):
    rows = load()
    assert all(not any(v.lstrip().startswith(('=','+','@')) for v in r.values()) for r in rows.values())
    for r in rows.values():
        for v in r.values():
            Fraction(v)  # reject any nonnumeric field, including formula expressions
    records, checks = [], []
    for field in M+Z:
        raw = [r[field] for r in rows.values()]
        places = [len(v.partition('.')[2]) for v in raw]
        records.append([field, len(raw), sum(v=='' for v in raw), len(set(map(Fraction,raw))),
                        *[places.count(j) for j in range(3)], sum(j>2 for j in places), max(places)])
    save(folder,'precision','column fields missing unique integers one_decimal two_decimals longer max_places',records)
    for field in Z:
        a,z = [np.array([float(r[k]) for r in rows.values()]) for k in (field[1:],field)]
        checks.append([field,*[np.abs(z-(a-a.mean())/a.std(ddof=j)).max() for j in (0,1)]])
        assert checks[-1][-1]<1e-12 and checks[-1][-2]>.01
    save(folder,'standardization','field max_error_population max_error_sample',checks)
    x = np.array([[[precise(rows[i,c][m]) for m in M] for c in range(1,7)]
                  for i in range(1,13)],dtype=np.int32)
    assert (x*SCALE % 100 == 0).all()
    return x


def census(x):
    n=len(x)
    a,b=np.triu_indices(n,1)
    y=x.reshape(n*C,P)
    i,j=np.triu_indices(n*C,1)
    rows=[]
    def push(label,group,d,total):
        rows.append([n,label,group,len(d),total,(d==total).sum(),(d==total-1).sum(),
                     (d==total-2).sum(),d.max()])
    same=(y[i]==y[j]).sum(axis=-1)
    push('joint','all_rows',same,P)
    push('joint','same_person',same[i//C==j//C],P)
    push('joint','other_person_same_program',same[i%C==j%C],P)
    push('joint','other_person_other_program',same[(i//C!=j//C)&(i%C!=j%C)],P)
    match=x[a]==x[b]
    push('joint','whole_panel',match.sum(axis=(1,2)),C*P)
    centered=C*x-x.sum(axis=1,keepdims=True)
    push('joint','whole_panel_minus_offsets',(centered[a]==centered[b]).sum(axis=(1,2)),C*P)
    detail=[]
    for t,m in enumerate(M):
        push(m,'test_profile',match[:,:,t].sum(axis=1),C)
        push(m,'minus_offset',(centered[a,:,t]==centered[b,:,t]).sum(axis=1),C)
        d=x[:,J,t]-x[:,K,t]
        eq=(d[a]==d[b])
        y=x[:,:,t]
        detail.append([n,m,n*15,len(a)*15,(d==0).sum(),(eq&(d[a]==0)).sum(),
                       (eq&(d[a]!=0)).sum(),(np.diff(y,2,axis=1)==0).all(axis=1).sum(),
                       (np.diff(y,axis=1)==0).all(axis=1).sum()])
    return rows,detail


def work(x):
    # batch x people x programs x tests, fixed-point units
    n=x.shape[1]
    a,b=np.triu_indices(n,1)
    digits=np.abs(x)*SCALE//100%10
    d=x[:,:,J]-x[:,:,K]
    r=n*(C*x-x.sum(axis=2,keepdims=True))-C*x.sum(axis=1,keepdims=True)+x.sum(axis=(1,2),keepdims=True)
    sums=lambda v:v.sum(axis=(1,2))
    # Pearson correlations by program for each test, averaged over 15 program pairs
    t=x-x.mean(axis=1,keepdims=True)
    denom=np.sqrt((t*t).sum(axis=1,keepdims=True))
    assert (denom>0).all()
    z=t/denom
    return np.stack([sums(digits[:,:,J]==digits[:,:,K]),sums(d==0),
                     sums((d[:,a]==d[:,b])&(d[:,a]!=0)),sums(r[:,a]==r[:,b]),
                     sums(z[:,:,J]*z[:,:,K])/15],axis=1)


def parts(x):
    y=x*ORIENT
    mean=y.mean(axis=1)
    centered=y-y.mean(axis=0)
    return dict(pooled=y.reshape(-1,P),aligned=centered.reshape(-1,P),between=mean,
                residual=(centered-centered.mean(axis=1,keepdims=True)).reshape(-1,P))


def joint(x):
    # Independent shuffles of people by endpoint, preserving each six-score trajectory.
    n=x.shape[1]
    a,b=np.triu_indices(n,1)
    m=(x[:,a]==x[:,b]).sum(axis=-1)
    y=x*ORIENT
    c=y-y.mean(axis=1,keepdims=True)
    def avg(z):
        z=z.reshape(len(z),-1,P)
        z=z-z.mean(axis=1,keepdims=True)
        z=z/np.sqrt((z*z).sum(axis=1,keepdims=True))
        # Average off-diagonal of the Gram matrix.
        return ((z.sum(axis=-1)**2).sum(axis=1)-P)/(P*(P-1))
    return np.stack([m.sum(axis=2).max(axis=1),m.max(axis=(1,2)),
                    avg(c),avg(y.mean(axis=2)),avg(c-c.mean(axis=2,keepdims=True))],axis=1)


def randomize(x):
    n=len(x)
    rng=np.random.default_rng(SEED+n)
    observed=np.r_[work(x[None])[0].ravel(),joint(x[None])[0]]
    draws=[]
    for start in range(0,B,200):
        size=min(200,B-start)
        a=rng.permuted(np.broadcast_to(np.arange(n)[None,:,None],(size,n,C)),axis=1)
        y=x[a,np.arange(C)]
        b=rng.permuted(np.broadcast_to(np.arange(n)[None,:,None],(size,n,P)),axis=1)
        z=x[b[:,:,None,:],np.arange(C)[:,None],np.arange(P)]
        if start==0:
            assert np.all(np.sort(y,axis=1)==np.sort(x,axis=0))
            assert np.all(np.sort(z,axis=1)==np.sort(x,axis=0))
            assert np.all(y[0,:,0]==x[a[0,:,0],0])
            for t in range(P):
                assert np.array_equal(z[0,:,:,t],x[b[0,:,t],:,t])
        draws.append(np.c_[work(y).reshape(size,-1),joint(z)])
    vals=np.concatenate(draws)
    assert vals.shape==(B,40) and np.isfinite(vals).all()
    labels=[('program',m,k) for k in TESTS for m in M]+[('endpoint','joint',k) for k in JOINT]
    records=[]
    for (null,m,k),v,ref in zip(labels,observed,vals.T):
        low=int((ref<=v+1e-10).sum())
        high=int((ref>=v-1e-10).sum())
        h=min(low,high)
        ci0=beta.ppf(.025,h,B-h+1) if h else 0
        ci1=beta.ppf(.975,h+1,B-h) if h<B else 1
        p=min(1,2*(h+1)/(B+1))
        records.append([n,null,m,k,v,B,ref.mean(),*np.quantile(ref,[.025,.975],method='inverted_cdf'),
                        low,high,ci0,ci1,p])
    return records


def controls(x):
    y=x.copy()
    y[1]=y[0]
    assert census(y)[0][4][5]>0
    y[1]+=100
    assert census(y)[0][5][5]>0
    assert (work(y[None])[0,3]>=C).all()
    y[2,1]=y[0,0]
    assert census(y)[0][3][5]>0
    assert np.allclose(work(x[None])[0],work(x[::-1][None])[0])
    assert np.allclose(joint(x[None])[0],joint(x[::-1][None])[0])
    for row in parts(x).values():
        assert np.isfinite(np.corrcoef(row.T)).all()


def main(source,folder):
    os.environ['BERG_CSV']=str(source)
    folder.mkdir(exist_ok=True,parents=True)
    allx=intake(folder)
    controls(allx)
    census_rows,change_rows,digits,mat,tests=[],[],[],[],[]
    for n in (11,12):
        x=allx[:n]
        dup,changes=census(x)
        census_rows.extend(dup)
        change_rows.extend(changes)
        for m,scale,col in zip(M,SCALE,x.transpose(2,0,1)):
            counts=np.bincount((np.abs(col).ravel()*scale//100)%10,minlength=10)
            digits.append([n,m,scale,*counts])
        for level,y in parts(x).items():
            cov=np.cov(y.T)
            corr=np.corrcoef(y.T)
            for i,j in combinations(range(P),2):
                mat.append([n,level,M[i],M[j],cov[i,j]/10000,corr[i,j]])
        tests+=randomize(x)
    adjusted=0
    for i,row in enumerate(sorted(tests,key=lambda row:row[-1])):
        adjusted=min(1,max(adjusted,(len(tests)-i)*row[-1]))
        row.append(adjusted)
    save(folder,'matches','n outcome panel comparisons length exact short_one short_two max_equal',census_rows)
    save(folder,'changes','n outcome within_pairs across_pairs zero_change paired_zero equal_nonzero linear_profiles flat_profiles',change_rows)
    save(folder,'digits','n outcome ticks_per_unit '+' '.join('d'+str(i) for i in range(10)),digits)
    save(folder,'covariance','n level first second covariance pearson',mat)
    save(folder,'randomization','n shuffle outcome statistic observed draws mean q025 q975 lower_hits upper_hits smaller_tail_cp_lo smaller_tail_cp_hi p_two holm80',tests)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
