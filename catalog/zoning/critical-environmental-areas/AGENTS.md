# Agent guide for `critical-environmental-areas`

Critical Environmental Areas (CEA) designated under the State Environmental Quality Review Act, in and near the Town. The [NYSDEC CEA program](https://dec.ny.gov/regulatory/permits-licenses/seqr/critical-environmental-areas) lists every CEA in the State. The Peconic Bay and Environs CEA extends west of the Town.

Source: ArcGIS layer [23](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/23) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/critical-environmental-areas/critical-environmental-areas.parquet`. One row per source feature, multipolygon and polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `LOCATION` | string | Town or area label from the source. |
| `NAME` | string | CEA name. |
| `AGENCY` | string | Agency that designated the CEA, as the source records it. |
| `REGION` | string | Region label from the source. The value is 1 in every row. |
| `REASON` | string | Reason for the designation, as the source records it. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/critical-environmental-areas/critical-environmental-areas.parquet');
```

The other layers of [Zoning and Overlay Districts](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/critical-environmental-areas/critical-environmental-areas.parquet')) WHERE n <> 8;
-->

<!-- claim-check: region-is-1
SELECT REGION FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/critical-environmental-areas/critical-environmental-areas.parquet') WHERE CAST(REGION AS VARCHAR) IS DISTINCT FROM '1';
-->
