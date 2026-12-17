.PHONY: build test demo grafico serve assets check clean
build:
	python3 -m py_compile src/stock_simulator/*.py
test:
	python3 -m unittest discover -s tests -v
demo:
	./bin/ara1214 demo
grafico:
	./bin/ara1214 grafico assets/grafico.svg
serve:
	./bin/ara1214 serve
assets:
	python3 tools/make_assets.py
check: test
	./bin/ara1214 grafico /tmp/ara1214-grafico-check.svg
	diff assets/grafico.svg /tmp/ara1214-grafico-check.svg
	./bin/ara1214 demo > /dev/null
	./bin/ara1214 demo --json > /dev/null
	./bin/ara1214 simulate exemplo/cenarios.json > /dev/null
clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
