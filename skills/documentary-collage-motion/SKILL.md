---
name: documentary-collage-motion
description: >-
  Motor de vídeos documentais em colagem mista (9:16, 16:9 e 1:1) com
  HyperFrames, entradas físicas GSAP, cortes sem costura (Speed-Blur Seam Law),
  rotoscopia 35mm do archive.org, recortes BiRefNet, áudio broadcast (-14 LUFS)
  sincronizado por palavra, Look A (10fps CRT), Look B (12fps Pergaminho), Look
  C (10fps Jornal) e auditoria visual em 3 Gates. Use para criar ou editar
  vídeos documentais em colagem sobre qualquer tema.
example-prompt: >-
  Crie um vídeo documental em colagem mista 9:16 de 30 segundos sobre a história
  do GPS no Look B virando Look A, com narração em português, efeitos sonoros
  sincronizados, entradas físicas e auditoria completa nos 3 Gates visuais.
---

# Documentary Collage Motion Studio (v2.1)

Produza **vídeos documentais táteis em colagem mista (*mixed-media*)** com acabamento de estúdio sobre **qualquer temática** e em **qualquer proporção** (`9:16` `720×1280` / `1080×1920`, `16:9` `1280×720` / `1920×1080` ou `1:1` `1080×1080`). A composição é animada de forma fluida em `30fps` com `data-motion-blur="on"` no **HyperFrames** e finalizada com *Posterize Time* e colorização forense em **Look A (`10fps` Editorial Archival CRT)**, **Look B (`12fps` Pergaminho Vintage Scrapbook)**, **Look C (`10fps` Jornal/Microfilme)** ou em **Transição Híbrida de Era** (`--split-at` + `--split-look`).

> **Filosofia Central**: *Cinema físico e tátil, NUNCA slides de PowerPoint.* Cada corte obedece ao momento cinético, cada objeto entra com peso e inércia, e cada ideia é mostrada por uma **metáfora de ação física** em vez de caixinhas de interface com texto.

---

## Preparação do Ambiente (Linux e macOS)

Antes de rodar os scripts, garanta `~/.local/bin` no `PATH` (para `ffmpeg`, `ffprobe`, `node`, `npx`, `uv`) e inicialize o ambiente Python 3.12 com `scripts/setup_env.sh`:

```bash
export PATH="$HOME/.local/bin:$PATH"
bash scripts/setup_env.sh <pasta_do_projeto>
npx -y hyperframes --version
```

- Se já existir um ambiente `.venv` pré-instalado no workspace com `rembg`, `onnxruntime`, `opencv-python-headless`, `pillow`, `numpy`, `scipy`, `scikit-image`, `requests` e `edge-tts`, reutilize `.venv/bin/python` diretamente.
- **Blender 5.0+** é opcional (para props metálicos/madeira 3D em PBR). Quando não estiver instalado, gere props fotorrealistas de estúdio sobre fundo cinza `#808080` e recorte com `scripts/roto_studio.py cutout`.

---

## 0. Regras Obrigatórias (Lei Anti-Slop)

1. **ZERO Visual de Slide**: Proibido usar caixas com `border-left`, badges/pílulas arredondadas, blocos de texto com várias frases, rodapés `FONTE:`, fundos CSS lisos chapados ou pausas estáticas de 5–7s.
2. **Cadência Editorial Energética**: Mire em **10 a 14 cenas (*beats*) visuais distintos a cada ~28–35s** (`1.5s–2.6s` por beat, acelerando para **`0.20s–0.28s` / 6–8 frames** em montagens *Match-Cut*). Limite o texto principal a **1–3 palavras fortes** ou um número-âncora de impacto (`font-variant-numeric: lining-nums tabular-nums`).
3. **Apenas Entradas Físicas**: Proibido usar `opacity: 0 → 1` como entrada padrão. Use os 7 dispositivos físicos de `references/09-v2-physical-craft-and-seams.md`:
   - `Rise Snap` (`y: +480 → 0, power4.out`)
   - `Heavy Drop + Rebound + Shake de 3 frames no #cam` (`y: -760 → 0, power3.in`)
   - `Arremesso em Perspectiva 3D` (`perspective: 1050px, rotateY: ±65°, rotateX: ±24°, power4.out`)
   - `Revelação por Pincel / Máscara Clip-Path` (`clip-path: inset(0 100% 0 0) → inset(0 0% 0 0), expo.out`)
   - `Mão Seguindo Traçado (Hand-Follow-Path)` (ponta da caneta calibrada em `path.getPointAtLength(p * L)`)
   - `Troca de Fundo em Stop-Motion` (`steps(1)` cortando seco entre 4 folhas distintas de jornal/livro-razão)
   - `Impressão Instantânea / Carimbo (Stamp Pop)` (`steps(1)` + `scale: 1.7 → 1.0, back.out(1.8)`)
