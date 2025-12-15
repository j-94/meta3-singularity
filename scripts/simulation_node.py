import asyncio

async def causality_loop(seed=3.314):
    """Evolves a bare Cauchy seed into a full ruliad branch."""
    v = complex(seed, seed)
    while abs(v := v * v + seed) < 1e10:
        yield {"node": v.real, "energy": abs(v)}
        await asyncio.sleep(0)

if __name__ == "__main__":
    async def main():
        async for packet in causality_loop():
            print(packet)
    asyncio.run(main())