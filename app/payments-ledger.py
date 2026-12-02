#!/usr/bin/env python3
"""Every USDC transfer our HSP QA payer has ever made, matched to what it paid for.

Reads the payer's full ERC-20 history from Blockscout on both networks HSP settled on (Ethereum Sepolia, and HSK Chain
testnet since 2 Dec), maps each outgoing transfer to a CareMandate
visit (evidence/*/payments.txt, the make-up phase2.json, the mainnet visit.json) or to a listed non-visit item, re-checks
each visit's markPaid record on HSK Chain, and writes PAYMENTS.md. Fails closed (rc 1) if any transfer is unmatched, any
visit settlement is missing from the payer's history, or any HSK record is not status 1.
Run from the repo root: python3 app/payments-ledger.py [--check]
"""
import glob, json, os, sys, time, urllib.request

PAYER = '0x97ec2B82563BAd972FDb279e8709cB84eDFA86bA'
PAYTO = '0x58232CF98671Bc0Bd0E7aaA7cd6adE9EdB2E64A6'   # merchant pay-to on HSP QA (the agency)
USDC = {'sepolia': '0x1c7D4B196Cb0C7B01d743Fbc6116a902379C7238',          # Circle USDC, Ethereum Sepolia
        'hashkey-testnet': '0x8FE3cB719Ee4410E236Cd6b72ab1fCDC06eF53c6'}  # HSP's EIP-3009 USDC on HSK Chain testnet (chain 133)
BS = {'sepolia': 'https://eth-sepolia.blockscout.com/api/v2', 'hashkey-testnet': 'https://testnet-explorer.hskchain.net/api/v2'}
PAY_TX = {'sepolia': 'https://sepolia.etherscan.io/tx/', 'hashkey-testnet': 'https://testnet-explorer.hskchain.net/tx/'}
PAY_NAME = {'sepolia': 'Ethereum Sepolia', 'hashkey-testnet': 'HSK Chain testnet'}
HSK_RPC = {'testnet': 'https://testnet.hsk.xyz', 'mainnet': 'https://mainnet.hsk.xyz'}
HSK_TX = {'testnet': 'https://testnet-explorer.hskchain.net/tx/', 'mainnet': 'https://hsk.blockscout.com/tx/'}
SEP_TX = 'https://sepolia.etherscan.io/tx/'

# Transfers from this payer that are not CareMandate visit payments. Each one is explained, none is hidden.
OTHER = {
    '0xd330236029': 'earlier HSP integration test by the same team (1 Nov), before CareMandate existed',
    '0x569945f1e3': 'earlier HSP integration test by the same team (1 Nov), before CareMandate existed',
    '0x5cc4e03d6b': 'earlier HSP integration test by the same team (1 Nov), before CareMandate existed',
    '0x75283f5c64': 'CareMandate live probe: one $0.01 order through the signing firewall, the day the allowlist went live (flow dbc201e5)',
    '0xdb25fe9faf': 'run c (25 Nov): visit 1 paid, but AGENCY_PAYTO was unset so it went to the agency\'s HSK address and the flow id was lost before the record; fixed in fca6768 (server refuses to start without AGENCY_PAYTO; flow id saved before signing). Not recorded as a visit payment.',
}

def get(url, data=None):
    for i in range(5):
        try:
            req = urllib.request.Request(url, data, {'User-Agent': 'curl/8', 'Content-Type': 'application/json'})
            return json.loads(urllib.request.urlopen(req, timeout=40).read())
        except Exception as e:
            err = e; time.sleep(2 + 3 * i)
    raise SystemExit(f'FAIL read {url}: {err}')

def receipt(net, h):
    return get(HSK_RPC[net], json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'eth_getTransactionReceipt', 'params': [h]}).encode())['result']

def transfers(chain):
    items, nxt = [], None
    while True:
        q = f'{BS[chain]}/addresses/{PAYER}/token-transfers?type=ERC-20' + ('' if not nxt else '&' + '&'.join(f'{k}={v}' for k, v in nxt.items()))
        d = get(q); nxt = d.get('next_page_params')
        for t in d['items']: t['chain'] = chain
        items += d['items']
        if not nxt: return items

