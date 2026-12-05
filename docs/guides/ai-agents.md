---
title: Use Fullbleed with coding agents, Agent Skills, and MCP
description: Install Fullbleed's Agent Skill directly from GitHub or export it from Python, then connect local PDF rendering and verification tools through MCP.
---
# Use Fullbleed with a coding agent

An agent can discover the actual installed version, commands, schemas, profiles, examples, and limitations before writing document code.

```bash
python -m pip install fullbleed
python -m fullbleed agent-contract --format json
python -m fullbleed capabilities --json
```

## Install the Agent Skill {#install-the-bundled-agent-skill}

The Skill teaches the agent when to select Fullbleed and how to author, render,
preview, inspect, and verify a document. It is a set of instructions and reference
files; the Python installation above supplies the rendering engine. Choose one
installation method for your project's skill directory.

### From GitHub

With a [GitHub CLI release that includes `gh skill`](https://cli.github.com/manual/gh_skill_install),
run this from your project directory:

```bash
gh skill install fullbleed-engine/fullbleed-official fullbleed --pin v2.5.2 --dir .agents/skills
```

This installs the Skill and its reference files from the `v2.5.2` release into
`.agents/skills/fullbleed`. Check the installed source and version with:

```bash
gh skill list --dir .agents/skills
```

Use the skills directory documented by your agent if it uses a different path.
GitHub's `gh skill` commands are in preview. If your CLI does not include them,
use the package export below.

### From your installed Python package

Export the bundled Skill to an absent or empty directory used by your agent:

```bash
python -m fullbleed agent export-skill .agents/skills/fullbleed --json
```

This uses the Skill shipped in your installed wheel. Both methods provide the
same [versionless guidance](https://github.com/fullbleed-engine/fullbleed-official/blob/master/skills/fullbleed/SKILL.md):
discover the installed runtime's capabilities before relying on an API or profile.
The GitHub pin selects the Skill's source revision; select your Python package
version separately when you need a reproducible environment.

## Connect through MCP

The optional stdio adapter runs locally and uses the same engine as the CLI.
Use **Fullbleed 2.5.2 or newer** for complete parameter guidance and corrected
tool side-effect hints. The strict-client schema fix introduced in 2.5.1 is
included. Install in your
[virtual environment](../getting-started/installation.md#use-a-virtual-environment):

```bash
python -m pip install --upgrade "fullbleed>=2.5.2,<3" fullbleed-mcp
python -m fullbleed --version
python -c "import sys; print(sys.executable)"
```

In your client's **stdio server** settings, use the Python executable printed
above as the command. Set its argument list to:

```json
["-m", "fullbleed_mcp", "--root", "/absolute/path/to/documents"]
```

Replace the final argument with an existing document workspace. A Windows path
can use forward slashes, such as `C:/work/documents`. The client launches this
process; no server port, API key, or separate web service is required. Document
paths passed to tools are confined to this workspace.

If your client launches the core package directly, use arguments
`["-m", "fullbleed", "mcp", "--root", "/absolute/path/to/documents"]` instead.
Both entrypoints share the runtime implementation.

### Check the connection

After restarting the client, ask it to list the Fullbleed tools and call
`fullbleed_capabilities`. The installed engine reports its version and supported
capabilities. Use `fullbleed_agent_contract` for detailed tool schemas before
constructing requests.

| Task | Tool |
| --- | --- |
| Discover the installed engine | `fullbleed_capabilities` |
| Read argument and result schemas | `fullbleed_agent_contract` |
| Render a PDF and page images | `fullbleed_render_preview` |
| Inspect the generated PDF | `fullbleed_inspect` |
| Check a document against selected diagnostics | `fullbleed_verify` |

For `fullbleed_verify`, select checks explicitly with `fail_on`, for example
`["overflow", "missing-glyphs"]`. It renders the HTML/CSS source and returns
diagnostics; `fullbleed_inspect` reads an existing PDF. Review the PNG previews
as well as those results before delivering a document.

### Create your first PDF through MCP

Ask your agent to call `fullbleed_render_preview` with these arguments:

```json
{
  "html": "<main><h1>Invoice INV-1042</h1><p>Consulting: USD 1,200.00</p></main>",
  "css": "@page { size: A4; margin: 20mm; } body { font-family: Helvetica, sans-serif; font-size: 12pt; } h1 { color: #175c52; }",
  "output_dir": "invoice-preview"
}
```

The tool creates `invoice-preview/preview.pdf` and PNG page images under
`invoice-preview/pages`, relative to the workspace configured with `--root`.
Open the PDF and inspect its preview. Then call `fullbleed_inspect` with:

```json
{"path": "invoice-preview/preview.pdf"}
```

The inspection should report one page. Call `fullbleed_verify` with the same
`html` and `css` arguments and `"fail_on": ["overflow", "missing-glyphs"]` to
check the source for those diagnostics. Keep the resulting PDF, previews, and
diagnostics together when handing off the document.

This example was checked with the public Fullbleed **2.5.52** and
`fullbleed-mcp` **0.1.1** packages on Windows, through both entrypoints above.

### Retrieve the PDF and preview images

Read `structuredContent.outputs.pdf` for the generated PDF path and
`structuredContent.outputs.image_paths` for the PNG paths. The tool also returns
the same JSON in a text content block. These paths refer to files on the computer
running the MCP server, under its configured `--root` workspace.

Fullbleed 2.5.52 with `fullbleed-mcp` 0.1.1 returns file paths and metadata;
it does not attach PDF or PNG bytes, emit `resource_link` blocks, or implement
`resources/read`. A client needs access to the server's files to open, inspect,
or attach them. A successful render alone does not create a chat attachment.

| Where the server runs | How to retrieve the output |
| --- | --- |
| On the same computer as your coding agent | Use the agent's file and image tools to open the returned paths. Use its attachment or download feature to deliver the PDF. |
| In a container or on another computer | Make the output directory available to the client through a shared directory or an explicit file copy. Use the path visible to the client when opening the files. |
| With a chat client that cannot access the server's filesystem | Supply a separate file-delivery integration supported by that client. A local path in a tool result does not become a downloadable URL. |

For the example above, the handoff is `invoice-preview/preview.pdf` plus
`invoice-preview/pages/preview_page1.png` inside the server workspace. Open the
PNG with an image viewer, inspect the PDF, and confirm that the recipient can
open the delivered file. If your application copies the PDF, compare its SHA-256
with `structuredContent.outputs.sha256` to check that the bytes arrived intact.

The verification for the versions above exercised both stdio entrypoints:
the returned paths opened locally, copied PDFs and PNGs retained their hashes,
and `resources/read` returned method-not-found (`-32601`). It also checked that
an out-of-workspace inspection returns `isError: true` and that a subsequent
valid inspection succeeds. Hosted chat clients and remote transfers were not
part of that check.

### Browse tools and deployment options

The [Fullbleed MCP listing on Glama](https://glama.ai/mcp/servers/fullbleed-engine/fullbleed-official)
provides published tool descriptions, parameter schemas, and directory evaluation
results. Use `fullbleed_agent_contract` for the capabilities of your installed
runtime.

The [adapter setup guide](https://github.com/fullbleed-engine/fullbleed-official/tree/master/packages/fullbleed-mcp)
covers Docker and registry metadata. Its development checks use the official
MCP TypeScript client to exercise tool discovery, structured results, a rendered
PDF, and a tool error.

### Troubleshoot setup

| Symptom | Next step |
| --- | --- |
| Tool discovery rejects `outputSchema.type` | Upgrade the engine to 2.5.1 or newer in the same Python environment used by the client, then restart the client. |
| The client cannot find the command or module | Use the absolute Python executable from the installation environment; check that it can run `-m fullbleed_mcp --help`. |
| A tool rejects an input or output path | Keep the document and its assets inside the configured `--root` workspace. |
| Rendering succeeds but the chat has no PDF attachment | Retrieve `structuredContent.outputs.pdf` using the client's file-delivery feature; see [Retrieve the PDF and preview images](#retrieve-the-pdf-and-preview-images). |
| A client tries `resources/read` and gets method-not-found | These versions expose tools and local artifact paths. Open the returned file with a client-side file tool. |
| A terminal appears to wait after starting the server | This is a stdio process waiting for protocol messages. Configure your MCP client to launch it. |

## Give the agent a concrete document task

> Use Fullbleed to create an invoice from my JSON. Discover the installed runtime first. Keep assets local, escape input text, render the PDF and PNG previews, inspect every page, and verify that the invoice number, line items, and total appear in the output. Return the PDF and any unresolved diagnostics.

Add the target page size, fonts, expected page count, and output profile when these matter.
For a stronger visual starting point, give the agent the
[Northstar invoice](../examples.md#styled-invoice) or
[Common Ground report](../examples.md#business-report) source bundle, including
its fonts. Ask it to preserve the design while replacing the fictional content
with your data.

## Evaluate the result

The [agent acceptance harness](https://github.com/fullbleed-engine/fullbleed-official/tree/master/agent_acceptance) and [AgentDocBench scaffold](https://github.com/fullbleed-engine/fullbleed-official/tree/master/agentdocbench) provide testable tasks and artifact checks. A generated PDF still needs output verification; successful tool calls alone do not establish document quality.
