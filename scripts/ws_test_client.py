import asyncio
import time

import websockets


async def main():
    uri = "ws://127.0.0.1:8000/ws/traffic/"
    async with websockets.connect(uri) as ws:
        print("connected")
        start = time.time()
        recv = 0
        while recv < 5 and time.time() - start < 10:
            msg = await ws.recv()
            print(msg)
            recv += 1


if __name__ == "__main__":
    asyncio.run(main())
