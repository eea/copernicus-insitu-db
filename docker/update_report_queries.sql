-- Report queries matching docker/create_views.sql.
-- Apply after create_views.sql. Each statement must report UPDATE 1;
-- UPDATE 0 means the report id/title differ from the ones this script was written for.

-- Products  - Requirements link
UPDATE explorer_query SET sql = $report$SELECT p.product_copernicus_service AS "Service name",
       p.product_component AS "Component name",
       p.product_group AS "Product group",
       p.product_id AS "Product UID",
       p.product_name AS "Product name",
       p.product_note AS"Product note",
       r.requirement_id AS "Requirement UID",
       r.requirement_name AS "Requirement name",
       r.requirement_description AS "Requirement description",
r.requirement_dissemination AS "Requirement dissemination",
       r.requirement_quality_control_procedure AS "Requirement Quality Control Procedure",
       r.requirement_group AS "Requirement group",
       r.requirement_uncertainty_threshold AS "Requirement Uncertainty Breakthrough",
       r.requirement_uncertainty_breakthrough AS "Requirement Uncertainty Threshold",
       r.requirement_uncertainty_goal AS "Requirement Uncertainty Goal",
       r.requirement_update_frequency_threshold AS "Requirement Update Frequency Threshold",
       r.requirement_update_frequency_breakthrough AS "Requirement Update Frequency Breakthrough",
       r.requirement_update_frequency_goal AS "Requirement Update Frequency Goal",
       r.requirement_horizontal_resolution_threshold AS "Requirement Horizontal Resolution Threshold",
       r.requirement_horizontal_resolution_breakthrough AS "Requirement Horizontal Resolution Breakthrough",
       r.requirement_horizontal_resolution_goal AS "Requirement Horizontal Resolution Goal",
       r.requirement_vertical_resolution_threshold AS "Requirement Vertical Resolution Threshold",
       r.requirement_vertical_resolution_breakthrough AS "Requirement Vertical Resolution Breakthrough",
       r.requirement_vertical_resolution_goal AS "Requirement Vertical Resolution Goal",
       r.requirement_timeliness_threshold AS "Requirement Timeliness Threshold",
       r.requirement_timeliness_breakthrough AS "Requirement Timeliness Breakthrough",
       r.requirement_timeliness_goal AS "Requirement Timeliness Goal",
       r.requirement_scale_threshold AS "Requirement Scale Threshold",
       r.requirement_scale_breakthrough AS "Requirement Scale Breakthrough",
       r.requirement_scale_goal AS "Requirement Scale Goal",
       r.requirement_state AS "Requirement state",
       r.requirement_author AS "Requirement author",
       r.requirement_owner AS "Requirement owner",
       rev.requirement_essential_variable AS "Requirement essential variables",
       pr.productrequirement_level_of_definition AS "Product requirement link Level of definition",
       pr.product_relevance AS "Product requirement link Relevance",
       pr.productrequirement_criticality AS " Product requirement link Criticality",
       pr.productrequirement_note AS "Product requirement link note",
       prb.productrequirement_barrier AS "Product requirement link Barrier",
       coalesce(dr.datarequirement_level_of_compliance, '') AS "Data requirement link Level of Compliance"
FROM insitu_product_view p
LEFT OUTER JOIN insitu_productrequirement_view pr ON p.product_id = pr.productrequirement_product_id
LEFT OUTER JOIN insitu_productrequirement_barrier_view prb ON prb.productrequirement_id = pr.productrequirement_id
LEFT OUTER JOIN insitu_requirement_view r ON r.requirement_id = pr.productrequirement_requirement_id
LEFT OUTER JOIN insitu_requirement_essentialvariable_view rev ON rev.requirement_id = r.requirement_id
LEFT OUTER JOIN insitu_datarequirement_view dr ON r.requirement_id = dr.datarequirement_requirement_id
WHERE r.requirement_id is not null
ORDER BY UPPER(p.product_copernicus_service);$report$
WHERE id = 1 AND title = $title$Products  - Requirements link$title$;

