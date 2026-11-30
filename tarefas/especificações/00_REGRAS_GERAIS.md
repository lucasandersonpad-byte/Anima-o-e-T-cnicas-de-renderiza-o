# Especificação Geral – INF1761 Projeto 3 (Animação e Técnicas de Renderização)

> Leia ESTE arquivo primeiro, depois os demais (01 a 05) na ordem. Trabalho **individual**.

## 1. Objetivo e pontuação alvo (10 pontos)

| Item | Pontos |
|---|---|
| Cena base + técnica de fidelidade (**amostragem múltipla / multisampling**) | 6.0 |
| Shadow mapping com filtro PCF | 1.5 |
| Reflexão planar com textura, com embaçamento (blur) da imagem refletida | 1.5 |
| Reflexão de ambiente (environment/cube map) em um objeto | 1.0 |
| **Total** | **10.0** |

(6.0 + 1.5 + 1.5 + 1.0 = 10.0. Os itens adicionais foram escolhidos por serem os mais simples de implementar e de explicar.)

## 2. Regras sobre a pasta do grafo de cena (IMPORTANTE)

1. Existe uma pasta com a estrutura de **grafo de cena** (scene graph) fornecida. **Antes de codar, leia-a por completo** e entenda: classes de nós, transformações, materiais, luzes, câmera, shaders, como renderizar a cena e como percorrer o grafo.
2. **Preferencialmente NÃO modifique nenhum arquivo dessa pasta.** Apenas **importe/inclua e use** suas classes e funções nos arquivos novos.
3. Se for **realmente necessário** modificar algo (ex.: expor um getter, permitir trocar shader/material por passada, adicionar um hook de render), é permitido, mas:
   - faça a **menor mudança possível**;
   - **comente** a alteração no código (`// ALTERADO: motivo`);
   - **registre** a alteração no texto didático da tarefa correspondente (seção "Alterações no grafo de cena").
4. Se a linguagem/API da pasta (C++/OpenGL/GLFW, Lua, etc.) não estiver clara, **descubra olhando o código da pasta** e siga exatamente o mesmo padrão de build, nomes e estilo.

## 3. Regras de organização do código

- **Cada tarefa em um arquivo (ou par .h/.cpp) diferente e modularizado**, com responsabilidade única. Sugestão (adapte à linguagem/estilo da pasta do grafo):
  - `cena_base` → montagem da cena (mesa, cubos, esfera, chão, luzes, câmera) e multisampling.
  - `shadow_mapping_pcf` → técnica de sombras.
  - `reflexao_planar` → técnica de espelho com textura + blur.
  - `reflexao_ambiente` → cube map na esfera.
  - `main` → só orquestra: inicializa, chama os módulos, loop de render, teclas para ligar/desligar cada técnica.
- Cada módulo deve expor uma interface pequena (ex.: `init()`, `render(...)`, `cleanup()`) e **poder ser ligado/desligado por tecla** em tempo de execução (para facilitar prints e comparação de desempenho no relatório).
- Código limpo, nomes claros, comentários objetivos (a qualidade do código é critério de avaliação).
- Shaders em arquivos separados, um conjunto por técnica.

## 4. Pasta de documentação didática (OBRIGATÓRIO)

- Crie a pasta **`tarefas_realizadas/`** na raiz do projeto **se ela ainda não existir** (se o usuário preferir outro nome, usar o nome que ele indicar).
- Para **cada parte realizada**, crie dentro dela um arquivo de texto (`.md`) **didático**, escrito em português, como se explicasse para um colega que não conhece o assunto:
  - `01_cena_base_e_multisampling.md`
  - `02_shadow_mapping_pcf.md`
  - `03_reflexao_planar_blur.md`
  - `04_reflexao_ambiente.md`
- Estrutura de cada texto:
  1. **O que é a técnica** (ideia em linguagem simples, com analogia se ajudar).
  2. **Como funciona passo a passo** (algoritmo).
  3. **O que foi implementado** (quais arquivos, quais funções/classes, parâmetros importantes).
  4. **Alterações no grafo de cena** (ou "nenhuma").
  5. **Como testar** (teclas, o que observar).
  6. **Observações para o relatório** (o que medir/comparar; prints sugeridos).
- Os textos devem ser escritos **à medida que cada tarefa é concluída**, não só no fim.

## 5. Ordem de execução

1. Ler a pasta do grafo de cena.
2. `01_cena_base.md`
3. `02_shadow_mapping_pcf.md`
4. `03_reflexao_planar_textura_blur.md`
5. `04_reflexao_ambiente.md`
6. `05_relatorio.md` (apoio ao relatório; medições de desempenho)

Entregar cada etapa **funcionando e testada** antes de passar para a próxima.
