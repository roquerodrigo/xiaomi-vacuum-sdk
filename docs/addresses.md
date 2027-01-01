# Finding addresses

MIoT vacuums have no command names. Each thing they know or do has an address made of numbers:

| Number | What it is | Example on the X20 Max |
| --- | --- | --- |
| `siid` | The service, a group of related things | `3`, the battery |
| `piid` | A property of the service, which you read or write | `1`, the battery level |
| `aiid` | An action of the service, which you call | `1`, in service `2`, starts a cleaning |

So the battery level is `PropertyAddress(siid=3, piid=1)`. The numbers change from one model to
another, even between vacuums with similar names.

## When your model is not listed

1. Get the model id with [`info`][xiaomi_vacuum_sdk.MiotClient.info].
2. Open `https://home.miot-spec.com/spec/<model id>`, such as
   [the page of the X20 Max](https://home.miot-spec.com/spec/xiaomi.vacuum.d109gl). It lists the
   services of the model, with the numbers, the accepted values and whether each property can be
   read or written.
3. Read a few properties you can check by eye, such as the battery level and the status, before you
   send any command.

!!! warning

    The published list may not match the vacuum: an action can be listed and do nothing, or belong
    to a dock your vacuum does not have. Try each one while you can see it.