-- Data providers per countries
UPDATE explorer_query SET sql = $report$WITH data_details AS (
  SELECT d.data_id,
         d.data_area,
         d.data_policy,
         string_agg(DISTINCT dgc.data_geographical_coverage, ', ') AS data_geographical_coverage
  FROM insitu_data_view d
  LEFT OUTER JOIN insitu_data_geographicalcoverage_view dgc ON dgc.data_id = d.data_id
  GROUP BY d.data_id, d.data_area, d.data_policy
),
provider_data AS (
  SELECT DISTINCT dpd.product_component,
                  dpd.product_copernicus_service,
                  dpd.requirement_group,
                  dpd.data_id,
                  dpd.data_name,
                  dpd.dataproviderrelation_role,
                  dpd.dataproviderrelation_provider_id
  FROM insitu_dataprovider_product_direct_view dpd
)
SELECT dp.data_provider_id AS "Data provider UID",
       dp.data_provider_name AS "Data provider name",
       coalesce(dp.data_provider_type, '') AS "Data provider Provider type",
       dp.data_provider_country AS "Data provider country",
       dp.data_provider_is_network AS "Data provider Network flag",
       coalesce(dp.data_provider_network_name, '') AS "Data provider network name",
       coalesce(dp.data_provider_network_country, '') AS "Data provider network country",
       coalesce(pd.product_component, '') AS "Product component",
       coalesce(pd.product_copernicus_service, '') AS "Product copernicus service",
       coalesce(cast(pd.data_id AS varchar), '') AS "Data UID",
       coalesce(pd.data_name, '') AS "Data name",
       coalesce(pd.dataproviderrelation_role, '-') AS "Data Provider role",
       coalesce(pd.requirement_group, '-') AS "Requirement group",
       dd.data_area AS "Data Area",
       dd.data_policy AS "Data Policy",
       dd.data_geographical_coverage AS "Data Geographical Coverage"
FROM (SELECT DISTINCT * FROM insitu_dataprovider_special_view) dp
INNER JOIN provider_data pd ON pd.dataproviderrelation_provider_id = dp.data_provider_id
INNER JOIN data_details dd ON dd.data_id = pd.data_id;$report$
WHERE id = 7 AND title = $title$Data providers per countries$title$;

-- Products - Requirements - Dataset - Data Providers link
UPDATE explorer_query SET sql = $report$SELECT p.product_copernicus_service AS "Service name",
       pee.product_entrusted_entity AS "Entrusted Entity",
       p.product_component AS "Component name",
       p.product_group AS "Product group",
       p.product_id AS "Product UID",
       p.product_name AS "Product name",
       p.product_note AS "Product note",
       p.product_area AS "Product area",
       coalesce(pr.productrequirement_criticality, '') AS "Product link to Requirement Criticality",
       coalesce(pr.productrequirement_level_of_definition, '') AS "Product link to Requirement Level of definition",
       coalesce(pr.product_relevance, '') AS "Product link to Requirement Relevance",
       coalesce(cast(r.requirement_id as varchar), '') AS "Requirement UID",
       coalesce(r.requirement_name, '') AS "Requirement name",
       coalesce(r.requirement_group, '') AS "Requirement group",
       coalesce(r.requirement_dissemination, '') AS "Requirement Dissemination",
       coalesce(r.requirement_update_frequency_threshold, '') AS "Requirement Update Frequency Threshold",
       coalesce(r.requirement_update_frequency_breakthrough, '') AS "Requirement Update Frequency Breakthrough",
       coalesce(r.requirement_update_frequency_goal, '') AS "Requirement Update Frequency Goal",
       coalesce(r.requirement_quality_control_procedure, '') AS "Requirement Quality Control Procedure",
       coalesce(r.requirement_timeliness_threshold, '') AS "Requirement Timeliness Threshold",
       coalesce(r.requirement_timeliness_breakthrough, '') AS "Requirement Timeliness Breakthrough",
       coalesce(r.requirement_timeliness_goal, '') AS "Requirement Timeliness Goal",
       coalesce(r.requirement_uncertainty_threshold, '') AS "Requirement Uncertainty Breakthrough",
       coalesce(r.requirement_uncertainty_breakthrough, '') AS "Requirement Uncertainty Threshold",
       coalesce(r.requirement_uncertainty_goal, '') AS "Requirement Uncertainty Goal",
       coalesce(r.requirement_scale_threshold, '') AS "Requirement Scale Threshold",
       coalesce(r.requirement_scale_breakthrough, '') AS "Requirement Scale Breakthrough",
       coalesce(r.requirement_scale_goal, '') AS "Requirement Scale Goal",
       coalesce(r.requirement_horizontal_resolution_threshold, '') AS "Requirement Horizontal Resolution Threshold",
       coalesce(r.requirement_horizontal_resolution_breakthrough, '') AS "Requirement Horizontal Resolution Breakthrough",
       coalesce(r.requirement_horizontal_resolution_goal, '') AS "Requirement Horizontal Resolution Goal",
       coalesce(r.requirement_vertical_resolution_threshold, '') AS "Requirement Vertical Resolution Threshold",
       coalesce(r.requirement_vertical_resolution_breakthrough, '') AS "Requirement Vertical Resolution Breakthrough",
       coalesce(r.requirement_vertical_resolution_goal, '') AS "Requirement Vertical Resolution Goal",
       rev.requirement_essential_variable AS "Requirement essential variables",
       coalesce(cast(dr.datarequirement_information_costs as varchar), '') AS "Data link to Requirement Information costs",
       coalesce(cast(dr.datarequirement_handling_costs as varchar), '') AS "Data link to Requirement Handling costs",
       coalesce(dr.datarequirement_level_of_compliance, '') AS "Data link to Requirement Level of compliance",
       coalesce(cast(d.data_id as varchar), '') AS "Data UID",
       coalesce(d.data_name, '') AS "Data name",
       coalesce(dr.datarequirement_note, '') AS "Data link note",
       coalesce(d.data_area, '') AS "Data area",
       coalesce(d.data_format, '') AS "Data format",
       coalesce(d.data_type, '') AS "Data type",
    d.data_copernicus_service_product AS "Data Copernicus Service Product",
       coalesce(d.data_update_frequency, '') AS "Data Update Frequency",
       coalesce(d.data_policy, '') AS "Data Policy",
       coalesce(d.data_quality_control_procedure, '') AS "Data Quality Control Procedure",
       coalesce(d.data_timeliness, '') AS "Data Timeliness",
       concat(cast(d.data_start_time_coverage as varchar), '-',cast(d.data_end_time_coverage as varchar))  AS "Data Temporal",
       coalesce(d.data_dissemination, '') AS "Data Dissemination",
       coalesce(dit.data_inspiretheme, '') AS "Data Inspire theme",
       coalesce(cast(dp.data_provider_id as varchar), '') AS "Data provider UID",
