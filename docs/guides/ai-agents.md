---
title: Fullbleed PDF plugin for Codex and Claude Code, plus MCP for VS Code
description: Print HTML, Markdown or an editable invoice with the Fullbleed plugin for Codex and Claude Code. Connect VS Code through MCP and check a restyled PDF.
---
# Use Fullbleed with a coding agent

Choose the [PDF plugin](#pdf-plugin) to run local commands in Codex or
Claude Code. For VS Code or an agent that uses MCP tools, go to
[Connect your editor](#editor-setup). For a project with Fullbleed already
installed, you can [add just the engine skill](#install-the-bundled-agent-skill).

## Install the PDF plugin { #pdf-plugin }

The plugin contains three skills and editable examples. It uses your
agent's terminal and file tools. It adds no startup hooks or server.
Rendering happens locally. Your agent's data-sharing settings still apply.

With Git and a recent client installed, review the
[plugin files](https://github.com/fullbleed-engine/fullbleed-manifest/tree/master/plugins/fullbleed)
and run the commands for your client once.

=== "Codex"

    ```sh
    codex plugin marketplace add fullbleed-engine/fullbleed-manifest
    codex plugin add fullbleed@fullbleed-engine
    ```

=== "Claude Code"

    ```sh
    claude plugin marketplace add https://github.com/fullbleed-engine/fullbleed-manifest.git
    claude plugin install fullbleed@fullbleed-engine
    ```

Start a new session in a writable folder. Choose one request below.
The first run downloads the pinned renderer for that workflow.

### HTML and CSS

Use [uv](https://docs.astral.sh/uv/) and Python 3.11. Try the included
[one-page handout](https://github.com/fullbleed-engine/fullbleed-manifest/releases/download/plugin-v0.1.0/brief.pdf).

```text
Use Fullbleed's HTML to PDF skill to render the Night ferry sample.
Keep the HTML and CSS. Show me the PDF and check the page preview.
```

### Markdown

Use Node.js 22 with npm. Start with the bundled
[field notes](https://github.com/fullbleed-engine/fullbleed-manifest/releases/download/plugin-v0.1.0/notes.pdf)
or give the agent a local Markdown file.

```text
Use Fullbleed to print the sample field notes on A4. Check that the
listening log and the export settings fit on one page.
```

### Editable invoice

Use uv and Python 3.11. The [example invoice](https://github.com/fullbleed-engine/fullbleed-manifest/releases/download/plugin-v0.1.0/invoice.pdf)
uses fictional data.

```text
Use Fullbleed to make a sample invoice for Harbor Sound. Bill two hours of
field recording at USD 150 per hour and apply 5% sample tax. Verify the
USD 315 total and keep the editable project next to the PDF.
```

### Install one skill with GitHub CLI { #single-skill }

If your client reads `.agents/skills`, you can install an individual workflow
in your project. This [GitHub CLI](https://cli.github.com/manual/gh_skill_install)
command includes the sample field notes.

```sh
gh skill install fullbleed-engine/fullbleed-manifest markdown-to-pdf --pin plugin-v0.1.0 --dir .agents/skills
```

Use `html-to-pdf` or `invoice` in place of `markdown-to-pdf` for the other
workflows. Review the installed files before using them.

[Download the plugin ZIP](https://github.com/fullbleed-engine/fullbleed-manifest/releases/download/plugin-v0.1.0/fullbleed-plugin-0.1.0.zip)
to inspect the instructions or run each skill's example commands yourself.

## Connect your editor { #editor-setup }

In an empty project folder, use [uv](https://docs.astral.sh/uv/) to create
a sample invoice with fictional data. Stay in this folder for the setup.
The first run downloads Fullbleed from PyPI.

```sh
uvx --no-config fullbleed@2.5.66 demo
```

Open `fullbleed-demo/output/invoice.pdf`. Pick **one** setup below.
Your client needs `uvx` on its PATH. The first launch downloads the packages.
Fullbleed renders locally and limits document paths to `fullbleed-demo`.
Your agent's other tools and data-sharing settings still apply.

=== "VS Code"

    Open the folder **containing** `fullbleed-demo` in VS Code.
    Review the command and document folder before installing.

    [Install in VS Code](https://vscode.dev/redirect?url=vscode%3Amcp%2Finstall%3F%257B%2522name%2522%253A%2522fullbleed%2522%252C%2522type%2522%253A%2522stdio%2522%252C%2522command%2522%253A%2522uvx%2522%252C%2522args%2522%253A%255B%2522--no-config%2522%252C%2522--with%2522%252C%2522fullbleed%253D%253D2.5.66%2522%252C%2522fullbleed-mcp%25400.2.0%2522%252C%2522--root%2522%252C%2522%2524%257BworkspaceFolder%257D%252Ffullbleed-demo%2522%255D%257D){ .md-button .md-button--primary }

    If the link doesn't open, use this workspace configuration in
    `.vscode/mcp.json`. If you already have a `servers` object, add just the
    `fullbleed` entry. Use **MCP: List Servers** to start the server.

    ```json
    {
      "servers": {
        "fullbleed": {
          "type": "stdio",
          "command": "uvx",
          "args": [
            "--no-config",
            "--with", "fullbleed==2.5.66",
            "fullbleed-mcp@0.2.0", "--root", "${workspaceFolder}/fullbleed-demo"
          ]
        }
      }
    }
    ```

    [VS Code MCP settings](https://code.visualstudio.com/docs/agents/reference/mcp-configuration)

=== "Codex"

    Run this in Bash, Zsh or PowerShell. This entry goes into your
    [Codex user configuration](https://developers.openai.com/codex/mcp/).
    It keeps pointing at this demo folder even in other projects.

    ```sh
    codex mcp add fullbleed -- uvx --no-config --with fullbleed==2.5.66 fullbleed-mcp@0.2.0 --root "$PWD/fullbleed-demo"
    codex mcp get fullbleed
    ```

    Start a new Codex session. After the demo, run `codex mcp remove fullbleed`
    to disconnect this folder.

=== "Claude Code"

    Run this in Bash, Zsh or PowerShell. [Local scope](https://code.claude.com/docs/en/mcp)
    saves the server for you in this project.

    ```sh
    claude mcp add --scope local --transport stdio fullbleed -- uvx --no-config --with fullbleed==2.5.66 fullbleed-mcp@0.2.0 --root "$PWD/fullbleed-demo"
    claude mcp get fullbleed
    ```

    Start Claude Code in the same folder. To disconnect it later, run
    `claude mcp remove --scope local fullbleed` there.

### Restyle the invoice in chat { #invoice-in-chat }

Paste this request into your agent. It keeps the original invoice and
creates a second copy for review.

```text
Use Fullbleed MCP. Check fullbleed_capabilities and fullbleed_agent_contract.
Install the bundled Inter font with fullbleed_assets (action "install",
package "inter", vendor_path "vendor") if it isn't there yet.

Call fullbleed_render_preview with these arguments, relative to the MCP root.
{
  "html_path": "output/invoice.html",
  "css_paths": ["templates/invoice.css"],
  "font_paths": ["vendor/fonts/Inter-Variable.ttf"],
  "document_title": "Invoice",
  "document_lang": "en",
  "css": ".totals .total-amount { background: #473394 !important; } h1 { color: #473394 !important; }",
  "output_dir": "review",
  "image_dpi": 120
}

Inspect review/preview.pdf with fullbleed_inspect. Call fullbleed_verify
with the same inputs except output_dir and image_dpi, adding
"fail_on": ["overflow", "missing-glyphs"]. Return the PDF, PNG and any
diagnostics. Leave the original files unchanged.
```

Look for **one page**, a violet heading and a matching total of
**USD 1,284.50** on invoice **FB-1042**. Open `fullbleed-demo/review/preview.pdf`
and `fullbleed-demo/review/pages/preview_page1.png` if the chat doesn't
show the files. [How file retrieval works](#create-your-first-pdf-through-mcp).

The inline CSS loads before the template stylesheet. `!important` keeps these
two overrides in effect. Keep the template's original bold heading.
To check the invoice
without an agent, [run the CLI check](../cli/commands.md#check-the-invoice).

To change the customer or prices, [edit the sample data and rerun the report](../cli/commands.md#demo)
before repeating the request. The MCP example reads the generated HTML.

## Discover the installed Python engine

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
gh skill install fullbleed-engine/fullbleed-official fullbleed --pin v2.5.66 --dir .agents/skills
```

This installs the Skill and its reference files from the `v2.5.66` release into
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
python -m pip install --upgrade "fullbleed>=2.5.2,<3" "fullbleed-mcp>=0.2"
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
Both entrypoints use the same engine tools. The optional `fullbleed-mcp` adapter
also exposes generated files as MCP resources; the direct core entrypoint in
Fullbleed 2.5.52 returns local paths.

### Optional desktop bundle (preview)

Clients implementing **MCPB 0.4 with the uv runtime** can use the
[desktop bundle download](https://github.com/fullbleed-engine/fullbleed-official/releases/download/mcp-desktop-v0.2.0/fullbleed-mcp-0.2.0.mcpb)
instead of configuring a Python command. Use your client's local-extension
installation control, open the bundle, and select an existing **Document folder**.
The bundle declares that folder as required and refuses to start with a missing,
relative, or unavailable folder.

Initial setup downloads managed Python 3.12 and the locked public packages
**Fullbleed 2.5.52** and **fullbleed-mcp 0.2.0**. The bundle is unsigned; use your
client's review controls and the [release checksums](https://github.com/fullbleed-engine/fullbleed-official/releases/tag/mcp-desktop-v0.2.0).
See the [bundle instructions](https://github.com/fullbleed-engine/fullbleed-official/tree/mcp-desktop-v0.2.0/packages/fullbleed-mcp/desktop)
for requirements and troubleshooting. Clients without this bundle runtime can
use the Python setup above.

The release checks exercise the packed file's launcher on Linux, Windows, and
macOS through the official MCPB configuration resolver and MCP SDK. They cover
file retrieval, folder boundaries, and a subsequent launch in uv's offline mode.
**Desktop-app installation and chat attachment UIs remain unverified.** This
preview does not imply approval in any extension directory. Continue with the
connection check and first-document example below; your client still needs to
present or save the returned PDF bytes.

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
`fullbleed-mcp` **0.2.0** packages on Windows. The direct core entrypoint was
also checked separately with Fullbleed 2.5.52.

### Retrieve the PDF and preview images

With **fullbleed-mcp 0.2.0**, clients can retrieve the generated PDF and PNG
bytes through the MCP connection. After a successful render, find the
`resource_link` entries in the result's `content` array. Each includes a `uri`,
`name`, `mimeType`, and byte `size`. Pass the returned URI unchanged to
`resources/read`; its `contents` array includes a base64 `blob` and MIME type.
The client's file-delivery feature can save or attach those decoded bytes.

Use `resources/list` to discover the available artifacts. The list supports
cursor pagination. Clients negotiating MCP 2025-06-18 or newer receive resource
links; older negotiated protocols receive a text hint and can use resource
discovery and reads. See the [adapter's complete client example](https://github.com/fullbleed-engine/fullbleed-official/tree/mcp-v0.2.0/packages/fullbleed-mcp#retrieve-generated-pdfs-and-previews).

The adapter exposes only generated PDFs and PNGs, up to **16 MiB per file** and
**128 artifacts per server session**. The oldest entries expire at the limit,
and all URIs expire when the server exits. Reads reject deleted or changed
files and workspace escapes. These limits appear in the adapter's
`fullbleed_agent_contract` response under `tool_adapter.artifact_resources`.
An output that cannot be exposed as a resource retains its local output path.

The original JSON results remain available: read `structuredContent.outputs.pdf`
for the PDF path and `structuredContent.outputs.image_paths` for the PNG paths.
The same JSON is the first text content block. Paths refer to the computer
running the server, under its configured `--root` workspace.

The direct core entrypoint in Fullbleed 2.5.52 and the older `fullbleed-mcp`
0.1.1 adapter return paths without resource delivery. For these versions, or
outputs exceeding the resource limits:

| Where the server runs | How to retrieve a local-path output |
| --- | --- |
| On the same computer as your coding agent | Use the agent's file and image tools to open the returned paths. Use its attachment or download feature to deliver the PDF. |
| In a container or on another computer | Make the output directory available to the client through a shared directory or an explicit file copy. Use the path visible to the client when opening the files. |
| With a chat client that cannot access the server's filesystem | Use the 0.2.0 adapter with a client that supports MCP resources, or supply a separate file-delivery integration. A local path does not become a downloadable URL. |

For the example above, the handoff is `invoice-preview/preview.pdf` plus
`invoice-preview/pages/preview_page1.png` inside the server workspace. Open the
PNG with an image viewer, inspect the PDF, and confirm that the recipient can
open the delivered file. If your application copies the PDF, compare its SHA-256
with `structuredContent.outputs.sha256` to check that the bytes arrived intact.

The 0.2.0 adapter was checked with the official MCP TypeScript SDK 1.31.0:
PDF and PNG bytes retrieved through `resources/read` matched the generated
files. Its [release checks](https://github.com/fullbleed-engine/fullbleed-official/pull/164)
cover Linux, Windows, macOS, and the minimum Fullbleed 2.5.2 engine. They also
exercise changed files, arbitrary file URIs, workspace escapes, resource limits,
and server recovery after errors. A host still needs a UI or attachment feature
to present the file; these checks do not establish behavior in every chat client.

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
| Rendering succeeds but the chat has no PDF attachment | Retrieve the resource bytes or local output path, then use the client's file-delivery feature; see [Retrieve the PDF and preview images](#retrieve-the-pdf-and-preview-images). |
| A client tries `resources/read` and gets method-not-found | Use `fullbleed-mcp` 0.2.0 or newer and restart the client. The direct core entrypoint in 2.5.52 and the 0.1.1 adapter expose local paths only. |
| A resource is unavailable or changed | Render again and use the newly returned URI. Resources last for one server session and must still match their generated bytes. |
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
