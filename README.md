<p align="center">
  <img src="assets/logo.svg" alt="Documentary Collage Motion Studio Logo" width="120" />
</p>

<h1 align="center">Documentary Collage Motion Studio (v2.1 — PT-BR)</h1>

<p align="center">
  <strong>Skill e estúdio open-source para ensinar qualquer IA a produzir vídeos documentais em colagem mista com acabamento de cinema tátil</strong><br/>
  9:16 Vertical · 16:9 YouTube · 1:1 Quadrado · HyperFrames · GSAP Speed-Graph · Rotoscopia 35mm · Áudio -14 LUFS · Looks Analógicos A/B/C · QA Visual em 3 Gates
</p>

---

## O que esta habilidade ensina para uma IA

A maioria dos vídeos gerados por IA cai na armadilha dos **slides disfarçados de vídeo**: caixas de interface com `border-left`, badges arredondados, blocos longos de texto e fades preguiçosos (`opacity: 0 → 1`).

O **Documentary Collage Motion Studio v2.1** codifica toda a gramática visual de estúdios documentais editoriais (*Vox*, *EarnEdits*, *Hedy Lamarr*, *History of Money*, *The Zipper*) em um pacote estruturado com **regras permanentes, 11 manuais técnicos, 9 scripts prontos e auditoria visual obrigatória em 3 etapas**, pronto para ser absorvido por qualquer IA:

- **Lei Anti-Slop (`rules/AGENTS.md`)** — Proíbe cards de PowerPoint, paredes de texto e pausas paradas; exige **10 a 14 cenas (*beats*) táteis** a cada ~30s com manchetes curtas de **1–3 palavras**.
- **7 Entradas Físicas em GSAP (`references/09-v2-physical-craft-and-seams.md`)** — *Rise Snap*, *Heavy Drop + Rebound + Shake de 3 frames no `#cam`*, *Arremesso 3D em Perspectiva*, *Revelação Clip-Path*, *Mão Seguindo Traçado (Hand-Follow-Path)*, *Troca de Fundo em Stop-Motion* e *Carimbo Instantâneo (Stamp Pop)*.
- **Lei de Costura Speed-Blur (*Speed-Blur Seam Law*) e 4 Transições Heróis**:
  - **Rasgo de Papel Pixel-Exato (*Torn-Paper Rip*)** — Captura o último frame exato do Beat N e o rasga ao meio com fibras brancas dentadas revelando o Beat N+1.
  - **Voo pelo Portal Vazado em Escala 1:1 (*Hollow Portal Fly-Through*)** — Lupa ou moldura vazada expandindo com contra-escala exata da cena interna.
  - **Limpeza de Lente por Silhueta em Dois Lados (*Two-Sided Silhouette Wipe*)** — Silhueta com *motion blur* varrendo o corte de um lado a outro.
  - **Varredura de Rotação Z da Câmera** — Saída em `-38°` acelerando com blur + chegada em `+38°` desacelerando.
- **Acervo Real + Rotoscopia 35mm + Recortes BiRefNet** — Download e recorte *all-intra* do `archive.org`, rotoscopia sequencial sólida (`--solid-fill`) para *Texto Atrás do Sujeito*, recortes sem halo com `birefnet-general`, Polaroids envelhecidas, folhas de jornal em PT-BR/EN e suporte opcional a props PBR no Blender.
- **Áudio em Padrão Broadcast (`-14 LUFS`) com Sincronia por Palavra** — Audição de vozes PT-BR/EN, marcação automática do milissegundo de cada palavra falada (`vo_words.json`), Foley procedural sincronizado, integração opcional com ElevenLabs/Higgsfield e mixagem com *sidechain ducking* automático.
- **3 Acabamentos Analógicos + Transição Híbrida de Era (`style_grade.py`)**:
  - **Look A (`10fps` CRT Editorial)** — `--phase 1`, scanlines sutis (~5.3px) e granulação autêntica.
  - **Look B (`12fps` Pergaminho Scrapbook)** — Sépia-âmbar quente, vinheta pronunciada, zero scanlines.
  - **Look C (`10fps` Jornal / Microfilme)** — Contraste limpo de papel impresso, ideal para jornalismo, economia e investigações modernas.
  - **Híbrido (`--split-at` + `--split-look`)** — Troca de era no meio do vídeo (ex.: passado analógico Look B virando presente digital Look A).
