# Agent guide for `dec-tidal-wetlands`

Tidal wetlands mapped by NYSDEC, as the Town serves them. The column names refer to 1974. The category codes come from the [NYSDEC tidal wetland categories](https://dec.ny.gov/nature/waterbodies/wetlands/tidal/categories) page.

Source: ArcGIS layer [27](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/27) of the Town of East Hampton MapServiceForOpenGov service. Producer: New York State Department of Environmental Conservation.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/dec-tidal-wetlands/dec-tidal-wetlands.parquet`. One row per source feature, polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `TWCAT74` | string | 1974 tidal wetland category. IM is Intertidal Marsh. HM is High Marsh or Salt Meadow. FM is Coastal Fresh Marsh. FC is Formerly Connected. SM is Coastal Shoals, Bars and Mudflats. LZ is Littoral Zone. AA is Adjacent Area. DS is Dredged Spoil. HL is a hole area with no tidal wetland, as TW_Desig states. |
| `ACREAGE74` | double | Area in acres, as the source records it. |
| `TW_Desig` | string | The category name, as text. |

## Known issues

LZ, AA, and HL rows cover 81,100 of the 89,024 acres in the layer. LZ is open water and AA is regulated upland. HL marks holes with no tidal wetland. Exclude them before you total tidal wetland area.

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/dec-tidal-wetlands/dec-tidal-wetlands.parquet');
```

The other layers of [Wetlands and Watercourses](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/dec-tidal-wetlands/dec-tidal-wetlands.parquet')) WHERE n <> 466;
-->

<!-- claim-check: open-acres
INSTALL spatial; LOAD spatial;
SELECT v FROM (SELECT round(sum(ST_Area(geometry)) FILTER (WHERE TWCAT74 IN ('LZ', 'AA', 'HL')) / 43560)::BIGINT FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/dec-tidal-wetlands/dec-tidal-wetlands.parquet')) AS m(v) WHERE v IS DISTINCT FROM 81100;
-->

<!-- claim-check: total-acres
INSTALL spatial; LOAD spatial;
SELECT v FROM (SELECT round(sum(ST_Area(geometry)) / 43560)::BIGINT FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/dec-tidal-wetlands/dec-tidal-wetlands.parquet')) AS m(v) WHERE v IS DISTINCT FROM 89024;
-->
