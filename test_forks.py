from network import *
def test_fork_experiment():
    assert len(fork_frequency_experiment())>=5
    assert len(P2PNetwork(3,1).simulate()["chain_heights"])==3
