# Tarefa 3 – Reflexão planar com textura e blur

## O que é a técnica

Uma superfície plana pode parecer um espelho quando a câmera renderiza o mundo em uma textura vista por uma câmera virtual espelhada. Em seguida, o chão utiliza essa textura para misturar a reflexão com sua iluminação normal.

O blur representa uma superfície brilhante não perfeita: em vez de mostrar uma imagem refletida perfeitamente nítida, amostras próximas na textura são combinadas.

## Como funciona passo a passo

1. O plano refletor é o chão em y = 0,1.
2. A posição e o centro da câmera real são refletidos em torno desse plano.
3. Uma câmera virtual é criada com o resultado da reflexão.
4. O grafo renderiza a mesa e os objetos empilhados para uma textura de 512×384, sem o próprio chão.
5. Um plano de corte por fragmento descarta geometria abaixo de y = 0,1.
6. Na passada principal, o shader do chão calcula sua iluminação normal.
7. A textura refletida é amostrada usando as coordenadas normalizadas do pixel.
8. Um box blur 5×5 usa um raio configurável para embaçar a imagem refletida.
9. `cor_final = mix(cor_do_chão, reflexão_embaçada, fator_reflexão)`.

O blur usa uma única passada no shader do plano. É uma box filter 5×5, não uma filtragem gaussiana separável; ela atende ao requisito da especificação e evita os dois framebuffer intermediários que o separável exigiria.

## O que foi implementado

- [`reflexao_planar.py`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/scene_graph/reflexao_planar.py): cria a textura refletida, a câmera virtual, os pipelines e os controles.
- [`reflection_scene.wgsl`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/shaders/reflexao/reflection_scene.wgsl): renderiza os objetos refletidos e descarta fragmentos abaixo do plano.
- [`reflection_floor.wgsl`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/shaders/reflexao/reflection_floor.wgsl): ilumina o chão, amostra a textura refletida e aplica blur/fator.
- [`main_tarefa01.py`](/workspaces/Anima-o-e-T-cnicas-de-renderiza-o/src/scene_graph/main_tarefa01.py): integra a reflexão às passadas existentes e fornece teclas.

A matriz de reflexão pode ser representada pela transformação de escala `(1, -1, 1)` em torno do plano. Neste projeto foi usada a alternativa equivalente: espelhar o eye e o center da câmera em y e configurar uma câmera virtual. Assim não é necessário alterar o grafo de cena.

## Alterações no grafo de cena

Nenhuma alteração foi feita nos arquivos originais fornecidos em `src/scene_graph`.

`CenaBase.build_table_scene()` foi criado fora da pasta original como interface adicional do módulo da cena. Ele retorna apenas mesa e objetos empilhados para a passada espelhada, evitando que o próprio chão seja desenhado na textura.

## Como testar

Execute:

```bash
cd src/scene_graph
python main_tarefa01.py
```

Controles:

- `R`: liga/desliga reflexão planar.
- `[` e `]`: diminuem/aumentam o raio do blur.
- `,` e `.`: diminuem/aumentam o fator da reflexão.
- `S`, `M`, `1`, `2`, `3`: continuam disponíveis para sombras e MSAA.
- Arraste o mouse para mover a câmera virtual.
- `Q`: fecha o programa.

Compare o chão refletido com o blur em raio zero e raios maiores. Mova o arcball e verifique se a mesa refletida acompanha a câmera real.

## Observações para o relatório

- Capture reflexão ligada com fator baixo e alto.
- Compare raios 0, 1, 2 e 4.
- Meça FPS sem reflexão, com reflexão sem blur e com raios maiores.
- Observe se a textura refletida aparece abaixo do plano ou se há bordas quebradas.
- A reflexão da textura não foi integrada ao shadow map nesta etapa; os objetos refletidos podem aparecer sem sombras dessa textura. Isso mantém a implementação modular e independente.

## Dados para o relatório

- Plano refletor: y = 0,1.
- Textura da reflexão: 512×384, sem MSAA.
- Blur: box 5×5 com raio inteiro configurável de 0 a 4.
- Fator configurável: de 0,00 a 0,80, inicialmente 0,40.
- Capturas previstas: reflexão desligada, fator baixo, fator alto e raio máximo.
- Neste ambiente não foi possível medir FPS por falta de servidor gráfico/Display.
