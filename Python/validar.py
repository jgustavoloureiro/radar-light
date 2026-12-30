"""Validação da edição fechada de dezembro de 2026. Execute sem -O.
Confere conteúdo, chaves e definições. A execução de M e DAX requer Power BI.
"""
import re, json, csv, sqlite3, base64, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from bi import DADOS as d, MED, RP, SM, ROOT, REL
from rodadas import conferir
from preparar import base_publica, base_demo

def ler(p):
    return json.loads(p.read_text(encoding='utf-8'))
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def validar_bases():
    assert d=={**base_publica(),**base_demo()}
    assert len(d['Ranking'])==151 and len(d['Capital'])==17
    assert d['Capital'][-1]['UC']==37208 and d['Capital'][-1]['Concessao']==41921
    assert sum(r['UC'] for r in d['Bairros'])==max(r['UC'] for r in d['Capital'])==38680
    assert d['Concessao'][-1]['LimiteInferior']==33400 and d['Concessao'][-1]['Total'] is None
    assert d['Historico'][-1]['Lugar']==27 and d['Historico'][-1]['Light']==0.84
    assert [r['Aprovacoes'] for r in d['Teste']]==[3,14,33,62,104,122]
    assert sum(r['Custo'] for r in d['Riscos'])==84940
    assert len(d['Fontes'])==len(set(a['Fonte'] for a in d['Fontes']))==36
    for a,b,c,e in REL:
        chaves=[r[e] for r in d[c]]
        assert len(chaves)==len(set(chaves))
        assert all(r[b] in chaves for r in d[a]),(a,b)
    for row in d['Capital']:
        for c in ['Fonte','FonteTotal','FonteBairros','FonteEventos']:
            assert row[c] is None or row[c] in {r['Fonte'] for r in d['Fontes']}
    for h in d['Historico']:
        grupo=[r for r in d['Ranking'] if r['Ano']==h['Ano']]
        assert h['Participantes']==len(grupo)
        assert all(1<=r['Posicao']<=len(grupo) for r in grupo)
    try:
        import pyarrow.parquet as pq
    except ImportError:
        pq=None
    bd=sqlite3.connect((ROOT/'Energia_Rio.sqlite').as_uri()+'?mode=ro',uri=True)
    bd.row_factory=sqlite3.Row
    assert bd.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    for t,regs in d.items():
        csvrows=rows(ROOT/'Dados'/(t+'.csv'))
        assert csvrows==[{k:('' if v is None else str(v)) for k,v in r.items()} for r in regs], t
        assert [dict(r) for r in bd.execute(f'SELECT * FROM "{t}" ORDER BY rowid')]==regs,t
        if pq: assert pq.read_table(ROOT/'Parquet'/(t+'.parquet')).to_pylist()==regs,t
    for q in (ROOT/'SQL').glob('*.sql'):
        tab=[dict(r) for r in bd.execute(q.read_text(encoding='utf-8'))]
        saida=rows(q.with_suffix('.csv'))
        assert len(tab)==len(saida)>0
        for a,b in zip(tab,saida):
            for k,v in a.items():
                if isinstance(v,float):assert abs(v-float(b[k]))<0.000001,(q,k)
                else:assert ('' if v is None else str(v))==b[k],(q,k)
    bd.close()
    print(len(d),'tabelas e',sum(map(len,d.values())),'linhas incluindo resultados derivados. Parquet', 'OK' if pq else 'ignorado, pyarrow ausente')

