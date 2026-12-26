"""Generate the nine English audit plates, chart tables and vector atlas.

Run with the pinned environment from the repository root after the numerical
analysis. All graphics are based on aggregate tables and model scenarios.
"""
import csv
import gc
import html
import os
from pathlib import Path
import math

os.environ['SOURCE_DATE_EPOCH'] = '0'
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

OUT = Path('plates')
OUT.mkdir(exist_ok=True)
NAVY, TEXT, MUTED = '#102E44', '#23475A', '#496271'
TEAL, RED, BLUE = '#006B66', '#A33C19', '#255E88'
RULE, WASH, MINT, PEACH = '#CDDCDF', '#F1F5F7', '#E0F2EF', '#FFF0E5'
FONT = 'DejaVu Sans'
plt.rcParams.update({
    'text.color': NAVY, 'font.family': FONT, 'font.size': 10,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.spines.bottom': False, 'axes.spines.left': False,
    'axes.labelcolor': TEXT, 'xtick.color': MUTED, 'ytick.color': MUTED,
    'figure.facecolor': 'white', 'figure.dpi': 100, 'savefig.facecolor': 'white',
    'pdf.fonttype': 42, 'svg.fonttype': 'path', 'svg.hashsalt': 'berg-atlas-1',
    'text.parse_math': False,
})
PDF_METADATA = {'Creator': 'Matplotlib', 'Producer': 'Matplotlib',
                'CreationDate': None, 'ModDate': None, 'Author': None}
DOI = 'Berg et al. (2024)    /    doi.org/10.1121/10.0034603'


def read(path):
    with open(path, encoding='utf-8') as src:
        return list(csv.DictReader(src))


def index(path, field):
    rows = read(path)
    by_id = {r[field]: r for r in rows}
    assert len(by_id) == len(rows)
    return by_id


def line(fig, x1, y1, x2, y2, color=RULE, width=.75):
    fig.add_artist(Line2D([x1, x2], [y1, y2], transform=fig.transFigure,
                          lw=width, color=color, solid_capstyle='butt'))


def fill(fig, x, y, w, h, color, z=-2):
    fig.add_artist(Rectangle((x, y), w, h, transform=fig.transFigure,
                             color=color, ec='none', zorder=z))


def label(fig, x, y, text, size=10.5, color=NAVY, bold=False, align='left', **kw):
    return fig.text(x, y, text, fontsize=size, color=color, va='center',
                    weight='bold' if bold else 'normal', ha=align, **kw)


def page(letter, topic, title, sub, notes, locator):
    fig = plt.figure(figsize=(11, 7.2))
    label(fig, .047, .949, 'COCHLEAR IMPLANTS    /    EVIDENCE REVIEW', 9.5, TEAL, True)
    label(fig, .953, .949, topic.upper() + '    /    ' + letter, 9.5, TEAL, True, 'right')
    line(fig, .047, .919, .953, .919, NAVY, 1.1)
    label(fig, .045, .862, title, 20.3, NAVY, True)
    label(fig, .047, .799, sub, 11.4, TEXT)
    line(fig, .047, .165, .953, .165, NAVY)
    for i, text in enumerate(notes):
        label(fig, .047, .131-.037*i, text, 9.9, TEXT)
    label(fig, .047, .039, DOI, 8.7, MUTED)
    label(fig, .953, .039, locator, 8.7, MUTED, True, 'right')
    return fig


def plot(fig, box, limits, ticks, ylimits=(0, 1), zero=True):
    ax = fig.add_axes(box, facecolor='none')
    ax.set(xlim=limits, ylim=ylimits, xticks=ticks, yticks=[])
    ax.tick_params(axis='x', length=0, pad=7, labelsize=10)
    ax.set_axisbelow(True)
    ax.grid(axis='x', color=RULE, lw=.75)
    if zero:
        ax.axvline(0, color=TEXT, lw=1.1, zorder=1)
    return ax


def band(ax, y, low, high, estimate, color, marker='o', open_mark=False):
    ax.plot([low, high], [y, y], lw=1.7, color=color, marker='|',
            ms=9, mew=1.5, solid_capstyle='butt')
    ax.plot([estimate], [y], ls='', color=color, marker=marker,
            mfc='white' if open_mark else color, mew=1.55, ms=6.7)


