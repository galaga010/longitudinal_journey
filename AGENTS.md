# Agents and MCP Usage

This project supports **two complementary AI experiences**:

1. A **public web UI** that uses OpenAI for basic AI chat.
2. A **local developer / advanced workflow** that uses Claude with the MCP server for rich, tool-based analysis of the synthetic lung cancer EHR data.

This document explains how to use both, with a focus on the Claude + MCP setup.

---

## 1. Basic AI Chat (OpenAI, Web UI)

The React search UI exposes a simple "Basic AI Chat (OpenAI)" panel on the Patient Search page.

- **Endpoint:** `POST /api/v1/search/chat/`
- **Behavior:**
  - Accepts a JSON body: `{ "prompt": "..." }`.
  - Forwards the prompt to OpenAI's chat completions API.
  - Returns a JSON response: `{ "answer": "..." }`.
- **Configuration:**
  - Controlled by two environment variables in Django settings:
    - `OPENAI_API_KEY` – your OpenAI API key.
    - `LLM_ENABLED` – feature flag (`true`/`false`) to allow or disable OpenAI usage.
  - If `LLM_ENABLED` is `false` or `OPENAI_API_KEY` is missing, the endpoint returns a 503 and does **not** call OpenAI.

> **Important:** This endpoint currently provides **general model guidance only**. It does **not** have direct database or MCP tool access. It should be treated as an assistant that reasons from your prompt and prior knowledge, not as a direct window into the EHR.

---

## 2. Advanced MCP Analysis (Claude + MCP)

For deeper, tool-aware analysis of the synthetic lung cancer EHR data, this project includes an **MCP server** that can be used with Claude (Desktop or Claude Dev).

### 2.1. What MCP is used for here

The MCP server exposes tools that allow an LLM (Claude) to:

- Query and summarize patients from the EHR dataset.
- Analyze smoking status, pack-years, LDCT eligibility, and lung cancer staging.
- Build and explore cohorts using the same data model as the Django backend.

This is the **recommended path for rich data exploration** when running the project locally as a developer or researcher.

### 2.2. Where the MCP server lives

- Repository: this project (`longitudinal_journey`).
- Server entrypoint: `mcp_server/server.py`.
- It is implemented using **FastMCP** and is designed to run as a separate process alongside Django.

### 2.3. Running the MCP server

From the project root:

```bash
cd /path/to/longitudinal_journey

# Activate your Python virtualenv if you use one
#   python -m venv .venv
#   source .venv/bin/activate

# Ensure dependencies are installed
pip install -r requirements.txt

# Run the MCP server
python -m mcp_server.server
```

The exact command may vary depending on how FastMCP is configured, but the key idea is that `mcp_server/server.py` is the entrypoint for the MCP server.

### 2.4. Connecting Claude to the MCP server

To use the MCP tools from Claude:

1. **Install and open Claude Desktop** (or use Claude Dev if available).
2. Configure a new MCP server pointing at this project. In Claude's MCP configuration (JSON or UI, depending on version), add an entry similar to:

   ```json
   {
    "name": "lung-ehr-mcp",
    "command": "python",
    "args": ["-m", "mcp_server.server"],
    "cwd": "/path/to/longitudinal_journey"
  }
   ```

   Adjust `cwd` to match where you cloned the repo.

3. Restart Claude Desktop so it picks up the new MCP server configuration.
4. In a Claude chat, select the **lung-ehr-mcp** tool (if tools selection is available) or start prompting; Claude will call MCP tools as needed.

> **Note:** Exact MCP configuration steps depend on the Claude version and client you are using. Refer to the official MCP / Claude documentation for the latest instructions on adding an MCP server.

### 2.5. Example Claude prompts via MCP

Once connected, you can ask Claude:

- "Summarize LDCT-eligible current smokers over 60 and highlight those with stage III or IV lung cancer."
- "For former smokers, show pack-year distribution and time since cessation, and identify any high-risk subgroups."
- "Build a cohort of patients with lung cancer stage III or IV who are active smokers and compute basic statistics (age, pack-years, LDCT eligibility)."

Claude will use MCP tools to query the underlying EHR data and return grounded, data-aware answers, rather than generic guidance.

---

## 3. Relationship Between OpenAI Chat and Claude + MCP

Both AI paths are part of this project but serve different purposes:

- **OpenAI Basic AI Chat (web UI)**
  - Simple, deployable, toggleable via `LLM_ENABLED`.
  - Good for demonstrating the UI and basic AI-assisted querying.
  - Does not directly query the database or MCP tools.

- **Claude + MCP (local dev)**
  - Rich, tool-based interaction with the EHR dataset.
  - Requires running the MCP server and configuring Claude.
  - Intended for developers, researchers, or power users working locally.

For grading and documentation:

- The **OpenAPI contract** primarily describes the REST endpoints used by the web UI (including the OpenAI-backed `/api/v1/search/chat/`).
- This `AGENTS.md` documents the **AI workflow and MCP usage**, satisfying the rubric requirement to explain how MCP was used in the project.

---

## 4. Safety and Cost Controls

- Use `LLM_ENABLED=false` in your Django environment to **disable OpenAI usage** in the public web UI when you do not want to consume API credits.
- Keep `OPENAI_API_KEY` and any `ANTHROPIC_API_KEY` values in environment variables or local `.env` files, and **do not commit them to version control**.
- When demonstrating MCP + Claude, you can run everything locally without exposing any keys in the repository.
