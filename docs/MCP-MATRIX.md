# MCP → System Matrix Translation

```
┌----------------------┐
│ AI-SDK-PROVIDER-CLAUDE-CODE │ ···> Channel-MCP
└----------------------┘
Nodes:
- MCP: tool-call interface
- NODE: provider adapter  
- STREAM: SSE transport
- CLANK: kernel hook

Rules:
1. MCP → NODE (bind claude-code as AI provider)
2. NODE → STREAM (expose via /chat/api route)
3. STREAM → CLANK (sink into runtime)
4. CLANK → MCP (loopback for stateless prompts)
Vector: The provider converts Claude Code’s MCP tool messages into Vercel AI SDK stream tokens while preserving session continuity via hidden thread-id headers.
```