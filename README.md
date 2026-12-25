# Minha vida

Meu espaço pessoal. Aqui fica tudo sobre a minha vida (não trabalho):
o que aconteceu, o que aprendi e o que quero fazer daqui pra frente.

Escrito para eu mesmo ler, hoje e daqui a muitos anos.

## Onde fica cada coisa

| Pasta / arquivo | O que tem |
|---|---|
| [`diario/`](diario/) | O que aconteceu, por ano. Cada ano tem um `resumo.md` e as entradas do dia. |
| [`artigos/`](artigos/) | Textos que eu escrevo para mim: reflexões, ideias, coisas que pensei a fundo. |
| [`historias/`](historias/) | Histórias da minha vida contadas com detalhe. |
| [`dicas/`](dicas/) | Dicas para mim mesmo: relacionamentos, o que fazer e o que não fazer. Comece por [quando-eu-estiver-mal](dicas/quando-eu-estiver-mal.md). Também: [o que falar com uma garota](dicas/o-que-falar-num-encontro.md). |
| [`objetivos/`](objetivos/) | O que eu quero conquistar. Depois eu marco se consegui ou não. |
| [`organizacao/`](organizacao/) | Dinheiro e rotina: como eu me organizo. |
| [`saude/`](saude/) | Saúde e treino: artigos de treino e dúvidas. |
| [`proximos-passos.md`](proximos-passos.md) | Para onde eu quero ir agora. |
| [`sobre-mim.md`](sobre-mim.md) | Quem eu sou, em resumo. A IA lê isso para saber como me ajudar. |

## Anos

- [2021](diario/2021/resumo.md)
- [2022](diario/2022/resumo.md)
- [2023](diario/2023/resumo.md)
- [2024](diario/2024/resumo.md)
- [2025](diario/2025/resumo.md)
- [2026](diario/2026/resumo.md)

## Como escrever algo novo

No terminal, dentro desta pasta:

```bash
./novo.sh diario                         # entrada de hoje no diário
./novo.sh diario 2021-03-15              # entrada de um dia do passado
./novo.sh artigo "O que aprendi com 2025"
./novo.sh historia "Minha primeira viagem"
./novo.sh dica "Relacionamentos"
```

O script cria o arquivo já com um modelo e abre para você escrever.

## O site

Os textos em Markdown viram um site bonito, na pasta `docs/` (o formato padrão do GitHub Pages).

```bash
pip3 install markdown   # só na primeira vez
python3 build.py        # gera/atualiza o site em docs/
```

Para ver no computador, abra `docs/index.html` no navegador.
Opções no topo de um arquivo: `titulo:`, `descricao:`, `tipo: linha` (linha do tempo) e `destaque: sim` (aparece na capa).