- **Auditoria Visual Obrigatória em 3 Gates (`agents/collage-qa-reviewer.md`)** — Gate 1 (recortes sobre xadrez), Gate 2 (24 quadros pré-render + lint `0 errors, 0 warnings`) e Gate 3 (24 quadros do MP4 final + tiras sequenciais de 4 quadros por corte + telemetria forense de FPS/fase).

---

## Evolução v2.1 em Relação à Base v2.0

| Área | Base v2.0 (`99phx`) | Evolução v2.1 neste repositório |
|---|---|---|
| **Áudio e Sincronia** | Apenas Foley procedural | Novo `audio_studio.py`: audição de vozes PT-BR/EN, timestamps por palavra (`WordBoundary`), *sidechain ducking* e masterização `-14 LUFS` estéreo 48kHz |
| **Proporções** | Apenas 9:16 vertical | Suporte completo a **9:16**, **16:9 (YouTube)** e **1:1 (Feed)** com zonas seguras sociais documentadas |
| **Acabamento Visual** | Look A (10fps CRT) e Look B (12fps) | Novo **Look C (10fps Jornal/Microfilme)** + corte híbrido entre eras (`--split-at` + `--split-look`) |
| **Compatibilidade OS & PT-BR** | Fontes fixas de macOS e jornal só em EN | Detecção nativa de fontes Linux/macOS com acentuação PT-BR completa e jornais/livros-razão em português (`--lang pt`) |
| **Automação de QA** | Apenas Gate 1 automatizado | Novo `qa_sheets.py` gerando pranchas do **Gate 2 (24 frames)**, **Gate 3 (24 frames)** e **tiras de costura (4 frames/corte)** |
| **Rotoscopia Sólida** | Descrita na doc | Flag `--solid-fill` e `--keep-main-contour` implementadas diretamente no `roto_studio.py` |
| **HyperFrames v0.10+** | Padrão antigo `tl.set` | Regras atualizadas (`gsap.set` fora da timeline, `id` obrigatório em `<audio>`/`<video>`, `hyperframes check`) |

---

## Fluxo de Produção (Pipeline Completo)

```mermaid
flowchart LR
  A["1. Roteiro + Beat Sheet"] --> B["2. Voz + Word Timestamps + Mix -14 LUFS"]
  B --> C["3. Acervo + Recortes + Gate 1"]
  C --> D["4. HyperFrames 30fps + Lint + Gate 2"]
  D --> E["5. Render + Look A/B/C + Gate 3 Seams"]
```

---

## Como Ensinar Esta Habilidade para Qualquer IA

Este repositório foi estruturado para funcionar **imediatamente** em praticamente qualquer agente, editor de código ou chat de IA:

### 1. OpenBot / Agent Skills (`skills/documentary-collage-motion/`)
- **Via CLI de Skills (compatível com o padrão Agent Skills):**
  ```bash
  npx skills add salokinxv/documentary-collage-motion
  ```
- **Ou clonando diretamente na pasta de skills do agente:**
  ```bash
  git clone https://github.com/salokinxv/documentary-collage-motion.git /tmp/dcm
  cp -r /tmp/dcm/skills/documentary-collage-motion .agents/skills/documentary-collage-motion
  ```
- **No OpenBot**, peça ao seu agente: *"Leia o repositório `https://github.com/salokinxv/documentary-collage-motion` e salve `skills/documentary-collage-motion` como uma skill local."*

### 2. Antigravity (Plugin Completo)
- **Instalação global (recomendada):**
  ```bash
  git clone https://github.com/salokinxv/documentary-collage-motion.git \
    ~/.gemini/config/plugins/documentary-collage-motion
  ```
