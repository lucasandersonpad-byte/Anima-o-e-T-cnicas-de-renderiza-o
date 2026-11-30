# Tarefa 1 – Cena base + Multisampling (6.0 pontos)

## Cena a construir (descrição exata)

Usar **apenas primitivas simples** (cubos/paralelepípedos e esfera), reaproveitando o grafo de cena fornecido (nós, transformações, materiais, luzes). Hierarquia sugerida no grafo:

```
Raiz
├── Chão (plano grande, cor neutra, ex.: cinza claro/xadrez simples)
└── Mesa (nó pai – posicionar a mesa inteira movendo só este nó)
    ├── Tampo (paralelepípedo achatado, **marrom**)
    ├── Perna 1 (paralelepípedo fino e alto, marrom)
    ├── Perna 2
    ├── Perna 3
    ├── Perna 4  (pernas nos 4 cantos, sob o tampo, tocando o chão)
    └── Pilha de objetos (sobre o centro do tampo)
        ├── Cubo grande (apoiado no tampo)
        ├── Cubo pequeno (apoiado em cima do cubo grande, centralizado)
        └── Esfera (apoiada em cima do cubo pequeno, centralizada)
```

Requisitos de geometria:
- Os objetos devem estar **encostados corretamente** (sem flutuar nem atravessar): calcular as alturas com base nas escalas (ex.: y do cubo pequeno = topo do cubo grande + metade do lado do cubo pequeno; y da esfera = topo do cubo pequeno + raio).
- Cubos de **tamanhos claramente diferentes** (ex.: lado 1.0 e 0.6), cores diferentes entre si (ex.: azul e vermelho/verde), esfera de outra cor/material (mais brilhante – será usada na reflexão de ambiente).
- A mesa é **marrom** (tom madeira) com material difuso + um pouco de especular.
- Câmera com **rotação/zoom por mouse** (ou o que o grafo já oferecer), mostrando bem a mesa, o chão e a pilha.
- Cena **sobre um chão** visível, grande o suficiente para aparecer sombra e reflexão depois.

## Iluminação

- **Uma ou mais luzes pontuais** (recomendado: 2 luzes pontuais, uma principal acima/lateral da mesa e uma secundária mais fraca).
- Modelo de iluminação por fragmento (Phong/Blinn-Phong) com ambiente, difusa e especular.
- Usar a estrutura de luz/material do grafo de cena; se não houver luz pontual pronta, criar a luz em módulo próprio sem alterar a pasta do grafo (se for inevitável alterar, seguir a regra de alteração mínima documentada).
- Permitir mover/ligar/desligar a luz por teclado (útil para testar sombras depois).

## Técnica de fidelidade escolhida: AMOSTRAGEM MÚLTIPLA (multisampling / MSAA)

- Habilitar **multisampling** no contexto de janela/framebuffer (ex.: pedir 4 ou 8 amostras) e ativar o recurso correspondente (`GL_MULTISAMPLE`) – ou o equivalente da API usada.
- Tornar o número de amostras **configurável** (ex.: 1/2/4/8) e permitir **alternar por tecla** (ligado/desligado) para comparar visualmente as bordas serrilhadas (aliasing) das pernas, arestas dos cubos e silhueta da esfera.
- Atenção: nas técnicas posteriores que usam **FBO próprio** (reflexão planar, shadow map), considerar que o MSAA vale para o framebuffer principal; FBOs auxiliares podem ser sem multisampling (documentar).
- Medir e exibir **FPS** (título da janela ou console) para o relatório.

## Estrutura de arquivos sugerida

- `cena_base.*` (montar cena, luzes, câmera), `multisampling.*` (config/toggle), `main.*`.

## Critérios de aceite

- [ ] Mesa marrom com 4 pernas visíveis e estáveis no chão.
- [ ] 2 cubos de tamanhos diferentes empilhados e uma esfera no topo, bem apoiados.
- [ ] Pelo menos uma luz pontual com iluminação por fragmento.
- [ ] Multisampling ligável/desligável por tecla, com número de amostras configurável.
- [ ] Nenhum arquivo da pasta do grafo alterado (ou alterações mínimas documentadas).
- [ ] Texto didático criado em `tarefas_realizadas/01_cena_base_e_multisampling.md`.

## Texto didático (conteúdo mínimo)

Explicar: o que é aliasing; como o MSAA amostra várias posições por pixel na rasterização e resolve (média) no fim; por que ele suaviza bordas de geometria mas não "borra" texturas; como o grafo de cena foi usado para montar a mesa (hierarquia de transformações); como a pilha foi posicionada.
