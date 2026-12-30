"""Produz o painel HTML local sem CDN nem servidor."""
import base64,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def gerar():
    rec=ROOT/'Recursos'
    html=(rec/'painel.html.in').read_text(encoding='utf-8')
    dados=json.loads((ROOT/'Dados/energia.json').read_text(encoding='utf-8'))
    for nome in ('400Regular.woff','700Bold.woff','light.webp'):
        html=html.replace('@'+nome+'@',base64.b64encode((rec/nome).read_bytes()).decode())
    html=html.replace('@CIDADE@',(rec/'rio.svg').read_text(encoding='utf-8'))
    html=html.replace('@LICENCA@',(rec/'OFL.txt').read_text(encoding='utf-8').replace('--','—'))
    html=html.replace('@JS@',(rec/'painel.js').read_text(encoding='utf-8'))
    html=html.replace('@DADOS@',json.dumps(dados,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
    (ROOT/'Energia_Rio_Painel.html').write_text(html,encoding='utf-8')
if __name__=='__main__':gerar()
