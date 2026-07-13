# Power BI Import Instructions

1. Open Power BI Desktop.
2. Import these files from this folder:
   - incidents_table.csv
   - infrastructure_metrics_table.csv
   - date_dimension_table.csv
   - source_dimension_table.csv
3. In Power Query, verify data types:
   - Keys: text or whole number as generated
   - Dates: date
   - Scores and times: decimal number
   - Flags: whole number
4. Load the model.
5. Create relationships:
   - date_dimension_table[date_key] to incidents_table[date_key]
   - date_dimension_table[date_key] to infrastructure_metrics_table[date_key]
   - source_dimension_table[source_id] to incidents_table[source_id]
   - source_dimension_table[source_id] to infrastructure_metrics_table[source_id]
6. Create the DAX measures from dax_measures.dax.
7. Build the pages described in dashboard_design.md.
8. Hide surrogate keys from report view if desired.

Recommended model settings:
- Use a single-direction filter from dimensions to facts.
- Mark date_dimension_table as the Date table using the date column.
- Keep measures in a dedicated measures table.
