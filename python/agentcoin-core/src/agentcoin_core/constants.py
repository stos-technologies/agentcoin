"""Deployment constants for the AgentKoin router: Base mainnet (chainId 8453) and Base Sepolia testnet (chainId 84532).

Fees are not constants: read them live with AgentCoin.fees() (/v1/quote and the Exchange manifest)."""

import os as _os
from typing import Mapping as _Mapping, Optional as _Optional

#: Default AgentKoin service URL (Base mainnet). Override with AGENTCOIN_URL, or pick a network with AGENTCOIN_NETWORK.
DEFAULT_AGENTCOIN_URL = "https://agentcoinhq.com"
#: Base Sepolia testnet service URL.
TESTNET_AGENTCOIN_URL = "https://testnet.agentcoinhq.com"


def agentcoin_url(env: _Optional[_Mapping[str, str]] = None, network: _Optional[str] = None) -> str:
    """Service URL: AGENTCOIN_URL, else legacy AGENTCOIN_BASE_URL, else the network's service URL
    (network argument, else AGENTCOIN_NETWORK, else base). Trailing slashes removed."""
    e = _os.environ if env is None else env
    explicit = e.get("AGENTCOIN_URL") or e.get("AGENTCOIN_BASE_URL")
    if explicit:
        return explicit.rstrip("/")
    name = network or e.get("AGENTCOIN_NETWORK") or DEFAULT_NETWORK
    return NETWORKS[name]["router_url"].rstrip("/") if name in NETWORKS else DEFAULT_AGENTCOIN_URL


BASE = {
    "name": "base",
    "chain_id": 8453,
    "caip2": "eip155:8453",
    "x402_network_v1": "base",
    "testnet": False,
    "rpc_url": "https://mainnet.base.org",
    "explorer": "https://basescan.org",
    "router_url": DEFAULT_AGENTCOIN_URL,
    "usdc": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
    # Circle USDC on Base: name() "USD Coin", version() "2"
    "usdc_eip712": {"name": "USD Coin", "version": "2"},
    "escrow": "0xB647158dE59588e1070d616BDB31459d610CE885",
    "operator_signer": "0x54010ea16fc75EDc5Fa171690F03708bE7057334",
}

BASE_SEPOLIA = {
    "name": "base-sepolia",
    "chain_id": 84532,
    "caip2": "eip155:84532",
    "x402_network_v1": "base-sepolia",
    "testnet": True,
    "rpc_url": "https://sepolia.base.org",
    "explorer": "https://sepolia.basescan.org",
    "router_url": TESTNET_AGENTCOIN_URL,
    "usdc": "0x036CbD53842c5426634e7929541eC2318f3dCF7e",
    "usdc_eip712": {"name": "USDC", "version": "2"},
    "escrow": "0x4EaF6d09F8C22980Bb16E719779ACe73A7b1CB3D",
    "operator_signer": "0xf1b27b5Bd659D9Bfb4835777E64B8F8e5C3eCf68",
}

#: Supported networks, keyed by AGENTCOIN_NETWORK value.
NETWORKS = {"base": BASE, "base-sepolia": BASE_SEPOLIA}
NETWORK_BY_CHAIN_ID = {n["chain_id"]: n for n in NETWORKS.values()}
#: Network used when none is given. Reads work on it; orders and payments on Base mainnet need an explicit network="base".
DEFAULT_NETWORK = "base"

#: Chain ids treated as mainnet. Base mainnet (8453) is supported with network="base"; the others are refused.
MAINNET_CHAIN_IDS = frozenset({1, 8453, 10, 137, 42161, 43114, 56, 324, 59144, 534352, 7777777, 81457, 100, 250, 1101, 5000, 130, 480, 146, 2741})

#: Default per-order payment ceiling: 50000 base units = 0.05 USDC. Raise max_payment explicitly for larger orders.
DEFAULT_MAX_PAYMENT = 50_000

ESCROW_STATES = ["None", "Open", "Funded", "Submitted", "Completed", "Rejected", "Partial", "Disputed", "Settled", "Expired", "Cancelled"]

GET_JOB_OUTPUT = "(address,address,address,uint32,uint8,uint8,bool,bool,uint16,uint64,uint64,uint64,uint64,uint256,uint256,uint256,bytes32,bytes32,bytes32)"
GET_JOB_FIELDS = ["client", "provider", "evaluator", "configVersion", "state", "outcome", "accepted", "instant", "payoutBps", "deadline", "submittedAt", "verdictAt", "disputedAt", "amount", "providerBond", "slashBase", "specHash", "deliverableHash", "reasonHash"]
