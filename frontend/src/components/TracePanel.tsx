import type { ToolTrace } from '../types/agent';

export function TracePanel({ traces }: { traces: ToolTrace[] }) {
  if (!traces.length) return null;

  return (
    <div className="traces-box">
      <div className="traces-header">
        <span>⚡ Traza de Function Calling ({traces.length} herramienta/s ejecutada/s)</span>
      </div>
      <div className="traces-grid">
        {traces.map((t, idx) => (
          <div key={idx} className="trace-card">
            <div className="trace-title">
              <code>{t.tool_name}()</code>
              <span className="trace-args">{JSON.stringify(t.arguments)}</span>
            </div>
            <pre className="trace-output">{JSON.stringify(t.result, null, 2)}</pre>
          </div>
        ))}
      </div>
    </div>
  );
}
