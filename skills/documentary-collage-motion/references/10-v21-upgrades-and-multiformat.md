# 10 — v2.1 Studio Upgrades: Broadcast Audio, Multi-Format (9:16 / 16:9), Modern Themes & PT-BR Craft

> Melhorias práticas integradas a partir da análise forense do fluxo v2.0 + vídeo de referência (`XAy4qR8msG0`) + recursos nativos do ambiente local Linux e MCPs disponíveis.

---

## 1. Pipeline de Áudio Broadcast (`-14 LUFS`, Vozes Reais & Sincronia por Palavra)

O maior salto de qualidade entre um protótipo "com cara de IA" e um vídeo publicável está na **voz, nos efeitos sonoros reais e na mixagem**:

### 1.1 Hierarquia de Fontes de Voz e SFX
1. **Narração (VO)**:
   - **Opção Estúdio (recomendada quando disponível)**: MCP `elevenlabs` (`creative_generate_speech` / `creative_list_voices`) para dicção documental hiper-realista em PT-BR ou EN.
   - **Opção Local Gratuita + Audition Rápida (`scripts/audio_studio.py`)**:
     ```bash
     # Gerar 6 amostras PT-BR para o usuário escolher o timbre:
     .venv/bin/python scripts/audio_studio.py audition --lang pt --text "Frase de abertura do roteiro..." --out-dir audio/audition/

     # Gerar narração final + JSON com timestamp exato de CADA PALAVRA (WordBoundary):
     .venv/bin/python scripts/audio_studio.py tts audio/vo.mp3 \
       --text-file script.txt --voice pt-BR-AntonioNeural --rate "+4%" --pitch "-2Hz" \
       --words audio/vo_words.json
     ```
2. **Efeitos Sonoros (Foley) e Trilha**:
   - **SFX reais primeiro**: usar MCP `higgsfield` (`search_sound_effects` / `download_sound_effect` / `generate_audio`) ou biblioteca de domínio público (`archive.org` / Freesound) para impactos heróis (papel rasgando real, carimbo, câmera, moeda, ambiente).
   - **Foley procedural sincronizado (`scripts/synth_foley.py --no-underscore --stereo`)**: ideal para cliques de máquina de escrever, whooshes curtos, pops, sonar, crinkle e preenchimento exato em milissegundos onde não houver SFX gravado.
   - **Detecção de Batida na Trilha (`hyperframes beats` / `hyperframes audio`)**:
     ```bash
     npx -y hyperframes beats audio/music.mp3
     npx -y hyperframes audio audio/vo.mp3
     ```
     Use os timestamps de `vo_words.json` e `beats/*.json` para cravar flash cards, carimbos e cortes no **frame exato** da sílaba e da batida!
3. **Mixagem Broadcast `-14 LUFS` com Sidechain Ducking Automático (`scripts/audio_studio.py mix`)**:
   ```bash
   .venv/bin/python scripts/audio_studio.py mix audio/master_audio.m4a \
     --vo audio/vo.mp3 --music audio/music.mp3 --foley audio/foley.wav \
     --music-db -14 --foley-db -6 --target-lufs -14
   ```
   Aplica corte de graves na voz (`75Hz`), presença vocal (`+2.5dB @ 3.2kHz`), *sidechain compression* na trilha sempre que a voz fala, limiter limpo e normalização broadcast `-14 LUFS / -1.5 dBTP` em 48kHz estéreo.

---

## 2. Matriz Multi-Formato (9:16 Vertical, 16:9 Horizontal YouTube e 1:1 Quadrado)

O mesmo estilo editorial funciona perfeitamente em **Shorts/Reels/TikTok (9:16)** e em **YouTube/Apresentações (16:9)**:

| Formato | Resolução Master | `data-width` × `data-height` | Escala Tipográfica vs 720×1280 | Regras de Enquadramento & Safe Zones |
|---|---|---|---|---|
| **9:16 Vertical (Padrão)** | `720×1280` (ou `1080×1920` = `1.5×`) | `720` × `1280` | `1.0×` | **Safe Zone Social**: manter textos e props críticos acima de `y = 1040px` (evita legendas/descrição do Reels/TikTok nos 18% inferiores) e à esquerda de `x = 615px` na metade inferior (evita ícones de curtir/comentar). Margem superior `>= 70px`. |
| **16:9 Horizontal (YouTube)** | `1280×720` (ou `1920×1080` = `1.5×`) | `1280` × `720` | Títulos `1.15×`, corpos `1.05×` | Usar composições **assimétricas em terços** (herói recortado à esquerda ou direita + anotações/diagramas/Polaroids no espaço oposto; nunca centralizar tudo em coluna estreita!). Em `broadsheet-swaps` e `archive_fetcher.py clip`, passar `--aspect 16:9`. |
| **1:1 Quadrado (Feed)** | `1080×1080` | `1080` × `1080` | `1.15×` | Margem segura `>= 64px` em todos os 4 lados; `--aspect 1:1` nos scripts. |

---

## 3. Adaptação Para Qualquer Temática (Incluindo Temas Modernos & PT-BR)

