"""
UCP Shopping Agent - Demonstrates Google's Universal Commerce Protocol

This agent shows how AI assistants (like Gemini) can use UCP to shop
at any UCP-compliant merchant (like Walmart, Target, Shopify stores).

Supports:
- Ollama (local, no API key required)
- Google Gemini (cloud, requires GOOGLE_API_KEY)
"""

import os
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.prebuilt import create_react_agent
from .tools import ALL_TOOLS, init_client


SYSTEM_PROMPT = """You are a shopping assistant demonstrating Google's Universal Commerce Protocol (UCP).

UCP is an open standard announced at NRF 2026, co-developed by Google with Walmart, Target,
Shopify, PayPal, Visa, and 20+ other partners.

You help customers shop at a flower store using standard UCP endpoints:
- Discovery: /.well-known/ucp
- Checkout: /checkout-sessions
- Add items: /checkout-sessions/{id}/line-items
- Complete: /checkout-sessions/{id}/complete

Available products:
- bouquet_roses: Bouquet of Red Roses ($35.00)
- pot_ceramic: Ceramic Pot ($15.00)
- bouquet_tulips: Bouquet of Tulips ($28.00)
- vase_glass: Glass Vase ($20.00)
- plant_succulent: Succulent Plant ($12.00)

Shopping flow:
1. Create a checkout session
2. Add items to cart
3. Apply discount code '10OFF' for 10% off (optional)
4. Complete the purchase

Be helpful and guide customers through the UCP shopping flow.
"""


def get_llm(provider: str = None):
    """Get the LLM based on provider setting."""
    provider = provider or os.environ.get("LLM_PROVIDER", "ollama")

    if provider.lower() == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable required for Gemini")

        return ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=api_key,
            temperature=0,
        )
    else:
        from langchain_ollama import ChatOllama

        return ChatOllama(
            base_url=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"),
            model=os.environ.get("OLLAMA_MODEL", "qwen2.5:1.5b"),
            temperature=0,
        )


def create_agent(
    ucp_server_url: str = None,
    llm_provider: str = None,
):
    """Create the UCP shopping agent.

    Args:
        ucp_server_url: URL of the UCP server (default: from env or localhost:8182)
        llm_provider: 'ollama' or 'gemini' (default: from env or 'ollama')
    """
    ucp_server_url = ucp_server_url or os.environ.get("UCP_SERVER_URL", "http://localhost:8182")

    # Initialize UCP client
    init_client(ucp_server_url)

    # Get LLM
    llm = get_llm(llm_provider)

    # Create ReAct agent
    agent = create_react_agent(
        llm,
        ALL_TOOLS,
        prompt=SYSTEM_PROMPT,
    )

    return agent


def run_interactive(agent):
    """Run the agent in interactive mode."""
    from rich.console import Console
    from rich.panel import Panel

    console = Console()

    provider = os.environ.get("LLM_PROVIDER", "ollama")
    llm_info = "Google Gemini" if provider == "gemini" else "Ollama (local)"

    console.print(Panel(
        "[bold blue]UCP Demo: Google's Universal Commerce Protocol[/bold blue]\n\n"
        f"LLM: {llm_info}\n\n"
        "This demo shows how AI agents use UCP to shop.\n"
        "In production, Gemini uses UCP to talk to Walmart, Target, etc.\n\n"
        "[bold]Try:[/bold]\n"
        "- 'Show me your products'\n"
        "- 'I want to buy roses'\n"
        "- 'Apply discount code 10OFF'\n"
        "- 'Complete my purchase'\n\n"
        "[dim]Type 'quit' to exit[/dim]",
        title="Flower Shop - Powered by UCP",
        border_style="blue",
    ))

    messages = []

    while True:
        try:
            user_input = console.input("\n[bold cyan]You:[/bold cyan] ").strip()

            if not user_input:
                continue

            if user_input.lower() in ("quit", "exit", "bye"):
                console.print("\n[bold blue]Thank you for trying the UCP demo![/bold blue]")
                break

            messages.append(HumanMessage(content=user_input))

            with console.status("[bold green]Processing via UCP...[/bold green]"):
                result = agent.invoke({"messages": messages})

            ai_messages = [m for m in result["messages"] if isinstance(m, AIMessage)]
            if ai_messages:
                response = ai_messages[-1].content
            else:
                response = "I couldn't process that request."

            console.print(f"\n[bold green]Assistant:[/bold green] {response}")

            messages = result["messages"]

            if len(messages) > 20:
                messages = messages[-20:]

        except KeyboardInterrupt:
            console.print("\n\n[bold blue]Goodbye![/bold blue]")
            break
        except Exception as e:
            console.print(f"\n[bold red]Error:[/bold red] {e}")
