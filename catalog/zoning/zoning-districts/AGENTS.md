<!-- vale Portolan-Voice.AffirmativeNegativeEcho = NO -->
# Agent guide for `zoning-districts`

Use districts of the Town, 458 polygons. The Town states: "It was created by combining the parcel boundaries within a region demarcated by the zoning lines ... This is not the official zoning for the Town ... The Towns legal zoning is represented on the official published maps, as it is directed in the Town Code." The district codes come from [§ 255-2-10](https://ecode360.com/10414303) of the Town Code.

Source: ArcGIS layer [82](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/82) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/zoning-districts/zoning-districts.parquet`. One row per source feature, multipolygon and polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `Zoning` | string | Use district code from Town Code § 255-2-10. PC is Park and Conservation. A10, A5, A3, A2, A, and B are single-family Residence districts. MF is Multifamily. CB is Central Business. NB is Neighborhood Business. CI is Commercial-Industrial. RS is Resort. WF is Waterfront. CS is Commercial-Service. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/zoning-districts/zoning-districts.parquet');
```

The other layers of [Zoning and Overlay Districts](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/zoning-districts/zoning-districts.parquet')) WHERE n <> 458;
-->
