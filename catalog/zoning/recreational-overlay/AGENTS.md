# Agent guide for `recreational-overlay`

The Recreational Overlay District (ROD), one polygon. Town Code [§ 255-5-50](https://ecode360.com/10414858) lets the Planning Board approve clearing of up to 50% of a lot in this district for a major recreational facility.

Source: ArcGIS layer [68](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/68) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/recreational-overlay/recreational-overlay.parquet`. One row per source feature, polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `BTCAMP` | double | Unlabeled number from the source, 4. The meaning is not published. |
| `ZONING` | string | Underlying use district code, A5. |
| `ROD` | double | Unlabeled number from the source, 1. The meaning is not published. |
| `DSBL19` | string | Suffolk County tax map number (district, section, block, lot) as a 19-character string. |

## Known issues

The source publishes no meaning for BTCAMP or ROD.

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/recreational-overlay/recreational-overlay.parquet');
```

The other layers of [Zoning and Overlay Districts](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/recreational-overlay/recreational-overlay.parquet')) WHERE n <> 1;
-->

<!-- claim-check: one-polygon
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/recreational-overlay/recreational-overlay.parquet')) WHERE n <> 1;
-->
