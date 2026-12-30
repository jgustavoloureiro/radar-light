"""Pipeline da edição de dados. Todas as entradas são locais. Python 3.10+."""
import csv, json, sqlite3
from datetime import datetime
from statistics import median
from math import ceil
from modelo import ROOT, BASE, fila, leituras, escrever, simular, fontes

REGRAS={'volume':'Maior volume','mista':'Reserva mista','proposta':'Prioridade'}
def csvbase(nome):
    with (BASE/nome).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def inteiro(v):
    return int(v) if v not in ('',None) else None
def base_publica():
    artigos=fontes()
    fact={f['id']:f['nome'] for f in artigos}
    bairros=csvbase('territorio.csv')
    dupla=sum(int(b['uc']) for b in bairros if b['bairro'] in ('Ipanema','Copacabana'))
    x={r['instante']:r for r in csvbase('cruzamentos.csv')}
    cap=[]
    for i,r in enumerate(sorted(leituras()+csvbase('leituras_adicionais.csv'),key=lambda a:a['instante']),1):
        instante=r['instante']
        hora=datetime.fromisoformat(instante)
        info=x.get(instante,{})
        total=int(r['uc'])
        assert hora.strftime('%z')=='-0300' and total>=0
        faixas=[inteiro(r.get(c)) for c in ['acima24','acima48','acima72']]
        seq=[total]+[v for v in faixas if v is not None]+[0]
        assert seq==sorted(seq,reverse=True)
        h=hora.strftime('%d/%m %H:%M')
        u=dupla if instante==bairros[0]['instante'] else inteiro(info.get('dupla'))
        n=inteiro(info.get('concessao'))
        assert (not n or n>=total) and (not u or u<=total)
        s=int(r['fonte'])
        exatidao='Aproximada' if int(r['aproximado']) else 'Publicada'
        cap.append(dict(Ordem=i,Instante=instante,Momento=h,Dia=hora.strftime('%d/%m'),Precisao=exatidao,
            UC=total,Acima24h=faixas[0],Acima48h=faixas[1],Acima72h=faixas[2],Ocorrencias=inteiro(r['ocorrencias']),
            Concessao=n,DoisBairros=u,Fonte=s,Veiculo=fact[s],FonteTotal=inteiro(info.get('fonte_concessao')),
            FonteBairros=inteiro(info.get('fonte_dupla')),FonteEventos=inteiro(info.get('fonte_ocorrencias'))))
    assert len(set(k['Instante'] for k in cap))==len(cap)
    localidades=[]
    for reg in bairros:
        assert reg['instante']==bairros[0]['instante']
        localidades.append(dict(Bairro=reg['bairro'],UC=int(reg['uc']),Origem='Informado',Fonte=int(reg['fonte'])))
    uc=next(o['UC'] for o in cap if o['Instante']==bairros[0]['instante'])
    saldo=uc-sum(r['UC'] for r in localidades)
    assert saldo>=0
    localidades.append(dict(Bairro='Demais bairros',UC=saldo,Origem='Por diferença',Fonte=11))
    dgc=json.loads((BASE/'dgc.json').read_text(encoding='utf-8'))
    oficial=[dict(Ano=r['ano'],Posicao=r['posicao'],Sigla=r['sigla'],Regiao=r['regiao'],
                  Indice=r['dgc'],Empresa='Light' if r['light']=='Sim' else r['sigla'],Fonte=r['fonte']) for r in dgc]
    anos=[]
    for ano in sorted({a['Ano'] for a in oficial}):
        grupo=[r for r in oficial if r['Ano']==ano]
        assert len({r['Sigla'] for r in grupo})==len(grupo)
        l,=[r for r in grupo if r['Empresa']=='Light']
        e,=[r for r in grupo if r['Empresa']=='ENEL RJ']
        anos.append(dict(Ano=ano,Participantes=len(grupo),Light=l['Indice'],EnelRJ=e['Indice'],
                         Mediana=round(median(r['Indice'] for r in grupo),4),Lugar=l['Posicao'],Fonte=l['Fonte']))
    ctx=csvbase('contexto.csv')
    tempo=[]
    for r in ctx:
        if r['variavel']!='maxima': continue
        for dia in r['referencia'][8:].split('/'):
            data=dia+'/12'
            obs=r['tipo']=='observacao'
            tempo.append(dict(Dia=data,Maxima=float(r['valor']),Tipo='Observada' if obs else 'Prevista',
                Estacao=('Vila Militar' if int(dia) in [26,28] else 'Barra / Riocentro') if obs else 'Cidade',
                Fonte=int(r['fonte'])))
    polos=[dict(Polo=r['polo'],Ocupacao=float(r['previa_pct'])/100,Fonte=int(r['fonte'])) for r in csvbase('polos.csv')]
    visitas=[dict(Virada=r['referencia'],Visitantes=int(r['valor']),Tipo='Estimativa anterior' if r['referencia']=='2025-2026' else 'Projeção ampliada',Fonte=int(r['fonte'])) for r in ctx if r['variavel']=='turistas']
    outras=[dict(Referencia=r['referencia'],Indicador={'indice_calor_maximo':'Índice de calor (°C)','ocupacao_hoteleira':'Ocupação na virada (%)','concessao_light':'Concessão (UC)'}[r['variavel']],
                Valor=float(r['valor']),Fonte=int(r['fonte'])) for r in ctx if r['variavel'] in ('indice_calor_maximo','ocupacao_hoteleira','concessao_light') and r['referencia']!='2026-12-29T09:08:00-03:00']
    catalogo=[dict(Fonte=f['id'],Veiculo=f['nome'],Referencia=f['data'],Nota=f['nota'],Endereco=f['url']) for f in artigos]
    concessao=[dict(Momento=r['Momento'],Instante=r['Instante'],Total=r['Concessao'],
                    LimiteInferior=None,Acima24h=None,Acima48h=None,Leitura=f"{r['Concessao']:,}".replace(',','.'),Fonte=r['FonteTotal'])
               for r in cap if r['Concessao'] is not None]
    for b in csvbase('boletim.csv'):
        lim=int(b['limite_inferior'])
        concessao.append(dict(Momento=datetime.fromisoformat(b['instante']).strftime('%d/%m %H:%M'),Instante=b['instante'],
                    Total=None,LimiteInferior=lim,Acima24h=int(b['acima24']),Acima48h=int(b['acima48']),
                    Leitura=f"Mais de {lim:,}".replace(',','.'),Fonte=int(b['fonte'])))
    return dict(Capital=cap,Concessao=concessao,Bairros=localidades,Ranking=oficial,Historico=anos,Clima=tempo,
                Hoteis=polos,Turismo=visitas,Contexto=outras,Fontes=catalogo)

