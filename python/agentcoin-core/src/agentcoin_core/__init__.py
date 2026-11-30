"""AgentKoin core client for Python plugins. Base mainnet (network="base", capped beta, explicit opt-in for orders and payments)
and Base Sepolia testnet (network="base-sepolia"). No token; payments are USDC only."""
from .client import AgentCoin, PayResult, assert_chain_allowed, resolve_network
from .constants import (DEFAULT_AGENTCOIN_URL, DEFAULT_NETWORK, TESTNET_AGENTCOIN_URL, agentcoin_url, BASE, BASE_SEPOLIA, NETWORKS, DEFAULT_MAX_PAYMENT,
                        ESCROW_STATES, MAINNET_CHAIN_IDS)
from .env import as_client, from_env
from .errors import AgentCoinError
from .tools import TOOL_NAMES, TOOL_SPECS, run_tool, run_tool_json

__version__ = "0.2.0"

__all__ = ["AgentCoin", "AgentCoinError", "PayResult", "assert_chain_allowed", "resolve_network", "BASE", "BASE_SEPOLIA", "NETWORKS", "DEFAULT_NETWORK",
           "DEFAULT_AGENTCOIN_URL", "TESTNET_AGENTCOIN_URL", "agentcoin_url", "DEFAULT_MAX_PAYMENT", "ESCROW_STATES", "MAINNET_CHAIN_IDS",
           "as_client", "from_env", "TOOL_NAMES", "TOOL_SPECS", "run_tool", "run_tool_json"]
