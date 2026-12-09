# Documentary Collage Motion Studio (v2.1) — Regras Permanentes

Sempre que o usuário pedir para criar, remixar, editar ou auditar um vídeo documental em colagem mista (estética *Vox / EarnEdits / Hedy Lamarr / History of Money / Zipper*), aplique estes padrões não negociáveis:

## 1. Lei Anti-Slide-Slop (Tolerância Zero)
- **NUNCA** construa apresentações de PowerPoint / cards SaaS disfarçados de vídeo: ZERO caixas com `border-left`, ZERO badges/pílulas de categoria, ZERO paredes de texto com várias frases, ZERO rodapés `FONTE:`, ZERO pausas paradas de 5–7s.
- **Ritmo e Disciplina de Texto**: Mire em **10 a 14 cenas (*beats*) visuais distintos a cada ~28–35s** (`1.5s–2.6s` por beat, acelerando para `0.20s–0.28s` / 6–8 frames em montagens *Match-Cut*). Restrinja o texto principal a **1–3 palavras fortes** ou um único número-âncora (`lining-nums tabular-nums`).
- **Materialidade Tátil**: Todo quadro precisa repousar sobre material físico real (papel jornal, livro-razão contábil, linho tecido, mesa de nogueira escura, feltro verde, papel preto de estúdio, fotografia real ou filme 35mm de arquivo) — NUNCA cores CSS sólidas chapadas nem fundos borrados genéricos.
- **Zonas Seguras Sociais e Contraste PT-BR**: Em `9:16`, mantenha textos e props críticos acima dos `18%` inferiores e fora dos `14%` direitos inferiores. Nunca coloque texto branco sobre áreas estouradas sem *scrim* escuro discreto.

## 2. Entradas Físicas no Lugar de Fades Preguiçosos
- **PROIBIDO como entrada padrão**: `tl.fromTo(el, { y: 20, opacity: 0 }, { y: 0, opacity: 1 })`.
- Todo elemento precisa entrar no palco usando um dispositivo cinético deliberado:
  1. **Rise Snap**: fora da tela `y: +480 → 0, scale: 1.12 → 1.0`, `power4.out`.
  2. **Heavy Drop + Rebound + Shake de 3 Frames no `#cam`**: `y: -760 → 0`, `power3.in`, disparando tremor de câmera de `±8–14px` por 3 frames no impacto.
  3. **Arremesso em Perspectiva 3D**: `perspective: 1050px`, `rotationY: ±65° → 0°`, `rotationX: ±24° → 0°`, `scale: 1.4 → 1.0`, `power4.out`.
  4. **Revelação por Pincel / Máscara `clip-path`**: `clip-path: inset(0 100% 0 0) → inset(0 0% 0 0)` ou `inset(100% 0 0 0) → inset(0% 0 0 0)`, `expo.out`.
  5. **Mão Seguindo Traçado (`Hand-Follow-Path`)**: fotografia de mão + ponta de caneta calibrada acoplada a `path.getPointAtLength(p * L)` desenhando tinta ao vivo.
  6. **Troca de Fundo em Stop-Motion**: `steps(1)` alternando 4 folhas distintas de jornal/livro-razão (`0.36s–0.44s`) atrás de objetos fluidos no primeiro plano.
  7. **Impressão Instantânea / Carimbo (`Stamp Pop`)**: visibilidade em `steps(1)` + `scale: 1.7 → 1.0`, `back.out(1.8)`.

## 3. Lei de Costura Speed-Blur e Transições Heróis Sem Costura
- **TODO corte que não seja flash card seco** deve obedecer ao pareamento cinético através da emenda:
  - Beat de saída termina acelerando (`power3.in` + `filter: blur(0→14px)` em `0.20–0.25s`).
  - Beat de entrada chega desacelerando no mesmo vetor (`power4.out` + `filter: blur(14px→0)` em `0.24–0.26s`).
- Ative sempre `data-motion-blur="on"` na composição raiz do HyperFrames e respeite as regras do HyperFrames v0.10+ (`gsap.set()` fora da timeline `tl` para pré-ocultar, `id` único em todo `<audio>`/`<video>`).
- Use transições físicas heróis com 100% de continuidade de pixels:
  - **Wipe de Silhueta em Dois Lados** (saída varre `x: +1020 → 0`; entrada varre `x: 0 → -1080`).
  - **Voo pelo Portal Vazado em Escala 1:1** (ex.: lupa de latão vazada indo de `1.0 → 5.8x` enquanto o mundo interno contra-escala `0.72 → 0.25` para chegar em `1.45x` casado com o beat seguinte).
  - **Rasgo de Papel Pixel-Exato** (capturar o último frame exato do Beat N via `hyperframes snapshot`, mapear nas metades dentadas `#tear-left` e `#tear-right` do Beat N+1, ocultar as fibras brancas em `t=0` e rasgar em `t=0.02s`).
  - **Varredura de Rotação Z da Câmera** (`rotation: 0 → -38deg` na saída → `+38deg → 0` na entrada, com fundo `inset: -160px`).

## 4. Metáforas de Ação, Áudio Broadcast e Acervo Real
- Conduza cada beat com **causa e efeito físicos** em vez de objetos estáticos etiquetados.
- Sincronize cortes e impactos com o timestamp por palavra da narração (`vo_words.json`) e mixe áudio final em **`-14 LUFS` estéreo 48kHz** com *sidechain ducking* (`scripts/audio_studio.py mix`).
- Use **Blender 5.0+** (`film_transparent=True`, AgX, luz de estúdio em 3 pontos) para props metálicos/madeira 3D quando instalado; caso contrário, gere fotografia de estúdio sobre `#808080` sem sombra e recorte com BiRefNet — NUNCA clip-art achatado.
- Para recortes e rotoscopia ONNX (`rembg`), **NUNCA rode dois processos `rembg` simultaneamente**. Execute sempre de forma sequencial com `providers=["CPUExecutionProvider"]`, usando `u2net_human_seg` + `--solid-fill` para vídeo 35mm e `birefnet-general` para recortes heróis.

## 5. Loop Obrigatório de Auditoria Visual em 3 Gates
Nunca entregue um vídeo renderizado sem passar nos 3 Gates visuais (com `collage-qa-reviewer` ou auditoria direta imagem a imagem):
- **Gate 1 (Recortes e Props)**: prancha sobre fundo xadrez validando zero caixas opacas, zero halos brancos/cinzentos, alinhamento limpo de props e imagens autênticas.
- **Gate 2 (Pré-Render de 24 Quadros)**: `npx -y hyperframes check` / `lint` (`0 errors, 0 warnings`) + prancha de 24 quadros (`qa_sheets.py gate2-sheet`) validando zero slide slop, zonas seguras e legibilidade física.
- **Gate 3 (MP4 Final Colorizado + Costuras de Corte)**: prancha de 24 quadros (`gate3-sheet`) + tiras sequenciais de 4 quadros por transição (`gate3-seams`) extraídas **diretamente do `out_master.mp4`**, somadas à auditoria forense do `audit_motion.py` (`effective_fps ~ 10.0` no Look A/C ou `~12.0` no Look B).
