from crypto import generate_key_pair,sign,verify,hash_data
def test_signatures():
    a,b=generate_key_pair(); s=sign(a,b"abc")
    assert verify(b,b"abc",s) and not verify(b,b"abd",s)
def test_json_canonical():
    assert hash_data({"a":1,"b":2})==hash_data({"b":2,"a":1})
