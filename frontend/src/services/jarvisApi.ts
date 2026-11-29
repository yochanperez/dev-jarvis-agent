import type { ChatResponse, ToolInfo } from '../types/agent';

export async function fetchTools(): Promise<ToolInfo[]> {
  const res = await fetch('/api/tools');
  if (!res.ok) throw new Error('No se pudieron cargar las herramientas');
  return res.json();
}

export async function sendPromptToJarvis(prompt: string): Promise<ChatResponse> {
  const res = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt })
  });
  if (!res.ok) throw new Error('Error al comunicarse con el orquestador');
  return res.json();
}
