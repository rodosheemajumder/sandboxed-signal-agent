import ast, json, re, urllib.request
from db import save, next_run
from market import make_rows
from ml import train_model, predict
from sandbox import run_signal, uses_future
from scoring import score

MODEL = "qwen2.5-coder:3b"

NAMES = {"bid", "ask", "bid_qty", "ask_qty", "shock"}
FUNCS = {"abs", "min", "max"}

def build(text):
    for line in text.replace("`", "").splitlines():
        expr = line.strip().removeprefix("return ").split("=")[-1].strip()
        try:
            tree = ast.parse(expr, mode="eval")
        except SyntaxError:
            continue
        used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        if used & NAMES and used <= NAMES | FUNCS:
            lines = ["def signal(row, history):"]
            lines += [f'    {n} = row["{n}"]' for n in sorted(used & NAMES)]
            lines.append(f"    return {expr}")
            return "\n".join(lines)
    raise RuntimeError("model did not return a usable formula: " + text[:200])

def propose(feedback):
    prompt = ("Write ONE Python arithmetic expression that predicts if a price will go up "
              "(positive) or down (negative). Variables: bid_qty (size waiting to buy), "
              "ask_qty (size waiting to sell), bid, ask, shock. More buying than selling "
              "pushes the price up. Reply with the expression only, on one line.\n"
              "Earlier attempts:\n" + feedback[-600:] + "\nTry a different expression.")
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False,
                       "options": {"temperature": 0.7, "num_predict": 80}}).encode()
    request = urllib.request.Request("http://localhost:11434/api/generate", data=body,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        return build(json.load(response)["response"])

def research(rounds=3, tries=3):
    run_id = next_run()
    rows = make_rows()
    train, valid, test = rows[:1800], rows[1800:2400], rows[2400:]

    weights = train_model(train)
    save(run_id, "ML baseline", train=score(predict(weights, train), train),
         valid=score(predict(weights, valid), valid),
         test=score(predict(weights, test), test))

    feedback, best = "", None
    for i in range(1, rounds + 1):
        name = f"AI round {i}"
        for attempt in range(1, tries + 1):
            code = ""
            try:
                code = propose(feedback)
                out = run_signal(code, train)
                if len(set(out)) < 2:
                    raise RuntimeError("signal gives the same value every time")
                if uses_future(code, train, out):
                    raise RuntimeError("rejected: used future data")
                t = score(out, train)
                if t<0:
                    code=code.replace( "return", "return -(") + " )"
                    t= -t
                    
                v = score(run_signal(code, valid), valid)
                save(run_id, name, code, t, v, attempts=attempt)
                feedback += f"{code}\ntrain score: {t:.3f}\n"
                if best is None or v > best[0]:
                    best = (v, t, code)
                break
            except Exception as e:
                feedback += f"{code}\nerror: {e}\n"
                if attempt == tries:
                    save(run_id, name, code, error=str(e), attempts=attempt)
    if best:
        v, t, code = best
        try:
            save(run_id, "Best signal", code, t, v, score(run_signal(code, test), test))
        except Exception as e:
            save(run_id, "Best signal", code, t, v, error=str(e))

if __name__ == "__main__":
    research()
    print("done")
    