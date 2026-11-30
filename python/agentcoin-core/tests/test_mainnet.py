"""Base mainnet (8453) support: explicit opt-in, live cap check before signing, live fees, explicit mode. All mocked (no network)."""
import json

import httpx
import pytest
from agentcoin_core import AgentCoin, AgentCoinError, BASE, BASE_SEPOLIA, from_env, run_tool, run_tool_json
from agentcoin_core.testing import BASE as ROUTER, EXCHANGE_FEE_FIXTURE, SERVICE_ID, SETTLE_TX, MockRouter, mock_client

BODY = {"sha256": "0x" + "ab" * 32}
USDC = 1_000_000


def _signed(m):
    return [x for x in m.calls if "payment-signature" in x["headers"] or "x-payment" in x["headers"]]


def test_network_table():
    assert BASE["chain_id"] == 8453 and BASE["escrow"] == "0xB647158dE59588e1070d616BDB31459d610CE885"
    assert BASE["usdc"] == "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913" and BASE["usdc_eip712"] == {"name": "USD Coin", "version": "2"}
    assert BASE_SEPOLIA["chain_id"] == 84532 and BASE_SEPOLIA["escrow"] == "0x4EaF6d09F8C22980Bb16E719779ACe73A7b1CB3D"
    c = AgentCoin(network="base")
    assert (c.chain_id, c.caip2, c.escrow, c.usdc, c.base_url, c.mainnet_opt_in, c.testnet) == (8453, "eip155:8453", BASE["escrow"], BASE["usdc"], "https://agentcoinhq.com", True, False)


def test_default_is_mainnet_reads_only_and_order_refused_without_opt_in():
    m, c = mock_client({"net": "base"}, network=None)
    assert c.chain_id == 8453 and c.mainnet_opt_in is False
    assert any(r["id"] == SERVICE_ID for r in c.find_service(q="notary")["results"])
    assert c.quote(USDC)["chainId"] == 8453
    n = len(m.calls)
    for call in (lambda: c.place_order(SERVICE_ID, mode="direct"), lambda: c.buy(service_id=SERVICE_ID, mode="escrow", body=BODY)):
        with pytest.raises(AgentCoinError) as e:
            call()
        assert e.value.code == "mainnet_opt_in_required" and 'network="base"' in str(e.value)
    assert len(m.calls) == n  # nothing sent to the router
    r = json.loads(run_tool_json(c, "place_order", {"serviceId": SERVICE_ID, "mode": "direct"}))
    assert r["error"] == "mainnet_opt_in_required"


def test_opt_in_sources():
    assert from_env({}).mainnet_opt_in is False
    assert from_env({"AGENTCOIN_NETWORK": "base"}).mainnet_opt_in is True
    t = from_env({"AGENTCOIN_NETWORK": "base-sepolia"})
    assert t.chain_id == 84532 and t.base_url == "https://testnet.agentcoinhq.com"
    assert from_env({"AGENTCOIN_CHAIN_ID": "84532"}).network == "base-sepolia"
    with pytest.raises(AgentCoinError) as e:
        from_env({"AGENTCOIN_CHAIN_ID": "8453"})  # a chain id alone is not an opt-in
    assert e.value.code == "mainnet_refused"
    legacy = AgentCoin(chain_id=8453, allow_mainnet=True, env={})
    assert legacy.network == "base" and legacy.mainnet_opt_in is True
    with pytest.raises(AgentCoinError) as e:
        AgentCoin(network="base", chain_id=84532)
    assert e.value.code == "bad_chain"
    with pytest.raises(AgentCoinError) as e:
        AgentCoin(network="ethereum")
    assert e.value.code == "bad_network"
    for cid in (1, 10, 137):
        with pytest.raises(AgentCoinError) as e:
            AgentCoin(chain_id=cid, allow_mainnet=True, env={})
        assert e.value.code == "mainnet_refused"


def test_mode_is_required():
    m, c = mock_client({"net": "base"})
    with pytest.raises(AgentCoinError) as e:
        c.place_order(SERVICE_ID)
    assert e.value.code == "mode_required"
    with pytest.raises(AgentCoinError):
        c.buy(service_id=SERVICE_ID, body=BODY)
    assert json.loads(run_tool_json(c, "place_order", {"serviceId": SERVICE_ID}))["error"] == "mode_required"
    assert not any(x["url"].endswith("/v1/orders") for x in m.calls)


def test_mainnet_direct_pay_checks_caps_then_signs_usd_coin_domain():
    m, c = mock_client({"net": "base"})
    p = c.pay_direct(c.place_order(SERVICE_ID, mode="direct"), BODY)  # mock seller verifies the "USD Coin" / 8453 signature
    assert p.payment_tx == SETTLE_TX
    assert m.chain.cap_reads == ["maxPerJob", "maxTotalLocked", "totalLocked"]


