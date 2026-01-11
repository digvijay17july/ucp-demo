"""UCP REST Client for interacting with the flower shop server."""

import uuid
from typing import Any
import httpx


class UCPClient:
    """Client for UCP REST API."""

    def __init__(self, base_url: str = "http://localhost:8182"):
        self.base_url = base_url.rstrip("/")
        self.client = httpx.Client(base_url=self.base_url, timeout=30.0)
        self.current_checkout_id: str | None = None
        self.payment_handlers: list[dict] = []

    def _get_headers(self) -> dict[str, str]:
        """Generate required UCP headers."""
        return {
            "UCP-Agent": 'profile="https://agent.example/profile"',
            "request-signature": "test",
            "idempotency-key": str(uuid.uuid4()),
            "request-id": str(uuid.uuid4()),
            "Content-Type": "application/json",
        }

    def discover(self) -> dict[str, Any]:
        """Discover merchant capabilities."""
        response = self.client.get("/.well-known/ucp")
        response.raise_for_status()
        data = response.json()

        # Cache payment handlers
        self.payment_handlers = data.get("payment", {}).get("handlers", [])

        return data

    def get_products(self) -> list[dict]:
        """Get available products from the catalog."""
        # The server doesn't have a direct product listing endpoint,
        # but we can infer from test data what's available
        # For demo, we'll return known products
        return [
            {"id": "bouquet_roses", "title": "Bouquet of Red Roses", "price": 3500},
            {"id": "pot_ceramic", "title": "Ceramic Pot", "price": 1500},
            {"id": "bouquet_tulips", "title": "Bouquet of Tulips", "price": 2800},
            {"id": "vase_glass", "title": "Glass Vase", "price": 2000},
            {"id": "plant_succulent", "title": "Succulent Plant", "price": 1200},
        ]

    def create_checkout(
        self,
        product_id: str,
        quantity: int = 1,
        buyer_name: str = "Test User",
        buyer_email: str = "test@example.com"
    ) -> dict[str, Any]:
        """Create a new checkout session with an item."""
        payload = {
            "currency": "USD",
            "line_items": [
                {
                    "item": {"id": product_id, "title": product_id},
                    "quantity": quantity,
                }
            ],
            "payment": {
                "instruments": [],
                "handlers": self.payment_handlers,
            },
            "buyer": {
                "full_name": buyer_name,
                "email": buyer_email,
            },
        }

        response = self.client.post(
            "/checkout-sessions",
            json=payload,
            headers=self._get_headers(),
        )
        response.raise_for_status()
        data = response.json()

        self.current_checkout_id = data.get("id")
        return data

    def add_item(self, product_id: str, quantity: int = 1) -> dict[str, Any]:
        """Add an item to the current checkout."""
        if not self.current_checkout_id:
            raise ValueError("No active checkout session. Create one first.")

        # First, get current checkout state
        checkout = self.get_checkout()

        # Build updated line items
        line_items = []
        for li in checkout.get("line_items", []):
            line_items.append({
                "id": li["id"],
                "item": {"id": li["item"]["id"], "title": li["item"]["title"]},
                "quantity": li["quantity"],
            })

        # Add new item
        line_items.append({
            "item": {"id": product_id, "title": product_id},
            "quantity": quantity,
        })

        payload = {
            "id": self.current_checkout_id,
            "line_items": line_items,
            "currency": checkout["currency"],
            "payment": checkout.get("payment", {"instruments": [], "handlers": []}),
        }

        response = self.client.put(
            f"/checkout-sessions/{self.current_checkout_id}",
            json=payload,
            headers=self._get_headers(),
        )
        response.raise_for_status()
        return response.json()

    def get_checkout(self) -> dict[str, Any]:
        """Get current checkout state."""
        if not self.current_checkout_id:
            raise ValueError("No active checkout session.")

        response = self.client.get(
            f"/checkout-sessions/{self.current_checkout_id}",
            headers=self._get_headers(),
        )
        response.raise_for_status()
        return response.json()

    def apply_discount(self, code: str) -> dict[str, Any]:
        """Apply a discount code to the checkout."""
        if not self.current_checkout_id:
            raise ValueError("No active checkout session.")

        checkout = self.get_checkout()

        # Build line items
        line_items = []
        for li in checkout.get("line_items", []):
            line_items.append({
                "id": li["id"],
                "item": {"id": li["item"]["id"], "title": li["item"]["title"]},
                "quantity": li["quantity"],
            })

        payload = {
            "id": self.current_checkout_id,
            "line_items": line_items,
            "currency": checkout["currency"],
            "payment": checkout.get("payment", {"instruments": [], "handlers": []}),
            "discounts": {"codes": [code]},
        }

        response = self.client.put(
            f"/checkout-sessions/{self.current_checkout_id}",
            json=payload,
            headers=self._get_headers(),
        )
        response.raise_for_status()
        return response.json()

    def set_fulfillment(self, address: dict[str, str]) -> dict[str, Any]:
        """Set fulfillment/shipping address."""
        if not self.current_checkout_id:
            raise ValueError("No active checkout session.")

        checkout = self.get_checkout()

        # Build line items
        line_items = []
        for li in checkout.get("line_items", []):
            line_items.append({
                "id": li["id"],
                "item": {"id": li["item"]["id"], "title": li["item"]["title"]},
                "quantity": li["quantity"],
            })

        payload = {
            "id": self.current_checkout_id,
            "line_items": line_items,
            "currency": checkout["currency"],
            "payment": checkout.get("payment", {"instruments": [], "handlers": []}),
            "fulfillment": {
                "methods": [{"type": "shipping"}]
            },
            "fulfillment_address": address,
        }

        response = self.client.put(
            f"/checkout-sessions/{self.current_checkout_id}",
            json=payload,
            headers=self._get_headers(),
        )
        response.raise_for_status()
        return response.json()

    def complete_checkout(self) -> dict[str, Any]:
        """Complete the checkout with mock payment."""
        if not self.current_checkout_id:
            raise ValueError("No active checkout session.")

        # Use mock payment handler
        payment_payload = {
            "payment_data": {
                "id": "instr_mock_card",
                "handler_id": "mock_payment_handler",
                "handler_name": "mock_payment_handler",
                "type": "card",
                "brand": "Visa",
                "last_digits": "4242",
                "credential": {
                    "type": "token",
                    "token": "success_token",
                },
                "billing_address": {
                    "street_address": "123 Main St",
                    "address_locality": "Anytown",
                    "address_region": "CA",
                    "address_country": "US",
                    "postal_code": "12345",
                },
            },
            "risk_signals": {
                "ip": "127.0.0.1",
                "browser": "shopping-agent",
            },
        }

        response = self.client.post(
            f"/checkout-sessions/{self.current_checkout_id}/complete",
            json=payment_payload,
            headers=self._get_headers(),
        )
        response.raise_for_status()
        data = response.json()

        # Clear checkout after completion
        self.current_checkout_id = None

        return data

    def close(self):
        """Close the HTTP client."""
        self.client.close()
