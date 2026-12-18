Changelog
=========

* In case of major changes, an email should be sent to all users with the modifications.

4.3.4 (2026-12-18)
------------------
* The image runs as uid/gid 10001.
  [dianaboiangiu]

4.3.3 (2026-12-17)
------------------
* SAST (Mend) rescan fixes: no hidden inputs (the delete confirmation is the
  submit button; the relation edit forms take the product / requirement /
  data from the edited relation, never from the POST); every notification
  email goes through insitu/mail.py (single-line subject, valid recipients
  only, feedback without control characters); rate limit scope names
  [dianaboiangiu]

4.3.2 (2026-12-16)
------------------
* Remove comment from list_style.html
  [dianaboiangiu]

4.3.1 (2026-12-16)
------------------
* SonarQube: the DataTables files, the list page style and the requirement
  form fields are shared templates; the list tables share their setup
  (list_filters.js); one export function for the data providers list;
  includes() instead of indexOf(); const / let and arrow functions in the
  list scripts; no aria-hidden on the report SQL field
  [dianaboiangiu]

4.3.0 (2026-12-16)
------------------
* Bootstrap 5.3 instead of Bootstrap 3 (no longer supported): templates,
  navigation bar, forms (django-bootstrap5), Bootstrap Icons, DataTables 1.13
  with Buttons 2.4, bootstrap-datepicker 1.10; the CIS2 colours are set in
  css/cis2-theme.css
* Remove the unused Underscore.js 1.8.3 file
* Fix the name of the Excel file of a requirement's data (it was named and
  titled as the products one)
* The transfer ownership and change name addresses answer 405 instead of 500
  to a GET
* SonarQube: split the requirements / data / providers table of the
  standard report into smaller functions (same output); label the hidden
  SQL field of the report page
* Web scan (Tenable WAS) fixes: jQuery 3.7.1 everywhere (the report pages
  used 2.1.4), jQuery UI 1.14.1, Bootstrap 3.4.1 (with the CIS2 colours),
  pdfmake 0.2 (the old one bundled lodash 3.1.0); remove the Flash export
  button script
* The list data endpoints answer 400 instead of 500 to invalid paging values
* Pages are sent with "Cache-Control: no-store" and a Permissions-Policy
  header
* The CSRF cookie is HttpOnly (the scripts read the token from the page);
  Matomo cookies are Secure
  [dianaboiangiu]

4.2.3 (2026-12-15)
------------------
* Send the CIS2 password reset email (plain text) instead of Django's default
* Fix the "Add EU 27 countries" button of the data provider network forms
* Use a random key instead of a fixed one when running locally with DEBUG and
  no SECRET_KEY
* SonarQube clean-up: shared form fields and EU 27 script, unused variables,
  URL name constants, simpler list sorting code
* Faster country and standard reports (4 to 6 times fewer database queries,
  same content); requirements with the same name are listed by id
* Accessibility: labels connected to their fields, table headers, a keyboard
  usable "back to top" link; fix the feedback label of the workflow forms and
  the "Add EU 27 countries" button being a text field
  [dianaboiangiu]

4.2.2 (2026-12-14)
------------------
* Fix the start-up and the cron jobs failing where processes may not start: Django no longer runs `git log` through /bin/sh to
  build the version of django-cryptography
  [dianaboiangiu]

4.2.1 (2026-12-11)
------------------
* Fix the reports breaking after a restart with DJANGO_MIGRATE=yes: the
  explorer fixture loaded at start-up now has the new report SQL
