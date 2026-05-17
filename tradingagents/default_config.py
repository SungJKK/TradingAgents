import os

_TRADINGAGENTS_HOME = os.path.join(os.path.expanduser("~"), ".tradingagents")

# Single source of truth for env-var → config-key overrides. To expose
# a new config key for environment-based override, add a row here — no
# entry-point script changes required. Coercion is driven by the type
# of the existing default, so users can keep writing plain strings in
# their .env file.
_ENV_OVERRIDES = {
    "TRADINGAGENTS_LLM_PROVIDER":         "llm_provider",
    "TRADINGAGENTS_DEEP_THINK_LLM":       "deep_think_llm",
    "TRADINGAGENTS_QUICK_THINK_LLM":      "quick_think_llm",
    "TRADINGAGENTS_LLM_BACKEND_URL":      "backend_url",
    "TRADINGAGENTS_OUTPUT_LANGUAGE":      "output_language",
    "TRADINGAGENTS_MAX_DEBATE_ROUNDS":    "max_debate_rounds",
    "TRADINGAGENTS_MAX_RISK_ROUNDS":      "max_risk_discuss_rounds",
    "TRADINGAGENTS_CHECKPOINT_ENABLED":   "checkpoint_enabled",
    "TRADINGAGENTS_BENCHMARK_TICKER":     "benchmark_ticker",
}


def _coerce(value: str, reference):
    """Coerce env-var string to the type of the existing default value."""
    if isinstance(reference, bool):
        return value.strip().lower() in ("true", "1", "yes", "on")
    if isinstance(reference, int) and not isinstance(reference, bool):
        return int(value)
    if isinstance(reference, float):
        return float(value)
    return value


def _apply_env_overrides(config: dict) -> dict:
    """Apply TRADINGAGENTS_* env vars to the config dict in-place."""
    for env_var, key in _ENV_OVERRIDES.items():
        raw = os.environ.get(env_var)
        if raw is None or raw == "":
            continue
        config[key] = _coerce(raw, config.get(key))
    return config


