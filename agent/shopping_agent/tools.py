"""LangChain tools for UCP Shopping Agent."""

import json
from typing import Annotated
from langchain_core.tools import tool
from .ucp_client import UCPClient


# Global client instance (will be initialized by the agent)
_client: UCPClient | None = None


def init_client(base_url: str = "http://localhost:8182"):
    """Initialize the UCP client."""
    global _client
    _client = UCPClient(base_url)
    # Discover capabilities on init
    _client.discover()
    return _client


def get_client() -> UCPClient:
    """Get the UCP client instance."""
    if _client is None:
        raise RuntimeError("UCP client not initialized. Call init_client() first.")
    return _client


@tool
def discover_merchant() -> str:
    """Discover what the merchant supports - payment methods, capabilities, etc.

    Returns information about the flower shop's capabilities.
    """
    client = get_client()
    data = client.discover()

    capabilities = data.get("ucp", {}).get("capabilities", [])
    handlers = data.get("payment", {}).get("handlers", [])

    result = {
        "capabilities": [c["name"] for c in capabilities],
        "payment_handlers": [{"id": h["id"], "name": h["name"]} for h in handlers],
    }

    return json.dumps(result, indent=2)


@tool
def list_products() -> str:
    """List all available products in the flower shop catalog.

    Returns a list of products with their IDs, names, and prices.
    """
    client = get_client()
    products = client.get_products()

    result = []
    for p in products:
        result.append({
            "id": p["id"],
            "name": p["title"],
            "price_cents": p["price"],
            "price_formatted": f"${p['price'] / 100:.2f}",
        })

    return json.dumps(result, indent=2)


@tool
def create_checkout(
    product_id: Annotated[str, "The product ID to add to cart (e.g., 'bouquet_roses')"],
    quantity: Annotated[int, "Number of items to add"] = 1,
) -> str:
    """Create a new checkout session and add a product to the cart.

    This starts a new shopping session. Use this when the customer wants to start shopping.

    Args:
        product_id: The ID of the product to add
        quantity: Number of items (default 1)
    """
    client = get_client()
    data = client.create_checkout(product_id, quantity)

    totals = data.get("totals", [])
    total = next((t for t in totals if t["type"] == "total"), {"amount": 0})

    result = {
        "checkout_id": data["id"],
        "status": data["status"],
        "items": [
            {
                "name": li["item"]["title"],
                "quantity": li["quantity"],
                "price": f"${li['item'].get('price', 0) / 100:.2f}",
            }
            for li in data.get("line_items", [])
        ],
        "total": f"${total['amount'] / 100:.2f}",
    }

    return json.dumps(result, indent=2)


@tool
def add_to_cart(
    product_id: Annotated[str, "The product ID to add (e.g., 'pot_ceramic')"],
    quantity: Annotated[int, "Number of items to add"] = 1,
) -> str:
    """Add another product to the current shopping cart.

    Use this after creating a checkout to add more items.

    Args:
        product_id: The ID of the product to add
        quantity: Number of items (default 1)
    """
    client = get_client()
    data = client.add_item(product_id, quantity)

    totals = data.get("totals", [])
    total = next((t for t in totals if t["type"] == "total"), {"amount": 0})

    result = {
        "checkout_id": data["id"],
        "items": [
            {
                "name": li["item"]["title"],
                "quantity": li["quantity"],
                "price": f"${li['item'].get('price', 0) / 100:.2f}",
            }
            for li in data.get("line_items", [])
        ],
        "total": f"${total['amount'] / 100:.2f}",
    }

    return json.dumps(result, indent=2)


@tool
def view_cart() -> str:
    """View the current shopping cart contents.

    Shows all items in the cart and the total price.
    """
    client = get_client()

    if not client.current_checkout_id:
        return json.dumps({"message": "No active cart. Start shopping to create one."})

    data = client.get_checkout()

    totals = data.get("totals", [])
    subtotal = next((t for t in totals if t["type"] == "subtotal"), {"amount": 0})
    discount = next((t for t in totals if t["type"] == "discount"), None)
    total = next((t for t in totals if t["type"] == "total"), {"amount": 0})

    result = {
        "checkout_id": data["id"],
        "status": data["status"],
        "items": [
            {
                "name": li["item"]["title"],
                "quantity": li["quantity"],
                "price": f"${li['item'].get('price', 0) / 100:.2f}",
            }
            for li in data.get("line_items", [])
        ],
        "subtotal": f"${subtotal['amount'] / 100:.2f}",
        "total": f"${total['amount'] / 100:.2f}",
    }

    if discount:
        result["discount"] = f"-${discount['amount'] / 100:.2f}"

    applied_discounts = data.get("discounts", {}).get("applied", [])
    if applied_discounts:
        result["discount_codes"] = [d["code"] for d in applied_discounts]

    return json.dumps(result, indent=2)


@tool
def apply_discount_code(
    code: Annotated[str, "The discount code to apply (e.g., '10OFF')"],
) -> str:
    """Apply a discount code to the cart.

    Known discount codes: '10OFF' for 10% off.

    Args:
        code: The discount code to apply
    """
    client = get_client()
    data = client.apply_discount(code)

    totals = data.get("totals", [])
    subtotal = next((t for t in totals if t["type"] == "subtotal"), {"amount": 0})
    discount = next((t for t in totals if t["type"] == "discount"), None)
    total = next((t for t in totals if t["type"] == "total"), {"amount": 0})

    applied = data.get("discounts", {}).get("applied", [])

    result = {
        "success": len(applied) > 0,
        "applied_codes": [d["code"] for d in applied],
        "subtotal": f"${subtotal['amount'] / 100:.2f}",
        "total": f"${total['amount'] / 100:.2f}",
    }

    if discount:
        result["discount_amount"] = f"-${discount['amount'] / 100:.2f}"

    return json.dumps(result, indent=2)


@tool
def complete_purchase() -> str:
    """Complete the purchase and place the order.

    This processes the payment (using mock payment) and creates the order.
    Use this when the customer is ready to checkout.
    """
    client = get_client()
    data = client.complete_checkout()

    order = data.get("order", {})

    result = {
        "success": True,
        "status": data["status"],
        "order_id": order.get("id"),
        "order_url": order.get("permalink_url"),
        "message": "Order placed successfully! Thank you for shopping.",
    }

    return json.dumps(result, indent=2)


# Export all tools
ALL_TOOLS = [
    discover_merchant,
    list_products,
    create_checkout,
    add_to_cart,
    view_cart,
    apply_discount_code,
    complete_purchase,
]
