"""Conferência de fotografias comparáveis e exposição em arquivos mensais da ANEEL."""
import csv
import io
import re
import zipfile
from contextlib import contextmanager, ExitStack
from datetime import datetime, timedelta
from collections import Counter, defaultdict
from pathlib import Path

CAMPOS = ('SigAgente','NumCNPJDistribuidora','CodInterrupcao','CodMunicipioIBGE',
          'DatInicioInterrupcao','DatFimInterrupcao','QtdConsumidoresAfetados')

@contextmanager
def abrir(path, encoding):
    with ExitStack() as pilha:
        if zipfile.is_zipfile(path):
            arq = pilha.enter_context(zipfile.ZipFile(path))
            candidatos = [n for n in arq.namelist() if n.lower().endswith('.csv')]
            if len(candidatos) != 1:
                raise ValueError('Selecione um ZIP com um único CSV ou extraia o CSV desejado.')
            binario = pilha.enter_context(arq.open(candidatos[0]))
        else:
            binario = pilha.enter_context(Path(path).open('rb'))
        entrada = pilha.enter_context(io.TextIOWrapper(binario, encoding=encoding, newline=''))
        topo = entrada.readline().strip()
        sep = ';' if topo.count(';') > topo.count(',') else ','
        colunas = [n.strip() for n in next(csv.reader([topo], delimiter=sep))]
        if len(colunas) != len(set(colunas)):
            raise ValueError('Colunas repetidas')
        yield csv.DictReader(entrada, fieldnames=colunas, delimiter=sep)

def comparar(path):
    """Ordena apenas as empresas incluídas. Empate recebe a mesma posição."""
    dados, nomes = [], set()
    with abrir(path,'utf-8-sig') as rows:
        if rows.fieldnames != ['instante','distribuidora','sem_luz','base_ativa']:
            raise ValueError('Use o modelo de distribuidoras do painel.')
        for i, r in enumerate(rows, 2):
            if None in r or None in r.values():
                raise ValueError(f'Linha {i} incompleta')
            nome = r['distribuidora'].strip().upper()
            ts = datetime.fromisoformat(r['instante'])
            if ts.utcoffset()!=timedelta(hours=-3) or (dados and dados[0]['instante']!=ts.isoformat()):
                raise ValueError('A comparação exige um único instante no fuso de Brasília.')
            if not nome or nome in nomes or not re.match(r'^[A-ZÀ-Ú0-9]',nome):
                raise ValueError('Distribuidora inválida ou repetida')
            nomes.add(nome)
            n,b = int(r['sem_luz']),int(r['base_ativa'])
            if not 0<=n<=b or b<1: raise ValueError(f'Base inválida na linha {i}')
            dados.append(dict(instante=ts.isoformat(),distribuidora=nome,sem_luz=n,
                              base_ativa=b,por_mil=round(1000*n/b,4)))
    if len(dados)<2: raise ValueError('Amostra insuficiente')
    for r in dados:
        r['posicao_total']=1+sum(x['sem_luz']>r['sem_luz'] for x in dados)
        r['posicao_taxa']=1+sum(x['sem_luz']*r['base_ativa']>r['sem_luz']*x['base_ativa'] for x in dados)
    return sorted(dados,key=lambda r:(r['posicao_total'],r['distribuidora']))

def mensal(path, inicio, fim, sigla='', municipio='', encoding='utf-8-sig'):
    """Lê em fluxo, recorta na janela [início, fim) e agrega por distribuidora.
    Horários civis do arquivo, sem conversão. Verificar fuso antes de cruzar UFs.
    Não identifica UC distintas, posição nacional ou residência do consumidor.
    """
    a,b = map(datetime.fromisoformat,(inicio,fim))
    if a.tzinfo or b.tzinfo or a>=b: raise ValueError('Use horário local, em ordem e sem sufixo de fuso.')
    totais = defaultdict(Counter)
    vistos = set()
    qualidade = Counter()
    with abrir(path,encoding) as rows:
        faltam = set(CAMPOS)-set(rows.fieldnames)
        if faltam: raise ValueError('Campos ausentes: '+', '.join(sorted(faltam)))
        for r in rows:
            qualidade['lidas']+=1
            agente=(r.get('SigAgente') or '').strip().upper()
            if sigla and agente!=sigla.upper(): continue
            if municipio and (r.get('CodMunicipioIBGE') or '').strip()!=str(municipio): continue
            qualidade['no_recorte_de_agente_e_instalacao']+=1
            try:
                if None in r or any(not (r.get(k) or '').strip() for k in CAMPOS): raise ValueError
                ini,final = [datetime.strptime(r[k].strip(),'%d/%m/%Y %H:%M:%S')
                             for k in ('DatInicioInterrupcao','DatFimInterrupcao')]
                qtd = int(r['QtdConsumidoresAfetados'])
                if final<=ini or qtd<0: raise ValueError
            except (TypeError,ValueError):
                qualidade['invalidas_ou_sem_fim']+=1
                continue
            seg = int((min(final,b)-max(ini,a)).total_seconds())
            if seg<=0: continue
            ident = tuple(r[k].strip() for k in CAMPOS)+((r.get('CodConjUnidadeConsumidora') or '').strip(),)
            if ident in vistos:
                qualidade['repeticoes_exatas_na_chave']+=1
                continue
            vistos.add(ident)
            totais[agente].update(registros=1,uc_evento=qtd,uc_seg=qtd*seg)
            qualidade['usadas']+=1
    return {'aviso':'Exposição de registros com início e fim válidos. Pode haver sobreposição de UC. O município é o da instalação. Sem uso como ranking instantâneo.',
            'janela_local':[inicio,fim],'controle':dict(qualidade),
            'exposicao':[dict(distribuidora=k,registros=v['registros'],uc_evento=v['uc_evento'],
                               uc_h=round(v['uc_seg']/3600,3)) for k,v in sorted(totais.items())]}

if __name__=='__main__':
    import argparse, json
    p=argparse.ArgumentParser(description='Ler arquivos locais comparáveis. Saída JSON.')
    sub=p.add_subparsers(dest='modo',required=True)
    foto=sub.add_parser('comparar')
    foto.add_argument('arquivo')
    hist=sub.add_parser('mensal')
    for campo in ('arquivo','inicio','fim'):
        hist.add_argument(campo)
    hist.add_argument('--sigla',default='')
    hist.add_argument('--municipio',default='')
    hist.add_argument('--encoding',default='utf-8-sig')
    a=p.parse_args()
    if a.modo=='comparar':
        saida={'aviso':'Posições relativas apenas aos registros fornecidos. Validar alcance nacional antes de publicar.','empresas':comparar(a.arquivo)}
    else:
        saida=mensal(a.arquivo,a.inicio,a.fim,a.sigla,a.municipio,a.encoding)
    print(json.dumps(saida,ensure_ascii=False,indent=2))