- **Instalação por projeto/equipe:**
  ```bash
  git clone https://github.com/salokinxv/documentary-collage-motion.git \
    .agents/plugins/documentary-collage-motion
  ```
O Antigravity descobre automaticamente o `plugin.json`, as regras (`rules/AGENTS.md`), o auditor (`agents/collage-qa-reviewer.md`) e a skill (`skills/documentary-collage-motion/SKILL.md`).

### 3. Claude Code, Cursor, Codex CLI, OpenCode e Windsurf
Clone o repositório dentro do seu projeto (ou abra-o como pasta de trabalho). Os arquivos na raiz **`AGENTS.md`** e **`CLAUDE.md`** são lidos automaticamente e instruem a IA a seguir o playbook completo em `skills/documentary-collage-motion/SKILL.md` e carregar os manuais de `references/` sob demanda.

```bash
git clone https://github.com/salokinxv/documentary-collage-motion.git
```

### 4. ChatGPT, Claude Web, Gemini Web ou Qualquer IA Sem Terminal
Cole o prompt abaixo na primeira mensagem (ou nas *Instruções do Projeto / Custom GPT / Gem*):

```text
Você agora atua como Diretor e Editor do Documentary Collage Motion Studio (v2.1).
Estude e siga integralmente as regras, o pipeline em 4 fases, os 3 Gates visuais e os manuais técnicos disponíveis no repositório público:
https://github.com/salokinxv/documentary-collage-motion

Comece lendo:
1. AGENTS.md (visão geral e regras permanentes Anti-Slop)
2. skills/documentary-collage-motion/SKILL.md (playbook completo ponta a ponta)
3. Os arquivos específicos em skills/documentary-collage-motion/references/ conforme a etapa do projeto (01 a 10 e qa-reviewer-prompt.md).

Nunca produza slides genéricos. Planeje sempre uma Tabela Beat Sheet antes de gerar código, use apenas entradas físicas em GSAP, respeite a Speed-Blur Seam Law e valide todos os 3 Gates visuais.
```

> **Dica para IAs sem acesso à internet:** baixe o ZIP deste repositório no botão **Code → Download ZIP** do GitHub e suba os arquivos `AGENTS.md`, `skills/documentary-collage-motion/SKILL.md` e a pasta `references/` diretamente na base de conhecimento do seu projeto/assistente.

---

## Pré-Requisitos para Renderização Local (Linux e macOS)

- **Node.js 18+** (executa o `npx -y hyperframes`)
- **FFmpeg + FFprobe** (`apt install ffmpeg` / binário estático em `~/.local/bin` no Linux; `brew install ffmpeg` no macOS)
- **Python 3.11 ou 3.12** — configure automaticamente com:
  ```bash
  bash skills/documentary-collage-motion/scripts/setup_env.sh .
  ```
- **Blender 5.0+** *(opcional)* — para renderizar props 3D PBR transparentes (lupas de latão, balanças, pesos, carimbos de madeira). Sem o Blender, o fluxo usa fotografia de estúdio em fundo `#808080` + recorte BiRefNet.
- **ElevenLabs / Higgsfield** *(opcionais)* — para narração de estúdio e SFX gravados; o fluxo 100% local gratuito já funciona completo com `edge-tts` + `synth_foley.py`.

---

## Estrutura Completa do Repositório