coalesce(dp.data_provider_name, '') AS "Data provider name",
       coalesce(dp.data_provider_type, '') AS "Data provider Provider type"
FROM insitu_product_view p
LEFT OUTER JOIN insitu_product_entrustedentity_view pee ON pee.product_id = p.product_id
LEFT OUTER JOIN insitu_productrequirement_view pr ON p.product_id = pr.productrequirement_product_id
LEFT OUTER JOIN insitu_requirement_view r ON r.requirement_id = pr.productrequirement_requirement_id
LEFT OUTER JOIN insitu_requirement_essentialvariable_view rev ON rev.requirement_id = r.requirement_id
LEFT OUTER JOIN insitu_datarequirement_view dr ON r.requirement_id = dr.datarequirement_requirement_id
LEFT OUTER JOIN insitu_data_view d ON d.data_id = dr.datarequirement_data_id
LEFT OUTER JOIN insitu_data_inspiretheme_view dit ON dit.data_id = d.data_id
LEFT OUTER JOIN insitu_dataproviderrelation_view dpr ON d.data_id = dpr.dataproviderrelation_data_id
LEFT OUTER JOIN insitu_dataprovider_view dp ON dp.data_provider_id = dpr.dataproviderrelation_provider_id$report$
WHERE id = 8 AND title = $title$Products - Requirements - Dataset - Data Providers link$title$;

-- Data report
UPDATE explorer_query SET sql = $report$SELECT d.data_id AS "Data UID",
     d.data_name AS "Data name",
       d.data_description AS "Data description",
     coalesce(d.data_area, '') AS "Data area",
       coalesce(d.data_format, '') AS "Data format",
       coalesce(d.data_policy, '') AS "Data policy",
       coalesce(d.data_type, '') AS "Data type",
       d.data_copernicus_service_product AS "Data Copernicus Service Product",
       coalesce(d.data_timeliness, '') AS "Data Timeliness",
       coalesce(d.data_update_frequency, '')AS "Data Update frequency",
       coalesce(d.data_quality_control_procedure, '') AS "Data Quality Control Procedure",
       coalesce(d.data_dissemination, '') AS "Data Dissemination",
       coalesce(dit.data_inspiretheme, '') AS "Data Inspire theme",
       coalesce(cast(d.data_start_time_coverage as varchar), '') AS "Data Start time coverage",
      coalesce(cast(d.data_end_time_coverage as varchar), '') AS "Data End time coverage",
       d.data_state AS "Data state",
       coalesce(d.data_status, '') AS "Data status"
