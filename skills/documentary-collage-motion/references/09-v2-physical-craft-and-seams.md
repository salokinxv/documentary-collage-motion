# 09 — Artesanato Físico v2, Metáforas de Ação e Transições Sem Costura (Receitas Prontas)

Todos os padrões abaixo foram construídos, renderizados em 30fps (`data-motion-blur="on"`), finalizados em 10fps CRT (`--phase 1`) e validados no **Gate 3 (`VERDICT: PASS`)**.

---

## 1. As 7 Entradas Físicas (Zero Fade Preguiçoso `opacity: 0 → 1`)

### A. Rise Snap (Subida com Peso de Fora da Tela)
```js
tl.fromTo("#hero", { y: 480, rotation: 10, scale: 1.12 }, { y: 0, rotation: -2, scale: 1.0, duration: 0.30, ease: "power4.out" }, 0.04);
```

### B. Queda Pesada + Rebote + Shake de 3 Frames no `#cam`
```js
// Queda de fora do topo acelerando sob gravidade
tl.fromTo("#prop", { y: -760, rotation: -12, scale: 1.18 }, { y: 0, rotation: -1.5, scale: 1.0, duration: 0.28, ease: "power3.in" }, 0.08);
// Rebote no momento do impacto (t = 0.36s)
tl.to("#prop", { y: -22, rotation: 1.2, duration: 0.08, ease: "power2.out" }, 0.36);
tl.to("#prop", { y: 0, rotation: -1.2, duration: 0.12, ease: "bounce.out" }, 0.44);
// Tremor físico de câmera por 3 frames (no frame EXATO do contato)
tl.to("#cam", { y: 13, x: -5, duration: 0.035, ease: "none" }, 0.36);
tl.to("#cam", { y: -8, x: 6, duration: 0.035, ease: "none" }, 0.395);
tl.to("#cam", { y: 4, x: -2, duration: 0.035, ease: "none" }, 0.43);
tl.to("#cam", { y: 0, x: 0, duration: 0.05, ease: "power2.out" }, 0.465);
```

### C. Arremesso em Perspectiva 3D (`perspective: 1050px` no contêiner `#cam`)
```js
// Pré-esconda o elemento fora da timeline com gsap.set("#card", { opacity: 0 });
tl.fromTo("#card",
  { opacity: 1, x: -340, y: -160, rotationY: 56, rotationX: 24, rotationZ: -18, scale: 1.44 },
  { opacity: 1, x: 0, y: 0, rotationY: 0, rotationX: 0, rotationZ: -4.2, scale: 1.0, duration: 0.36, ease: "power4.out" },
  0.22
);
```

### D. Revelação Horizontal por Pincel / Máscara Vertical (`clip-path`)
```css
#title { clip-path: inset(0 100% 0 0); } /* ou inset(100% 0 0 0) para Mask Rise vertical */
```
```js
tl.to("#title", { clipPath: "inset(0 0% 0 0)", duration: 0.34, ease: "expo.out" }, 0.16);
```

### E. Mão Seguindo Traçado (`Hand-Follow-Path` Determinístico no HyperFrames)
1. Meça a coordenada normalizada da ponta da caneta `(ntip_x, ntip_y)` dentro do PNG já recortado da mão com caneta.
2. Coloque tanto o `<svg>` quanto a `<img id="pen-hand">` dentro do MESMO contêiner posicionado (`#clause-line`) com `(left, top)` idênticos, aplicando `margin-left: -(width * ntip_x); margin-top: -(height * ntip_y);` para que `(x: 0, y: 0)` alinhe a ponta da caneta exatamente no ponto `(0, 0)` do SVG.
3. Controle `strokeDashoffset` e a posição `(x, y)` da mão a partir de um único objeto proxy determinístico do GSAP:
```js
const pathLen = loopPath.getTotalLength();
loopPath.style.strokeDasharray = String(pathLen);
loopPath.style.strokeDashoffset = String(pathLen);
const startPt = loopPath.getPointAtLength(0);

tl.fromTo(handEl, { x: 640, y: 520, rotation: 18 }, { x: startPt.x, y: startPt.y, rotation: -5, duration: 0.28, ease: "power4.out" }, 0.36);
const drawProxy = { p: 0 };
tl.to(drawProxy, {
  p: 1, duration: 1.06, ease: "power2.inOut",
  onUpdate: () => {
    const p = drawProxy.p;
    loopPath.style.strokeDashoffset = String(pathLen * (1 - p));
    const pt = loopPath.getPointAtLength(p * pathLen);
    gsap.set(handEl, { x: pt.x, y: pt.y, rotation: -5 + Math.sin(p * Math.PI * 2) * 5.5 });
  }
}, 0.64);
tl.to(handEl, { x: 680, y: 540, rotation: 16, duration: 0.26, ease: "power3.in" }, 1.72);
```

### F. Troca de Fundo em Stop-Motion (`steps(1)` Atrás do Primeiro Plano Fluido)
Gere 4 folhas alternadas de jornal ou livro-razão (`scripts/tactile_studio.py broadsheet-swaps --lang pt`) e corte seco a cada `0.36s–0.44s`:
```js
for (const [t, prev, next] of [[0.44, "#bg1", "#bg2"], [0.88, "#bg2", "#bg3"], [1.32, "#bg3", "#bg4"]]) {
  tl.set(prev, { opacity: 0 }, t);
  tl.set(next, { opacity: 1 }, t);
}
```

