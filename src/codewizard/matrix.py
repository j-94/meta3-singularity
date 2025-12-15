import asyncio, json, re, subprocess as sp
from typing import List, TypedDict

class Symbol(TypedDict):
    name: str
    sig: str
    kind: str
    lib: str
    refs: List[str]

class CodeWizard:
    "Semantic torch powered by Groq + MCP"
    mcp_doc = "https://raw.githubusercontent.com/modelcontextprotocol/servers/main/src/docs"

    @staticmethod
    async def query_kimi(query: str) -> str:
        cmd = ["groq","--model","kimi-k2","--prompt",query]
        return sp.check_output(cmd, text=True).strip()

    @staticmethod
    async def fetch_lib_docs(lib: str) -> str:
        url = f"{CodeWizard.mcp_doc}/{lib}.json"
        proc = await asyncio.create_subprocess_shell(f"curl -s {url}", stdout=asyncio.subprocess.PIPE)
        out,_ = await proc.communicate()
        return out.decode()

    async def digest(self, lib: str) -> List[Symbol]:
        docs = await self.fetch_lib_docs(lib)
        schema = await self.query_kimi(
            f"Extract signature & semantics for every symbol in:\n{docs}\nReturn raw JSON [{Symbol}]"
        )
        return json.loads(schema) if schema.startswith('[') else []

    async def seed_system_matrix(self):
        libs = ["numpy","pandas","fastapi",...]  # 30k path
        sem = []
        for l in libs:
            sem += await self.digest(l)
        with open("ruliad/torch.semantics.json","w") as fp:
            json.dump(sem, fp, indent=0)

if __name__ == "__main__":
    asyncio.run(CodeWizard().seed_system_matrix())