FROM insitu_data_view d
LEFT OUTER JOIN insitu_data_inspiretheme_view dit ON dit.data_id = d.data_id
ORDER BY UPPER(d.data_name);$report$
WHERE id = 10 AND title = $title$Data report$title$;

-- Special report 1
UPDATE explorer_query SET sql = $report$SELECT p.product_copernicus_service AS "Copernicus Service name",
       pee.product_entrusted_entity AS "Entrusted Entity",
       p.product_component AS "Component name",
       p.product_group AS "Product group",
       p.product_name AS "Product name",
      r.requirement_name AS "Requirement name",
       d.data_name AS "Data name",
       dp.data_provider_name AS "Data provider name"
FROM insitu_product_view p
LEFT OUTER JOIN insitu_product_entrustedentity_view pee ON pee.product_id = p.product_id
FULL OUTER JOIN insitu_productrequirement_view pr ON p.product_id = pr.productrequirement_product_id
FULL OUTER JOIN insitu_requirement_view r ON r.requirement_id = pr.productrequirement_requirement_id
FULL OUTER JOIN insitu_datarequirement_view dr ON r.requirement_id = dr.datarequirement_requirement_id
FULL OUTER JOIN insitu_data_view d ON d.data_id = dr.datarequirement_data_id
FULL OUTER JOIN insitu_dataproviderrelation_view dpr ON d.data_id = dpr.dataproviderrelation_data_id
FULL OUTER JOIN insitu_dataprovider_view dp ON dp.data_provider_id =dpr.dataproviderrelation_provider_id
WHERE p.product_copernicus_service IN ('Copernicus Emergency Management Service', 'Copernicus Land Monitoring Service', 'Copernicus Security Service');$report$
WHERE id = 11 AND title = $title$Special report 1$title$;

-- Special report 2
UPDATE explorer_query SET sql = $report$SELECT p.product_copernicus_service AS "Copernicus Service name",
       pee.product_entrusted_entity AS "Entrusted Entity",
       p.product_component AS "Component name",
       p.product_group AS "Product group",
       p.product_name AS "Product name",
       p.product_note AS "Product note",
       p.product_area AS "Product area",
       p.product_status AS "Product status",
       pr.productrequirement_level_of_definition AS "Product Level of definition",
       pr.product_relevance AS "Product relevance",
       pr.productrequirement_criticality AS "Product Criticality",
       prb.productrequirement_barrier AS "Product Barriers",
       pr.productrequirement_note AS "Product Note of linked Requirement",
  r.requirement_group AS "Requirement group",
       r.requirement_name AS "Requirement name",
       r.requirement_description AS "Requirement description",
       r.requirement_state AS "Requirement state",
       r.requirement_author AS "Requirement Author (created by)",
       r.requirement_owner AS "Requirement owner",
       r.requirement_dissemination AS "Requirement dissemination",
       r.requirement_update_frequency_threshold AS "Requirement Update Frequency Threshold",
       r.requirement_update_frequency_breakthrough AS "Requirement Update Frequency Breakthrough",
       r.requirement_update_frequency_goal AS "Requirement Update Frequency Goal",
       r.requirement_quality_control_procedure AS "Requirement Quality Control Procedure",
       r.requirement_timeliness_threshold AS "Requirement Timeliness Threshold",
       r.requirement_timeliness_breakthrough AS "Requirement Timeliness Breakthrough",
       r.requirement_timeliness_goal AS "Requirement Timeliness Goal",
       r.requirement_uncertainty_threshold AS "Requirement Uncertainty Threshold",
       r.requirement_uncertainty_breakthrough AS "Requirement Uncertainty Breakthrough",
       r.requirement_uncertainty_goal AS "Requirement Uncertainty Goal",
       r.requirement_scale_threshold AS "Requirement Scale Threshold",
       r.requirement_scale_breakthrough AS "Requirement Scale Breakthrough",
       r.requirement_scale_goal AS "Requirement Scale Goal",
       r.requirement_horizontal_resolution_threshold AS "Requirement Horizontal Resolution Threshold",
       r.requirement_horizontal_resolution_breakthrough AS "Requirement Horizontal Resolution Breakthrough",
       r.requirement_horizontal_resolution_goal AS "Requirement Horizontal Resolution Goal",
       r.requirement_vertical_resolution_threshold AS "Requirement Vertical Resolution Threshold",
       r.requirement_vertical_resolution_breakthrough AS "Requirement Vertical Resolution Breakthrough",
       r.requirement_vertical_resolution_goal AS "Requirement Vertical Resolution Goal",
       dr.datarequirement_level_of_compliance AS "Requirement level of compliance of linked Dataset",
       dr.datarequirement_information_costs AS "Requirement Data Information costs of linked Dataset",
       dr.datarequirement_information_costs AS "Requirement Data Handling costs of linked Dataset",
       dr.datarequirement_note AS "Requirement Note of linked Dataset",
       d.data_name AS "Data name",
       d.data_description AS "Data description",
       dp.data_provider_name AS "Data provider name",
       dp.data_provider_type AS "Data provider type name",
       dpc.data_provider_country AS "Data provider country",
       dpn.data_provider_network_name AS "Data provider network",
       d.data_area AS "Data area",
       d.data_type AS "Data type",
       d.data_format AS "Data format",
       d.data_policy AS "Data Policy",
       d.data_update_frequency AS "Data Update Frequency",
       d.data_state AS "Data State",
   d.data_status AS "Data Status",
       dp.data_provider_state AS "Data provider state",
       d.data_author AS "Data author",
       to_char(d.data_created_at, 'DD-MM-YYYY HH24:MI') AS "Data created ",
       to_char(d.data_updated_at, 'DD-MM-YYYY HH24:MI') AS "Data updated",
       d.data_timeliness AS "Data timeliness",
       d.data_start_time_coverage AS "Data Start time coverage",
       d.data_end_time_coverage AS "Data End time coverage",
       d.data_quality_control_procedure AS "Data Quality Control Procedure",
       d.data_dissemination AS "Data Dissemination",
       dit.data_inspiretheme AS "Data INSPIRE Theme Name"
