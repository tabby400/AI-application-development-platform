import { useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import Gear3D from "../components/Gear3D";

const ideas = [
  "Create a 3D portfolio app",
  "Build a fintech dashboard",
  "Generate a social app for creators",
  "Launch an AI SaaS product",
  "Build an immersive 3D web experience"
];

export default function LandingPage() {
  const navigate = useNavigate();

  const [angleOffset, setAngleOffset] = useState(0);
  const [openSection, setOpenSection] = useState(null);

  useEffect(() => {
    let frame;
    const animate = () => {
      setAngleOffset((prev) => prev + 0.01);
      frame = requestAnimationFrame(animate);
    };

    animate();
    return () => cancelAnimationFrame(frame);
  }, []);

  const isTop = ["about", "services", "howitworks"].includes(openSection);
  const isBottom = ["reviews", "contact"].includes(openSection);

  return (
    <div className="relative w-full h-screen overflow-hidden bg-black text-[#EAEAEA]">
      {/* BACKGROUND GLOWS */}
      <div className="absolute top-[-200px] left-[-100px] w-[500px] h-[500px] bg-[#8A2EFF] opacity-20 blur-[140px] rounded-full" />
      <div className="absolute bottom-[-250px] right-[-100px] w-[500px] h-[500px] bg-[#A855F7] opacity-20 blur-[160px] rounded-full" />

      {/* ================= TOP NAV ================= */}
      <div className="absolute top-8 left-8 right-8 flex justify-between items-center z-30">
        <h1 className="text-xl tracking-[0.4em] font-bold">
          <span className="text-white">VEY</span>
          <span className="text-[#8A2EFF] drop-shadow-[0_0_15px_#8A2EFF]">RON</span>
        </h1>

        <div className="flex gap-8 text-xs uppercase tracking-[0.25em] text-[#B8B8B8]">
          <button onClick={() => setOpenSection(openSection === "about" ? null : "about")}>About</button>
          <button onClick={() => setOpenSection(openSection === "services" ? null : "services")}>Services</button>
          <button onClick={() => setOpenSection(openSection === "howitworks" ? null : "howitworks")}>How it works</button>
        </div>
        <div />
      </div>

      {/* ================= HERO ================= */}
      <div className="w-full h-full flex items-center justify-between px-20">
        {/* LEFT */}
        <div className="max-w-2xl z-20">
          <p className="text-[#8A2EFF] uppercase tracking-[0.35em] text-[11px] mb-6">
            AI Full Stack Generator
          </p>

          <h1 className="text-5xl md:text-6xl font-semibold leading-[1.05] tracking-tight text-white">
            Are you ready to see your{" "}
            <span className="text-[#8A2EFF] drop-shadow-[0_0_18px_#8A2EFF]">
              ideas
            </span>{" "}
            brought to life with{" "}
            <span className="text-[#A855F7] drop-shadow-[0_0_30px_#8A2EFF]">
              Veyron
            </span>
            ?
          </h1>

          <p className="mt-6 text-base text-[#A1A1A1] max-w-xl leading-relaxed">
            Describe your idea and watch it become a real, deployable product with frontend, backend,
            authentication, and a cinematic 3D interface.
          </p>

          <div className="mt-10 flex items-center gap-4">
            <button
              onClick={() => navigate("/prompt")}
              className="px-6 py-3 rounded-full bg-[#8A2EFF] text-white text-sm font-medium hover:scale-[1.02] transition"
            >
              Start Building
            </button>
            <button className="px-6 py-3 rounded-full border border-white/10 text-white/80 text-sm hover:border-white/30 transition">
              Watch Demo
            </button>
          </div>
        </div>

        {/* RIGHT GEAR */}
        <div className="relative w-[520px] h-[520px] flex items-center justify-center z-20">
          <div className="absolute w-[220px] h-[220px] bg-[#8A2EFF] opacity-15 blur-[60px] rounded-full" />
          <div className="w-[360px] h-[360px] z-10">
            <Gear3D />
          </div>

          {ideas.map((text, i) => {
            const baseAngle = (i / ideas.length) * 2 * Math.PI;
            const angle = baseAngle + angleOffset;
            const radius = 200;

            return (
              <div
                key={i}
                className="absolute text-[11px] px-3 py-1 rounded-full border border-[#8A2EFF]/30 bg-black/40 backdrop-blur-md text-[#EAEAEA] shadow-[0_0_15px_rgba(138,46,255,0.3)] hover:shadow-[0_0_25px_rgba(138,46,255,0.6)] transition-shadow duration-300"
                style={{
                  transform: `translate(${Math.cos(angle) * radius}px, ${Math.sin(angle) * radius}px)`
                }}
              >
                {text}
              </div>
            );
          })}
        </div>
      </div>

      {/* ================= POPUPS ================= */}
      {isTop && (
        <div className="fixed top-24 left-1/2 -translate-x-1/2 z-50 w-[460px] max-w-[90vw] p-5 border border-[#3B0A75] bg-black/80 backdrop-blur-md rounded-xl text-center">
          {openSection === "about" && <p className="text-sm text-[#B8B8B8]">Veyron turns ideas into production-ready applications instantly.</p>}
          {openSection === "services" && <p className="text-sm text-[#B8B8B8]">Full-stack generation: UI, backend, auth, database, deployment.</p>}
          {openSection === "howitworks" && <p className="text-sm text-[#B8B8B8] leading-6">1. Describe idea<br />2. AI designs system<br />3. App generated instantly<br />4. Live deployment ready</p>}
          <button onClick={() => setOpenSection(null)} className="mt-4 text-xs text-[#8A2EFF]">Close</button>
        </div>
      )}

      {isBottom && (
        <div className="fixed bottom-24 left-1/2 -translate-x-1/2 z-50 w-[360px] max-w-[90vw] p-5 border border-[#3B0A75] bg-black/80 backdrop-blur-md rounded-xl text-center">
          {openSection === "reviews" && <p className="text-sm text-[#B8B8B8]">“Feels like cheating for developers.” — Indie Hacker</p>}
          {openSection === "contact" && <p className="text-sm text-[#EAEAEA]">hello@veyron.ai</p>}
          <button onClick={() => setOpenSection(null)} className="mt-4 text-xs text-[#8A2EFF]">Close</button>
        </div>
      )}

      {/* ================= BOTTOM BAR ================= */}
      <div className="absolute bottom-8 left-8 right-8 flex justify-between items-center z-30">
        <button onClick={() => setOpenSection(openSection === "reviews" ? null : "reviews")} className="text-xs uppercase tracking-[0.25em] text-[#B8B8B8] hover:text-[#8A2EFF]">Reviews</button>
        <p className="text-[#444] text-xs tracking-[0.3em]">Bringing ideas to life</p>
        <button onClick={() => setOpenSection(openSection === "contact" ? null : "contact")} className="px-4 py-2 border border-[#3B0A75] bg-white/5 rounded-md text-xs hover:border-[#8A2EFF]">Send a message</button>
      </div>
    </div>
  );
}