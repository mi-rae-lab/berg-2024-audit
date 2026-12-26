"""Exploratory, with paired measurements retained. No participant outputs."""
from collections import defaultdict
import math,itertools
import numpy as np
from scipy import stats
from inputs import M,E,load,write,moments
from audit import pear,data

def counts(a,b):
    # Exact multiplicities for every possible scalar product after reassigning b.
    # A bit represents one labelled position, even for identical scores.
    n=len(a)
    dp={0:{0:1}}
    for ai in a:
        nxt={}
        for mask,distribution in dp.items():
            for j,bj in enumerate(b):
                if mask>>j&1:continue
                dest=nxt.setdefault(mask | (1<<j),defaultdict(int))
                for z,count in distribution.items():dest[z+ai*bj]+=count
        dp=nxt
    dist=dp[(1<<n)-1]
    assert sum(dist.values())==math.factorial(n)
    return dist

def perm(x,y):
    n=len(x)
    signed=lambda z:n*z-sum(x)*sum(y)
    obs=abs(signed(sum(a*b for a,b in zip(x,y))))
    dist=counts(x,y)
    extreme=sum(freq for s,freq in dist.items() if abs(signed(s))>=obs)
    return extreme,math.factorial(n),extreme/math.factorial(n)

def residual(y,x):
    return y-x@np.linalg.lstsq(x,y,rcond=None)[0]
def span(r,x,y,h):
    # Maximum angular rotation under arbitrary cell errors no larger than h.
    a,b=[np.linalg.norm(z-z.mean()) for z in (x,y)]
    if min(a,b)<=2*math.sqrt(len(x))*h:return (-1.,1.)
    eps=sum(math.asin(2*math.sqrt(len(x))*h/q) for q in [a,b])
    theta=math.acos(r)
    return math.cos(min(math.pi,theta+eps)),math.cos(max(0,theta-eps))
def main(d):
    exact=[];decomp=[];path=[];error=[];pred=[];joint=[];search=[];pool=[]
    for m,e in zip(M,E):
        y=data(d,m)
        b,a,i=y[:,[0,4,5]].T
        x=b-a;z=i-b
        if m in ('SRT','BKBSIN','SOUNDQUALITY','DIFFICULTY'):
            _,pairs=moments(d,m)
            exact.append([m,*perm(*map(list,zip(*pairs)))])
        V=np.cov([b,a,i])
        terms=[V[0,2],V[1,0],-V[1,2],-V[0,0]]
        s,t,c=x.var(ddof=1),z.var(ddof=1),sum(terms)
        r=pear(x,z)[0]
        assert abs(c/np.sqrt(s*t)-r)<1e-10
        # Independent classical additive B error of variance h implies V-h*e_1 e_1' PSD.
        maxvar=residual(b,np.c_[np.ones(11),a,i]).var(ddof=1)
        assert abs(maxvar-1/np.linalg.inv(V)[0,0])<1e-8
        decomp.append([m,*terms,c,s,t,r,maxvar,-c/V[0,0],int(0<=-c<=maxvar)])
        for pct in range(101):
            h=maxvar*pct/100
            rho=(c+h)/np.sqrt((s-h)*(t-h))
            assert abs(rho)<=1+1e-8
            path.append([m,pct,h,h/V[0,0],rho])
        target=float(e['reported_r'])
        for h in [.005,.05,.25,.5]:
            low,hi=span(r,x,z,h)
            error.append([m,h,low,hi,int(low<=target+.005 and hi>=target-.005)])
        # Task-oriented loss/gain. A positive association means more loss goes with more benefit.
        k=1 if e['better']=='higher' else -1
        loss=k*x;gain=k*z
        for name,u in [('zero',None),('mean',np.empty((11,0))),('loss',loss[:,None]),
                       ('baseline',b[:,None]),('baseline_and_loss',np.c_[b,loss])]:
            guesses=[]
            for test in range(11):
                if u is None: guesses.append(0.);continue
                design=np.c_[np.ones(11),u]
                train=np.arange(11)!=test
                if np.linalg.matrix_rank(design[train])<design.shape[1]:break
                guesses.append(design[test]@np.linalg.lstsq(design[train],gain[train],rcond=None)[0])
            if len(guesses)<11:
                pred.append([m,name,'rank deficient','',''])
                continue
            res=gain-np.asarray(guesses)
            pred.append([m,name,np.sqrt(np.mean(res**2)),np.mean(abs(res)),np.mean((np.array(guesses)>0)==(gain>0))])
        for n in (11,12):
            scores=data(d,m,n)
            for l in (1,2,3,4):
                u=scores[:,0]-scores[:,l]
                v=scores[:,5]-scores[:,0]
                search.append([m,n,l+1,*pear(u,v)])
            if m in ('SRT','BKBSIN'):
                z1=scores[:,0]-scores[:,4];z2=scores[:,5]-scores[:,0]
                design=np.c_[np.ones(n),scores[:,0]]
                joint.append([m,n,pear(z1,z2)[0],pear(residual(z1,design),residual(z2,design))[0],
                              pear(scores[:,0],scores[:,4])[0],pear(scores[:,0],scores[:,5])[0]])
    for n in (11,12):
        arr=np.stack([data(d,m,n) for m in M])
        align=np.array([1 if e['better']=='higher' else -1 for e in E])[:,None]
        x=arr[:,:,0]-arr[:,:,4];y=arr[:,:,5]-arr[:,:,0]
        std=lambda a:stats.zscore(a,axis=1,ddof=1)
        for kind,u,v in [('raw',x,y),('oriented',x*align,y*align),('within_task_z',std(x),std(y)),
                         ('oriented_z_average',(align*std(x)).mean(0),(align*std(y)).mean(0))]:
            r,p=pear(u,v)
            theta=[pear(np.delete(u,j,-1),np.delete(v,j,-1))[0] for j in range(n)]
            pool.append([n,kind,u.size,r,p,min(theta),max(theta)])
    write('permutation','measure extreme all_assignments p',exact)
    write('decomposition','measure covBI covAB minus_covAI minus_varB covXY varX varY r max_error_variance zero_fraction zero_feasible',decomp)
    write('coupling','measure percent_of_max error_variance fraction_of_baseline_variance corrected_r',path)
    write('rounding','measure tolerance r_low r_high overlaps',error)
    write('prediction','measure predictor rmse mae positive_agreement',pred)
    write('regional_correlations','measure n blur_code r nominal_p',search)
    write('partial','measure n raw conditioned_on_B cor_BA cor_BI',joint)
    write('pool','n aggregation rows r naive_p drop_person_min drop_person_max',pool)

if __name__=='__main__':
    assert perm([1,2,3],[4,5,6])==(2,6,1/3)
    assert perm([1,1,3],[1,1,3])==(2,6,1/3)
    main(load())
