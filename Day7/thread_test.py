from queue import Queue
from threading import Thread
import time


def wait_for_q(q_name):
    print("waiting for q ")
    q = Queue()
    q.get()

t = Thread(target=wait_for_q, daemon=True, args=["numba1"])
t.start()

while True:
    time.sleep(2)
    print("another iteration in main thread")
