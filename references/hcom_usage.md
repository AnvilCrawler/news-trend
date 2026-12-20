# hcom usage for sub‑agent communication

## Overview
`hermes hcom send <topic> <message>` and `hermes hcom receive <topic>` allow typed, reliable message passing between agents. The `<topic>` is a string namespace; the `<message>` is a JSON string. Sub‑agents can `send` data after a step finishes and the orchestrator can `receive` it before the next step.

## Example
```bash
hermes hcom send fetch-output '{"AAPL":100,"MSFT":100}'
# later in orchestrator
output=$(hermes hcom receive fetch-output)
```
Use this instead of `echo`‑pipes to avoid silent failures when a receiver exits early.
