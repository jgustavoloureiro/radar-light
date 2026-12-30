"""Projeto PBIP com dados locais incorporados. Execute a partir da raiz.
Alguns auxiliares são adaptados do projeto de referência. Ver Recursos/LICENSE-referencia.txt.
"""
import base64
import json
from pathlib import Path
from uuid import uuid5, NAMESPACE_URL
from preparar import ROOT, tipo

OUT=ROOT
RP=OUT/'Radar.Report'
SM=OUT/'Radar.SemanticModel'
DADOS=json.loads((ROOT/'Dados'/'energia.json').read_text(encoding='utf-8'))
LOGO="Light202612.png"
def _w(path: Path, txt: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(txt.replace("\r\n", "\n"), encoding="utf-8", newline="\n")


def _qn(n: str) -> str:
    return f"'{n}'" if any(c in n for c in " -áéíóúâêôãõçÁÉÍÓÚÂÊÔÃÕÇ()%") else n


def _dax_ml(expr: str, ind: str) -> str:
    return "\n".join(ind + ln for ln in expr.split("\n"))


def _medida(nome, expr, fmt, descr, pasta) -> str:
    desc = "".join(f"\t/// {ln}\n" for ln in descr.split("\n"))
    return f"{desc}\tmeasure {_qn(nome)} =\n{_dax_ml(expr, chr(9) * 3)}\n\t\tformatString: {fmt}\n\t\tdisplayFolder: {pasta}\n"


SCH = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"


def _ref(tab, nome, medida):
    k = "Measure" if medida else "Column"
    return {"field": {k: {"Expression": {"SourceRef": {"Entity": tab}}, "Property": nome}}, "queryRef": f"{tab}.{nome}", "nativeQueryRef": nome}


def _lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def _visual(nome, tipo, x, y, w, h, papeis=None, titulo=None, objetos=None):
    v = {"$schema": f"{SCH}/visualContainer/2.0.0/schema.json", "name": nome, "position": {"x": x, "y": y, "z": 0, "height": h, "width": w, "tabOrder": 0},
         "visual": {"visualType": tipo, "drillFilterOtherVisuals": True}}
    if papeis:
        v["visual"]["query"] = {"queryState": {r: {"projections": [_ref(*p) for p in ps]} for r, ps in papeis.items()}}
    if objetos:
        v["visual"]["objects"] = objetos
    if titulo:
        v["visual"]["visualContainerObjects"] = {"title": [{"properties": {"show": _lit("true"), "text": _lit("'" + titulo.replace("'", "''") + "'")}}]}
    return v


def _texto(nome, x, y, w, h, texto, negrito=False, tam="11pt"):
    run = {"value": texto, "textStyle": {"fontSize": tam, **({"fontWeight": "bold"} if negrito else {})}}
    return _visual(nome, "textbox", x, y, w, h, objetos={"general": [{"properties": {"paragraphs": [{"textRuns": [run]}]}}]})




FORMATOS={'n':'#,0','d':'0.00','p':'0.00%','c':'R$ #,0','f':'0.0','y':'0'}
MED={t:{} for t in DADOS}
def add(t,n,e,f='n'):
    MED[t][n]=(e,FORMATOS[f])
def ultimo(t,c,o):
    return f"MAXX(TOPN(1, '{t}', '{t}'[{o}], DESC), '{t}'[{c}])"

add("Capital","Último saldo da capital",ultimo('Capital','UC','Ordem'))
add("Capital","Pico observado","MAX('Capital'[UC])")
add("Capital","Variação desde o pico","DIVIDE([Último saldo da capital] - [Pico observado], [Pico observado])",'p')
add("Capital","UC no horário","IF(HASONEVALUE('Capital'[Ordem]), MAX('Capital'[UC]))")
add("Capital","Horários na seleção","COUNTROWS('Capital')")
add("Capital","Fração dos dois bairros","DIVIDE("+ultimo('Capital','DoisBairros','Ordem')+", [Último saldo da capital])",'p')
add("Concessao","Total exato no horário","IF(HASONEVALUE('Concessao'[Instante]), MAX('Concessao'[Total]))")
add("Concessao","Mais de 24 h",ultimo("Concessao","Acima24h","Instante"))
add("Concessao","Mais de 48 h",ultimo("Concessao","Acima48h","Instante"))
add("Concessao","Fração acima de 48 h","DIVIDE([Mais de 48 h], [Mais de 24 h])",'p')
add("Bairros","UC na seleção","SUM('Bairros'[UC])")
add("Bairros","Parcela da capital","DIVIDE([UC na seleção], CALCULATE([UC na seleção], REMOVEFILTERS('Bairros')))",'p')
add("Bairros","Copa e Ipanema","CALCULATE([UC na seleção], REMOVEFILTERS('Bairros'), 'Bairros'[Bairro] IN {"+'"Copacabana", "Ipanema"'+"})")
add("Bairros","Fração conjunta","DIVIDE([Copa e Ipanema], CALCULATE([UC na seleção], REMOVEFILTERS('Bairros')))",'p')
for nm,k,fmt in [('DGC Light','Light','d'),('DGC Enel RJ','EnelRJ','d'),('Mediana do grupo','Mediana','d'),('Posição da Light','Lugar','n'),('Empresas no ano','Participantes','n'),('Último ano','Ano','y')]:
    add('Historico',nm,ultimo('Historico',k,'Ano'),fmt)
add("Ranking","DGC médio do grupo","AVERAGE('Ranking'[Indice])",'d')
add("Clima","Máxima observada em °C",'''CALCULATE(MAX('Clima'[Maxima]), KEEPFILTERS('Clima'[Tipo] = "Observada"))''','f')
add("Clima","Máxima prevista em °C",'''CALCULATE(MAX('Clima'[Maxima]), KEEPFILTERS('Clima'[Tipo] = "Prevista"))''','f')
add("Clima","Máxima por dia","SELECTEDVALUE('Clima'[Maxima])",'f')
add("Contexto","Índice de calor em °C",'''CALCULATE(MAX('Contexto'[Valor]), 'Contexto'[Indicador] = "Índice de calor (°C)")''','f')
add("Contexto","Reservas na virada",'''DIVIDE(CALCULATE(MAX('Contexto'[Valor]), 'Contexto'[Indicador] = "Ocupação na virada (%)"), 100)''','p')
add("Turismo","Turistas estimados",'''CALCULATE(MAX('Turismo'[Visitantes]), 'Turismo'[Virada] = "2026-2027")''')
add("Turismo","Virada anterior",'''CALCULATE(MAX('Turismo'[Visitantes]), 'Turismo'[Virada] = "2025-2026")''')
add("Turismo","Variação das estimativas","DIVIDE([Turistas estimados] - [Virada anterior], [Virada anterior])",'p')
add("Hoteis","Ocupação por polo","SELECTEDVALUE('Hoteis'[Ocupacao])",'p')
add("Fila","Casos simulados","COUNTROWS('Fila')")
add("Fila","UC na fila","SUM('Fila'[UC])")
add("Fila","UC-h acumuladas","SUM('Fila'[Impacto])")
add("Fila","Casos essenciais",'''CALCULATE(COUNTROWS('Fila'), KEEPFILTERS('Fila'[Prioridade] = "P0")) + 0''')
add("Cenarios","UC-h futuras","SELECTEDVALUE('Cenarios'[Impacto])",'d')
add("Cenarios","Combinações","COUNTROWS('Cenarios')")
add("Cenarios","Equipes de referência","SELECTEDVALUE('Cenarios'[Equipes], 5)")
for nm,k,fmt in [('Saldo misto em 6 h','Saldo6h','n'),('UC-h da reserva mista','Impacto','d'),('Espera P1 da reserva','EsperaP1','d'),('UC-h por volume','Impacto','d')]:
    regra='volume' if 'por volume' in nm else 'mista'
    add("Cenarios",nm,f"""VAR NEquipes = [Equipes de referência] RETURN CALCULATE(MAX('Cenarios'[{k}]), REMOVEFILTERS('Cenarios'), 'Cenarios'[Equipes] = NEquipes, 'Cenarios'[Regra] = "{regra}")""",fmt)
add("Cenarios","Variação da reserva","DIVIDE([UC-h da reserva mista] - [UC-h por volume], [UC-h por volume])",'p')
add("Estresse","Resultados simulados","COUNTROWS('Estresse')")
add("Estresse","Rodadas independentes","DISTINCTCOUNT('Estresse'[Rodada])")
add("Estresse","Equipes por rodada","MAX('Estresse'[Equipes])")
add("Percentis","Mediana de UC-h","SELECTEDVALUE('Percentis'[ImpactoP50])",'d')
add("Percentis","P90 de UC-h","SELECTEDVALUE('Percentis'[ImpactoP90])",'d')
add("Teste","Margem em análise","SELECTEDVALUE('Teste'[Margem], 0.02)",'p')
add("Teste","Aprovações da reserva","VAR Corte = [Margem em análise] RETURN COUNTROWS(FILTER('Pares', 'Pares'[Reducao6h] > 0 && 'Pares'[Reducao24h] >= 0 && 'Pares'[Variacao] <= Corte)) + 0")
add("Teste","Taxa de aprovação","DIVIDE([Aprovações da reserva], COUNTROWS('Pares'))",'p')
add("Riscos","Itens do plano","COUNTROWS('Riscos')")
add("Riscos","Maior GUT","MAX('Riscos'[GUT])")
add("Riscos","Maior NPR","MAX('Riscos'[NPR])")
add("Riscos","Risco inicial","MAX('Riscos'[Exposicao])")
add("Riscos","Risco residual alvo","MAX('Riscos'[Residual])")
add("Riscos","Custo do piloto","SUMX('Riscos', 'Riscos'[Horas] * 'Riscos'[Tarifa] + 'Riscos'[Extras])",'c')
add("Riscos","Horas previstas","SUM('Riscos'[Horas])")
add("Riscos","Maior prazo em dias","MAX('Riscos'[Prazo])")
add("Fontes","Referências disponíveis","COUNTROWS('Fontes')")
add("Fontes","Origens distintas","DISTINCTCOUNT('Fontes'[Veiculo])")
add("Fontes","Tabelas anuais",'''CALCULATE(COUNTROWS('Fontes'), KEEPFILTERS('Fontes'[Fonte] >= 31 && 'Fontes'[Fonte] <= 35)) + 0''')

# Várias tabelas descrevem universos distintos. Apenas chaves compatíveis são relacionadas.
REL=[('Ranking','Ano','Historico','Ano')]
REL += [(t,'Regra','Regras','Regra') for t in ['Cenarios','Estresse','Percentis']]
REL += [(t,'Fonte','Fontes','Fonte') for t in ['Capital','Concessao','Bairros','Historico','Clima','Hoteis','Turismo','Contexto']]

def consulta(t,embutir=True):
    rows=DADOS[t]
    tipos={'INTEGER':'Int64.Type','TEXT':'type text','REAL':'type number'}
    colunas=', '.join('{"'+c+'", '+tipos[tipo(rows,c)]+'}' for c in rows[0])
    if embutir:
        b=base64.b64encode((ROOT/'Dados'/(t+'.csv')).read_bytes()).decode('ascii')
        partes=',\n            '.join('"'+b[i:i+12000]+'"' for i in range(0,len(b),12000))
        origem='Binary.FromText(Text.Combine({\n            '+partes+'\n        }), BinaryEncoding.Base64)'
    else:
        origem='File.Contents(PastaDados & "'+t+'.csv")'
    return ('let\n    Arquivo = '+origem+',\n'
            '    Linhas = Csv.Document(Arquivo, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),\n'
            '    Cabecalho = Table.PromoteHeaders(Linhas, [PromoteAllScalars=true]),\n'
            '    Limpo = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),\n'
            '    Tipado = Table.TransformColumnTypes(Limpo, {'+colunas+'}, "en-US")\n'
            'in\n    Tipado')

def semantico():
    _w(OUT/'Radar_Light.pbip',json.dumps({'$schema':'https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[{'report':{'path':'Radar.Report'}}],'settings':{'enableAutoRecovery':True}},indent=2))
    _w(SM/'definition.pbism',json.dumps({'version':'4.0','settings':{}},indent=2))
    d=SM/'definition'
    _w(d/'database.tmdl','database RadarEnergiaRio\n\tcompatibilityLevel: 1600\n')
    _w(d/'model.tmdl','model Model\n\tculture: pt-BR\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tdiscourageImplicitMeasures\n\n'+'\n'.join('ref table '+n for n in DADOS)+'\n')
    r=[]
    for a,b,c,e in REL:
        pk=str(uuid5(NAMESPACE_URL,f'radar-energia-rio/{a}/{b}/{c}/{e}'))
        r.append(f'relationship {pk}\n\tfromColumn: {a}.{b}\n\ttoColumn: {c}.{e}\n')
    _w(d/'relationships.tmdl','\n'.join(r))
    dax=['// Consulta para a exibição DAX. As medidas já fazem parte do projeto.','DEFINE']
    _w(OUT/'PowerQuery/PastaDados.pq',r'"C:\Rio\Dados\"')
    for t,rows in DADOS.items():
        itens=['table '+t+'\n']
        for c in rows[0]:
            dica={'REAL':'double','INTEGER':'int64','TEXT':'string'}[tipo(rows,c)]
            fmt=('0' if c=='Ano' else '#,0') if dica=='int64' else '0.00' if dica=='double' else None
            if c in ('Meta','Ocupacao','Variacao','Taxa','Margem'):fmt='0.00%'
            if c in ('Tarifa','Extras','Custo'):fmt='R$ #,0'
            q='\tcolumn '+_qn(c)+'\n\t\tdataType: '+dica+'\n'
            if fmt: q+='\t\tformatString: '+fmt+'\n'
            if c=='Endereco':q+='\t\tdataCategory: WebUrl\n'
            q+='\t\tsummarizeBy: none\n\t\tsourceColumn: '+c+'\n'
            itens.append(q)
        pasta='Simulação' if t in ('Cenarios','Estresse','Fila','Regras','Percentis','Riscos','Teste','Pares') else 'Fontes públicas'
        for nome,(expr,fmt) in MED[t].items():
            itens.append(_medida(nome,expr,fmt,nome+' • '+pasta,pasta))
            dax.append("    MEASURE '"+t+"'["+nome+"] = "+expr)
        itens.append('\tpartition '+t+' = m\n\t\tmode: import\n\t\tsource =\n'+_dax_ml(consulta(t),'\t\t\t')+'\n')
        _w(d/'tables'/(t+'.tmdl'),'\n'.join(itens))
        _w(OUT/'PowerQuery'/(t+'.pq'),consulta(t,False))
    dax.extend(['EVALUATE ROW("Capital", [Último saldo da capital], "Pico", [Pico observado], "Custo piloto", [Custo do piloto])',
    '''EVALUATE SUMMARIZECOLUMNS('Historico'[Ano], "DGC", [DGC Light], "Média", [DGC médio do grupo], "Posição", [Posição da Light]) ORDER BY 'Historico'[Ano]''',
    '''EVALUATE SUMMARIZECOLUMNS('Cenarios'[Equipes], "Saldo", [Saldo misto em 6 h], "Variação", [Variação da reserva]) ORDER BY 'Cenarios'[Equipes]'''])
    _w(OUT/'Medidas.dax','\n'.join(dax)+'\n')
    _w(OUT/'.gitignore','**/.pbi/localSettings.json\n**/.pbi/cache.abf\n**/unappliedChanges.json\n__pycache__/\n~$*.xlsx\n')

def campo(t,c):
    if c in MED[t]:return (t,c,True)
    if c in DADOS[t][0]:return (t,c,False)
    raise KeyError((t,c))

def fmt_bloco(v,bg='#FFFFFF'):
    prop=v['visual'].setdefault('visualContainerObjects',{})
    prop['background']=[{'properties':{'show':_lit('true'),'color':{'solid':{'color':_lit("'"+bg+"'")}},'transparency':_lit('0D')}}]
    if 'title' in prop:
        prop['title'][0]['properties'].update({'fontColor':{'solid':{'color':_lit("'#004741'")}},'fontSize':_lit('11D')})
    return v
def texto(nome,x,y,w,h,conteudo,tam=11,cor='#004641',fundo=None,forte=False):
    v=_texto(nome,x,y,w,h,conteudo,forte,str(tam)+'pt')
    v['visual']['objects']['general'][0]['properties']['paragraphs'][0]['textRuns'][0]['textStyle'].update({'color':cor,'fontFamily':'Segoe UI'})
    return fmt_bloco(v,fundo) if fundo else v
def ordenar(v,c,desc=False):
    v['visual']['query']['sortDefinition']={'sort':[{'field':_ref(*c)['field'],'direction':'Descending' if desc else 'Ascending'}]}
    return v
def tabela(t,campos,titulo,ordem=None,desc=False):
    args=[campo(t,c) if isinstance(c,str) else campo(*c) for c in campos]
    v=_visual('dados','tableEx',236,444,1023,215,{'Values':args},titulo)
    return fmt_bloco(ordenar(v,campo(t,ordem) if ordem else args[0],desc))
def graf(t,eixo,ys,titulo,tipo='clusteredColumnChart',serie=None,valor=False):
    args=[campo(t,c) if isinstance(c,str) else campo(*c) for c in ys]
    cat=campo(t,eixo)
    p={'Category':[cat],'Y':args}
    if serie:p['Series']=[campo(*serie)]
    v=_visual('grafico',tipo,236,183,1023,251,p,titulo)
    return fmt_bloco(ordenar(v,args[0] if valor else cat,valor))
def relatorio():
    paginas={}
    def pag(id,titulo,rotulo,filtro,cartoes,grafico,tbl,nota):
        n=len(paginas)+1
        vs=[_visual('logo','image',20,10,55,55,objetos={'general':[{'properties':{'imageUrl':{'expr':{'ResourcePackageItem':{'PackageName':'RegisteredResources','PackageType':1,'ItemName':LOGO}}}}}]}),
            texto('titulo',83,10,905,55,'  '+str(n).zfill(2)+'    /    '+titulo,19,'#FFFFFF','#004741',True),
            texto('tag',988,10,271,55,rotulo,11,'#003B37','#C3F645',True),
            fmt_bloco(_visual('filtro','slicer',20,78,205,581,{'Values':[campo(*filtro[:2])]},filtro[2]),'#F0F8F7')]
        for j,(t,m) in enumerate(cartoes):
            vs.append(fmt_bloco(_visual('kpi'+str(j),'card',236+j*344,78,335,95,{'Values':[campo(t,m)]},
                objetos={'labels':[{'properties':{'fontSize':_lit('24D'),'labelDisplayUnits':_lit('0D'),'color':{'solid':{'color':_lit("'#004741'")}}}}],
                         'categoryLabels':[{'properties':{'show':_lit('true'),'fontSize':_lit('10D')}}]}),['#DCF6EF','#EEFAFC','#F1FAD9'][j]))
        vs.extend([grafico,tbl,texto('nota',20,669,1239,43,nota,10,'#004741','#EFF7F5')])
        paginas['pg_'+id]=(f'{n:02d}  {titulo}',vs)
    pub='DADOS PÚBLICOS    •    RIO'
    sim='SIMULAÇÃO    •    ESTUDO'
    pag('resumo','Interrupções na capital',pub,('Capital','Dia','Dias de dezembro'),
        [('Capital',v) for v in ['Último saldo da capital','Pico observado','Variação desde o pico']],
        graf('Capital','Momento',['UC no horário'],'UC sem energia por horário  •  intervalos irregulares, 27 a 29 dez 2026'),
        tabela('Capital',['Momento','UC','Concessao','DoisBairros','Ocorrencias','Precisao','Veiculo','Fonte'],'Leituras da cidade e totais simultâneos disponíveis','Momento',True),
        'Na primeira abertura, use Atualizar. Cada leitura representa um saldo. Uma queda entre horários pode incluir novos desligamentos e restabelecimentos.')
    pag('concessao','Área de concessão da Light',pub,('Concessao','Momento','Leitura de 29/12'),
        [('Concessao',v) for v in ['Mais de 24 h','Mais de 48 h','Fração acima de 48 h']],
        graf('Concessao','Momento',['Total exato no horário'],'Saldos com total exato  •  o boletim das 23h08 só informa mais de 33,4 mil UC'),
        tabela('Concessao',['Momento','Leitura','Total','LimiteInferior','Acima24h','Acima48h','Fonte'],'Concessão em 29/12  •  duração disponível às 23h08. A fração divide o grupo acima de 48 h pelo de 24 h.','Momento',True),
        'O total da concessão inclui a capital e outros municípios. Os grupos de duração se sobrepõem. Campos em branco indicam ausência de informação.')
    pag('bairros','Concentração por bairro',pub,('Bairros','Bairro','Bairro ou grupo'),
        [('Bairros',v) for v in ['UC na seleção','Copa e Ipanema','Fração conjunta']],
        graf('Bairros','Bairro',['UC na seleção'],'Município do Rio  •  29 de dezembro às 9h08','clusteredBarChart',valor=True),
        tabela('Bairros',['Bairro','UC','Parcela da capital','Origem','Fonte'],'Participação em 38.680 UC  •  total da cidade às 9h08','UC',True),
        'Os cartões da dupla permanecem fixos. Demais bairros é o saldo por diferença. Às 11h38 a fonte divulgou apenas o total conjunto dos dois bairros.')
    pag('aneel','Continuidade anual da ANEEL','ANEEL    •    2021 A 2025',('Historico','Ano','Ano do ranking'),
        [('Historico',v) for v in ['Último ano','Posição da Light','Empresas no ano']],
        graf('Historico','Ano',['DGC Light','DGC Enel RJ',('Ranking','DGC médio do grupo'),'Mediana do grupo'],'DGC anual  •  valor menor indica melhor desempenho relativo aos limites','lineChart'),
        tabela('Ranking',['Ano','Posicao','Sigla','Regiao','Indice','Fonte'],'Distribuidoras com mais de 400 mil UC  •  filtre um ano para comparar posições','Ano',True),
        'Os cartões usam o ano mais recente da seleção. O ranking de continuidade mede duração e frequência anuais. A posição instantânea de 28/12 segue sem confirmação na ANEEL.')
    pag('calor','Temperatura e índice de calor',pub,('Clima','Tipo','Tipo de registro'),
        [('Clima','Máxima observada em °C'),('Clima','Máxima prevista em °C'),('Contexto','Índice de calor em °C')],
        graf('Clima','Dia',['Máxima por dia'],'Temperaturas máximas em °C  •  previsões da época identificadas à parte',serie=('Clima','Tipo')),
        tabela('Clima',['Dia','Tipo','Maxima','Estacao','Fonte'],'Estações e previsões para a cidade  •  dezembro de 2026'),
        'O índice de calor é de 27/12 e independe do filtro. Para atribuir falhas ao calor, cruzar mínima noturna, carga, umidade e condição da rede por trecho.')
    pag('turismo','Turismo e reservas de hotéis',pub,('Hoteis','Polo','Polo hoteleiro'),
        [('Turismo','Turistas estimados'),('Turismo','Virada anterior'),('Contexto','Reservas na virada')],
        graf('Hoteis','Polo',['Ocupação por polo'],'Prévias de ocupação por polo  •  período de fim de ano','clusteredBarChart',valor=True),
        tabela('Turismo',['Virada','Tipo','Visitantes','Fonte'],'Riotur  •  a projeção de 2026/27 abrange 23/12 a 03/01'),
        'O filtro atua no gráfico. A reserva de 31/12 tem outra janela. O fluxo de turistas no período não equivale à população simultânea nem à demanda elétrica.')
    pag('fila','Fila de atendimento',sim,('Fila','Prioridade','Classe de atendimento'),
        [('Fila',v) for v in ['Casos simulados','UC na fila','UC-h acumuladas']],
        graf('Fila','Impedimento',['UC na fila'],'UC afetadas por impedimento simulado','clusteredBarChart',valor=True),
        tabela('Fila',['Codigo','Bairro','UC','Espera','Essencial','Repeticoes','Duracao','Prioridade','Impacto'],'Casos fictícios  •  espera e duração em horas, impacto inicial em UC-h','Prioridade'),
        'P0 inclui serviços essenciais. P1 reúne espera de pelo menos 24 h. P2 identifica duas ou mais interrupções anteriores em sete dias. P3 cobre os demais casos.')
    pag('equipes','Alocação de equipes',sim,('Cenarios','Equipes','Número de equipes'),
        [('Cenarios',v) for v in ['Equipes de referência','Saldo misto em 6 h','Variação da reserva']],
        graf('Cenarios','Equipes',['UC-h futuras'],'Horas de interrupção ponderadas pelas UC em cada regra','lineChart',serie=('Regras','Estrategia')),
        tabela('Cenarios',['Equipes',('Regras','Estrategia'),'Impacto','Saldo6h','Chegam24h','EsperaP1','Fim'],'Impacto em UC-h, saldo após 6 h, UC com 24 h ou mais, tempo adicional de P1 e fim do turno em horas'),
        'Selecione um efetivo. Sem seleção única, os cartões usam cinco equipes. A variação compara a reserva mista à regra de maior volume em UC-h futuras.')
    pag('estresse','Teste de estresse',sim,('Regras','Estrategia','Estratégia simulada'),
        [('Estresse',v) for v in ['Rodadas independentes','Resultados simulados','Equipes por rodada']],
        graf('Regras','Estrategia',[('Percentis','Mediana de UC-h'),('Percentis','P90 de UC-h')],'Impacto mediano e percentil 90  •  mesmas 300 rodadas nas três estratégias'),
        tabela('Percentis',[('Regras','Estrategia'),'Turnos','ImpactoP50','ImpactoP90','SaldoP90','AntigosP90','FimP90'],'Percentis por estratégia  •  saldo em 6 h, UC que atingem 24 h e prazo final em horas'),
        'Cada rodada acrescenta seis casos, 30 minutos por serviço e variação de até 40% na duração base. P90 cobre ao menos 90% das rodadas simuladas.')
    pag('decisao','Critérios para testar a reserva',sim,('Teste','Margem','Margem em UC-h'),
        [('Teste',v) for v in ['Margem em análise','Aprovações da reserva','Taxa de aprovação']],
        graf('Teste','Margem',['Taxa de aprovação'],'Reserva mista e maior volume  •  proporção de rodadas que atendem aos três critérios'),
        tabela('Teste',['Margem','Pares','Dentro','MenorSaldo','SemPiora24h','Aprovacoes','Taxa'],'300 rodadas pareadas com cinco equipes  •  só as aprovações cumprem os três critérios em conjunto'),
        'Exigir menor saldo em 6 h, sem aumentar as UC que atingem 24 h e respeitando a margem de UC-h. Os cartões usam 2% quando não há uma margem única.')
    pag('riscos','Riscos, GUT e FMEA',sim,('Riscos','Dono','Responsável'),
        [('Riscos',v) for v in ['Itens do plano','Maior GUT','Maior NPR']],
        graf('Riscos','Codigo',['Risco inicial','Risco residual alvo'],'Probabilidade × impacto  •  exposição antes e depois dos controles propostos'),
        tabela('Riscos',['Codigo','Risco','P','I','Exposicao','Residual','GUT','NPR','Dono'],'GUT prioriza a urgência de intervenção. O NPR inclui impacto, ocorrência e detecção.','GUT',True),
        'Notas propostas de 1 a 5. Valide a priorização com engenharia, operação e atendimento. O risco residual é uma meta sujeita à verificação.')
    pag('plano','Plano de ação e recursos',sim,('Riscos','Codigo','Código de risco'),
        [('Riscos',v) for v in ['Custo do piloto','Horas previstas','Maior prazo em dias']],
        graf('Riscos','Codigo',['Custo do piloto'],'Custo ilustrativo em reais  •  horas × valor por hora + despesas adicionais',valor=True),
        tabela('Riscos',['Codigo','Acao','Dono','Prazo','Horas','Custo','Meta','Indicador'],'Ações propostas  •  metas de redução para o piloto','Prazo'),
        'PDCA para testar o controle e medir resultados. SDCA para documentar a rotina aprovada e verificar sua execução. Custos e metas são hipóteses de trabalho.')
    pag('fontes','Caderno de fontes',pub,('Fontes','Veiculo','Veículo ou instituição'),
        [('Fontes',v) for v in ['Referências disponíveis','Origens distintas','Tabelas anuais']],
        graf('Fontes','Veiculo',['Referências disponíveis'],'Quantidade de referências por origem','clusteredBarChart',valor=True),
        tabela('Fontes',['Fonte','Veiculo','Referencia','Nota','Endereco'],'Identificador, período e endereço da publicação'),
        'A fonte 12 relata a posição do dia 28 e a atribui ao ONS. A fonte 25 leva ao painel da ANEEL. As fontes de 31 a 35 sustentam a série oficial anual.')
    _w(RP / "definition.pbir", json.dumps({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json", "version": "4.0",
                                          "datasetReference": {"byPath": {"path": "../Radar.SemanticModel"}}}, indent=2))
    d = RP / "definition"
    _w(d / "version.json", json.dumps({"$schema": f"{SCH}/versionMetadata/1.0.0/schema.json", "version": "2.0.0"}, indent=2))
    _w(d / "report.json", json.dumps({"$schema": f"{SCH}/report/3.0.0/schema.json",
        "themeCollection": {"baseTheme": {"name": "CY24SU10", "reportVersionAtImport": {"visual":"2.0.0","page":"2.0.0","report":"3.0.0"}, "type": "SharedResources"}, "customTheme": {"name": "radar_theme.json", "reportVersionAtImport": {"visual":"2.0.0","page":"2.0.0","report":"3.0.0"}, "type": "RegisteredResources"}},
        "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
                             {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "radar_theme.json", "path": "radar_theme.json", "type": "CustomTheme"}]}]}, indent=2))
    cores = ["#00867D", "#004642", "#9EDC16", "#49BCC0", "#DA8842", "#5B6B8B", "#9E3F50"]
    _w(RP / "StaticResources" / "SharedResources" / "BaseThemes" / "CY24SU10.json", json.dumps({"name": "CY24SU10", "dataColors": cores}, indent=2))
    _w(RP / "StaticResources" / "RegisteredResources" / "radar_theme.json", json.dumps({"name": "Radar Energia Rio 360", "dataColors": cores, "background": "#FFFFFF", "foreground": "#003C3B", "tableAccent": "#009990"}, indent=2))
    _w(d / "pages" / "pages.json", json.dumps({"$schema": f"{SCH}/pagesMetadata/1.0.0/schema.json", "pageOrder": list(paginas), "activePageName": "pg_resumo"}, indent=2))
    for pid, (titulo, vs) in paginas.items():
        _w(d / "pages" / pid / "page.json", json.dumps({"$schema": f"{SCH}/page/2.0.0/schema.json", "name": pid, "displayName": titulo, "displayOption": "FitToPage", "height": 720, "width": 1280}, indent=2, ensure_ascii=False))
        for z, vis in enumerate(vs):
            vis["name"] = f"{pid}_{vis['name']}"[:50]; vis["position"]["z"] = z * 1000; vis["position"]["tabOrder"] = z * 1000
            _w(d / "pages" / pid / "visuals" / vis["name"] / "visual.json", json.dumps(vis, indent=2, ensure_ascii=False))
    arquivo=d/'report.json'
    obj=json.loads(arquivo.read_text(encoding='utf-8'))
    obj['resourcePackages'][1]['items'].append({'name':LOGO,'path':LOGO,'type':'Image'})
    _w(arquivo,json.dumps(obj,indent=2))
    (RP/'StaticResources'/'RegisteredResources'/LOGO).write_bytes((ROOT/'Recursos'/LOGO).read_bytes())
    return {p: len(v) for p, (_, v) in paginas.items()}

if __name__=='__main__':
    semantico()
    print('Medidas',sum(map(len,MED.values())))
    print('Visuais',relatorio())

