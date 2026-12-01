# Signing firewall: self-audit (1 Dec 2026)

Before Mina's agent signs anything for HSP, `firewall()` in `app/lib/hsp.mjs` checks HSP's EIP-712 `TransferWithAuthorization` against our own order. If any rule fails it throws `Refused` and nothing is signed or submitted (the visit is marked `PaymentIssue(RefusedBySigningFirewall)` on chain).

**How we audited it.** `node app/test/firewall-mutation-audit.mjs` switches each rule off in turn (in a temporary copy of the code) and runs the HSP tests. A rule counts as guarded only if switching it off makes a test fail. Result in `FIREWALL-AUDIT.json`.

**What it found.** On the first run, 10 of 11 rules were guarded. The **nonce** rule was not: removing it broke no test, although the README said every rule had one. We added the missing test (a malformed nonce must be refused). Now **11 of 11 rules are caught**, and the suite still passes (`# pass 39`, `# fail 0`).

| Rule | The attack it stops | Guarded by a failing test |
|---|---|---|
| primaryType must be TransferWithAuthorization | signing a Permit or other approval instead of one transfer | yes |
| chainId = our token's chain | a signature replayed on another chain | yes |
| verifyingContract = the USDC we chose | authorising a different token contract | yes |
| from = Mina's payer | signing for an account we didn't pick | yes |
| to = the agency in the mandate | a redirected payee (the main fraud) | yes |
| per-payment cap | a runaway amount if our own caller is wrong | yes |
| amount within the order (+ fee allowance) | HSP quoting more than our order | yes |
| amount within the mandate (won price at the on-chain rate + 5%) | an overcharge the contract would refuse anyway | yes |
| validity window (not expired, at most 2 h ahead, already valid) | a long-lived authorisation someone could hold and use later | yes |
| nonce is 32 bytes | a malformed authorisation | yes (added 1 Dec) |
| x402 payload = the typed data (payee, asset, amount) | the payload HSP submits differing from what we signed | yes |

**Limits (what the firewall does not do).** It does not check the EIP-712 domain name and version strings (the chainId and contract are checked); it trusts the token contract's own nonce bookkeeping against replays; and it cannot stop HSP from simply not submitting what we signed (that case is covered by the settle poll: a payment that never settles is reported and never paid twice).

**CI.** GitHub Actions are switched off on this repository by our own policy, so there is no CI badge. The same commands run locally: `cd app && npm ci && npm test`, then `node test/firewall-mutation-audit.mjs`.
