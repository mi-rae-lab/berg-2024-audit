"""Hypothetical rescoring stress tests, separate from the primary estimates."""
from pathlib import Path
import os
import sys
import numpy as np
from panel import load, save, M, ORIENT


def scenarios(m,x):
    yield 'unchanged', x
    if m in ('VOWELS','CONS'):
        for k in [24,36 if m=='VOWELS' else 60]:
            yield f'nearest_{k}', np.rint(x*k/100)*100/k
    elif m=='SRT':
        yield 'nearest_2dB',2*np.rint(x/2)
    elif m=='BKBSIN':
        yield 'plus_2.5',x+2.5
        # Treat all 23.5s alike.
        for v in [24,24.5,25,25.5,26]:
            yield f'landmark_to_{v}',np.where(x==23.5,v,x)
        yield 'remove_landmark',np.where(x==23.5,np.nan,x)
    elif m=='QSMD':
        yield 'limit_to_depths',np.clip(x,10,16)
        yield 'omit_22_23',np.where(x>=22,np.nan,x)
        yield 'omit_extrapolated',np.where((x<10)|(x>16),np.nan,x)


def summarize(x):
    b,a,g=x.T
    loss,benefit=b-a,g-b
    valid=np.isfinite(loss+benefit)
    good=valid.sum()
    result=[]
    for d in [loss,benefit]:
        subset=d[np.isfinite(d)]
        result.extend([len(subset),(0.0 if abs(subset.mean())<1e-12 else float(subset.mean())) if len(subset)>=4 else ''])
    r=''
    if good>=4 and loss[valid].std()>0 and benefit[valid].std()>0:
        r=float(np.corrcoef(loss[valid],benefit[valid])[0,1])
    return [*result,good,r]


def run():
    d=load()
    for n in [11,12]:
        for m,sign in zip(M,ORIENT):
            raw=np.array([[float(d[i,c][m]) for c in (1,5,6)] for i in range(1,n+1)])
            for label,x in scenarios(m,raw):
                reported=summarize(x*sign)
                if label=='plus_2.5':
                    assert np.allclose(reported,summarize(raw*sign))
                yield [n,m,label,np.sum(abs(x-raw)>1e-10),np.isnan(x).sum(),*reported]


if __name__=='__main__':
    os.environ['BERG_CSV']=sys.argv[1]
    save(Path(sys.argv[2]),'impact','n measure scenario changed omitted n_loss mean_loss n_benefit mean_benefit n_r r',run())
