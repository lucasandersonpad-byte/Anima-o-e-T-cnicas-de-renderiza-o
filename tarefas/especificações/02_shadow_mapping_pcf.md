# Tarefa 2 – Shadow Mapping com filtro PCF (1.5 ponto)

## Objetivo

Gerar **sombras dinâmicas** da mesa, dos cubos e da esfera sobre o chão e sobre os próprios objetos (ex.: sombra da esfera no cubo, do cubo no tampo), usando **shadow mapping** com **PCF (Percentage Closer Filtering)** para suavizar as bordas das sombras.

## Algoritmo (implementar nesta ordem)

1. **Passada de profundidade (da luz)**
   - Criar um FBO com **textura de profundidade** (ex.: 2048×2048), sem cor.
   - Definir a matriz de visão da luz (`lookAt` da posição da luz para o centro da cena) e a projeção:
     - luz pontual → perspectiva (ou, para simplificar, tratar a luz principal como direcional com projeção ortográfica; documentar a escolha).
   - Renderizar a cena (usando o grafo de cena) com um shader mínimo que só escreve profundidade.
   - Dica: usar `glPolygonOffset` ou *bias* para evitar *shadow acne*.
2. **Passada principal (da câmera)**
   - Passar ao shader da cena: textura de profundidade e a matriz `luz_proj * luz_view` (transformação mundo → espaço da luz).
   - No fragment shader: transformar a posição do fragmento para o espaço da luz, converter para [0,1], comparar a profundidade do fragmento com a do shadow map → fator de sombra.
   - Aplicar o fator só às componentes **difusa e especular** (a ambiente permanece).
3. **PCF**
   - Em vez de 1 amostra, fazer **amostragem em vizinhança** (ex.: kernel 3×3 ou 5×5, ou `sampler2DShadow` com comparação por hardware e filtragem linear), somar os resultados de comparação e **dividir pelo número de amostras** → sombra com borda suave.
   - Tornar o **tamanho do kernel configurável** (1×1 = sem PCF, 3×3, 5×5) e permitir alternar por tecla.
4. Tratar bordas: fragmentos fora do frustum da luz (z > 1 ou fora de [0,1]) → sem sombra.

## Pontos de atenção

- Manter a lógica do shadow map em **módulo próprio** (`shadow_mapping_pcf.*` + shaders `shadow_depth.*` e integração no shader de iluminação). Se o shader de iluminação da pasta do grafo precisar ser estendido, **preferir criar um shader novo** em vez de editar o original.
- Ajustar *bias* para equilibrar *acne* e *peter-panning*.
- Permitir ligar/desligar sombra e PCF por teclado.
- Compatibilidade com o multisampling da Tarefa 1 (a passada da luz usa FBO próprio sem MSAA).

## Critérios de aceite

- [ ] Sombras corretas no chão e nos objetos empilhados (auto-sombreamento).
- [ ] Sem acne visível; sem sombra "descolada" grave.
- [ ] PCF com kernel configurável; comparação visual 1×1 vs 3×3 vs 5×5.
- [ ] Luz movimentável e sombra acompanha.
- [ ] Medição de FPS com e sem shadow mapping / com diferentes kernels.
- [ ] Texto didático em `tarefas_realizadas/02_shadow_mapping_pcf.md`.

## Texto didático (conteúdo mínimo)

Explicar: ideia de "a luz enxerga a cena e guarda a profundidade mais próxima"; como comparar profundidades para decidir sombra; por que ocorre *shadow acne* e o *bias*; o que é aliasing de sombra (bordas serrilhadas pela resolução finita) e como o PCF suaviza ao tirar a média de várias comparações; custo de desempenho do kernel maior.
