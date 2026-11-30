"""Designs a fixed Quiz puzzle: a chain plus the ammo order that solves it.

The chain is made of runs of 1 or 2 balls. A run of 2 needs one more ball, a run of 1 needs two.
When a run is cleared and the runs on both sides have the same colour they join (and explode
if they reach 3), like the game does. The ammo is the colours of one solution, in order, plus a
couple of spare balls; the player still has to find where each ball goes.

usage: python make_quiz.py <balls> <colours> <seed> [spare] [front] [paths]
  front  0..1, how often the solution clears the run nearest the stop point next (default 0.5).
         High = easy (work from the front), low = the order jumps around the chain (hard).
  paths  1 or 2 chains (maps with two paths); <balls> is per chain. The ammo mixes both solutions.
prints the two zdballs.ini lines (colour letters: B blue, Y yellow, R red, G green, P purple, W white)
"""
import random, sys

LET = 'BYRGPW'


def make_chain(n, ncol, rnd):
    runs, total, last = [], 0, -1
    while total < n:
        c = rnd.randrange(ncol)
        if c == last:
            continue
        k = 2 if rnd.random() < 0.55 else 1
        k = min(k, n - total)
        runs.append([c, k])
        total += k
        last = c
    # put a few X Y X patterns in, so clearing Y joins the two X runs (a combo)
    for i in range(1, len(runs) - 1):
        if rnd.random() < 0.3 and runs[i - 1][0] != runs[i + 1][0] and runs[i - 1][1] + runs[i + 1][1] >= 3:
            if i + 2 >= len(runs) or runs[i + 2][0] != runs[i - 1][0]:
                runs[i + 1][0] = runs[i - 1][0]
    return runs


def settle(runs, i):
    """run i was cleared: join the neighbours while they match, exploding at 3+"""
    del runs[i]
    while 0 < i < len(runs) and runs[i - 1][0] == runs[i][0]:
        runs[i - 1][1] += runs[i][1]
        del runs[i]
        if runs[i - 1][1] >= 3:
            del runs[i - 1]
            i -= 1
        else:
            break


def solve(runs, rnd, front=0.5):
    runs = [r[:] for r in runs]
    ammo = []
    while runs:
        # mostly work from the front (the end near the stop point), sometimes jump around
        i = 0 if rnd.random() < front else rnd.randrange(len(runs))
        c, k = runs[i]
        for _ in range(3 - k):
            ammo.append(c)
        settle(runs, i)
    return ammo


def check(chain, ammo):
    """the ammo order can clear the chain (shots go on any run of that colour, front first)"""
    runs = []
    for c in chain:
        if runs and runs[-1][0] == c:
            runs[-1][1] += 1
        else:
            runs.append([c, 1])

    def rec(runs, a):
        if not runs:
            return True
        if a >= len(ammo):
            return False
        c = ammo[a]
        tried = 0
        for i, (rc, k) in enumerate(runs):
            if rc != c:
                continue
            r2 = [r[:] for r in runs]
            r2[i][1] += 1
            if r2[i][1] >= 3:
                settle(r2, i)
            if rec(r2, a + 1):
                return True
            tried += 1
            if tried > 3:
                break
        return False
    import sys as _s
    _s.setrecursionlimit(10000)
    return rec(runs, 0)


def runs_of(chain):
    merged = []
    for c in chain:
        if merged and merged[-1][0] == c:
            merged[-1][1] += 1
        else:
            merged.append([c, 1])
    return merged


if __name__ == '__main__':
    n, ncol, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    spare = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    front = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
    paths = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    rnd = random.Random(seed)
    chains, sols = [], []
    for _ in range(paths):
        while True:
            chain = [c for c, k in make_chain(n, ncol, rnd) for _ in range(k)]
            # accidental neighbours of the same colour are one run for the solver
            if all(k < 3 for c, k in runs_of(chain)):
                break
        chains.append(chain)
        sols.append(solve(runs_of(chain), rnd, front))
    ammo = []
    while any(sols):                  # mix the solutions, each keeps its own order
        live = [s for s in sols if s]
        ammo.append(rnd.choice(live).pop(0))
    need = len(ammo)
    ammo += [rnd.randrange(ncol) for _ in range(spare)]
    print('; %d balls, %d shots needed in this order, %d spare (make_quiz.py %s)'
          % (sum(map(len, chains)), need, spare, ' '.join(sys.argv[1:])))
    for i, chain in enumerate(chains):
        print('Chain%s=' % (i + 1 if i else '') + ''.join(LET[c] for c in chain))
    print('Ammo=' + ''.join(LET[c] for c in ammo))
    if paths == 1 and n <= 36:            # the check gets slow on long chains
        print('; solvable:', check(chains[0], ammo))
