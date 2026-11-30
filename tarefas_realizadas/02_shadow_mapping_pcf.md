# Tarefa 2 – Shadow Mapping com PCF

## O que é a técnica

Shadow mapping permite decidir se um ponto está iluminado ou escondido da luz. A analogia é uma fotografia tirada da posição da luz: o mapa guarda a menor distância vista pela luz em cada região da cena.

Depois, ao iluminar um pixel da câmera, a posição dele é projetada no mesmo sistema da câmera da luz. Se a profundidade real do pixel estiver além da profundidade armazenada no shadow map, algum objeto mais próximo está bloqueando a luz.

PCF significa Percentage Closer Filtering. Em vez de comparar uma única amostra, o shader compara uma pequena vizinhança e calcula a média das amostras visíveis. Isso reduz o serrilhamento da borda da sombra.

## Como funciona passo a passo

1. Uma textura de profundidade de 2048×2048 é criada sem amostragem múltipla.
2. Uma câmera ortográfica é criada na posição da luz principal e olha para o centro da cena.
3. Na passada de profundidade, o grafo inteiro é renderizado com `shadow_depth.wgsl`.
4. Cada pixel da cena é iluminado na passada da câmera por `lit_shadow.wgsl`.
5. A posição mundial do fragmento é projetada no espaço da luz.
6. As coordenadas NDC são convertidas para coordenadas de textura entre 0 e 1.
7. O fragmento é comparado com o valor armazenado no shadow map.
8. Os resultados das vizinhanças 1×1, 3×3 ou 5×5 são somados e divididos pelo número de amostras.

Fragmentos fora do frustum da luz continuam iluminados, portanto não recebem sombra indevida.

## O que foi implementado

- [`shadow_mapping_pcf.py`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/scene_graph/shadow_mapping_pcf.py): cria o shadow map, a câmera ortográfica da luz, as duas passadas e o seletor de PCF.
- [`shadow_depth.wgsl`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/shaders/sombras/shadow_depth.wgsl): shader mínimo que escreve profundidade na passada da luz.
- [`lit_shadow.wgsl`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/shaders/sombras/lit_shadow.wgsl): integração Phong com textura de profundidade e comparação PCF.
- [`main_tarefa01.py`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/scene_graph/main_tarefa01.py): executa a passada de luz antes da passada principal e controla as teclas.

A luz principal é tratada por uma câmera ortográfica, em vez de projetar uma cubemap de seis lados para uma luz pontual. Essa escolha foi documentada aqui porque a cena é pequena e direcional no comportamento esperado. Ela permite um único shadow map eficiente.

O bias inicial é `0.0015`. Além dele, o pipeline usa `depth_bias` e `depth_bias_slope_scale` negativos para reduzir shadow acne. O bias evita que pequenas diferenças numéricas façam superfícies serem consideradas atrás de si mesmas.

## Alterações no grafo de cena

Nenhuma alteração foi feita nos arquivos originais de `src/scene_graph`.

O módulo usa `_build_scene(pipeline)` de `CenaBase` para criar o mesmo grafo com pipelines diferentes: um pipeline de profundidade na luz e um pipeline principal com textura PCF na câmera.

As posições da pilha em `cena_base.py` consideram os limites reais das malhas: o cubo local vai de y = 0 a 1 e a esfera é centrada na origem:

- tampo superior em y = 3,0;
- cubo grande entre y = 3,0 e 4,0;
- cubo pequeno entre y = 4,0 e 4,6;
- esfera com centro y = 4,95 e raio 0,35, tocando o topo do cubo pequeno.

## Como testar

Execute a partir da pasta `src/scene_graph`:

```bash
python main_tarefa01.py
```

Controles relacionados às sombras:

- `S`: liga ou desliga shadow mapping.
- `1`: PCF 1×1.
- `2`: PCF 3×3.
- `3`: PCF 5×5.
- Setas e `PageUp`/`PageDown`: movem a luz principal e atualizam a sombra.
- `M`: mantém o comparador entre MSAA ligado e desligado.
- `L` e `N`: ligam/desligam luzes para comparação.

Observe sombra no chão, nas pernas da mesa, no tampo e na esfera sobre o cubo. Compare `1×1`, `3×3` e `5×5`. O 5×5 deve suavizar mais a borda, mas consumir mais amostras de profundidade por fragmento.

## Observações para o relatório

- Medir FPS sem sombra e com cada kernel PCF.
- Registrar a resolução do framebuffer principal e do shadow map.
- Comparar bordas da sombra com 1×1, 3×3 e 5×5.
- Aumentar ou reduzir o bias e procurar shadow acne ou peter-panning.
- A passada auxiliar é 2048×2048 sem MSAA; o MSAA da tarefa `01` pertence ao framebuffer principal.
- Capturas sugeridas: sombra desligada, 1×1, 3×3 e 5×5 com a câmera próxima ao chão.

## Dados para o relatório

- Resolução do shadow map: 2048×2048.
- Passada auxiliar sem MSAA.
- Bias inicial: 0,0015.
- Bias de profundidade do pipeline: `depth_bias=-2` e `depth_bias_slope_scale=-2`.
- Kernels disponíveis: 1×1, 3×3 e 5×5.
- Medição visual prevista: chão, pernas da mesa, tampo e esfera.
- FPS e tempo de frame são exibidos no título da janela.
- Neste ambiente não foi possível abrir o GLFW sem servidor gráfico, de modo que não há FPS medido automaticamente.