DEFAULT_CONFIG = _apply_env_overrides({
    "project_dir": os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
    "results_dir": os.getenv("TRADINGAGENTS_RESULTS_DIR", os.path.join(_TRADINGAGENTS_HOME, "logs")),
    "data_cache_dir": os.getenv("TRADINGAGENTS_CACHE_DIR", os.path.join(_TRADINGAGENTS_HOME, "cache")),
    "memory_log_path": os.getenv("TRADINGAGENTS_MEMORY_LOG_PATH", os.path.join(_TRADINGAGENTS_HOME, "memory", "trading_memory.md")),
    # Optional cap on the number of resolved memory log entries. When set,
    # the oldest resolved entries are pruned once this limit is exceeded.
    # Pending entries are never pruned. None disables rotation entirely.
    "memory_log_max_entries": None,

    # == (stock, default) LLM settings == 
    "llm_provider": "anthropic",
    "deep_think_llm": "claude-sonnet-4-6",
    "quick_think_llm": "claude-haiku-4-5",

    # == (NEW) ==
    # Per-agent LLM overrides (all optional).
    # Keys are agent names; each entry accepts: llm_provider, model,
    # and any provider-specific kwargs (e.g. max_tokens, openai_reasoning_effort).
    # Agents with no entry fall back to quick_think_llm or deep_think_llm as today.
    #
    # Valid agent names:
    #   market_analyst, sentiment_analyst, news_analyst, fundamentals_analyst,
    #   bull_researcher, bear_researcher, research_manager, trader,
    #   aggressive_debator, neutral_debator, conservative_debator, portfolio_manager
        # llm_provider: 
            # openai, google, anthropic, xai, deepseek, qwen, qwen-cn, glm, glm-cn, 
            # minimax, minimax-cn, openrouter, ollama, azure 
        # antrhopic_effort: low, medium, high
        # open_ai_reasoning_effort: low, medium, high
        # google_thinking_level: minimal, high, etc.
    "agent_config": {
        "market_analyst": {
            "llm_provider": 'openai',
            "model": 'gpt-5.4-nano',
            "google_thinking_level": 'minimal'
        },
        "sentiment_analyst": {
            "llm_provider": 'openai',
            "model": 'gpt-5.4-nano',
            "google_thinking_level": 'minimal'
        },
        "news_analyst": {
            "llm_provider": 'openai',
            "model": 'gpt-5.4-nano',
            "google_thinking_level": 'minimal'
        },
        "fundamentals_analyst": {
            "llm_provider": 'anthropic',
            "model": 'claude-haiku-4-5',
            "anthropic_effort": 'low'
        },
        "bull_researcher": {
            "llm_provider": 'anthropic',
            "model": 'claude-haiku-4-5',
            "anthropic_effort": 'low'
        },
        "bear_researcher": {
            "llm_provider": 'anthropic',
            "model": 'claude-haiku-4-5',
            "anthropic_effort": 'low'
        },
        "research_manager": {
            "llm_provider": 'google',
            "model": 'gemini-3.1-flash-lite',
            "google_thinking_level": 'minimal'
        },
        "trader": {
            "llm_provider": 'google',
            "model": 'gemini-3.1-flash-lite',
            "google_thinking_level": 'minimal'
        },
        "aggresive_debator": {
            "llm_provider": 'google',
            "model": 'gemini-3.1-flash-lite',
            "google_thinking_level": 'minimal'
        },
        "neutral_debator": {
            "llm_provider": 'openrouter',
            "model": 'owl-alpha',
        },
        "conservative_debator": {
            "llm_provider": 'openrouter',
            "model": 'owl-alpha',
        },
        "portfolio_manager": {
            "llm_provider": 'openrouter',
            "model": 'owl-alpha',
        },
    },

    # When None, each provider's client falls back to its own default endpoint
    # (api.openai.com for OpenAI, generativelanguage.googleapis.com for Gemini, ...).
    # The CLI overrides this per provider when the user picks one. Keeping a
    # provider-specific URL here would leak (e.g. OpenAI's /v1 was previously
    # being forwarded to Gemini, producing malformed request URLs).
    "backend_url": None,
    # Provider-specific thinking configuration
    "google_thinking_level": None,      # "high", "minimal", etc.
    "openai_reasoning_effort": None,    # "medium", "high", "low"
    "anthropic_effort": None,           # "high", "medium", "low"
    # Checkpoint/resume: when True, LangGraph saves state after each node
    # so a crashed run can resume from the last successful step.
    "checkpoint_enabled": False,
    # Output language for analyst reports and final decision
    # Internal agent debate stays in English for reasoning quality
    "output_language": "English",
    # Debate and discussion settings
    "max_debate_rounds": 1,
    "max_risk_discuss_rounds": 1,
    "max_recur_limit": 100,
    # News / data fetching parameters
    # Increase for longer lookback strategies or to broaden macro coverage;
    # decrease to reduce token usage in agent prompts.
    "news_article_limit": 20,             # max articles per ticker (ticker-news)
    "global_news_article_limit": 10,      # max articles for global/macro news
    "global_news_lookback_days": 7,       # macro news lookback window
    # Search queries used by get_global_news for macro headlines. Extend or
    # replace to broaden geographic / sector coverage.
    "global_news_queries": [
        "Federal Reserve interest rates inflation",
        "S&P 500 earnings GDP economic outlook",
        "geopolitical risk trade war sanctions",
        "ECB Bank of England BOJ central bank policy",
        "oil commodities supply chain energy",
    ],
    # Data vendor configuration
    # Category-level configuration (default for all tools in category)
    "data_vendors": {
        "core_stock_apis": "yfinance",       # Options: alpha_vantage, yfinance
        "technical_indicators": "yfinance",  # Options: alpha_vantage, yfinance
        "fundamental_data": "yfinance",      # Options: alpha_vantage, yfinance
        "news_data": "yfinance",             # Options: alpha_vantage, yfinance
    },
    # Tool-level configuration (takes precedence over category-level)
    "tool_vendors": {
        # Example: "get_stock_data": "alpha_vantage",  # Override category default
    },
    # Benchmark for alpha calculation in the reflection layer.
    # ``benchmark_ticker`` (when set) overrides the suffix map for all
    # tickers; leave it None to use ``benchmark_map`` for auto-detection
    # based on the ticker's exchange suffix. SPY remains the US default
    # so the reflection label keeps reading "Alpha vs SPY" for US tickers
    # while non-US tickers get their regional index automatically.
    "benchmark_ticker": None,
    "benchmark_map": {
        ".NS":  "^NSEI",    # NSE India (Nifty 50)
        ".BO":  "^BSESN",   # BSE India (Sensex)
        ".T":   "^N225",    # Tokyo (Nikkei 225)
        ".HK":  "^HSI",     # Hong Kong (Hang Seng)
        ".L":   "^FTSE",    # London (FTSE 100)
        ".TO":  "^GSPTSE",  # Toronto (TSX Composite)
        ".AX":  "^AXJO",    # Australia (ASX 200)
        "":     "SPY",      # default for US-listed tickers (no suffix)
    },
})
