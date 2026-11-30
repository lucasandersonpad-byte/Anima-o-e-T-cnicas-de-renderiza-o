# Tarefa 1 – Cena base e multisampling

## O que é a técnica

Aliasing é o efeito serrilhado observado nas bordas de objetos renderizados. Ele aparece porque a GPU decide a cobertura de um triângulo em um número limitado de posições de amostra dentro de cada pixel.

No multisampling (MSAA), a geometria é amostrada em várias posições por pixel. Os resultados das subamostras são resolvidos em um único pixel da textura apresentada na tela. Isso suaviza principalmente bordas, cantos e silhuetas. Diferentemente de um filtro de textura comum, o MSAA não substitui um blur; ele não desfaz problemas de resolução interna das texturas.

## Como funciona passo a passo

1. O framebuffer auxiliar de cor é criado com 4 amostras por pixel.
2. Um depth buffer com a mesma quantidade de amostras é criado.
3. Os pipelines são construídos com `multisample.count = 1` ou `4`.
4. A cena é rasterizada no framebuffer MSAA.
5. O conteúdo é resolvido em `resolve_target`, que é a textura da janela.
6. Ao alternar com `M`, o programa troca o pipeline e o renderer seleciona 1 ou 4 amostras.

## O que foi implementado

- [`cena_base.py`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/scene_graph/cena_base.py): monta chão, mesa, pernas, pilha de objetos, câmera e luzes.
- [`multisampling.py`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/scene_graph/multisampling.py): cria texturas MSAA/depth e resolve o framebuffer.
- [`main_tarefa01.py`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/scene_graph/main_tarefa01.py): inicializa a aplicação, mede FPS e processa teclas.
- [`lit.wgsl`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/shaders/cena_base/lit.wgsl): iluminação Phong por fragmento e duas luzes pontuais.

A mesa usa um nó pai para todas as suas partes. As pernas são posicionadas nos quatro cantos; o tampo ocupa y = 2,65 a 3,0. A malha de cubo fornecida vai de y = 0 a 1 (não é centrada na origem), enquanto a esfera é centrada na origem. Os objetos são posicionados considerando esses limites:

- cubo grande: base y = 3,0 e topo y = 4,0, apoiado no tampo;
- cubo pequeno: base y = 4,0 e topo y = 4,6, apoiado sobre o cubo grande;
- esfera: centro em y = 4,95 e raio 0,35, base y = 4,6, apoiada sobre o cubo pequeno.

## Alterações no grafo de cena

Nenhuma alteração foi feita na pasta `src/scene_graph`.

O programa reutiliza `Node`, `Transform`, `Scene`, `Camera3D`, `Shader`, `Pipeline`, `Cube`, `Sphere`, `PhongMaterial` e `Arcball`. `MultisampleRenderer` foi criado fora da pasta fornecida.

## Como testar

Execute a partir da pasta `src/scene_graph`:

```bash
python main_tarefa01.py
```

Controles:

- `M`: liga/desliga MSAA 4x.
- `L`: liga/desliga a luz principal.
- `N`: liga/desliga a luz secundária.
- Setas esquerda/direita: movem a luz principal no eixo X.
- Setas cima/baixo: movem a luz principal no eixo Z.
- `PageUp`/`PageDown`: movem a luz principal no eixo Y.
- Arraste o mouse: gira a câmera com o arcball.
- `Q`: fecha a aplicação.

Observe as bordas das pernas e da esfera com MSAA ligado e desligado. Também compare como o modelo fica iluminado ao desligar uma das duas luzes.

## Observações para o relatório

- Compare capturas com MSAA em 1x e 4x.
- Compare FPS em 1x e 4x com a mesma resolução.
- Capture cenas com câmera próxima, pois o serrilhamento fica mais evidente.
- Reporte resolução da janela, adaptador GPU e presença de um depth buffer.
- Nas técnicas seguintes, os framebuffer auxiliares podem continuar sem MSAA; o MSAA desta tarefa se aplica ao framebuffer principal.

## Dados para o relatório

- Janela configurada: 800×600 pixels.
- MSAA disponível pela implementação: 1× e 4×.
- Multisampling da janela: ativo por padrão.
- Depth buffer: criado com amostragem igual à da passada principal.
- FPS e tempo de frame são exibidos no título da janela a cada segundo.
- Medição visual prevista: 1× e 4× com recorte das bordas da mesa e da esfera.
- Neste ambiente de execução não havia servidor gráfico disponível, portanto FPS e captures não foram medidos automaticamente.
