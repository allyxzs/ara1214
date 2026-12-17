import json
import sys

from .core import analyze, chart_svg, demo_scenarios
from .server import serve

LABELS = {
    "en": {"title": "ARA 1214 — Stock Simulator (demo, 2026-12-17)",
           "sim": "ARA 1214 — Stock Simulator (2026-12-17)",
           "total": "total", "service": "service", "orders": "orders",
           "ending": "ending", "average": "average",
           "holding": "holding", "ordering": "ordering",
           "stockout": "stockout", "recommended": "Recommended",
           "meets": "lowest total cost with service >= 95%",
           "fallback": "no scenario reached 95% service; lowest total cost"},
    "pt": {"title": "ARA 1214 — Simulador de Estoque (demo, 2026-12-17)",
           "sim": "ARA 1214 — Simulador de Estoque (2026-12-17)",
           "total": "total", "service": "atendimento", "orders": "pedidos",
           "ending": "estoque final", "average": "médio",
           "holding": "armazenagem", "ordering": "pedidos",
           "stockout": "ruptura", "recommended": "Recomendado",
           "meets": "menor custo total com atendimento >= 95%",
           "fallback": "nenhum cenário atingiu 95%; menor custo total"},
    "es": {"title": "ARA 1214 — Simulador de Inventario (demo, 2026-12-17)",
           "sim": "ARA 1214 — Simulador de Inventario (2026-12-17)",
           "total": "total", "service": "servicio", "orders": "pedidos",
           "ending": "stock final", "average": "promedio",
           "holding": "almacenamiento", "ordering": "pedidos",
           "stockout": "ruptura", "recommended": "Recomendado",
           "meets": "menor costo total con servicio >= 95%",
           "fallback": "ningún escenario llegó al 95%; menor costo total"},
}


def show(summary, lang="en", demo=True):
    t = LABELS.get(lang, LABELS["en"])
    print(t["title"] if demo else t["sim"])
    for r in summary["scenarios"]:
        mark = " *" if r["name"] == summary["recommended"] else ""
        print(f"- {r['name']:<12} {t['total']} {r['totalCost']:>9.2f}  "
              f"({t['holding']} {r['holdingCost']:.2f} + "
              f"{t['ordering']} {r['orderingCost']:.2f} + "
              f"{t['stockout']} {r['stockoutCost']:.2f})  "
              f"{t['service']} {r['serviceLevel'] * 100:5.1f}%  "
              f"{t['orders']} {r['orders']}  "
              f"{t['ending']} {r['endingStock']:.0f}  "
              f"{t['average']} {r['averageStock']:.0f}{mark}")
    reason = t["meets"] if summary["recommendedMeetsTarget"] else t["fallback"]
    print(f"{t['recommended']}: {summary['recommended']} ({reason})")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("--version", "version"):
        print("ara1214 1.0.0")
        return 0
    cmd = argv[0] if argv else "demo"
    rest = argv[1:] if argv else []
    as_json = "--json" in rest
    lang = "en"
    if "--lang" in rest:
        i = rest.index("--lang")
        if i + 1 >= len(rest) or rest[i + 1] not in LABELS:
            print("usage: --lang en|pt|es", file=sys.stderr)
            return 2
        lang = rest[i + 1]
    positional = [a for a in rest if not a.startswith("--") and a != lang]
    try:
        if cmd == "demo":
            summary = analyze(demo_scenarios())
            if as_json:
                print(json.dumps(summary, ensure_ascii=False, indent=2))
            else:
                show(summary, lang, demo=True)
            return 0
        if cmd == "simulate":
            if not positional:
                print("usage: ara1214 simulate exemplo/cenarios.json",
                      file=sys.stderr)
                return 2
            with open(positional[0], encoding="utf-8") as f:
                data = json.load(f)
            scenarios = data["scenarios"] if isinstance(data, dict) else data
            summary = analyze(scenarios)
            if as_json:
                print(json.dumps(summary, ensure_ascii=False, indent=2))
            else:
                show(summary, lang, demo=False)
            return 0
        if cmd == "grafico":
            out = positional[0] if positional else "assets/grafico.svg"
            with open(out, "w", encoding="utf-8") as f:
                f.write(chart_svg())
            print("wrote", out)
            return 0
        if cmd == "serve":
            serve()
            return 0
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print("usage: ara1214 [demo|simulate|grafico|serve] [--json] "
          "[--lang en|pt|es]", file=sys.stderr)
    return 2
