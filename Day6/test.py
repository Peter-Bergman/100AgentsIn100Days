import asyncio
import queue
import threading

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

q = queue.Queue()
output_queue = queue.Queue()

async def get_input():
    while True:
        text = await loop.run_in_executor(None, input)
        q.put(text)


def queue_generator():
    while True:
        yield q.get()

def get_input_generator():
    async def threaded_coroutine():
        print("hello")

    for message in queue_generator():
        new_message = "yielded from generator: " + message
        output_queue.put(new_message)
        loop.create_task(ws.send(transcribed_result))


async def consume_output_queue():
    while True:
        result = await loop.run_in_executor(None, output_queue.get)
        print("processed from worker: ",result)



loop.create_task(get_input())
loop.create_task(consume_output_queue())

thread = threading.Thread(target=get_input_generator)
thread.start()
loop.run_forever()