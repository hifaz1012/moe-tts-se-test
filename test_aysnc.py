import asyncio

async def say_hello():
    print("Hello")
    await asyncio.sleep(1)
    print("World")

async def main():
    # Schedule the say_hello coroutine to run
    await asyncio.gather(say_hello(), say_hello())

# Get the event loop
loop = asyncio.get_event_loop()

# Run the main coroutine until it completes
loop.run_until_complete(main())

# Close the event loop
loop.close()