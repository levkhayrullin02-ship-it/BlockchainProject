from crypto import *
from transaction import *
from utxo import *
def test_double_spend():
    k,p=generate_key_pair(); a=address_from_public_key(p); u=UTXOSet()
    u.add_genesis_output("fund",0,TxOutput(a,10))
    x=Transaction([TxInput("fund",0)],[TxOutput("dest",10)]); x.sign_input(0,k)
    assert u.validate(x); u.apply(x)
    y=Transaction([TxInput("fund",0)],[TxOutput("dest2",10)]); y.sign_input(0,k)
    assert not u.validate(y)
