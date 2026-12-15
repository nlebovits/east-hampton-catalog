# Agent guide for `flood-zones`

Flood hazard zones from the Suffolk County Flood Insurance Rate Map effective September 25, 2009. The layer extends across Suffolk County, beyond the Town. FEMA publishes the current flood zones in the [National Flood Hazard Layer](https://www.fema.gov/flood-maps/national-flood-hazard-layer). Use it for any flood insurance or permit question.

Source: ArcGIS layer [36](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/36) of the Town of East Hampton MapServiceForOpenGov service. Producer: Federal Emergency Management Agency.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/flood-zones/flood-zones.parquet`. One row per source feature, polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `FLD_ZONE` | string | Flood zone. A, AE, AO, V, and VE are Special Flood Hazard Areas, the 1-percent-annual-chance flood. V and VE also carry wave action. "0.2 PCT ANNUAL CHANCE FLOOD HAZARD" lies between the 1-percent and 0.2-percent-annual-chance floods. 9 rows hold OPEN WATER. See the [FEMA flood zone glossary](https://www.fema.gov/about/glossary/flood-zones). |
| `SFHA_TF` | string | T when the zone is a Special Flood Hazard Area, F otherwise. |
| `STATIC_BFE` | double | Base flood elevation. -9999 means no value. |
| `V_DATUM` | string | Vertical datum of STATIC_BFE, NAVD88 or a single space. |
| `LEN_UNIT` | string | Unit of STATIC_BFE, FEET or a single space. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/flood-zones/flood-zones.parquet');
```

The other layers of [FEMA Flood Insurance Rate Map, 2009](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/flood-zones/flood-zones.parquet')) WHERE n <> 4796;
-->

<!-- claim-check: open-water
SELECT v FROM (SELECT count(*) FILTER (WHERE FLD_ZONE = 'OPEN WATER') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/flood-zones/flood-zones.parquet')) AS m(v) WHERE v IS DISTINCT FROM 9;
-->

<!-- claim-check: zone-values
SELECT FLD_ZONE FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/flood-zones/flood-zones.parquet') WHERE FLD_ZONE IS NULL OR FLD_ZONE NOT IN ('A', 'AE', 'AO', 'V', 'VE', '0.2 PCT ANNUAL CHANCE FLOOD HAZARD', 'OPEN WATER');
-->