FROM insitu_product_view p
LEFT OUTER JOIN insitu_product_entrustedentity_view pee ON pee.product_id = p.product_id
FULL OUTER JOIN insitu_productrequirement_view pr ON p.product_id = pr.productrequirement_product_id
LEFT OUTER JOIN insitu_productrequirement_barrier_view prb ON prb.productrequirement_id = pr.productrequirement_id
FULL OUTER JOIN insitu_requirement_view r ON r.requirement_id = pr.productrequirement_requirement_id
FULL OUTER JOIN insitu_datarequirement_view dr ON r.requirement_id = dr.datarequirement_requirement_id
FULL OUTER JOIN insitu_data_view d ON d.data_id = dr.datarequirement_data_id
LEFT OUTER JOIN insitu_data_inspiretheme_view dit ON dit.data_id = d.data_id
FULL OUTER JOIN insitu_dataproviderrelation_view dpr ON d.data_id = dpr.dataproviderrelation_data_id
FULL OUTER JOIN insitu_dataprovider_view dp ON dp.data_provider_id = dpr.dataproviderrelation_provider_id
LEFT OUTER JOIN insitu_dataprovider_network_view dpn ON dpn.data_provider_id = dp.data_provider_id
LEFT OUTER JOIN insitu_dataprovider_country_view dpc ON dpc.data_provider_id = dp.data_provider_id
WHERE p.product_copernicus_service IN ('Copernicus Marine Environment Monitoring Service', 'Copernicus Climate Change Service', 'Copernicus Atmosphere Monitoring Service');$report$
WHERE id = 12 AND title = $title$Special report 2$title$;

