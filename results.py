from db import connect

def f(v):
    return "-" if v is None else f"{v:.3f}"

print("| Approach | Train | Valid | Test |")
print("|---|---|---|---|")
query = "select * from runs where run_id=(select max(run_id) from runs) order by id"
for r in connect().execute(query):
    print(f"| {r['name']} | {f(r['train'])} | {f(r['valid'])} | {f(r['test'])} |")