### 3.1 Estratégia Híbrida de Assets em 3 Camadas
Quando o tema for contemporâneo (IA, startups, esportes atuais, economia 2025+, cultura pop) onde `archive.org` não tem fotos recentes:
1. **Camada 1 — Documental Real**: `archive.org` (filmes Prelinger 35mm, patentes, livros antigos) + Wikimedia Commons (fotos licenciadas/CC0, mapas, selos, arquitetura).
2. **Camada 2 — Assets Sob Medida em `#808080`**: gerar personagens, mãos, objetos e cenários via `image-generator` / `openbot.generate_image` / `higgsfield.generate_image` **sempre com fundo cinza neutro sólido `#808080` sem sombra**, recortar com `roto_studio.py cutout --keep-main-contour --erode 1` e aplicar pré-grade coerente ao Look escolhido (ex.: `sepia(0.25) contrast(1.08)` no Look B; halftone + leve dessaturação no Look A).
3. **Camada 3 — Props Físicos & Procedurais**:
   - Se Blender estiver disponível: renders PBR metálicos/madeira em `film_transparent=True`.
   - Sem Blender: gerar props fotorrealistas de estúdio (lupa de latão, carimbo de nogueira, balança, pesos, moedas) em fundo `#808080` com iluminação de estúdio 3 pontos e recortar com BiRefNet + sombras direcionais no compositor, combinando com molduras/papéis/Polaroids procedurais de `tactile_studio.py`.

### 3.2 Regras de Ouro Para Textos em Português (PT-BR)
- **Comprimento de palavras**: palavras em português são ~18–25% maiores que em inglês. Em faixas 3D (`CC Cylinder`), carimbos e `Text-Behind-Subject`, reduza para **1–3 palavras curtas** (ex.: `DO ESPAÇO`, `SEGREDO MILITAR`, `MUDOU TUDO`) e teste quebras de linha no Gate 2!
- **Contraste Adaptativo (Lição do Vídeo Sputnik)**: nunca coloque texto claro (`#f4f2ec`) diretamente sobre áreas brilhantes (chama de foguete, céu estourado, reflexo branco). Adicione sempre um *scrim* radial escuro sutil (`radial-gradient(rgba(10,10,12,0.52), transparent 70%)`) atrás do texto OU troque para tinta escura (`#1a1a1a`) com sombra clara suave.
- **Acentuação perfeita**: todos os scripts v2.1 usam fontes TrueType/OpenType completas com suporte total a `á, â, ã, é, ê, í, ó, ô, õ, ú, ç` — use `--lang pt` em `tactile_studio.py broadsheet-swaps`.

---

## 4. Novo Look C & Transição de Era (`--split-at` + `--split-look`)

- **Look C (`--look C`)**: *Editorial Broadsheet / Microfilm* (`10fps`, zero scanlines CRT, zero RGB split, contraste de jornal impresso com tom quente discreto e vinheta leve `0.78`) — perfeito para jornalismo investigativo, finanças atuais, true crime e ensaios visuais limpos.
- **Transição de Era Híbrida** (como no vídeo do Sputnik, que começa analógico vintage em 1957 e corta para CRT digital no presente):
  ```bash
  .venv/bin/python scripts/style_grade.py out_smooth30.mp4 out_master.mp4 \
    --look B --split-look A --split-at 14.5 --phase 1 --paper assets/parchment.jpg
  ```

---

## 5. Planejamento Obrigatório (Beat Sheet) & Variações de Hook

Antes de gerar código HTML/GSAP, monte e apresente (ou valide internamente em pedidos autônomos) a **Tabela de Planejamento de Edição**:

| Beat | Tempo | Duração | Narração | Cenário / Mundo Tátil | Entrada & Movimento | Transição de Saída | SFX / Foley |
|---|---|---|---|---|---|---|---|
| 01 | `0.0–1.4s` | `1.4s` | *"Em 1957..."* | Fundo escuro + satélite 3D | Rise Snap + zoom-in | Speed-Blur Zoom Dive | `sonar_ping` + `whoosh` |

**Estratégia de Variação Viral (opcional quando o usuário pedir versões de teste)**: a partir da mesma biblioteca de assets, renderize 2–3 variações trocando apenas os primeiros `3s` (Beat 01–02: Hook de curiosidade vs. Hook de choque numérico vs. Hook de conflito visual) mantendo o restante da timeline intacto!

---

## 6. Regras Novas do HyperFrames v0.10+ (Atualização da Armadilha #3)

Validadas em render real neste ambiente Linux com `hyperframes v0.10.28`:
1. **`gsap_timeline_set_initial_hide`**: nunca use `tl.set("#elem", { opacity: 0 }, 0)` dentro da timeline pausada (no frame 0 o elemento vaza visível!). Use **`gsap.set("#elem", { opacity: 0 })`** imediato (fora de `tl`) ou `opacity: 0` no CSS, e sempre declare `opacity: 1` tanto no bloco `from` quanto no `to` do `fromTo`.
2. **`media_missing_id`**: toda tag `<audio>` ou `<video>` com `data-start` **precisa** ter `id="..."` único; sem `id`, o HyperFrames ignora o elemento e o áudio sai mudo no render.
3. **`hyperframes check`**: prefira `npx -y hyperframes check <dir>` (além de `lint`) para validar lint, execução headless e layout numa única etapa.

