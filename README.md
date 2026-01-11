# UCP Demo - Flower Shop with AI Agent

A demonstration of Google's Universal Commerce Protocol (UCP) using:
- **UCP Server**: Official Python REST sample (flower shop)
- **LLM**: Ollama (local, llama3.2)
- **Agent**: LangChain with UCP tools

## Architecture

```
+-------------------+     +-------------------+     +-------------------+
|   User Chat       |---->|  LangChain        |---->|   UCP Server      |
|   (Terminal)      |     |  Agent + Ollama   |     |  (Flower Shop)    |
+-------------------+     +-------------------+     +-------------------+
                                 |
                                 v
                          +-------------------+
                          |     Ollama        |
                          |   (llama3.2)      |
                          +-------------------+
```

## Prerequisites

- Docker and Docker Compose
- About 8GB disk space (for Ollama model)

## Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# Pull the LLM model (first time only)
docker exec -it ucp-demo-ollama-1 ollama pull llama3.2

# Run the agent
docker-compose run --rm agent
```

### Option 2: Local Development

1. **Install Ollama** (https://ollama.ai)
   ```bash
   ollama pull llama3.2
   ```

2. **Start the UCP Server**
   ```bash
   cd samples/rest/python/server

   # Initialize database
   mkdir -p /tmp/ucp_test
   uv sync
   uv run import_csv.py \
       --products_db_path=/tmp/ucp_test/products.db \
       --transactions_db_path=/tmp/ucp_test/transactions.db \
       --data_dir=../test_data/flower_shop

   # Start server
   uv run server.py \
       --products_db_path=/tmp/ucp_test/products.db \
       --transactions_db_path=/tmp/ucp_test/transactions.db \
       --port=8182
   ```

3. **Run the Agent**
   ```bash
   cd agent
   uv sync
   uv run python -m shopping_agent
   ```

## Available Agent Tools

| Tool | Description |
|------|-------------|
| `discover_merchant` | Get merchant capabilities and payment methods |
| `list_products` | Show all available products |
| `create_checkout` | Start a new cart with a product |
| `add_to_cart` | Add more items to cart |
| `view_cart` | See current cart contents |
| `apply_discount_code` | Apply discount (try "10OFF") |
| `complete_purchase` | Process payment and place order |

## Project Structure

```
ucp-demo/
├── docker-compose.yml      # Docker orchestration
├── Dockerfile.server       # UCP server container
├── Dockerfile.agent        # Agent container
├── sdk/python/             # Official UCP Python SDK
├── samples/                # Official UCP samples
│   └── rest/python/
│       ├── server/         # Flower shop server
│       └── test_data/      # Sample product data
├── agent/                  # LangChain shopping agent
│   ├── pyproject.toml
│   └── shopping_agent/
│       ├── __init__.py
│       ├── __main__.py     # Entry point
│       ├── agent.py        # LangChain agent setup
│       ├── tools.py        # UCP tools for LangChain
│       └── ucp_client.py   # UCP REST client
└── scripts/
    └── start-server.sh     # Server startup script
```

## UCP Endpoints Used

- `GET /.well-known/ucp` - Discovery (capabilities, payment handlers)
- `POST /checkout-sessions` - Create checkout
- `PUT /checkout-sessions/{id}` - Update checkout (add items, discounts)
- `GET /checkout-sessions/{id}` - Get checkout state
- `POST /checkout-sessions/{id}/complete` - Complete with payment

## Troubleshooting

**Ollama not responding:**
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama container
docker-compose restart ollama
```

**UCP Server errors:**
```bash
# Check server logs
docker-compose logs ucp-server

# Verify discovery endpoint
curl http://localhost:8182/.well-known/ucp
```

## References

- [UCP Specification](https://ucp.dev)
- [UCP Python SDK](https://github.com/Universal-Commerce-Protocol/python-sdk)
- [UCP Samples](https://github.com/Universal-Commerce-Protocol/samples)
- [LangChain](https://python.langchain.com/)
- [Ollama](https://ollama.ai)
