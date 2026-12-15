# Agent guide for `special-groundwater-protection-areas`

Special Groundwater Protection Areas (SGPA) in and near the Town. New York State designated the Long Island SGPAs under [ECL § 55-0113](https://law.justia.com/codes/new-york/2013/env/article-55/55-0113). They include the "South Fork Morainal Forest" and "the Hither Hills area of the town of East Hampton". SGPAs are not Town zoning districts.

Source: ArcGIS layer [16](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/16) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/special-groundwater-protection-areas/special-groundwater-protection-areas.parquet`. One row per source feature, polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `LOCATION` | string | Area name. South Fork or Hither Hills. |
| `NAME` | string | Designation type. The value is SGPA in every row. |
| `AGENCY` | string | Agency, as the source records it. The value is "Long Island Regional Planning" in every row. |
| `DATE_` | string | Date, as text in M-D-YY form. The value is 3-19-93 in every row. |
| `REGION` | string | Region label from the source. The value is 1 in every row. |
| `REASON` | string | Reason for the designation, as the source records it. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/special-groundwater-protection-areas/special-groundwater-protection-areas.parquet');
```

The other layers of [Zoning and Overlay Districts](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/special-groundwater-protection-areas/special-groundwater-protection-areas.parquet')) WHERE n <> 2;
-->

<!-- claim-check: name-is-sgpa
SELECT NAME FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/special-groundwater-protection-areas/special-groundwater-protection-areas.parquet') WHERE NAME IS DISTINCT FROM 'SGPA';
-->

<!-- claim-check: agency-is-lirp
SELECT AGENCY FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/special-groundwater-protection-areas/special-groundwater-protection-areas.parquet') WHERE AGENCY IS DISTINCT FROM 'Long Island Regional Planning';
-->

<!-- claim-check: date-is-3-19-93
SELECT DATE_ FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/special-groundwater-protection-areas/special-groundwater-protection-areas.parquet') WHERE DATE_ IS DISTINCT FROM '3-19-93';
-->

<!-- claim-check: region-is-1
SELECT REGION FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/special-groundwater-protection-areas/special-groundwater-protection-areas.parquet') WHERE CAST(REGION AS VARCHAR) IS DISTINCT FROM '1';
-->
