# Lotes de vídeo de Ariquemes

O agendador do ChatGPT inicia a preparação às 01h e 17h locais. A publicação e a conferência ocorrem às 04h e 20h, respectivamente, no horário de Ariquemes (UTC−4). O script valida e atualiza o estado localmente. Ele não renderiza vídeos nem chama APIs sociais. A publicação depende da execução do agente e das integrações disponíveis.

## Contrato JSON

Use lotes/AAAAMMDD-HH.json, com horario ISO 8601 local incluindo -04:00 e videos como lista. Exemplo estrutural abreviado, sem autorização de envio e sem dados reais de tendências.

```json
{
  "horario": "2026-12-31T20:00:00-04:00",
  "videos": [
    {
      "id": "20261231-20-ig1",
      "destino": "instagram_reels",
      "conta": "@GiroSoltoOficial",
      "titulo": "<título>",
      "hashtags": ["#exemplo"],
      "gancho_2s": "<ação inicial>",
      "prompt_astra_6_3_ultra": "<prompt técnico>",
      "roteiro": [],
      "legenda": "",
      "fontes": ["https://example.org"],
      "metricas_24h": {"retencao": null, "taxa_curtidas": null, "seguidores_ganhos": null},
      "infantil": false,
      "estado": "bloqueado",
      "motivo": "Amostra incompleta"
    }
  ]
}
```

Cada lote exige ig1 a ig5 para instagram_reels e tt1 a tt5 para tiktok, ambos @GiroSoltoOficial. A partir de 31/12/2026 inclua também yt1 a yt5 nos dois horários para youtube_shorts, conta Turma Zumbidu, infantil true. Cada lote tem 15 itens. Prefixe cada ID com AAAAMMDD-HH-. Valide fontes e métricas editorialmente. Nunca use placeholders na produção. Sem fontes disponíveis, registre a falha em Markdown separado.

## Operação e recuperação

- Execute `python3 fila.py lote.json` para validar. Para mudar o estado use `python3 fila.py lote.json ID pronto`, depois enviando antes do disparo. Grave cada alteração no GitHub usando o SHA lido. Em conflito releia o lote e reconcilie. Se não puder persistir, não envie.
- Em caso de resposta incerta mantenha enviando até conferir o histórico. Só retorne a pronto após confirmar que o envio falhou. Para agendado ou publicado preencha confirmacao com referência pública verificável antes da transição.
- Em 429 com rejeição confirmada use `python3 fila.py lote.json ID pronto ISO_RETRY` substituindo ISO_RETRY pelo instante de reset com fuso. Grave proximo_id no lote e suspenda todos os envios até retomar_em. Verifique também os lotes anteriores antes de enviar. Respeite a cota geral. Sem horário conhecido consulte o serviço novamente antes de retomar.
- A recuperação depende de uma execução ativa ou do próximo disparo. A validação estrutural não confirma autenticidade de métricas, disponibilidade do motor, qualidade de mídia ou postagem.
