# Copernicus In Situ Component Information System

The Copernicus In-Situ Coordination (GISC) project aimed at linking in-situ data providers and Copernicus service providers to ensure access to in-situ data for Copernicus services.

The application provides up-to-date information across the
Copernicus services on in situ data requirements (current and expected), data used, gaps, data providers, access arrangements, and partnerships.

![Build](https://github.com/eea/copernicus-insitu-db/workflows/CI/badge.svg)
[![Coverage](https://coveralls.io/repos/github/eea/copernicus-insitu-db/badge.svg?branch=master)](https://coveralls.io/github/eea/copernicus-insitu-db?branch=master)
[![Docker build](https://img.shields.io/docker/automated/eeacms/copernicus-insitu-db)](https://hub.docker.com/r/eeacms/copernicus-insitu-db)
[![Docker latest version](https://img.shields.io/docker/v/eeacms/copernicus-insitu-db)]()

## Prerequisites

* Install [Docker](https://docs.docker.com/engine/installation/)
* Install [Docker Compose](https://docs.docker.com/compose/install/)

### Installing the application

1. Get the source code:

        git clone https://github.com/eea/copernicus-insitu-db.git
        cd copernicus-insitu-db

1. Start application stack:

        docker-compose up -d
        docker-compose ps

1. Run migrations, create superuser:

        docker exec -it insitu.app sh
        python manage.py migrate
        python manage.py createsuperuser

1. Create read-only db user for explorer using the information from **docker/init_explorer_db.sql**

1. Create SQL views:

        docker cp docker/create_views.sql insitu.db:create_views.sql
        docker exec -it insitu.db bash
        psql -U [psql_username] [psql_database] < create_views.sql

1. Limit the explorer user to what the reports need (read-only, no sessions, password hashes or logs). Run it again after a migration that adds a table a report should read:

        docker cp docker/harden_explorer_role.sql insitu.db:harden_explorer_role.sql
        docker exec -it insitu.db bash
        psql -v ON_ERROR_STOP=1 -U [psql_username] [psql_database] -f harden_explorer_role.sql

1. Create elasticsearch index and start the development server:

        python manage.py search_index -f --rebuild
        python manage.py runserver 0.0.0.0:8000

1. Run tests:

        docker exec -it insitu.app sh
        python manage.py test --settings=copernicus.test_settings

1. Check coverage:

        docker exec -it insitu.app sh
        coverage run --source='.' ./manage.py test --settings=copernicus.test_settings
        python coverage html

1. See it in action: <http://localhost:8000>

### Upgrading the application

1. Get the latest version of source code:

        cd copernicus-insitu-db
        git pull origin master

1. Update the application stack, all services should be "Up":

        docker-compose pull
        docker-compose up -d
        docker-compose ps

1. See it in action: <http://localhost:8000>

### Debugging

Customize docker orchestration for local development:

        cp docker-compose.override.yml.example docker-compose.override.yml

* Please make sure that `DEBUG = True` in the settings.

* Update docker-compose.override.yml file `app` section with the following so that `docker-entrypoint.sh` is not executed:

        entrypoint: ["/usr/bin/tail", "-f", "/dev/null"]

* Attach to docker container and start the server in debug mode:

        docker exec -it insitu.app sh
        python manage.py runserver 0.0.0.0:8000

* See it in action: <http://localhost:8000>

The image has a shell (bash) and the usual tools, also in production: `docker exec -it <container> bash`. The app runs as the non-root `app` user (uid 1000), which cannot install packages or change the code.

## Set User roles

* Read-Only User
  - create a new regular user and add the user group "ReadOnly"
* ProductEditor
  - create a new regular user and add the user group "ProductEditor"
* PicklistsEditor
  - create a new staff user and add the user group "PicklistsEditor"

## Ubuntu elasticsearch container error

* If your host runs ubuntu your elasticsearch container may fail to run with the error "bootstrap checks failed". This happens because max map count is set under the value __262144__
* You can fix this temporarily(till you restart your machine) by running:

        sudo sysctl -w vm.max_map_count=262144

* You can fix this permanently by modifying your max_map_count file:

        sudo vim /proc/sys/vm/max_map_count
        # Change the value from the file with 262144 and save

# Save to fixtures explorer queries

        python manage.py dumpdata explorer.query > explorer.json

# Generate Sphinx documentation

The HTML user guide (`docs/`) is built automatically when the image is built (`docs/_build/html`, served at `/docs/guide.html`).

After the documentation has changed, a new PDF file should be generated and it should replace the current file. The application user cannot install packages, so run as root in the local container:

        docker exec -it -u root insitu.app bash
        apt-get update && apt-get install -y make texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended latexmk
        python -m venv /tmp/docs && /tmp/docs/bin/pip install -r requirements-docs.txt
        /tmp/docs/bin/sphinx-build -M latexpdf docs docs/_build
        cp docs/_build/latex/CIS2.pdf insitu/static/docs/CIS2.pdf

# Annex: commands

## How to run them

All the commands below are Django management commands:

        # local development
        docker exec -it insitu.app python manage.py <command> [arguments]

        # production (Rancher)
        kubectl -n <namespace> exec deploy/<release>-copernicus-insitu-db-web -c web -- python manage.py <command> [arguments]

The application directory is read-only in the image: a command that writes a file must write it under `/tmp` (or the static files volume). Files given as input must be copied into the container first (`docker cp` / `kubectl cp` to `/tmp`).

Commands marked **changes data** modify the database: take a backup (or run them on a copy) first.

## Users and access

* `require_password_change --all | <username> [<username> ...]` – **changes data**. Every active user (`--all`), or the given users, must choose a new password, different from the current one, at the next login (or the next page, if logged in). Changing the password in any way removes the requirement. Also available in the admin: Users → select → "Require a password change at the next login".

* `check_user_status <user_a> <user_b>` – read-only. Prints how many requirements, data and data providers each of the two users owns. Useful before and after a transfer of ownership.

* `transfer_ownership <object_type> <id> <old_username> <new_username>` – **changes data**. Gives one record (`object_type` is the model name: `requirement`, `data`, `dataprovider`, ...) and its related records to `new_username`, only if it is owned by `old_username`. The previous owner is kept in the record's owner history.

* `transfer_ownership_file <requirement|data|dataprovider> <new_username> <file>` – **changes data**. Gives the records whose ids are listed in `<file>` (one id per line), and their related records, to `new_username`.

* `transfer_ownership_from_old_user_to_new_user <old_username> <new_username>` – **changes data**. Gives all the requirements, data and data providers of `old_username`, and their related records, to `new_username` (e.g. when somebody leaves).

* `create_team` – **changes data**. Creates the (empty) team of every user that has none. Teams are normally created automatically; this is for old accounts.

* `clear_teammates` – **changes data**. Removes all the teammate relations of all users (and creates the missing teams). Teammates can edit each other's records: use with care.

## Reports

* `generate_special_reports <query_id> <file_name>` – writes the result of the saved explorer query `<query_id>` as an Excel file to `/var/local/static/sheets/<file_name>`. Run every night by the cron container (see `crontab`): reports 11 and 12 as `Special_report_1.xlsx` and `Special_report_2.xlsx`.

## Data imports and maintenance

* `import_data_providers <file.csv>` – **changes data**. Creates the data providers of a CSV file, or updates the ones with the same name (EDMO code, country, provider type). Columns: `name`, `owner` (username), `country` (code), `type` (provider type name), `edmo`, `is_network` (`true`/`false`).

* `import_essential_variables_on_requirements <file.csv>` – **changes data**. Adds essential variables to requirements. Columns: `essential_variable_id`, `requirement_id`.

* `set_data_providers_native_names --filename <file.csv> [--dry-run True]` – **changes data** (unless dry run). Sets the native name of the data providers listed in the CSV (column `id`) to their name; used for English-speaking countries. Note: `--dry-run` with any value means a dry run.

* `copy_data_provider_link <old_data_id> <new_data_id> <username>` – **changes data**. Copies the data provider relations of one data record to another (the ones it does not have yet), created by `<username>`.

* `create_details_data_providers` – **changes data**. Adds the missing details (provider type "N/A") to network data providers. One-off data fix.

* `create_scale_values` – **changes data**. Gives every requirement without a scale an empty scale metric. One-off data fix (its help text is wrong).

* `fix_clone` – **changes data**. Strips the spaces around the names, descriptions and metric values of all requirements, so that cloning requirements works. One-off data fix.

* `identify_duplicate_data_providers` – read-only. Prints the pairs of data providers with similar names (similarity above 85%). Currently broken: it needs the `fuzzywuzzy` package, which is not installed.

* `remove_relation <user1,user2,...>` – **changes data**. Deletes the product–requirement links created by these users since 2018-11-12 and lists them in `removed_links.txt`. A one-off fix from 2018; it writes to the current directory, which is read-only in the image.

## Logs

* `fill_logged_action_target_note` – **changes data**. Fills the "target note" of the logged actions from the current records (requirement and data description, product note, data provider description). One-off data fix.

* `import_logs` – **changes data**. Imports the user actions of the old CSV log (`logging/user-actions-logging.csv`) into the database. Legacy.

## Standard commands used by the project

* `migrate` – applies the database migrations (also done at start-up when `DJANGO_MIGRATE=yes`).
* `loaddata explorer` – loads the saved explorer queries (reports) of `insitu/fixtures/explorer.json`.
* `dumpdata explorer.query > explorer.json` – saves the explorer queries, to update that fixture.
* `search_index -f --rebuild` – rebuilds the Elasticsearch index of the list pages (also done at start-up when `DJANGO_INDEX_CONTENT=yes`).
* `collectstatic --noinput` – copies the static files to the static volume (done at build time, and at start-up when `DJANGO_COLLECT_STATIC=yes`).
* `createsuperuser` – creates an administrator.
* `check --deploy` – checks the production settings.

## Scripts in the repository

* `test/run-tests.sh <test image>` – flake8, black and the test suite in the test image, with an Elasticsearch; writes `test-reports/coverage.xml` and `test-reports/tests/junit.xml`. Used by Jenkins.
* `test/smoke.sh <image>` – starts the image like production (non-root, read-only, PostgreSQL, web and cron) and checks that it serves. Used by Jenkins.
* `docker/create_views.sql` – the database views the reports are built on. Run with `psql` after changing them.
* `docker/update_report_queries.sql` – the SQL of the saved reports matching those views. Run after `create_views.sql`; every statement must report `UPDATE 1`.
* `docker/harden_explorer_role.sql` – limits the read-only `explorer` database role to what the reports need. Run as the database owner after the two scripts above, and after a migration that adds a table a report reads.
