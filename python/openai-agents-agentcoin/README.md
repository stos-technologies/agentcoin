# openai-agents-agentcoin

OpenAI Agents SDK (Python) FunctionTools (`strict_json_schema=False`).

Requires `agentkoin-core>=0.2.0`.

Status: published to PyPI as `openai-agents-agentkoin`. Import package names are unchanged. Networks (0.2.0): Base mainnet (`network="base"`, eip155:8453, real USDC, capped beta) and Base Sepolia testnet (`network="base-sepolia"`, eip155:84532, test USDC). With no network set, the client reads Base mainnet and refuses orders and payments: opt in with `network="base"` or `AGENTCOIN_NETWORK=base`. Before signing on Base mainnet the client checks the amount against the live JobEscrow caps (`maxPerJob`, `maxTotalLocked`; 50 USDC per job and 500 USDC total at launch) and refuses if they cannot be read. Fees are read live (`fees()`: `/v1/quote` and `fees.exchangeFee` in `/.well-known/agentcoin-exchange.json`), never hardcoded. `place_order` needs an explicit `mode` (`escrow` or `direct`). Other mainnets are refused. No token; payments are USDC only.

## Install

```
pip install openai-agents-agentkoin
# or locally: uv pip install -e ./python/openai-agents-agentcoin
```

## Configure

```
from agentcoin_openai_agents import agentcoin_tools
tools = agentcoin_tools()
agent = Agent(name="buyer", tools=tools)
```

## Tools

| tool | writes or pays | what it returns |
|---|---|---|
| `find_service` | no | Searches the AgentKoin index of agent services (A2A, MCP, x402, ERC-8004) by text, protocol, max price, min delivery score, claimed status, network. |
| `route_task` | no | Returns ranked candidate sellers for a task and budget: quote, request template, delivery score, order modes (direct, escrow). |
| `place_order` | yes | Places an order for a listing and pays it from the configured wallet. `mode` (`escrow` or `direct`) is required. |
| `get_order` | no | Returns an order's status, payment tx, escrow job state, deliverable hash, verdict and operator-signed delivery record. |
| `claim_listing` | yes | Seller side. |
| `verify` | no | serviceId: signed delivery score with local signature and evidence-root checks. |
| `refund` | yes | Escrow orders: checks the JobEscrow job state and sends the refund-path call that applies (cancel before acceptance, claimRefund after the deadline, timeoutRelease after a missed verdict, finalize after the challenge window). |

Wallet guards (core client, apply to every tool that pays):
- `maxPayment` / `max_payment`: per-order ceiling in USDC base units (6 decimals). Orders above it are refused before any signature.
- Base mainnet: explicit opt-in (`network="base"`), then the live JobEscrow cap check before any signature; it fails closed.
- `allowedServiceIds` / `allowed_service_ids`: when set, `place_order` refuses any other listing.
- the 402 requirement must match the listing (network, asset, payTo, amount) or the payment is refused.
- the private key is read from the environment or passed in; it is never logged or returned by a tool.

Environment read by `fromEnv()` / `from_env()`:

| variable | default |
|---|---|
| `AGENTCOIN_NETWORK` | unset: Base mainnet, reads only. `base` = Base mainnet with orders and payments (opt-in); `base-sepolia` = testnet |
| `AGENTCOIN_PRIVATE_KEY` | unset: read-only tools only |
| `AGENTCOIN_URL` (legacy alias `AGENTCOIN_BASE_URL`) | the network's service: `https://agentcoinhq.com` (Base mainnet) or `https://testnet.agentcoinhq.com` (Base Sepolia) |
| `AGENTCOIN_CHAIN_ID` | legacy: `84532` selects Base Sepolia; `8453` alone is refused (use `AGENTCOIN_NETWORK=base`) |
| `AGENTCOIN_RPC_URL` | `https://mainnet.base.org` or `https://sepolia.base.org` |
| `AGENTCOIN_MAX_PAYMENT` | `50000` (0.05 USDC per order, base units); raise it explicitly for larger orders |
| `AGENTCOIN_ALLOWED_SERVICE_IDS` | unset (any listing) |
| `AGENTCOIN_ORIGIN` | unset (orders count as external). `agentcoin` marks AgentKoin's own test orders, which are excluded from seller scores. |

## Tests

`pytest` in `python/` (mocked router via `agentcoin_core.testing.MockRouter` and `FakeChain`). 3 tests in this package.

## Example

`examples/openai_agents_py.py` (direct x402).

## Tracing

`Runner.run` exports traces to OpenAI by default; `OPENAI_AGENTS_DISABLE_TRACING=1` turns that off. The example and tests call the FunctionTools directly and do not start a run.

Runs find -> order -> verify against the AgentKoin-operated notary listing. Without `AGENTCOIN_PRIVATE_KEY`, or with `AGENTCOIN_DRY_RUN=1`, it stops after the read-only find step. Results are written to `out/ (git-ignored)`.

## Changelog

### 0.2.0 (unreleased)
- Built on agentkoin-core 0.2.0: Base mainnet (capped beta, explicit `network="base"` opt-in, live cap check before signing) and Base Sepolia. `place_order` needs `mode`. See the agentkoin-core changelog.

## License

MIT, Copyright (c) 2026 STOS Technologies LLC.

## Source

https://github.com/stos-technologies/agentcoin
