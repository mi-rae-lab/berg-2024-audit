"""Raw-data reanalysis. All changes are constructed after keyed matching."""
import math,itertools
import numpy as np
from scipy import stats
from inputs import M,Z,T,E,TRAITS,load,write,moments

def pear(x,y):
    a,b=x.ravel(),y.ravel()
    z=stats.pearsonr(a,b)
    return float(z.statistic),float(z.pvalue)
def holm(p):
    idx=np.argsort(p)
    return np.minimum(1,np.maximum.accumulate(np.asarray(p)[idx]*np.arange(len(p),0,-1)))[idx.argsort()]
def fisher(r,n):
    return np.tanh(np.arctanh(r)+np.array([-1,1])*stats.norm.ppf(.975)/np.sqrt(n-3))
def data(d,m,n=11):
    return np.array([[float(d[p,c][m]) for c in range(1,7)] for p in range(1,n+1)])
def getmeans(y):
    return np.stack([y.mean(0),y.std(0,ddof=1)],axis=-1)
def check_table(d):
    match=np.array([[list(map(float,t[m].split())) for m in M] for t in T])
    cal=np.array([getmeans(data(d,m)) for m in M]).transpose(1,0,2)
    count=lambda perm:int((abs(cal[list(perm)]-match)<=.05+1e-12).sum())
    best=sorted(((count(p),p) for p in itertools.permutations(range(6))),reverse=True)
    assert best[0]==(82,tuple(range(6))) and best[1][0]<82
    print('720 assignments. Best and runner-up counts:',best[0][0],best[1][0])
    rec=[]
    for i,j in itertools.product(range(6),range(7)):
        for k,term in enumerate(['mean','sd']):
            a,b=match[i,j,k],cal[i,j,k]
            rec.append((i+1,M[j],term,a,b,b-a,int(abs(a-b)<=.05+1e-12)))
    write('table3','condition measure term printed computed delta agrees',rec)
    return best[1][0]

def reference(d):
    keys={}
    for n in (11,12):
        for m in M+Z:
            a=data(d,m,n)
            for i,t in enumerate(getmeans(a),1):
                if m in M:
                    for k,v in zip(['mean','sd'],t): keys[f'table.{n}.{i}.{m}.{k}']=v
                if i>1:keys[f'beta.{n}.{i}.{m}']=t[0]-a[:,0].mean()
        for m in M+Z+['pooled','pooled_z']:
            cols=M if m=='pooled' else M[:5]+Z if m=='pooled_z' else [m]
            a=np.stack([data(d,col,n) for col in cols],axis=0)
            for key,v in zip('rp',pear(a[:,:,0]-a[:,:,4],a[:,:,5]-a[:,:,0])):
                keys[f'cor.{n}.{m}.{key}']=v
    for m in M[5:]:
        a=data(d,m,12)
        assert np.max(abs((a-a.mean())/a.std(ddof=1)-data(d,'Z'+m,12)))<1e-12
    return keys

def contrasts(d):
    rec=[]
    for e,m in zip(E,M):
        a=data(d,m)
        for i in range(1,6):
            v=a[:,i]-a[:,0]
            mean=v.mean()
            se=v.std(ddof=1)/np.sqrt(len(v))
            h=se*stats.t.ppf(.975,10)
            p=2*stats.t.sf(abs(mean)/se,10)
            signed=v*(1 if e['better']=='higher' else -1)
            # Exhaustive paired sign changes, including the observed arrangement.
            dist=np.array(list(itertools.product([-1,1],repeat=11)))@v
            random_p=np.mean(abs(dist)>=abs(v.sum())-1e-9)
            rec.append([m,i+1,mean,se,mean-h,mean+h,p,random_p,int(sum(signed>0)),int(sum(signed<0))])
    adj=holm([r[6] for r in rec])
    adj2=holm([r[7] for r in rec])
    for j in range(5):
        family=holm([r[6] for r in rec[j::5]])
        for idx,h in enumerate(family):rec[j+idx*5].append(h)
    write('paired','measure code delta se low high p sign_p better worse Holm7 Holm35 Holm35_sign',
          [r+[a,b] for r,a,b in zip(rec,adj,adj2)])

