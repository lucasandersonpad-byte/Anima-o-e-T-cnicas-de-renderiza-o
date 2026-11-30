# Tarefa 4 – Reflexão de ambiente (1.0 ponto)

## Objetivo

Aplicar **reflexão de ambiente** na **esfera** (que está no topo da pilha), de modo que ela reflita o "mundo ao redor". Pode ser estendida a outro objeto, mas **apenas a esfera é necessária** para pontuar.

## Algoritmo (opção mais simples, implementar esta)

**Environment mapping com cube map estático**

1. **Cube map**
   - Carregar (ou gerar) um **cube map** com 6 faces (um *skybox* simples). Se não houver imagens, **gerar proceduralmente** 6 texturas (ex.: gradiente de céu + horizonte, ou cores distintas por face) ou renderizar um céu simples em 6 faces.
   - Opcional: desenhar o mesmo cube map como **fundo (skybox)** da cena, para que a reflexão pareça coerente.
2. **Shader da esfera**
   - No fragment shader: calcular o vetor de visão `V` (fragmento → câmera), a normal `N` (em espaço de mundo) e o vetor refletido `R = reflect(-V, N)`.
   - Amostrar o cube map com `texture(cubemap, R)`.
   - Combinar: `cor_final = mix(cor_iluminada, cor_ambiente, fator_reflexão)` com fator configurável (ex.: 0.4–0.7).
3. Controles: tecla para ligar/desligar a reflexão de ambiente e ajustar o fator.

## Pontos de atenção

- Módulo próprio: `reflexao_ambiente.*` + shaders `env_reflection.*` (e `skybox.*` se usado).
- Garantir que a **normal** esteja em espaço de mundo (usar matriz normal correta) e que `R` também esteja em espaço de mundo.
- Não precisa refletir os outros objetos da cena (cube map estático); documentar essa limitação no texto didático e no relatório.
- Seguir a regra de não modificar a pasta do grafo; apenas trocar o shader/material do nó da esfera pelo novo shader, se o grafo permitir.

## Critérios de aceite

- [ ] Esfera claramente reflete o ambiente e a reflexão muda ao mover a câmera.
- [ ] Fator de reflexão ajustável e ligar/desligar por tecla.
- [ ] Funciona junto com iluminação, sombras e multisampling.
- [ ] Texto didático em `tarefas_realizadas/04_reflexao_ambiente.md`.

## Texto didático (conteúdo mínimo)

Explicar: o que é um cube map; como o vetor refletido `R = reflect(-V, N)` indica "para onde o olho enxerga" no ambiente; por que a reflexão é aproximada (ambiente muito distante, sem auto-reflexão nem reflexo dos outros objetos); diferença para a reflexão planar da Tarefa 3.
