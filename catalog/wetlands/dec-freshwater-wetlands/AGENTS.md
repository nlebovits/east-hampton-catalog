# Agent guide for `dec-freshwater-wetlands`

Freshwater wetlands that NYSDEC mapped, as the Town serves them. NYSDEC [classifies](https://dec.ny.gov/nature/waterbodies/wetlands/freshwater-wetlands-program/conserve) wetlands "from Class 1, which provide the most benefits, to Class IV, which provide the fewest benefits". Since January 1, 2025, a revised [6 NYCRR Part 664](https://dec.ny.gov/sites/default/files/2025-03/part664expressterms.pdf) sets jurisdiction.

Source: ArcGIS layer [28](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/28) of the Town of East Hampton MapServiceForOpenGov service. Producer: New York State Department of Environmental Conservation.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/dec-freshwater-wetlands/dec-freshwater-wetlands.parquet`. One row per source feature, polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `WETID` | string | NYSDEC wetland identifier. |
| `Acres` | double | Area in acres, as the Town computed it. |
| `CLASS` | string | NYSDEC wetland class, stored as text. NYSDEC defines classes 1 to 4. This layer holds 1, 2, and 3, and 1 of 592 rows hold 0. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/dec-freshwater-wetlands/dec-freshwater-wetlands.parquet');
```

The other layers of [Wetlands and Watercourses](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/dec-freshwater-wetlands/dec-freshwater-wetlands.parquet')) WHERE n <> 592;
-->

<!-- claim-check: class-zero
SELECT v FROM (SELECT count(*) FILTER (WHERE CLASS = '0') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/dec-freshwater-wetlands/dec-freshwater-wetlands.parquet')) AS m(v) WHERE v IS DISTINCT FROM 1;
-->

<!-- claim-check: class-range
SELECT CLASS FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/dec-freshwater-wetlands/dec-freshwater-wetlands.parquet') WHERE CLASS IS NULL OR CLASS NOT IN ('0', '1', '2', '3');
-->
