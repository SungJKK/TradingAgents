from typing import Any

from tradingagents.llm_clients.factory import create_llm_client


def resolve_agent_llm(config: dict, agent_name: str, fallback_llm: Any) -> Any:
    override = config.get("agent_config", {}).get(agent_name)
    if not override:
        return fallback_llm
    provider = override.get("llm_provider", config["llm_provider"])
    model = override.get("model", config["quick_think_llm"])
    kwargs = {k: v for k, v in override.items() if k not in ("llm_provider", "model")}
    backend_url = kwargs.pop("backend_url", config.get("backend_url"))
    return create_llm_client(provider=provider, model=model, base_url=backend_url, **kwargs).get_llm()
