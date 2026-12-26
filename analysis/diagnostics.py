"""Additional checks prompted by review. All subset outputs are ranges or counts."""
import numpy as np
from scipy import stats
from itertools import permutations,product
from fractions import Fraction
from decimal import Decimal,ROUND_HALF_UP
from inputs import M,E,T,TRAITS,rows,write,load
from audit import data
from models import fit

def run(d):
    grid=[];tied=[];signs=[]
    for m in M:
        a=data(d,m)
        b,x,i=a[:,[0,4,5]].T
        counts=np.unique(x,return_counts=True)[1]
        D=np.c_[np.ones(11),b,x]
        tied.append([m,len(counts),max(counts),max(np.diag(D@np.linalg.pinv(D))),
            sum(np.linalg.matrix_rank(np.delete(D,k,0))<3 for k in range(11))])
        for code in range(2,7):
            # Repeat the paired sign calculation with integers, no tolerance.
            delta=[Fraction(d[k,code][m])-Fraction(d[k,1][m]) for k in range(1,12)]
            assert all((v*100).denominator==1 for v in delta)
            y=np.array([int(v*100) for v in delta])
            cutoff=abs(y.sum())
            count=sum(abs(np.array(list(product((-1,1),repeat=11)))@y)>=cutoff)
            r=next(z for z in rows('results/paired.csv') if z['measure']==m and int(z['code'])==code)
            assert abs(float(r['sign_p'])-count/2048)<1e-10
            p=[stats.ttest_1samp(np.delete(y,k),0).pvalue for k in range(11)]
            signs.append([m,code,count,count/2048,min(p),max(p)])
        if m not in ['VOWELS','CONS']:continue
        for k in [12,24,36,48,60,72]:
            hits=abs(a-100*np.rint(a*k/100)/k)<=.050000001
            grid.append([m,k,hits.sum(),*list(hits.sum(axis=0))])
    write('grid','measure denominator compatible_of_66 baseline apical middle basal all IGES',grid)
    write('leverage','measure distinct_all_blurred mode_count max_hat_with_B_A deficient_folds',tied)
    write('signs','measure code extreme_of_2048 p omit_one_t_p_min omit_one_t_p_max',signs)
    for i in [2,6]:
        sd=Decimal(str(data(d,'QSMD')[:,i-1].std(ddof=1)))
        assert sd.quantize(Decimal('.01'),rounding=ROUND_HALF_UP).quantize(Decimal('.1'),rounding=ROUND_HALF_UP)==Decimal(T[i-1]['QSMD'].split()[1])
    probes=[]
    for n in [11,12]:
        a=np.stack([data(d,m,n) for m in M])
        target=np.array([float(e['reported_r']) for e in E])
        for h,j,k in permutations(range(6),3):
            x=a[:,:,h]-a[:,:,j];y=a[:,:,k]-a[:,:,h]
            x-=x.mean(axis=1)[:,None];y-=y.mean(axis=1)[:,None]
            r=(x*y).sum(1)/(np.linalg.norm(x,axis=1)*np.linalg.norm(y,axis=1))
            probes.append([n,h+1,j+1,k+1,sum(abs(r-target)<=.005),sum(abs(r+target)<=.005),sum(abs(abs(r)-abs(target))<=.005)])
    write('labels','n common subtract from_common matches negate_one per_task_signs',probes)
    covar=[];scale=[]
    for n in [11,12]:
        cov={t:np.array([float(d[k,1][t]) for k in range(1,n+1)]) for t in TRAITS}
        sample=lambda a,k:np.delete(a,k,axis=0) if k is not None else a
        for key,moderators in [('combined',TRAITS[2:]),('dose',['IGCIP'])]:
            vals=[]
            for k in [None]+list(range(n)):
                tr={t:sample(cov[t],k) for t in cov}
                v,_=fit(sample(data(d,'QSMD',n),k),tr,moderators)
                vals.append(next(r for r in v if r[:2]==[5,'IGCIP'])[2:])
            b,s,df,p,l,u=vals[0]
            slope,ps=np.array(vals[1:])[:,[0,3]].T
            sd=cov['IGCIP'].repeat(6).std(ddof=1)
            scale.append([n,key,sd,b*sd,l*sd,u*sd,p,min(slope),max(slope),min(ps),max(ps)])
        if n==12:continue
        H=np.c_[np.ones(n),cov['AGE'],cov['SEX']]
        for m in M:
            y=data(d,m,n).mean(axis=1)
            b=np.linalg.lstsq(H,y,rcond=None)[0]
            se=np.sqrt(np.diag(np.linalg.inv(H.T@H))*np.square(y-H@b).sum()/(n-3))
            for i,label in enumerate(['AGE','SEX'],1):
                s=cov[label].repeat(6).std(ddof=1) if i==1 else 1
                q=next(x for x in rows('data/coefficients.csv') if x['measure']==m and x['term']==label)
                covar.append([m,label,q['beta'],q['p'],b[i],s,b[i]*s,se[i]*s,2*stats.t.sf(abs(b[i]/se[i]),n-3)])
    write('scaled_dose','n model sd_rows beta_sd low_sd high_sd p loo_raw_min loo_raw_max loo_p_min loo_p_max',scale)
    write('covariates','measure predictor printed_beta printed_p raw_beta multiplier scaled_beta scaled_se p',covar)
if __name__=='__main__':run(load())