def finish(pdf, fig, name, rows):
    # Check the page bounds in addition to visual review of the rendered PDF.
    fig.canvas.draw()
    for text in fig.texts:
        extent = text.get_window_extent().transformed(fig.transFigure.inverted())
        assert extent.xmin > .013 and extent.xmax < .987, (name, text.get_text(), extent)
    assert rows and all(row.keys() == rows[0].keys() for row in rows)
    with (OUT/(name+'.csv')).open('w', encoding='utf-8', newline='') as out:
        wr = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
        wr.writeheader()
        wr.writerows(rows)
    pdf.savefig(fig)
    title, sub = fig.texts[2].get_text(), fig.texts[3].get_text()
    alt = ' '.join([sub, fig.texts[4].get_text(), fig.texts[5].get_text()])
    fig.savefig(OUT/(name+'.pdf'), metadata={**PDF_METADATA, 'Title': title, 'Subject': alt})
    fig.savefig(OUT/(name+'.svg'), metadata={'Date': None, 'Creator': 'Matplotlib'})
    # Alternative text accompanies outlined vector glyphs. Strip trailing
    # spaces emitted by the path backend while keeping line separators.
    path = OUT/(name+'.svg')
    svg = path.read_text(encoding='utf-8')
    svg = svg.replace(' <metadata>', f' <title>{html.escape(title)}</title>\n <desc>{html.escape(alt)}</desc>\n <metadata>', 1)
    path.write_text(''.join(s.rstrip()+'\n' for s in svg.splitlines()), encoding='utf-8')
    fig.savefig(OUT/(name+'.png'), dpi=600, metadata={'Software': 'Matplotlib'})
    plt.close(fig)
    gc.collect()


END = index('data/endpoints.csv', 'measure')
COND = index('data/table3.csv', 'code')
CORR = index('results/correlations.csv', 'measure')
PAIR = {(r['measure'], r['code']): r for r in read('results/paired.csv')}
assert len(CORR) == len(END) == 7 and len(PAIR) == 35


def signed(x, precision=2):
    if abs(float(x)) < .5*10**-precision:
        return f'{0:.{precision}f}'
    return f'{float(x):+.{precision}f}'.replace('-', '−')


def ptext(p):
    return '<0.001' if float(p) < .001 else f'{float(p):.3f}'


def interval(l, u):
    return f'[{signed(l)},  {signed(u)}]'


def gridhead(fig, cols, row=.725):
    for x, text, align, *colors in cols:
        label(fig, x, row, text, 9.6, colors[0] if colors else MUTED, True, align)
    line(fig, .047, row-.029, .953, row-.029)


def panel_rows(fig):
    for j, (key, m) in enumerate(END.items()):
        y = .696-(j+.5)*.063
        if j % 2:
            fill(fig, .047, y-.0315, .906, .063, WASH)
        label(fig, .054, y, m['label'], 10.6, NAVY, True)
        yield key, y, 6.5-j


def dot(ax, x, y, color, marker='o', hollow=False, ms=6.5):
    ax.plot(x, y, ls='', marker=marker, mfc='white' if hollow else color, ms=ms,
            mec=color, mew=1.4, zorder=4, clip_on=False)


def correlations(pdf):
    fig = page('A', 'Change scores', 'How closely do the seven correlations agree?',
               'Pearson r for baseline minus all blurred and IGES minus baseline. Circles show estimates for 11 listeners.',
               ['Open squares show published r. Whiskers show pointwise 95% Fisher intervals. The final column adjusts seven p values.',
                'Positive r would link greater loss to greater benefit. Reversing both differences on lower-is-better tasks preserves r.'],
               'Section III.H   /   OSF scores, conditions 1, 5 and 6')
    gridhead(fig, [(.054, 'Outcome', 'left'), (.384, 'Pearson r', 'center'),
                   (.644, 'Paper r', 'right', RED), (.730, 'Audit r', 'right', TEAL),
                   (.835, 'Audit p', 'right'), (.945, 'Holm p', 'right')])
    ax = plot(fig, [.204, .255, .36, .441], (-1, 1), [-1, -.5, 0, .5, 1], (0, 7))
    rows = []
    for key, y, z in panel_rows(fig):
        r = CORR[key]
        low, high, value = (float(r[k]) for k in ('lower', 'upper', 'r'))
        assert -1 <= low < value < high <= 1
        dot(ax, float(r['paper_r']), z+.18, RED, 's', True, 5.4)
        band(ax, z-.13, low, high, value, TEAL)
        for x, txt, color in [(.644, signed(r['paper_r']), RED), (.730, signed(value, 3), TEAL),
                              (.835, ptext(r['p']), TEXT), (.945, ptext(r['Holm7']), TEXT)]:
            label(fig, x, y, txt, 10.7, color, x < .75, 'right')
        rows.append(dict(n_audit=11, **{k: r[k] for k in
                         ['measure', 'paper_r', 'paper_p', 'r', 'lower', 'upper', 'p', 'Holm7']}))
    finish(pdf, fig, 'A_correlations', rows)


