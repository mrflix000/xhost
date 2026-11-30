.PHONY: check test images up down logs backup
check:
	bash scripts/check-install.sh
test:
	python -m pytest -q
images:
	bash scripts/build-runtime-images.sh
up:
	docker compose up -d --build
down:
	docker compose down
logs:
	docker compose logs -f
backup:
	bash scripts/backup.sh
