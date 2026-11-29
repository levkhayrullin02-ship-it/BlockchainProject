import time
from dataclasses import dataclass
from crypto import hash_data
from merkle import merkle_root
@dataclass
class Block:
    version:int; index:int; timestamp:float; previous_hash:str; merkle_root:str
    difficulty:int; nonce:int; transactions:list; miner_address:str
    @classmethod
    def create(cls,index,previous_hash,transactions,difficulty,miner_address):
        return cls(1,index,time.time(),previous_hash,merkle_root(transactions),difficulty,0,transactions,miner_address)
    def header_dict(self):
        return {"version":self.version,"index":self.index,"timestamp":self.timestamp,
        "previous_hash":self.previous_hash,"merkle_root":self.merkle_root,
        "difficulty":self.difficulty,"nonce":self.nonce,"miner_address":self.miner_address}
    def calculate_hash(self): return hash_data(self.header_dict())
    def validate_merkle(self): return self.merkle_root==merkle_root(self.transactions)