def base_demo():
    filas=fila()
    casos=[dict(Codigo=r['id'],Zona=r['zona'],Bairro=r['bairro'],UC=r['uc'],Espera=r['espera_h'],
        Essencial=r['essencial'],Repeticoes=r['anteriores_7d'],Duracao=r['servico_h'],MinAviso=r['boletim_min'],
        Impedimento=r['impedimento'],Prioridade=r['prioridade'],Impacto=r['uc_h']) for r in filas]
    estrategia=[dict(Regra=k,Estrategia=v) for k,v in REGRAS.items()]
    cenarios=[]
    for n in range(1,13):
        for k in REGRAS:
            d=simular(filas,n,k)
            cenarios.append(dict(Equipes=n,Regra=k,Impacto=d['uc_h'],Saldo6h=d['pendentes_6h'],
                  Chegam24h=d['alcancam_24h'],EsperaP1=d['espera_mais_antigos'],Fim=d['prazo_h']))
    stress=[dict(Regra=r['regra'],Rodada=int(r['rodada']),Equipes=int(r['n']),Novos=int(r['novos']),
                 Dispersao=int(r['desvio']),Atraso=int(r['atraso']),Impacto=float(r['uc_h']),
                 Saldo6h=int(r['saldo_6h']),Chegam24h=int(r['uc_24h']),Fim=float(r['fim_h']))
            for r in csvbase('estresse_demo.csv')]
    percentis=[]
    for regra in REGRAS:
        dados=[r for r in stress if r['Regra']==regra]
        assert len(dados)==300
        def quant(tag,q):
            return sorted(r[tag] for r in dados)[ceil(q*len(dados))-1]
        percentis.append(dict(Regra=regra,Turnos=len(dados),ImpactoP50=quant('Impacto',.50),
                       ImpactoP90=quant('Impacto',.90),SaldoP90=quant('Saldo6h',.90),
                       AntigosP90=quant('Chegam24h',.90),FimP90=quant('Fim',.90)))
    pareado=[]
    idx={(r['Regra'],r['Rodada']):r for r in stress}
    for i in range(1,301):
        a=idx['volume',i]
        b=idx['mista',i]
        assert a['Impacto']>0 and a['Equipes']==b['Equipes']==5
        pareado.append(dict(Rodada=i,Variacao=b['Impacto']/a['Impacto']-1,
                 Reducao6h=a['Saldo6h']-b['Saldo6h'],Reducao24h=a['Chegam24h']-b['Chegam24h']))
    teste=[]
    for margem in (0.0,0.01,0.02,0.03,0.05,0.1):
        bons=sum(r['Variacao']<=margem and r['Reducao6h']>0 and r['Reducao24h']>=0 for r in pareado)
        teste.append(dict(Margem=margem,Pares=len(pareado),
                Dentro=sum(r['Variacao']<=margem for r in pareado),
                MenorSaldo=sum(r['Reducao6h']>0 for r in pareado),
                SemPiora24h=sum(r['Reducao24h']>=0 for r in pareado),
                Aprovacoes=bons,Taxa=bons/len(pareado)))
    riscos=[]
    for r in json.loads((BASE/'riscos.json').read_text(encoding='utf-8')):
        riscos.append(dict(Codigo=r['id'],Risco=r['risco'],P=r['p'],I=r['i'],Palvo=r['pr'],Ialvo=r['ir'],
            G=r['g'],U=r['u'],T=r['t'],O=r['o'],D=r['d'],Exposicao=r['p']*r['i'],Residual=r['pr']*r['ir'],
            GUT=r['g']*r['u']*r['t'],NPR=r['i']*r['o']*r['d'],Dono=r['dono'],Acao=r['acao'],Prazo=r['prazo'],
            Horas=r['horas'],Tarifa=r['taxa'],Extras=r['extra'],Custo=r['extra']+r['horas']*r['taxa'],
            Evidencia=r['evidencia'],Indicador=r['kpi'],Meta=r['meta']/100))
    return dict(Fila=casos,Regras=estrategia,Cenarios=cenarios,Estresse=stress,Percentis=percentis,Pares=pareado,Teste=teste,Riscos=riscos)