def changes_for(m, code):
    r = PAIR[m, code]
    unit = END[m]['unit'].replace('percentage points', 'pp')
    d, l, h = map(float, (r['delta'], r['low'], r['high']))
    if END[m]['better'] == 'lower':
        d, l, h = -d, -h, -l
    return dict(n=11, **r, unit=unit, better_direction=END[m]['better'],
                oriented_mean=d, oriented_lower=l, oriented_upper=h)


def iges(pdf):
    fig = page('B', 'Image-guided electrode selection', 'IGES changes across seven outcomes',
               'Positive changes favor IGES over baseline. The paired t intervals use 11 listeners and the units shown in each row.',
               ['The dashed line marks p = 0.05. Circles show raw two-sided p values. Open squares show Holm adjustment for seven tests.',
                'Intervals are pointwise. The last column adjusts all 35 paired contrasts. Percentage points are abbreviated pp.'],
               'Table III conditions   /   OSF scores, IGES vs baseline')
    gridhead(fig, [(.054, 'Outcome', 'left'), (.288, 'Unit', 'right'), (.360, 'Mean', 'right'),
                   (.538, '95% interval', 'right'), (.664, 'p  (log scale)', 'center'),
                   (.813, 'Raw', 'right', TEAL), (.879, 'Holm 7', 'right', RED),
                   (.949, 'Holm 35', 'right')])
    ax = plot(fig, [.581, .255, .167, .441], (.02, 1), [], (0, 7), False)
    ax.set_xscale('log')
    ax.set_xticks([.02, .1, .3, 1], ['.02', '.1', '.3', '1'])
    ax.minorticks_off()
    ax.axvline(.05, color=MUTED, lw=1.15, ls='--')
    rows = []
    for m, y, z in panel_rows(fig):
        r = changes_for(m, '6')
        rows.append(r)
        p, q = map(float, [r['p'], r['Holm7']])
        assert .02 < p <= q <= 1
        ax.plot([p, q], [z+.13, z-.13], color=MUTED, lw=1)
        dot(ax, p, z+.13, TEAL, 'o', ms=5.4)
        dot(ax, q, z-.13, RED, 's', True, 5.1)
        label(fig, .288, y, r['unit'], 9.2, TEXT, False, 'right')
        label(fig, .360, y, signed(r['oriented_mean']), 10.3, NAVY, True, 'right')
        label(fig, .538, y, interval(r['oriented_lower'], r['oriented_upper']), 10.3, TEXT, False, 'right')
        for x, k, color in [(.813, 'p', TEAL), (.879, 'Holm7', RED), (.949, 'Holm35', TEXT)]:
            label(fig, x, y, ptext(r[k]), 10.1, color, False, 'right')
    finish(pdf, fig, 'B_IGES', rows)


