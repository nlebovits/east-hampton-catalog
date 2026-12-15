# Agent guide for `waterbodies`

Ponds, harbors, and other waterbodies in the Town. 41 of 195 polygons have a name.

Source: ArcGIS layer [56](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/56) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/waterbodies/waterbodies.parquet`. One row per source feature, multipolygon and polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `Name` | string | Waterbody name. Null for 53 polygons and a single space for 101. |
| `Acres` | double | Area in acres, as the Town computed it. Null for 32 polygons. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/waterbodies/waterbodies.parquet');
```

The other layers of [Boundaries and Districts](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/waterbodies/waterbodies.parquet')) WHERE n <> 195;
-->

<!-- claim-check: named
SELECT v FROM (SELECT count(*) FILTER (WHERE trim(Name) <> '') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/waterbodies/waterbodies.parquet')) AS m(v) WHERE v IS DISTINCT FROM 41;
-->

<!-- claim-check: name-null
SELECT v FROM (SELECT count(*) FILTER (WHERE Name IS NULL) FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/waterbodies/waterbodies.parquet')) AS m(v) WHERE v IS DISTINCT FROM 53;
-->

<!-- claim-check: acres-null
SELECT v FROM (SELECT count(*) FILTER (WHERE Acres IS NULL) FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/waterbodies/waterbodies.parquet')) AS m(v) WHERE v IS DISTINCT FROM 32;
-->

<!-- claim-check: name-blank
SELECT v FROM (SELECT count(*) FILTER (WHERE Name = ' ') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/waterbodies/waterbodies.parquet')) AS m(v) WHERE v IS DISTINCT FROM 101;
-->