def tipo(rows,k):
    amostra=next((r[k] for r in rows if r[k] is not None),None)
    if isinstance(amostra,int): return 'INTEGER'
    if isinstance(amostra,float): return 'REAL'
    return 'TEXT'

def exportar(tabs,parquet=False):
    if parquet:
        import pyarrow as pa
        import pyarrow.parquet as pq
        (ROOT/'Parquet').mkdir(exist_ok=True)
    (ROOT/'Dados').mkdir(exist_ok=True)
    bd=sqlite3.connect(':memory:')
    bd.row_factory=sqlite3.Row
    for tabela,rows in tabs.items():
        campos=list(rows[0])
        escrever(ROOT/'Dados'/(tabela+'.csv'),rows)
        if parquet:
            pq.write_table(pa.Table.from_pylist(rows),ROOT/'Parquet'/(tabela+'.parquet'),compression='zstd')
        colunas=','.join(f'"{k}" {tipo(rows,k)}' for k in campos)
        bd.execute(f'CREATE TABLE "{tabela}" ({colunas})')
        params=','.join('?' for k in campos)
        bd.executemany(f'INSERT INTO "{tabela}" VALUES ({params})',[tuple(r.values()) for r in rows])
    bd.commit()
    for consulta in sorted((ROOT/'SQL').glob('*.sql')):
        saida=[dict(r) for r in bd.execute(consulta.read_text(encoding='utf-8'))]
        if saida: escrever(consulta.with_suffix('.csv'),saida)
    arquivo=sqlite3.connect(ROOT/'Energia_Rio.sqlite')
    bd.backup(arquivo)
    arquivo.close()
    bd.close()
    (ROOT/'Dados'/'energia.json').write_text(json.dumps(tabs,ensure_ascii=False,indent=1),encoding='utf-8')
    print('Registros por tabela', {k:len(v) for k,v in tabs.items()})
if __name__=='__main__':
    import sys
    exportar({**base_publica(),**base_demo()},'--parquet' in sys.argv)
