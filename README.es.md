<p align="center"><img src="assets/demo.gif" alt="Demo ARA 1214" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo ARA 1214" width="120"></p>

# ARA 1214 — Simulador de Inventario

**Prueba políticas de inventario antes de decidir — 30 días determinísticos de demanda, plazos y costos, solo en tu máquina.**

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

![CI](https://github.com/allyxzs/ara1214/actions/workflows/ci.yml/badge.svg)

## Qué hace

ARA 1214 simula escenarios de inventario (familia ARA 12xx — Trabajo, Negocios y Producción). Cada escenario describe una política de inventario — demanda diaria, plazo de entrega, stock actual, cantidad por pedido, punto de reposición y los costos de almacenamiento / pedidos / ruptura / unitario — y el simulador corre 30 días con un patrón semanal fijo de demanda (pico entre semana, fin de semana flojo). Los pedidos llegan tras el plazo, la demanda no atendida se pierde, y cada escenario recibe costo total, nivel de servicio (unidades atendidas ÷ demandadas), número de pedidos y stock final/promedio. La recomendación es el menor costo total entre los escenarios con servicio del 95% o más — o el menor costo total cuando ninguno llega al 95%.

- Curva de inventario + demanda como protagonista, tarjetas de escenarios clicables (panel morado oscuro)
- Interfaz trilingüe EN (predeterminado) / PT / ES con preferencia guardada
- CLI + API JSON local, demo determinística sin conexión, cero dependencias (stdlib de Python)

## Interfaz

![ARA 1214](assets/print.png)

## Gráfico generado por el propio código

![gráfico](assets/grafico.svg)

## Demo (datos ficticios fijos, 2026-12-17)

Mismo producto, cuatro políticas. Salida real de `./bin/ara1214 demo`:

```text
ARA 1214 — Stock Simulator (demo, 2026-12-17)
- Lean         total   3053.02  (holding 37.42 + ordering 270.00 + stockout 2745.60)  service  59.8%  orders 6  ending 0  average 25
- Balanced     total    711.08  (holding 138.68 + ordering 270.00 + stockout 302.40)  service  95.6%  orders 6  ending 73  average 92
- Safe         total    502.16  (holding 277.16 + ordering 225.00 + stockout 0.00)  service 100.0%  orders 5  ending 122  average 185 *
- Bulk saver   total    607.16  (holding 517.16 + ordering 90.00 + stockout 0.00)  service 100.0%  orders 2  ending 562  average 345
Recommended: Safe (lowest total cost with service >= 95%)
```

Lean pide demasiado tarde y pierde el 40% de la demanda; Bulk saver evita rupturas pero paga almacenamiento. Safe gana con 502.16 y 100% de servicio.

## Cómo ejecutar

```bash
./bin/ara1214 demo                       # tabla de la demo (--json, --lang en|pt|es)
./bin/ara1214 simulate exemplo/cenarios.json
./bin/ara1214 grafico assets/grafico.svg # gráfico del escenario recomendado
./bin/ara1214 serve                      # http://127.0.0.1:12140
make test                                # suite unittest
make check                               # tests + diff del gráfico + demo + simulate
```

Campos del JSON de escenario: `name`, `demandPerDay`, `leadDays`, `onHand`, `orderQty`, `reorderPoint`, `holdingCostPerUnitDay`, `orderCost`, `stockoutCostPerUnit`, `unitCost`. Costo total = almacenamiento + pedidos + ruptura; el costo de compra (`unitsOrdered × unitCost`) y el valor del stock final se reportan aparte en la salida JSON.

## API (solo 127.0.0.1)

- `GET /api/health` → `{"ok": true, "agente": "ara1214", "porta": 12140}`
- `GET /api/demo` → JSON del análisis de la demo (escenarios, serie diaria, recomendación)
- `POST /api/simulate` con `{"scenarios": [...]}` → el mismo análisis para tus escenarios

## Privacidad

Local y privado: el servidor escucha solo en `127.0.0.1:12140`, sin red externa, sin CDN, sin telemetría, solo biblioteca estándar de Python.

## Límites honestos

Simulación determinística sobre los supuestos que aportas, con patrón semanal fijo de demanda y venta perdida (sin backorder). **No es un pronóstico ni asesoramiento financiero**: la demanda, los proveedores, los plazos y los precios reales varían, y una política que gana aquí puede perder en el mundo real. Úsalo para comparar políticas bajo supuestos declarados, no para predecir resultados.

## Licencia

MIT © 2026 allyxzs
