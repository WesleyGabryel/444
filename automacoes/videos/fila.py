"""Giro Solto. python fila.py lote.json [ID estado [ISO_RETRY]]
Gravar o JSON atualizado no GitHub antes de enviar e após cada resposta.
Um único escritor por lote. Nunca incluir tokens ou URLs privadas.
"""
import json, re, sys, os
from datetime import datetime, timedelta, timezone
from pathlib import Path

def check(value, message):
    if not value:
        raise ValueError(message)

def validate(batch):
    dt = datetime.fromisoformat(batch['horario'])
    check(dt.utcoffset()==timedelta(hours=-4) and dt.hour in (4,20)
          and dt.minute==dt.second==dt.microsecond==0, 'horário de Ariquemes')
    prefix = dt.strftime('%Y%m%d-%H')
    targets = {'ig': ('instagram_reels','@GiroSoltoOficial',5),
               'tt': ('tiktok','@GiroSoltoOficial',5)}
    if dt.date().isoformat() >= '2026-12-31':
        targets['yt']=('youtube_shorts','Turma Zumbidu',5)
    elif dt.hour==4:
        targets['yt']=('youtube_shorts','Turma Zumbido',1)
    expected = {f'{prefix}-{key}{i}':(dest,account)
                for key,(dest,account,n) in targets.items() for i in range(1,n+1)}
    seen=set()
    for row in batch['videos']:
        ident=row['id']
        check(expected.pop(ident,None)==(row['destino'],row['conta']),ident)
        check(row['estado'] in transitions, 'estado')
        for field in ('titulo','gancho_2s','prompt_astra_6_3_ultra'):
            value=row[field].strip().casefold()
            check(value and (field,value) not in seen,field)
            seen.add((field,value))
        tags=row['hashtags']
        check(isinstance(tags,list) and tags and len(tags)==len(set(tags))
              and all(re.fullmatch(r'#\w+',tag) for tag in tags),'hashtags')
        check(row['fontes'] and isinstance(row['fontes'],list) and
              all(re.fullmatch(r'https://\S+',url) for url in row['fontes']),'fontes')
        if row['destino']=='youtube_shorts':
            check(row['infantil'] is True,'infantil')
        if row['estado'] in ('agendado','publicado'):
            check(row.get('confirmacao','').strip(),'confirmação')
    check(not expected,'faltam vídeos')
    if batch.get('retomar_em'):
        check(datetime.fromisoformat(batch['retomar_em']).tzinfo,'fuso da retomada')

transitions={'pendente':{'pronto','bloqueado'},'bloqueado':{'pendente','pronto'},
             'pronto':{'enviando','bloqueado'},'enviando':{'agendado','publicado','bloqueado','pronto'},
             'agendado':{'publicado','bloqueado'},'publicado':set()}

def advance(batch,ident,state,retry=None):
    validate(batch)
    row=next(r for r in batch['videos'] if r['id']==ident)
    check(state in transitions[row['estado']],'transição inválida')
    if state=='enviando':
        check(not any(r['estado']=='enviando' for r in batch['videos']),'reconciliar envio anterior')
        if batch.get('retomar_em'):
            check(datetime.now(timezone.utc)>=datetime.fromisoformat(batch['retomar_em']),'fila pausada')
            batch.pop('retomar_em')
    if retry:
        check(state in ('pronto','bloqueado'),'retry')
        batch['retomar_em']=retry
    row['estado']=state
    validate(batch)

if __name__=='__main__':
    path=Path(sys.argv[1])
    batch=json.loads(path.read_text(encoding='utf8'))
    validate(batch)
    if len(sys.argv)>2:
        advance(batch,*sys.argv[2:])
        tmp=path.with_suffix('.tmp')
        tmp.write_text(json.dumps(batch,ensure_ascii=False,indent=2),encoding='utf8')
        os.replace(tmp,path)
    print(json.dumps({r['id']:r['estado'] for r in batch['videos']}))
