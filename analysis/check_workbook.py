"""Read the released XLSX, check it against source CSVs, optionally recalculate disposable copies."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import argparse
import csv
import math
import os
import subprocess
import xml.etree.ElementTree as ET

SHEETS = 'Summary Guide Pearson Coupling Sensitivity TableIII Intervals Moments Reported Checks'.split()
BOOK = Path('workbook/Independent_Verification.xlsx')
RID = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
if not __debug__:
    raise RuntimeError('Assertions are required')


def layout(z):
    rel = {item.get('Id'): item.get('Target')
           for item in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
    sheets = ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')
    assert [s.get('name') for s in sheets] == SHEETS
    return {('xl/' + rel[s.get(RID)] if not rel[s.get(RID)].startswith('/')
             else rel[s.get(RID)][1:]): s.get('name') for s in sheets}


def read_book(file):
    values, formulas = {}, {}
    with ZipFile(file) as z:
        assert z.testzip() is None
        assert not any('externalLinks/' in p or p.endswith('.bin') for p in z.namelist())
        strings = [''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        for part, sheet in layout(z).items():
            for cell in ET.fromstring(z.read(part)).iterfind('.//{*}c'):
                key = sheet + '!' + cell.get('r')
                f, value, kind = cell.find('{*}f'), cell.findtext('{*}v'), cell.get('t', 'n')
                assert kind != 'e', (file.name, key, value)
                if f is not None:
                    assert value is not None and value != "" and '#REF!' not in (f.text or ''), key
                    formulas[key] = f.text or ''
                if kind == 'inlineStr':
                    value = ''.join(cell.find('{*}is').itertext())
                if value is None:
                    continue
                if kind == 's':
                    value = strings[int(value)]
                elif kind in ('n', 'b'):
                    value = float(value)
                    assert math.isfinite(value), key
                values[key] = value
    return values, formulas


def same(a, b, location, tol=1e-10):
    if isinstance(b, (int, float)):
        assert isinstance(a, (int, float)) and abs(a-b) <= tol, (location, a, b)
    else:
        assert a == b, (location, a, b)


def rows(name):
    with Path(name + '.csv').open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def index(path, *keys):
    records = rows(path)
    items = {tuple(r[k] for k in keys): r for r in records}
    assert len(items) == len(records), path
    return items


def baseline(values, formulas):
    assert len(formulas) == 1267
    refs = {}
    inputs = {}

    def source(cell, value):
        assert cell not in formulas and cell not in inputs, cell
        inputs[cell] = value
        same(values[cell], value, cell, 1e-7)

    def live(cell, value):
        assert cell in formulas, cell
        same(values[cell], value, cell, 1e-8)

    def reference(key, addr, value):
        assert key not in refs
        refs[key] = (addr, value)
        live(addr, value)

    measures = ['SRT', 'VOWELS', 'CONS', 'BKBSIN', 'QSMD', 'SOUNDQUALITY', 'DIFFICULTY']
    labels = dict(zip(measures, ['SRT', 'Vowels', 'Consonants', 'BKB-SIN', 'EasyQSMD',
                                 'Sound quality', 'Difficulty'], strict=True))
    endpoints = index('data/endpoints', 'measure')
    published = index('data/table3', 'code')
    table = index('results/table3', 'measure', 'condition', 'term')
    correlations = index('results/correlations', 'measure')
    moments = index('results/moments', 'measure')
    decomp = index('results/decomposition', 'measure')
    python = {r['key']: float(r['value']) for r in rows('results/python')}
    assert len(measures) == len(correlations) == len(endpoints) == len(moments) == len(decomp)
    assert len(table) == 84 and len(published) == 6
    for row, v in enumerate([11, 12, 0.05, 0.10], 8):
        source(f'Guide!C{row}', v)

    for i, m in enumerate(measures):
        j, h = i + 8, i + 56
        same(values[f'Summary!B{j}'], labels[m], m)
        sums = {}
        for code in range(1, 7):
            row = 7 + 6*i + code
            condition = published[str(code),]['condition']
            condition = 'All blurred' if code == 5 else condition
            for sheet in ('TableIII', 'Reported', 'Moments'):
                same(values[f'{sheet}!B{row}'], labels[m], row)
                same(values[f'{sheet}!C{row}'], condition, row)
            same(values[f'Moments!H{row}'], code, row)
            for k, (term, src, dst, status) in enumerate([('mean', 'D', 'E', 'H'), ('sd', 'F', 'G', 'I')]):
                t = table[m, str(code), term]
                printed = float(published[str(code),][m].split()[k])
                actual = float(t['computed'])
                same(float(t['printed']), printed, row)
                same(actual, python[f'table.11.{code}.{m}.{term}'], row)
                source(f'Reported!{"DE"[k]}{row}', printed)
                live(f'TableIII!{src}{row}', printed)
                reference(f'{m}.{code}.{term}', f'TableIII!{dst}{row}', actual)
                live(f'TableIII!{status}{row}', 'Match' if int(t['agrees']) else 'Differs')
            mu, sd = [float(table[m, str(code), key]['computed']) for key in ('mean', 'sd')]
            # The scores have at most two decimal places. Round away CSV formatting noise.
            sums[code] = round(11*mu, 2)
            source(f'Moments!D{row}', sums[code])
            source(f'Moments!E{row}', round(10*sd**2 + 11*mu**2, 4))

        d = {k: float(v) for k, v in decomp[m,].items() if k != 'measure' and v}
        for col, a, b, cov in [('C', 1, 5, d['covAB']), ('D', 1, 6, d['covBI']),
                               ('E', 5, 6, -d['minus_covAI'])]:
            source(f'Moments!{col}{h}', round(10*cov + sums[a]*sums[b]/11, 4))
        q = {k: float(v) for k, v in correlations[m,].items() if k != 'measure' and v}
        for col, key in [('C', 'r'), ('D', 'p')]:
            source(f'Reported!{col}{h}', float(endpoints[m,]['reported_' + key]))
            same(values[f'Reported!{col}{h}'], q['paper_' + key], m)
            same(q[key], python[f'cor.11.{m}.{key}'], m, 1e-9)
        source(f'Moments!F{h}', q['r12'])
        for col, key in zip('CDEFGH', ['paper_r','r','paper_p','p','r12','p12'], strict=True):
            live(f'Summary!{col}{j}', q[key])
        live(f'Summary!I{j}', 'Same' if (q['paper_p'] < .05) == (q['p'] < .05) else 'Differs')
        for col, metric in [('H', 'r'), ('I', 'p')]:
            live(f'Pearson!{col}{j+11}', 'Same' if round(q[metric], 2 if metric == 'r' else 3)
                 == q['paper_' + metric] else 'Differs')
        ref = moments[m,]
        scale = int(ref['multiplier'])
        n = int(ref['n'])
        assert n == 11
        live(f'Pearson!C{j}', n)
        for col, key in zip('DEFGH', ['sx','sy','XX','YY','XY'], strict=True):
            live(f'Pearson!{col}{j}', int(ref[key]) / (scale if col in 'DE' else n*scale**2))
        reference(m+'.r', f'Pearson!I{j}', q['r'])
        reference(m+'.p', f'Pearson!J{j}', q['p'])
        reference(m+'.all.p', f'Sensitivity!G{j}', q['p12'])
        reference(m+'.cov', f'Coupling!G{j+11}', d['covXY'])
        live(f'Coupling!J{j}', -d['max_error_variance']/d['minus_varB'])
        live(f'Coupling!J{j+11}', q['r'])
        v = -.10*d['minus_varB']
        adjusted = (d['covXY'] + v)/math.sqrt((d['varX'] - v)*(d['varY'] - v))
        live(f'Sensitivity!I{j+11}', adjusted)
        if m in ('SRT', 'BKBSIN'):
            reference(m+'.noise', f'Sensitivity!I{j+11}', adjusted)

    coeff = index('data/coefficients', 'measure', 'term')
    selected = [('DIFFICULTY', '5'), ('DIFFICULTY', '6'), ('SOUNDQUALITY', '4'),
                ('SOUNDQUALITY', '5'), ('SOUNDQUALITY', '3'), ('VOWELS', '2')]
    for i, (m, code) in enumerate(selected, 8):
        b, low, upper = [float(coeff[m, code][k]) for k in ['beta','lower','upper_as_set']]
        for col, number in zip('DEF', [b, low, abs(upper)], strict=True):
            source(f'Reported!{col}{i+59}', number)
            live(f'Intervals!{col}{i}', number)
        live(f'Intervals!G{i}', -abs(upper))
        plus, minus = low <= b <= abs(upper), low <= b <= -abs(upper)
        for col, yes in zip('HIJ', (plus, minus, not (plus or minus)), strict=True):
            live(f'Intervals!{col}{i}', 'Yes' if yes else 'No')
        reference(f'{m}.{code}.gap', f'Intervals!H{i+10}', python[f'beta.11.{code}.{m}'])

    assert len(refs) == 120
    for i in range(8, 128):
        k = values[f'Checks!B{i}']
        addr, expected = refs.pop(k)
        same(values[f'Checks!G{i}'], addr, k)
        assert formulas[f'Checks!C{i}'].replace('$','').replace("'",'') == addr, k
        live(f'Checks!C{i}', expected)
        assert f'Checks!D{i}' not in formulas
        same(values[f'Checks!D{i}'], expected, k, 1e-8)
        live(f'Checks!E{i}', 0)
        live(f'Checks!F{i}', 'Match')
    assert not refs
    source('Checks!C129', 1e-6)
    for k, v in [('Checks!E129', 0), ('Checks!G129', 120), ('Summary!C22', 42),
                 ('Summary!C23', 40), ('Summary!C24', 0), ('TableIII!E52', 0)]:
        live(k, v)
    return len(inputs)


def disposable(dst, changes):
    # Never edit the distribution. Remove every formula cache, even on the unaltered control.
    changed = set()
    with ZipFile(BOOK) as src, ZipFile(dst, 'w', ZIP_DEFLATED) as out:
        sheets = layout(src)
        for part in src.namelist():
            raw = src.read(part)
            if part in sheets:
                tree = ET.fromstring(raw)
                for c in tree.iterfind('.//{*}c'):
                    key = sheets[part] + '!' + c.get('r')
                    v = c.find('{*}v')
                    if c.find('{*}f') is not None:
                        c.remove(v)
                        c.attrib.pop('t', None)
                    elif key in changes:
                        changed.add(key)
                        if changes[key] is None:
                            c.remove(v)
                        else:
                            v.text = str(changes[key])
                raw = ET.tostring(tree, encoding='utf-8', xml_declaration=True)
            out.writestr(part, raw)
    assert set(changes) == changed


def recalculate(values, formulas):
    bv = values['Summary!D11']
    x, y, xy = [values['Pearson!'+col+'11'] for col in 'FGH']
    # Increasing sum(B*I) by one raises CP(X,Y) by one and reduces SS(Y) by two.
    new_r = (xy+1)/math.sqrt(x*(y-2))
    cases = {
        'control': ({}, {}),
        'product': ({'Moments!D59':values['Moments!D59']+1},
                    {'Summary!D11':new_r, 'Checks!F105':'Review', 'Summary!D8':values['Summary!D8']}),
        'blank': ({'Moments!C59':None}, {'Summary!D11':'n.a.', 'Checks!F105':'Review'}),
        'zero': ({'Moments!D8':0}, {'TableIII!E8':0, 'Summary!C22':41}),
        'threshold': ({'Guide!C10':.001}, {'Summary!I11':'Same', 'Summary!D11':bv}),
        'noise': ({'Guide!C11':0}, {'Sensitivity!I22':bv, 'Sensitivity!J22':'Yes', 'Checks!E129':2}),
        'infeasible': ({'Guide!C11':1}, {'Sensitivity!I22':'n.a.', 'Sensitivity!J22':'No'}),
        'interval': ({'Reported!D67':-.84}, {'Intervals!J8':'No', 'Intervals!J10':'Yes'}),
        'sample': ({'Guide!C8':0}, {'Summary!D11':'n.a.', 'Summary!G11':values['Summary!G11']}),
    }
    with TemporaryDirectory() as temp:
        w = Path(temp).resolve()
        (w/'out').mkdir()
        for name, (edits, _) in cases.items():
            disposable(w/(name+'.xlsx'), edits)
        def convert(src):
            # Separate profiles prevent an existing office session from taking over.
            home = w/('run-' + src.stem)
            profile = home/'profile'
            (profile/'user').mkdir(parents=True)
            (profile/'user'/'registrymodifications.xcu').write_text(
                '<oor:items xmlns:oor="http://openoffice.org/2001/registry">'
                '<item oor:path="/org.openoffice.Office.Calc/Formula/Load">'
                '<prop oor:name="OOXMLRecalcMode" oor:op="fuse"><value>0</value></prop>'
                '</item></oor:items>', encoding='utf-8')
            subprocess.run(['soffice', '-env:UserInstallation='+profile.as_uri(), '--headless',
                            '--convert-to', 'xlsx:Calc MS Excel 2007 XML', '--outdir', w/'out', src],
                           cwd=home, env=dict(os.environ, HOME=str(home), TMPDIR=str(home)),
                           check=True, capture_output=True, timeout=240)
            assert (w/'out'/src.name).is_file(), src.name

        with ThreadPoolExecutor(max_workers=min(5, os.cpu_count() or 1)) as workers:
            list(workers.map(convert, sorted(w.glob('*.xlsx'))))
        for name, (_, expected) in cases.items():
            actual, cells = read_book(w/'out'/(name+'.xlsx'))
            assert cells.keys() == formulas.keys(), name
            if name == 'control':
                baseline(actual, cells)
                for key in formulas:
                    same(actual[key], values[key], key, 1e-6)
            for key, value in expected.items():
                assert key in cells
                same(actual[key], value, (name, key), 1e-8)
    print('LibreOffice recalculated all formulas from empty caches. Control and eight changed copies passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--office', action='store_true')
    args = parser.parse_args()
    values, formulas = read_book(BOOK)
    count = baseline(values, formulas)
    print(f'XLSX. {len(SHEETS)} tabs, {count} inputs, {len(formulas)} formulas and 120 reference checks passed.')
    if args.office:
        recalculate(values, formulas)
