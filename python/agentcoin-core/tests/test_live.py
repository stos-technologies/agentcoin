"""Live checks against the hosted service. Skipped by default.

AGENTKOIN_LIVE=1: read-only (GET /v1/quote, /v1/services, the Exchange manifest; eth_call caps on the public RPC). No key, no signing.
AGENTKOIN_MAINNET_SPEND=1 + AGENTKOIN_MAINNET_SPEND_CAP (USDC base units) + AGENTCOIN_PRIVATE_KEY: one real-USDC direct order on
Base mainnet, capped at AGENTKOIN_MAINNET_SPEND_CAP. Moves real money; run only when the owner has approved it."""
import os

import pytest
from agentcoin_core import BASE, BASE_SEPOLIA, AgentCoin

live = pytest.mark.skipif(os.environ.get("AGENTKOIN_LIVE") != "1", reason="set AGENTKOIN_LIVE=1 for read-only live checks")


@live
@pytest.mark.parametrize("net", ["base", "base-sepolia"])
def test_live_readonly_quote_listings_fees(net):
    c = AgentCoin(network=net, env={})
    cfg = BASE if net == "base" else BASE_SEPOLIA
    q = c.quote(1_000_000)
    assert q["chainId"] == cfg["chain_id"] and q["contracts"]["escrow"].lower() == cfg["escrow"].lower() and q["contracts"]["token"].lower() == cfg["usdc"].lower()
    s = c.find_service(limit=2)
    assert isinstance(s.get("results"), list) and s["results"]
    f = c.fees()
    assert f["protocol"]["feeBps"] == q["feeBps"] and isinstance(f["exchange"], dict) and f["exchange"].get("byMode")


@live
def test_live_mainnet_caps_on_chain():
    caps = AgentCoin(network="base", env={}).caps()
    assert caps["maxPerJob"] > 0 and caps["maxTotalLocked"] >= caps["maxPerJob"] and 0 <= caps["totalLocked"] <= caps["maxTotalLocked"]


@live
def test_live_mainnet_order_refused_without_opt_in():
    from agentcoin_core import AgentCoinError
    c = AgentCoin(env={})
    with pytest.raises(AgentCoinError) as e:
        c.place_order("svc_962928f654d2a8a1", mode="direct")
    assert e.value.code == "mainnet_opt_in_required"


@pytest.mark.skipif(not (os.environ.get("AGENTKOIN_MAINNET_SPEND") == "1" and os.environ.get("AGENTKOIN_MAINNET_SPEND_CAP") and os.environ.get("AGENTCOIN_PRIVATE_KEY")),
                    reason="real USDC: needs AGENTKOIN_MAINNET_SPEND=1, AGENTKOIN_MAINNET_SPEND_CAP and AGENTCOIN_PRIVATE_KEY")
def test_live_mainnet_real_usdc_direct_order():
    cap = int(os.environ["AGENTKOIN_MAINNET_SPEND_CAP"])
    assert 0 < cap <= 100_000, "spend cap above 0.10 USDC refused by this test"
    c = AgentCoin(network="base", private_key=os.environ["AGENTCOIN_PRIVATE_KEY"], max_payment=cap, allowed_service_ids=["svc_962928f654d2a8a1"], env={})
    r = c.buy(service_id="svc_962928f654d2a8a1", mode="direct", body={"sha256": "0x" + "00" * 31 + "01"})
    assert r["order"]["paymentTx"].startswith("0x") and int(r["order"]["amount"]) <= cap
