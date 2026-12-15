# Agent guide for `shoreline`

The shoreline from the 2009 Suffolk County flood map. The layer extends across Suffolk County, beyond the Town.

Source: ArcGIS layer [35](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/35) of the Town of East Hampton MapServiceForOpenGov service. Producer: Federal Emergency Management Agency.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/shoreline/shoreline.parquet`. One row per source feature, linestring and multilinestring geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `V_DATM_LID` | string | Vertical datum, NAVD88 or a single space. |
| `SOURCE_CIT` | string | FEMA source citation code, STUDY5 or a single space. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total length in miles.
SELECT count(*) AS n, round(sum(ST_Length(geometry)) / 5280, 1) AS miles
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/shoreline/shoreline.parquet');
```

The other layers of [FEMA Flood Insurance Rate Map, 2009](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/shoreline/shoreline.parquet')) WHERE n <> 803;
-->
