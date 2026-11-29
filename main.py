from crypto import generate_key_pair,address_from_public_key
from transaction import Transaction,TxInput,TxOutput,make_coinbase
from utxo import UTXOSet
from merkle import merkle_root,merkle_proof,verify_proof
from block import Block
from pow import mine_block,valid_pow,retarget,mining_experiment
from network import P2PNetwork,fork_frequency_experiment
from attack import simulate_51_attack

def main():
    print("=== ЧАСТЬ 3: UTXO / DOUBLE SPENDING ===")
    apriv,apub=generate_key_pair(); _,bpub=generate_key_pair()
    alice=address_from_public_key(apub); bob=address_from_public_key(bpub)
    state=UTXOSet(); state.add_genesis_output("genesis",0,TxOutput(alice,50))
    first=Transaction([TxInput("genesis",0)],[TxOutput(bob,30),TxOutput(alice,20)])
    first.sign_input(0,apriv); print("Первая транзакция:",state.validate(first)); state.apply(first)
    second=Transaction([TxInput("genesis",0)],[TxOutput(bob,50)])
    second.sign_input(0,apriv); print("Повторная трата:",state.validate(second))
    try: state.apply(second)
    except ValueError as e: print("Отклонена:",e)
    print("Coinbase txid:",make_coinbase(alice,50).tx_id[:20])
    print("\\n=== ЧАСТЬ 4: MERKLE ===")
    txs=[{"id":"tx1","amount":10},{"id":"tx2","amount":20},{"id":"tx3","amount":30}]
    root=merkle_root(txs); proof=merkle_proof(txs,1)
    print("Корректное доказательство:",verify_proof(root,txs[1],proof))
    print("Подмена транзакции:",verify_proof(root,{"id":"tx2","amount":999},proof))
    print("Подмена корня:",verify_proof("00"*32,txs[1],proof))
    print("\\n=== ЧАСТЬ 5: POW ===")
    _,minerpub=generate_key_pair(); miner=address_from_public_key(minerpub)
    block=Block.create(1,"0"*64,[make_coinbase(miner,50)],1000,miner)
    nonce,elapsed,digest=mine_block(block)
    print("Nonce:",nonce,"время:",round(elapsed,6),"PoW:",valid_pow(block),"hash:",digest)
    print("Retarget (1000, ожидается 10с, фактически 20с):",retarget(1000,10,20))
    for row in mining_experiment():
        print("Статистика:",{k:round(v,8) if isinstance(v,float) else v for k,v in row.items() if k!="times"})
    print("\\n=== ЧАСТЬ 6: P2P / FORKS ===")
    print("Сеть:",P2PNetwork(4,2).simulate())
    for row in fork_frequency_experiment(): print("Форки:",row)
    print("\\n=== ЧАСТЬ 7: ATTACK 51% ===")
    print(simulate_51_attack(.55,20,1000))
    print("\\nДемонстрация завершена.")
if __name__=="__main__": main()
