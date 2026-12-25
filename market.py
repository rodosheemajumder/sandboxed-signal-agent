import random
from statistics import pstdev
from orderbook import OrderBook

ADD, CANCEL, BUY, SELL = 1, 2, 0, 1

def make_rows(n=3000, seed=7):
    """Synthetic data with a planted pattern: more buyers means price tends to rise."""
    rng, book, mid, oid = random.Random(seed), OrderBook(), 10000, 0
    rows, moves = [], []
    for _ in range(n):
        bq, aq = rng.randint(1, 100), rng.randint(1, 100)
        book.apply(ADD, BUY, oid + 1, mid - 1, bq)
        book.apply(ADD, SELL, oid + 2, mid + 1, aq)
        bid, ask = book.best_bid(), book.best_ask()
        now = (bid[0] + ask[0]) / 2
        if rows:
            moves.append(now - (rows[-1]["bid"] + rows[-1]["ask"]) / 2)
        usual = pstdev(moves[-100:-1]) if len(moves) > 20 else 0
        shock = int(usual > 0 and abs(moves[-1]) > 3 * usual)
        rows.append({"bid": bid[0], "ask": ask[0], "bid_qty": bid[1],
                     "ask_qty": ask[1], "shock": shock})
        book.apply(CANCEL, BUY, oid + 1, 0, 0)
        book.apply(CANCEL, SELL, oid + 2, 0, 0)
        oid += 2
        up = 0.5 + 0.3 * (bq - aq) / (bq + aq)
        size = 8 if rng.random() < 0.01 else 1      # rare volatility shock
        mid += size if rng.random() < up else -size
    return rows