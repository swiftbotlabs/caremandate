import json, glob, os, urllib.request, time, sys
RPC='https://sepolia.gateway.tenderly.co'
def rc(h):
    for i in range(4):
        try:
            r=json.loads(urllib.request.urlopen(urllib.request.Request(RPC,json.dumps({"jsonrpc":"2.0","id":1,"method":"eth_getTransactionReceipt","params":[h]}).encode(),{"Content-Type":"application/json","User-Agent":"curl/8"}),timeout=30).read())['result']
            if r: return r
        except Exception: pass
        time.sleep(2+i*2)
    return None
def blk(n):
    r=json.loads(urllib.request.urlopen(urllib.request.Request(RPC,json.dumps({"jsonrpc":"2.0","id":1,"method":"eth_getBlockByNumber","params":[n,False]}).encode(),{"Content-Type":"application/json","User-Agent":"curl/8"}),timeout=30).read())['result']
    return time.strftime('%d %b %H:%M', time.gmtime(int(r['timestamp'],16)))
rows=[]
for d in sorted(glob.glob('evidence/testnet-*')):
    for l in open(d+'/payments.txt'):
        p=l.split()
        if len(p)>=7: rows.append((os.path.basename(d), f'visit {p[1]}', p[4], p[5], p[6]))
p2=json.load(open('evidence/makeup-20261127T1054Z/phase2.json')); rows.append(('makeup-20261127T1054Z','make-up visit 2',p2['flowId'],p2['settlementTx'],p2['markPaidTx']))
m=[json.loads(l) for l in open('evidence/mainnet-visit-20261126T0437Z/server.log') if '"txHash"' in l]
mv=m[0]; rows.append(('mainnet-visit-20261126T0437Z','visit 1 (contract on HSK mainnet)',mv.get('flowId','?'),mv['txHash'],'(mainnet markPaid: see README)'))
out=['| # | Run | Visit | HSP flow id | Sepolia settlement (status) | When (UTC) | Recorded on HSK |','|---|---|---|---|---|---|---|']
ok=0
for i,(run,vis,flow,stx,rec) in enumerate(rows,1):
    hr=None
    if not rec.startswith('('):
        hr=json.loads(urllib.request.urlopen(urllib.request.Request('https://testnet.hsk.xyz',json.dumps({'jsonrpc':'2.0','id':1,'method':'eth_getTransactionReceipt','params':[rec]}).encode(),{'Content-Type':'application/json','User-Agent':'curl/8'}),timeout=30).read())['result']
        assert hr and hr['status']=='0x1', rec
    r=rc(stx); st='ok' if r and r['status']=='0x1' else 'NOT FOUND' if not r else 'failed'; ok+= st=='ok'
    when=blk(r['blockNumber']) if r else '?'
    out.append(f'| {i} | {run} | {vis} | `{str(flow)[:8]}…` | [{stx[:10]}…](https://sepolia.etherscan.io/tx/{stx}) ({st}) | {when} | {rec if rec.startswith("(") else "["+rec[:10]+"…](https://testnet-explorer.hskchain.net/tx/"+rec+")"} |')
print('\n'.join(out)); print(f'\n{ok} of {len(rows)} settlements confirmed status 1 on Sepolia', file=sys.stderr)
