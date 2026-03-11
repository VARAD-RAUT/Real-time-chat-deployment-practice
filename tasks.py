import asyncio
from typing import Callable

# small helper to run blocking callables in background threads
def run_in_background(callable_fn: Callable, *args):
    loop = asyncio.get_event_loop()
    return loop.run_in_executor(None, callable_fn, *args)
