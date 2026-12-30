"use strict";
const $=(s)=>document.querySelector(s), D=JSON.parse($('#base').textContent),app=$('#app');
const names=['Interrupções','ANEEL','Calor e turismo','Simulador','Riscos e ações','Fontes'];
const num=(v,d=0)=>v==null?'—':Number(v).toLocaleString('pt-BR',{maximumFractionDigits:d,minimumFractionDigits:d});
const pct=(v,d=1)=>v==null?'—':num(100*v,d)+'%', rs=v=>'R$ '+num(v), esc=v=>String(v??'').replace(/[&<>"']/g,a=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[a]));
const adr=f=>/^https:\/\//i.test(f)?esc(f):'#', url=(id,tx)=>{let f=D.Fontes.find(a=>a.Fonte===id);return f?`<a target="_blank" rel="noopener noreferrer" href="${adr(f.Endereco)}">${esc(tx||f.Veiculo)} ↗</a>`:'—'};
const head=(tag,title,lead)=>`<div class="hero"><div class="intro"><span class="tag">${tag}</span><h1>${title}</h1><p>${lead}</p></div>${$('#cidade').innerHTML}</div>`;
const stats=(list)=>`<div class="grid">${list.map(([label,n,note])=>`<div class="card kpi"><span>${label}</span><b class="stat">${n}</b><small>${note}</small></div>`).join('')}</div>`;
const table=(head,rows,nums=[],wrap=[],active=-1)=>`<div class="tablewrap"><table><thead><tr>${head.map((t,i)=>`<th class="${nums.includes(i)?'num':''}">${t}</th>`).join('')}</tr></thead><tbody>${rows.map((r,j)=>`<tr class="${j===active?'hi':''}">${r.map((v,i)=>`<td class="${nums.includes(i)?'num':''} ${wrap.includes(i)?'wrap':''}">${v??'—'}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const meter=(name,value,pc)=>`<div class="meter"><div class="row"><span>${name}</span><b>${value}</b></div><div class="track"><i style="width:${Math.min(100,Math.max(0,pc))}%"></i></div></div>`;
const opts=(values,sel,format=String)=>values.map(v=>`<option ${v==sel?'selected':''} value="${esc(v)}">${format(v)}</option>`).join('');
function download(t){
 let rows=D[t], keys=Object.keys(rows[0]);
 function cell(v){
  if(typeof v==='number')return String(v).replace('.',',');
  let s=String(v??''); if(/^[=+\-@]/.test(s))s="'"+s;
  return '"'+s.replace(/"/g,'""')+'"';
 }
 let csv=[keys,...rows.map(r=>keys.map(k=>r[k]))].map(row=>row.map(cell).join(';')).join('\r\n');
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\uFEFF',csv],{type:'text/csv;charset=utf-8'}));a.download=t+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),800)
}
const button=t=>`<button class="outline" onclick="download('${t}')">Exportar CSV ↓</button>`;
let dia="Todos", ano=2025, n=5, margin=.02, risk="R05";
function capital(){
 const rows=D.Capital.filter(v=>dia==='Todos'||v.Dia===dia),end=rows.at(-1),max=Math.max(...rows.map(r=>r.UC)),peak=rows.find(r=>r.UC===max),last=D.Capital.at(-1);
 app.innerHTML=head('Rio de Janeiro   /   27 a 29 dez 2026','Interrupções de energia no Rio','Acompanhe a falta de luz na capital, a concentração por bairro e a duração dos cortes na área atendida pela Light.')+
 stats([['Capital · '+end.Momento,num(end.UC),'UC sem energia na última leitura'],['Maior saldo observado',num(max),peak.Momento+' · '+num(rows.length)+' leituras'],['Variação desde o pico',pct(end.UC/max-1),num(end.UC-max)+' UC de diferença líquida'],['Copa e Ipanema · 11h38',pct(last.DoisBairros/last.UC),num(last.DoisBairros)+' UC da capital em 29/12']])+
 `<div class="split"><section class="card"><div class="row"><h2>Unidades sem energia na capital</h2><select aria-label="Dia do recorte" id="dia">${opts(['Todos','27/12','28/12','29/12'],dia,v=>v==='Todos'?'Todos os dias':v)}</select></div>
 <small class="muted">Escolha uma barra para consultar a leitura e a publicação.</small>
 <div class="chart">${[0,1,2,3,4].map(i=>`<span class="y" style="bottom:${25*i}%">${i?i*10+' mil':0}</span>`).join('')}${rows.map((r,i)=>`<button data-i="${i}" type="button" class="col" title="${r.Momento} · ${num(r.UC)} UC" aria-label="${r.Momento}, ${num(r.UC)} UC" style="--h:${r.UC/400}%"><i class="${r.Precisao==='Aproximada'?'aprox':''}"></i></button>`).join('')}</div>
 <div class="axis">${[...new Set(rows.map(r=>r.Dia))].map(d=>`<span style="flex:${rows.filter(r=>r.Dia===d).length}">${d}</span>`).join('')}</div><div class="legend"><span><i></i>Publicada</span><span><i class="hatch"></i>Aproximada</span><span>Intervalos irregulares</span></div>
 <div id="leitura" class="focus" aria-live="polite"></div></section>
 <section class="card"><div class="row"><h2>Impacto por bairro</h2><span class="pill">29/12 · 9h08</span></div><small class="muted">Participação no total de 38.680 UC da cidade.</small><div class="bars">${D.Bairros.map(r=>meter(esc(r.Bairro),num(r.UC)+' · '+pct(r.UC/38680),100*r.UC/38680)).join('')}</div><small>Demais bairros é a diferença entre o total e os seis bairros identificados. ${url(11,'Ver fonte')}</small></section></div>
 <div class="equal"><div class="card"><span class="tag">Toda a concessão · 29/12 às 23h08</span><b class="stat">Mais de 33,4 mil UC</b><p>Das 3.841 unidades há mais de um dia sem energia, 627 já ultrapassavam 48 horas. A contagem inclui outros municípios.</p>
 ${table(['Horário','UC sem luz','Fonte'],D.Concessao.map(r=>[r.Momento,esc(r.Leitura),url(r.Fonte)]),[1])}</div>
 <div class="card"><span class="tag">Leitura operacional</span><h2 style="margin-top:8px">Onde investigar primeiro</h2><p>Às 11h38 de 29/12, a capital concentrava ${pct(last.UC/last.Concessao)} das ${num(last.Concessao)} unidades sem luz na concessão. Copacabana e Ipanema reuniam mais da metade do saldo municipal. ${url(29)}</p><p>Separar interrupções longas e retornos parciais evita encerrar um caso enquanto um trecho segue sem energia. A redução do saldo entre horários também depende de novas ocorrências.</p><div class="note">UC significa unidade consumidora. A contagem inclui residências, comércio e outros estabelecimentos. Os saldos de vários horários se sobrepõem.</div></div></div>
 <section class="card sub"><div class="row"><h2>Leituras da capital · ${rows.length} de ${D.Capital.length}</h2>${button('Capital')}</div>${table(['Dia e hora','UC sem energia','Acima de 24h','Acima de 48h','Acima de 72h','Ocorrências','Fonte'],[...rows].reverse().map(r=>[r.Momento,...[r.UC,r.Acima24h,r.Acima48h,r.Acima72h,r.Ocorrencias].map(v=>num(v)),url(r.Fonte)]),[1,2,3,4,5])}<p class="muted">Traços indicam ausência de dados. A exportação contém todos os horários, com referências específicas para ocorrências, concessão e bairros.</p></section>`;
 $('#dia').onchange=e=>{dia=e.target.value;capital();$('#dia').focus({preventScroll:true})};
 let cols=[...document.querySelectorAll('.col')];function show(i){
  cols.forEach((c,j)=>{c.classList.toggle('active',j===i);c.setAttribute('aria-pressed',String(j===i))});
  let r=rows[i];$('#leitura').innerHTML=`<span>${r.Momento}</span><b>${num(r.UC)} UC</b>${r.Precisao==='Aproximada'?'<small>Referência aproximada</small>':''} ${url(r.Fonte)}`
 }
 cols.forEach((c,i)=>{c.onclick=()=>show(i);c.onfocus=()=>show(i)});show(rows.length-1);
}
function aneel(){
 let hist=D.Historico,sel=hist.find(r=>r.Ano==ano),rows=D.Ranking.filter(r=>r.Ano==ano),idx=rows.findIndex(r=>r.Empresa==='Light');
 app.innerHTML=head('ANEEL   /   2021 a 2025','Continuidade do serviço','O DGC compara duração e frequência de interrupções com os limites anuais de cada distribuidora. Quanto menor o índice, melhor o desempenho relativo.')+
 stats([['DGC Light · '+ano,num(sel.Light,2),url(sel.Fonte,'Tabela oficial')],['Classificação da Light',sel.Lugar+'ª','Entre '+rows.length+' distribuidoras de grande porte'],['DGC Enel RJ',num(sel.EnelRJ,2),'Outra área de concessão'],['Mediana do grupo',num(sel.Mediana,2),'Mais de 400 mil UC por distribuidora']])+
 `<div class="equal"><section class="card"><h2>Como o índice da Light mudou</h2>${hist.map(r=>meter(r.Ano+'  ·  '+r.Lugar+'ª de '+r.Participantes,num(r.Light,2),r.Light*100)).join('')}<small>Escala de 0 a 1 para os valores da Light nesta série.</small></section>
 <section class="card"><h2>A Light estava no topo em 28/12?</h2><p>Uma reportagem da Agência O Globo atribuiu ao ONS a liderança da Light em unidades sem luz no fim da tarde, com 43.396 na concessão. O histórico simultâneo das outras distribuidoras no painel da ANEEL não pôde ser recuperado.</p><p>${url(12,'Relato da imprensa')} &nbsp; ${url(25,'Painel da ANEEL')}</p><div class="note">O ranking anual mede outra dimensão do serviço. Em 2025, Light e Copel empataram no 27º lugar, ambas com DGC de 0,84. ${url(35,'ANEEL')}</div></section></div>
 <section class="card sub"><div class="row"><h2>Ranking completo do grupo</h2><div class="ctrl"><label>Ano <select id="ano">${opts(hist.map(r=>r.Ano),ano)}</select></label>${button('Ranking')}</div></div>
 ${table(['Posição','Distribuidora','Região','DGC','Fonte'],rows.map(r=>[r.Posicao+'ª',esc(r.Sigla),r.Regiao,num(r.Indice,2),url(r.Fonte)]),[3],[],idx)}<p class="muted">A exportação inclui os cinco anos e preserva os empates oficiais.</p></section>`;
 $('#ano').onchange=e=>{ano=+e.target.value;aneel();$('#ano').focus({preventScroll:true})}
}
function clima(){
 app.innerHTML=head('Exposição no verão   /   Rio de Janeiro','Calor, turismo e demanda','Temperatura alta e maior circulação de visitantes ajudam a escolher quando reforçar o monitoramento. Para estimar a carga, é preciso medir o consumo por trecho.')+
 stats([['Máxima observada','40,0 °C','Vila Militar · 26/12 · '+url(17)],['Índice de calor','46,0 °C','Em 27/12 · '+url(18)],['Turistas projetados',num(D.Turismo[1].Visitantes),'De 23/12 a 03/01 · '+url(14,'Riotur')],['Reservas no município','88,59%','Noite de 31/12 · '+url(15)]])+
 `<div class="equal"><section class="card"><div class="row"><h2>Máximas diárias</h2>${button('Clima')}</div>${table(['Dia','Máxima','Tipo','Referência','Fonte'],D.Clima.map(r=>[r.Dia,num(r.Maxima,1)+' °C',`<span class="pill ${r.Tipo==='Prevista'?'warn':''}">${r.Tipo}</span>`,esc(r.Estacao),url(r.Fonte)]),[1])}<p class="muted">As previsões são as publicadas à época. As estações observadas variam no período.</p></section>
 <section class="card"><div class="row"><h2>Prévias por polo hoteleiro</h2>${button('Hoteis')}</div>${D.Hoteis.map(r=>meter(esc(r.Polo),pct(r.Ocupacao,2),r.Ocupacao*100)).join('')}<div class="note">As prévias por polo cobrem um período diferente da reserva municipal para a noite da virada. O fluxo estimado de turistas também abrange vários dias.</div></section></div>
 <section class="card sub"><h2>Planejar antes da primeira onda de calor</h2><p>Um estudo sobre o Rio encontrou aumento de 0,27 dia por ano na quantidade de dias de primavera acima de 30 °C. ${url(22,'Estudo climático')}</p><p>Testar a antecipação das inspeções para setembro. Comparar trechos de carga e tipologia semelhantes, registrando mínima noturna, umidade, vento, chuva, calendário de eventos, ocupação hoteleira e corrente máxima. Avaliar a variação de UC-h e de reincidência em sete dias.</p></section>`
}function sim(){
 const rows=D.Cenarios.filter(r=>r.Equipes===n),[v,m]=rows,delta=m.Impacto/v.Impacto-1,tr=D.Teste.find(t=>t.Margem===margin);
 const teste=(delta<=margin&&m.Saldo6h<v.Saldo6h&&m.Chegam24h<=v.Chegam24h),reg=r=>D.Regras.find(b=>b.Regra===r.Regra).Estrategia;
 app.innerHTML=head('Simulação   /   18 casos fictícios','Como distribuir as equipes?','Todas as regras atendem os serviços essenciais primeiro. Compare a estratégia de maior volume com a reserva de uma equipe para esperas longas e com a prioridade por classe.')+
 `<section class="card sub"><div class="row"><div class="ctrl"><label>Equipes no cenário-base <select id="qt">${opts(Array.from({length:12},(_,i)=>i+1),n)}</select></label><label>Margem em UC-h <select id="mg">${opts(D.Teste.map(r=>r.Margem),margin,x=>pct(x,0))}</select></label></div><span class="pill ${teste?'':'warn'}">${teste?'A reserva passou nos três critérios':'Revisar a reserva neste cenário'}</span></div></section>`+
 stats([['Saldo em 6h · reserva',num(m.Saldo6h),'UC ainda sem energia'],['Redução em 6h',num(v.Saldo6h-m.Saldo6h),'UC a menos em relação à regra de volume'],['Redução no grupo ≥ 24h',num(v.Chegam24h-m.Chegam24h),'Valor negativo indica piora'],['Variação de UC-h',(delta>0?'+':'')+pct(delta,2),'Comparação com maior volume']])+
 `<section class="card sub"><div class="row"><h2>Resultados por estratégia · ${n} equipe(s)</h2>${button('Cenarios')}</div>${table(['Estratégia','UC-h futuras','Saldo em 6h','UC ≥ 24h','Espera P1','Fim do turno'],rows.map(r=>[reg(r),num(r.Impacto),num(r.Saldo6h),num(r.Chegam24h),num(r.EsperaP1,2)+' h',num(r.Fim,1)+' h']),[1,2,3,4,5],[],1)}
 <small class="sub">UC-h é a soma das horas futuras até o retorno ponderadas pelas unidades afetadas. A espera P1 mede o tempo médio adicional dos casos que já aguardavam 24 horas ou mais.</small></section>
 <div class="equal"><section class="card"><span class="tag">Teste de estresse · cinco equipes fixas</span><b class="stat">${tr.Aprovacoes} de ${tr.Pares} rodadas</b><p>A reserva atendeu a todos os critérios em ${pct(tr.Taxa)} dos testes com margem de ${pct(margin,0)}.</p>
 ${meter('Dentro da margem de UC-h',num(tr.Dentro),100*tr.Dentro/tr.Pares)}${meter('Menor saldo em 6h',num(tr.MenorSaldo),100*tr.MenorSaldo/tr.Pares)}${meter('Sem piora no grupo de 24h',num(tr.SemPiora24h),100*tr.SemPiora24h/tr.Pares)}
 <div class="note">As condições precisam ocorrer na mesma rodada. Cada estratégia enfrenta os mesmos seis casos adicionais, reparos com variação de até 40% e 30 minutos extras por serviço.</div></section>
 <section class="card"><div class="row"><h2>Sensibilidade à margem</h2>${button('Pares')}</div>${table(['Margem','Aprovações','Taxa'],D.Teste.map(r=>[pct(r.Margem,0),num(r.Aprovacoes),pct(r.Taxa)]),[1,2],[],D.Teste.indexOf(tr))}
 <p><b>Decisão proposta</b></p><p>Manter a reserva em teste. Antes de adotar a regra, repetir a comparação com tempos de deslocamento, duração dos reparos e chamados reais. A taxa é própria do exercício.</p></section></div>
 <details class="card"><summary>Examinar os 18 casos simulados</summary>${table(['Caso','Bairro','UC','Espera','Prioridade','Impedimento'],D.Fila.map(r=>[r.Codigo,esc(r.Bairro),num(r.UC),r.Espera+' h',r.Prioridade,esc(r.Impedimento)]),[2,3])}${button('Fila')}</details>`;
 for(const el of ['qt','mg'])$('#'+el).onchange=e=>{if(el==='qt')n=+e.target.value;else margin=+e.target.value;sim();$('#'+el).focus({preventScroll:true})}
}
function riscos(){
 const rows=D.Riscos.slice().sort((a,b)=>b.GUT-a.GUT||b.NPR-a.NPR),r=rows.find(a=>a.Codigo===risk),sum=f=>rows.reduce((v,a)=>v+a[f],0);
 let grid='';
 for(let p=5;p>=1;p--){grid+='<span>'+p+'</span>';for(let i=1;i<=5;i++){
 let a=rows.filter(b=>b.P===p&&b.I===i),codes=a.map(b=>b.Codigo).join(' · '),v=p*i;
 grid+=`<button ${!codes?'disabled':''} class="r${v>=20?3:v>=12?2:v>=6?1:0} ${r.P===p&&r.I===i?'chosen':''}" title="P ${p} × I ${i}" data-ids="${a.map(b=>b.Codigo).join(',')}">${codes||v}</button>`
 }}grid+='<span></span>'+[1,2,3,4,5].map(i=>'<span>'+i+'</span>').join('');
 app.innerHTML=head('Plano proposto   /   premissas ilustrativas','O que corrigir primeiro','Use a matriz para avaliar exposição, GUT para ordenar prioridades e FMEA para identificar controles com baixa detecção. Valide as notas com as equipes responsáveis.')+
 stats([['Riscos avaliados',rows.length,'Probabilidade e impacto de 1 a 5'],['Prioridade GUT',rows[0].Codigo+' · '+rows[0].GUT,esc(rows[0].Risco)],['Esforço previsto',num(sum('Horas'))+' h','Hipótese para o piloto'],['Custo estimado',rs(sum('Custo')),'Horas × tarifa + despesas extras']])+
 `<div class="equal"><section class="card"><h2>Matriz de risco · 5 × 5</h2><p class="muted">Probabilidade no eixo vertical e impacto no horizontal. Clique em uma célula ocupada para alternar seus riscos.</p><div class="riskgrid">${grid}</div><small class="sub">Cores por pontuação inicial, de 1 a 5, 6 a 11, 12 a 19 e 20 a 25. Os números das células vazias são as pontuações possíveis.</small></section>
 <section class="card stack"><div class="row"><span class="tag">Risco selecionado</span><select aria-label="Risco" id="risco">${opts(D.Riscos.map(a=>a.Codigo),risk)}</select></div><h2>${esc(r.Risco)}</h2><p><b>${esc(r.Acao)}</b><br>${esc(r.Dono)} · ${r.Prazo} dia(s) · ${rs(r.Custo)}</p><p>${esc(r.Evidencia)}</p><p>Indicador proposto — ${esc(r.Indicador)}. A meta do piloto é reduzir o valor em ${pct(r.Meta,0)}.</p><div class="note">Exposição de ${r.Exposicao} pontos, com alvo de ${r.Residual}. GUT de ${r.GUT} e número de prioridade de risco (NPR) de ${r.NPR}.</div></section></div>
 <section class="card sub"><div class="row"><h2>Prioridades do piloto</h2>${button('Riscos')}</div>${table(['ID','Risco','Inicial','Alvo','GUT','NPR','Responsável','Custo'],rows.map(a=>[`<button class="outline" data-ids="${a.Codigo}">${a.Codigo}</button>`,esc(a.Risco),a.Exposicao,a.Residual,a.GUT,a.NPR,esc(a.Dono),rs(a.Custo)]),[2,3,4,5,7],[1,6],rows.indexOf(r))}
 <p class="muted">GUT = gravidade × urgência × tendência. NPR = impacto × ocorrência × dificuldade de detecção. As notas variam de 1 a 5. A exposição é o produto entre probabilidade e impacto.</p></section>
 <div class="equal"><section class="card"><span class="tag">PDCA · piloto de 30 dias</span><h2>Testar a confirmação por trecho</h2><p><b>Planejar.</b> Em sete dias, medir retornos parciais e reaberturas em dois conjuntos comparáveis.</p><p><b>Executar.</b> Durante duas semanas, validar no piloto o saldo por trecho antes de encerrar cada ocorrência. Preservar o atendimento aos serviços essenciais.</p><p><b>Verificar.</b> Até o dia 28, comparar reaberturas em 24h por 100 encerramentos, UC-h e tempo de espera entre conjuntos.</p><p><b>Agir.</b> No dia 30, revisar desvios e decidir se o controle deve ser mantido, ajustado ou interrompido.</p></section>
 <section class="card"><span class="tag">SDCA · rotina após validação</span><h2>Sustentar a melhoria</h2><p><b>Padronizar.</b> Definir o registro mínimo de cada trecho, o responsável e o critério de baixa.</p><p><b>Executar.</b> Na troca de turno, reconciliar UC afetadas, confirmadas, pendentes e sem informação.</p><p><b>Verificar.</b> Qualidade revisa semanalmente uma amostra de dez baixas, incluindo casos reabertos.</p><p><b>Agir.</b> Uma divergência relevante volta à supervisão. Se a falha se repetir, reabrir o PDCA e revisar a instrução de trabalho.</p></section></div>`;
 $('#risco').onchange=e=>{risk=e.target.value;riscos();$('#risco').focus({preventScroll:true})};
 document.querySelectorAll('button[data-ids]:enabled').forEach(b=>b.onclick=()=>{let a=b.dataset.ids.split(',');risk=a[(a.indexOf(risk)+1)%a.length];riscos();$('#risco').focus()})
}
function fontes(){
 app.innerHTML=head('Rastreabilidade   /   edição de dados','Fontes e cobertura','A série municipal reúne leituras publicadas pela imprensa. O ranking de continuidade vem das tabelas anuais da ANEEL. As simulações usam dados fictícios identificados à parte.')+
 `<section class="card sub"><div class="row"><h2 id="total"></h2><div class="ctrl"><input id="q" aria-label="Buscar fontes" type="search" placeholder="Buscar veículo ou tema">${button('Fontes')}</div></div><div id="refs"></div></section><section class="card sub"><h2>Dados desta edição</h2><p class="muted">Exporte qualquer tabela para usar no Excel. Os dados de Fila até Riscos são de demonstração.</p><div class="ctrl sub">${Object.keys(D).map(k=>`<button class="outline" onclick="download('${k}')">${k} · ${num(D[k].length)} ↓</button>`).join('')}</div></section>`;
 const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');
 function listar(){let q=norm($('#q').value),rows=D.Fontes.filter(r=>norm(Object.values(r).join(' ')).includes(q));$('#total').textContent=rows.length+' de '+D.Fontes.length+' fontes';$('#refs').innerHTML=rows.length?table(['Nº','Publicação','Referência','Uso no estudo'],rows.map(r=>[r.Fonte,url(r.Fonte),esc(r.Referencia),esc(r.Nota)]),[],[1,2,3]):'<p>Nenhum resultado. Tente outra palavra.</p>'}
 $('#q').oninput=listar;listar()
}
function go(i){
 document.querySelector('nav').innerHTML=names.map((tx,j)=>`<button onclick="go(${j})" aria-pressed="${i===j}" class="${i===j?'on':''}">${tx}</button>`).join('');
 [capital,aneel,clima,sim,riscos,fontes][i]();
 const tab=document.querySelector('nav .on');tab.scrollIntoView({inline:'nearest',block:'nearest'});window.scrollTo(0,0)
}
go(0)

