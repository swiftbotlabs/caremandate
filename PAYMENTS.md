# Every HSP payment CareMandate has made: 26 of 26 settled and recorded

**4 of them settled on HSK Chain itself.** On 2 Dec 2026 (15:21-15:27 UTC) the full 5-visit run went through HSP with `HSP_NETWORK=hashkey-testnet`: HSP's gateway settled each visit in HSP's own USDC on HSK Chain testnet (`0x8FE3…53c6`, chain 133), in the same chain as its `markPaid` record. The other 22 settled on Ethereum Sepolia, the organisers' announced test route (below).

**Why Ethereum Sepolia.** The organisers' own payment-testing route for HSP is Circle test USDC on Ethereum Sepolia; HSK Chain testnet is for gas. Their announcement in the HashKey hackathon group (1 Dec 2026, 06:24 UTC): *"Claim USDC for Payment Testing: Use Circle's official USDC on Ethereum Sepolia Testnet (faucet.circle.com)"*, with HSK testnet gas from faucet.hsk.xyz (same guide as their 22 Nov faucet post). So the Sepolia money legs below settle where the organisers say HSP payments are tested. Every visit, on either network, is recorded on HSK Chain (`markPaid`, keyed by the HSP flow id) and acknowledged there by the agency's agent after it checks the transfer itself. No real money moved.

**HSK Chain testnet USDC.** That token has no public faucet; the HashKey team sent us test USDC on HSK Chain testnet (1 Dec), and from 2 Dec our payer settles there too. Same HSP flow, same signing firewall, one setting.

