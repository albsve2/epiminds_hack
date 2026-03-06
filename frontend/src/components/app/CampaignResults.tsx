import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

type CampaignResponse = {
  synthesis: unknown;
  sections?: Record<string, unknown>;
  [key: string]: unknown;
};

const toDisplayText = (value: unknown) => {
  if (value === null || value === undefined) return "";
  if (typeof value === "string") return value;

  if (typeof value === "object") {
    try {
      return JSON.stringify(value, null, 2);
    } catch {
      return "[Unrenderable data]";
    }
  }

  return String(value);
};

const toMetaRecord = (value: unknown): Record<string, unknown> | null => {
  if (value && typeof value === "object" && !Array.isArray(value)) {
    return value as Record<string, unknown>;
  }

  if (typeof value === "string") {
    try {
      const parsed = JSON.parse(value) as unknown;
      if (parsed && typeof parsed === "object" && !Array.isArray(parsed)) {
        return parsed as Record<string, unknown>;
      }
    } catch {
      return null;
    }
  }

  return null;
};

const getMetaValue = (result: CampaignResponse | null, field: string) => {
  const metaSection = toMetaRecord(result?.sections?.meta);
  if (!metaSection) return "";

  return toDisplayText(metaSection[field]).trim();
};

const getSectionValue = (
  result: CampaignResponse | null,
  sectionName: string,
  field: string,
  fallbackFields: string[] = [],
) => {
  const section = toMetaRecord(result?.sections?.[sectionName]);
  if (!section) return "";

  const candidates = [field, ...fallbackFields];

  for (const candidate of candidates) {
    const value = toDisplayText(section[candidate]).trim();
    if (value) return value;
  }

  return "";
};

