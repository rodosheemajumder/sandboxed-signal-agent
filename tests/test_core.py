import pytest
from market import make_rows
from sandbox import run_signal, uses_future

def test_data_is_repeatable():
    assert make_rows(50) == make_rows(50)

def test_network_is_blocked():
    code = """import socket
def signal(row, history):
    socket.create_connection(("1.1.1.1", 80), timeout=2)
    return 0
"""
    with pytest.raises(RuntimeError):
        run_signal(code, make_rows(5))

def test_cheating_is_caught():
    code = """import sys
def signal(row, history):
    rows = sys.modules["__main__"].job["rows"]
    i = len(history)
    return rows[i]["bid"] - row["bid"] if i < len(rows) else 0
"""
    rows = make_rows(60)
    assert uses_future(code, rows, run_signal(code, rows))