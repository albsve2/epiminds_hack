import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import TeddyBearLoader from "@/components/app/TeddyBearLoader";
import CampaignResults from "@/components/app/CampaignResults";
import { useNavigate, useLocation } from "react-router-dom"; type AppState = "onboarding" | "loading" | "results";

type CampaignRunResponse = {
  product_description: string;
  synthesis: unknown;
  sections?: Record<string, unknown>;
};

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

type RunStatusState = {
  runStatus: RunStatusResponse | null;
  trackingUnavailable: boolean;
};

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

const AppPage = () => {
  const location = useLocation();
  const [state, setState] = useState<AppState>("onboarding");
  const [idea, setIdea] = useState(location.state?.idea || "");
  const [submittedIdea, setSubmittedIdea] = useState("");
  const [errorMessage, setErrorMessage] = useState("");
  const [campaignResult, setCampaignResult] = useState<CampaignRunResponse | null>(null);
  const [runStatusState, setRunStatusState] = useState<RunStatusState>({
    runStatus: null,
    trackingUnavailable: false,
  });
  const navigate = useNavigate();

  useEffect(() => {
    if (state !== "loading") return;

    let isMounted = true;

    const pollRunStatus = async () => {
      try {
        const response = await fetch(`${API_BASE_URL}/run-status?t=${Date.now()}`, {
          cache: "no-store",
        });
        if (response.status === 404) {
          if (isMounted) {
            setRunStatusState({ runStatus: null, trackingUnavailable: true });
          }
          return;
        }

        if (!response.ok) return;

        const status: RunStatusResponse = await response.json();
        if (isMounted) {
          setRunStatusState({ runStatus: status, trackingUnavailable: false });
        }
      } catch {
        // Ignore transient polling failures while the run request is active.
      }
    };

    pollRunStatus();
    const intervalId = window.setInterval(pollRunStatus, 1000);

    return () => {
      isMounted = false;
      window.clearInterval(intervalId);
    };
  }, [state]);

  useEffect(() => {
    if (location.state && location.state.autoSubmit && location.state.idea) {
      // Clear the state so it doesn't run again on page reload
      window.history.replaceState({}, document.title);
      handleSubmit(location.state.idea);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSubmit = async (overrideIdea?: string) => {
    const textToSubmit = typeof overrideIdea === 'string' ? overrideIdea : idea;
    const trimmedIdea = textToSubmit.trim();
    if (!trimmedIdea) return;

    setErrorMessage("");
    setSubmittedIdea(trimmedIdea);
    setRunStatusState({ runStatus: null, trackingUnavailable: false });
    setState("loading");

    try {
      const response = await fetch(`${API_BASE_URL}/run`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          product_description: trimmedIdea,
          include_sections: true,
        }),
      });

      if (!response.ok) {
        throw new Error(`Request failed with status ${response.status}`);
      }

      const data: CampaignRunResponse = await response.json();
      setCampaignResult(data);
      setState("results");
    } catch (error) {
      console.error("Failed to run campaign:", error);
      setErrorMessage("Couldn't run your campaign right now. Please try again.");
      setState("onboarding");
    }
  };

  const handleReset = () => {
    setIdea("");
    setSubmittedIdea("");
    setErrorMessage("");
    setCampaignResult(null);
    setRunStatusState({ runStatus: null, trackingUnavailable: false });
    setState("onboarding");
  };

  return (
    <div className="min-h-screen bg-background">
      {/* Nav */}
      <nav className="flex items-center justify-between px-8 py-5 max-w-6xl mx-auto">
        <span
          className="font-serif text-xl font-semibold text-foreground cursor-pointer"
          onClick={() => navigate("/")}
        >
          Stride
        </span>
        <Button variant="ghost" size="sm" onClick={() => navigate("/")}>
          Sign out
        </Button>
      </nav>

      <div className="max-w-5xl mx-auto px-6 pb-20">
        {/* Hero */}
        <div className="text-center pt-8 pb-10">
          <h1 className="text-4xl md:text-5xl font-serif font-semibold text-foreground">
            Build your next campaign
          </h1>
          {state === "results" && (
            <Button
              variant="outline"
              className="mt-4 rounded-full"
              onClick={handleReset}
            >
              + New campaign
            </Button>
          )}
        </div>

        {/* Canvas */}
        <div className="bg-canvas rounded-2xl border border-border p-8 md:p-12 min-h-[400px]">
          {state === "onboarding" && (
            <div className="flex flex-col items-center justify-center min-h-[320px] gap-6">
              {/* Nudge */}
              <p
                className="text-muted-foreground text-sm"
                style={{ animation: "pulse-nudge 2s ease-in-out infinite" }}
              >
                ✨ Place a post-it to get started
              </p>

              {/* Post-it input */}
              <div
                className="bg-postit-yellow w-full max-w-md rounded-lg shadow-md p-6 space-y-4"
                style={{ animation: "fly-in-bottom 0.6s ease-out both" }}
              >
                <p className="font-serif font-semibold text-foreground text-lg">
                  Describe the idea you want to test
                </p>
                <Textarea
                  value={idea}
                  onChange={(e) => setIdea(e.target.value)}
                  placeholder="e.g. Launch a spring campaign targeting competitive amateur runners with our new carbon plate shoe..."
                  className="bg-postit-yellow/50 border-foreground/10 placeholder:text-foreground/40 text-foreground resize-none min-h-[100px] focus-visible:ring-foreground/20"
                />
                <Button
                  onClick={handleSubmit}
                  disabled={!idea.trim()}
                  className="w-full bg-foreground text-background hover:bg-foreground/90 rounded-full"
                >
                  Stick it on the canvas 📌
                </Button>
                {errorMessage && (
                  <p className="text-sm text-red-700">{errorMessage}</p>
                )}
              </div>
            </div>
          )}

          {state === "loading" && (
            <TeddyBearLoader
              runStatus={runStatusState.runStatus}
              trackingUnavailable={runStatusState.trackingUnavailable}
            />
          )}

          {state === "results" && <CampaignResults idea={submittedIdea} result={campaignResult} />}
        </div>
      </div>
    </div>
  );
};

export default AppPage;
