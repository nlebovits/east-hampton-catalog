# Agent guide for `ecological-complexes`

Boundary lines of ecological complexes. 4 of the 11 lines have a name. The source spells them Atlantic Double Dunes Complex, SH Isl Harbor Bays Complex, Gardiners Island Complex, and Montauk Complex. [LWRP Section III](https://docs.dos.ny.gov/opd-lwrp/LWRP/East%20Hampton_T/Original/LWRP/Section%20III.pdf) takes the ecological complexes from a 1991 U.S. Fish and Wildlife Service study.

Source: ArcGIS layer [19](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/19) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/ecological-complexes/ecological-complexes.parquet`. One row per source feature, linestring geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `HABITATNAM` | string | Complex name, with a trailing space. A single space for 7 unnamed lines. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total length in miles.
SELECT count(*) AS n, round(sum(ST_Length(geometry)) / 5280, 1) AS miles
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/ecological-complexes/ecological-complexes.parquet');
```

The other layers of [Coastal Management](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/ecological-complexes/ecological-complexes.parquet')) WHERE n <> 11;
-->

<!-- claim-check: named
SELECT v FROM (SELECT count(*) FILTER (WHERE trim(HABITATNAM) <> '') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/ecological-complexes/ecological-complexes.parquet')) AS m(v) WHERE v IS DISTINCT FROM 4;
-->

<!-- claim-check: unnamed
SELECT v FROM (SELECT count(*) FILTER (WHERE HABITATNAM = ' ') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/ecological-complexes/ecological-complexes.parquet')) AS m(v) WHERE v IS DISTINCT FROM 7;
-->

<!-- claim-check: named-complexes
SELECT HABITATNAM FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/ecological-complexes/ecological-complexes.parquet') WHERE trim(HABITATNAM) <> '' AND trim(HABITATNAM) NOT IN ('Atlantic Double Dunes Complex', 'SH Isl Harbor Bays Complex', 'Gardiners Island Complex', 'Montauk Complex');
-->
