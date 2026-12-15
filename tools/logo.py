# /// script
# requires-python = ">=3.11"
# dependencies = ["duckdb>=1.1", "shapely>=2", "pillow>=10"]
# ///
"""Draw the catalog logo from the town-boundary layer.

The logo is the outline of the Town, drawn from this catalog's own data, so
it carries no Town branding. It writes catalog/_assets/logo.png. Rerun it
only when the boundary changes.

    uv run tools/logo.py
"""

from pathlib import Path

import duckdb
from PIL import Image, ImageDraw
from shapely import wkb
from shapely.geometry import MultiPolygon, Polygon

REPO = Path(__file__).resolve().parent.parent
SOURCE = (REPO / ".." / "east-hampton-staging" / "base-layers" / "town-boundary" / "town-boundary.parquet").resolve()
OUT = REPO / "catalog" / "_assets" / "logo.png"

SIZE = 256
MARGIN = 12
BACKGROUND = (31, 78, 95, 255)
SHAPE = (255, 255, 255, 255)


def polygons(geom):
    if isinstance(geom, Polygon):
        return [geom]
    if isinstance(geom, MultiPolygon):
        return list(geom.geoms)
    return [p for g in geom.geoms for p in polygons(g)]


def main() -> None:
    con = duckdb.connect()
    con.sql("INSTALL spatial; LOAD spatial;")
    rows = con.sql(f"SELECT ST_AsWKB(geometry) FROM read_parquet('{SOURCE}')").fetchall()
    shapes = [p for (blob,) in rows for p in polygons(wkb.loads(bytes(blob)))]
    xmin = min(p.bounds[0] for p in shapes)
    ymin = min(p.bounds[1] for p in shapes)
    xmax = max(p.bounds[2] for p in shapes)
    ymax = max(p.bounds[3] for p in shapes)
    # EPSG:2263 is planar feet, so one scale keeps the shape true.
    scale = (SIZE - 2 * MARGIN) / max(xmax - xmin, ymax - ymin)
    dx = (SIZE - (xmax - xmin) * scale) / 2
    dy = (SIZE - (ymax - ymin) * scale) / 2

    def px(x, y):
        return (dx + (x - xmin) * scale, SIZE - (dy + (y - ymin) * scale))

    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([0, 0, SIZE - 1, SIZE - 1], radius=40, fill=BACKGROUND)
    for poly in shapes:
        draw.polygon([px(x, y) for x, y in poly.exterior.coords], fill=SHAPE)
        for hole in poly.interiors:
            draw.polygon([px(x, y) for x, y in hole.coords], fill=BACKGROUND)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
