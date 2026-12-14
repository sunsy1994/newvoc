export type AgentStep = {
  node: string;
  label: string;
  status: "running" | "done" | "failed";
  tool?: string;
  detail?: string;
  elapsed_ms?: number;
};

export type AgentProgress = { steps: AgentStep[]; elapsedMs?: number };

export async function readAgentResponse<T>(response: Response, onProgress: (value: AgentProgress) => void): Promise<T> {
  if (!response.headers.get("content-type")?.includes("application/x-ndjson")) return response.json();

  const reader = response.body?.pipeThrough(new TextDecoderStream()).getReader();
  const steps: AgentStep[] = [];
  let buffer = "";
  const interrupted = "执行进度连接中断，请重试。";
  if (!reader) throw new Error(interrupted);

  try {
    while (true) {
      const { value, done } = await reader.read();
      buffer += value ?? "";
      const lines = buffer.split("\n");
      buffer = lines.pop() ?? "";
      for (const line of lines) {
        if (!line.trim()) continue;
        const event = JSON.parse(line);
        if (event.type === "result") {
          onProgress({ steps: [...steps], elapsedMs: event.elapsed_ms });
          return event.result;
        }
        if (event.type !== "step") throw new Error(interrupted);
        if (event.status === "running") steps.push(event);
        else steps[steps.length - 1] = event;
        onProgress({ steps: [...steps] });
      }
      if (done) throw new Error(interrupted);
    }
  } finally {
    reader.releaseLock();
  }
}