def test_mainnet_direct_over_per_job_cap_refused_before_signing():
    m, c = mock_client({"net": "base", "amount": str(60 * USDC)}, max_payment=100 * USDC)
    with pytest.raises(AgentCoinError) as e:
        c.pay_direct(c.place_order(SERVICE_ID, mode="direct"), BODY)
    assert e.value.code == "over_cap" and "maxPerJob 50000000" in str(e.value)
    assert _signed(m) == []


def test_mainnet_escrow_pay_and_total_locked_cap():
    m, c = mock_client({"net": "base", "amount": str(10 * USDC)}, max_payment=50 * USDC)
    p = c.pay_escrow(c.place_order(SERVICE_ID, mode="escrow"), BODY)
    assert p.job_id == "42" and len(m.chain.sent) == 2
    m2, c2 = mock_client({"net": "base", "amount": str(10 * USDC), "caps": {"totalLocked": 495 * USDC}}, max_payment=50 * USDC)
    with pytest.raises(AgentCoinError) as e:
        c2.pay_escrow(c2.place_order(SERVICE_ID, mode="escrow"), BODY)
    assert e.value.code == "over_cap" and "maxTotalLocked" in str(e.value)
    assert m2.chain.sent == []


def test_caps_unreadable_fails_closed():
    m, c = mock_client({"net": "base", "caps_unreadable": True})
    with pytest.raises(AgentCoinError) as e:
        c.pay_escrow(c.place_order(SERVICE_ID, mode="escrow"), BODY)
    assert e.value.code == "caps_unavailable" and m.chain.sent == []
    with pytest.raises(AgentCoinError) as e:
        c.pay_direct(c.place_order(SERVICE_ID, mode="direct"), BODY)
    assert e.value.code == "caps_unavailable" and _signed(m) == []


def test_caps_from_quote_when_reported():
    m, c = mock_client({"net": "base", "quote_caps": {"maxPerJob": "5000", "maxTotalLocked": "500000000", "totalLocked": "0"}})
    assert c.caps()["source"] == "/v1/quote" and m.chain.cap_reads == []
    with pytest.raises(AgentCoinError) as e:
        c.pay_direct(c.place_order(SERVICE_ID, mode="direct"), BODY)  # 10000 > live 5000
    assert e.value.code == "over_cap"


def test_service_on_other_chain_refused():
    m, c = mock_client({"net": "base", "quote_chain_id": 84532})
    with pytest.raises(AgentCoinError) as e:
        c.pay_direct(c.place_order(SERVICE_ID, mode="direct"), BODY)
    assert e.value.code == "wrong_network" and _signed(m) == []


def test_fees_read_live_and_exchange_fee_rule():
    m, c = mock_client({"net": "base"})
    f = c.fees()
    assert f["protocol"]["feeBps"] == 0 and f["exchange"] == EXCHANGE_FEE_FIXTURE
    assert any(x["url"].endswith("/v1/quote") for x in m.calls) and any(x["url"].endswith("/.well-known/agentcoin-exchange.json") for x in m.calls)
    ex = f["exchange"]
    assert AgentCoin.exchange_fee(1 * USDC, "escrow", ex) == 50_000  # min applies
    assert AgentCoin.exchange_fee(20 * USDC, "escrow", ex) == 120_000  # 0.6%
    assert AgentCoin.exchange_fee(20 * USDC, "direct", ex) == 160_000  # 0.8%
    assert AgentCoin.exchange_fee(10_000_001, "direct", ex) == 80_001  # ceil
    changed = {**ex, "byMode": {"escrow": {"bps": 100, "min": "1", "cap": "70000"}}}
    assert AgentCoin.exchange_fee(20 * USDC, "escrow", changed) == 70_000  # schedule drives the result, not constants
    with pytest.raises(AgentCoinError):
        AgentCoin.exchange_fee(USDC, "instant", ex)


def test_refund_send_needs_opt_in_on_mainnet():
    m, c = mock_client({"net": "base"}, network=None)
    r = c.refund(42, send=False)
    assert r["action"] == "cancel" and r["sent"] is False
    with pytest.raises(AgentCoinError) as e:
        c.refund(42)
    assert e.value.code == "mainnet_opt_in_required" and m.chain.sent == []
    m2, c2 = mock_client({"net": "base"})
    assert c2.refund(42)["sent"] is True


def test_mainnet_operator_signer_and_outputs():
    m, c = mock_client({"net": "base"}, allowed_service_ids=[SERVICE_ID])
    r = c.buy(service_id=SERVICE_ID, mode="direct", body=BODY)
    assert r["network"] == "eip155:8453" and r["testnet"] is False
    assert run_tool(c, "place_order", {"serviceId": SERVICE_ID, "mode": "direct", "body": BODY})["testnet"] is False
    assert c.net["operator_signer"] == "0x54010ea16fc75EDc5Fa171690F03708bE7057334"


def test_testnet_unchanged_no_cap_reads():
    m, c = mock_client()
    assert c.chain_id == 84532
    c.pay_escrow(c.place_order(SERVICE_ID, mode="escrow"), BODY)
    c.pay_direct(c.place_order(SERVICE_ID, mode="direct"), BODY)
    assert m.chain.cap_reads == []
