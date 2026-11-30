# Relatório – INF1761 Projeto 3

## Identificação

- Nome: Lucas Anderson Pacheco Amora Delphino
- Matrícula: 2410937
- Trabalho: Animação e Técnicas de Renderização
- Projeto: cena base, MSAA, shadow mapping com PCF, reflexão planar com blur e reflexão de ambiente

## Links do projeto

- Vídeo de demonstração: [https://youtu.be/fxEcq9gYDpo](https://youtu.be/fxEcq9gYDpo)
- Repositório GitHub: [https://github.com/lucasandersonpad-byte/Anima-o-e-T-cnicas-de-renderiza-o](https://github.com/lucasandersonpad-byte/Anima-o-e-T-cnicas-de-renderiza-o)

## 1. Introdução

O projeto implementa uma cena tridimensional em WebGPU e Python, reutilizando o grafo de cena fornecido. A cena contém mesa, chão, pilhas de cubos e esfera, com iluminação fragmentada, multisampling e três técnicas de renderização adicionais.

Ambiente previsto de avaliação:

- API gráfica: WebGPU.
- Linguagem: Python.
- Janela: 800×600 pixels.
- Sistema operacional e adaptador GPU: devem ser registrados pelo aluno no momento da execução.
- Shadow map: 2048×2048.
- Textura da reflexão planar: 512×384.
- Cubemap ambiental: seis faces procedimentais de 128×128.

As medidas desta entrega não puderam ser obtidas automaticamente no ambiente fornecido para desenvolvimento, pois não havia servidor gráfico/X11 disponível. Assim, o relatório distingue parâmetros implementados de resultados medidos manualmente.

## 2. Cena base

A cena é construída como uma hierarquia de nós. O nó da mesa concentra o tampo e as quatro pernas, permitindo mover toda a mesa por uma única transformação. O chão é um paralelepípedo amplo e achatado.

A pilha foi calculada pelos limites das transformações:

- cubo grande: 1,0×1,0×1,0, apoiado no tampo;
- cubo pequeno: 0,6×0,6×0,6, apoiado sobre o cubo grande;
- esfera: raio 0,35, apoiada sobre o cubo pequeno.

Há uma luz principal movimentável e uma luz secundária opcional. Ambas usam componentes ambiente, difusa e especular do modelo Blinn-Phong.

## 3. Multisampling

O MSAA foi implementado com 1× e 4× amostras. A textura principal é resolvida no framebuffer da janela e o depth buffer usa a mesma quantidade de amostras.

Capturas sugeridas:

1. Câmera próxima à mesa com `M` desligando o MSAA.
2. Mesma câmera com 4× amostras.
3. Recorte das arestas das pernas e da silhueta da esfera.

Resultado esperado: o MSAA elimina parte do serrilhamento das bordas sem borrar o conteúdo interior da cena. O custo é armazenamento adicional de cor/depth e resolução na textura da janela.

## 4. Shadow mapping com PCF

A luz principal usa uma câmera ortográfica apontada para o centro da cena. A passada de profundidade rende 2048×2048 sem MSAA. Na passada principal, o mundo é projetado no espaço da luz e comparado com o shadow map.

O filtro PCF pode usar kernels 1×1, 3×3 e 5×5. O bias inicial é 0,0015, complementado por bias de rasterização.

Capturas sugeridas:

- sombra desligada;
- 1×1, mostrando bordas finas;
- 3×3, mostrando suavização intermediária;
- 5×5, mostrando borda mais suave.

O 5×5 tende a consumir mais operações de amostragem. O resultado visual depende da resolução do mapa e da posição da luz.

## 5. Reflexão planar com blur

O refletor é o chão em y = 0,1. A posição e a orientação da câmera da cena são espelhadas em relação a esse plano para renderizar a mesa e os objetos em uma textura de 512×384. Um plano de corte mantém na passada refletida apenas a geometria acima do chão.

O shader do chão amostra a textura refletida e combina essa cor com a iluminação do material do piso. O blur é um box blur 5×5: o raio varia de 0 a 4, sendo 0 a amostragem sem blur. O fator de mistura varia de 0,00 a 0,80, em incrementos de 0,05. Os parâmetros são atualizados durante a execução. Há pipelines do chão para MSAA 1× e 4×, correspondentes à configuração ativa no renderizador.

A reflexão planar inicia desativada. Ao habilitá-la com `R`, o raio inicial do blur é 1 e o fator inicial é 0,40.

Capturas sugeridas:

- reflexão desligada;
- fator baixo com blur desligado;
- fator intermediário com raio 2;
- fator alto com raio 4.

O box blur é menos caro que uma implementação gaussiana separável completa e atende ao objetivo de embaçamento da superfície.

## 6. Reflexão de ambiente

A esfera usa uma cubemap procedural com seis faces de 128×128. Para cada fragmento:

1. calcula-se a direção da câmera à superfície;
2. calcula-se a normal em espaço de mundo;
3. calcula-se `R = reflect(-V, N)`;
4. a direção refletida amostra a cubemap;
5. a cor ambiente é misturada com a cor iluminada pelo fator ambiental.

O fator ambiental começa em 0,55 e pode variar de 0,00 a 0,90 em incrementos de 0,05. A tecla `E` habilita ou desabilita a contribuição da cubemap sem remover a iluminação da esfera.

Capturas sugeridas:

- fator 0;
- fator 0,55;
- fator 0,90;
- esfera girando com a câmera.

O ambiente é estático e não contém os objetos da cena. A técnica não realiza auto-reflexão nem reflexos em múltiplos objetos.

## 7. Controles implementados

| Tecla | Ação |
|---|---|
| `M` | Alterna MSAA 1×/4× |
| `S` | Liga/desliga shadow mapping |
| `1`, `2`, `3` | PCF 1×1, 3×3 e 5×5 |
| `R` | Liga/desliga reflexão planar |
| `[` / `]`, `B` / `V` | Diminui/aumenta o raio do blur planar |
| `,` / `.` | Ajusta fator da reflexão planar |
| `E` | Liga/desliga cubemap ambiental |
| `-` / `+` ou `=` | Diminui/aumenta fator da reflexão ambiental |
| `L` / `N` | Liga/desliga luz principal/secundária |
| Setas / `PageUp` / `PageDown` | Movem a luz principal |
| Mouse | Rotaciona a câmera pelo arcball |
| `Q` | Fecha a aplicação |

## 8. Análise geral de desempenho

O título da aplicação deve ser usado em execução gráfica para registrar FPS e tempo de frame. Sugere-se medir com a câmera parada por pelo menos 10 segundos em cada configuração.

| Configuração | MSAA | Sombras | PCF | Reflexão planar | Reflexão ambiente | FPS médio | Frame médio |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 1× | desligadas | — | desligada | desligada | preencher | preencher |
| Base + MSAA | 4× | desligadas | — | desligada | desligada | preencher | preencher |
| + Sombras | 4× | ligadas | 1×1 | desligada | desligada | preencher | preencher |
| + PCF | 4× | ligadas | 3×3 | desligada | desligada | preencher | preencher |
| + PCF 5×5 | 4× | ligadas | 5×5 | desligada | desligada | preencher | preencher |
| + Reflexão planar | 4× | ligadas | 3×3 | ligada | desligada | preencher | preencher |
| + Ambiente | 4× | ligadas | 3×3 | desligada | ligada | preencher | preencher |
| Tudo ligado | 4× | ligadas | 5×5 | ligada | ligada | preencher | preencher |

Ambiente da medição a preencher:

- CPU:
- GPU/adaptador:
- Sistema operacional:
- Versão Python:
- Versão wgpu:
- Resolução:
- Duração de cada amostra:

## 9. Conclusão

O projeto integra técnicas independentes sobre o mesmo grafo de cena sem alterar os arquivos fornecidos. MSAA melhora as bordas, shadow mapping adiciona oclusão da luz principal, reflexão planar cria reflexão coerente no chão e environment mapping dá acabamento refletivo à esfera.

Limitações da implementação:

- não há ambiente gráfico no ambiente usado para validação, impedindo capturas e FPS automáticos;
- a reflexão planar não reutiliza automaticamente as sombras da reflexão espelhada;
- a cubemap ambiental é estática;
- o ambiente não representa a mesa ou os objetos como reflexão precisa;
- PCF e blur são filtros executados no shader da GPU por fragmento.

Melhorias possíveis incluem gaussiano separável da reflexão, cubemap renderizada em tempo real, point-light cubemap para sombras completas e uma tabela automática de benchmark.

## 10. Pontuação pretendida

- Cena base + multisampling: 6,0 pontos.
- Shadow mapping com PCF: 1,5 ponto.
- Reflexão planar com textura e blur: 1,5 ponto.
- Reflexão de ambiente: 1,0 ponto.
- **Total esperado: 10,0 pontos.**