def bkbsin(pdf):
    fig = page('C', 'BKB-SIN', 'Mean benefit and correlation ask different questions',
               'Both estimates use the same 11 listeners. Lower BKB-SIN scores indicate better performance in noise.',
               ['Loss = A − B. Benefit = B − I. B denotes baseline, I denotes IGES and A denotes all blurred.',
                'Intervals are pointwise. Holm adjustment uses separate families of seven IGES contrasts and seven correlations.'],
               'Sections III.D and III.H   /   OSF scores')
    pair, r = changes_for('BKBSIN', '6'), CORR['BKBSIN']
    mean, low, high = [pair[k] for k in ('oriented_mean', 'oriented_lower', 'oriented_upper')]
    corr, lo, hi = [float(r[k]) for k in ('r', 'lower', 'upper')]
    assert -1 < low < mean < high < 4 and -1 < lo < corr < hi < 1
    line(fig, .5, .73, .5, .227)
    for x, title, subtitle, color, number, ci, bounds, ticks, test, detail, note in [
        (.047, 'How much did IGES help on average?', 'Mean benefit   /   dB SNR loss', TEAL,
         signed(mean), (low, high, mean), (-1, 4), [-1, 0, 1, 2, 3, 4],
         'Paired t', f'Paired p = {ptext(pair["p"])}     Holm p = {ptext(pair["Holm7"])}',
         f'{pair["better"]} better,  {11-int(pair["better"])-int(pair["worse"])} tied,  {pair["worse"]} worse'),
        (.534, 'Did greater loss go with greater benefit?', 'Loss versus benefit   /   Pearson r', BLUE,
         signed(corr, 3), (lo, hi, corr), (-1, 1), [-1, -.5, 0, .5, 1],
         'Fisher', f'Pearson p = {ptext(r["p"])}     Holm p = {ptext(r["Holm7"])}',
         f'Published r = {signed(r["paper_r"])}     p = {ptext(r["paper_p"])}')]:
        label(fig, x, .695, title, 12, NAVY, True)
        label(fig, x, .634, subtitle, 10.8, MUTED)
        label(fig, x, .546, number, 22, color, True)
        label(fig, x+.41, .542, test+' 95% CI   '+interval(*ci[:2]), 10.7, TEXT, False, 'right')
        ax = plot(fig, [x+.021, .412, .37, .084], bounds, ticks)
        band(ax, .50, *ci, color)
        label(fig, x, .310, detail, 11.3, color, True)
        label(fig, x, .246, note, 10.9, TEXT)
    finish(pdf, fig, 'C_BKBSIN', [
        dict(quantity='mean benefit', n=11, unit=pair['unit'], method='paired t', value=mean,
             lower=low, upper=high, p=pair['p'], Holm7=pair['Holm7'], paper_r='', paper_p='',
             better=pair['better'], tied=11-int(pair['better'])-int(pair['worse']), worse=pair['worse']),
        dict(quantity='loss vs benefit', n=11, unit='Pearson r', method='Fisher interval',
             value=r['r'], lower=r['lower'], upper=r['upper'], p=r['p'], Holm7=r['Holm7'],
             paper_r=r['paper_r'], paper_p=r['paper_p'], better='', tied='', worse='')])


def omissions(pdf):
    fig = page('D', 'Omission sensitivity', 'Can a single omission recover the reported r?',
               'Ranges cover all ways to omit one of 12 listeners (upper bar) or one of the main 11 (lower bar). Squares show paper r.',
               ['Hits count 11-listener subsets within 0.005 of the printed r. One matches SRT. None matches any other outcome.',
                'Each bar spans discrete results. Interior values can be unattainable. These ranges describe sensitivity to omission.'],
               'Section III.H   /   OSF scores, one omission at a time')
    gridhead(fig, [(.054, 'Outcome', 'left'), (.365, 'Pearson r', 'center'),
                   (.61, 'Paper r', 'right', RED), (.761, '12 → 11', 'right', TEAL),
                   (.893, '11 → 10', 'right', BLUE), (.95, 'Hits', 'right')])
    ax = plot(fig, [.204, .255, .329, .441], (-1, 1), [-1, -.5, 0, .5, 1], (0, 7))
    rows, src = [], index('results/omissions.csv', 'measure')
    for key, y, z in panel_rows(fig):
        r, target = src[key], CORR[key]['paper_r']
        for n, yoff, x, color in [(12, .220, .761, TEAL), (11, -.220, .893, BLUE)]:
            a, b = map(float, [r[f'omit1of{n}_min'], r[f'omit1of{n}_max']])
            ax.plot([a, b], [z+yoff]*2, color=color, lw=1.75, marker='|', ms=6, mew=1.55)
            label(fig, x, y, f'{signed(a)} to {signed(b)}', 9.6, color, False, 'right')
        dot(ax, float(target), z, RED, 's', True, 5.8)
        label(fig, .61, y, signed(target), 10.6, RED, True, 'right')
        label(fig, .95, y, r['matches'], 10.7, NAVY, True, 'right')
        rows.append(dict(**r, paper_r=target, tolerance=.005))
    assert sum(int(r['matches']) for r in rows) == 1
    finish(pdf, fig, 'D_omissions', rows)


