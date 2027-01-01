# Local control

[`MiotClient`][xiaomi_vacuum_sdk.MiotClient] talks to one vacuum. Everything it does is
asynchronous, and it sends one command at a time, in the order you call them.

The addresses on this page are of the X20 Max. The ones of each vacuum are in
[Vacuum models](models/index.md).

```python
from xiaomi_vacuum_sdk import ActionAddress, MiotClient, PropertyAddress

client = MiotClient(host="192.0.2.10", token="ffffffffffffffffffffffffffffffff")
```

Creating the client does not connect it: that happens on the first command. Call
`await client.close()` when you are done with it.

## Read properties

Give each address a name, and the values come back under the same names:

```python
state = await client.get_properties(
    {
        "status": PropertyAddress(siid=2, piid=2),
        "battery_level": PropertyAddress(siid=3, piid=1),
    }
)
print(state["battery_level"])
```

A property the vacuum does not have, or did not answer, comes back as `None`.

The properties are requested 15 at a time. A vacuum may not answer when the values of a request are
too long, as with lists of rooms or of saved cleanings: read those on their own, or lower
`max_per_request`.

## Change a setting

```python
await client.set_property(PropertyAddress(siid=2, piid=9), 3)  # fan speed: strong
```

Some properties take `True` or `False` and others `1` or `0`. The page of each model says which.

## Call an action

```python
await client.call_action(ActionAddress(siid=2, aiid=1))  # start
```

An action that takes an input receives it in a list, with the `piid` of each value:

```python
await client.call_action(
    ActionAddress(siid=2, aiid=16),  # clean rooms 1 and 3
    [{"piid": 15, "value": "1,3"}],
)
```

!!! note

    An answer without an error means that the vacuum received the command, not that it did what
    was asked. Some accept an input they do not understand. Read the status a few seconds later to
    be sure.

## Vacuums that predate MIoT

The first-generation Mi Robot Vacuum (`rockrobo.vacuum.v1`) has no addresses. It takes named
commands, which [`send`][xiaomi_vacuum_sdk.MiotClient.send] carries:

```python
status = await client.send("get_status")
await client.send("set_custom_mode", [60])
```

It returns the reply as the vacuum sent it.

## Timeouts and retries

Each attempt waits up to 10 seconds, and a command is tried again 3 times before it fails. That
can take 40 seconds on a vacuum that is off. Change both for a faster answer:

```python
client = MiotClient(host, token, timeout=3, retry_count=1)
```
