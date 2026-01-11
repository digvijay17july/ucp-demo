"""LangChain Agent for UCP Shopping."""

import os
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
from .tools import ALL_TOOLS, init_client


SYSTEM_PROMPT = """You are a helpful shopping assistant for a flower shop. You help customers:

1. Browse products - Show them what's available
2. Add items to cart - Help them build their order
3. Apply discounts - Use code '10OFF' for 10% off
4. Complete purchases - Process their orders

Available products in the flower shop:
- bouquet_roses: Bouquet of Red Roses ($35.00)
- pot_ceramic: Ceramic Pot ($15.00)
- bouquet_tulips: Bouquet of Tulips ($28.00)
- vase_glass: Glass Vase ($20.00)
- plant_succulent: Succulent Plant ($12.00)

Always be helpful and guide customers through the shopping process.
When a customer wants to buy something, first create a checkout, then add items, and finally complete the purchase.

If the customer mentions a discount code or asks about discounts, tell them about the '10OFF' code for 10% off.
"""


def create_agent(
    ollama_base_url: str = "http://localhost:11434",
    model: str = "qwen2.5:1.5b",
    ucp_server_url: str = "http://localhost:8182",
):
    """Create the shopping agent."""
    # Initialize UCP client
    init_client(ucp_server_url)

    # Initialize Ollama LLM
    llm = ChatOllama(
        base_url=ollama_base_url,
        model=model,
        temperature=0,
    )

    # Create agent using langgraph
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

    console.print(Panel(
        "[bold green]Welcome to the Flower Shop![/bold green]\n\n"
        "I'm your shopping assistant. I can help you:\n"
        "- Browse our products\n"
        "- Add items to your cart\n"
        "- Apply discount codes (try '10OFF'!)\n"
        "- Complete your purchase\n\n"
        "[dim]Type 'quit' or 'exit' to leave[/dim]",
        title="Shopping Assistant",
        border_style="green",
    ))

    messages = []

    while True:
        try:
            user_input = console.input("\n[bold blue]You:[/bold blue] ").strip()

            if not user_input:
                continue

            if user_input.lower() in ("quit", "exit", "bye"):
                console.print("\n[bold green]Thank you for visiting! Goodbye![/bold green]")
                break

            # Add user message
            messages.append(HumanMessage(content=user_input))

            # Run agent
            result = agent.invoke({"messages": messages})

            # Get the last AI message
            ai_messages = [m for m in result["messages"] if isinstance(m, AIMessage)]
            if ai_messages:
                response = ai_messages[-1].content
            else:
                response = "I'm sorry, I couldn't process that."

            # Display response
            console.print(f"\n[bold green]Assistant:[/bold green] {response}")

            # Update messages with response
            messages = result["messages"]

            # Keep history manageable
            if len(messages) > 20:
                messages = messages[-20:]

        except KeyboardInterrupt:
            console.print("\n\n[bold green]Goodbye![/bold green]")
            break
        except Exception as e:
            console.print(f"\n[bold red]Error:[/bold red] {e}")