def changes(pdf):
    fig = page('E', 'Paired contrasts', 'Which programs changed performance?',
               'Mean change from baseline for 11 listeners. Positive values indicate better performance. Each row has its own units.',
               ['Apical through All specify where blurring occurred. A star marks a paired t result below 0.05 after Holm adjustment.',
                'A dagger marks a sign-flip result below 0.05 after Holm adjustment. Each method covers all 35 contrasts. pp = percentage points.'],
               'Table III conditions   /   OSF scores')
    codes = '23456'
    xs = np.linspace(.363, .890, 5)
    gridhead(fig, [(.054, 'Outcome', 'left'), (.281, 'Unit', 'right')] +
             [(x, COND[c]['condition'], 'center') for x, c in zip(xs, codes)])
    rows = []
    for m, y, _ in panel_rows(fig):
        for j, (x, code) in enumerate(zip(xs, codes)):
            r = changes_for(m, code)
            if not j:
                label(fig, .281, y, r['unit'], 9.4, TEXT, False, 'right')
            t, flip = [float(r[k]) < .05 for k in ('Holm35', 'Holm35_sign')]
            marks = ('*' if t else '') + ('†' if flip else '')
            value = r['oriented_mean']
            if marks:
                fill(fig, x-.0635, y-.028, .127, .056, PEACH if value < 0 else MINT, -1)
            label(fig, x, y, signed(value), 11.1, RED if value < -.005 else TEAL if value >= .005 else TEXT,
                  bool(marks), 'center')
            if marks:
                label(fig, x+.042, y+.007, marks, 9.2, NAVY, True)
            rows.append(dict(**r, condition=COND[code]['condition'], Holm35_t_reject=int(t),
                             Holm35_sign_reject=int(flip)))
    finish(pdf, fig, 'E_changes', rows)


def regions(pdf):
    fig = page('F', 'Regional contrasts', 'How does the vowel–consonant gap vary by region?',
               'Each estimate compares the vowel minus consonant recognition gap in two blurring conditions for 11 listeners.',
               ['Negative values indicate a smaller vowel minus consonant gap in the first region. Both tasks use percentage points.',
                'Whiskers show pointwise 95% paired t intervals. Holm adjustment covers these three exploratory comparisons.'],
               'Sections III.B and III.C   /   OSF scores')
    gridhead(fig, [(.054, 'First − second', 'left'), (.401, 'Difference in gaps  (percentage points)', 'center'),
                   (.656, 'Mean', 'right'), (.848, '95% interval', 'right'),
                   (.945, 'Holm p', 'right')])
    ax = plot(fig, [.233, .282, .353, .414], (-50, 30), [-50, -30, -10, 0, 10, 30], (0, 3))
    rows = []
    for j, r in enumerate(read('results/regional.csv')):
        first, second = r['region1'], r['region2']
        y, z = .696-(j+.5)*.138, 2.5-j
        if j == 1:
            fill(fig, .047, y-.069, .906, .138, WASH)
        label(fig, .054, y, COND[first]['condition']+' − '+COND[second]['condition'].lower(), 11.8, NAVY, True)
        delta, low, high = [float(r[k]) for k in ['difference', 'low', 'high']]
        assert -50 < low < delta < high < 30
        def gap_change(code):
            return float(PAIR['VOWELS', code]['delta']) - float(PAIR['CONS', code]['delta'])
        assert abs(gap_change(first)-gap_change(second)-delta) < 1e-7
        band(ax, z, low, high, delta, TEAL)
        label(fig, .656, y, signed(delta), 11.4, TEAL, True, 'right')
        label(fig, .848, y, interval(low, high), 10.8, TEXT, False, 'right')
        label(fig, .945, y, ptext(r['Holm3']), 11.2, TEXT, False, 'right')
        rows.append(dict(**r, n=11, first=COND[first]['condition'], second=COND[second]['condition'],
                         unit='percentage points'))
    finish(pdf, fig, 'F_regions', rows)


