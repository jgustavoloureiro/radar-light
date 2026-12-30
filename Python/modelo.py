"""Regras auditáveis da demonstração. Sem dependências externas."""
import csv
import json
from pathlib import Path
from datetime import datetime, timedelta
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'Base'
COLS = ['id','zona','bairro','uc','espera_h','essencial','anteriores_7d','servico_h','boletim_min','impedimento']
FIELDS = ['instante','aproximado','uc','acima24','acima48','ocorrencias','fonte']
INTS = set(FIELDS[1:]+['espera_h','anteriores_7d','servico_h','boletim_min'])
def ler(path, cols):
    with open(path, encoding='utf-8-sig',newline='') as file:
        rows = csv.DictReader(file)
        if list(rows.fieldnames or []) != cols:
            raise ValueError(f"Colunas inválidas em {path}")
        return list(rows)

def escrever(path, rows):
    with open(path,'w',encoding='utf-8',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def fontes():
    return json.loads((BASE/'fontes.json').read_text(encoding='utf-8'))

def leituras():
    valid=[]
    ids={f['id'] for f in fontes()}
    for raw in ler(BASE/'leituras.csv',FIELDS):
        row={k:(int(v) if v else None) if k in INTS else v for k,v in raw.items()}
        t=datetime.fromisoformat(row['instante'])
        if t.utcoffset()!=timedelta(hours=-3) or (valid and row['instante']<=valid[-1]['instante']):
            raise ValueError('Data inválida ou repetida')
        if row['fonte'] not in ids or row['aproximado'] not in [0,1] or row['uc']<0:
            raise ValueError('Leitura sem fonte ou inválida')
        a,b=row['acima24'],row['acima48']
        if (a is not None and not 0<=a<=row['uc']) or (b is not None and not 0<=b<=(a if a is not None else row['uc'])):
            raise ValueError('Faixas de duração incompatíveis')
        if row['ocorrencias'] is not None and not 0<=row['ocorrencias']<=row['uc']:
            raise ValueError('Quantidade de ocorrências inválida')
        valid.append(row)
    if not valid: raise ValueError('Leituras ausentes')
    return valid

def prioridade(r):
    if r['essencial']!='Nenhum': return 'P0'
    if r['espera_h']>=24: return 'P1'
    if r['anteriores_7d']>=2: return 'P2'
    return 'P3'

def organizar(rows):
    """Separa registros malformados. Um ID repetido invalida todas as suas linhas."""
    from collections import Counter
    import re
    counts=Counter(r.get('id') for r in rows)
    good,bad=[],[]
    for line,rec in enumerate(rows,2):
        try:
            if set(rec)!=set(COLS) or any(not str(v or '').strip() and v!=0 for v in rec.values()):
                raise ValueError('Linha incompleta ou excedente')
            if not re.fullmatch(r'S[0-9]{2,6}',rec['id']): raise ValueError('ID fora do padrão')
            if counts[rec['id']]!=1: raise ValueError('ID repetido')
            r={k:int(v) if k in INTS else v.strip() for k,v in rec.items()}
            if min(r[k] for k in INTS.intersection(r))<0 or min(r['uc'],r['servico_h'])<1:
                raise ValueError('Quantidade ou duração inválida')
            if r['essencial'] not in ('Água','Saúde','Nenhum') or r['zona'] not in ('Norte','Oeste','Sul'):
                raise ValueError('Classificação desconhecida')
            if not all(re.fullmatch(r"[A-Za-zÀ-ÿ0-9 '’-]{1,72}",r[k]) for k in ('bairro','impedimento')):
                raise ValueError('Texto inválido')
            if r['boletim_min']>r['espera_h']*60: raise ValueError('Boletim anterior ao início')
            r.update(prioridade=prioridade(r),uc_h=r['uc']*r['espera_h'])
            good.append(r)
        except (ValueError,TypeError,KeyError) as exc:
            bad.append({'linha':line,'motivo':str(exc)})
    good.sort(key=lambda r:(r['prioridade'],-r['espera_h'] if r['prioridade'] in ('P0','P1') else 0,-r['uc']/r['servico_h'],-r['espera_h'],r['id']))
    for i,r in enumerate(good,1): r['ordem']=i
    return good,bad

def fila():
    rows,bad=organizar(ler(BASE/'casos_demo.csv',COLS))
    if bad or not rows: raise ValueError(f'Carga de demonstração bloqueada. Rejeições: {bad}')
    return rows

def simular(rows, equipes=4, estrategia='proposta', fator=100):
    """Agenda a próxima equipe livre. A classificação é congelada no início."""
    if not 1<=equipes<=12 or not 50<=fator<=200 or not rows: raise ValueError('Cenário inválido')
    if estrategia=='volume':
        rows=sorted(rows,key=lambda r:(r['prioridade']!='P0',r['ordem'] if r['prioridade']=='P0' else -r['uc'],r['id']))
    elif estrategia in ('proposta','mista'): rows=sorted(rows,key=lambda r:r['ordem'])
    else: raise ValueError('Estratégia inválida')
    livres=[0]*equipes
    agenda=[]
    pendentes=list(rows)
    while pendentes:
        idx=livres.index(min(livres))
        r=pendentes[0]
        # Equipe 1 preserva fila antiga. Demais equipes seguem volume por hora.
        if estrategia=='mista' and r['prioridade']!='P0' and not (idx==0 and r['prioridade']=='P1'):
            r=min(pendentes,key=lambda x:(-x['uc']/x['servico_h'],x['ordem']))
        pendentes.remove(r)
        inicio=livres[idx]
        livres[idx]+=r['servico_h']*fator
        fim=livres[idx]/100
        agenda.append(dict(id=r['id'],bairro=r['bairro'],equipe=idx+1,inicio_h=inicio/100,
                           fim_h=fim,total_h=r['espera_h']+fim,uc=r['uc'],prioridade=r['prioridade']))
    return dict(uc_h=round(sum(r['fim_h']*r['uc'] for r in agenda),2),
                pendentes_6h=sum(r['uc'] for r in agenda if r['fim_h']>6),
                alcancam_24h=sum(r['uc'] for r in agenda if r['total_h']>=24),
                espera_mais_antigos=round(mean(r['fim_h'] for r in agenda if r['prioridade']=='P1'),2) if any(r['prioridade']=='P1' for r in agenda) else None,
                prazo_h=max(livres)/100,agenda=agenda)
