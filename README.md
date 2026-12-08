# Test Bench Compatible Router

A firmware engineer can ask the local API to route a v2 job. The synthetic request chooses ready with a load score of 10. A free v1 bench and a stale v2 bench are excluded.

[Run and verify the demo](#run-and-verify-the-demo)

## Run and verify the demo

Verified on Linux with CPython 3.12.3, pip 24.0, and setuptools 80.9.0. For manual use, launch `test-bench-compatible-router --port 8080`. The printed URL is ready to receive a POST with the contents of examples/benches.json. Press Ctrl+C to stop. The build interpreter needs setuptools 68 or newer.

Start in the checkout root in Bash. Install a wheel into a temporary environment and run the demo from outside the checkout.

```bash
PROJECT="$(pwd)"
RUN_DIR="$(mktemp -d)"
python3.12 -m pip wheel --no-build-isolation --no-deps --wheel-dir "$RUN_DIR" .
python3.12 -m venv "$RUN_DIR/venv"
. "$RUN_DIR/venv/bin/activate"
python -m pip install --no-index --no-deps "$RUN_DIR"/*.whl
cd "$RUN_DIR"
```

```bash
python "$PROJECT/tests/test_cli.py"
```

## Engineering decision

The router checks supported versions and report age before it compares queue load. A stable bench ID breaks score ties. The API distinguishes no compatible version from no fresh compatible report.

See the [implementation](src/test_bench_compatible_router.py) and the [regression tests](tests/test_cli.py).

## Run the tests

Run the full suite from the same temporary directory with its environment active.

```bash
python -m unittest discover -s "$PROJECT/tests" -v
```
