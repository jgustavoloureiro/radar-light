"""Reproduz o estresse de 300 turnos pareados da versão anterior em Python puro."""
import csv, math, sys
from modelo import BASE,fila,escrever
from functools import cmp_to_key

def gerar(seed=1439):
    def sorteio():
        nonlocal seed
        seed=(1664525*seed+1013904223) % 2**32
        return seed/(2**32)
    casos=fila()
    regras={'volume':[],'mista':[],'proposta':[]}
    for rep in range(1,301):
        entrada=[dict(r,chega=0) for r in casos]
        for i in range(6):
            r=casos[int(sorteio()*len(casos))]
            entrada.append(dict(r,id='N'+str(i),ordem=50+i,chega=int(sorteio()*360)+1,
                                espera_h=0,anteriores_7d=0,essencial='Nenhum'))
        for r in entrada:
            r['minutos']=max(1,math.floor(r['servico_h']*60*(1+(2*sorteio()-1)*40/100)+30+.5))
        for regra in regras:
            livres=[0]*5
            pendentes=entrada.copy()
            horas=0.0
            saldo=antigos=0
            while pendentes:
                agora=min(livres)
                j=livres.index(agora)
                aptos=[r for r in pendentes if r['chega']<=agora]
                if not aptos:
                    proxima=min(r['chega'] for r in pendentes)
                    livres=[max(t,proxima) for t in livres]
                    continue
                def espera(x):
                    return 60*x['espera_h']+agora-x['chega']
                def prioridade(x):
                    if x['essencial']!='Nenhum':return 0
                    if espera(x)>=1440:return 1
                    return 2 if x['anteriores_7d']>=2 else 3
                def desempate(a,b):
                    u,v=prioridade(a),prioridade(b)
                    if u==0 or v==0:return u-v or espera(b)-espera(a)
                    if regra=='volume':
                        return b['uc']-a['uc'] or (a['id']>b['id'])-(a['id']<b['id'])
                    if regra=='proposta' or (j==0 and (u==1 or v==1)):
                        if u!=v:return u-v
                        if u==1:return espera(b)-espera(a) or a['ordem']-b['ordem']
                    return b['uc']/b['servico_h']-a['uc']/a['servico_h'] or a['ordem']-b['ordem']
                x=min(aptos,key=cmp_to_key(desempate))
                pendentes.remove(x)
                fim=agora+x['minutos']
                livres[j]=fim
                horas+=x['uc']*(fim-x['chega'])/60
                if fim>360:saldo+=x['uc']
                if fim-x['chega']+60*x['espera_h']>=1440:antigos+=x['uc']
            regras[regra].append(dict(regra=regra,rodada=rep,n=5,novos=6,desvio=40,atraso=30,
                uc_h=round(horas,3),saldo_6h=saldo,uc_24h=antigos,fim_h=round(max(livres)/60,3)))
    return [r for regra in regras.values() for r in regra]

def conferir():
    path=BASE/'estresse_demo.csv'
    rows=gerar()
    if '--gravar' in sys.argv:
        escrever(path,rows)
    with path.open(encoding='utf-8-sig') as f:
        anteriores={(r['regra'],int(r['rodada'])):r for r in csv.DictReader(f)}
    assert len(anteriores)==len(rows)==900
    for r in rows:
        a=anteriores[r['regra'],r['rodada']]
        for k,v in r.items():
            if k!='regra':
                assert abs(float(a[k])-v)<.00001,(r['regra'],r['rodada'],k,a[k],v)
    print('900 resultados reproduzidos com semente 1439.')
if __name__=='__main__':conferir()
