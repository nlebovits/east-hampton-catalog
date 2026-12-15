# Agent guide for `limwa`

The Limit of Moderate Wave Action (LiMWA) from the 2009 Suffolk County flood map. FEMA describes the LiMWA as "the approximate landward limit of the 1.5 foot breaking wave" ([FEMA IS-727](https://emilms.fema.gov/is_0727/groups/48.html)). The layer extends across Suffolk County, beyond the Town.

Source: ArcGIS layer [33](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/33) of the Town of East Hampton MapServiceForOpenGov service. Producer: Federal Emergency Management Agency.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/limwa/limwa.parquet`. One row per source feature, linestring and multilinestring geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `LIMWA_ID` | string | FEMA feature identifier. |
| `SOURCE_CIT` | string | FEMA source citation code, STUDY5 or a single space. |
| `Shape_Length` | double | Line length in feet, as ArcGIS computed it. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total length in miles.
SELECT count(*) AS n, round(sum(ST_Length(geometry)) / 5280, 1) AS miles
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/limwa/limwa.parquet');
```

The other layers of [FEMA Flood Insurance Rate Map, 2009](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/limwa/limwa.parquet')) WHERE n <> 1079;
-->
