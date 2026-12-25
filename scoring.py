def moves(rows):
    mid = [(r["bid"] + r["ask"]) / 2 for r in rows]
    return [mid[i + 1] - mid[i] for i in range(len(mid) - 1)]

def corr(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    top = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    bot = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
    return top / bot if bot else 0.0

def score(signal_values, rows):
    return corr(signal_values[:-1], moves(rows))