**How this list is made.** `python3 app/payments-ledger.py` reads every token transfer our HSP payer [`0x97ec…86bA`] has ever made on both networks ([Sepolia](https://eth-sepolia.blockscout.com/address/0x97ec2B82563BAd972FDb279e8709cB84eDFA86bA), [HSK testnet](https://testnet-explorer.hskchain.net/address/0x97ec2B82563BAd972FDb279e8709cB84eDFA86bA)), straight from the chain, and matches each one to a visit in `evidence/` or to a named non-visit item. It fails if any transfer is unmatched, any visit settlement is missing, or any HSK record is not status 1. Last run: 02 Dec 2026 15:30 UTC.

| Check | Result |
|---|---|
| USDC transfers out of the payer, ever | 31 |
| ...that paid a CareMandate visit, to the agency's pay-to | **26** (4 settled on HSK Chain testnet, 22 on Ethereum Sepolia), each recorded by `markPaid` on HSK Chain (status 1: 26 of 26) |
| ...not a visit payment (listed below) | 5 |
| Unmatched | 0 |
| HSP orders our server created and signed that did not settle | 0 (dry-run probes create an order and stop before signing, by design) |
| Money in, Ethereum Sepolia: Circle test USDC from the faucet | $20.00; out $1.370211; left $18.629789 |
| Money in, HSK Chain testnet: test USDC the HashKey team sent us, moved to this payer | $2.00; out $0.120077; left $1.879923 |

Visits Mum said No to (visit 2 of each run) and visits held for Mina are not here: they were never paid.

## How the amounts are scaled (one table)
| Where | Mandate price per visit | Paid in HSP QA test USDC | Scale | Why |
|---|---|---|---|---|
| HSK testnet runs | 45,000 won (~$33 at the run-day ECB rate) | $0.03 | 1:1000 | test funds are small; the contract arithmetic is the same at a thousandth |
| HSK mainnet contract (last row) | 45,000 won mandate; this cycle posted a token 1,000-won visit | $0.74 | 1:1 (full scale, token-size visit) | contract and records on mainnet, money leg on the organisers' test route, so no real money moved |
The contract refuses to record any payment above the visit's won price at the mandate rate + 5% (same bound in the signing firewall).

## The visit payments

| # | Run | Visit | HSP flow id | HSP settlement | When (UTC) | Recorded on HSK Chain |
|---|---|---|---|---|---|---|
| 1 | testnet-20261125T1246Z | visit 1 | `91545a99…` | [0x64bdbedc…](https://sepolia.etherscan.io/tx/0x64bdbedcd8ac24eb5458fb8d1d46986deac4ac761ef677fe3164520754b90fb2) $0.0100 Sepolia | 25 Nov 12:47 | [0x511b975d…](https://testnet-explorer.hskchain.net/tx/0x511b975d8c203ac17511a3adbeb020fe380a1acfd82422c6b2e45a7aaf011075) |
| 2 | testnet-20261125T1246Z | visit 3 | `43cf17cd…` | [0xcd208be8…](https://sepolia.etherscan.io/tx/0xcd208be83744af06f1faf1c30daf7f3522fec9778aa0f7b99f22fb24289b2d71) $0.0100 Sepolia | 25 Nov 12:50 | [0xf44748f4…](https://testnet-explorer.hskchain.net/tx/0xf44748f40d3e2ed12b3768f8235e68f57909b8ebd4f0d3ce47d4ad9c525a8c00) |
| 3 | testnet-20261125T1246Z | visit 4 | `1cd6ed0b…` | [0x2c714721…](https://sepolia.etherscan.io/tx/0x2c7147212b70fdd17d58c00f340cfaf1b9494f0d20aab29a34db35da50bb3d31) $0.0100 Sepolia | 25 Nov 12:53 | [0xa56181dd…](https://testnet-explorer.hskchain.net/tx/0xa56181dd4dda7f2bb8f9ca6fbc03061ad02a30d8d6a20ef076bb97bc9f84cd75) |
| 4 | testnet-20261125T1246Z | visit 5 | `75ddb56a…` | [0x5d689123…](https://sepolia.etherscan.io/tx/0x5d689123e1f63bf79783466eafbd27b1040af51f3292a34b7deb8ea641821778) $0.0100 Sepolia | 25 Nov 12:56 | [0xdfb466d5…](https://testnet-explorer.hskchain.net/tx/0xdfb466d5fbc18776efdb8b7a932d3a6f2d4cd9d554f3021e6a67fed7a4a2aef9) |
| 5 | testnet-20261125T1718Z | visit 1 | `e9f4e4d6…` | [0x7b5a9a9e…](https://sepolia.etherscan.io/tx/0x7b5a9a9e3af4362bbd1231c0096735d34236845c242a5dfa100928ebe897f5bd) $0.0300 Sepolia | 25 Nov 17:19 | [0x2dda4600…](https://testnet-explorer.hskchain.net/tx/0x2dda460075772a148a5c17ff4119cdf18d90f472f389e79ac1f4819ca2225f0c) |
| 6 | testnet-20261125T1718Z | visit 3 | `df4fd764…` | [0x13d23bf6…](https://sepolia.etherscan.io/tx/0x13d23bf61392002b2a427f03e534af818d0ca8d02daf9104a5cb1ec90c2d5ef2) $0.0300 Sepolia | 25 Nov 17:22 | [0x51576c84…](https://testnet-explorer.hskchain.net/tx/0x51576c840c03d6b3f5ac8bf3e07bdce0fee98ef1d428d0f9e1f8ea6ff6c75631) |
| 7 | testnet-20261125T1718Z | visit 4 | `2832b12d…` | [0x9730c4ed…](https://sepolia.etherscan.io/tx/0x9730c4ed00964fdc00ae8c91daa3811fbe27eaa18059bc8ac8a690d91b0347d1) $0.0300 Sepolia | 25 Nov 17:25 | [0x930a1f04…](https://testnet-explorer.hskchain.net/tx/0x930a1f04efde37b9dc4c9eaedbac41e307d4b9a75d7174d0aa6ba3194d84fa8f) |
| 8 | testnet-20261125T1718Z | visit 5 | `16b6267b…` | [0x93a79748…](https://sepolia.etherscan.io/tx/0x93a797484a0bbe7278d2aa6308486d2b3d8cdf8353986ab5b41bf59af16339ad) $0.0300 Sepolia | 25 Nov 17:28 | [0xa5ea098f…](https://testnet-explorer.hskchain.net/tx/0xa5ea098f952d77964f9aa1473a1253a1f12792d581d8437f97e79aee993994f3) |
| 9 | mainnet-visit-20261126T0437Z | visit 1, contract on HSK mainnet | `6e669cc5…` | [0x502320e5…](https://sepolia.etherscan.io/tx/0x502320e585f3ca30223a3fcaf433b8398de45dff1b09b5ad19258b7aebf17f0c) $0.7401 Sepolia | 26 Nov 04:37 | [0x065bea11…](https://hsk.blockscout.com/tx/0x065bea11e5dcce33fa5cb042849484eada4966712939884f462f233fd7c5cbc4) (mainnet) |
| 10 | testnet-20261126T0442Z | visit 1 | `777c276e…` | [0x8cc66a45…](https://sepolia.etherscan.io/tx/0x8cc66a4512ac8b3636c1576ea8254b3c7dfc1803164149dc18a87b69602bf444) $0.0300 Sepolia | 26 Nov 04:44 | [0x8c07452e…](https://testnet-explorer.hskchain.net/tx/0x8c07452eaa2d5c3b25a572c9efdd4fabc6408988b104fed8bd06dd5618b3fc70) |
| 11 | testnet-20261126T0442Z | visit 3 | `84476fc2…` | [0x19a948c7…](https://sepolia.etherscan.io/tx/0x19a948c7dd838358d3d878970799e44079bf40becd07b4d9cc1351a1ef3ad12b) $0.0300 Sepolia | 26 Nov 04:47 | [0xdd49019f…](https://testnet-explorer.hskchain.net/tx/0xdd49019f7786adafbe7f6e9108e0b6bfeabe823bda0ab01a239f3aab5355c03e) |
| 12 | testnet-20261126T0442Z | visit 4 | `bb492f49…` | [0xd243f0df…](https://sepolia.etherscan.io/tx/0xd243f0df310571276e508b6a74f4fdba6f258c70b2a71ad2999f05716d1d26f2) $0.0300 Sepolia | 26 Nov 04:50 | [0x104f2922…](https://testnet-explorer.hskchain.net/tx/0x104f29227701f052abdde035b06333e3338626c7491df91b3185f70c2a6c3e10) |
| 13 | testnet-20261126T0442Z | visit 5 | `9c673e77…` | [0x9140938e…](https://sepolia.etherscan.io/tx/0x9140938e76daf9ab3a430d108be39cf934094134f13f12f47418423d13a31a0c) $0.0300 Sepolia | 26 Nov 04:53 | [0xe9012b37…](https://testnet-explorer.hskchain.net/tx/0xe9012b378f9e9e0b9e8431ff3094da1e67f485994284617418218024b95e22ef) |
| 14 | testnet-20261126T0708Z | visit 1 | `7b3e6410…` | [0xb3708c6c…](https://sepolia.etherscan.io/tx/0xb3708c6c1d28ff5762180b9c1f25526a779cc9f13ab48869ef25f5b84c38647a) $0.0300 Sepolia | 26 Nov 07:10 | [0xac0c2cc6…](https://testnet-explorer.hskchain.net/tx/0xac0c2cc647a4d508f5f06b3f532798ac12d672895ec911f9809972f13651d99b) |
| 15 | testnet-20261126T0708Z | visit 3 | `1c5215c5…` | [0x79bce524…](https://sepolia.etherscan.io/tx/0x79bce524e0c8bf38804df18135e8834f8b2992e8f0ec528b3c42b0dc61e15172) $0.0300 Sepolia | 26 Nov 07:12 | [0xdfd6cc00…](https://testnet-explorer.hskchain.net/tx/0xdfd6cc002be10ce9bac38014bb7f3336750d03126918ca9545ad03e88d830316) |
| 16 | testnet-20261126T0708Z | visit 5 | `96a46ca6…` | [0xf09195b6…](https://sepolia.etherscan.io/tx/0xf09195b67c1b49cba3381b5d6c03cf50610ce94fbda7d9815e8cc44bc6d157fc) $0.0300 Sepolia | 26 Nov 07:16 | [0x3f8d5caf…](https://testnet-explorer.hskchain.net/tx/0x3f8d5caf884de9e5664a06b209f951a3cef2f1dd5f0b4dd6fb2a5af7d71cfbed) |
| 17 | testnet-20261126T0708Z | visit 4 | `55892b71…` | [0x3a970e61…](https://sepolia.etherscan.io/tx/0x3a970e61e875c2d59e6811748be5a22c7a3a22599cddb7310e7b2904a900aea6) $0.0300 Sepolia | 26 Nov 07:19 | [0x982a716d…](https://testnet-explorer.hskchain.net/tx/0x982a716da533b4cdd91104ceb980b5c96bd88a39a8e8689a3aae3ea7d579ceed) |
| 18 | testnet-20261126T0733Z | visit 1 | `af5701af…` | [0x89e0c881…](https://sepolia.etherscan.io/tx/0x89e0c881f218dbfeb6efb46af95344759abeecaeb02a96530b59b29f3f92fb32) $0.0300 Sepolia | 26 Nov 07:35 | [0x331614ed…](https://testnet-explorer.hskchain.net/tx/0x331614ed05a14e35d821fb80e5f0affb8b0c8c239a18be9c1c002838c3b6a774) |
| 19 | testnet-20261126T0733Z | visit 3 | `b05c276e…` | [0x1f403857…](https://sepolia.etherscan.io/tx/0x1f4038577c20a9aedd031ace2b19e4166e81ac9e07904f46ce9ff778402c9742) $0.0300 Sepolia | 26 Nov 07:38 | [0xc518c0f6…](https://testnet-explorer.hskchain.net/tx/0xc518c0f6726bb9c3d87bf07685e8b220d7b981d035015f576865db639e782ff0) |
| 20 | testnet-20261126T0733Z | visit 5 | `6ad96a07…` | [0xa9a34e5d…](https://sepolia.etherscan.io/tx/0xa9a34e5d140b75cad1bf39a12d7a458f3a68dd0a5c2d450b7ea0741e83fb352c) $0.0300 Sepolia | 26 Nov 07:41 | [0x857e9e1b…](https://testnet-explorer.hskchain.net/tx/0x857e9e1b5818ae0bc666332b59652c7ed4ffbea2137e1a4695346f4de7de6347) |
| 21 | testnet-20261126T0733Z | visit 4 | `3e296e54…` | [0x67d9d211…](https://sepolia.etherscan.io/tx/0x67d9d2111236b162984b0e00573eddb5a7c3044181e3ef3a3f5685aeaa1a895f) $0.0300 Sepolia | 26 Nov 07:44 | [0xc672d5bf…](https://testnet-explorer.hskchain.net/tx/0xc672d5bff985078cec46d1f4cfdc7815682c220986b9a063745362f63d2f6b81) |
| 22 | makeup-20261127T1054Z | make-up (agreed by the two agents) | `b7b25a8a…` | [0x912b6556…](https://sepolia.etherscan.io/tx/0x912b6556e1da1fab1abcd1cf4cb087f180c0367a80632de4885c1319f2c6362d) $0.0300 Sepolia | 29 Nov 00:09 | [0xcd55c0a0…](https://testnet-explorer.hskchain.net/tx/0xcd55c0a02f1d7f2bd93f7a4a5d1591333960f9498e5b556b573f368aa938a29f) |
| 23 | testnet-20261202T1521Z | visit 1 | `d3f572df…` | [0x92385ad5…](https://testnet-explorer.hskchain.net/tx/0x92385ad52e52fe4c48845898dec68105501ac957a41b01fe2a78abc1a87dc434) $0.0300 **HSK Chain testnet** | 02 Dec 15:23 | [0x4918df45…](https://testnet-explorer.hskchain.net/tx/0x4918df453b2d7eb4434b3fcf6998e09e939e16600c41414292e0ebaf26f7fcf9) |
| 24 | testnet-20261202T1521Z | visit 3 | `8354f130…` | [0x0d8d6186…](https://testnet-explorer.hskchain.net/tx/0x0d8d618683130d0ad2df35369b6c14bd5b8944d0d99d9029072aa2d7754ba9bf) $0.0300 **HSK Chain testnet** | 02 Dec 15:24 | [0x3158aa0b…](https://testnet-explorer.hskchain.net/tx/0x3158aa0b34034bc506d76fdf9498ccb9cb8f8efd9a7a13fb3629dba786b86829) |
| 25 | testnet-20261202T1521Z | visit 5 | `48f71079…` | [0x7e32a3ed…](https://testnet-explorer.hskchain.net/tx/0x7e32a3ed160d23d8e3f8654527e900594faba599bc4d55ba87f206b52c063034) $0.0300 **HSK Chain testnet** | 02 Dec 15:25 | [0x6fe34264…](https://testnet-explorer.hskchain.net/tx/0x6fe3426494be5531f85429359ec1d32ec389d6ab1bd498a28d484cb50675380d) |
| 26 | testnet-20261202T1521Z | visit 4 | `7aaec010…` | [0x1498533f…](https://testnet-explorer.hskchain.net/tx/0x1498533f8118d1559839e2e491ac1c55211ca8a7863bdceff2f45194bebe08da) $0.0300 **HSK Chain testnet** | 02 Dec 15:26 | [0x08b0ab11…](https://testnet-explorer.hskchain.net/tx/0x08b0ab112ccf0e8e6b208888660fda96fbcdd72a50606a69f9b5ee7e0b0b272e) |

Run testnet-20261126T0708Z: all 4 payments are real and recorded, but that run's end-to-end gate failed 2 of 54 checks on how visit 5's note review was matched in the log (the review is in its server.log at 07:10:49 UTC, before the payment was queued); the race behind it was fixed in e87b193 and the next run, testnet-20261126T0733Z, passed. It is listed because it paid.

## Transfers from the same payer that were not visit payments

| Settlement | Amount | When (UTC) | What it was |
|---|---|---|---|
| [0xd3302360…](https://sepolia.etherscan.io/tx/0xd3302360293bfa37fac69197dccef08084c72ab3eb29db9123f7c80919d4516d) | $0.0200 | 01 Nov 11:44 | earlier HSP integration test by the same team (1 Nov), before CareMandate existed |
| [0x569945f1…](https://sepolia.etherscan.io/tx/0x569945f1e3a431629b4e4b45881e141892a1ce8fd27723cb12b873046b483ba9) | $0.0200 | 01 Nov 12:00 | earlier HSP integration test by the same team (1 Nov), before CareMandate existed |
| [0x5cc4e03d…](https://sepolia.etherscan.io/tx/0x5cc4e03d6b4b7dcc535cec655bd9e809ce9387644f7f3703ef433455d597506e) | $0.0200 | 01 Nov 12:10 | earlier HSP integration test by the same team (1 Nov), before CareMandate existed |
| [0x75283f5c…](https://sepolia.etherscan.io/tx/0x75283f5c64973184c737acdaeb5e8ac8d14a75abf3fd5daeeb0ba13355b870a5) | $0.0100 | 25 Nov 06:02 | CareMandate live probe: one $0.01 order through the signing firewall, the day the allowlist went live (flow dbc201e5) |
| [0xdb25fe9f…](https://sepolia.etherscan.io/tx/0xdb25fe9faf279a25f798aa3096cae10162e91b4aaffc71401dea49a24dee9ff5) | $0.0100 | 25 Nov 06:08 | run c (25 Nov): visit 1 paid, but AGENCY_PAYTO was unset so it went to the agency's HSK address and the flow id was lost before the record; fixed in fca6768 (server refuses to start without AGENCY_PAYTO; flow id saved before signing). Not recorded as a visit payment. |
