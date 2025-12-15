# AUTO-GENERATED: claudecode Topology Extract
from dataclasses import dataclass
from typing import Dict, List

@dataclass
class Module:
    name: str
    deps: List[str]
    schema: Dict[str, str]
    prompt_signature: List[str]

SYSTEM_MATRIX = {
    "llm.py": Module(
        name="llm",
        deps=["util.py", "schema.py"],
        schema={"ChatMessage": "role|content", "ToolCall": "id|type|args"},
        prompt_signature=["anthropic.claude-3-5-sonnet", "openai.gpt-4-turbo", "google.gemini-1.5"]
    ),
    "schema.py": Module(
        name="schema",
        deps=[],
        schema={"ToolSpec": "name|description", "Response": "text|tool_calls"},
        prompt_signature=[]
    ),
    "prompt/": Module(
        name="prompt_bank",
        deps=["schema.py", "llm.py"],
        schema={"PromptSpec": "templates|variables"},
        prompt_signature=["system.prompt", "user.prompt", "chain-of-thought.prompt"]
    ),
    "util.py": Module(
        name="tools",
        deps=[],
        schema={"Projection": "vector|metadata"},
        prompt_signature=["wiki.generate", "shell.exec", "code.synthesize"]
    )
}

# Semantics distilled to 4-Vector (A·U·P·E·T·M)
META_SEMANTICS = {
    "architecture": "modular-libraries → prompt-bank → api-router",
    "axiom": "Any LLM call = function(prompt,schema) → response",
    "loop": "prompt ↦ LLM ↦ tool-use ↦ schema-validation ↦ retry",
    "emergence": "Auto-prompting via schema introspection"
}