4. **Lei de Costura Speed-Blur (*Speed-Blur Seam Law*)**: Todo corte (exceto *flash cards* secos na batida) combina saída acelerando (`power3.in` + `filter: blur(0→14px)` em `0.20–0.25s`) com entrada desacelerando na mesma direção (`power4.out` + `filter: blur(14px→0)` em `0.24–0.26s`).
5. **Metáforas de Ação em Vez de Objetos com Etiqueta**: Mostre causa e efeito físicos (peso caindo no prato da balança e tombando o braço, carimbo batendo e deixando tinta úmida, mão circulando cláusula com caneta vermelha, Polaroids jogadas num quadro de evidências ligadas por linha vermelha).
6. **Zonas Seguras Sociais e Contraste Adaptativo**: Em `9:16`, mantenha textos e elementos-chave acima dos `18%` inferiores e à esquerda dos `14%` da borda direita inferior (ícones de Reels/TikTok/Shorts). Nunca coloque texto branco direto sobre áreas muito brilhantes sem um *scrim* radial escuro discreto. Ajuste tamanhos para palavras mais longas em português.

---

## 1. Pipeline Completo de Produção (Ponta a Ponta)

### Fase 1 — Roteiro, Beat Sheet e Áudio Broadcast (`-14 LUFS`)
1. Escreva um roteiro documental direto (25–45s para verticais ou capítulos modulares para 16:9) e monte uma **Tabela Beat Sheet** (`Beat | Tempo | Duração | Narração | Cenário | Movimento | Transição | SFX`), garantindo que **dois beats vizinhos nunca repitam o mesmo fundo nem o mesmo movimento de câmera**.
2. Gere a narração (prefira **ElevenLabs** para vozes de estúdio quando disponível, ou use a opção local gratuita `scripts/audio_studio.py audition` + `tts` via `edge-tts`, que já exporta o timestamp exato de **cada palavra** em `audio/vo_words.json`).
3. Obtenha efeitos sonoros reais (*Foley/SFX*) via biblioteca de som, `archive.org` ou gere proceduralmente com `scripts/synth_foley.py --no-underscore --stereo`. Para trilha musical, extraia as batidas com `npx -y hyperframes beats`.
4. Faça a mixagem final (voz + trilha com *sidechain ducking* automático + Foley) em padrão broadcast **`-14 LUFS` estéreo 48kHz** com `scripts/audio_studio.py mix`. Crave os cortes e *flash cards* nos timestamps de `vo_words.json`.

### Fase 2 — Acervo Real, Rotoscopia e Recortes (**Gate 1 Obrigatório**)
Nunca use clip-art vetorial genérico nem imagens falsas de baixa qualidade. Combine 3 camadas de materiais (`references/06-assets-and-prompts.md` e `references/10-v21-upgrades-and-multiformat.md`):
- **Camada 1 (Acervo Histórico Real)**: Use `scripts/archive_fetcher.py` (`search`, `probe`, `download`, `clip --aspect 9:16|16:9|1:1` em *all-intra* `-g 1`). Para rotoscopia 35mm de texto atrás do sujeito (*Text-Behind-Subject*), execute `scripts/roto_studio.py roto-video --model u2net_human_seg --solid-fill --aspect 9:16` sempre de forma sequencial (`CPUExecutionProvider`, nunca dois processos `rembg` em paralelo).
- **Camada 2 (Fotografia e Props Sob Medida)**: Gere personagens, mãos e objetos sobre fundo **cinza neutro sólido `#808080` sem sombra projetada**, e recorte com `scripts/roto_studio.py cutout --mode clean|torn-paper|selective-color --keep-main-contour --erode 1 --crop`. Faça pré-colorização para casar com a temperatura do Look escolhido.
- **Camada 3 (Superfícies Táteis e Props de Estúdio)**: Use `scripts/tactile_studio.py` para Polaroids envelhecidas (`polaroid`), 4 folhas alternadas de jornal/livro-razão (`broadsheet-swaps --lang pt|en --aspect 9:16|16:9|1:1`) e props PBR transparentes no Blender quando disponível.
- **GATE 1 OBRIGATÓRIO**: Monte `audit/gate1_sheet.png` com `scripts/tactile_studio.py gate1-sheet` e faça a auditoria visual seguindo `references/qa-reviewer-prompt.md` (via subagente revisor ou leitura direta da imagem). Só avance para o código após `VERDICT: PASS`.