const CampaignResults = ({ idea, result }: { idea: string; result: CampaignResponse | null }) => {
  const metaFields = [
    { key: "insight", label: "Insight" },
    { key: "instagram_strategy", label: "Instagram Strategy" },
    { key: "format_recommendation", label: "Format Recommendation" },
    { key: "targeting_angle", label: "Targeting Angle" },
  ] as const;

  const shortVideoFields = [
    { key: "insight", label: "Short-Form Insight", fallback: [] },
    {
      key: "hook",
      label: "Hook",
      fallback: ["hook_recommendation"],
    },
    {
      key: "format",
      label: "Format",
      fallback: ["tiktok_strategy", "youtube_strategy"],
    },
    {
      key: "content_angle",
      label: "Content Angle",
      fallback: [],
    },
  ] as const;

  const oneMinuteScript = toDisplayText(result?.sections?.video_script).trim();

  return (
    <div className="space-y-8">
      <div className="text-center">
        <p className="text-sm text-muted-foreground mb-2">Campaign idea</p>
        <div className="inline-block bg-postit-yellow/50 px-6 py-3 rounded-lg border border-border">
          <p className="font-serif text-lg text-foreground">"{idea}"</p>
        </div>
      </div>

      <div>
        <h3 className="text-2xl font-serif font-semibold text-foreground text-center mb-6">
          Your Campaign Team's Output
        </h3>

        {!result ? (
          <Card className="border-border/60 shadow-sm">
            <CardContent className="py-8 text-center text-muted-foreground">
              No campaign output available yet.
            </CardContent>
          </Card>
        ) : (
          <div className="max-w-6xl mx-auto grid gap-6 lg:grid-cols-2 lg:items-start">
            <Card className="overflow-hidden border border-blue-200/80 bg-gradient-to-b from-blue-50 to-white shadow-lg shadow-blue-100/60">
              <div className="h-2 bg-gradient-to-r from-blue-700 via-blue-500 to-cyan-400" />
              <CardHeader className="pb-4 border-b border-blue-100">
                <div className="flex items-center gap-4">
                  <div className="h-12 w-12 rounded-full bg-blue-600 text-white grid place-items-center text-2xl font-bold font-serif">
                    f
                  </div>
                  <div>
                    <CardTitle className="text-xl text-blue-900 font-serif">Meta Campaign</CardTitle>
                    <p className="text-sm text-blue-700/80">Facebook/Instagram</p>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-4 p-6">
                {metaFields.map(({ key, label }) => {
                  const content = getMetaValue(result, key) || "No data returned for this field.";

                  return (
                    <section
                      key={key}
                      className="rounded-xl border border-blue-100 bg-white/90 p-4 shadow-sm"
                    >
                      <p className="text-xs font-semibold tracking-wide uppercase text-blue-600">{label}</p>
                      <p className="mt-2 text-sm leading-relaxed whitespace-pre-wrap text-slate-700">
                        {content}
                      </p>
                    </section>
                  );
                })}
              </CardContent>
            </Card>

            <Card className="overflow-hidden border border-zinc-800 bg-gradient-to-b from-zinc-950 via-zinc-900 to-zinc-950 text-zinc-100 shadow-xl shadow-black/30">
              <div className="h-2 bg-gradient-to-r from-red-500 via-pink-500 to-cyan-300" />
              <CardHeader className="pb-4 border-b border-zinc-800/80">
                <div className="flex flex-wrap items-center justify-between gap-4">
                  <div className="flex items-center gap-4">
                    <div className="h-12 w-12 rounded-2xl bg-gradient-to-br from-red-500 to-fuchsia-500 text-white grid place-items-center text-lg font-bold">
                      ▶
                    </div>
                    <div>
                      <CardTitle className="text-xl text-white font-serif">Short Video Campaign</CardTitle>
                      <p className="text-sm text-zinc-300">YouTube Shorts / TikTok / Instagram Reels</p>
                    </div>
                  </div>

                  <div className="flex items-center gap-2 text-[11px] uppercase tracking-wide font-semibold">
                    <span className="rounded-full border border-red-400/40 bg-red-500/15 px-3 py-1 text-red-200">
                      Hook Fast
                    </span>
                    <span className="rounded-full border border-cyan-300/40 bg-cyan-400/10 px-3 py-1 text-cyan-100">
                      Vertical First
                    </span>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="space-y-4 p-6">
                {shortVideoFields.map(({ key, label, fallback }) => {
                  const content =
                    getSectionValue(result, "youtube_tiktok", key, [...fallback]) ||
                    "No data returned for this field.";

                  return (
                    <section
                      key={key}
                      className="rounded-xl border border-zinc-700/70 bg-zinc-900/80 p-4 shadow-md shadow-black/20"
                    >
                      <p className="text-xs font-semibold tracking-wide uppercase text-zinc-300">{label}</p>
                      <p className="mt-2 text-sm leading-relaxed whitespace-pre-wrap text-zinc-100">
                        {content}
                      </p>
                    </section>
                  );
                })}
              </CardContent>
            </Card>

            <Card className="overflow-hidden border border-emerald-200/80 bg-gradient-to-b from-emerald-50 via-white to-white shadow-lg shadow-emerald-100/70 lg:col-span-2">
              <div className="h-2 bg-gradient-to-r from-emerald-600 via-lime-500 to-emerald-300" />
              <CardHeader className="pb-4 border-b border-emerald-100">
                <div className="flex items-center gap-4">
                  <div className="h-12 w-12 rounded-full bg-emerald-600 text-white grid place-items-center text-xl font-bold">
                    60
                  </div>
                  <div>
                    <CardTitle className="text-xl text-emerald-900 font-serif">1-Minute Video Script</CardTitle>
                    <p className="text-sm text-emerald-700/80">Generated ad-ready voiceover script</p>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="p-6">
                <section className="rounded-xl border border-emerald-100 bg-white p-5 shadow-sm">
                  <p className="text-sm leading-relaxed whitespace-pre-wrap text-slate-700">
                    {oneMinuteScript || "No script returned for this run."}
                  </p>
                </section>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </div>
  );
};

export default CampaignResults;
