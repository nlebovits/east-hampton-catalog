# Agent guide for `soils`

Soil map units in the Town, from the USDA soil survey of Suffolk County (survey area NY103). The [Web Soil Survey](https://websoilsurvey.nrcs.usda.gov/) has the current map units and their properties.

Source: ArcGIS layer [31](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/31) of the Town of East Hampton MapServiceForOpenGov service. Producer: USDA Natural Resources Conservation Service.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/soils/soils.parquet`. One row per source feature, polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `MUSYM` | string | Soil map unit symbol. For example, BgA is Bridgehampton silt loam, 0 to 2 percent slopes. MkB is Montauk loam, 3 to 8 percent slopes. |
| `Acres` | double | Area in acres, as the Town computed it. |

## Known issues

MfA and MfB are not in the current NY103 soil survey legend. MfB is the second most common symbol in the layer, with 77 polygons. The Town layer can predate the current survey.

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/soils/soils.parquet');
```

The other layers of [Conservation and Recreation](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/soils/soils.parquet')) WHERE n <> 545;
-->

<!-- claim-check: mfb
SELECT v FROM (SELECT count(*) FILTER (WHERE MUSYM = 'MfB') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/soils/soils.parquet')) AS m(v) WHERE v IS DISTINCT FROM 77;
-->

<!-- claim-check: mfb-second-most-common
SELECT MUSYM, r FROM (SELECT MUSYM, rank() OVER (ORDER BY count(*) DESC) AS r FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/soils/soils.parquet') GROUP BY MUSYM) WHERE MUSYM = 'MfB' AND r <> 2;
-->
