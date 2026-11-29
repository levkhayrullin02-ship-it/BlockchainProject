from merkle import *
def test_proof_cases():
    t=[{"n":1},{"n":2},{"n":3}]; r=merkle_root(t); p=merkle_proof(t,1)
    assert verify_proof(r,t[1],p)
    assert not verify_proof(r,{"n":8},p)
    assert not verify_proof("ff"*32,t[1],p)
