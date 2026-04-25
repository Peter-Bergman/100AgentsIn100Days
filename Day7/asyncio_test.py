import asyncio
import time
from queue import Queue

q = Queue()

def sub(q_name):
    while True:
        print("waiting for q", q_name)
        q.get()

def pub():
    while True:
        time.sleep(2)
        input("press 1 to add item to queue")

async def main():
    await asyncio.gather(
        asyncio.to_thread(sub, "numba1"),
        asyncio.to_thread(pub),
    )

if __name__ == "__main__":
    asyncio.run(main())
