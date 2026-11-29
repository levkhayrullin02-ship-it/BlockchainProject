import random, math, time
MAX_TARGET=2**256
def target_for_difficulty(d):
    if d<1: raise ValueError("difficulty должна быть >= 1")
    return MAX_TARGET//d
def mine_block(block,max_nonce=10_000_000):
    target=target_for_difficulty(block.difficulty); start=time.perf_counter()
    for nonce in range(max_nonce):
        block.nonce=nonce
        if int(block.calculate_hash(),16)<target:
            return nonce,time.perf_counter()-start,block.calculate_hash()
    raise RuntimeError("Nonce не найден; уменьшите сложность")
def valid_pow(block): return int(block.calculate_hash(),16)<target_for_difficulty(block.difficulty)
def retarget(old,expected,actual):
    return max(1,int(old*expected/actual)) if actual>0 else old
def mining_experiment(levels=(1000,10000,100000),n=30,rate=250000,seed=2026):
    rng=random.Random(seed); out=[]
    for d in levels:
        times=[]; hashes=[]
        for _ in range(n):
            u=max(rng.random(),1e-15)
            attempts=math.ceil(math.log(1-u)/math.log(1-1/d))
            hashes.append(attempts); times.append(attempts/rate)
        mean=sum(times)/n
        out.append({"difficulty":d,"mean_seconds":mean,
        "variance":sum((x-mean)**2 for x in times)/n,"min_seconds":min(times),
        "max_seconds":max(times),"mean_hashes":sum(hashes)/n,"times":times})
    return out
