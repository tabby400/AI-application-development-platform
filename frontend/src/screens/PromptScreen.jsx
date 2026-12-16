import { useState } from "react";
import { useNavigate } from "react-router-dom";
import CubeBackground from "../components/CubeBackground";

export default function PromptScreen() {
  const navigate = useNavigate();
  const [prompt, setPrompt] = useState("");
  const [stage, setStage] = useState("idle");
  const [answers, setAnswers] = useState({});

  const questions = [
    "Who is this app for?",
    "Will users mainly use this on phones or laptops?",
    "What design style do you prefer?",
    "What should users feel after using the app?",
    "Any must-have features?"
  ];

  const handleSubmit = () => {
    if (!prompt.trim()) return;
    setStage("questions");
  };

  // ✅ ONLY FIXED PART (backend wiring added)
  const handleConfirm = async () => {
    const allAnswered = questions.every(
      (_, index) => answers[index] && answers[index].trim() !== ""
    );

    if (!allAnswered) {
      alert("Please fill in all the questions so I can build the best version of your app for you!");
      return;
    }

    try {
      const res = await fetch("http://localhost:8000/build", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          prompt,
          answers
        })
      });

      const data = await res.json();

      if (!data?.success) {
        throw new Error("Build failed");
      }

      console.log("BUILD RESPONSE:", data);

      navigate("/dashboard", {
        state: {
          buildId: data.build_id,
          prompt,
          answers,
        },
      });

    } catch (err) {
      console.error(err);
      alert("Failed to start build. Check backend.");
    }
  };

  const resetFlow = () => {
    setStage("idle");
    setAnswers({});
  };

  return (
    <div className="relative w-full h-screen bg-black overflow-hidden">

      {/* animated cube background */}
      <div className="absolute inset-0 z-0">
        <CubeBackground />
      </div>

      {/* cinematic grid overlay */}
      <div className="absolute inset-0 z-10 opacity-[0.04] bg-[radial-gradient(#8A2EFF_1px,transparent_1px)] [background-size:40px_40px]" />

      {/* subtle vignette */}
      <div className="absolute inset-0 z-10 bg-[radial-gradient(circle_at_center,transparent_45%,rgba(0,0,0,0.7)_100%)]" />

      {/* wordmark */}
      <div className="absolute top-6 left-6 font-display text-sm tracking-[0.35em] text-[#EAEAEA]/60 z-20">
        VEYRON
      </div>

      {/* scrollable layer */}
      <div className="relative z-20 h-screen overflow-y-auto scroll-smooth">

        <div className="min-h-screen flex flex-col justify-center px-6 py-28">

          <div className="w-full max-w-4xl mx-auto flex flex-col gap-6">

            {/* prompt box */}
            <textarea
              value={prompt}
              onChange={(e) => {
                setPrompt(e.target.value);
                e.target.style.height = "auto";
                e.target.style.height = `${e.target.scrollHeight}px`;
              }}
              placeholder="Describe the app you want to build..."
              className="
                w-full
                min-h-[240px]
                bg-[#0A0A0A]/70
                border
                border-[#3B0A75]
                rounded-2xl
                p-6
                text-[#EAEAEA]
                text-lg
                font-body
                outline-none
                resize-none
                backdrop-blur-xl
                transition-all duration-500 ease-out
                hover:border-[#A855F7]
                hover:shadow-[0_0_40px_rgba(168,85,247,0.10)]
                focus:border-[#8A2EFF]
                focus:bg-[#0D0D12]
                focus:shadow-[0_0_35px_rgba(138,46,255,0.25),0_0_140px_rgba(168,85,247,0.35)]
              "
            />

            {/* build button */}
            <button
              onClick={handleSubmit}
              className="
                w-fit
                px-8
                py-4
                rounded-xl
                bg-[#8A2EFF]
                text-[#EAEAEA]
                font-body
                font-medium
                shadow-[0_0_30px_rgba(138,46,255,0.25),0_0_80px_rgba(168,85,247,0.18)]
                hover:scale-[1.03]
                hover:translate-y-[-2px]
                hover:shadow-[0_0_45px_rgba(138,46,255,0.35),0_0_120px_rgba(168,85,247,0.25)]
                transition-all duration-500 ease-out
              "
            >
              Build with Veyron
            </button>

            {/* smart questions */}
            <div
              className={`
                flex flex-col gap-4 mt-6
                transition-all
                duration-700
                ease-[cubic-bezier(0.16,1,0.3,1)]
                ${
                  stage === "questions"
                    ? "opacity-100 translate-y-0"
                    : "opacity-0 translate-y-10 pointer-events-none h-0 overflow-hidden"
                }
              `}
            >
              {questions.map((q, i) => (
                <div
                  key={i}
                  className="
                    bg-[#0A0A0A]/40
                    border border-[#3B0A75]
                    rounded-xl
                    p-4
                    backdrop-blur-md
                    transition-all
                    duration-500
                    hover:border-[#A855F7]
                  "
                  style={{ transitionDelay: `${i * 80}ms` }}
                >
                  <p className="text-[#EAEAEA]/70 text-sm mb-2">{q}</p>
                  <input
                    className="
                      w-full
                      bg-transparent
                      border-b border-[#8A2EFF]
                      outline-none
                      text-[#EAEAEA]
                      py-2
                      transition-all
                      duration-300
                      focus:border-[#A855F7]
                    "
                    placeholder="Type your answer..."
                    value={answers[i] || ""}
                    onChange={(e) =>
                      setAnswers((prev) => ({
                        ...prev,
                        [i]: e.target.value,
                      }))
                    }
                  />
                </div>
              ))}

              {/* actions */}
              <div className="flex gap-3 mt-2 pb-10">
                <button
                  onClick={handleConfirm}
                  className="
                    px-6
                    py-3
                    rounded-lg
                    bg-[#8A2EFF]
                    text-[#EAEAEA]
                    shadow-[0_0_30px_rgba(138,46,255,0.25),0_0_80px_rgba(168,85,247,0.18)]
                    hover:scale-[1.03]
                    hover:shadow-[0_0_45px_rgba(138,46,255,0.35),0_0_120px_rgba(168,85,247,0.25)]
                    transition-all
                    duration-500
                  "
                >
                  Confirm & Build
                </button>

                <button
                  onClick={resetFlow}
                  className="
                    px-6
                    py-3
                    rounded-lg
                    border border-[#3B0A75]
                    text-[#EAEAEA]/70
                    hover:border-[#8A2EFF]
                    hover:text-[#EAEAEA]
                    transition-all
                    duration-300
                  "
                >
                  Cancel
                </button>
              </div>
            </div>

          </div>
        </div>
      </div>
    </div>
  );
}