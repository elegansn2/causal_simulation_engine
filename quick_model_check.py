"""Quick model connection check"""
from infrastructure.llm_client_pool import get_llm_pool

pool = get_llm_pool()
available = pool.get_available_clients()

print(f"\n=== Available Models: {len(available)} ===")
for name in available:
    client = pool.clients[name]
    print(f"  [{name}]")
    print(f"    URL: {client.config.base_url}")
    print(f"    Model: {client.config.model}")
    print(f"    Connected: {'YES' if client.is_connected else 'NO'}")

pool.shutdown()
