.PHONY: flake8
flake8:
	python -m flake8 --exclude=.git *.py tcms_api tests

.PHONY: pylint
pylint:
	PYTHONPATH=. python -m pylint \
	                    --load-plugins=pylint.extensions.no_self_use \
	                    -d missing-docstring -d duplicate-code \
	                    tcms_api/ tests/

.PHONY: test
test:
	pytest -v --ignore=tests/integration/ tests/

.PHONY: build
build:
	./tests/check-build

.PHONY: build-services
build-services:
	docker pull pub.kiwitcms.eu/kiwitcms/kiwitcms

.PHONY: run-services
run-services:
	docker compose -f tests/integration/docker-compose.yml up -d
	docker exec -i web_kiwitcms_org /Kiwi/manage.py migrate
	docker exec -i web_kiwitcms_org /Kiwi/manage.py createsuperuser --noinput --username super-root --email root@example.com
	cat tests/integration/db_init.py | docker exec -i web_kiwitcms_org /Kiwi/manage.py shell
	@echo "=== add the following to client's /etc/hosts ==="
	@echo "--- web.kiwitcms.org ---"
	@docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' web_kiwitcms_org

.PHONY: verify-integration
verify-integration:
	PYTHONPATH=. pytest -v ./tests/integration/integration_test.py

.PHONY: verify-credentials-via-python
verify-credentials-via-python:
	PYTHONPATH=. pytest -v ./tests/integration/python_credentials_test.py
