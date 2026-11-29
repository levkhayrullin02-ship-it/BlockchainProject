import random
def fork_frequency_experiment():
    rng=random.Random(44); out=[]
    for interval,delay in [(10,1),(10,3),(10,6),(5,5),(3,6),(2,8)]:
        count=0; trials=1000
        for _ in range(trials):
            a=rng.expovariate(1/interval); b=rng.expovariate(1/interval)
            count += abs(a-b)<delay
        out.append({"block_interval":interval,"delay":delay,"fork_rate":count/trials})
    return out

class P2PNetwork:
    """Событийная эмуляция узлов и задержанных сообщений, без реальных сокетов."""
    def __init__(self,nodes=4,propagation_delay=2,seed=7):
        self.nodes=nodes; self.delay=propagation_delay; self.rng=random.Random(seed)
        self.chains={i:["GENESIS"] for i in range(nodes)}
        self.mempools={i:set() for i in range(nodes)}
        self.queue=[]; self.fork_events=0
    def publish_transaction(self,txid):
        for p in self.mempools.values(): p.add(txid)
    def broadcast(self,block,tick): self.queue.append((tick+self.delay,block))
    def step(self,tick):
        due=[x for x in self.queue if x[0]<=tick]; self.queue=[x for x in self.queue if x[0]>tick]
        for _,b in due:
            for node,chain in self.chains.items():
                if b["parent"] in chain:
                    candidate=chain[:chain.index(b["parent"])+1]+[b["id"]]
                    if b["parent"]!=chain[-1]: self.fork_events+=1
                    if len(candidate)>len(chain):
                        self.chains[node]=candidate
                        for tx in b["txids"]: self.mempools[node].discard(tx)
    def simulate(self,rounds=20,block_interval=5):
        self.publish_transaction("tx-demo")
        for r in range(rounds):
            tick=r*block_interval
            # Два узла одновременно строят конкурирующие блоки на одной вершине.
            # Это намеренно усиливает вероятность форка для демонстрации.
            parent=self.chains[0][-1]
            miners=[0, 1 if self.nodes>1 else 0]
            for j,miner in enumerate(miners):
                block={"id":f"B{r}-{miner}-{j}","parent":parent,
                       "txids":list(self.mempools[miner])[:1]}
                self.broadcast(block,tick)
            self.step(tick+self.delay)
        return {"fork_events":self.fork_events,
                "chain_heights":[len(c)-1 for c in self.chains.values()],
                "mempool_sizes":[len(p) for p in self.mempools.values()]}
