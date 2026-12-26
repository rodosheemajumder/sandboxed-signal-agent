import os, sqlite3

def connect():
    c = sqlite3.connect(os.getenv("DB", "results.db"))
    c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, name TEXT,
                 code TEXT, train REAL, valid REAL, test REAL, error TEXT)""")
    return c

def save(name, code="", train=None, valid=None, test=None, error=None):
    with connect() as c:
        c.execute("INSERT INTO runs(name,code,train,valid,test,error) VALUES(?,?,?,?,?,?)",
                  (name, code, train, valid, test, error))