# Maps

The vacuum keeps its map in the Xiaomi cloud, as a file whose format depends on who built the
vacuum. The SDK reads the file and draws it. Downloading it is up to you.

| Built by | Example | Read with |
| --- | --- | --- |
| Xiaomi | X20 Max, `xiaomi.vacuum.d109gl` | [`MapRenderer.render`][xiaomi_vacuum_sdk.MapRenderer.render] |
| Dreame | X20+, `xiaomi.vacuum.c102gl` | [`DreameMapDecoder`][xiaomi_vacuum_sdk.DreameMapDecoder] |
| Roborock | Mi Robot Vacuum, `rockrobo.vacuum.v1` | [`RoborockMapDecoder`][xiaomi_vacuum_sdk.RoborockMapDecoder] |

In the examples below, `blob` is the content of the file, as `bytes`.

## Xiaomi

The file is encrypted with a key made from the model and the device id, the number the Xiaomi
account lists the vacuum under:

```python
from xiaomi_vacuum_sdk import MapRenderer

renderer = MapRenderer()
png = renderer.render(blob, model="xiaomi.vacuum.d109gl", device_id="412345678")
```

## Dreame

Decode the file, then draw the result:

```python
from xiaomi_vacuum_sdk import DreameMapDecoder, MapRenderer

map_data = DreameMapDecoder().decode(blob)
rendered = MapRenderer().render_map_data(map_data)

map_data.segments  # (MapSegment(id=1, name="Living Room", room_type=0), ...)
```

The ids in `segments` are the ones the vacuum takes to clean a room. `name` is empty for a room
that was never named.

Encrypted Dreame files, with a `,<key>` suffix, are not supported yet and raise
[`MapDecryptError`][xiaomi_vacuum_sdk.MapDecryptError].

## Roborock

```python
from xiaomi_vacuum_sdk import MapRenderer, RoborockMapDecoder

map_data = RoborockMapDecoder().decode(blob)
rendered = MapRenderer().render_map_data(map_data)
```

Newer firmware marks the rooms in the map, without their names. Obstacles, carpets and go-to paths
are not drawn.

The format is the one read by Piotr Machowski's
[vacuum-map-parser-roborock](https://github.com/PiotrMachowski/Python-package-vacuum-map-parser-roborock)
(Apache-2.0). `RoborockMapDecoder` is a separate implementation.

## Change how it looks

[`RenderOptions`][xiaomi_vacuum_sdk.RenderOptions] sets the size, the layers and the colors:

```python
from xiaomi_vacuum_sdk import Layer, MapRenderer, Palette, RenderOptions

renderer = MapRenderer(
    RenderOptions(
        scale=4,
        layers=frozenset(Layer) - {Layer.PATH},
        palette=Palette(vacuum=(200, 40, 40)),
    )
)
```

## From a pixel to the vacuum, and back

[`render_map`][xiaomi_vacuum_sdk.MapRenderer.render_map] and
[`render_map_data`][xiaomi_vacuum_sdk.MapRenderer.render_map_data] return the image with what it was
drawn from. Use it to draw over the map, or to find out where a click on it lands:

```python
rendered = renderer.render_map(blob, model="xiaomi.vacuum.d109gl", device_id="412345678")

rendered.png  # the image
rendered.map_data  # the vacuum, the charger, the path, the zones...

if rendered.map_data.vacuum is not None:
    x, y = rendered.coordinates.to_image(rendered.map_data.vacuum)

point = rendered.coordinates.to_device(120, 80)  # in millimeters
```

## In an async application

Drawing takes processor time and blocks the event loop. Run it in a thread:

```python
png = await asyncio.to_thread(renderer.render, blob, model=model, device_id=device_id)
```
