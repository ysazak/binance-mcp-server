# SETUP 
## Install UV
-- macOS\Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
-- Windows
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

## Create Virtual environment

    # Create virtual environment and activate it
    uv venv
    .venv\Scripts\activate

    # Install dependencies
    uv add mcp[cli] httpx

# Run Locally
  ## STDIO
    uv run binance_server.py
  ## Streamable HTTP
    uv run --env-file .env.local --  fastmcp run binance_server.py   --transport http   --port 8000   --log-level INFO 

# Test MCP Server
## MCP Inspector
Run `npx @modelcontextprotocol/inspector uv run binance_server.py` command in terminal
## Claude for Desktop
Open your Claude for Desktop App configuration file (`claude_desktop_config.json`)  in a text editor. And add the mcp server like so:

    "binance": {
      "command": "uv",
      "args": [
        "--directory",
        "{folder_path}",
        "run",
        "binance_server.py"
      ]
    }

Note: Find Claude for Desktop App details on [here](https://modelcontextprotocol.io/quickstart/user) for help 

# Deploy
## FastMCP Cloud
Follow https://gofastmcp.com/deployment/fastmcp-cloud

## Cloudflare