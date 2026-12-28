# Optional local MCP interface (1.1.0)

This adapter is a deterministic calculation interface, not an AI model.
It does not include credentials, transmit data to an AI service, expose an
HTTP listener, or read/write files on behalf of a client.

Python 3.11+ and the optional official MCP SDK 2.4.1 are required; install
from PyPI after release, or from the source checkout:

```sh
python -m pip install "mechfem[mcp]==1.1.0"
mechfem mcp
```

An MCP-compatible client can start a stdio subprocess with its own local
Python environment (adjust the executable path):

```json
{"command": "/path/to/venv/bin/python", "args": ["-m", "mechfem", "mcp"]}
```

Four tools are available: capabilities, schema validation, analysis of an
explicit v1 request, and the built-in verification suite (tool names start
with `mechfem_`). All declare read-only, non-destructive, closed-world and
idempotent hints. The process accepts only explicitly provided JSON data,
uses bounded resources and permits one analysis at a time. It does not
infer a material, load or restraint, change a project, execute arbitrary
commands, open a model by path or provide design certification. The host
client controls what information it sends to external services; use a local
client where needed for privacy. MCP annotations are advisory, not a
replacement for actual input validation.

An actual SDK client/server stdio test lists all tools, reads capabilities,
validates and solves a known beam, runs an analytical verification case and
checks rejection of an unsupported file-read request. It is not proof of
integration with every AI chat product. Hosted or write-capable APIs are
not part of this preview. See [the v1 contract](api.md).