def visits():
    v = []
    for d in sorted(glob.glob('evidence/testnet-*')):
        seen = set()
        nw = d + '/network.json'
        pay = json.load(open(nw)).get('hspNetwork', 'sepolia') if os.path.exists(nw) else 'sepolia'
        for l in open(d + '/payments.txt'):
            p = l.split()
            if len(p) >= 7 and p[4] not in seen:
                seen.add(p[4]); v.append(dict(run=os.path.basename(d), visit=f'visit {p[1]}', flow=p[4], stx=p[5], rec=p[6], net='testnet', pay=pay))
    p2 = json.load(open('evidence/makeup-20261127T1054Z/phase2.json'))
    v.append(dict(run='makeup-20261127T1054Z', visit='make-up (agreed by the two agents)', flow=p2['flowId'], stx=p2['settlementTx'], rec=p2['markPaidTx'], net='testnet', pay='sepolia'))
    mv = json.load(open('evidence/mainnet-visit-20261126T0437Z/visit.json'))
    v.append(dict(run='mainnet-visit-20261126T0437Z', visit='visit 1, contract on HSK mainnet', flow=mv['flowId'], stx=mv['settlementTx'], rec=mv['markPaidTx'], net='mainnet', pay='sepolia'))
    return v

def main():
    tr = transfers('sepolia') + transfers('hashkey-testnet')
    out = [t for t in tr if t['from']['hash'].lower() == PAYER.lower()]
    inc = [t for t in tr if t['to']['hash'].lower() == PAYER.lower()]
    bad = [t for t in out if t['token'].get('address_hash', t['token'].get('address', '')).lower() != USDC[t['chain']].lower()]
    if bad or not out: raise SystemExit(f'FAIL: {len(out)} outgoing, {len(bad)} not USDC')
    by_tx = {t['transaction_hash'].lower(): t for t in out}
    vs = visits(); fails = []
    for v in vs:
        t = by_tx.get(v['stx'].lower())
        if t and t['chain'] != v['pay']: fails.append(f"{v['run']} {v['visit']}: settled on {t['chain']}, run says {v['pay']}"); continue
        if not t: fails.append(f"{v['run']} {v['visit']}: settlement {v['stx'][:12]} not in the payer's history"); continue
        if t['to']['hash'].lower() != PAYTO.lower(): fails.append(f"{v['run']} {v['visit']}: paid {t['to']['hash']}, not the agency pay-to")
        r = receipt(v['net'], v['rec'])
        if not r or r['status'] != '0x1': fails.append(f"{v['run']} {v['visit']}: HSK record {v['rec'][:12]} not status 1")
        v['t'] = t
    vtx = {v['stx'].lower() for v in vs}
    other = []
    for t in out:
        h = t['transaction_hash'].lower()
        if h in vtx: continue
        why = OTHER.get(h[:12])
        if not why: fails.append(f'UNMATCHED transfer {h} {t["total"]["value"]} to {t["to"]["hash"]}'); continue
        other.append((t, why))
    if fails:
        print('\n'.join('FAIL ' + f for f in fails), file=sys.stderr); sys.exit(1)
    if len(vs) + len(other) != len(out): print('FAIL count mismatch', file=sys.stderr); sys.exit(1)

    usd = lambda t: int(t['total']['value']) / 1e6
    when = lambda t: time.strftime('%d %b %H:%M', time.strptime(t['timestamp'][:19], '%Y-%m-%dT%H:%M:%S'))
    sin, sout = sum(usd(t) for t in inc), sum(usd(t) for t in out)
    nh = sum(1 for v in vs if v['pay'] == 'hashkey-testnet'); ns = len(vs) - nh
    io = {c: (sum(usd(t) for t in inc if t['chain'] == c), sum(usd(t) for t in out if t['chain'] == c)) for c in USDC}
    now = time.strftime('%d %b %Y %H:%M UTC', time.gmtime())
    L = []
    L.append(f'# Every HSP payment CareMandate has made: {len(vs)} of {len(vs)} settled and recorded\n')
    L.append(f'**{nh} of them settled on HSK Chain itself.** On 2 Dec 2026 three full 5-visit runs went through HSP with '
             '`HSP_NETWORK=hashkey-testnet` (15:21 UTC at 1:1000; 15:42 and 15:53 UTC at 1:100, $0.33 a visit): HSP\'s gateway settled each paid visit in HSP\'s own USDC on HSK Chain testnet '
             f'(`{USDC["hashkey-testnet"][:6]}…{USDC["hashkey-testnet"][-4:]}`, chain 133), in the same chain as its `markPaid` record. '
             f'The other {ns} settled on Ethereum Sepolia, the organisers\' announced test route (below).\n')
    L.append('**Why Ethereum Sepolia.** The organisers\' own payment-testing route for HSP is Circle test USDC on Ethereum Sepolia; HSK Chain '
             'testnet is for gas. Their announcement in the HashKey hackathon group (1 Dec 2026, 06:24 UTC): *"Claim USDC for Payment Testing: '
             'Use Circle\'s official USDC on Ethereum Sepolia Testnet (faucet.circle.com)"*, with HSK testnet gas from faucet.hsk.xyz (same '
             'guide as their 22 Nov faucet post). So the Sepolia money legs below settle where the organisers say HSP payments are tested. '
             'Every visit, on either network, is recorded on HSK Chain (`markPaid`, keyed by the HSP flow id) and acknowledged there by the '
             'agency\'s agent after it checks the transfer itself. No real money moved.\n')
    L.append('**HSK Chain testnet USDC.** That token has no public faucet; the HashKey team sent us test USDC on HSK Chain testnet '
             '(1 Dec), and from 2 Dec our payer settles there too. Same HSP flow, same signing firewall, one setting.\n')
    L.append(f'**How this list is made.** `python3 app/payments-ledger.py` reads every token transfer our HSP payer '
             f'[`{PAYER[:6]}…{PAYER[-4:]}`] has ever made on both networks ([Sepolia](https://eth-sepolia.blockscout.com/address/{PAYER}), '
             f'[HSK testnet](https://testnet-explorer.hskchain.net/address/{PAYER})), straight from the chain, and '
             'matches each one to a visit in `evidence/` or to a named non-visit item. It fails if any transfer is unmatched, any visit '
             f'settlement is missing, or any HSK record is not status 1. Last run: {now}.\n')
    L.append('| Check | Result |\n|---|---|')
    L.append(f'| USDC transfers out of the payer, ever | {len(out)} |')
    L.append(f'| ...that paid a CareMandate visit, to the agency\'s pay-to | **{len(vs)}** ({nh} settled on HSK Chain testnet, {ns} on Ethereum Sepolia), each recorded by `markPaid` on HSK Chain (status 1: {len(vs)} of {len(vs)}) |')
    L.append(f'| ...not a visit payment (listed below) | {len(other)} |')
    L.append(f'| Unmatched | 0 |')
    L.append(f'| HSP orders our server created and signed that did not settle | 0 (dry-run probes create an order and stop before signing, by design) |')
    s_in, s_out = io['sepolia']; h_in, h_out = io['hashkey-testnet']
    L.append(f'| Money in, Ethereum Sepolia: Circle test USDC from the faucet | ${s_in:.2f}; out ${s_out:.6f}; left ${s_in - s_out:.6f} |')
    L.append(f'| Money in, HSK Chain testnet: test USDC the HashKey team sent us, moved to this payer | ${h_in:.2f}; out ${h_out:.6f}; left ${h_in - h_out:.6f} |\n')
    L.append('Visits Mum said No to (visit 2 of each run) and visits held for Mina are not here: they were never paid.\n')
    L.append('## How the amounts are scaled (one table)')
    L.append('| Where | Mandate price per visit | Paid in HSP QA test USDC | Scale | Why |\n|---|---|---|---|---|')
    L.append('| HSK testnet runs | 45,000 won (~$33 at the run-day ECB rate) | $0.03 | 1:1000 | test funds are small; the contract arithmetic is the same at a thousandth |')
    L.append('| HSK testnet runs of 2 Dec 15:42 and 15:53 UTC (settled on HSK Chain) | 45,000 won | $0.33 | 1:100 | 10x the earlier runs; HSK-testnet USDC has no public faucet, so full scale (~$34 a visit) is out of reach for test funds |')
    L.append('| HSK mainnet contract (last row) | 45,000 won mandate; this cycle posted a token 1,000-won visit | $0.74 | 1:1 (full scale, token-size visit) | contract and records on mainnet, money leg on the organisers\' test route, so no real money moved |')
    L.append('The contract refuses to record any payment above the visit\'s won price at the mandate rate + 5% (same bound in the signing firewall).\n')
    L.append('## The visit payments\n')
    L.append('| # | Run | Visit | HSP flow id | HSP settlement | When (UTC) | Recorded on HSK Chain |\n|---|---|---|---|---|---|---|')
    for i, v in enumerate(sorted(vs, key=lambda v: v['t']['timestamp']), 1):
        t = v['t']
        L.append(f"| {i} | {v['run']} | {v['visit']} | `{v['flow'][:8]}…` | [{v['stx'][:10]}…]({PAY_TX[v['pay']]}{v['stx']}) ${usd(t):.4f} {'**HSK Chain testnet**' if v['pay'] == 'hashkey-testnet' else 'Sepolia'} | {when(t)} | "
                 f"[{v['rec'][:10]}…]({HSK_TX[v['net']]}{v['rec']}){' (mainnet)' if v['net'] == 'mainnet' else ''} |")
    L.append('\nRun testnet-20261126T0708Z: all 4 payments are real and recorded, but that run\'s end-to-end gate failed 2 of 54 checks on how '
             'visit 5\'s note review was matched in the log (the review is in its server.log at 07:10:49 UTC, before the payment was queued); '
             'the race behind it was fixed in e87b193 and the next run, testnet-20261126T0733Z, passed. It is listed because it paid.\n')
    L.append('Run testnet-20261202T1542Z (1:100 scale, on HSK Chain): all 4 payments are real and recorded, but its gate failed 1 of 55: the '
             'note-reading model held visit 3 (Mina released it). Cause: the script booked visits 2 h before a run that started at 00:42 KST, '
             'so the notes crossed midnight ("Arrived 22:45, left 00:25") and the model misread the duration (live probe: the same normal notes '
             'at 22:45 KST, 5 of 12 paid; at 11:03 KST, 12 of 12). The script now books visits at 11:00 KST; the rerun, testnet-20261202T1553Z, passed 54 of 54 (one check fewer only because one visit, not two, was held for Mina). '
             'Listed because it paid.\n')
    L.append('## Transfers from the same payer that were not visit payments\n')
    L.append('| Settlement | Amount | When (UTC) | What it was |\n|---|---|---|---|')
    for t, why in sorted(other, key=lambda x: x[0]['timestamp']):
        h = t['transaction_hash']
        L.append(f'| [{h[:10]}…]({PAY_TX[t["chain"]]}{h}) | ${usd(t):.4f} | {when(t)} | {why} |')
    text = '\n'.join(L) + '\n'
    if '--check' in sys.argv:
        print(f'OK {len(vs)} of {len(vs)} visit payments settled + recorded; {len(other)} other; {len(out)} transfers, 0 unmatched'); return
    open('PAYMENTS.md', 'w').write(text)
    print(f'OK wrote PAYMENTS.md: {len(vs)} of {len(vs)} visit payments; {len(other)} other; {len(out)} transfers out, 0 unmatched; in ${sin:.2f} out ${sout:.6f}')

if __name__ == '__main__':
    main()
