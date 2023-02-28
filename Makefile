SOURCE_OBJECTS= website main.py test config.py

format.black:
	poetry run black ${SOURCE_OBJECTS}
format.isort:
	poetry run isort --atomic ${SOURCE_OBJECTS}
format: format.isort format.black

lints.format.check:
	poetry run black --check ${SOURCE_OBJECTS}
	poetry run isort --check-only ${SOURCE_OBJECTS}
lints.flake8:
	poetry run flake8 --ignore=DAR,E203,W503 ${SOURCE_OBJECTS} --max-line-length=120
lints.flake8.strict:
	poetry run flake8 ${SOURCE_OBJECTS}
lints.mypy:
	poetry run mypy ${SOURCE_OBJECTS}
lints.pylint:
	poetry run pylint --rcfile pyproject.toml  ${SOURCE_OBJECTS}
lints: lints.flake8 lints.format.check
lints.strict: lints lints.pylint lints.flake8.strict lints.mypy

test.local:
	pytest --cov=./ --cov-report=xml:coverage.xml --cov-report term --cov-fail-under=80 -s

be:
	docker-compose up --build  backend

test.be:	
	docker-compose up --build  backend-tests

load-test.be:	
	docker-compose up --build  backend-load-tests
	