* Fix the start-up wait for the database when Kubernetes sets POSTGRES_PORT
  to a service address (tcp://...)
* Stop docker/harden_explorer_role.sql when the explorer role is the
  application's own database user
  [dianaboiangiu]

4.2.0 (2026-12-11)
------------------
* Add forced password changes: users can be required to choose a new password
  at their next login (management command `require_password_change` or the
  users admin)
* Remove Elasticsearch: the list pages read from the database. Filters no
  longer match records through removed links, and the lists are always up to
  date
* Search the lists by "contains" also on acronyms and native names
* Remove the service migration banner (SHOW_MIGRATION_BANNER)
* Run the tests only in Jenkins (remove the GitHub Actions workflow)
* Serve the report and manage page libraries from the static files instead of
  CDNs (no more CDN hosts in the Content-Security-Policy)
* Fix the data and data provider lists not restoring the component and
  country filters when coming back to the page
* Fix names with special characters in the export titles and file names
* Log the errors of the product and picklist imports
  [dianaboiangiu]

4.1.0 (2026-12-10)
------------------
* Upgrade to Python 3.15 and Django 6.1, update all dependencies
* Replace uWSGI with gunicorn and Raven with the Sentry browser SDK
* Improve the performance of the pivot reports and correct their counts
* Build the image on Docker Hardened Images, running as a non-root user
* Add the Jenkins pipeline: tests, smoke test, image scan, release on tags
* Security improvements: permissions, escaping, Content-Security-Policy,
  rate limiting on login and password reset, safer PDF and Excel exports
* Add a read-only database role script for the reports
  (docker/harden_explorer_role.sql)
* Fix the pivot report bookmark link and the Excel download of reports
  [dianaboiangiu]

4.0.10 (2026-11-16)
-------------------
* Update the data source sentence in the country report introduction
  [dianaboiangiu]

4.0.9 (2026-07-01)
------------------
* Display empty selection in Copernicus service product field by default
  [dianaboiangiu]

4.0.8 (2026-07-01)
------------------
* Update product area placeholder
  [dianaboiangiu]

4.0.7 (2026-06-11)
------------------
* Add placeholder texts in forms
  [dianaboiangiu]

4.0.6 (2026-05-27)
------------------
* Update bananer text
  [dianaboiangiu]

4.0.5 (2026-05-18)
------------------
* Show migration banner on all pages
  [dianaboiangiu]

4.0.4 (2026-05-18)
------------------
* Add migration banner
  [dianaboiangiu]

4.0.3 (2026-05-15)
------------------
* Merge production changes into development
  [dianaboiangiu]

4.0.2 (2026-04-21)
------------------
* Upgrade Django
  [dianboiangiu]

4.0.1 (2026-03-06)
-----------------
* Fix Mark as ready Data check
  [dianaboiangiu]

4.0.0 (2026-03-05)
-----------------
* Upgrade python
* Upgrade Django packages
* Upgrade Elasticsearch
  [dianaboiangiu]

3.0.10 (2026-05-18)
-------------------
* Show migration banner on all pages
[dianaboiangiu]

3.0.9 (2026-05-18)
------------------
* Add migration banner
[dianaboiangiu]

3.0.8 (2026-05-05)
------------------
* Fix permissions on related objects
[dianaboiangiu]

3.0.7 (2026-04-21)
------------------
* Fix permissions check for Mark as Ready
[dianaboiangiu]

3.0.6 (2025-12-09)
------------------
* Remove state from link objects
* Allow relation editing in all main objects states
* Rename requirement and data note to description
[dianaboiangiu]

3.0.5 (2025-12-08)
------------------
* Allow all users to request changes to Requirement/Data/Data Providers
* Make feedback field in request changes mandatory
[dianaboiangiu]

3.0.4 (2025-11-13)
------------------
* Add Owner/Created by columns on Entries State Report
* Removal of contact person field
[dianaboiangiu]

3.0.3 (2025-07-28)
------------------
[dianaboiangiu]
* Fix data providers listing export columns

3.0.2 (2025-07-28)
------------------
[dianaboiangiu]
* Improve providers duplicates detection by excluding potential duplicates with different EDMO codes

3.0.1 (2025-07-14)
------------------
[dianaboiangiu]
* Add script for settings native name for English-speaking providers
* Fix bug in data providers api

3.0.0 (2025-06-30)
------------------
[dianaboiangiu]
* Release version 3.0.0

2.11.23 (2025-06-26)
--------------------
[dianaboiangiu]
* Add country filter in Data Providers listing

2.11.22 (2025-04-11)
--------------------
* Fix filters in data listing page
[dianaboiangiu]

2.11.21 (2025-03-14)
--------------------
* Changes to the provider/list/json/ endpoint: Add member's network's Services/Components to the member's list for all data providers
[dianaboiangiu]

2.11.20 (2025-03-10)
--------------------
* Fix provider/list/json/ endpoint format
[dianaboiangiu]

2.11.19 (2025-03-07)
--------------------
* Changes to the provider/list/json/ endpoint: Aggregate Services/Components from member networks into the member's Services/Components list for members without data that has connections to requirements.
[dianaboiangiu]

2.11.18 (2025-02-17)
--------------------
* Added Netherlands to EUMETNET drop-down option
* Added UID in the listing/detail pages
* Added country flags on the network detail pages
* Fixed Dockerimage
[dianaboiangiu]

2.11.17 (2024-12-05)
--------------------
* Fix style for sitemap.xml
[dianaboiangiu]

2.11.16 (2024-12-05)
--------------------
* Add sitemap.xml and robots.txt
[dianaboiangiu]

2.11.15 (2024-12-04)
--------------------
* Change format of components on /provider/list/json
[dianaboiangiu]

2.11.14 (2024-12-03)
--------------------
* Change format of services and components on /provider/list/json
[dianaboiangiu]

2.11.13 (2024-12-03)
--------------------
* Fix flake8
[dianaboiangiu]

2.11.12 (2024-12-02)
--------------------
* Add copernicus services and components on /provider/list/json/
[dianaboiangiu]

2.11.11 (2024-11-22)
--------------------
* Add UID to data provider listing
[dianaboiangiu]

2.11.10(2024-11-06)
-------------------
* Add a new report to generate UID, name, state, last updated value and url for all entries
[dianaboiangiu]

2.11.9 (2024-11-05)
-------------------
* Add status, essential variables to requirements listing
* Add status to data listing
* Add product UID to Pivot reports #8 and #14
* Add data provider UID to Pivot report #5
  [dianaboiangiu]

2.11.8 (2024-10-24)
-------------------
* Fix requirements listing display
  [dianaboiangiu]

2.11.7 (2024-10-21)
-------------------
* Remove data providers contact information for unauthenticated users
  [dianaboiangiu]

2.11.6 (2024-10-18)
-------------------
* Refactor reports
  [dianaboiangiu]

2.11.5 (2024-10-16)
-------------------
* Add entries count report
  [dianaboiangiu]

2.11.4 (2024-10-15)
-------------------
* Improve reports listing
  [dianaboiangiu]

2.11.3 (2024-09-18)
-------------------
* Data providers listing - Add native name as a searching field
  [dianaboiangiu]

2.11.2 (2024-09-13)
-------------------
* Add Services/Components filters to User Actions report
  [dianaboiangiu]

2.11.1 (2024-09-12)
-------------------
* Set separate DB connection for explorer package
  [dianaboiangiu]

2.11.0 (2024-09-09)
-------------------
* Remove Use cases feature
* Limit fields in Special Report 1
* Upgrade packages with warnings
  [dianaboiangiu]

2.10.20 (2024-08-01)
--------------------
* Improve detecting duplicates
* For data providers without requirement group, list their network's requirement groups
  [dianaboiangiu]

2.10.19 (2024-07-29)
--------------------
* Add created on, last updated on fields on the detail pages of all objects
  [dianaboiangiu]

2.10.18 (2024-07-29)
--------------------
* Add report for user actions
  [dianaboiangiu]

2.10.17 (2024-07-25)
--------------------
* Add report for detecting duplicated data providers
* Fix bug in data listing filters
  [dianaboiangiu]

2.10.16 (2024-07-22)
--------------------
* Add flag icons for countries
  [dianaboiangiu]

2.10.15 (2024-05-24)
--------------------
* Add website to data provider list endpoint
* Update User Manual
  [dianaboiangiu]

2.10.14 (2024-05-15)
--------------------
* Added provider type in data provider list api
 [dianaboiangiu]

2.10.13 (2024-05-10)
--------------------
* Added requirement groups to /provider/list/json/
 [dianboiangiu]

2.10.12 (2024-04-24)
--------------------
* Improve endpoint
  [dianaboiangiu]

2.10.11 (2024-04-24)
-------------------
* Add data provider listing endpoint
  [dianaboiangiu]

2.10.10 (2024-04-16)
-------------------
* Add group permission to edit data/data providers
  [dianaboiangiu]

2.10.9 (2024-04-15)
-------------------
* Add country memberships to data provider network report
* Update EU filter on data providers
  [dianaboiangiu]

2.10.8 (2024-04-04)
-------------------
* Improve Component description in Help page
  [dianaboiangiu]

2.10.7 (2024-04-04)
-------------------
* Fix component admin view
  [dianaboiangiu]

2.10.6 (2024-04-04)
-------------------
* Modify component/entrusted entity structure
  [dianaboiangiu]

2.10.5 (2024-03-27)
-------------------
* Show all networks/research infrastructures in data provider network report
  [dianaboiangiu]

2.10.4 (2024-03-26)
-------------------
* Add copernicus_service_product field to Data
  [dianaboiangiu]

2.10.3 (2024-03-20)
-------------------
* Fix typo in data provider network report
  [dianaboiangiu]

2.10.2 (2024-03-19)
-------------------
* Fix sentry issues
* Fix data providers network report corner case
  [dianaboiangiu]

2.10.1 (2024-03-18)
-------------------
* Fix sentry issues
* Modify data provider network report
  [dianaboiangiu]

2.10.0 (2024-03-05)
---------------------
* Remove essential variable from data
  [dianaboiangiu]

2.9.19 (2024-03-04)
-------------------
* Add essential variables to requirements
* Extend list of networks used in data provider network report
  [dianaboiangiu]

2.9.18 (2024-02-22)
-------------------
* Extend country code
  [dianaboiangiu]

2.9.17 (2024-02-16)
-------------------
* Fix select in usecases and set pagination number
  [dianaboiangiu]

2.9.16 (2024-01-30)
-------------------
* Fix docker-entrypoint.sh
  [dianaboiangiu]

2.9.15 (2024-01-30)
-------------------
* Add new fields to data provider report
* Add database host to env
* Upgrade database version
  [dianaboiangiu]

2.9.14 (2024-01-18)
-------------------
* Prepare Releases (Deliveries) for production deploy
  [dianaboiangiu]

2.9.13 (2024-01-17)
-------------------
* Fix data provider details not showing
* Add Deliveries in About page
  [dianaboiangiu]

2.9.12 (2023-12-20)
-------------------
* Add thumbnails for the use case images
* Include themes/components/service/country in use cases listing
* Update packages
  [dianaboiangiu]

2.9.11 (2023-12-20)
-------------------
* Fix images in docs
* Add component/service/entrusted entity to help
* Index _deleted field
* Exclude unused components from Standard Report
  [dianaboiangiu]

2.9.10 (2023-12-19)
-------------------
* Optimize queries
* Updates to Usecases
  [dianaboiangiu]

2.9.9 (2023-12-12)
------------------
* Add report for data provider statistics
  [diaanboiangiu]

2.9.8 (2023-11-29)
------------------
* Fix uwsgi timeout

2.9.7 (2023-11-27)
------------------
* Fix export in listing pages
* Add query params to listing filters

2.9.6 (2023-11-27)
------------------


2.9.5 (2023-10-20)
------------------
* add new report

2.9.4 (2023-10-17)
------------------
* Fix listing for Use cases

2.9.3 (2023-10-17)
------------------
* Improvements for use cases

2.9.2 (2023-10-17)
------------------
* Fix use cases

2.9.1 (2023-09-29)
------------------
* Add product group to report #9

2.9.0 (2023-09-28)
------------------
* upgrade Django 2.0 to Django 3.2
* add use case feature

2.8.3 (2023-07-13)
------------------
* Add introduction for Country Report

2.8.2 (2023-04-18)
------------------
* Improve Country Report

2.8.1 (2023-04-11)
------------------
* Improve Country Report

2.8.0 (2023-04-07)
------------------
* Release version 2.8.0

2.7.9 (2023-03-27)
------------------
* Fix small bug

2.7.8 (2023-03-27)
------------------
* Improve webscore

2.7.7 (2023-01-11)
------------------
* Remove Land use/Land cover from Country Report

2.7.6 (2023-01-11)
------------------
* Change order of report display in reports listing

2.7.5 (2023-01-11)
------------------
* Add acronym search for Data Provider listing
* Add ID to Requirement listing and search
* Add created/updated in admin
* Add team model to admin and inline teammates to user
* Add countries to Data Provider admin
* Add Country Report
* Styling updates

2.7.4 (2022-12-16)
------------------
* Exclude user id from `/user/records/` url

2.7.3 (2022-11-28)
------------------
* Add  `Target note` to `user_actions_log` export

2.7.2 (2022-11-28)
------------------
* Add set up password for new users
* Add UI for ownership transfer
* Add `target_note` to LoggedAction model
* Add `native_name` to DataProvider model
* Make `owner_history` field blank
* Improve interface for Management page
* Add anchor links to Help page
* Add links to footer and nav images

2.7.1 (2022-11-09)
------------------
* Add missing explorer queries to fixtures

2.7.0 (2022-11-02)
------------------
* Update version to match the report version

2.6.6 (2022-11-01)
------------------
* Update for report

2.6.5 (2022-10-19)
------------------
* Modify field length for LoggedActions

2.6.4 (2022-10-04)
------------------
* Improve report 7
* Update interface

2.6.3 (2022-09-22)
------------------
* Make changes to interface
* Add name in user logging extraction

2.6.2 (2022-06-23)
------------------
* Improve user logging

2.6.1 (2022-06-23)
------------------
* Add access for users log files

2.6.0 (2021-12-17)
------------------
* Add read-only access for unauthenticated users

2.5.0 (2021-10-01)
------------------
* Suport users

2.4.7 (2021-09-29)
------------------
* Fix display issue in export excel/pdf in Requirement listing
  [dianaboiangiu]

2.4.6 (2021-06-24)
------------------
* Add duplicate provider links to another data command
  [dianaboiangiu]

2.4.5 (2021-06-15)
------------------
* Bump Django to 2.2.24
  [dianaboiangiu]

2.4.4 (2021-04-27)
------------------
* Add object level permissions for user
  [dianaboiangiu]

2.4.3 (2021-04-20)
------------------
* Consider all Global Land's products in Standard Report
  [dianaboiangiu]

2.4.2 (2021-04-02)
------------------
* Fix sentry errors
  [dianaboiangiu]

2.4.1 (2021-04-01)
------------------
* Add clear feedback button option
* Add Changelog table for better handling the releases
  [dianaboiangiu]

2.4.0 (2021-03-30)
------------------
* Add validation states description in Help page
* Add information about the filtering done on the objects in Reports
  [dianaboiangiu]

2.3.35 (2021-03-23)
-------------------
* Add help links for edmo and provider roles
  [dianaboiangiu]

2.3.34 (2021-03-23)
-------------------
* Updates to the Help section
  [dianaboiangiu]

2.3.33 (2021-03-22)
-------------------
* Add fields: is network, provider role to Report 7
  [dianaboiangiu]

2.3.32 (2021-03-19)
-------------------
* Add Status field to Requirement
  [dianaboiangiu]

2.3.30 (2021-03-12)
-------------------
* Comment extra field in model
  [dianaboiangiu]

2.3.29 (2021-03-12)
-------------------
* Fix report 8 scale display in excel
  [dianaboiangiu]

2.3.28 (2021-03-09)
-------------------
* Add contact details for data provider networks
* Add owner history for all objects
  [dianaboiangiu]

2.3.27 (2021-03-01)
-------------------
* Add the new field EDMO to data providers
* Fix misleading help url
* Update script for importing data providers
  [dianaboiangiu]

2.3.26 (2021-02-26)
-------------------
* Add provider role to Standard Report
  [dianaboiangiu]

2.3.25 (2021-02-24)
-------------------
* Add the other services to Standard Report
  [dianaboiangiu]

2.3.24 (2021-02-15)
-------------------
* Return Standard Report to showing links to other components
  [dianaboiangiu]

2.3.23 (2021-02-03)
-------------------
* Add state transition Valid -> Draft
* Show only objects in vertical relation to the Component in Standard Report
* Sort objects alphabetically in Standard Report
  [dianaboiangiu]

2.3.22 (2021-01-22)
-------------------
* Remove component from the component's names
  [dianaboiangiu]

2.3.21 (2021-01-22)
-------------------
* Merge cells in PDF Standard Report
* Fix duplicates in Standard Report
  [dianaboiangiu]

2.3.20 (2021-01-19)
-------------------
* Change data statistics button naming to "Generate"
  [dianaboiangiu]

2.3.19 (2021-01-19)
-------------------
* Fix data statistics extraction last/first day
  [dianaboiangiu]

2.3.18 (2021-01-18)
-------------------
* Add data statistics extraction for manager users
  [dianaboiangiu]

2.3.17 (2021-01-15)
-------------------
* Fix introduction text display in Standard Report
  [dianaboiangiu]

2.3.16 (2021-01-13)
-------------------
* Update the User Manual with the latest changes
  [dianaboiangiu]

2.3.15 (2021-01-04)
-------------------
* Add introduction text to Standard Report
  [dianaboiangiu]

2.3.14 (2020-12-22)
-------------------
* Extend product acronym length
  [dianaboiangiu]

2.3.13 (2020-12-21)
-------------------
* Filter components and services in Standard Report
* Allow only breakthrough in standard report
  [dianaboiangiu]

2.3.12 (2020-12-18)
-------------------
* Allow note to differentiate between requirements
  [dianaboiangiu]

2.3.11 (2020-12-18)
-------------------
* Implement standard report feedback
* Fix vertical resolution display
* Add component filter to Data list page
* Add component filtering to Data Providers list page
  [dianaboiangiu]

2.3.10 (2020-12-04)
------------------
* Add Standard Report (Excel and PDF)
  [dianaboiangiu]

2.3.9 (2020-11-26)
------------------
* Transfer objects by file command
  [dianaboiangiu]

2.3.8 (2020-11-20)
------------------
* Fix typo
  [dianaboiangiu]

2.3.7 (2020-11-20)
------------------
* Fix display of Product - Requirement relations
  [dianaboiangiu]

2.3.6 (2020-11-20)
------------------
* Add Component filter on requirements
  [arielpontes]

2.3.5 (2020-11-10)
------------------
* Add account ownership transfer command
* Fix report 2 missing Product
  [dianaboiangiu]

2.3.4 (2020-11-09)
------------------
* Allow N/A and TBD values in Scale field
  [dianaboiangiu]

2.3.3 (2020-11-09)
------------------
* Fix 500 Error on Requirement change state
  [dianaboiangiu]

2.3.2 (2020-11-06)
-------------------
* Fix 500 Error on Requirement change state
* Add scale restrictions
  [dianaboiangiu]

2.3.1 (2020-10-30)
-------------------
* Add restriction on new field Scale
* Add product group on Report 8
  [dianaboiangiu]

2.3.0 (2020-10-02)
-------------------
* Add scale field to Requirement
  [dianaboiangiu]

2.2.12 (2020-07-29)
-------------------
* Fix email sender in password reset
  [dianaboiangiu]

2.2.11 (2020-06-26)
-------------------
* Fix Entrusted Entity per Component statistics Report - The requirements were counted multiple times if they appeared in 2 or more products - this is now fixed
* Fix product-requirement link Report - include requirements which do not have a link to data
  [dianaboiangiu]

2.2.10 (2020-06-05)
-------------------
* Implement Forgot your password functionality
  [dianaboiangiu]

2.2.9 (2020-06-03)
-----------------
* Fix database view on data provider
  [dianaboiangiu]

2.2.8 (2020-05-29)
-----------------
* Include a feedback field for Changes requested status
  [dianaboiangiu]

2.2.7 (2020-05-22)
-----------------
* Add data provider network name/data provider network countries to report 7
* Show all data providers in the report
  [dianaboiangiu]

2.2.6 (2020-05-11)
-----------------
* Fix state changing buttons on data detail page
  [dianaboiangiu]

2.2.5 (2020-05-07)
-----------------
* Optimize excel generating commands for special reports
  [dianaboiangiu]

2.2.4 (2020-05-07)
------------------
* Update report 7 to handle more data extraction between data/data provider/countries/services
  [dianaboiangiu]

2.2.3 (2020-03-09)
------------------
* Extend product name length
  [dianaboiangiu]

2.2.2 (2020-03-09)
------------------
* Correct report field names to include [Object] [Name of field]
* Rename ProductStatus to Status
* Add back buttons from detail pages to the listing of those objects
  [dianaboiangiu]

2.2.1 (2020-02-28)
------------------
* Remove None values from Reports
* Change Report 8 name to "Products - Requirements - Dataset - Data Providers link"
* Added Data Area to report "Requirement Areas"
* Removed table barcharts from pivot reports
* Removed counter from pivot reports
* Fix product count for Report Entrusted Entity component statistics
* Add links directing to help page on detail's pages for picklist values
* Add optional status field for Data, with same values as product
* Add owner field to requirement (used for the entity that created the requirement)/Change all references to the user who created the object to "author"
* Add PicklistEditor user role (the user who has this role can access a filtered version of the administration panel for adding/editing the picklists)
  [dianaboiangiu]

2.2.0 (2020-02-24)
-----------------
* Add Filtering based on Products for Requirement's list
* Add Filtering based on Requirements for Data's list
* Add user role "ProductEditor" for adding/editing products
  [dianaboiangiu]

2.1.7 (2019-11-25)
-----------------
* Add PDF download for Online Help section
  [dianaboiangiu]

2.1.6 (2019-11-01)
-----------------
* Add PDF Download for User Manual
* Fix borders in PDF Reports
* Fix Special reports download
  [dianaboiangiu]

2.1.5 (2019-10-25)
-----------------
* Finalize setup for EEA Sentry
  [dianaboiangiu]

2.1.4 (2019-10-24)
-----------------
* Upgrade raven package for Sentry support
  [dianaboiangiu]

2.1.3 (2019-10-24)
-----------------
* Move CIS2 to new Sentry
  [dianaboiangiu]

2.1.2 (2019-09-26)
-----------------
* Fix product description display
  [dianaboiangiu]

2.1.1 (2019-09-17)
------------------
* Show Records added by user on User page (click "Hello user")
* Show logging details in Homepage
* Show application statistics on About page
* Show recent incidents in About page
* Bug fix
  [dianaboiangiu]

2.1.0 (2019-09-17)
------------------
* Show Records added by user on User page (click "Hello user")
* Show logging details in Homepage
* Show application statistics on About page
* Show recent incidents in About page
  [dianaboiangiu]

2.0.1 (2019-07-05)
-----------------
* Use official name in User Manual
  [catalinjitea]

2.0.0 (2019-06-27)
------------------
* Migrate to version 2.0.0
* Update User Manual
  [dianaboiangiu]

1.5.22 (2019-05-29)
------------------
* Fix dataprovider issue on Report 8
  [dianaboiangiu]

1.5.21 (2019-05-27)
------------------
* Add 2 special reports
  [dianaboiangiu]

1.5.20 (2019-05-09)
------------------
* Fix excel download error
  [dianaboiangiu]

1.5.19 (2019-05-07)
------------------
* Set case insensitive ordering in reports
* Add count of products on Report 4
* Add notes for product and requirement on Report 1
* Remove the unusefull aggregator functions from the pivot
* Separate threshold, breakthrough and goal in reports
* Style column names in browser
* Limit the drag and drop pivot function to only the area near the field list
* Add missing attributes to reports: requirement note(report1, report 8), service and components (report 3), data name (report 7)
  [dianaboiangiu]

1.5.18 (2019-04-02)
------------------
* Fix links between data in reports
  [dianaboiangiu]

1.5.17 (2019-03-19)
------------------
* Change data note to data note link on Report 8
* Report 8 - bring all objects
  [dianaboiangiu]

1.5.16 (2019-03-14)
------------------
* Add data note to Report 8
* Add loading animation while pivot loads
* Upgrade Elasticsearch to 6.6.1
  [dianaboiangiu]

1.5.15 (2019-02-15)
-------------------
* Remove preview from reports detail page
* Modify report 8 to add all fields for requirement and data
  [dianaboiangiu]

1.5.14 (2019-01-21)
------------------
* Add read-only user account type
* Remove logging for get actions
* On changes requested status e-mail is sent to object owner.
  [dianaboiangiu]

1.5.13 (2018-12-07)
------------------
* Use different function for Internet Explorer reports export
  [dianaboiangiu]

1.5.12 (2018-12-06)
------------------
* Make logging persistent
* Hide valid button for teammates
* Fix report export for Firefox, Edge and Internet Explorer
  [dianaboiangiu]

1.5.11 (2018-11-21)
------------------
* Fix links between products and requirements
  [dianaboiangiu]

1.5.10 (2018-11-09)
------------------
* Extend acronym length on products
  [dianaboiangiu]

1.5.9 (2018-11-02)
------------------
* Add new reports
* Fix pivot excel download issue
* Fix Data in ready Data provider link (Data provider should be linked to Data only when Data is in draft status)
* Resolve ready to valid issue
  [dianaboiangiu]

1.5.8 (2018-10-08)
------------------
  * Fix style on about page
  [dianaboiangiu]

1.5.7 (2018-10-08)
------------------
  * Add debug toolbar option for staging
  [dianaboiangiu]

1.5.6 (2018-10-05)
------------------
  * Fix homepage latest changes text
  [dianaboiangiu]

1.5.5 (2018-10-02)
------------------
  * Update explorer queries for better format
  * Add latest changes to homepage
  * Fix javascript sentry error on data detail page
  [dianaboiangiu]

1.5.4 (2018-09-26)
------------------
  * Add excel export from pivot table
  * Update UserManual
  [dianaboiangiu]

1.5.3 (2018-09-24)
------------------
  * Fix reports detail 500 error.
  [dianaboiangiu]

1.5.2 (2018-09-24)
------------------
  * Fix detail page table errors
  [dianaboiangiu]

1.5.1 (2018-09-20)
------------------
  * Update User Manual with Report generation and new Edit teammates system
  * Show/hide PDF/Excel/HTML buttons accordingly
  * Move Download Excel button at the bottom of the page
  [dianaboiangiu]

1.5.0 (2018-09-13)
------------------
* Add email acceptance step for teammates.
  [dianaboiangiu]

1.4.0 (2018-09-11)
------------------
* Export Pivot table as PDF.
  [dianaboiangiu]

1.3.2 (2018-08-28)
------------------
* Fix title escape in detail pages.
  [dianaboiangiu]

1.3.1 (2018-08-22)
------------------
* Re-enable django module
  [nico4]

1.3.0 (2018-08-06)
------------------

* Add user manual (accesible in the Help section), generated automatically with Sphinx.
  [nico4]

1.2.6 - 1.2.11 - (2018-08-06)
------------------

* Fixes
* Allow regular users to download report excel

1.2.5 - (2018-08-01)
-------------------

* Disable django  module temporarily
  [dianaboiangiu]

1.2.4 - (2018-07-31)
-------------------

* Add csrf trusted origin
  [dianaboiangiu]

1.2.3 - (2018-07-31)
-------------------

* Upgrade from ElasticSearch 5.4 to 6.3
  [dianaboiangiu]

1.2.2 - (2018-07-19)
-------------------

* Fix pivot HTML download for Internet Explorer and Firefox browsers.
  [dianaboiangiu]

1.2.1 - (2018-07-18)
-------------------

* Add reports generation with excel download
* Add pivot tables with html download
  [dianaboiangiu]

1.2.0 - (2018-07-17)
--------------------

* Add uswgi
  [nico4]

1.1.8 - (2018-07-11)
-------------------

* Fix Is Network filter on Data Provider listing
* Set margin for Edit members button
* Don't show "Showing 1 to 2 of 2 entries"(table info) for less than 10 rows
* Exclude note from requirement duplicity check
* Fix links editing
  [dianaboiangiu]

1.1.7 - (2018-06-19)
------------------

* Add about page
* Add changelog
  [dianaboiangiu]

1.1.6 - (2018-06-05)
------------------

* Reindex all objects at products imports
  [dianaboiangiu]

1.1.5 - (2018-06-05)
------------------

* Fix large products import timeout
  [dianaboiangiu]

1.1.4 - (2018-05-16)
------------------

* Use safe js o title variables
  [dianaboiangiu]

1.1.3 - (2018-04-26)
------------------

* Add cancel buttons on all add forms
  [dianaboiangiu]

1.1.2 - (2018-04-24)
------------------

* Replace EmailField with CharField for Data Provider
  [catalinjitea]

1.1.1 - (2018-04-24)
------------------

* Fix url validation error for Data Provider
* Fix requirement edit validation error
  [catalinjitea]

1.1.0 - (2018-04-12)
------------------

* Add workflow for Data/Data Provider
  [dianaboiangiu]

1.0.7 - (2018-04-10)
------------------

* Fix excel corrupt file
  [dianaboiangiu]

1.0.6 - (2018-04-04)
------------------

* Add data clone
  [dianaboiangiu]

1.0.5 - (2018-03-29)
------------------

* Solve integrity error generated by imports
  [dianaboiangiu]

1.0.4 - (2018-03-29)
------------------

* Fix requirement detail exports
  [dianaboiangiu]

1.0.3 - (2018-03-26)
------------------

* Fix validation states on requirement page
  [dianaboiangiu]

1.0.2 - (2018-03-21)
------------------

* Add user teammates
  [dianaboiangiu]

1.0.1 - (2018-03-16)
-----------------------

* Fix worker timeout
  [dianaboiangiu]

1.0.0 - (2018-03-12)
------------------

* Initial release
  [dianaboiangiu]
