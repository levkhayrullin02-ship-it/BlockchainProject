from dataclasses import dataclass, field
from typing import Optional
from crypto import hash_data, sign, public_key_bytes, verify, address_from_public_key
from cryptography.hazmat.primitives.asymmetric import ec

@dataclass
class TxInput:
    tx_id: str
    output_index: int
    signature: Optional[str] = None
    pubkey: Optional[str] = None
    def signing_dict(self): return {"tx_id": self.tx_id, "output_index": self.output_index}

@dataclass
class TxOutput:
    address: str
    amount: int
    def to_dict(self): return {"address": self.address, "amount": self.amount}

@dataclass
class Transaction:
    inputs: list
    outputs: list
    coinbase: bool = False
    tx_id: str = ""
    def signing_payload(self, i):
        return str({"inputs":[x.signing_dict() for x in self.inputs],
                    "outputs":[x.to_dict() for x in self.outputs],"input_index":i}).encode()
    def calculate_id(self):
        self.tx_id = hash_data({"inputs":[{"tx_id":x.tx_id,"output_index":x.output_index,
            "signature":x.signature,"pubkey":x.pubkey} for x in self.inputs],
            "outputs":[x.to_dict() for x in self.outputs],"coinbase":self.coinbase})
        return self.tx_id
    def sign_input(self, i, private_key):
        self.inputs[i].signature = sign(private_key,self.signing_payload(i)).hex()
        self.inputs[i].pubkey = public_key_bytes(private_key.public_key()).hex()
        self.calculate_id()
    def to_dict(self):
        if not self.tx_id: self.calculate_id()
        return {"tx_id":self.tx_id,"coinbase":self.coinbase,
          "inputs":[{"tx_id":x.tx_id,"output_index":x.output_index,"signature":x.signature,"pubkey":x.pubkey} for x in self.inputs],
          "outputs":[x.to_dict() for x in self.outputs]}

def make_coinbase(address, reward):
    if reward <= 0: raise ValueError("Награда должна быть положительной")
    t=Transaction([], [TxOutput(address,reward)], True); t.calculate_id(); return t
