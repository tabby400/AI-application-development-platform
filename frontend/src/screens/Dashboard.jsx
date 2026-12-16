import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useNavigate, useLocation } from "react-router-dom";

const normalize = (s) =>
  (s || "")
    .toLowerCase()
    .replace("_agent", "")
    .replace(/\s+/g, "")
    .trim();

const AGENTS = [
  { id: 1, name: "Architect Agent", color: "#8A2EFF", key: normalize("architect") },
  { id: 2, name: "UI Agent", color: "#FF6B35", key: normalize("ui") },
  { id: 3, name: "Backend Agent", color: "#A855F7", key: normalize("backend") },
  { id: 4, name: "Database Agent", color: "#F59E0B", key: normalize("database") },
  { id: 5, name: "Security Agent", color: "#34D399", key: normalize("security") },
  { id: 6, name: "Testing Agent", color: "#60A5FA", key: normalize("testing") },
];

export default function VeyronDashboard() {
  const navigate = useNavigate();
  const location = useLocation();

  const buildId = location.state?.buildId;

  const [agents, setAgents] = useState(
    AGENTS.map((a) => ({
      ...a,
      status: "WAITING",
      output: "",
      progress: 0,
    }))
  );

  const [progress, setProgress] = useState(0);
  const [timer, setTimer] = useState(0);
  const [isFinished, setIsFinished] = useState(false);
  const [transitionState, setTransitionState] = useState("IDLE");

  const [deploymentUrl, setDeploymentUrl] = useState(null);

  if (!buildId) {
    return (
      <div className="text-white p-6">
        Missing buildId — cannot connect to build stream.
      </div>
    );
  }

  useEffect(() => {
    const startTime = Date.now();

    const interval = setInterval(() => {
      const elapsed = (Date.now() - startTime) / 1000;
      setTimer(Math.floor(elapsed));
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const total = agents.reduce((sum, a) => sum + (a.progress || 0), 0);
    setProgress(total / agents.length);
  }, [agents]);

  useEffect(() => {
    const ws = new WebSocket(`ws://localhost:8000/ws/${buildId}`);

    ws.onopen = () => {
      console.log("✅ Connected:", buildId);
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      console.log("================================");
      console.log("WS EVENT:", data);
      console.log("================================");

      const {
        agent,
        message,
        progress: p,
        status,
        event_type,
        deployment_url,
      } = data || {};

      // 🔧 FIX: safe normalization
      const normalizedAgent = normalize(agent);
      const normalizedStatus = normalize(status);

      // 🔧 FIX: accept deployment URL from multiple shapes
      const url =
        deployment_url ||
        data?.artifact?.deployment_url ||
        data?.artifact?.url ||
        data?.deployment?.url ||
        data?.url;

      if (url) {
        setDeploymentUrl(url);
      }

      setAgents((prev) =>
        prev.map((a) => {
          if (a.key !== normalizedAgent) return a;

          let newStatus = a.status;

          if (normalizedStatus === "active") newStatus = "ACTIVE";
          if (normalizedStatus === "complete") newStatus = "DONE";
          if (normalizedStatus === "error") newStatus = "ERROR";

          return {
            ...a,
            status: newStatus,
            output: message || a.output,
            progress: p ?? a.progress,
          };
        })
      );

      // 🔧 FIX: robust completion detection
      const isDevops =
        normalizedAgent.includes("devops") ||
        normalizedAgent === "devops";

      if (
        event_type === "build_complete" ||
        (isDevops && normalizedStatus === "complete")
      ) {
        setIsFinished(true);
      }
    };

    ws.onerror = (e) => {
      console.error("WS error:", e);
    };

    ws.onclose = () => {
      console.log("❌ WS closed");
    };

    return () => ws.close();
  }, [buildId]);

  useEffect(() => {
    if (isFinished && transitionState === "IDLE") {
      setTransitionState("FLASHING");
      setTimeout(() => setTransitionState("FADING"), 1000);
    }
  }, [isFinished, transitionState]);

  return (
    <div className="h-screen w-full bg-[#050505] text-[#EAEAEA] p-6 flex flex-col overflow-hidden relative perspective-1000">

      <AnimatePresence>
        {transitionState === "FLASHING" && (
          <motion.div
            initial={{ opacity: 0, scale: 0.5 }}
            animate={{ opacity: 1, scale: 3 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 z-[100] pointer-events-none"
            style={{
              background:
                "radial-gradient(circle, rgba(138,46,255,0.9) 0%, rgba(0,0,0,0) 60%)",
              filter: "blur(60px)",
            }}
          />
        )}

        {transitionState === "FADING" && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            onAnimationComplete={() =>
              navigate("/output", {
                state: {
                  buildId,
                  deploymentUrl,
                },
              })
            }
            className="absolute inset-0 z-[100] bg-black"
          />
        )}
      </AnimatePresence>

      <header className="mb-6 border-b border-white/10 pb-4">
        <div className="flex justify-between items-end mb-2">
          <h1 className="text-3xl font-black italic">BUILD SEQUENCE</h1>

          <div className="text-4xl font-mono">
            0:{String(timer).padStart(2, "0")}
          </div>
        </div>

        <div className="h-2 bg-white/5 rounded-full overflow-hidden">
          <motion.div
            className="h-full bg-gradient-to-r from-[#8A2EFF] via-[#FF6B35] to-[#34D399]"
            animate={{ width: `${progress}%` }}
          />
        </div>
      </header>

      <div className="flex-1 flex flex-col justify-evenly">
        {agents.map((agent) => (
          <motion.div
            key={agent.id}
            className="relative grid grid-cols-[40px_1fr_160px_2fr] items-center px-6 h-16 rounded-full border border-white/5 bg-white/[0.03]"
          >
            <div
              className="absolute inset-0 rounded-full opacity-[0.35] blur-2xl"
              style={{
                background: `linear-gradient(90deg, ${agent.color}, transparent)`,
              }}
            />

            <div
              className="w-4 h-4 rounded-full z-10"
              style={{
                background: agent.status === "WAITING" ? "#444" : agent.color,
              }}
            />

            <span className="font-mono z-10">{agent.name}</span>

            <span className="font-mono text-xs z-10">{agent.status}</span>

            <span className="font-mono text-sm truncate z-10">
              {agent.output}
            </span>
          </motion.div>
        ))}
      </div>
    </div>
  );
}