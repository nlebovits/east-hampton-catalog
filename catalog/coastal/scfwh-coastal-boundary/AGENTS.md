# Agent guide for `scfwh-coastal-boundary`

Coastal boundary lines from the Town's LWRP habitat group. The layer has no attributes.

Source: ArcGIS layer [20](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/20) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/scfwh-coastal-boundary/scfwh-coastal-boundary.parquet`. One row per source feature, linestring and multilinestring geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |

## Known issues

The source publishes no description of these lines.

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total length in miles.
SELECT count(*) AS n, round(sum(ST_Length(geometry)) / 5280, 1) AS miles
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/scfwh-coastal-boundary/scfwh-coastal-boundary.parquet');
```

The other layers of [Coastal Management](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/scfwh-coastal-boundary/scfwh-coastal-boundary.parquet')) WHERE n <> 3;
-->
