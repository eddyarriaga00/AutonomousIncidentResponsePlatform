.PHONY: setup simulate pipeline api dashboard run test clean

setup:
	./scripts/setup_env.sh

simulate:
	./.venv/bin/python scripts/simulate_stream.py

pipeline:
	./.venv/bin/python scripts/run_pipeline.py

api:
	./.venv/bin/uvicorn services.api.app:app --reload --port 8080

dashboard:
	./.venv/bin/streamlit run dashboard/app.py

run:
	./scripts/run_all.sh

test:
	./.venv/bin/pytest -q

clean:
	rm -f data/*.jsonl
