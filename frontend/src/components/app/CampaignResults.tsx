import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

const cardColors = [
  "bg-postit-coral",
  "bg-postit-sage",
  "bg-postit-blue",
  "bg-postit-yellow",
];

type CampaignResponse = {
  synthesis: unknown;
  sections?: Record<string, unknown>;
};

const sectionLabelMap: Record<string, string> = {
  youtube_tiktok: "YouTube & TikTok",
};

const formatSectionTitle = (key: string) => {
  if (sectionLabelMap[key]) return sectionLabelMap[key];

  return key
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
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

const InsightCard = ({
  title,
  content,
  colorClass,
}: {
  title: string;
  content: string;
  colorClass: string;
}) => (
  <Card className="border-border/60 shadow-sm hover:shadow-md transition-shadow duration-300 overflow-hidden">
    <div className={`${colorClass} h-2`} />
    <CardHeader className="pb-3">
      <CardTitle className="text-lg font-serif">{title}</CardTitle>
    </CardHeader>
    <CardContent className="space-y-4">
      <p className="text-sm text-foreground/90 leading-relaxed whitespace-pre-wrap">{content}</p>
    </CardContent>
  </Card>
);

const CampaignResults = ({ idea, result }: { idea: string; result: CampaignResponse | null }) => {
  const sectionEntries = Object.entries(result?.sections ?? {}).filter(([, value]) =>
    Boolean(toDisplayText(value).trim()),
  );

  const synthesisText = toDisplayText(result?.synthesis).trim();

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
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <InsightCard
              title="Synthesis"
              content={synthesisText || "No synthesis returned."}
              colorClass={cardColors[0]}
            />

            {sectionEntries.map(([key, value], index) => (
              <InsightCard
                key={key}
                title={formatSectionTitle(key)}
                content={toDisplayText(value)}
                colorClass={cardColors[(index + 1) % cardColors.length]}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default CampaignResults;