def intervals(pdf):
    fig = page('G', 'Reporting check', 'Two coefficients fall outside either interval reading',
               'Squares show the reported coefficients. Bars use the printed limit magnitudes with both signs for the second limit.',
               ['These are rating differences in the published models. A conventional two-sided Wald interval would contain its coefficient.',
                'Both sign readings fail that check. The original output could clarify the signs, limits and interval method.'],
               'Sections III.F and III.G   /   Printed model results')
    gridhead(fig, [(.054, 'Outcome', 'left'), (.228, 'Limit 2', 'right'),
                   (.476, 'Coefficient and 95% limits as printed', 'center'),
                   (.748, 'β', 'right', RED), (.945, 'Interval reading', 'right')])
    ax = plot(fig, [.265, .262, .424, .434], (-8, 8), [-8, -6, -4, -2, 0, 2, 4, 6, 8], (0, 4))
    rows = []
    coeff = {(r['measure'], r['term']): r for r in read('data/coefficients.csv')}
    fill(fig, .047, .262, .906, .217, WASH)
    for j, (m, code) in enumerate([('SOUNDQUALITY', '4'), ('DIFFICULTY', '5')]):
        row = coeff[m, code]
        beta, lower, magnitude = [float(row[k]) for k in ['beta', 'lower', 'upper_as_set']]
        center = .696-(j+.5)*.217
        label(fig, .054, center+.021, END[m]['label'], 11, NAVY, True)
        label(fig, .054, center-.022, COND[code]['condition']+' blurred', 10, TEXT)
        for k, sign in enumerate([1, -1]):
            y, z = .696-(j*2+k+.5)*.1085, 3.5-j*2-k
            upper = sign*magnitude
            assert -8 < lower <= upper < 8 and not lower <= beta <= upper
            ax.plot([lower, upper], [z, z], color=TEAL, marker='|', ms=11, lw=2.35, mew=1.9)
            dot(ax, beta, z, RED, 's', ms=7)
            label(fig, .228, y, signed(upper), 10.8, TEAL, True, 'right')
            label(fig, .748, y, signed(beta), 11.2, RED, True, 'right')
            label(fig, .945, y, interval(lower, upper), 11, TEXT, False, 'right')
            rows.append(dict(**row, condition=COND[code]['condition'], upper_reading=upper,
                             contains_beta=int(lower <= beta <= upper)))
    finish(pdf, fig, 'G_intervals', rows)


def precision(pdf):
    fig = page('H', 'Rounding check', 'Can the printed r and p come from one sample size?',
               'For each printed r, the two ranges show possible two-sided Pearson p values under conventional rounding.',
               ['Yes means overlap with the printed p ± 0.0005. We allow r ± 0.005. Neither sample size fits all seven printed pairs.',
                'This test uses the displayed numbers alone. It cannot identify the sample or calculation used by the authors.'],
               'Section III.H   /   Printed r and p values')
    gridhead(fig, [(.054, 'Outcome', 'left'), (.265, 'Paper r', 'right'), (.350, 'Paper p', 'right'),
                   (.486, 'p range at n = 11', 'center'), (.635, 'Fits?', 'center'),
                   (.767, 'p range at n = 12', 'center'), (.917, 'Fits?', 'center')])
    data = {(r['measure'], r['n']): r for r in read('results/display.csv')}
    rows = []
    for key, y, _ in panel_rows(fig):
        r = CORR[key]
        label(fig, .265, y, signed(r['paper_r']), 10.9, TEXT, True, 'right')
        label(fig, .350, y, ptext(r['paper_p']), 10.9, TEXT, True, 'right')
        for n, x in [('11', .486), ('12', .767)]:
            a = data[key, n]
            lo, hi, pp = map(float, [a['p_min'], a['p_max'], a['printed_p']])
            ok = lo <= pp+.0005 and hi >= pp-.0005
            assert ok == bool(int(a['compatible']))
            label(fig, x, y, f'{lo:.5f} – {hi:.5f}', 10.6, TEXT, False, 'center')
            fill(fig, x+.116, y-.023, .067, .046, MINT if ok else PEACH, -1)
            label(fig, x+.149, y, 'Yes' if ok else 'No', 10.6, TEAL if ok else RED, True, 'center')
            rows.append(dict(**a, printed_r=r['paper_r'], r_tolerance=.005, p_tolerance=.0005))
    finish(pdf, fig, 'H_precision', rows)