-- Products  - Requirements link
UPDATE explorer_query SET sql = $report$SELECT p.product_copernicus_service AS "Service name",
       p.product_component AS "Component name",
       p.product_group AS "Product group",
       p.product_name AS "Product name",
   p.product_id AS "Product UID",
       p.product_note AS "Product note",
       r.requirement_id AS "Requirement UID",
       r.requirement_name AS "Requirement name",
       r.requirement_description AS "Requirement description",
       r.requirement_dissemination AS "Requirement dissemination",
       r.requirement_quality_control_procedure AS "Requirement Quality Control Procedure",
       r.requirement_group AS "Requirement group",
      r.requirement_uncertainty_threshold AS "Requirement Uncertainty Breakthrough",
    r.requirement_uncertainty_breakthrough AS "Requirement Uncertainty Threshold",
       r.requirement_uncertainty_goal AS "Requirement Uncertainty Goal",
       r.requirement_update_frequency_threshold AS "Requirement Update Frequency Threshold",
       r.requirement_update_frequency_breakthrough AS "Requirement Update Frequency Breakthrough",
 r.requirement_update_frequency_goal AS "Requirement Update Frequency Goal",
       r.requirement_horizontal_resolution_threshold AS "Requirement Horizontal Resolution Threshold",
       r.requirement_horizontal_resolution_breakthrough AS "Requirement Horizontal Resolution Breakthrough",
       r.requirement_horizontal_resolution_goal AS "Requirement Horizontal Resolution Goal",
       r.requirement_vertical_resolution_threshold AS "Requirement Vertical Resolution Threshold",
       r.requirement_vertical_resolution_breakthrough AS "Requirement Vertical Resolution Breakthrough",
       r.requirement_vertical_resolution_goal AS "Requirement Vertical Resolution Goal",
       r.requirement_timeliness_threshold AS "Requirement Timeliness Threshold",
       r.requirement_timeliness_breakthrough AS "Requirement Timeliness Breakthrough",
       r.requirement_timeliness_goal AS "Requirement Timeliness Goal",
       r.requirement_scale_threshold AS "Requirement Scale Threshold",
       r.requirement_scale_breakthrough AS "Requirement Scale Breakthrough",
       r.requirement_scale_goal AS "Requirement Scale Goal",
       r.requirement_state AS "Requirement state",
       pr.productrequirement_level_of_definition AS "Product requirement link Level of definition",
       pr.product_relevance AS "Product requirement link Relevance",
       pr.productrequirement_criticality AS " Product requirement link Criticality",
       pr.productrequirement_note AS "Product requirement link note",
       prb.productrequirement_barrier AS "Product requirement link Barrier",
       coalesce(dr.datarequirement_level_of_compliance, '') AS "Data requirement link Level of Compliance"
FROM insitu_product_view p
LEFT OUTER JOIN insitu_productrequirement_view pr ON p.product_id = pr.productrequirement_product_id
LEFT OUTER JOIN insitu_productrequirement_barrier_view prb ON prb.productrequirement_id = pr.productrequirement_id
LEFT OUTER JOIN insitu_requirement_view r ON r.requirement_id = pr.productrequirement_requirement_id
LEFT OUTER JOIN insitu_datarequirement_view dr ON r.requirement_id = dr.datarequirement_requirement_id
WHERE r.requirement_id is not null
ORDER BY UPPER(p.product_copernicus_service);$report$
WHERE id = 13 AND title = $title$Products  - Requirements link$title$;

