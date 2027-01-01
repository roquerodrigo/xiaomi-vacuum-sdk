# Errors

## Local control

Every error of the vacuum or of the connection is a [`MiotError`][xiaomi_vacuum_sdk.MiotError]:

| Error | When | What to do |
| --- | --- | --- |
| [`MiotConnectionError`][xiaomi_vacuum_sdk.MiotConnectionError] | The vacuum did not answer in time, or its answer could not be read | Check the address, the token and whether the vacuum is on |
| [`MiotDeviceError`][xiaomi_vacuum_sdk.MiotDeviceError] | The vacuum refused the command | See `code` and `message` |
| [`MiotAckTimeoutError`][xiaomi_vacuum_sdk.MiotAckTimeoutError] | The vacuum received the command and did not confirm it | Treat it as probably done, and read the status |

`MiotAckTimeoutError` is a kind of `MiotDeviceError`, so catch it first. It is common when a robot
is already moving:

```python
from xiaomi_vacuum_sdk import MiotAckTimeoutError, MiotConnectionError, MiotDeviceError

try:
    await client.call_action(start)
except MiotAckTimeoutError:
    pass  # probably started: the next read of the status tells
except MiotDeviceError as error:
    print(f"Refused with code {error.code}: {error.message}")
except MiotConnectionError:
    print("The vacuum did not answer")
```

Two others come from outside that family:

- `ValueError`, for a token that is not 32 hexadecimal characters or an empty command name.
- `OSError`, when the connection cannot be opened, such as for a host name that does not resolve.

`get_properties` does not raise for a single property the vacuum refuses: its value is `None`.

## Maps

Every error is a [`MapError`][xiaomi_vacuum_sdk.MapError]:

| Error | When |
| --- | --- |
| [`MapDecryptError`][xiaomi_vacuum_sdk.MapDecryptError] | The file could not be decrypted or decompressed. With a Xiaomi map, check the model and the device id |
| [`MapParseError`][xiaomi_vacuum_sdk.MapParseError] | The file was read, but has no map to draw, as when the vacuum is still making its first one |