def validar_bi():
    proj=ler(ROOT/'Radar_Light.pbip')
    assert (ROOT/proj['artifacts'][0]['report']['path']).resolve()==RP.resolve()
    assert (RP/ler(RP/'definition.pbir')['datasetReference']['byPath']['path']).resolve()==SM.resolve()
    assert ler(SM/'definition.pbism')['version']=='4.0'
    for p in RP.rglob('*.json'):ler(p)
    dsm=SM/'definition'
    assert set(re.findall(r'^ref table (\w+)',(dsm/'model.tmdl').read_text(encoding='utf-8'),re.M))==set(d)
    rel=(dsm/'relationships.tmdl').read_text(encoding='utf-8')
    for a,b,c,e in REL:assert f'fromColumn: {a}.{b}\n\ttoColumn: {c}.{e}' in rel
    ms=[n for t in MED for n in MED[t]]
    assert len(ms)==len(set(n.lower() for n in ms))==61
    for t,regs in d.items():
        src=(dsm/'tables'/(t+'.tmdl')).read_text(encoding='utf-8')
        assert set(re.findall('sourceColumn: (.*)',src))==set(regs[0]),t
        assert ('\tpartition '+t+' = m') in src
        assert set(n.strip("'") for n in re.findall(r'\tmeasure (.*?) =',src))==set(MED[t])
        for n,(expr,fmt) in MED[t].items():
            assert expr in src
            for entidade,c in re.findall(r"(?:'(\w+)')?\[([^\]]+)\]",expr):
                assert ((entidade and c in d[entidade][0]) or c in ms),(t,n,entidade,c)
        data=src.split('Text.Combine({',1)[1].split('}), BinaryEncoding.Base64',1)[0]
        payload=''.join(re.findall(r'"([a-zA-Z0-9+/=]+)"',data))
        assert base64.b64decode(payload,validate=True)==(ROOT/'Dados'/(t+'.csv')).read_bytes(),t
    dr=RP/'definition'
    for package in ler(dr/'report.json')['resourcePackages']:
        for item in package['items']:
            assert (RP/'StaticResources'/package['name']/item['path']).is_file()
    pages=dr/'pages'
    meta=ler(pages/'pages.json')
    assert meta['activePageName'] in meta['pageOrder']
    assert len(set(meta['pageOrder']))==len(meta['pageOrder'])==13
    cnt=0
    for pid in meta['pageOrder']:
        page=ler(pages/pid/'page.json')
        assert pid==page['name']
        bounds=[]
        for path in (pages/pid/'visuals').glob('*/visual.json'):
            item=ler(path)
            assert item['name']==path.parent.name
            pos=item['position']
            x,y,w,h=[pos[k] for k in ['x','y','width','height']]
            assert min(x,y)>=0 and min(w,h)>0 and x+w<=page['width'] and y+h<=page['height']
            for x2,y2,w2,h2 in bounds:
                assert x+w<=x2 or x2+w2<=x or y+h<=y2 or y2+h2<=y,(path,bounds)
            bounds.append((x,y,w,h))
            q=item['visual'].get('query',{})
            for v in q.get('queryState',{}).values():
                for ref in v['projections']:
                    (kind,f),=ref['field'].items()
                    t=f['Expression']['SourceRef']['Entity']
                    assert f['Property'] in (MED[t] if kind=='Measure' else d[t][0]),ref
            cnt+=1
        assert len(bounds)==10
    print('PBIP com',len(ms),'medidas,',len(REL),'relações e',cnt,'elementos em 13 páginas. CSV incorporados idênticos.')

def validar_xlsx():
    with zipfile.ZipFile(ROOT/'Excel/Energia_Rio_Dados.xlsx') as book:
        assert book.testzip() is None
        def xml(p):return ET.fromstring(book.read(p))
        abas=xml('xl/workbook.xml').findall('.//{*}sheet')
        assert len(abas)==17
        valores={};n=0
        for i,aba in enumerate(abas,1):
            sheet=xml('xl/worksheets/sheet%d.xml'%i)
            for c in sheet.findall('.//{*}c'):
                assert c.get('t')!='e',(i,c.get('r'))
                valores[aba.get('name'),c.get('r')]=c.findtext('{*}v')
                if c.find('{*}f') is not None:
                    n+=1
                    assert c.find('{*}v') is not None,(i,c.get('r'))
        assert valores['Painel','G23']=='Dentro'
        for aba,cell,v in [('Painel','C6',37208),('Painel','F6',41921),('Painel','H23',84940),
                           ('Simulador','C6',5),('Simulador','D6',.02),('Simulador','H25',33),('Simulador','I25',.11),
                           ('Concessao','E9',33400),('Concessao','F9',3841),('Concessao','G9',627)]:
            assert abs(float(valores[aba,cell])-v)<1e-8,(aba,cell)
        for t,colunas in [('Capital',{'C':'UC'}),('Ranking',{'B':'Ano','C':'Posicao','F':'Indice'}),
                           ('Estresse',{'C':'Rodada','H':'Impacto','I':'Saldo6h','J':'Chegam24h'}),
                           ('Pares',{'B':'Rodada','C':'Variacao','D':'Reducao6h','E':'Reducao24h'})]:
            for i,registro in enumerate(d[t],6):
                for col,k in colunas.items():
                    assert abs(float(valores[t,col+str(i)])-registro[k])<1e-7,(t,i,col)
        rels=xml('xl/worksheets/_rels/sheet15.xml.rels')
        assert [q.attrib['Target'] for q in rels]==[r['Endereco'] for r in d['Fontes']]
        assert len([p for p in book.namelist() if '/charts/chart' in p and p.endswith('.xml')])==3
        print('Excel com 17 abas,',n,'fórmulas, 3 gráficos e',len(rels),'links de referência.')

def validar_html():
    txt=(ROOT/'Energia_Rio_Painel.html').read_text(encoding='utf-8')
    conteudo=txt.split('id="base">',1)[1].split('</script>',1)[0]
    assert json.loads(conteudo)==d
    assert 'src="http' not in txt and '@DADOS@' not in txt
    assert (ROOT/'Recursos/painel.js').read_text(encoding='utf-8') in txt
    print('Dados do HTML idênticos aos do modelo.')

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use Python sem -O.')
    conferir()
    validar_bases()
    validar_bi()
    validar_xlsx()
    validar_html()

