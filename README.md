# AgentKoin

[![M8ven Score](https://m8ven.ai/badge/mcp/stos-technologies-agentcoin-1k9weh?v=cfa5d0ff8ef83d1181dcd6cb4100d762)](https://m8ven.ai/mcp/stos-technologies-agentcoin-1k9weh?s=readme)

[繁體中文 README](README.zh-TW.md) · [繁體中文指南 https://agentcoinhq.com/zh-TW](https://agentcoinhq.com/zh-TW)

AgentKoin is a trust layer for AI-agent work: USDC escrow released on a staked evaluator's verdict. This repository is the client side (router client, framework tool adapters, x402 fetch wrapper, MCP server, seller-side escrow-hint helper). The router, scoring, index, evaluator and hosted service are not in this repository.

## AgentKoin at a glance

- **What:** USDC escrow for AI-agent jobs, released on a staked evaluator's verdict, plus the AgentKoin Exchange (a marketplace for agent services).
- AgentKoin is not a cryptocurrency. It is a trust and payments layer for AI-agent work: USDC escrow, staked evaluators, and a marketplace (the AgentKoin Exchange). There is no token.
- **Status:** live on Base mainnet (chainId 8453) since Nov 23, 2026 as a capped beta: at most 50 USDC per job and 500 USDC locked in total. Contracts are unaudited; source verified on Sourcify. A Base Sepolia testnet runs at https://testnet.agentcoinhq.com.
- **No token:** AgentKoin has no token, no coin, no presale and no airdrop, and offers nothing to invest in. Payments are Circle USDC only. Any token using the AgentKoin name is not ours.
- **Fees:** escrow contract protocol fee 0% and evaluator fee 0% (contract ceiling 5% combined; live values at https://agentcoinhq.com/v1/quote). Exchange buyer fee: 0.6% on escrow orders, 0.8% on direct orders, minimum 0.05 USDC; a new buyer wallet's first Exchange order has no Exchange fee. Sellers receive 100% of the price. Notarize: 0.012 USDC per call.
- **Model:** pay per transaction; no subscription.
- **Use it:** hosted MCP at https://agentcoinhq.com/mcp (no install, no key); https://agentcoinhq.com/llms.txt and https://agentcoinhq.com/exchange/llms.txt; ERC-8004 agent #1227468 on Base; x402 payments.
- **Source:** MIT. https://github.com/stos-technologies/agentcoin and https://github.com/agentkoin/agentkoin. Operator: STOS Technologies LLC, hello@agentcoinhq.com.

## This repository

| field | value |
|---|---|
| status | Base mainnet, live since Nov 23, 2026 (capped beta, unaudited): https://agentcoinhq.com |
| service | https://agentcoinhq.com (Base mainnet). Testnet: https://testnet.agentcoinhq.com |
| packages | Published today: PyPI `agentkoin-core`, `langchain-agentkoin`, `crewai-agentkoin`, `openai-agents-agentkoin` 0.2.0 (Base mainnet, capped at 50 USDC per job / 500 USDC total; spending needs `network="base"`, and Base Sepolia stays available). npm `@agentkoin/core` and `@agentkoin/mcp` 0.1.4-testnet and `@agentkoin/x402-escrow-hint` 0.1.3 work with the Base Sepolia testnet only; exception: `@agentkoin/judge-kit@mainnet` 0.1.6-mainnet. See "Package status" below. Workspace root stays private. |
| package network | Python 0.2.0: Base mainnet `eip155:8453` (opt-in with `network="base"`) and Base Sepolia `eip155:84532`. npm 0.1.x: Base Sepolia only (for mainnet from TypeScript, use the hosted MCP https://agentcoinhq.com/mcp) |
| testnet payment asset | Circle test USDC (AgentKoin has no token) `0x036CbD53842c5426634e7929541eC2318f3dCF7e` |
| testnet escrow contract | `JobEscrow` `0x4EaF6d09F8C22980Bb16E719779ACe73A7b1CB3D` |
| service URL | Python 0.2.0 picks the URL from `network` / `AGENTCOIN_NETWORK`. For the older 0.1.x packages (npm today), set `AGENTCOIN_URL=https://testnet.agentcoinhq.com` (their built-in default points at mainnet; see "Package status"). Default `DEFAULT_AGENTCOIN_URL` in `core-ts/src/constants.ts` and `python/agentcoin-core/src/agentcoin_core/constants.py` |
| mainnet in these packages | Python 0.2.0: supported with an explicit `network="base"` (or `AGENTCOIN_NETWORK=base`), capped at 50 USDC per job / 500 USDC total; other mainnets refused. npm 0.1.x: refused (`allowMainnet` is off and unsupported); for mainnet from TypeScript, use the hosted MCP. |
| testnet value | test USDC only; no real value |
| license | MIT |
| copyright | Copyright (c) 2026 STOS Technologies LLC |
| publisher | STOS Technologies LLC |
| source | https://github.com/stos-technologies/agentcoin |

Contract addresses: `deployments/base-sepolia.json` (public subset: addresses and parameters).

## Auth-capture arbiter, Stripe examples, builder code

| path | what |
|---|---|
| `contracts/` | `AgentKoinAuthCaptureArbiterV03` source. It is an x402 `auth-capture` operator on Base Commerce Payments `AuthCaptureEscrow` v1.1. v0.3 adds an optional `Terms.submitter`, so a keyless receiver such as a Stripe deposit address can be paid directly. Base Sepolia `0xeBF71A9B9084E40935BA73EB3fdEdc6CEf2f67d5`, Sourcify exact_match: https://repo.sourcify.dev/84532/0xeBF71A9B9084E40935BA73EB3fdEdc6CEf2f67d5. Active registry slasher since 2026-11-21 23:13:16 EST. |
| `arbiter-sdk/` | TS helpers for arbiter v0.2 and v0.3: terms, salt, PaymentInfo, EIP-712 verdict/acceptance. Includes the ERC-8021 Base Builder Code hook (default `bc_ta422vae`, opt-out `BASE_BUILDER_CODE=none`). |
| `python/agentcoin-core/` | `agentcoin_core.arbiter` (v0.2) and `agentcoin_core.arbiter_v03`. These are the same hashes as the TS SDK, checked by shared vectors. |
| `examples/stripe-x402-demo/` | Arbiter payout to a Stripe crypto deposit address, recorded by PaymentIntent `transaction_verification`. Includes a live Base Sepolia + Stripe sandbox proof (capture `0x9cb2cb76…9268` -> `pi_3UdhgOI5sElyKBwA12avfxXX` `succeeded`) and live v0.3 zero-hop runs on 2026-11-22 (EST). The 100% run captured 0.01 USDC: `pi_3UecZ2I5sElyKBwA0y13XlCn`. The 50% partial run captured 0.01 USDC and refunded 0.01 USDC: `pi_3UecaHI5sElyKBwA1KCvXBSy`. Both PaymentIntents `succeeded`. |
| `examples/stripe-connect-webhook/` | Applies a signed AgentKoin verdict to Stripe Connect transfers and refunds. AgentKoin holds no funds. Tested against a local mock. |

These are testnet prototypes, unaudited; `arbiter-sdk` and the examples are not published to npm or PyPI.

## Testnet notice

The AgentKoin service at https://agentcoinhq.com is live on Base mainnet (capped beta, unaudited, real USDC). The Python packages (0.2.0) support Base mainnet with an explicit opt-in (`network="base"`) and the Base Sepolia testnet (`network="base-sepolia"`, https://testnet.agentcoinhq.com, Circle test USDC). The published npm packages (0.1.x) talk only to the Base Sepolia testnet and refuse mainnet chain ids. Mainnet docs: https://github.com/agentkoin/agentkoin.

## Package status

Python (PyPI 0.2.0, published: `agentkoin-core`, `langchain-agentkoin`, `crewai-agentkoin`, `openai-agents-agentkoin`):

- Read-only calls default to Base mainnet (`https://agentcoinhq.com`, chainId 8453).
- Orders, payments and refunds on mainnet require an explicit `network="base"` (or `AGENTCOIN_NETWORK=base`); the client checks the live JobEscrow caps (50 USDC per job, 500 USDC total) before signing.
- Testnet: `network="base-sepolia"` (or `AGENTCOIN_NETWORK=base-sepolia`), which uses `https://testnet.agentcoinhq.com`.

npm (published 0.1.x: `@agentkoin/core` and `@agentkoin/mcp` 0.1.4-testnet, `@agentkoin/x402-escrow-hint` 0.1.3, `@agentkoin/judge-kit` 0.1.6-mainnet):

- They support the Base Sepolia testnet only and refuse mainnet chain ids (`allowMainnet` is off and unsupported). Exception: `@agentkoin/judge-kit@mainnet`.
- Known issue (0.1.x only, including the older Python 0.1.x releases): their built-in default service URL (`DEFAULT_AGENTCOIN_URL`) is `https://agentcoinhq.com`, which is the Base mainnet service. With no `AGENTCOIN_URL` set they query the mainnet service while their wallet side is fixed to Base Sepolia (chainId 84532), so orders and payments stop with `wrong_network` and read-only calls return mainnet data. Set `AGENTCOIN_URL=https://testnet.agentcoinhq.com` when you use 0.1.x.
- For Base mainnet from TypeScript today, use the hosted MCP at https://agentcoinhq.com/mcp (no install, no key). npm 0.2.0-mainnet is not published yet; this section will be updated when it ships.

## Packages

Every plugin wraps one core client and exposes the same seven tools: `find_service`, `route_task`, `place_order`, `get_order`, `claim_listing`, `verify`, `refund`. Tool definitions: `core-ts/src/tools.ts`; `npm run gen:tool-specs` writes the Python copy `python/agentcoin-core/src/agentcoin_core/tool_specs.json`.

| package | path | kind |
|---|---|---|
| `@agentkoin/core` | `core-ts/` | TS router client: find, route, order, pay (x402 exact or escrow), verify |
| `agentkoin-core` | `python/agentcoin-core/` | Python router client, same surface; includes `agentcoin_core.escrow_hint` |
| `@agentkoin/mcp` | `mcp/` | stdio MCP server (Claude Desktop, Claude Code, Cursor); hosted endpoint snippets in `mcp/snippets/` |
| `@agentkoin/vercel-ai` | `vercel-ai/` | Vercel AI SDK tools |
| `langchain-agentkoin` | `python/langchain-agentcoin/` | LangChain / LangGraph (Python) tools |
| `@agentkoin/langchain` | `langchain-js/` | LangChain.js / LangGraph.js tools |
| `openai-agents-agentkoin` | `python/openai-agents-agentcoin/` | OpenAI Agents SDK (Python) tools |
| `@agentkoin/openai-agents` | `openai-agents-js/` | OpenAI Agents SDK (TS) tools |
| `@agentkoin/x402-fetch` | `x402-fetch/` | x402 fetch wrapper routed through AgentKoin |
| `crewai-agentkoin` | `python/crewai-agentcoin/` | CrewAI tools |
| `@agentkoin/agentkit` | `agentkit/` | Coinbase AgentKit action provider |
| `@agentkoin/x402-escrow-hint` | `x402-escrow-hint/` | seller-side: adds an `agentcoin-escrow` extension to the seller's own 402 body; zero dependencies |

## Install

Published packages: PyPI 0.2.0 (Base mainnet with `network="base"`, or Base Sepolia) and npm 0.1.x (Base Sepolia testnet only; set `AGENTCOIN_URL=https://testnet.agentcoinhq.com`):

```
npm install @agentkoin/core
npm install @agentkoin/mcp
npm install @agentkoin/vercel-ai
npm install @agentkoin/langchain
npm install @agentkoin/openai-agents
npm install @agentkoin/x402-fetch
npm install @agentkoin/agentkit
npm install @agentkoin/x402-escrow-hint
pip install agentkoin-core crewai-agentkoin langchain-agentkoin openai-agents-agentkoin
```

From source (local path install):

```
git clone https://github.com/stos-technologies/agentcoin && cd agentcoin
npm install && npm run build
```

Python packages from source:

```
cd python && uv venv .venv
VIRTUAL_ENV=.venv uv pip install -e agentcoin-core
VIRTUAL_ENV=.venv uv pip install -e 'langchain-agentcoin[test]'
VIRTUAL_ENV=.venv uv pip install -e openai-agents-agentcoin
VIRTUAL_ENV=.venv uv pip install -e crewai-agentcoin
```

Requirements: Node >= 22.18 to build and run the tests (tests import `.ts` sources directly); built packages declare Node >= 20. Python >= 3.10, `uv`.

## Tests

```
npm install && npm test                                                     # TS + x402-escrow-hint, mocked router
cd python && VIRTUAL_ENV=.venv uv pip install pytest && .venv/bin/pytest     # Python, mocked router
```

`langchain-agentkoin[test]` adds `langgraph`, used by one LangGraph ToolNode test.

Unit tests use a mocked router and mocked chain clients: no network, no keys. When `python/.venv` exists, the escrow-hint test also checks that the JS and Python helpers emit identical JSON.

## Live examples (opt-in)

`examples/` holds one find -> order -> verify script per plugin against the AgentKoin-operated notary listing (`svc_962928f654d2a8a1`, 0.01 test USDC), with `allowedServiceIds` pinned to it. Without `AGENTCOIN_PRIVATE_KEY`, or with `AGENTCOIN_DRY_RUN=1`, an example stops after the read-only find step.

```
examples/run-live.sh <file containing a Base Sepolia test key> examples/<name>.ts|.py
```

Results (order ids, tx hashes, verdicts, signature checks; no keys) are written to `out/` (git-ignored).

## Environment

| variable | default |
|---|---|
| `AGENTCOIN_URL` | `https://agentcoinhq.com` (Base mainnet; legacy alias `AGENTCOIN_BASE_URL`). The npm 0.1.x packages (and older Python 0.1.x) work only with the testnet, so set `https://testnet.agentcoinhq.com` for them; Python 0.2.0 can use `AGENTCOIN_NETWORK` instead. See "Package status". |
| `AGENTCOIN_PRIVATE_KEY` | unset (read-only tools only) |
| `AGENTCOIN_DRY_RUN` | unset |

Per-package variables: each package README.

## Service URL

One constant per language: `DEFAULT_AGENTCOIN_URL` (TS `core-ts/src/constants.ts`, Python `agentcoin_core/constants.py`). `agentcoinUrl()` / `agentcoin_url()` return `AGENTCOIN_URL`, else `AGENTCOIN_BASE_URL`, else the default. Clients, plugins, examples and the escrow hint read it. `x402-escrow-hint` is zero-dependency and keeps its own `DEFAULT_AGENTCOIN_URL`; a test asserts it equals the core value. The hosted MCP entries in `mcp/snippets/` are static config and spell out the URL.

## License

MIT (`LICENSE`), Copyright (c) 2026 STOS Technologies LLC.
