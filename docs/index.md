# xiaomi-vacuum-sdk

An async Python SDK for Xiaomi robot vacuums. It does two things:

- **Local control**: reads the state of the vacuum and sends it commands over your own network,
  without going through the Xiaomi cloud.
- **Maps**: turns the map file of the vacuum into a PNG, and converts between its pixels and the
  coordinates of the vacuum.

It has no device discovery, no command line and no client for the Xiaomi cloud.

## Install

```bash
pip install xiaomi-vacuum-sdk
```

It needs Python 3.13 or later.

## What you need from the vacuum

- **Its IP address.** Reserve it in your router, so that it does not change.
- **Its token**, 32 hexadecimal characters that encrypt the local connection. It is kept in the
  Xiaomi account the vacuum is paired with, and a tool such as
  [Xiaomi Cloud Tokens Extractor](https://github.com/PiotrMachowski/Xiaomi-cloud-tokens-extractor)
  reads it from there. Pairing the vacuum again changes it.
- **Its model id**, such as `xiaomi.vacuum.d109gl`. The first example below prints it.

!!! warning

    Anyone with the token can control the vacuum from your network. Keep it out of your code and
    of anything you publish.

## First connection

```python
import asyncio

from xiaomi_vacuum_sdk import MiotClient


async def main() -> None:
    client = MiotClient(host="192.0.2.10", token="ffffffffffffffffffffffffffffffff")
    try:
        info = await client.info()
        print(info.model, info.firmware_version)
    finally:
        await client.close()


asyncio.run(main())
```

Then look for the vacuum in [Vacuum models](models/index.md): its page has the address of each
property and action, and an example ready to run.

## Support

This SDK is built and maintained on personal time, on hardware bought for the purpose. If it is
useful to you, consider [sponsoring the work](https://github.com/sponsors/roquerodrigo): it keeps
the devices, the testing and the releases coming.
