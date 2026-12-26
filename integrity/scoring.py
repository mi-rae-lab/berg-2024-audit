"""Trial-count, precision and fitted-score sensitivities. No estimated participant records saved."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import os
import sys
import itertools
import numpy as np
from scipy.special import expit, logit
from scipy.optimize import root
from panel import save, load, precise


def percentages(data):
    out=[]
    for n,k in itertools.product([11,12],['VOWELS','CONS']):
        raw=[r[k] for (i,c),r in data.items() if i<=n]
        x=[F(v) for v in raw]
        places=[len(v.partition('.')[2]) for v in raw]
        for d in range(1,121):
            delta=[abs(v-100*round(d*v/100)/F(d)) for v in x]
            count=lambda eps:sum(v<=eps for v in delta)
            out.append([n,k,d,len(x),count(F(1,200)),count(F(1,20)),
                        sum(v<=F(1,2*10**p) for v,p in zip(delta,places)),
                        count(F(1,2)),float(max(delta))])
    return out


def qsmd_support():
    # Two sufficient statistics (success count and depth-weighted success count).
    levels=np.array([10,11,13,14,16])
    weights=Counter({(0,0):1})
    for level in levels.tolist():
        more=Counter()
        for (s,t),freq in weights.items():
            for i in range(13):
                more[s+i,t+i*level]+=freq
        weights=more
    assert sum(weights.values())==13**5
    cells=np.array(sorted(weights))
    s,t=cells.T
    # Increasing fits only. Positive complete or quasi separation is exactly
    # the maximum achievable weighted sum for a fixed total (fill from top).
    possible=t*5>64*s
    order=np.r_[0,np.repeat(levels[::-1],12).cumsum()]
    use=possible & (t<order[s])
    counts=np.array([weights[tuple(key)] for key in cells])
    x=levels-levels.mean()
    ols=levels.mean() + (42-s[possible])*(x@x)/(5*t[possible]-64*s[possible])
    total=s[use]/12
    target=(t[use]-s[use]*levels.mean())/12
    # Damped Newton solve of binomial score equations, per finite statistic pair.
    a,b=logit(total/5),np.zeros_like(total)
    for _ in range(100):
        p=expit(a[:,None]+b[:,None]*x)
        r=p*(1-p)
        h0,h1,h2=r.sum(axis=1),r@x,r@(x*x)
        det=h0*h2-h1*h1
        e0,e1=total-p.sum(axis=1),target-p@x
        if max(abs(e0).max(),abs(e1).max())<1e-12:
            break
        da,db=(h2*e0-h1*e1)/det,(h0*e1-h1*e0)/det
        damp=np.maximum(1,np.maximum(abs(da),abs(db)))
        a+=da/damp
        b+=db/damp
    else:
        raise AssertionError('Nonconvergence')
    assert (b>0).all()
    for i in range(0,len(a),47):
        def score(ab):
            q=expit(ab[0]+ab[1]*x)
            return [q.sum()-total[i],q@x-target[i]]
        check=root(score,[0,0])
        assert max(abs(np.array(check.x)-[a[i],b[i]]))<1e-6
    return [('linear',ols,counts[possible]),('logistic',levels.mean()+(logit(.7)-a)/b,counts[use])]


def qsmd(data):
    out=[]
    for method,theta,w in qsmd_support():
        for n in (11,12):
            raw=[r['QSMD'] for (i,c),r in data.items() if i<=n]
            places=np.array([len(v.partition('.')[2]) for v in raw])
            x=np.array(raw,float)
            gap=abs(theta[None,:]-x[:,None]).min(axis=1)
            for k,eps in [('hundredth',.005),('tenth',.05),('as_written',.5/10**places)]:
                hit=gap<=eps+1e-9
                out.append([n,method,k,13**5,w.sum(),len(w),len(x),
                            ((x<10)|(x>16)).sum(),(x>=22).sum(),(x<10).sum(),(x>16).sum(),
                            (x==22).sum(),(x==23).sum(),hit.sum(),
                            (hit&(x<22)).sum(),float(gap.max())])
    return out


def precision_test(data):
    # A follow-up to QSMD digit ties, retaining the precision mix.
    out=[]
    for n in [11,12]:
        q=np.array([[precise(data[i,j]['QSMD']) for j in range(1,7)] for i in range(1,n+1)])
        pair=np.triu_indices(6,1)
        for rule in ('below22','fixed_zero','fixed_zero_below22'):
            good=q<2200 if 'below22' in rule else np.ones(q.shape,bool)
            select=good&(q%10!=0) if 'fixed' in rule else good
            a,b=pair
            eligible=good[:,a]&good[:,b]
            def ties(x):
                return ((x[:,:,a]==x[:,:,b])&eligible).sum(axis=(1,2))
            obs=ties(q[None]%10)[0]
            draws=19999
            rng=np.random.default_rng(1226+n)
            sim=np.broadcast_to(q%10,(draws,n,6)).copy()
            for j in range(6):
                sim[:,select[:,j],j]=rng.permuted(sim[:,select[:,j],j],axis=1)
            t=ties(sim)
            lo,hi=int((t<=obs).sum()),int((t>=obs).sum())
            both_zero=((q[:,a]%10==0)&(q[:,b]%10==0)&eligible).sum()
            out.append([n,rule,good.sum(),select.sum(),eligible.sum(),obs,both_zero,draws,t.mean(),
                        *np.quantile(t,[.025,.975],method='inverted_cdf'),lo,hi,
                        min(1,2*(min(lo,hi)+1)/(draws+1))])
    return out


def adaptive(data):
    # Adaptive 4-alternative simulations with a 25% guess rate. Use the public
    # scores only as approximate locations for the 75% points, never as tracks.
    out=[]
    for cap,width,criterion in itertools.product([False,True],[2,5],['four_errors','four_reversals']):
        rng=np.random.default_rng(4711+width+int(cap))
        reps=500
        center=np.array([[float(data[i,c]['SRT']) for c in range(1,7)] for i in range(1,13)])
        theta=np.repeat(center.ravel(),reps)
        n=len(theta)
        x=np.full(n,24)
        last=np.zeros(n,int)
        streak=np.zeros(n,int)
        reversals=np.zeros(n,int)
        rev=np.zeros((n,4),int)
        stop=np.zeros(n,int)
        for i in range(1,301):
            a=np.flatnonzero(stop==0)
            correct=rng.random(len(a)) < .25+.75*expit((x[a]-theta[a])/width+np.log(2))
            step=np.where(correct,-2,6)
            r=a[last[a]*step<0]
            rev[r,reversals[r]%4]=x[r]
            reversals[r]+=1
            x[a]+=step
            if cap:
                x[a]=np.minimum(24,x[a])
            last[a]=step
            streak[a]=np.where(correct,0,streak[a]+1)
            status=streak if criterion=='four_errors' else reversals
            stop[a[status[a]>=4]]=i
        for m in [11,12]:
            included=np.arange(n)<m*6*reps
            done=(stop>0)&included
            valid=done&(reversals>=4)
            arr=rev[valid].mean(axis=1)
            assert np.all(arr*2==np.rint(arr*2))
            for rule,v in [('raw',arr),('whole_even_ties',np.rint(arr)),
                           ('whole_away',np.sign(arr)*np.floor(abs(arr)+.5)),
                           ('two_dB',2*np.rint(arr/2)),
                           ('last_reversal',rev[valid,(reversals[valid]-1)%4])]:
                obs=center[:m].ravel()
                out.append([m,int(cap),width,criterion,rule,included.sum(),done.sum(),valid.sum(),
                            (v%1!=0).sum(),(v%2==0).sum(),(v==24).sum(),
                            len(obs),(obs%1!=0).sum(),(obs%2==0).sum(),(obs==24).sum()])
    return out


if __name__=='__main__':
    os.environ['BERG_CSV']=sys.argv[1]
    folder=Path(sys.argv[2])
    folder.mkdir(parents=True,exist_ok=True)
    d=load()
    save(folder,'denominators','n measure trials points hits_005pp hits_05pp hits_as_written hits_half_pp max_gap_pp',percentages(d))
    save(folder,'qsmd','n method tolerance count_vectors increasing_finite sufficient_pairs points outside_10_16 at_least22 below10 above16 at22 at23 hits hits_below22 max_gap',qsmd(d))
    save(folder,'precision_test','n rule points shuffled eligible_pairs ties both_zero draws mean q025 q975 lower_hits upper_hits p_two',precision_test(d))
    save(folder,'staircase','n cap24 scale stopping rule simulated stopped valid fractional even exactly24 observed observed_fractional observed_even observed24',adaptive(d))