-- Products - Requirements - Dataset - Data Providers link
UPDATE explorer_query SET sql = $report$SELECT p.product_copernicus_service AS "Service name",
       pee.product_entrusted_entity AS "Entrusted Entity",
       p.product_component AS "Component name",
       p.product_group AS "Product group",
       p.product_id AS "Product UID",
       p.product_name AS "Product name",
       p.product_area AS "Product area",
       coalesce(pr.productrequirement_criticality, '') AS "Product link to Requirement Criticality",
       coalesce(pr.productrequirement_level_of_definition, '') AS "Product link to Requirement Level of definition",
       coalesce(pr.product_relevance, '') AS "Product link to Requirement Relevance",
       coalesce(cast(r.requirement_id AS varchar), '') AS "Requirement UID",
       coalesce(r.requirement_name, '') AS "Requirement name",
       coalesce(r.requirement_description, '') AS "Requirement description",
       coalesce(r.requirement_group, '') AS "Requirement group",
       coalesce(r.requirement_dissemination, '') AS "Requirement Dissemination",
       coalesce(r.requirement_update_frequency_threshold, '') AS "Requirement Update Frequency Threshold",
       coalesce(r.requirement_update_frequency_breakthrough, '') AS "Requirement Update Frequency Breakthrough",
       coalesce(r.requirement_update_frequency_goal, '') AS "Requirement Update Frequency Goal",
       coalesce(r.requirement_quality_control_procedure, '') AS "Requirement Quality Control Procedure",
  coalesce(r.requirement_timeliness_threshold, '') AS "Requirement Timeliness Threshold",
       coalesce(r.requirement_timeliness_breakthrough, '') AS "Requirement Timeliness Breakthrough",
       coalesce(r.requirement_timeliness_goal, '') AS "Requirement Timeliness Goal",
       coalesce(r.requirement_uncertainty_threshold, '') AS "Requirement Uncertainty Breakthrough",
       coalesce(r.requirement_uncertainty_breakthrough, '') AS "Requirement Uncertainty Threshold",
       coalesce(r.requirement_uncertainty_goal, '') AS "Requirement Uncertainty Goal",
       coalesce(r.requirement_scale_threshold, '') AS "Requirement Scale Threshold",
       coalesce(r.requirement_scale_breakthrough, '') AS "Requirement Scale Breakthrough",
       coalesce(r.requirement_scale_goal, '') AS "Requirement Scale Goal",
       coalesce(r.requirement_horizontal_resolution_threshold, '') AS "Requirement Horizontal Resolution Threshold",
       coalesce(r.requirement_horizontal_resolution_breakthrough, '') AS "Requirement Horizontal Resolution Breakthrough",
       coalesce(r.requirement_horizontal_resolution_goal, '') AS "Requirement Horizontal Resolution Goal",
       coalesce(r.requirement_vertical_resolution_threshold, '') AS "Requirement Vertical Resolution Threshold",
       coalesce(r.requirement_vertical_resolution_breakthrough, '') AS "Requirement Vertical Resolution Breakthrough",
       coalesce(r.requirement_vertical_resolution_goal, '') AS "Requirement Vertical Resolution Goal",
       rev.requirement_essential_variable AS "Requirement essential variables",
       coalesce(cast(dr.datarequirement_information_costs AS varchar), '') AS "Data link to Requirement Information costs",
       coalesce(cast(dr.datarequirement_handling_costs AS varchar), '') AS "Data linkto Requirement Handling costs",
       coalesce(dr.datarequirement_level_of_compliance, '') AS "Data link to Requirement Level of compliance",
       coalesce(cast(d.data_id AS varchar), '') AS "Data UID",
       coalesce(d.data_name, '') AS "Data name",
       coalesce(dr.datarequirement_note, '') AS "Data link note",
       coalesce(d.data_area,'') AS "Data area",
       coalesce(d.data_format, '') AS "Data format",
       coalesce(d.data_type, '') AS "Data type",
       coalesce(d.data_update_frequency, '') AS "Data Update Frequency",
       coalesce(d.data_policy, '') AS "Data Policy",
       coalesce(d.data_quality_control_procedure, '') AS "Data Quality Control Procedure",
  coalesce(d.data_timeliness, '') AS "Data Timeliness",
       concat(cast(d.data_start_time_coverage AS varchar), '-', cast(d.data_end_time_coverage AS varchar)) AS "Data Temporal",
       coalesce(d.data_dissemination, '') AS "Data Dissemination",
       coalesce(cast(dp.data_provider_id AS varchar), '') AS "Data provider UID",
       coalesce(dp.data_provider_name, '') AS "Data provider name",
       coalesce(dp.data_provider_type, '') AS "Data provider Provider type"
FROM insitu_product_view p
LEFT OUTER JOIN insitu_product_entrustedentity_view pee ON pee.product_id = p.product_id
LEFT OUTER JOIN insitu_productrequirement_view pr ON p.product_id = pr.productrequirement_product_id
LEFT OUTER JOIN insitu_requirement_view r ON r.requirement_id = pr.productrequirement_requirement_id
LEFT OUTER JOIN insitu_requirement_essentialvariable_view rev ON rev.requirement_id = r.requirement_id
LEFT OUTER JOIN insitu_datarequirement_view dr ON r.requirement_id = dr.datarequirement_requirement_id
LEFT OUTER JOIN insitu_data_view d ON d.data_id = dr.datarequirement_data_id
LEFT OUTER JOIN insitu_dataproviderrelation_view dpr ON d.data_id = dpr.dataproviderrelation_data_id
LEFT OUTER JOIN insitu_dataprovider_view dp ON dp.data_provider_id = dpr.dataproviderrelation_provider_id$report$
WHERE id = 14 AND title = $title$Products - Requirements - Dataset - Data Providers link$title$;

