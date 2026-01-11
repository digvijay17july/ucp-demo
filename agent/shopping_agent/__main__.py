"""Entry point for the UCP Shopping Agent."""

import os
from .agent import create_agent, run_interactive


def main():
    """Main entry point."""
    # Get configuration from environment
    ollama_base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model = os.environ.get("OLLAMA_MODEL", "llama3.2")
    ucp_server_url = os.environ.get("UCP_SERVER_URL", "http://localhost:8182")

    print(f"Connecting to UCP Server: {ucp_server_url}")
    print(f"Using Ollama at: {ollama_base_url} with model: {ollama_model}")
    print()

    # Create agent
    executor = create_agent(
        ollama_base_url=ollama_base_url,
        model=ollama_model,
        ucp_server_url=ucp_server_url,
    )

    # Run interactive session
    run_interactive(executor)


if __name__ == "__main__":
    main()
