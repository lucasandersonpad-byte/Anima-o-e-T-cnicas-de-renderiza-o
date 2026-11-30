# Tarefa 3 – Reflexão planar com textura e embaçamento (1.5 ponto)

## Objetivo

Fazer com que o **chão** (ou o **tampo da mesa**, escolher um e documentar; recomendado: o **chão**, por ser plano grande) funcione como **espelho/superfície polida**, refletindo a mesa, os cubos e a esfera. A imagem refletida é renderizada **em uma textura** e depois aplicada ao plano **com embaçamento (blur)**, simulando uma superfície brilhante não perfeita.

## Algoritmo (implementar nesta ordem)

1. **Definir o plano refletor** (ex.: chão em y = 0, normal = (0,1,0)).
2. **Matriz de reflexão** em relação ao plano: construir a matriz 4×4 que espelha o mundo em torno do plano (para plano y = 0: escala (1,−1,1)). Alternativa equivalente: refletir a posição da câmera e usar a câmera virtual espelhada.
3. **Render-to-texture (FBO)**
   - Criar FBO com textura de cor + buffer de profundidade, com resolução razoável (ex.: do tamanho da janela ou metade, configurável).
   - Renderizar a cena **como vista pela câmera espelhada** (todos os objetos, **exceto o próprio plano refletor**), invertendo a orientação das faces (*winding*) se necessário (`glFrontFace`).
   - Usar **plano de corte (clip plane)** para descartar tudo que fica abaixo do plano refletor, evitando artefatos.
4. **Embaçamento (blur) da textura refletida**
   - Aplicar blur na textura do passo 3: **blur gaussiano separável** (passada horizontal + vertical com 2 FBOs *ping-pong*), com raio/número de iterações configurável; **ou**, mais simples, um blur de caixa (box blur) 5×5 no fragment shader ao amostrar a textura.
   - Preferir a versão **separável** se o tempo permitir; caso contrário, o box blur no shader do plano já atende, desde que o raio seja ajustável.
5. **Desenhar o plano refletor**
   - Render normal da cena (câmera real), e ao desenhar o plano, usar um shader que amostra a textura embaçada usando **coordenadas de tela do fragmento** (`gl_FragCoord / tamanho_da_viewport`).
   - Misturar: `cor_final = mix(cor_do_chão_iluminado, cor_refletida_embaçada, fator_reflexão)` com `fator_reflexão` configurável (ex.: 0.3–0.6).
6. Controles: teclas para ligar/desligar a reflexão, aumentar/diminuir o blur e o fator de reflexão.

## Pontos de atenção

- Módulo próprio: `reflexao_planar.*` (FBO, matriz de reflexão, blur) + shaders `reflexao_plano.*` e `blur.*`.
- Usar o grafo de cena **apenas para renderizar** os objetos na passada espelhada (idealmente passando a matriz de view espelhada sem editar a pasta do grafo; se o grafo não permitir trocar a câmera/view, documentar a mínima alteração necessária).
- Integrar com a Tarefa 2: a reflexão deve conter também as sombras se simples de fazer; se complicar, aceitável a reflexão sem sombras (documentar).
- Cuidado com FPS: medir com blur desligado e ligado.

## Critérios de aceite

- [ ] Reflexão correta e coerente com o ponto de vista ao mover a câmera.
- [ ] Reflexão embaçada com intensidade ajustável por tecla.
- [ ] Não aparece nada "abaixo" do plano na textura refletida.
- [ ] Medição de FPS com/sem reflexão e com diferentes raios de blur.
- [ ] Texto didático em `tarefas_realizadas/03_reflexao_planar_blur.md`.

## Texto didático (conteúdo mínimo)

Explicar: ideia do "mundo espelhado" abaixo do plano; matriz de reflexão; por que renderizar para textura; o que é e por que usar *clip plane*; como o blur simula superfície não perfeitamente polida; diferença entre blur de caixa e gaussiano separável e o ganho de desempenho da separabilidade.
