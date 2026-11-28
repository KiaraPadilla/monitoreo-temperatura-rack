test:
	python -m pytest

validate-iac:
	@echo "TODO (A): terraform -chdir=iac validate"

run:
	docker compose up --build