### Fase 3 — Composição no HyperFrames (**Gate 2 Obrigatório**)
1. Configure `data-motion-blur="on"`, `data-fps="30"` e `data-width` / `data-height` desejados no `index.html` raiz.
2. Crie beats modulares em `compositions/s01.html .. sNN.html` respeitando as 12 armadilhas técnicas de `references/07-production-playbook-and-gotchas.md` e as regras do HyperFrames v0.10+:
   - Arredonde os timestamps de corte sempre **para baixo** (ex.: `0.6666`, não `0.6667`) para que o *Posterize 10fps* nunca pule um passo de 100ms.
   - Esconda elementos temporizados com **`gsap.set(el, { opacity: 0 })` imediato (fora da timeline `tl`)** ou `opacity: 0` no CSS — nunca use `tl.set(el, { opacity: 0 }, 0)` (gera aviso `gsap_timeline_set_initial_hide` no HyperFrames v0.10+) — e declare `opacity: 1` tanto no `from` quanto no `to` do `fromTo` para evitar falhas em *cold-seek*.
   - Dê um `id` único para toda tag `<audio>` e `<video>` com `data-start` (sem `id`, o áudio fica mudo por `media_missing_id`); nunca duplique o mesmo `<img src="...">` na mesma composição (use CSS `background: url(...)` para repetições); inclua `data-hf-media-start-basis="local"` em `<video>` dentro de subcomposições deslocadas.
   - Para a transição **Papel Rasgado Pixel-Exato (*Torn-Paper Rip*)** (`Beat N → Beat N+1`), capture o último frame exato do Beat N com `npx -y hyperframes snapshot ... --at <tempo_do_corte> --no-end` e mapeie essa imagem nas duas metades rasgadas `#tear-left` / `#tear-right` do Beat N+1.
3. Rode `npx -y hyperframes check <pasta_do_projeto>` (e `lint`) exigindo **`0 errors, 0 warnings`**.
4. Gere a prancha de 24 quadros `audit/gate2_sheet.png` com `scripts/qa_sheets.py gate2-sheet`, audite contra `references/qa-reviewer-prompt.md` e corrija todos os problemas `[CRITICAL]`/`[MINOR]` até obter `VERDICT: PASS`.

### Fase 4 — Render 30fps, Acabamento Forense e Auditoria de Emendas (**Gate 3 Obrigatório**)
1. Renderize o master fluido em 30fps com *motion blur*:
   ```bash
   npx -y hyperframes render <pasta_do_projeto> --output <pasta_do_projeto>/out_smooth30.mp4 --quality high --workers 4
   ```
2. Aplique o acabamento forense **Look A** (`10fps` CRT `--phase 1`), **Look B** (`12fps` Pergaminho), **Look C** (`10fps` Jornal/Microfilme) ou **Transição Híbrida** (`--look B --split-look A --split-at <seg>`):
   ```bash
   .venv/bin/python scripts/style_grade.py <pasta_do_projeto>/out_smooth30.mp4 <pasta_do_projeto>/out_master.mp4 --look A --phase 1
   ```
