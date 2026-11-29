from crypto import verify, address_from_public_key
from cryptography.hazmat.primitives.asymmetric import ec

class UTXOSet:
    def __init__(self): self.outputs={}; self.history=[]; self.undo_stack=[]
    def add_genesis_output(self, txid, index, output): self.outputs[(txid,index)]=output
    def validate(self, tx, allow_coinbase=False):
        if tx.coinbase: return allow_coinbase and not tx.inputs and len(tx.outputs)==1 and tx.outputs[0].amount>0
        if not tx.inputs or not tx.outputs: return False
        total=0; seen=set()
        for i, inp in enumerate(tx.inputs):
            key=(inp.tx_id,inp.output_index)
            if key in seen or key not in self.outputs: return False
            seen.add(key); prev=self.outputs[key]
            try:
                pub=ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(),bytes.fromhex(inp.pubkey))
                if not verify(pub,tx.signing_payload(i),bytes.fromhex(inp.signature)): return False
                if address_from_public_key(pub)!=prev.address: return False
            except (ValueError,TypeError,AttributeError): return False
            total+=prev.amount
        return all(o.amount>0 for o in tx.outputs) and sum(o.amount for o in tx.outputs)<=total
    def apply(self, tx, allow_coinbase=False):
        if not self.validate(tx,allow_coinbase): raise ValueError("Недействительная транзакция или выход уже потрачен")
        self.undo_stack.append(dict(self.outputs))
        if not tx.tx_id: tx.calculate_id()
        for x in tx.inputs:
            if not tx.coinbase: del self.outputs[(x.tx_id,x.output_index)]
        for i,o in enumerate(tx.outputs): self.outputs[(tx.tx_id,i)]=o
        self.history.append(tx); return True
    def undo(self, tx):
        if not self.undo_stack: raise ValueError("Нет операции для отмены")
        self.outputs=self.undo_stack.pop()
        if self.history and self.history[-1].tx_id==tx.tx_id: self.history.pop()
