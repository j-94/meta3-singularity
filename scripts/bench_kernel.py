import asyncio
from convex import ConvexClient
import math

client = ConvexClient('dev:abc123')

async def delta_stream():
    """Live causal update stream based on Convex mutations"""
    async for Δ in client.subscribe("tasks_graph_snapshot"):
        t0 = Δ['causal_order']
        # Map timestamp to System Matrix row
        col = int(math.log2(abs(t0))) % 128
        yield (Δ['src'],
               Δ['dst'],
               Δ['timestamp'])

if __name__ == "__main__":
    asyncio.run(delta_stream())