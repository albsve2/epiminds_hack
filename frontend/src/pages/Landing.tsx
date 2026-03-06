import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { SendHorizontal } from "lucide-react";
import HeroSection from "@/components/landing/HeroSection";
import PostItCanvas from "@/components/landing/PostItCanvas";
import SignUpSection from "@/components/landing/SignUpSection";
import penguinLogo from "@/assets/pushup-penguin.gif";

const Landing = () => {
  const [idea, setIdea] = useState("");
  const navigate = useNavigate();

  const handleStart = () => {
    navigate('/app', { state: { idea, autoSubmit: true } });
  };

  return (
    <div className="min-h-screen bg-background">
      <nav className="flex items-center justify-between px-8 py-5 max-w-6xl mx-auto">
        <div
          className="flex items-center gap-3 cursor-pointer"
          onClick={() => navigate("/")}
        >
          <img src={penguinLogo} alt="Waddle Logo" className="w-10 h-10 object-contain rounded-full" />
          <span className="font-serif text-2xl font-semibold text-foreground">Waddle</span>
        </div>
      </nav>

      <HeroSection />

      <div className="max-w-3xl mx-auto px-6 mb-20">
        <div className="relative group">
          <Textarea
            value={idea}
            onChange={(e) => setIdea(e.target.value)}
            placeholder="e.g. Launch a spring campaign targeting competitive amateur runners with our new carbon plate shoe..."
            className="w-full text-lg p-6 pr-16 rounded-2xl border border-border focus-visible:ring-foreground/20 resize-none min-h-[140px] shadow-sm transition-all duration-300 bg-canvas"
          />
          <Button
            onClick={handleStart}
            size="icon"
            className="absolute bottom-6 right-6 rounded-xl bg-foreground text-background hover:bg-foreground/90 transition-all duration-300 w-12 h-12"
            disabled={!idea.trim()}
          >
            <SendHorizontal className="w-6 h-6" />
          </Button>
        </div>
      </div>

      <PostItCanvas />
      <SignUpSection />

      <footer className="text-center py-8 text-sm text-muted-foreground">
        Built for brand managers
      </footer>
    </div>
  );
};

export default Landing;