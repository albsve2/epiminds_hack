import pushupPenguin from "@/assets/pushup-penguin.gif";

type AgentStatus = "idle" | "pending" | "running" | "completed" | "error";

type RunStatusResponse = {
  is_running: boolean;
  started_at: number | null;
  finished_at: number | null;
  agent_statuses: Record<
    string,
    {
      status: AgentStatus;
      started_at: number | null;
      completed_at: number | null;
      error: string;
      section_text: string;
    }
  >;
};

const AGENT_ORDER = [
  "cultural",
  "behavioral",
  "neuroscience",
  "sociologist",
  "linguist",
  "contrarian",
  "fear",
  "meta",
  "youtube_tiktok",
  "video_script",
  "contradiction",
  "synthesizer",
] as const;

const AGENT_LABELS: Record<string, string> = {
  cultural: "Cultural",
  behavioral: "Behavioral",
  neuroscience: "Neuroscience",
  sociologist: "Sociologist",
  linguist: "Linguist",
  contrarian: "Contrarian",
  fear: "Fear",
  meta: "Meta",
  youtube_tiktok: "YouTube/TikTok",
  video_script: "1-Min Video Script",
  contradiction: "Contradiction",
  synthesizer: "Synthesizer",
};

const STATUS_LABELS: Record<AgentStatus, string> = {
  idle: "Idle",
  pending: "Queued",
  running: "Running",
  completed: "Done",
  error: "Error",
};

const STATUS_STYLES: Record<AgentStatus, string> = {
  idle: "bg-slate-100 text-slate-600 border-slate-200",
  pending: "bg-amber-50 text-amber-700 border-amber-200",
  running: "bg-blue-50 text-blue-700 border-blue-200",
  completed: "bg-emerald-50 text-emerald-700 border-emerald-200",
  error: "bg-red-50 text-red-700 border-red-200",
};

const DOT_STYLES: Record<AgentStatus, string> = {
  idle: "bg-slate-300",
  pending: "bg-amber-400",
  running: "bg-blue-500",
  completed: "bg-emerald-500",
  error: "bg-red-500",
};

const formatSectionText = (raw: string | undefined) => {
  if (!raw) return "";
  return raw.trim();
};

const TeddyBearLoader = ({
  runStatus,
  trackingUnavailable,
}: {
  runStatus: RunStatusResponse | null;
  trackingUnavailable: boolean;
}) => {
  const statusByAgent = runStatus?.agent_statuses ?? {};
  const agents = AGENT_ORDER.map((agent) => {
    const current = statusByAgent[agent];
    const status: AgentStatus = current?.status ?? "idle";
    return {
      key: agent,
      label: AGENT_LABELS[agent],
      status,
      sectionText: formatSectionText(current?.section_text),
    };
  });

  const completedCount = agents.filter((agent) => agent.status === "completed").length;
  const runningCount = agents.filter((agent) => agent.status === "running").length;

  return (
    <div className="flex flex-col items-center justify-center py-20 gap-8">
      <h2 className="text-2xl md:text-3xl font-serif font-semibold text-foreground text-center">
        Your team of marketers are warming up
      </h2>

      <img
        src={pushupPenguin}
        alt="Penguin doing push-ups"
        className="w-48 h-auto rounded-xl"
      />

      <div className="w-full max-w-2xl rounded-2xl border border-sky-100 bg-gradient-to-br from-cyan-50 via-white to-blue-50 p-5 shadow-md shadow-sky-100/70">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="font-serif text-lg text-slate-900">Agents online right now</p>
          <p className="text-xs text-slate-500">
            {trackingUnavailable
              ? "Live tracking unavailable"
              : `${completedCount}/${agents.length} completed • ${runningCount} running`}
          </p>
        </div>

        {trackingUnavailable && (
          <p className="mt-3 rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-800">
            `/run-status` is returning 404 from your API server, so live agent activity cannot be displayed.
          </p>
        )}

        <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-2.5">
          {agents.map((agent) => (
            <div
              key={agent.key}
              className={`rounded-xl border px-3 py-2 text-sm ${STATUS_STYLES[agent.status]}`}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <span
                    className={`h-2.5 w-2.5 rounded-full ${DOT_STYLES[agent.status]} ${
                      agent.status === "running" ? "animate-pulse" : ""
                    }`}
                  />
                  <span className="font-medium">{agent.label}</span>
                </div>
                <span className="text-xs font-semibold tracking-wide uppercase">
                  {STATUS_LABELS[agent.status]}
                </span>
              </div>

              {agent.sectionText && (
                <pre className="mt-2 max-h-28 overflow-auto rounded-md border border-black/5 bg-white/70 p-2 text-[11px] leading-relaxed whitespace-pre-wrap break-words">
                  {agent.sectionText}
                </pre>
              )}
            </div>
          ))}
        </div>
      </div>

      <p className="text-muted-foreground text-center text-lg italic">
        Do some push-ups while the agents do their job 💪
      </p>

      {/* Progress dots */}
      <div className="flex gap-2">
        {[0, 1, 2].map((i) => (
          <div
            key={i}
            className="w-2.5 h-2.5 rounded-full bg-foreground/30"
            style={{
              animation: "pulse-nudge 1.4s ease-in-out infinite",
              animationDelay: `${i * 0.3}s`,
            }}
          />
        ))}
      </div>
    </div>
  );
};

export default TeddyBearLoader;
