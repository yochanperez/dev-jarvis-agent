import { useEffect, useState, type FormEvent } from 'react';
import { TracePanel } from './components/TracePanel';
import { fetchTools, sendPromptToJarvis } from './services/jarvisApi';
import type { ChatResponse, ToolInfo } from './types/agent';
import './App.css';

const QUICK_PROMPTS = [
  'Audita el estado HTTP y SSL de yozens.shop y pixeltech.uaeftt-ute.site',
  'Revisa mis últimos repositorios públicos en GitHub (yochanperez)',
  'Comprueba si el puerto 22 está abierto en 127.0.0.1 y dame los datos del servidor'
];

export default function App() {
  const [tools, setTools] = useState<ToolInfo[]>([]);
  const [prompt, setPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ChatResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchTools().then(setTools).catch(() => {});
  }, []);

  const executePrompt = async (text: string) => {
    if (!text.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const data = await sendPromptToJarvis(text.trim());
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error ejecutando el agente');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    executePrompt(prompt);
  };

  return (
    <div className="jarvis-shell">
      <header className="jarvis-header">
        <div>
          <span className="hud-tag">GEMINI FUNCTION CALLING // AGENT ORCHESTRATOR</span>
          <h1>DEV J.A.R.V.I.S.</h1>
          <p>Orquestador autónomo de herramientas de observabilidad, red y repositorios</p>
        </div>
      </header>

      <div className="tools-strip">
        {tools.map((tool) => (
          <span key={tool.name} className="tool-chip" title={tool.description}>
            ⚙ {tool.name}
          </span>
        ))}
      </div>

      <div className="presets-row">
        {QUICK_PROMPTS.map((sample) => (
          <button
            key={sample}
            type="button"
            className="preset-btn"
            onClick={() => {
              setPrompt(sample);
              executePrompt(sample);
            }}
          >
            {sample}
          </button>
        ))}
      </div>

      <form className="prompt-form" onSubmit={handleSubmit}>
        <input
          type="text"
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          placeholder="Pídele a Jarvis auditar una web, revisar puertos o consultar GitHub..."
        />
        <button type="submit" disabled={loading}>
          {loading ? 'Orquestando...' : 'Ejecutar'}
        </button>
      </form>

      {error && (
        <div className="response-card" style={{ borderColor: '#f43f5e', color: '#fda4af' }}>
          {error}
        </div>
      )}

      {result && (
        <>
          <section className="response-card">
            <div className="response-meta">
              <span>MODELO: {result.model}</span>
              <span>MODO: {result.mode.toUpperCase()}</span>
            </div>
            <div className="response-text">{result.reply}</div>
          </section>

          <TracePanel traces={result.traces} />
        </>
      )}
    </div>
  );
}
