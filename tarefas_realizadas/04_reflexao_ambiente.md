# Tarefa 4 – Reflexão de ambiente

## O que é a técnica

Uma cubemap representa o ambiente ao redor da cena em seis direções: +X, -X, +Y, -Y, +Z e -Z. É como armazenar o que uma câmera teria visto em cada direção a partir de um ponto distante.

Na esfera, o shader calcula o vetor do fragmento até a câmera, reflete esse vetor em relação à normal e usa o vetor refletido para consultar a cubemap. Isso simula o aspecto metálico ou brilhante do ambiente.

## Como funciona passo a passo

1. O módulo gera proceduralmente seis texturas quadradas de um céu estilizado.
2. As seis faces são enviadas para uma textura cubemap WebGPU.
3. Um sampler linear permite amostrar a direção refletida.
4. Cada fragmento da esfera calcula `V = normalize(camera_position - world_position)`.
5. A normal é obtida em espaço de mundo pela matriz normal.
6. A direção refletida é `R = reflect(-V, N)`.
7. A cubemap é consultada com `textureSample(environment_map, environment_sampler, R)`.
8. A cor iluminada é misturada com a cor do ambiente pelo fator configurável.

## O que foi implementado

- [`reflexao_ambiente.py`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/scene_graph/reflexao_ambiente.py): gera a cubemap procedural, cria pipeline/sampler e aplica o shader apenas à esfera.
- [`env_reflection.wgsl`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/shaders/reflexao_ambiente/env_reflection.wgsl): iluminação Phong, PCF opcional e environment mapping.
- [`main_tarefa01.py`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/scene_graph/main_tarefa01.py): integra o controle `E` e fator do ambiente ao loop.

O shader reutiliza a textura de profundidade da Tarefa 2 no mesmo grupo de texturas. Assim, a esfera pode receber sombras da luz principal enquanto adiciona a reflexão de ambiente.

## Alterações no grafo de cena

Nenhuma alteração foi feita nos arquivos originais fornecidos em `src/scene_graph`. O módulo procura o nó cuja Shape é a esfera e troca o pipeline e as appearances desse nó na fase de desenho.

A cubemap foi gerada proceduralmente em Python, então não há dependência de arquivos de imagens externas.

## Como testar

Execute:

```bash
cd src/scene_graph
python main_tarefa01.py
```

Controles relacionados:

- `E`: liga/desliga a reflexão de ambiente.
- `-` / `+`: diminui/aumenta o fator.
- Arraste o mouse para mover a câmera; observe a direção refletida mudar na esfera.
- `S`: compara a esfera com sombras ligadas ou desligadas.
- `M`: compara com ou sem MSAA.
- `R`: liga/desliga a reflexão planar do chão.

## Observações para o relatório

- Capture a esfera com fator 0, 0,55 e 0,90.
- Observe como a reflexão muda ao girar a câmera com o arcball.
- Compare a mesma cena com shadow mapping ligado e desligado.
- Esta cubemap é estática: ela não contém mesa, chão ou pilha em tempo real.
- Não há auto-reflexão nem múltiplos bounces. A técnica aproxima o ambiente e é diferente da reflexão planar da Tarefa 3.

## Dados para o relatório

- Cubemap procedimental: seis faces de 128×128.
- Fator inicial: 0,55.
- Fator configurável: de 0,00 a 0,90.
- Sampler linear, sem dados externos de imagem.
- Capturas previstas: esfera com fator 0,00; 0,55; e 0,90.
- Neste ambiente não foi possível confirmar visualmente a saída por ausência de servidor gráfico.
