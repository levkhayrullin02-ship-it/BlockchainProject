from crypto import *
from transaction import make_coinbase
from block import Block
from pow import *
def test_block_pow():
    _,p=generate_key_pair(); a=address_from_public_key(p)
    b=Block.create(1,"0"*64,[make_coinbase(a,50)],10,a)
    mine_block(b); assert b.validate_merkle() and valid_pow(b)
