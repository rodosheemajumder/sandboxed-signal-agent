import os, sqlite3

def connect():
    c = sqlite3.connect(os.getenv("DB", "results.db"))
    c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, run_id INTEGER,
                 name TEXT, code TEXT, train REAL, valid REAL, test REAL,
                 error TEXT, attempts INTEGER)""")
    return c

def next_run():
    with connect() as c:
        return c.execute("SELECT COALESCE(MAX(run_id), 0) + 1 FROM runs").fetchone()[0]

def save(run_id, name, code="", train=None, valid=None, test=None, error=None, attempts=1):
    with connect() as c:
        c.execute("INSERT INTO runs(run_id,name,code,train,valid,test,error,attempts) "
                  "VALUES(?,?,?,?,?,?,?,?)",
                  (run_id, name, code, train, valid, test, error, attempts))