### G. Montagem Match-Cut Acelerada de 6–8 Frames com Objeto-Âncora Travado
Trave o recorte principal (`#note-hero` / `#coin`) exatamente no centro enquanto alterna 6 a 8 fotos de fundo distintas em cadência acelerada (`0.38s → 0.32s → 0.28s → 0.24s → 0.22s`), pareando cada corte com um tranco de escala `scale: 1.16 → 1.0` no fundo, giro de mira técnica e clique de obturador (`shutter` Foley).

---

## 2. As 4 Transições Físicas Heróis (Validadas 100% Sem Costura no Gate 3)

### 1. Lei Speed-Blur Seam e Varredura de Rotação Z da Câmera
- **Zoom Dive**: Saída `scale → 2.35, filter: blur(14px), power3.in (0.22s)` → Entrada `scale: 0.78 → 1.0` (ou `1.36 → 1.0`), `filter: blur(14px) → 0, power4.out (0.24s)`.
- **Whip-Pan**: Saída `x: 0 → -780, blur(14px), power3.in` → Entrada `x: +780 → 0, blur(14px→0), power4.out`.
- **Varredura de Rotação Z**: Saída `rotation: 0 → -38, scale: 1.56, blur(14px), power3.in` (com imagem de fundo sobredimensionada `inset: -160px` para que os cantos girados NUNCA mostrem preto vazio) → Entrada `rotation: +38 → 0, scale: 1.50 → 1.0, blur(14px→0), power4.out`.

### 2. Limpeza de Lente por Silhueta em Dois Lados (*Two-Sided Silhouette Lens Wipe*)
- **Beat N (últimos `0.58s`)**: Silhueta 100% opaca sem cortes nas bordas com *motion blur* (`1440×1560`) varre `x: +1020 → 0, power1.in`, cobrindo 100% da tela exatamente no instante do corte.
- **Beat N+1 (primeiros `0.34s`)**: A mesma silhueta começa em `x: 0` e varre `x: 0 → -1080, power1.out`, saindo limpa pela esquerda para revelar a nova cena.

### 3. Voo Através de Portal Vazado em Escala 1:1 (*Hollow Portal Fly-Through*)
- Dentro de `#loupe-rig` (`scale: 1.0 → 5.8x, power3.in`), aninhe `#lens-portal` (`border-radius: 50%; overflow: hidden;`) contendo `#portal-world` com o fundo e o objeto principal exatos do Beat N+1.
- Faça contra-escala em `#portal-world` de `0.72 → 0.25` durante o zoom `5.8x` (`5.8 × 0.25 = 1.45x` de escala final efetiva), e inicie o `#cam` do Beat N+1 em `scale: 1.42 → 1.0, power4.out` para eliminar qualquer salto ou recuo visual (*snap-back*).

### 4. Rasgo de Papel Pixel-Exato (*Pixel-Exact Torn-Paper Rip Wipe*)
**REGRA CRÍTICA ANTI-POP**: Nunca aplique uma textura genérica vazia nas metades rasgadas — isso faz os elementos do Beat N sumirem 1 frame antes do papel rasgar.
1. Mantenha o Beat N 100% íntegro até o último frame (sem linha de rasgo aparecendo antes da hora).
2. Capture o último frame exato do Beat N com `npx -y hyperframes snapshot <dir> --at <tempo_do_corte> --no-end` e salve em `assets/sN_final_snap.jpg`.
3. No Beat N+1, posicione `#tear-left` e `#tear-right` (`z-index: 12`, ambos usando CSS `background: url('assets/sN_final_snap.jpg') center/cover no-repeat;` + `clip-path: polygon(...)` dentados complementares) com bordas de fibra branca `#edge-l` / `#edge-r` iniciando com `opacity: 0`:
```js
tl.set("#edge-l", { opacity: 1 }, 0.02);
tl.set("#edge-r", { opacity: 1 }, 0.02);
tl.to("#tear-left", { x: -560, rotation: -12, duration: 0.44, ease: "power2.inOut" }, 0.02);
tl.to("#tear-right", { x: 560, rotation: 12, duration: 0.44, ease: "power2.inOut" }, 0.02);
```
4. Inicie a entrada do primeiro objeto principal do Beat N+1 em `t = 0.08s` para que ele já apareça logo atrás das metades se abrindo (zero buraco escuro vazio).

---

## 3. Rotoscopia Rápida em CPU e Props 3D PBR no Blender

- **NUNCA rode dois processos `rembg` ao mesmo tempo** (especialmente no macOS, onde o CoreML trava em *deadlock*). Passe sempre `providers=["CPUExecutionProvider"]` em `new_session(model_name, providers=["CPUExecutionProvider"])`.
- **Rotoscopia de Vídeo 35mm**: Use `u2net_human_seg` (`~0.35s/frame`, ~8s para 22 frames), aplique limiar de alfa (`a > 65`), fechamento morfológico (`CLOSE`) e preenchimento do maior contorno (`cv2.drawContours(..., FILLED)`) — já automatizado em `scripts/roto_studio.py roto-video --solid-fill` — para obter uma máscara 100% opaca sem vazamento de fundo.
- **Props PBR no Blender 5.2+**: Configure sempre `film_transparent=True`, `view_transform='AgX'`, `look='AgX - Medium High Contrast'`, iluminação de estúdio em 3 pontos (*warm key / cool rim*) e **vincule todas as submalhas a um único objeto `Empty` antes de aplicar inclinações**, mantendo peças compostas (como carimbos de nogueira ou braços de balança) 100% coaxiais.