def coupling(pdf):
    fig = page('I', 'Shared baseline', 'How sensitive is r to hypothetical baseline error?',
               'For baseline − all blurred versus IGES − baseline, assume independent additive error only at baseline.',
               ['Each curve stops at the largest variance consistent with a positive semidefinite covariance matrix for the three scores.',
                'This exercise holds the sample moments fixed for 11 listeners. It supplies no estimate of reliability or error variance.'],
               'Section III.H   /   OSF moments and sensitivity model')
    src, paths = index('results/decomposition.csv', 'measure'), read('results/coupling.csv')
    rows = []
    ax = plot(fig, [.108, .301, .49, .393], (-.002, .46), [], (-1, .55), False)
    ax.set_xticks([0, .1, .2, .3, .4], ['0%', '10%', '20%', '30%', '40%'])
    ax.set_yticks([-1, -.75, -.5, -.25, 0, .25, .5])
    ax.tick_params(axis='y', length=0, pad=7)
    ax.grid(axis='y', color=RULE, lw=.65)
    ax.axhline(0, color=TEXT, lw=1.15)
    label(fig, .108, .732, 'Implied Pearson r', 10.2, MUTED, True)
    label(fig, .35, .213, 'Share of baseline variance attributed to error', 10.3, TEXT, True, 'center')
    line(fig, .63, .221, .63, .738)
    for i, (key, color, marker, style) in enumerate([('BKBSIN', TEAL, 'o', '-'), ('SRT', BLUE, 's', '--')]):
        a = src[key]
        records = [p for p in paths if p['measure'] == key]
        x = np.array([float(p['fraction_of_baseline_variance']) for p in records])
        y = np.array([float(p['corrected_r']) for p in records])
        assert len(x) == 101 and np.all(np.diff(x) > 0)
        assert max(x) < .46 and max(y) < .55 and min(y) > -1
        zero = float(a['zero_fraction'])
        feasible = a['zero_feasible'] == '1'
        assert (0 <= zero <= x[-1]) == feasible
        ax.plot(x, y, color=color, lw=2.15, ls=style)
        for pos in [0, -1]:
            dot(ax, x[pos], y[pos], color, marker, ms=6.2)
        top = .685-i*.255
        label(fig, .661, top, END[key]['label']+('   /   solid' if not i else '   /   dashed'), 12.2, color, True)
        label(fig, .661, top-.062, f'r moves from {signed(y[0], 3)} to {signed(y[-1], 3)}', 10.9, TEXT)
        label(fig, .661, top-.116, f'Feasible share up to {x[-1]:.2%}', 10.7, TEXT)
        if feasible:
            dot(ax, zero, 0, color, 'o', True, ms=7)
            note = f'Zero at {zero:.2%} of variance'
        else:
            note = 'Zero lies outside the feasible range'
        label(fig, .661, top-.17, note, 10.7, color, True)
        for p in records:
            h = float(p['error_variance'])
            predicted = (float(a['covXY'])+h)/math.sqrt((float(a['varX'])-h)*(float(a['varY'])-h))
            assert abs(predicted-float(p['corrected_r'])) < 1e-8
            rows.append(dict(**p, n=11, **{k: a[k] for k in ['covXY', 'varX', 'varY', 'minus_varB',
                                  'max_error_variance', 'zero_fraction', 'zero_feasible']}))
    finish(pdf, fig, 'I_coupling', rows)


if __name__ == '__main__':
    meta = {**PDF_METADATA, 'Title': 'Cochlear implants | Berg et al. (2024) | Nine audit plates'}
    with PdfPages(OUT/'atlas.pdf', metadata=meta) as book:
        for render in (correlations, iges, bkbsin, omissions, changes, regions, intervals, precision, coupling):
            render(book)
        assert book.get_pagecount() == 9
