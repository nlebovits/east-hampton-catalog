# Agent guide for `pep-boundary`

The study area boundary of the [Peconic Estuary Partnership](https://www.peconicestuary.org/), one polygon.

Source: ArcGIS layer [25](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/25) of the Town of East Hampton MapServiceForOpenGov service. Producer: Peconic Estuary Partnership.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/pep-boundary/pep-boundary.parquet`. One row per source feature, polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `AREA_` | double | Area, as the source records it. The unit is not published. |
| `Acres` | double | Area in acres, as the Town computed it. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/pep-boundary/pep-boundary.parquet');
```

The other layers of [Conservation and Recreation](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/pep-boundary/pep-boundary.parquet')) WHERE n <> 1;
-->
