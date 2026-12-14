# make all     -> pull, build, export, analyze
.PHONY: all pull build export analyze clean

all: pull build export analyze

pull:        ## download every source and snapshot it to data/raw/
	cd scripts && python pull_nyfed.py && python pull_fed_dti.py && python pull_urban.py && python pull_fred.py

build:       ## dbt seeds, models and tests into data/household_debt.duckdb
	cd dbt && dbt build --profiles-dir .

export:      ## marts -> outputs/tableau/*.csv for Tableau Public
	python scripts/export_tableau.py

analyze:     ## key numbers + preview charts
	python notebooks/01_key_findings.py

clean:
	rm -rf data/raw/* data/household_debt.duckdb dbt/target dbt/logs
