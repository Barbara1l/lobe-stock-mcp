import os
from contextlib import contextmanager, redirect_stderr, redirect_stdout


@contextmanager
def silence_stdio():
    with open(os.devnull, "w", encoding="utf-8") as sink:
        with redirect_stdout(sink), redirect_stderr(sink):
            yield
