# UCP Demo: Understanding Google's Universal Commerce Protocol

A hands-on demonstration of **Google's Universal Commerce Protocol (UCP)** announced at NRF 2026.

> "UCP is an open-source standard designed to power the next generation of agentic commerce."
> — Google Developers Blog

This demo helps you understand how UCP works by running a complete AI shopping flow locally.

---

## What This Demo Shows

```
┌─────────────────────────────────────────────────────────────────┐
│  This is what Gemini + Walmart will look like at scale         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌─────────────┐     ┌─────────────┐     ┌─────────────┐      │
│   │    You      │────►│  AI Agent   │────►│  UCP Server │      │
│   │  (Terminal) │     │  (LangChain)│     │(Flower Shop)│      │
│   └─────────────┘     └──────┬──────┘     └─────────────┘      │
│                              │                                   │
│                              ▼                                   │
│                       ┌─────────────┐                           │
│                       │     LLM     │                           │
│                       │Ollama/Gemini│                           │
│                       └─────────────┘                           │
│                                                                  │
│   In production: Gemini talks to Walmart, Target, Shopify       │
│   In this demo: Local LLM talks to Flower Shop                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## UCP Partners (NRF 2026)

This protocol was co-developed by Google with:

| Category | Partners |
|----------|----------|
| **Retailers** | Walmart, Target, Best Buy, Macy's, Home Depot, Zalando, Flipkart |
| **Platforms** | Shopify, Etsy, Wayfair |
| **Payments** | PayPal, Visa, Mastercard, American Express, Stripe, Adyen |

---

## Quick Start

### Option 1: Local LLM (No API Key Required)

```bash
git clone https://github.com/digvijay17july/ucp-demo
cd ucp-demo
docker-compose up -d
docker exec -it ucp-demo-ollama-1 ollama pull qwen2.5:1.5b
docker-compose run --rm agent
```

### Option 2: Google Gemini

```bash
export GOOGLE_API_KEY="your-api-key"
docker-compose run --rm -e LLM_PROVIDER=gemini -e GOOGLE_API_KEY=$GOOGLE_API_KEY agent
```

---

## UCP Endpoints Demonstrated

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/.well-known/ucp` | GET | Discovery - capabilities, payment handlers |
| `/checkout-sessions` | POST | Create new checkout session |
| `/checkout-sessions/{id}/line-items` | POST | Add items to cart |
| `/checkout-sessions/{id}/discount` | POST | Apply discount codes |
| `/checkout-sessions/{id}/complete` | POST | Complete purchase |

---

## How UCP Works

### 1. Discovery
```bash
curl http://localhost:8182/.well-known/ucp
```
Returns merchant capabilities, supported payment handlers, and API version.

### 2. Create Checkout
```bash
curl -X POST http://localhost:8182/checkout-sessions
```
Returns a session ID for the shopping cart.

### 3. Add Items
```bash
curl -X POST http://localhost:8182/checkout-sessions/{id}/line-items \
  -H "Content-Type: application/json" \
  -d '{"product_id": "bouquet_roses", "quantity": 1}'
```

### 4. Complete Purchase
```bash
curl -X POST http://localhost:8182/checkout-sessions/{id}/complete \
  -H "Content-Type: application/json" \
  -d '{"payment_token": "tok_xxx"}'
```

---

## Project Structure

```
ucp-demo/
├── docker-compose.yml          # Orchestration
├── Dockerfile.server           # UCP server container
├── Dockerfile.agent            # Agent container
├── sdk/python/                 # Official Google UCP SDK
├── samples/rest/python/        # Official UCP samples (flower shop)
└── agent/shopping_agent/       # LangChain agent
    ├── agent.py                # ReAct agent setup
    ├── tools.py                # UCP tools for LangChain
    └── ucp_client.py           # UCP REST client
```

---

## Why This Matters

**Before UCP:** Every AI agent needs custom integrations for every merchant.

**With UCP:** One protocol works with any UCP-compliant merchant.

This is why Google co-developed UCP with Walmart, Target, and Shopify - to create an open standard that benefits the entire ecosystem, not just Google.

---

## References

- [UCP Specification](https://ucp.dev/)
- [Google Developers Blog: Under the Hood](https://developers.googleblog.com/under-the-hood-universal-commerce-protocol-ucp/)
- [UCP Python SDK](https://github.com/Universal-Commerce-Protocol/python-sdk)
- [TechCrunch: Google UCP Announcement](https://techcrunch.com/2026/01/11/google-announces-a-new-protocol-to-facilitate-commerce-using-ai-agents/)
- [CNBC: Google launches UCP](https://www.cnbc.com/2026/01/11/google-launches-universal-commerce-protocol-bets-on-ai-powered-retail.html)

---

## License

This demo uses Google's official UCP SDK and samples. See individual directories for license information.
