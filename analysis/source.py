"""Check numeric transcriptions against the PMC rendition and the file provider."""
import re,sys,html,json,hashlib
from pathlib import Path
from inputs import load,E,M,T,rows,HASH

def clean(t):
    return ' '.join(html.unescape(re.sub('<[^>]+>',' ',t)).split()).replace('–','-').replace('−','-')
def verify(base):
    ref=rows('data/sources.csv')
    for x in ref:
        if x['test']=='bytes':
            assert hashlib.sha256((base/x['file']).read_bytes()).hexdigest()==x['sha256_of_reference'],x['file']
    read=lambda stem:json.loads((base/(stem+'.json')).read_bytes())
    m=read('crossref')['message']
    assert m['DOI']=='10.1121/10.0034603' and m['volume']=='156' and m['page']=='4289-4302'
    assert m['author'][0]['family']=='Berg' and m['issued']['date-parts'][0][0]==2024
    fid='66045581eb56f001738a3c36'
    listing=next(x for x in read('osf')['data'] if x['id']==fid)
    assert listing['attributes']['guid']=='56rfj'
    assert listing["attributes"]["extra"]["hashes"]["sha256"]==HASH
    assert listing["relationships"]["node"]["data"]["id"]=="grhsu"
    assert listing["attributes"]["current_version"]==1
    v=next(x for x in read('versions')['data'] if x['id']=='1')['attributes']
    assert v['size']==6210 and v['date_created'].startswith('2024-03-27T17:21:05')
    assert v['name']=='spectral blurring speech data.csv'
    s=(base/'archived.html').read_text(encoding='utf-8')
    a=clean(s)
    assert m['title'][0] in a and m['DOI'] in a
    assert '150417' in a and 'R01 DC014037' in a
    trial=read('trial')['protocolSection']
    ident=trial['identificationModule']
    status=trial['statusModule']
    design=trial['designModule']
    outcomes=trial['outcomesModule']
    node=read('node')['data']['attributes']
    assert node['title']==m['title'][0] and not node['registration']
    reg=dict(trial=ident['nctId'],organization_id=ident['orgStudyIdInfo']['id'],
        grant=ident['secondaryIdInfos'][0]['id'],first_post=status['studyFirstPostDateStruct']['date'],
        revision=status['lastUpdatePostDateStruct']['date'],design=design['designInfo']['interventionModel'],
        masking=design['designInfo']['maskingInfo']['masking'],target=str(design['enrollmentInfo']['count']),
        primary=outcomes['primaryOutcomes'][0]['measure'],time=outcomes['primaryOutcomes'][0]['timeFrame'],
        secondary=outcomes['secondaryOutcomes'][0]['measure'],
        osf_registrations=str(read('reg')['links']['meta']['total']))
    assert reg=={r['field']:r['value'] for r in rows('data/registration.csv')},'Registry revision or field changed'
    assert 'blurring' not in str(trial).lower() and '39740049' not in str(trial)
    print('Registry snapshot and OSF project relationship checked. Shared identifiers do not establish study identity.')
    assert 'Participant 12 was removed prior to all analyses' in a
    assert '(baseline - “all blurred”) and (IGES - baseline)' in a
    assert all(x['url'] in s for x in ref if x['file'].endswith('.jpg'))
    coeff=re.findall(r'β = (-?[\d.]+); 95% CI, (-?[\d.]+)-([\d.]+); p ([<=]) ([\d.]+)',a)
    table=rows('data/coefficients.csv')
    assert len(table)==len(coeff)==39
    for r,(b,l,u,q,p) in zip(table,coeff):
        assert (r['beta'],r['lower'],r['upper_as_set'],r['p'])==(b,l,u,('<' if q=='<' else '')+p)
    labels=re.findall(r' r = (-?[0-9.]+), p = ([\d.]+)',a)
    assert labels==[('-0.33','0.001')]+[(E[j]['reported_r'],E[j]['reported_p']) for j in (0,3,1,2,4,5,6)]
    def parse(t):
        return [[clean(j) for j in re.findall('<td.*?</td>',r,re.S)] for r in re.findall('<tr.*?</tr>',t,re.S)[1:]]
    one,two,three=map(parse,re.findall('<table.*?</table>',s,re.S))
    assert len(three)==len(T)==6
    for cells,rec in zip(three,T):
        assert cells[0].lower().split()[0]==rec['condition'].lower()
        assert [c.replace('(','').replace(')','') for c in cells[1:]]==[rec[x] for x in M]
    d=load()
    delta=[]
    for j in range(12):
        r,u=one[j],two[j]
        p=d[j+1,1]
        assert int(r[0])==int(u[0])==j+1
        assert int(r[1])==int(p['AGE']) and {'M':1,'F':2}[r[2]]==int(p['SEX'])
        assert abs(float(u[3].split()[0])-float(p['MBAR']))<.005001
        assert len(re.findall(r'\d+',u[5]))==int(p['IGCIP'])
        delta.append(abs(float(u[4])-float(p['AID'])))
    assert sum(x<.005001 for x in delta)==11 and max(delta)<.010001,delta
    print('Crossref metadata, OSF listing, CSV version 1 and five PMC figure hashes verified.')
    print('PMC III.A-H: 39 coefficient sets, 8 correlation pairs and 84 Table III labels verified.')
    print('Tables I-II: 59/60 selected fields agree within half a display unit. One angle differs by 0.01 degree.')
if __name__=='__main__':verify(Path(sys.argv[1]))
