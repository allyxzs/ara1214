<p align="center"><img src="assets/demo.gif" alt="Demo ARA 1214" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo ARA 1214" width="120"></p>

# ARA 1214 — Simulador de Estoque

**Teste políticas de estoque antes de decidir — 30 dias determinísticos de demanda, prazos e custos, só na sua máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1214/actions/workflows/ci.yml/badge.svg)

## O que faz

O ARA 1214 simula cenários de estoque (família ARA 12xx — Trabalho, Negócios & Produção). Cada cenário descreve uma política de estoque — demanda diária, prazo de entrega, estoque atual, quantidade por pedido, ponto de reposição e os custos de armazenagem / pedidos / ruptura / unitário — e o simulador roda 30 dias com padrão semanal fixo de demanda (pico nos dias úteis, fim de semana fraco). Os pedidos chegam após o prazo, a demanda não atendida é perdida, e cada cenário recebe custo total, nível de atendimento (unidades atendidas ÷ demandadas), número de pedidos e estoque final/médio. A recomendação é o menor custo total entre os cenários com atendimento de 95% ou mais — ou o menor custo total quando nenhum atinge 95%.

- Curva de estoque + demanda como destaque, cartões de cenários clicáveis (dashboard roxo escuro)
- Interface trilíngue EN (padrão) / PT / ES com preferência salva
- CLI + API JSON local, demo determinística offline, zero dependências (stdlib do Python)

## Interface

![ARA 1214](assets/print.png)

## Gráfico gerado pelo próprio código

![gráfico](assets/grafico.svg)

## Demo (dados fictícios fixos, 2026-12-17)

Mesmo produto, quatro políticas. Saída real de `./bin/ara1214 demo`:

```text
ARA 1214 — Stock Simulator (demo, 2026-12-17)
- Lean         total   3053.02  (holding 37.42 + ordering 270.00 + stockout 2745.60)  service  59.8%  orders 6  ending 0  average 25
- Balanced     total    711.08  (holding 138.68 + ordering 270.00 + stockout 302.40)  service  95.6%  orders 6  ending 73  average 92
- Safe         total    502.16  (holding 277.16 + ordering 225.00 + stockout 0.00)  service 100.0%  orders 5  ending 122  average 185 *
- Bulk saver   total    607.16  (holding 517.16 + ordering 90.00 + stockout 0.00)  service 100.0%  orders 2  ending 562  average 345
Recommended: Safe (lowest total cost with service >= 95%)
```

O Lean pede tarde demais e perde 40% da demanda; o Bulk saver evita rupturas, mas paga armazenagem. O Safe vence com 502.16 e 100% de atendimento.

## Como rodar

```bash
./bin/ara1214 demo                       # tabela da demo (--json, --lang en|pt|es)
./bin/ara1214 simulate exemplo/cenarios.json
./bin/ara1214 grafico assets/grafico.svg # gráfico do cenário recomendado
./bin/ara1214 serve                      # http://127.0.0.1:12140
make test                                # suíte unittest
make check                               # testes + diff do gráfico + demo + simulate
```

Campos do JSON de cenário: `name`, `demandPerDay`, `leadDays`, `onHand`, `orderQty`, `reorderPoint`, `holdingCostPerUnitDay`, `orderCost`, `stockoutCostPerUnit`, `unitCost`. Custo total = armazenagem + pedidos + ruptura; o custo de compra (`unitsOrdered × unitCost`) e o valor do estoque final são reportados à parte na saída JSON.

## API (só 127.0.0.1)

- `GET /api/health` → `{"ok": true, "agente": "ara1214", "porta": 12140}`
- `GET /api/demo` → JSON da análise da demo (cenários, série diária, recomendação)
- `POST /api/simulate` com `{"scenarios": [...]}` → mesma análise para os seus cenários

## Privacidade

Local e privado: o servidor escuta só em `127.0.0.1:12140`, sem rede externa, sem CDN, sem telemetria, só biblioteca padrão do Python.

## Limites honestos

Simulação determinística sobre as premissas que você fornece, com padrão semanal fixo de demanda e venda perdida (sem backorder). **Não é previsão nem aconselhamento financeiro**: demanda, fornecedores, prazos e preços reais variam, e uma política que vence aqui pode perder no mundo real. Use para comparar políticas sob premissas declaradas, não para prever resultados.

## Licença

MIT © 2026 allyxzs
