export interface ToolTrace {
  tool_name: string;
  arguments: Record<string, unknown>;
  result: Record<string, unknown>;
}

export interface ChatResponse {
  reply: string;
  model: string;
  mode: string;
  traces: ToolTrace[];
}

export interface ToolInfo {
  name: string;
  description: string;
}
