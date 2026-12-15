# Agent guide for `nwi-wetlands`

National Wetlands Inventory (NWI) polygons, clipped by the Town to the Town area. The ATTRIBUTE column is a Cowardin classification code. The [NWI classification codes](https://www.fws.gov/program/national-wetlands-inventory/classification-codes) page decodes it.

Source: ArcGIS layer [29](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/29) of the Town of East Hampton MapServiceForOpenGov service. Producer: U.S. Fish and Wildlife Service, National Wetlands Inventory.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/nwi-wetlands/nwi-wetlands.parquet`. One row per source feature, polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `ATTRIBUTE` | string | Cowardin classification code. The first letter is the system. E is Estuarine, P is Palustrine, M is Marine, L is Lacustrine, and R is Riverine. |
| `Acres` | double | Area in acres, as the Town computed it. |

## Known issues

173 rows hold the ATTRIBUTE value U. The NWI code list does not define U as a wetland class, and the Town does not explain it. Marine (M) and U rows cover 260,242 of the 288,543 acres in the layer. The Marine system is open ocean in the Cowardin classification. Exclude M and U before you total wetland area.

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/nwi-wetlands/nwi-wetlands.parquet');
```

The other layers of [Wetlands and Watercourses](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/nwi-wetlands/nwi-wetlands.parquet')) WHERE n <> 2625;
-->

<!-- claim-check: attr-u
SELECT v FROM (SELECT count(*) FILTER (WHERE ATTRIBUTE = 'U') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/nwi-wetlands/nwi-wetlands.parquet')) AS m(v) WHERE v IS DISTINCT FROM 173;
-->

<!-- claim-check: mu-acres
INSTALL spatial; LOAD spatial;
SELECT v FROM (SELECT round(sum(ST_Area(geometry)) FILTER (WHERE left(ATTRIBUTE, 1) IN ('M', 'U')) / 43560)::BIGINT FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/nwi-wetlands/nwi-wetlands.parquet')) AS m(v) WHERE v IS DISTINCT FROM 260242;
-->

<!-- claim-check: total-acres
INSTALL spatial; LOAD spatial;
SELECT v FROM (SELECT round(sum(ST_Area(geometry)) / 43560)::BIGINT FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/nwi-wetlands/nwi-wetlands.parquet')) AS m(v) WHERE v IS DISTINCT FROM 288543;
-->
