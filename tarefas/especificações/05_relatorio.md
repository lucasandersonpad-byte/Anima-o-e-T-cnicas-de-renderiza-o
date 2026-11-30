# Apoio ao Relatório (entrega junto ao código)

O relatório é avaliado (qualidade do resultado, criatividade da cena, qualidade do código e descrição da atividade). Para cada técnica, o enunciado exige **análise dos resultados e do desempenho**. Trabalho **individual** (não é necessário descrever divisão de trabalho).

## O que o código deve facilitar

- Teclas para ligar/desligar **cada técnica** individualmente.
- **FPS** (e, se possível, tempo de frame em ms) exibido no título da janela ou no console.
- Um modo/tecla para **salvar screenshot** (opcional) para ilustrar o relatório.

## Estrutura sugerida do relatório

1. **Introdução** – objetivo, ambiente de teste (CPU/GPU, resolução da janela, linguagem/API).
2. **Cena base** – descrição da cena (mesa marrom de 4 pernas, 2 cubos empilhados de tamanhos diferentes, esfera no topo, chão, luzes); prints.
3. **Multisampling (fidelidade)** – prints comparando 1×, 2×, 4×, 8× (recortes ampliados das bordas); análise de qualidade e custo de desempenho (FPS).
4. **Shadow mapping + PCF** – prints sem PCF vs. 3×3 vs. 5×5; efeito do bias e da resolução do shadow map; tabela de FPS.
5. **Reflexão planar com blur** – prints com blur desligado/baixo/alto; análise de qualidade (realismo) e FPS com/sem a técnica.
6. **Reflexão de ambiente** – prints da esfera com/sem reflexão; limitações (cube map estático).
7. **Análise geral de desempenho** – tabela única: configuração × FPS (ex.: base; +MSAA; +sombra; +reflexão planar; +reflexão de ambiente; tudo ligado).
8. **Conclusão** – o que funcionou, limitações, melhorias possíveis.
9. **Pontuação pretendida** – 6.0 (base) + 1.5 + 1.5 + 1.0 = 10.0.

## Tarefa para o Copilot

- Ao final de cada tarefa, **atualizar** o respectivo texto em `tarefas_realizadas/` com uma seção **"Dados para o relatório"** (parâmetros usados, FPS medidos, observações visuais), para facilitar a escrita do relatório depois.
