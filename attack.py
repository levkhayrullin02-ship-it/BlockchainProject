import random
def simulate_51_attack(q=.55,rounds=20,trials=1000,seed=51):
    if not 0<q<1: raise ValueError("q должен быть между 0 и 1")
    rng=random.Random(seed); wins=0; resolve=[]
    for _ in range(trials):
        honest=attacker=0
        for r in range(1,rounds+1):
            if rng.random()<q: attacker+=1
            else: honest+=1
            if honest>=3 and attacker>honest:
                wins+=1; resolve.append(r); break
        else: resolve.append(rounds)
    return {"q":q,"trials":trials,"successes":wins,"success_rate":wins/trials,
            "mean_rounds_to_resolution":sum(resolve)/len(resolve),
            "removed_recipient_transactions":wins}
