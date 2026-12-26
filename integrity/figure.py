"""Three aggregate comparisons from the score-integrity extension."""
import csv
from pathlib import Path
import sys
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

folder=Path(sys.argv[1])
def read(stem):
    with (folder/(stem+'.csv')).open() as f:
        return [r for r in csv.DictReader(f) if r['n']=='11']

ink='#142D46'
gray='#43596D'
muted='#D7E1E6'
teal='#00786D'
orange='#AC451F'
mpl.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':gray,
                     'xtick.color':gray,'ytick.color':ink,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.left':False,
                     'axes.spines.bottom':False,'svg.hashsalt':'Berg2024'})
fig=plt.figure(figsize=(11.8,8.6),facecolor='white')
def label(x,y,s,size=11,c=ink,bold=False):
    fig.text(x,y,s,size=size,color=c,weight='bold' if bold else 'normal',va='center')
label(.04,.951,'Which patterns follow from the scoring rules?',21,bold=True)
label(.04,.905,'Berg et al. (2024)    /    11 listeners    /    6 programs    /    7 outcomes',11,gray)

def area(rect):
    ax=fig.add_axes(rect)
    ax.tick_params(length=0,pad=7,labelsize=10)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color=muted,linewidth=.8)
    return ax

label(.04,.83,'A    Scores near a fixed trial grid',13,bold=True)
label(.04,.785,'Count within ±0.05 percentage point, out of 66',10,gray)
ax=area([.197,.465,.246,.28])
d=read('denominators')
keys=[('VOWELS',36),('VOWELS',24),('CONS',60),('CONS',24)]
hits=[int(next(row['hits_05pp'] for row in d if row['measure']==k and int(row['trials'])==t)) for k,t in keys]
y=[3.35,2.45,1.15,.25]
ax.barh(y,hits,color=[ink,teal]*2,height=.58)
for i,v in enumerate(hits):
    ax.text(v-1.6,y[i],str(v),ha='right',va='center',color='white',weight='bold',size=11)
ax.set(yticks=y,yticklabels=['Vowels  ·  36 trials','Vowels  ·  24 trials','Consonants  ·  60 trials','Consonants  ·  24 trials'],xlim=(0,66),xticks=[0,22,44,66],ylim=(-.26,3.86))
label(.04,.393,'Navy shows the stated trial counts. Green shows',10,gray)
label(.04,.364,'one alternative. Other denominators can fit too.',10,gray)

label(.506,.83,'B    Correlation across programs',13,bold=True)
label(.506,.785,'Mean of 15 correlations with a shuffled reference',10,gray)
ax=area([.636,.465,.312,.28])
rows=[r for r in read('randomization') if r['statistic']=='profile_r']
names=['SRT','Vowels','Consonants','BKB-SIN','EasyQSMD','Quality','Difficulty']
for i,row in enumerate(rows):
    ax.plot([float(row['q025']),float(row['q975'])],[i,i],lw=7,color='#B5C7D3',solid_capstyle='round')
    r=float(row['observed'])
    ax.plot(r,i,marker='o',ms=9,mec='white',mew=1.3,color=teal)
    ax.text(max(r,float(row['q975']))+.042,i,f'{r:.2f}',va='center',size=10,weight='bold')
ax.set(xlim=(-.23,.99),xticks=[-.2,0,.2,.4,.6,.8],yticks=range(7),yticklabels=names,ylim=(6.6,-.6))
label(.506,.393,'Dots show observed averages. Bars span the middle 95%',10,gray)
label(.506,.364,'of 19,999 shuffles of listener labels within each program.',10,gray)

label(.04,.29,'C    Ten or more BKB-SIN scores equal to 23.5 dB under full blurring',13,bold=True)
label(.04,.248,'Conditional probability given total correct, across 24 settings for each scoring rule  ·  logarithmic scale',10,gray)
ax=area([.236,.123,.697,.093])
for i,(k,color) in enumerate([('SNR50',teal),('loss',orange)]):
    v=[float(r['conditional_ge_landmark']) for r in read('bkb_sensitivity') if r['scale']==k]
    assert len(v)==24
    ax.plot([min(v),max(v)],[i,i],lw=2,color=color)
    ax.scatter(v,[i]*len(v),s=49,facecolor=color,edgecolor='white',lw=.7,zorder=5)
ax.set_xscale('log')
ax.set(xlim=(1e-14,1),xticks=10.**np.arange(-14,1,2),yticks=[0,1],yticklabels=['SNR-50  ·  at ceiling','Adult loss  ·  interior'],ylim=(1.55,-.55))
label(.04,.037,'Dots represent assumed sentence and listener models. The stored scoring rule is unknown. These are model checks only.',10,gray)
for ext in ['png','svg']:
    fig.savefig(folder/('overview.'+ext),dpi=180,metadata={'Date':None} if ext=='svg' else {})
svg=folder/'overview.svg'
svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
