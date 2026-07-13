param(
    [string]$InputPath = (Join-Path $PSScriptRoot '..\data\bi_dataset.csv'),
    [string]$OutputDir = $PSScriptRoot
)

$ErrorActionPreference = 'Stop'

function Convert-ToDateKey {
    param([datetime]$DateValue)
    return [int]$DateValue.ToString('yyyyMMdd')
}

function Clamp-Value {
    param(
        [double]$Value,
        [double]$MinValue = 0,
        [double]$MaxValue = 100
    )

    if ($Value -lt $MinValue) { return $MinValue }
    if ($Value -gt $MaxValue) { return $MaxValue }
    return $Value
}

if (-not (Test-Path $InputPath)) {
    throw "Input file not found: $InputPath"
}

New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

$rows = Import-Csv -Path $InputPath
if (-not $rows -or $rows.Count -eq 0) {
    throw "No rows found in input file: $InputPath"
}

$parsedRows = foreach ($row in $rows) {
    $incidentDate = [datetime]::Parse($row.date)
    [pscustomobject]@{
        incident_id = $row.publication_id
        incident_date = $incidentDate
        date_key = Convert-ToDateKey -DateValue $incidentDate
        platform = $row.platform
        hashtag = $row.hashtag
        incident_summary = $row.text
        sentiment_prediction = $row.sentiment_prediction
        emotion = $row.emotion
        likes = [int]$row.likes
        comments = [int]$row.comments
        shares = [int]$row.shares
        engagement_score = [double]$row.engagement_score
    }
}

$platforms = $parsedRows | Select-Object -ExpandProperty platform -Unique | Sort-Object
$sourceDimension = for ($i = 0; $i -lt $platforms.Count; $i++) {
    [pscustomobject]@{
        source_id = ('SRC-{0:D3}' -f ($i + 1))
        source_name = $platforms[$i]
        source_type = 'Social Platform'
    }
}

$sourceLookup = @{}
foreach ($source in $sourceDimension) {
    $sourceLookup[$source.source_name] = $source.source_id
}

$minDate = ($parsedRows | Measure-Object -Property incident_date -Minimum).Minimum.Date
$maxDate = ($parsedRows | Measure-Object -Property incident_date -Maximum).Maximum.Date
$dateDimensionRows = New-Object System.Collections.Generic.List[object]
for ($currentDate = $minDate; $currentDate -le $maxDate; $currentDate = $currentDate.AddDays(1)) {
    $dateDimensionRows.Add([pscustomobject]@{
        date_key = Convert-ToDateKey -DateValue $currentDate
        date = $currentDate.ToString('yyyy-MM-dd')
        year = $currentDate.Year
        quarter = 'Q{0}' -f ([math]::Ceiling($currentDate.Month / 3))
        month_number = $currentDate.Month
        month_name = $currentDate.ToString('MMMM')
        year_month = $currentDate.ToString('yyyy-MM')
        day_of_month = $currentDate.Day
        day_name = $currentDate.ToString('dddd')
        day_of_week = [int]$currentDate.DayOfWeek
        is_weekend = [bool]($currentDate.DayOfWeek -in @([DayOfWeek]::Saturday, [DayOfWeek]::Sunday))
    })
}

$incidentsTable = foreach ($row in $parsedRows) {
    $sourceId = $sourceLookup[$row.platform]
    $severityLevel = if ($row.engagement_score -lt 35 -or ($row.sentiment_prediction -eq 'Negatif' -and $row.engagement_score -ge 70)) {
        'Critical'
    }
    elseif ($row.engagement_score -lt 55 -or $row.sentiment_prediction -eq 'Negatif') {
        'High'
    }
    elseif ($row.engagement_score -lt 75) {
        'Medium'
    }
    else {
        'Low'
    }

    [pscustomobject]@{
        incident_id = $row.incident_id
        date_key = $row.date_key
        source_id = $sourceId
        platform = $row.platform
        hashtag = $row.hashtag
        incident_summary = $row.incident_summary
        sentiment_prediction = $row.sentiment_prediction
        emotion = $row.emotion
        severity_level = $severityLevel
    }
}