3. Execute a telemetria forense (`scripts/audit_motion.py <pasta_do_projeto>/out_master.mp4 -o <pasta_do_projeto>/audit/`) conferindo `effective_fps`, fase `mod3_updates` e frequência de scanlines.
4. Gere **ambas** as pranchas diretamente do MP4 final (`out_master.mp4`) com `scripts/qa_sheets.py gate3-sheet` (24 quadros) e `scripts/qa_sheets.py gate3-seams` (4 quadros sequenciais em cada corte).
5. **GATE 3 OBRIGATÓRIO**: Inspecione as duas pranchas seguindo `references/qa-reviewer-prompt.md`. Só entregue o vídeo final após `VERDICT: PASS`.

---

## 2. Índice da Biblioteca de Referências

Leia apenas o manual necessário para a fase em andamento:
- `references/01-motion-and-easing.md` — Curvas *Speed-Graph* decodificadas, física de câmera e 9 tipos de movimento.
- `references/02-colors-and-looks.md` — Paletas e parâmetros forenses do Look A (`10fps` CRT) e Look B (`12fps` Pergaminho).
- `references/03-transitions-catalog.md` — Catálogo completo de 18+ transições documentais e Lei *Speed-Blur Seam*.
- `references/04-cutout-and-rotoscoping.md` — Recortes BiRefNet, `u2net_human_seg`, bordas rasgadas, divisão 2.5D e *Selective Color Pop*.
- `references/05-typography-and-modules.md` — Pares tipográficos editoriais, 14 módulos visuais e mapa de sincronia Foley.
- `references/06-assets-and-prompts.md` — Prompts testados em fundo `#808080` e buscas curadas no `archive.org`.
- `references/07-production-playbook-and-gotchas.md` — Loop de produção em 6 fases e 12 armadilhas validadas de HyperFrames/GSAP.
- `references/08-creative-remix-engine.md` — Motor criativo de remix em 6 eixos e matriz de metáforas visuais para qualquer tema.
- `references/09-v2-physical-craft-and-seams.md` — Receitas prontas de código GSAP/CSS para as 7 entradas físicas e 4 transições heróis sem costura.
- `references/10-v21-upgrades-and-multiformat.md` — Áudio broadcast (`-14 LUFS`, sincronia por palavra, ElevenLabs/Higgsfield), zonas seguras `9:16`/`16:9`/`1:1`, tipografia PT-BR, Look C e variações de gancho viral.
- `references/qa-reviewer-prompt.md` — Checklist rigoroso e formato de parecer da auditoria visual dos 3 Gates.

---

## 3. Índice dos Scripts de Produção

- `scripts/setup_env.sh` — Cria o ambiente Python 3.12 (Linux/macOS) e valida `ffmpeg`, `node` e navegador do HyperFrames.
- `scripts/audio_studio.py` — Audição de vozes PT-BR/EN, síntese com timestamp por palavra (`vo_words.json`) e mixagem broadcast `-14 LUFS` com *sidechain ducking*.
- `scripts/synth_foley.py` — Sintetizador procedural de Foley documental sincronizado (papel rasgando, carimbo, caneta, obturador, clique metálico, whoosh).
- `scripts/archive_fetcher.py` — Busca, inspeção, download e recorte *all-intra* (`-g 1`) no `archive.org` para `9:16`, `16:9` e `1:1`.
- `scripts/roto_studio.py` — Recorte BiRefNet (`clean`, `torn-paper`, `selective-color`) e rotoscopia 35mm em vídeo com `--solid-fill` sequencial em CPU.
- `scripts/tactile_studio.py` — Gerador de Polaroids envelhecidas, 4 folhas alternadas de jornal/livro-razão (`--lang pt|en`) e prancha de verificação do Gate 1.
- `scripts/qa_sheets.py` — Monta automaticamente a prancha de 24 quadros pré-render (Gate 2), a prancha do MP4 final (Gate 3) e as tiras de 4 quadros em cada corte (`gate3-seams`).
- `scripts/style_grade.py` — Motor de acabamento analógico Look A (`10fps` CRT), Look B (`12fps` Pergaminho), Look C (`10fps` Jornal) e corte híbrido (`--split-at` + `--split-look`).
- `scripts/audit_motion.py` — Auditoria forense de `effective_fps`, fase `mod3` e frequência de scanlines por FFT.
