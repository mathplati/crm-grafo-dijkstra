# CRM - Grafos e Dijkstra

Sprint 4 - Dynamic Programming | Challenge Engenharia de Software 2o Ano

Hospital Sao Rafael - FIAP

## Sobre

Modelagem do fluxo do CRM como grafo direcionado e aplicacao do algoritmo de Dijkstra para encontrar o menor caminho entre Lead e Fechamento de contrato.

## Tarefas

1. Representar o fluxo do CRM como grafo direcionado
2. Implementar o algoritmo de Dijkstra
3. Interpretar o resultado (caminho, custo total, eficiencia)

## Arquivos

- `crm_grafo_dijkstra.py` - Codigo principal (classes, grafo, dijkstra, main)
- `test_crm_grafo.py` - Testes unitarios

## Execucao

```bash
python crm_grafo_dijkstra.py
```

## Testes

```bash
python test_crm_grafo.py
```

## Resultado

- Menor caminho: lead -> qualif -> contato -> agenda -> confirma -> atend -> pos -> contrato
- Custo total: 210.0
- Validado com forca bruta (16 caminhos possiveis)

## Tecnologias

- Python 3.8+
- heapq, dataclasses, json