-- Data providers per Countries and Components and No of Data perdata providers
UPDATE explorer_query SET sql = $report$SELECT dp.data_provider_id AS "Data provider UID",
       dp.data_provider_name AS "Data provider name",
       coalesce(dpd.product_component, '') AS "Product component",
       coalesce(dp.data_provider_network_name, '') AS "Data provider network name",
       data_provider_country AS "Data provider country",
       dp.data_id_count AS "Number of Data per DP"
FROM insitu_dataprovider_special_view_for_report_7_bis dp
INNER JOIN (SELECT DISTINCT dpd.dataproviderrelation_provider_id,
                 dpd.product_component,
                 dpd.product_copernicus_service
 FROM insitu_dataprovider_product_direct_view dpd) dpd ON dpd.dataproviderrelation_provider_id = dp.data_provider_id;$report$
WHERE id = 16 AND title = $title$Data providers per Countries and Components and No of Data perdata providers$title$;

-- Requirements
UPDATE explorer_query SET sql = $report$SELECT r.requirement_id AS "Requirement UID",
       r.requirement_name AS "Requirement name",
       r.requirement_description AS "Requirement description",
       r.requirement_dissemination AS "Requirement dissemination",
       r.requirement_quality_control_procedure AS "Requirement Quality Control Procedure",
       r.requirement_group AS "Requirement group",
       r.requirement_uncertainty_threshold AS "Requirement Uncertainty Breakthrough",
      r.requirement_uncertainty_breakthrough AS "Requirement Uncertainty Threshold",
       r.requirement_uncertainty_goal AS "Requirement Uncertainty Goal",
       r.requirement_update_frequency_threshold AS "Requirement Update Frequency Threshold",
       r.requirement_update_frequency_breakthrough AS "Requirement Update Frequency Breakthrough",
   r.requirement_update_frequency_goal AS "Requirement Update Frequency Goal",
       r.requirement_horizontal_resolution_threshold AS "Requirement Horizontal Resolution Threshold",
       r.requirement_horizontal_resolution_breakthrough AS "Requirement Horizontal Resolution Breakthrough",
       r.requirement_horizontal_resolution_goal AS "Requirement Horizontal Resolution Goal",
       r.requirement_vertical_resolution_threshold AS "Requirement Vertical Resolution Threshold",
       r.requirement_vertical_resolution_breakthrough AS "Requirement Vertical Resolution Breakthrough",
       r.requirement_vertical_resolution_goal AS "Requirement Vertical Resolution Goal",
       r.requirement_timeliness_threshold AS "Requirement Timeliness Threshold",
       r.requirement_timeliness_breakthrough AS "Requirement Timeliness Breakthrough",
       r.requirement_timeliness_goal AS "Requirement Timeliness Goal",
       r.requirement_scale_threshold AS "Requirement Scale Threshold",
       r.requirement_scale_breakthrough AS "Requirement Scale Breakthrough",
       r.requirement_scale_goal AS "Requirement Scale Goal",
       r.requirement_state AS "Requirement state",
       r.requirement_author AS "Requirement author",
  r.requirement_owner AS "Requirement owner",
       rev.requirement_essential_variable AS "Requirement essential variables"
FROM insitu_requirement_view r
LEFT OUTER JOIN insitu_requirement_essentialvariable_view rev ON rev.requirement_id = r.requirement_id
order by r.requirement_id;$report$
WHERE id = 17 AND title = $title$Requirements$title$;

-- Data providers name, native name and website report
UPDATE explorer_query SET sql = $report$SELECT dp.id AS "Data provider UID",
       dp.name AS "Data provider name",
       u.first_name || ' ' || u.last_name as "Data provider author",
       dpdetails.website AS "Data provider website",
       coalesce(dp.native_name, '') AS "Data provider native name",
       coalesce(dpd.product_component, '') AS "Product component",
       coalesce(dpd.product_copernicus_service, '') AS "Product copernicus service"
FROM insitu_dataprovider dp
INNER JOIN insitu_dataproviderdetails dpdetails ON dp.id = dpdetails.data_provider_id
INNER JOIN auth_user u ON u.id = dp.created_by_id
LEFT OUTER JOIN (SELECT DISTINCT dpd.dataproviderrelation_provider_id,
                 dpd.product_component,
                 dpd.product_copernicus_service
 FROM insitu_dataprovider_product_direct_view dpd) dpd ON dpd.dataproviderrelation_provider_id = dp.id
WHERE dp._deleted = FALSE;$report$
WHERE id = 18 AND title = $title$Data providers name, native name and website report$title$;