def correlations(d,ref):
    corr=[];bounds=[];mom=[];deletions=[];alternatives=[]
    for m,e in zip(M,E):
        a=data(d,m,12)
        b,t,i=a[:11,[0,4,5]].T
        x=b-t;y=i-b
        r,p=pear(x,y)
        scale,xy=moments(d,m)
        sums=[sum(v) for v in zip(*[(x,y,x*x,y*y,x*y) for x,y in xy])]
        sx,sy,sxx,syy,sxy=sums
        xx,yy,xy=11*sxx-sx*sx,11*syy-sy*sy,11*sxy-sx*sy
        assert abs(r-xy/math.sqrt(xx*yy))<1e-12
        mom.append([m,scale,11,*sums,xx,yy,xy])
        rr,pp=float(e['reported_r']),float(e['reported_p'])
        r12,p12=[ref[f'cor.12.{m}.{k}'] for k in 'rp']
        def omit(z):
            return np.array([pear(*(v for v in [row[:,0]-row[:,4],row[:,5]-row[:,0]]))[0]
                             for row in [np.delete(z,k,axis=0) for k in range(len(z))]])
        leave=omit(a);loo=omit(a[:11])
        deletions.append([m,leave.min(),leave.max(),sum(abs(leave-rr)<=.005),loo.min(),loo.max()])
        # The alternative signs and triples are a diagnostic search. No post-search tests.
        for n in [11,12]:
            z=a[:n].T
            rlist=[pear(z[h]-z[u],z[v]-z[h])[0] for h,u,v in itertools.permutations(range(6),3)]
            alternatives.append([m,n,120,sum(abs(np.array(rlist)-rr)<.005),
                       sum(abs(abs(np.array(rlist))-abs(rr))<.005),pear(b-t,i-t)[0] if n==11 else ''])
        rho,sp=stats.spearmanr(x,y)
        corr.append([m,rr,pp,r,p,*fisher(r,11),r12,p12,rho,sp])
        for n in (11,12):
            def tail(v):return 2*stats.t.sf(v*math.sqrt((n-2)/(1-v*v)),n-2)
            lo,hi=tail(abs(rr)+.005),tail(abs(rr)-.005)
            bounds.append([m,n,lo,hi,pp,int(lo<=pp+.0005 and hi>=pp-.0005)])
    write('correlations','measure paper_r paper_p r p lower upper r12 p12 spearman approx_p Holm7',
          [row+[adj] for row,adj in zip(corr,holm([row[4] for row in corr]))])
    write('display','measure n p_min p_max printed_p compatible',bounds)
    write('omissions','measure omit1of12_min omit1of12_max matches omit1of11_min omit1of11_max',deletions)
    write('alternatives','measure n ordered_triples matches matches_ignoring_sign corr_BminusA_IminusA_n11',alternatives)
    write('moments','measure multiplier n sx sy sxx syy sxy XX YY XY',mom)

def grids(d):
    rec=[]
    for m,den in [('VOWELS',36),('CONS',60)]:
        for n in [11,12]:
            z=data(d,m,n).ravel()
            for tol in (.005,.05,.5):
                rec.append([m,n,den,tol,len(z),sum(abs(z-100*np.rint(z*den/100)/den)>tol+1e-10)])
    write('trials','measure n nominal_trials tolerance_pp records outside',rec)
    checks=[]
    for code in [2,6]:
        x=data(d,'QSMD')[:,code-1]
        target=float(T[code-1]['QSMD'].split()[1])
        for h in (.005,.05):
            upper=max(np.std(x+h*np.array(s),ddof=1) for s in itertools.product([-1,1],repeat=11))
            checks.append([code,x.std(ddof=1),target,h,upper,int(upper>=target-.05)])
    write('precision','code sd printed half_unit largest_sd reaches_lower_edge',checks)
    # Direct region by phoneme contrasts. Both tasks expressed in percentage points.
    rows=[]
    for i,j in ((1,3),(2,3),(1,2)):
        y=data(d,'VOWELS')-data(d,'CONS')
        w=y[:,i]-y[:,j];se=w.std(ddof=1)/math.sqrt(11)
        h=stats.t.ppf(.975,10)*se
        rows.append([i+1,j+1,w.mean(),w.mean()-h,w.mean()+h,stats.ttest_1samp(w,0).pvalue])
    write('regional','region1 region2 difference low high p Holm3',[v+[p] for v,p in zip(rows,holm([t[-1] for t in rows]))])

if __name__=='__main__':
    d=load()
    check_table(d)
    ref=reference(d)
    # All 302 comparisons are performed in scratch memory. Keep the main sample only.
    write('python','key value',[(k,v) for k,v in sorted(ref.items()) if '.11.' in k])
    contrasts(d)
    correlations(d,ref)
    grids(d)
