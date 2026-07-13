# Power BI Star Schema

Fact tables:
- incidents_table.csv
- infrastructure_metrics_table.csv

Dimensions:
- date_dimension_table.csv
- source_dimension_table.csv

Relationships:
- date_dimension_table[date_key] -> incidents_table[date_key]
- date_dimension_table[date_key] -> infrastructure_metrics_table[date_key]
- source_dimension_table[source_id] -> incidents_table[source_id]
- source_dimension_table[source_id] -> infrastructure_metrics_table[source_id]

Notes:
- incident_id is the business key used to align the two fact tables.
- severity_level drives the Critical Incidents % measure.
- sla_status and health_score are derived analytics columns for Power BI.
