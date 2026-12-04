# Sample authCapture terms (Base Sepolia)

These are sample terms for the deployed AgentKoinAuthCaptureArbiter v0.3 `0xeBF71A9B9084E40935BA73EB3fdEdc6CEf2f67d5`. The arbiter runs on AuthCaptureEscrow v1.1 `0xf96815976523E00e65Be8f34cA5e64b4f41EB19c`, chain 84532, with test funds only. The arbiter is an unaudited prototype; its source is verified on [Sourcify](https://repo.sourcify.dev/84532/0xeBF71A9B9084E40935BA73EB3fdEdc6CEf2f67d5) (exact match). The EIP-712 domain version is `"0.3"`. `TERMS_TYPEHASH` includes `address submitter` (zero means `info.receiver` submits).

- `terms.base-sepolia.json` has two parts: the x402 `outside-verdict` block (x402-foundation/x402#4324), and the arbiter-native `Terms` struct with its `termsHash`.
- `criteria.json` and `schedule.json` are the committed documents, stored as RFC 8785 bytes with no trailing newline. `criteriaHash` and `scheduleHash` are the sha256 of those exact bytes. `schedule.json` names the v0.3 operator.
- `terms.schema.json` is the JSON Schema (draft 2020-12) for the sample.
- `verify.mjs` recomputes every hash offline. It needs only `viem`:
  ```
  node examples/authcapture/verify.mjs
  ```

The deployed v0.3 contract supports:
- `resultDigest` in submit and verdicts
- signed `OutsideVerdict` verdicts (domain version `"0.3"`)
- the `BuyerAcceptance` record
- an optional `Terms.submitter` (zero = `info.receiver` submits)

A historical v0.1 deployment at `0x8b4B3A8c6389a17AA7f66e18F59Afb36Cc9C453A` is immutable and still on-chain; it does not have those fields and should not be used for new terms. On both deployments the arbitrator is the zero address, so challenges are disabled.
