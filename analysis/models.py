"""Balanced random-intercept REML in orthogonal between and within subspaces."""
import numpy as np
from scipy import stats
from inputs import load,write,rows,E,M,TRAITS
from audit import data,holm

def fit(y,traits,moderators):
    n,k=y.shape
    # Include the main effects of the moderators in the between-person part.
    h=np.column_stack([np.ones(n)]+[traits[m]-traits[m].mean() for m in moderators])
    f=np.column_stack([h,traits['AGE'],traits['SEX']])
    within=y-y.mean(1,keepdims=True)
    between=y.mean(1)*np.sqrt(k)
    coef=np.linalg.lstsq(h,within,rcond=None)[0]
    main=np.linalg.lstsq(f,between,rcond=None)[0]
    dw=(n-h.shape[1])*(k-1)
    db=n-f.shape[1]
    sw=np.square(within-h@coef).sum()
    sb=np.square(between-f@main).sum()
    vw,vb=sw/dw,sb/db
    edge=vb<=vw
    if edge:vw=vb=(sw+sb)/(dw+db)
    # Verify against a dense GLS fit with the resulting block weights.
    # Use a fixed Helmert contrast basis, not dummy coding, for this check.
    from scipy.linalg import helmert
    J=helmert(k)
    x=np.column_stack([np.kron(f,np.ones((k,1))/np.sqrt(k)),np.kron(h,J.T)])
    wt=np.kron(np.eye(n),np.eye(k)/vw+np.ones((k,k))*(1/vb-1/vw)/k)
    c=np.linalg.solve(x.T@wt@x,x.T@wt@y.ravel())
    assert np.allclose(c[:len(main)],main,rtol=1e-8,atol=1e-8)
    assert np.allclose(c[len(main):].reshape(len(coef),-1)@J,coef,atol=1e-8)
    df=dw+db if edge else dw
    inv=np.linalg.inv(h.T@h)
    vals=[]
    for j in range(1,k):
        for u,label in enumerate(['condition']+moderators):
            z=coef[u,j]-coef[u,0]
            se=np.sqrt(2*vw*inv[u,u])
            p=2*stats.t.sf(abs(z/se),df)
            vals.append([j+1,label,z,se,df,p,z-1.95996398454*se,z+1.95996398454*se])
    return vals,[vw,(vb-vw)/k,int(edge),*list(main[-2:]/np.sqrt(k))]

def run(d):
    focal=[]
    responses=[];reml=[];observed=[];model={}
    for n in [11,12]:
        traits={t:np.array([float(d[p,1][t]) for p in range(1,n+1)]) for t in TRAITS}
        for m in M:
            y=data(d,m,n)
            for mods in [[],TRAITS[2:],['IGCIP']]:
                vals,info=fit(y,traits,mods)
                label={0:'additive',1:'dose',3:'combined'}[len(mods)]
                # Full-sample models are summarized only for the focal moderation.
                if n==11:
                    reml.append([n,m,label,*info])
                    for k,term,beta,se,df,p,low,hi in vals:
                        if term=='condition':
                            model[m,label,str(k)]=(beta,se,df,p,low,hi)
                            assert abs(beta-(y[:,k-1]-y[:,0]).mean())<1e-9
                            if label!='dose':
                                responses.append([m,label,k,beta,se,df,p,low,hi,info[2]])
                        elif label=='combined':observed.append([m,k,term,beta,se,df,p,low,hi,info[2]])
                if m=='QSMD' and mods:
                    k,term,beta,se,df,p,low,hi=next(v for v in vals if v[:2]==[5,'IGCIP'])
                    focal.append([n,label,beta,se,df,p,low,hi,info[2]])
    write('models','measure fit code beta se df p wald_low wald_high boundary',responses)
    write('reml','n measure fit residual_variance random_variance boundary age_slope sex_slope',reml)
    write('interactions','measure code moderator beta se df p wald_low wald_high boundary Holm105',
          [v+[p] for v,p in zip(observed,holm([z[6] for z in observed]))])
    write('dose','n fit estimate se df p wald_low wald_high boundary',focal)
    review=[]
    for r in rows('data/coefficients.csv'):
        m,t=r['measure'],r['term']
        b,l,u=map(float,[r['beta'],r['lower'],r['upper_as_set']])
        result=model.get((m,'additive',t),['']*6)
        for v in ([u,-u] if l<0 else [u]):
            if v<=l: continue
            half=(v-l)/2
            gap=(v+l)/2-b
            # With two-place rounding, midpoint shift <= .005 and beta shift <= .005.
            tol=.005+(.00005 if r['beta']=='0.0007' else .005)
            review.append([m,t,b,l,v,r['p'],int(l<=b<=v),gap,int(abs(gap)<=tol+1e-10),
                           2*stats.norm.sf(abs(b/half*stats.norm.ppf(.975))),result[0],result[3]])
    write('intervals','measure term beta low upper_scenario p_printed contains midpoint_minus_beta center_possible wald_p additive_beta additive_p',review)

if __name__=='__main__':
    run(load())