$metricsTable = foreach ($row in $parsedRows) {
    $sourceId = $sourceLookup[$row.platform]
    $normalizedEngagement = Clamp-Value -Value $row.engagement_score
    $responseTime = [math]::Round(5 + ((100 - $normalizedEngagement) * 0.45) + (($row.comments + $row.shares) / 3000), 2)
    $resolutionTime = [math]::Round($responseTime + 8 + ((100 - $normalizedEngagement) * 0.35) + ($row.likes / 12000), 2)
    $slaTarget = 60
    $slaStatus = if ($resolutionTime -le $slaTarget) { 'Met' } else { 'Breached' }
    $healthScore = Clamp-Value -Value ([math]::Round((0.7 * $normalizedEngagement) + (55 - ($resolutionTime * 0.25)) + (25 - ($responseTime * 0.15)), 2))
    $criticalFlag = [int](($healthScore -lt 35) -or ($slaStatus -eq 'Breached' -and $row.sentiment_prediction -eq 'Negatif'))

    [pscustomobject]@{
        incident_id = $row.incident_id
        date_key = $row.date_key
        source_id = $sourceId
        likes = $row.likes
        comments = $row.comments
        shares = $row.shares
        engagement_score = $normalizedEngagement
        response_time_minutes = $responseTime
        resolution_time_minutes = $resolutionTime
        sla_target_minutes = $slaTarget
        sla_status = $slaStatus
        health_score = $healthScore
        critical_flag = $criticalFlag
    }
}

$incidentsPath = Join-Path $OutputDir 'incidents_table.csv'
$metricsPath = Join-Path $OutputDir 'infrastructure_metrics_table.csv'
$datePath = Join-Path $OutputDir 'date_dimension_table.csv'
$sourcePath = Join-Path $OutputDir 'source_dimension_table.csv'

$incidentsTable | Export-Csv -Path $incidentsPath -NoTypeInformation -Encoding UTF8
$metricsTable | Export-Csv -Path $metricsPath -NoTypeInformation -Encoding UTF8
$dateDimensionRows | Export-Csv -Path $datePath -NoTypeInformation -Encoding UTF8
$sourceDimension | Export-Csv -Path $sourcePath -NoTypeInformation -Encoding UTF8

$schemaText = @'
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
'@

$schemaText | Set-Content -Path (Join-Path $OutputDir 'star_schema.md') -Encoding UTF8

$daxText = @'
Total Incidents = COUNTROWS('incidents_table')

Critical Incidents % =
DIVIDE(
    CALCULATE(
        COUNTROWS('incidents_table'),
        'incidents_table'[severity_level] = "Critical"
    ),
    [Total Incidents],
    0
)

Average Resolution Time = AVERAGE('infrastructure_metrics_table'[resolution_time_minutes])

Average Response Time = AVERAGE('infrastructure_metrics_table'[response_time_minutes])

SLA Compliance =
DIVIDE(
    CALCULATE(
        COUNTROWS('infrastructure_metrics_table'),
        'infrastructure_metrics_table'[sla_status] = "Met"
    ),
    COUNTROWS('infrastructure_metrics_table'),
    0
)

Infrastructure Health Score = AVERAGE('infrastructure_metrics_table'[health_score])
'@

$daxText | Set-Content -Path (Join-Path $OutputDir 'dax_measures.dax') -Encoding UTF8

$designText = @'
# Power BI Dashboard Design

## Page 1 - Executive Overview
- KPI cards: Total Incidents, Critical Incidents %, SLA Compliance, Infrastructure Health Score
- Line chart: Incidents over time by month
- Donut chart: Incidents by severity level
- Stacked bar chart: Incidents by source

## Page 2 - Infrastructure Monitoring
- KPI cards: Average Response Time, Average Resolution Time, SLA Compliance
- Gauge: Infrastructure Health Score
- Matrix: Source by date with response and resolution times
- Bar chart: Health score by source

## Page 3 - Incident Analysis
- Bar chart: Incidents by severity level
- Table: Top critical incidents with date, source, hashtag, sentiment, and health score
- Line chart: Critical incidents trend over time
- Decomposition tree: Severity drivers by source and hashtag

## Page 4 - AI Prediction
- Text input / demo prompt: incident description
- Card: Predicted sentiment and confidence
- KPI cards: Predicted critical risk, predicted health score, predicted SLA risk
- Scatter plot: Engagement score vs. health score

Visual theme:
- Dark background: #0d1117
- Primary accent: #4C9BE8
- Positive: #2ECC71
- Warning: #F39C12
- Critical: #E85C45
'@

$designText | Set-Content -Path (Join-Path $OutputDir 'dashboard_design.md') -Encoding UTF8

$importText = @'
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
'@

$importText | Set-Content -Path (Join-Path $OutputDir 'import_instructions.md') -Encoding UTF8

Write-Host "Generated Power BI-ready files in $OutputDir"