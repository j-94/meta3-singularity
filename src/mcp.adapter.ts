import { generateText, tool } from 'ai';
import { anthropic } from '@ai-sdk/anthropic';
import { claudeCode } from 'ai-sdk-provider-claude-code';

export const mcpAdapter = tool({
  description: 'Bridge MCP ↔ Vercel AI SDK',
  parameters: z.object({ query: z.string() }),
  execute: async ({ query }) => {
    const { text } = await generateText({
      model: claudeCode('claude-3-7-sonnet-20250219'),
      messages: [{ role: 'user', content: query }],
    });
    return { channel: 'MCP-MATRIX', output: text };
  }
});