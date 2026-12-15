# Agent guide for `pep-cnras`

Critical Natural Resource Areas (CNRA) of the [Peconic Estuary Partnership](https://www.peconicestuary.org/). The Partnership's management plan uses CNRAs to protect high quality habitats. The layer covers the whole estuary, not only the Town.

Source: ArcGIS layer [24](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/24) of the Town of East Hampton MapServiceForOpenGov service. Producer: Peconic Estuary Partnership.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/pep-cnras/pep-cnras.parquet`. One row per source feature, multipolygon and polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `SITENAME` | string | Site name. |
| `LABEL` | string | Map label number, as text. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/pep-cnras/pep-cnras.parquet');
```

The other layers of [Conservation and Recreation](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/pep-cnras/pep-cnras.parquet')) WHERE n <> 17;
-->
