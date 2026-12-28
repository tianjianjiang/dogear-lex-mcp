# Comparison records

Records that `docs/spec.md` and `docs/plan.md` ask to be kept before
testing begins.

## Listed parts

Checked on 2026-12-24. Each part listed under "Comparison set" of
`docs/spec.md` was found in the version in force on that day, and its text
was read and states what its question asks about.

- `parts-2026-12-24.txt`: the version of each part and its text without the
  XML markup
- `check_parts.py`: the script that made it

```shell
python3 comparison/check_parts.py 2026-12-24 > comparison/parts-2026-12-24.txt
```

## Gateway releases

Chosen on 2026-12-24.

| Gateway | Release | Commit | Container image |
| --- | --- | --- | --- |
| [IBM ContextForge](https://github.com/IBM/mcp-context-forge/releases/tag/v1.1.4) | v1.1.4 | `336b7f350acc61550cbad85779355df455d55fa8` | `ghcr.io/ibm/mcp-context-forge:v1.1.4` |
| [agentgateway](https://github.com/agentgateway/agentgateway/releases/tag/v1.8.1) | v1.8.1 | `b22a72a024a29699b559ea8df2deb32c7bcb4ccf` | `cr.agentgateway.dev/agentgateway:v1.8.1` |

When agentgateway reaches the server over Streamable HTTP, it by default
answers a call with an error when the server exceeds one of two limits
that a direct connection does not have:

- [10 seconds](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/crates/agentgateway/src/proxy/httpproxy.rs#L5592)
  to answer, raised by the setting
  [`backendRequestTimeout`](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/schema/config.md?plain=1#L664).
  The first request to the data service can take longer, as
  `docs/plan.md` says
- [2 MiB](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/crates/http/src/lib.rs#L56)
  for a JSON reply, raised by the setting
  [`maxBufferSize`](https://github.com/agentgateway/agentgateway/blob/b22a72a024a29699b559ea8df2deb32c7bcb4ccf/schema/config.md?plain=1#L1599)