```text
documentary-collage-motion/
├── README.md                                       # Documentação principal e guia de onboarding para qualquer IA
├── AGENTS.md                                       # Instruções universais na raiz (Codex, Cursor, OpenCode, OpenBot)
├── CLAUDE.md                                       # Ponto de entrada automático para Claude Code
├── plugin.json                                     # Manifesto de plugin v2.1.0 (Antigravity)
├── LICENSE                                         # Licença MIT
├── assets/
│   ├── logo.svg                                    # Logotipo editorial vetorial
│   └── icon.png                                    # Ícone PNG da skill
├── rules/
│   └── AGENTS.md                                   # Regras permanentes Anti-Slop, Entradas Físicas e 3 Gates
├── agents/
│   └── collage-qa-reviewer.md                      # Subagente auditor visual dos 3 Gates
└── skills/
    └── documentary-collage-motion/
        ├── SKILL.md                                # Playbook Mestre v2.1 (100% PT-BR)
        ├── assets/
        │   └── icon.png                            # Ícone da skill
        ├── references/
        │   ├── 01-motion-and-easing.md             # Curvas Speed-Graph & 9 tipos de movimento
        │   ├── 02-colors-and-looks.md              # Paletas e specs forenses Look A (10fps) & Look B (12fps)
        │   ├── 03-transitions-catalog.md           # Catálogo de 18+ transições & Speed-Blur Seam Law
        │   ├── 04-cutout-and-rotoscoping.md        # BiRefNet, u2net_human_seg, bordas rasgadas & Selective Color Pop
        │   ├── 05-typography-and-modules.md        # Tipografia editorial, 14 módulos visuais & mapa Foley
        │   ├── 06-assets-and-prompts.md            # Prompts em fundo #808080 & buscas no archive.org
        │   ├── 07-production-playbook-and-gotchas.md # Loop em 6 fases & 12 armadilhas do HyperFrames/GSAP
        │   ├── 08-creative-remix-engine.md         # Motor criativo de remix em 6 eixos para qualquer tema
        │   ├── 09-v2-physical-craft-and-seams.md   # Receitas prontas das 7 entradas físicas & 4 transições heróis
        │   ├── 10-v21-upgrades-and-multiformat.md  # Áudio -14 LUFS, 9:16/16:9/1:1, PT-BR, Look C & HyperFrames v0.10+
        │   └── qa-reviewer-prompt.md               # Checklist e formato de parecer da auditoria dos 3 Gates
        └── scripts/
            ├── setup_env.sh                        # Bootstrap multiplataforma (Linux/macOS) do ambiente Python 3.12
            ├── audio_studio.py                     # Audição de vozes, WordBoundary JSON e mixagem -14 LUFS
            ├── synth_foley.py                      # Sintetizador procedural de Foley documental
            ├── archive_fetcher.py                  # Busca, download e recorte all-intra (-g 1) no archive.org
            ├── roto_studio.py                      # Recorte BiRefNet e rotoscopia 35mm com --solid-fill em CPU
            ├── tactile_studio.py                   # Polaroids, folhas de jornal PT/EN e prancha do Gate 1
            ├── qa_sheets.py                        # Pranchas automáticas do Gate 2, Gate 3 e costuras de corte
            ├── style_grade.py                      # Acabamento Look A / Look B / Look C e transição híbrida
            └── audit_motion.py                     # Telemetria forense de FPS efetivo, fase mod3 e scanlines FFT
```

---

## Prompts Prontos para Testar

- *"Crie um vídeo documental em colagem mista 9:16 de 30 segundos sobre a história do GPS no Look B virando Look A, com narração em português, efeitos sonoros sincronizados, entradas físicas e auditoria completa nos 3 Gates visuais."*
- *"Produza um mini-documentário 16:9 para YouTube de 60 segundos sobre como o algoritmo do Pix funciona, usando o Look C (Jornal/Microfilme 10fps), Polaroids, Hand-Follow-Path e mixagem broadcast -14 LUFS."*
- *"Audite este projeto HyperFrames aplicando a Lei Anti-Slop, a Speed-Blur Seam Law, os 7 dispositivos de entrada física e gere as pranchas dos Gates 1, 2 e 3."*

---

## Créditos e Licença

- Base v2.0 originalmente criada por **Paul Dantas** ([99phx/documentary-collage-motion](https://github.com/99phx/documentary-collage-motion)) sob licença MIT.
- Evolução **v2.1 PT-BR** (áudio broadcast `-14 LUFS`, sincronia por palavra, multi-formato `9:16`/`16:9`/`1:1`, Look C, transição híbrida entre eras, suporte nativo Linux + PT-BR, automação dos Gates 2/3 e documentação universal para qualquer IA) mantida por **Nícolas Bortoluzzi**.
- Distribuído sob a **Licença MIT** — veja [LICENSE](LICENSE).
