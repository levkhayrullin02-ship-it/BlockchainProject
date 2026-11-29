from crypto import sha256, canonical_json
def tx_hash(tx): return sha256(canonical_json(tx.to_dict() if hasattr(tx,"to_dict") else tx))
def merkle_root(txs):
    if not txs: return sha256(b"").hex()
    level=[tx_hash(t) for t in txs]
    while len(level)>1:
        if len(level)%2: level.append(level[-1])
        level=[sha256(level[i]+level[i+1]) for i in range(0,len(level),2)]
    return level[0].hex()
def merkle_proof(txs,index):
    if index<0 or index>=len(txs): raise IndexError("Индекс вне диапазона")
    level=[tx_hash(t) for t in txs]; proof=[]; idx=index
    while len(level)>1:
        if len(level)%2: level.append(level[-1])
        sibling=idx-1 if idx%2 else idx+1
        proof.append(("left" if idx%2 else "right",level[sibling].hex()))
        level=[sha256(level[i]+level[i+1]) for i in range(0,len(level),2)]; idx//=2
    return proof
def verify_proof(root,tx,proof):
    try:
        cur=tx_hash(tx)
        for side,h in proof:
            sib=bytes.fromhex(h); cur=sha256(sib+cur) if side=="left" else sha256(cur+sib)
        return cur.hex()==root
    except (ValueError,TypeError): return False
