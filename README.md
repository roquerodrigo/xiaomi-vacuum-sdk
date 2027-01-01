# xiaomi-vacuum-sdk

[![Sponsor](https://img.shields.io/badge/Sponsor-%E2%9D%A4-db61a2?logo=githubsponsors&logoColor=white&style=for-the-badge)](https://github.com/sponsors/roquerodrigo)

Async Python SDK for Xiaomi MIoT robot vacuums: local control over the
encrypted MIoT UDP protocol, and rendering of the cloud map blob to PNG.

Built as a focused replacement for `python-miio` + `vacuum-map-parser-xiaomi`
covering exactly the surface a vacuum integration needs — no python-miio
device classes, no CLI, no device discovery. Reference models are the Xiaomi Robot
Vacuum X20 Max (`xiaomi.vacuum.d109gl`) and S20+ (`xiaomi.vacuum.b108gl`);
the API is model-agnostic and takes MIoT property/action addresses as input.

## Install

```bash
pip install xiaomi-vacuum-sdk
```

Requires Python >= 3.13. Runtime dependencies: `cryptography`, `pillow`.

## Example

With the addresses of the X20 Max:

```python
import asyncio

from xiaomi_vacuum_sdk import ActionAddress, MiotClient, PropertyAddress


async def main() -> None:
    client = MiotClient(host="192.0.2.10", token="ffffffffffffffffffffffffffffffff")
    try:
        state = await client.get_properties({"battery_level": PropertyAddress(siid=3, piid=1)})
        print(state)

        await client.call_action(ActionAddress(siid=2, aiid=1))  # start
    finally:
        await client.close()


asyncio.run(main())
```

## Documentation

**<https://www.rodrigoroque.dev/xiaomi-vacuum-sdk/>**

- [Local control](https://www.rodrigoroque.dev/xiaomi-vacuum-sdk/local-control/): read properties,
  change settings and call actions.
- [Errors](https://www.rodrigoroque.dev/xiaomi-vacuum-sdk/errors/): what each one means.
- [Maps](https://www.rodrigoroque.dev/xiaomi-vacuum-sdk/maps/): draw the map of Xiaomi, Dreame and
  Roborock-built vacuums, and convert between its pixels and the coordinates of the vacuum.
- [Vacuum models](https://www.rodrigoroque.dev/xiaomi-vacuum-sdk/models/): the addresses of each
  model, with their values.
- [API reference](https://www.rodrigoroque.dev/xiaomi-vacuum-sdk/reference/local-control/)

## Support

This SDK is built and maintained on personal time, on hardware bought for the purpose. If it is useful to you, consider [sponsoring the work](https://github.com/sponsors/roquerodrigo) — it keeps the devices, the testing and the releases coming.

## License

MIT.
