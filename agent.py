import os, re
from db import save
from market import make_rows
from ml import train_model, predict
from sandbox import run_signal, uses_future
from scoring import score

SAMPLE = """def signal(row, history):
    return (row["bid_qty"] - row["ask_qty"]) / (row["bid_qty"] + row["ask_qty"])
"""

def propose(feedback):
    if not os.getenv("ANTHROPIC_API_KEY"):
        return SAMPLE
    import anthropic
    prompt = ("Write only Python code defining signal(row, history) that returns a float "
              "predicting the next mid price change. row has bid, ask, bid_qty, ask_qty, "
              "shock; history is a list of rows up to now. Standard library only. "
              "Earlier attempts and training scores:\n" + feedback)
    msg = anthropic.Anthropic().messages.create(
        model="claude-sonnet-5-6", max_tokens=4000,
        messages=[{"role": "user", "content": prompt}])
    text = "".join(b.text for b in msg.content if b.type == "text")
    return re.sub(r"```(python)?", "", text).strip()

def research(rounds=3):
    rows = make_rows()
    train, valid, test = rows[:1800], rows[1800:2400], rows[2400:]

    weights = train_model(train)
    save("ML baseline", train=score(predict(weights, train), train),
         valid=score(predict(weights, valid), valid),
         test=score(predict(weights, test), test))

    feedback, best = "", None
    for i in range(1, rounds + 1):
        name = f"AI round {i}" if os.getenv("ANTHROPIC_API_KEY") else f"Sample round {i}"
        code = ""
        try:
            code = propose(feedback)
            out = run_signal(code, train)
            if uses_future(code, train, out):
                raise RuntimeError("rejected: output changed when future rows were removed")
            t = score(out, train)
            v = score(run_signal(code, valid), valid)
            save(name, code, t, v)
            feedback += f"{code}\ntrain score: {t:.3f}\n"
            if best is None or v > best[0]:
                best = (v, t, code)
        except Exception as e:
            save(name, code, error=str(e))
            feedback += f"{code}\nerror: {e}\n"
    if best:
        v, t, code = best
        save("Best signal", code, t, v, score(run_signal(code, test), test))

if __name__ == "__main__":
    research()
    print("done")