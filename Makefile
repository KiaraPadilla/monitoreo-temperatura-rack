test:
	python -m pytest

validate-iac:
	python iac/validar_iac.py

run:
	docker compose up --build