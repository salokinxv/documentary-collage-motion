# Documentary Collage Motion Studio (v2.1) — Guia Universal para Agentes de IA

Este repositório ensina qualquer agente ou assistente de IA a planejar, montar, renderizar, colorizar e auditar **vídeos documentais em colagem mista (*mixed-media*)** em `9:16`, `16:9` ou `1:1`, com acabamento analógico de estúdio (**Look A 10fps CRT**, **Look B 12fps Pergaminho**, **Look C 10fps Jornal** ou **Híbrido entre eras**).

## Ordem de Leitura Obrigatória para a IA

1. **Manual Mestre da Habilidade**: leia primeiro [`skills/documentary-collage-motion/SKILL.md`](skills/documentary-collage-motion/SKILL.md) para dominar o pipeline completo em 4 fases, a preparação do ambiente e todos os comandos dos 9 scripts.
2. **Regras Permanentes (Não Negociáveis)**: siga integralmente [`rules/AGENTS.md`](rules/AGENTS.md) em todo projeto de vídeo — especialmente a **Lei Anti-Slop**, as **7 Entradas Físicas**, a **Speed-Blur Seam Law** e os **3 Gates Visuais**.
3. **Biblioteca de Referências Sob Demanda** (leia apenas o arquivo da etapa atual em `skills/documentary-collage-motion/references/`):
   - Planejamento criativo e remix de tema: `08-creative-remix-engine.md` e `10-v21-upgrades-and-multiformat.md`
   - Movimento, easing e física de câmera: `01-motion-and-easing.md` e `09-v2-physical-craft-and-seams.md`
   - Paletas e acabamentos Look A / B / C: `02-colors-and-looks.md` e `10-v21-upgrades-and-multiformat.md`
   - Transições e emendas sem costura: `03-transitions-catalog.md` e `09-v2-physical-craft-and-seams.md`
   - Recortes BiRefNet e rotoscopia 35mm: `04-cutout-and-rotoscoping.md` e `06-assets-and-prompts.md`
   - Tipografia, módulos editoriais e Foley: `05-typography-and-modules.md` e `10-v21-upgrades-and-multiformat.md`
   - Armadilhas técnicas de HyperFrames/GSAP: `07-production-playbook-and-gotchas.md` e `10-v21-upgrades-and-multiformat.md`
4. **Auditoria Visual Obrigatória (Gates 1, 2 e 3)**: use o papel e o checklist rigoroso de [`agents/collage-qa-reviewer.md`](agents/collage-qa-reviewer.md) (espelhado em `skills/documentary-collage-motion/references/qa-reviewer-prompt.md`). Nunca entregue um vídeo final sem obter `VERDICT: PASS` nos 3 Gates.

## Resumo Rápido das Regras de Ouro

- **Zero Slide Slop**: jamais crie caixas com `border-left`, badges/pílulas de interface, paredes de texto, rodapés `FONTE:` ou fundos chapados lisos.
- **Ritmo Editorial**: mire em **10–14 beats distintos a cada ~30s**, com **1–3 palavras** por manchete e zero repetição de fundo ou câmera entre beats vizinhos.
- **Entradas Físicas e Cortes com Momentum**: proíba `opacity: 0 → 1` como entrada padrão; anime suave em `30fps` com `data-motion-blur="on"` e aplique *Posterize Time* (`style_grade.py`) somente na finalização.
- **Áudio Broadcast (`-14 LUFS`)**: sincronize cortes e *flash cards* nos timestamps de palavra (`vo_words.json`) e mixe voz + trilha (*sidechain ducking*) + Foley via `audio_studio.py mix`.
- **Segurança no `rembg`**: nunca execute dois processos `rembg` simultâneos; rode sempre de forma sequencial em `CPUExecutionProvider`.
