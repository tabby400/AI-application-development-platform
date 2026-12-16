import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useNavigate, useLocation } from 'react-router-dom';
import { projectStructure } from '../components/ExportDisplay';
import { downloadSingleFile, downloadBundle, copyToClipboard } from '../components/ExportLogic';

export default function OutputScreen() {
  const navigate = useNavigate();
  const location = useLocation();

  const [copyStatus, setCopyStatus] = useState("IDLE");
  const [currentTime, setCurrentTime] = useState("");
  const [isCodeModalOpen, setIsCodeModalOpen] = useState(false);

  const [activeFile, setActiveFile] = useState(null);
  const [copiedFiles, setCopiedFiles] = useState({});

  const [deploymentUrl, setDeploymentUrl] = useState(null);

  const generatedUrl = "https://username.veyron.app";

  useEffect(() => {
    setCurrentTime(new Date().toLocaleTimeString());
  }, []);

  const buildId =
    location.state?.buildId || localStorage.getItem("build_id");

  // ===============================
  // WEBSOCKET (HARDCODE TEST FIX)
  // ===============================
  
  useEffect(() => {
    const buildId =
      location.state?.buildId || localStorage.getItem("build_id");

    if (!buildId) {
      console.log("NO BUILD ID");
      return;
    }

    console.log("🔌 Opening WS for build:", buildId);

    const ws = new WebSocket(`ws://localhost:8000/ws/${buildId}`);

    ws.onopen = () => {
      console.log("WS CONNECTED");
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      console.log("WS EVENT:", data);

      if (data.deployment_url && data.deployment_url.startsWith("http")) {
        console.log("SETTING IFRAME URL:", data.deployment_url);
        setDeploymentUrl(data.deployment_url);
      }
    };

    ws.onerror = (e) => {
      console.log("WS ERROR:", e);
    };

    ws.onclose = () => {
      console.log("WS CLOSED");
    };

    return () => ws.close();
  }, []);

  const handleShare = () => {
    navigator.clipboard.writeText(generatedUrl);
    setCopyStatus("COPIED");
    setTimeout(() => setCopyStatus("IDLE"), 2500);
  };

  const handleLocalCopy = (file) => {
    copyToClipboard(file.content);
    setCopiedFiles(prev => ({ ...prev, [file.id]: true }));
    setTimeout(() => setCopiedFiles(prev => ({ ...prev, [file.id]: false })), 2000);
  };

  return (
    <div className="flex h-screen w-full bg-[#000000] text-[#EAEAEA] p-8 gap-12 overflow-hidden font-mono">

      {/* LEFT COLUMN */}
      <div className="w-[60%] flex flex-col">
        <div className="flex-1 border border-[#8A2EFF] rounded-lg overflow-hidden bg-[#000000] shadow-[0_0_30px_rgba(138,46,255,0.15)] relative">
          {/* 🔥 ADD THIS DEBUG DIV */}
          <div className="absolute top-2 left-2 z-50 text-white text-xs bg-black/70 p-2">
            DEBUG: {deploymentUrl}
          </div>
          {/* iframe */}
          <iframe
            src={deploymentUrl || "about:blank"}
            className="w-full h-full border-none block"
            title="Generated App Preview"
          />

          {/* overlay (FIXED via parent relative) */}
          {!deploymentUrl && (
            <div className="absolute inset-0 flex items-center justify-center text-[#8A2EFF]/40 text-sm">
              Waiting for deployment...
            </div>
          )}
        </div>
      </div>

      {/* RIGHT COLUMN */}
      <div className="w-[40%] flex flex-col justify-between py-2">

        <div className="mb-8">
          <div className="flex items-center gap-4">
            <a
              href={generatedUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="text-[#8A2EFF] text-sm italic font-display hover:underline cursor-pointer"
            >
              username.veyron.app
            </a>

            <div className="relative group">
              <button
                onClick={() => navigator.clipboard.writeText(generatedUrl)}
                className="text-[#8A2EFF] hover:text-[#A855F7] transition-colors"
              >
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
                    d="M8 5H6a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2v-1M8 5a2 2 0 002 2h2a2 2 0 002-2M8 5a2 2 0 012-2h2a2 2 0 012 2m0 0h2a2 2 0 012 2v3m2 4H10m0 0l3-3m-3 3l3 3" />
              </svg>
              </button>

              <span className="absolute left-8 top-0 w-max px-2 py-1 bg-[#1a1a1a] text-[10px] uppercase tracking-widest text-white border border-[#8A2EFF] opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none">
                Copy URL
              </span>
            </div>
          </div>
        </div>

        <div className="space-y-8">
          <div className="flex items-center gap-6">
            <div className="relative w-24 h-24 flex items-center justify-center">
              <svg className="w-full h-full -rotate-90">
                <circle cx="48" cy="48" r="40" className="stroke-[#3B0A75]" strokeWidth="8" fill="transparent" />
                <motion.circle
                  initial={{ pathLength: 0 }}
                  animate={{ pathLength: 0.94 }}
                  transition={{ duration: 2 }}
                  cx="48"
                  cy="48"
                  r="40"
                  className="stroke-[#8A2EFF]"
                  strokeWidth="8"
                  fill="transparent"
                  strokeLinecap="round"
                />
              </svg>
              <span className="absolute font-display text-lg font-bold">94/100</span>
            </div>

            <p className="text-sm text-[#EAEAEA]/70 tracking-widest uppercase">
              OWASP checks passed
            </p>
          </div>

          <button className="w-full py-4 border border-[#8A2EFF] text-[#EAEAEA] hover:bg-[#8A2EFF]/10 transition-all font-bold uppercase text-xs tracking-[0.2em]">
            Download Source
          </button>

          <button
            onClick={() => setIsCodeModalOpen(true)}
            className="w-full py-4 border border-[#8A2EFF]/50 text-[#EAEAEA]/70 hover:bg-[#8A2EFF]/5 transition-all font-bold uppercase text-xs tracking-[0.2em]"
          >
            Explore & Export Code
          </button>
        </div>

        <div className="space-y-4">
          <div className="text-sm text-[#EAEAEA]/80 font-medium">
            Version v1 saved • {currentTime}
          </div>

          <button
            onClick={handleShare}
            className={`w-full py-4 font-black uppercase tracking-[0.2em] text-sm transition-all duration-500 border border-[#8A2EFF]
            ${copyStatus === "COPIED"
              ? "bg-[#8A2EFF]/20 text-[#8A2EFF] shadow-[0_0_15px_rgba(138,46,255,0.5)]"
              : "bg-[#8A2EFF] text-[#000000] hover:bg-[#A855F7]"}`}
          >
            {copyStatus === "COPIED" ? "Copied to Clipboard" : "Share your build"}
          </button>

          <button
            onClick={() => navigate('/prompt')}
            className="w-full py-2 border border-transparent text-[#8A2EFF] hover:underline uppercase text-[10px] tracking-[0.2em]"
          >
            Build something new
          </button>
        </div>
      </div>

      {/* MODAL */}
      {isCodeModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-[#000000]/90 backdrop-blur-sm p-4">
          <div className="w-full max-w-5xl max-h-[85vh] bg-[#0a0a0a] border border-[#8A2EFF]/50 shadow-[0_0_50px_rgba(138,46,255,0.15)] p-8 overflow-hidden flex flex-col">

            <div className="flex justify-between items-center mb-6 border-b border-[#8A2EFF]/20 pb-4">
              <h2 className="text-xl tracking-[0.3em] uppercase text-[#EAEAEA]">
                Project Codebase
              </h2>

              <button
                onClick={() => setIsCodeModalOpen(false)}
                className="text-[#8A2EFF] hover:text-white transition-colors uppercase text-xs tracking-widest"
              >
                Close [X]
              </button>
            </div>

            <div className="flex flex-1 gap-8 overflow-hidden">
              <div className="w-1/3 overflow-y-auto custom-scrollbar space-y-8 pr-4">
                {Object.entries(projectStructure).map(([key, category]) => (
                  <div key={key}>
                    <h3 className="text-[#8A2EFF] font-bold uppercase tracking-widest text-[10px] mb-3">
                      {category.title}
                    </h3>

                    {category.files.map(file => (
                      <div
                        key={file.id}
                        className="flex justify-between items-center text-[11px] font-mono py-1 group"
                      >
                        <span className="text-[#EAEAEA]/60">{file.name}</span>
                      </div>
                    ))}
                  </div>
                ))}
              </div>

              <div className="w-2/3 bg-[#000000] border border-[#8A2EFF]/20 p-4 rounded overflow-y-auto custom-scrollbar">
                <div className="text-[#EAEAEA]/80 text-[11px]">
                  Select a file to preview code
                </div>
              </div>
            </div>

          </div>
        </div>
      )}
    </div>
  );
}