import React, { useRef, useMemo, useState, useEffect } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { Html } from "@react-three/drei";
import * as THREE from "three";

// MANDATORY 5-COLOR PALETTE ONLY
const PALETTE = {
  bg: "#000000",
  primaryUV: "#8A2EFF",
  glowAccent: "#A855F7",
  panels: "#3B0A75",
  textSilver: "#EAEAEA"
};

const labelStyle = {
  color: PALETTE.textSilver,
  background: "rgba(5, 5, 5, 0.95)",
  padding: "3px 8px",
  borderRadius: "3px",
  border: `1px solid ${PALETTE.glowAccent}`,
  fontFamily: "monospace",
  fontSize: "9px",
  fontWeight: "900",
  textTransform: "uppercase",
  whiteSpace: "nowrap",
  pointerEvents: "none",
  boxShadow: `0 0 10px ${PALETTE.primaryUV}, inset 0 0 4px ${PALETTE.glowAccent}`,
  letterSpacing: "1.5px",
  textShadow: `0 0 3px ${PALETTE.textSilver}`
};

// ================= 1. BRIGHT SILVER LAPTOP WITH DYNAMIC TYPING SCREEN =================
function RealisticLaptopAndHands({ activePhase }) {
  const groupRef = useRef();
  const localClock = useRef(0);
  const lastPhase = useRef(activePhase);

  const { canvas, ctx, texture } = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 1024;
    c.height = 512;
    const context = c.getContext("2d");
    const tex = new THREE.CanvasTexture(c);
    return { canvas: c, ctx: context, texture: tex };
  }, []);

  const keymapTexture = useMemo(() => {
    const canvas = document.createElement("canvas");
    canvas.width = 1024;
    canvas.height = 512;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#141416";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    const rows = 5;
    const cols = 14;
    const kw = 58;
    const kh = 58;
    const keyChars = [
      ["Q","W","E","R","T","Y","U","I","O","P","[","]","\\","="],
      ["A","S","D","F","G","H","J","K","L",";","'","rtn","fn"," "],
      ["Z","X","C","V","B","N","M",",",".","/","shf","^","v","<"],
      ["ctrl","alt","cmd"," "," "," "," ","cmd","alt","fn","sys","opt","esc","`"],
      ["F1","F2","F3","F4","F5","F6","F7","F8","F9","F10","F11","F12","del","pow"]
    ];
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const x = 52 + c * 66;
        const y = 42 + r * 82;
        ctx.fillStyle = "#050507";
        ctx.strokeStyle = PALETTE.primaryUV;
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.roundRect(x, y, kw, kh, 8);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = PALETTE.textSilver;
        ctx.font = "bold 24px monospace";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        const char = keyChars[r]?.[c] || "";
        ctx.fillText(char, x + kw / 2, y + kh / 2);
      }
    }
    return new THREE.CanvasTexture(canvas);
  }, []);

  useFrame((state, delta) => {
    // 1. Reset local clock when entering Phase 1
    if (activePhase === 1 && lastPhase.current !== 1) {
      localClock.current = 0;
    }
    if (activePhase === 1) {
      localClock.current += delta;
    }
    lastPhase.current = activePhase;

    // Movement logic
    if (activePhase === 1) {
      groupRef.current.position.x = Math.sin(state.clock.getElapsedTime() * 0.8) * 0.05;
      groupRef.current.position.y = THREE.MathUtils.lerp(groupRef.current.position.y, -0.2, 0.1);
      groupRef.current.scale.setScalar(THREE.MathUtils.lerp(groupRef.current.scale.x, 0.6, 0.1));
    } else {
      groupRef.current.position.y = THREE.MathUtils.lerp(groupRef.current.position.y, -5, 0.08);
      groupRef.current.scale.setScalar(THREE.MathUtils.lerp(groupRef.current.scale.x, 0, 0.08));
    }

    // Typing animation logic
    const typingSpeed = 7;
    const fullText = "CREATE 3D CHATAPP";
    const charIndex = Math.min(Math.floor(localClock.current * typingSpeed), fullText.length);
    
    // Draw gradient background
    const gradient = ctx.createLinearGradient(0, 0, 1024, 512);
    gradient.addColorStop(0, PALETTE.primaryUV);
    gradient.addColorStop(0.5, PALETTE.glowAccent);
    gradient.addColorStop(1, "#C084FC"); 
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // Draw typing text
    ctx.fillStyle = "#000000";
    ctx.font = "900 68px monospace";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(fullText.substring(0, charIndex), 512, 256);
    texture.needsUpdate = true;
  });

  return (
    <group ref={groupRef} position={[0, -0.2, 0]} rotation={[0.38, -0.3, 0]}>
      <mesh position={[0, 0.7, -0.6]}><boxGeometry args={[2.98, 1.88, 0.06]} /><meshStandardMaterial color="#FFFFFF" metalness={1.0} roughness={0.05} /></mesh>
      <mesh position={[0, 0.7, -0.55]}><boxGeometry args={[2.94, 1.84, 0.02]} /><meshStandardMaterial color="#F3F4F6" metalness={0.98} roughness={0.02} /></mesh>
      <mesh position={[0, 0.7, -0.53]}><planeGeometry args={[2.56, 1.46]} /><meshBasicMaterial map={texture} /></mesh>
      <mesh position={[0, -0.15, 0.45]} rotation={[-Math.PI / 2.1, 0, 0]}><boxGeometry args={[2.86, 1.66, 0.06]} /><meshStandardMaterial color="#141416" metalness={0.4} roughness={0.5} /></mesh>
      <mesh position={[0, -0.11, 0.45]} rotation={[-Math.PI / 2.1, 0, 0]} scale={[0.94, 0.92, 1]}><planeGeometry args={[2.8, 1.6]} /><meshStandardMaterial map={keymapTexture} roughness={0.2} metalness={0.3} /></mesh>
    </group>
  );
}

// ... (RealisticSpaceship and FullStackAppAssembly remain as you had them)

function RealisticSpaceship({ activePhase }) {
  const groupRef = useRef();
  const flameParticles = useRef();
  const [particlePositions, particleCount] = useMemo(() => {
    const count = 75;
    const arr = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      arr[i * 3] = (Math.random() - 0.5) * 0.08;
      arr[i * 3 + 1] = -Math.random() * 0.5;
      arr[i * 3 + 2] = (Math.random() - 0.5) * 0.08;
    }
    return [arr, count];
  }, []);
  useFrame((state) => {
    if (activePhase === 2) {
      groupRef.current.position.y = THREE.MathUtils.lerp(groupRef.current.position.y, 0.25, 0.04);
      groupRef.current.scale.setScalar(THREE.MathUtils.lerp(groupRef.current.scale.x, 0.55, 0.1));
      const posAttr = flameParticles.current.geometry.attributes.position;
      for (let i = 0; i < particleCount; i++) {
        let y = posAttr.getY(i); y -= 0.05; 
        if (y < -0.6) { y = 0; posAttr.setX(i, (Math.random() - 0.5) * 0.06); posAttr.setZ(i, (Math.random() - 0.5) * 0.06); }
        posAttr.setY(i, y);
      }
      posAttr.needsUpdate = true;
    } else if (activePhase === 3) {
      groupRef.current.position.y = THREE.MathUtils.lerp(groupRef.current.position.y, 2.3, 0.05);
      groupRef.current.scale.setScalar(THREE.MathUtils.lerp(groupRef.current.scale.x, 0.25, 0.05));
    } else {
      groupRef.current.position.y = -4;
      groupRef.current.scale.setScalar(0);
    }
  });
  return (
    <group ref={groupRef} position={[0, -4, 0]}>
      <mesh position={[0, 0.7, 0]}><coneGeometry args={[0.12, 0.35, 16]} /><meshStandardMaterial color={PALETTE.textSilver} metalness={0.95} roughness={0.08} /></mesh>
      <mesh position={[0, 0.25, 0]}><cylinderGeometry args={[0.12, 0.12, 0.5, 16]} /><meshStandardMaterial color={PALETTE.textSilver} metalness={0.9} roughness={0.1} /></mesh>
      <mesh position={[0, -0.08, 0]}><cylinderGeometry args={[0.14, 0.14, 0.18, 16]} /><meshStandardMaterial color={PALETTE.panels} roughness={0.4} /></mesh>
      <mesh position={[-0.2, -0.12, 0]} rotation={[0, 0, 0.25]}><boxGeometry args={[0.15, 0.22, 0.02]} /><meshStandardMaterial color={PALETTE.primaryUV} /></mesh>
      <mesh position={[0.2, -0.12, 0]} rotation={[0, 0, -0.25]}><boxGeometry args={[0.15, 0.22, 0.02]} /><meshStandardMaterial color={PALETTE.primaryUV} /></mesh>
      <points ref={flameParticles} position={[0, -0.16, 0]}>
        <bufferGeometry><bufferAttribute attach="attributes-position" args={[particlePositions, 3]} /></bufferGeometry>
        <pointsMaterial color={PALETTE.glowAccent} size={0.045} transparent opacity={0.95} blending={THREE.AdditiveBlending} sizeAttenuation />
      </points>
    </group>
  );
}

function FullStackAppAssembly({ activePhase }) {
  const systemRef = useRef();
  const corePyramid = useRef();
  const midPyramid = useRef();
  const outerPyramid = useRef();
  const baselineScanner = useRef();
  useFrame((state) => {
    const t = state.clock.getElapsedTime();
    if (activePhase === 2) {
      systemRef.current.position.y = THREE.MathUtils.lerp(systemRef.current.position.y, -1.5, 0.05);
      systemRef.current.scale.setScalar(THREE.MathUtils.lerp(systemRef.current.scale.x, 0.4, 0.05));
    } else if (activePhase === 3) {
      systemRef.current.position.y = THREE.MathUtils.lerp(systemRef.current.position.y, 0.05, 0.08);
      systemRef.current.scale.setScalar(THREE.MathUtils.lerp(systemRef.current.scale.x, 0.82, 0.08)); 
      corePyramid.current.rotation.y = t * 0.6;
      midPyramid.current.rotation.y = -t * 0.35;
      outerPyramid.current.rotation.y = t * 0.18;
      baselineScanner.current.rotation.z = -t * 0.8;
      baselineScanner.current.position.y = -0.6 + Math.sin(t * 1.5) * 0.05;
    } else {
      systemRef.current.position.y = -10;
    }
  });
  return (
    <group ref={systemRef} position={[0, -10, 0]}>
      {/* CENTRAL CORE PIPE (represents system backbone) */}
      <mesh position={[0, 0.05, 0]}>
        <cylinderGeometry args={[0.01, 0.01, 1.4, 12]} />
        <meshStandardMaterial
          color={PALETTE.textSilver}
          emissive={PALETTE.primaryUV}
          emissiveIntensity={0.4}
          transparent
          opacity={0.7}
        />
      </mesh>

      {/* ================= FRONTEND LAYER ================= */}
      <group ref={corePyramid} position={[0, 0.5, 0]}>
        <mesh>
          <octahedronGeometry args={[0.22, 0]} />
          <meshStandardMaterial
            color={PALETTE.glowAccent}
            emissive={PALETTE.glowAccent}
            emissiveIntensity={2}
            wireframe
          />
        </mesh>

        {activePhase === 3 && (
          <Html distanceFactor={2.5} position={[0.35, 0.1, 0]}>
            <div style={labelStyle}>Frontend UI</div>
          </Html>
        )}
      </group>

      {/* ================= BACKEND LAYER ================= */}
      <group ref={midPyramid} position={[0, 0.0, 0]}>
        <mesh>
          <dodecahedronGeometry args={[0.32, 0]} />
          <meshStandardMaterial
            color={PALETTE.primaryUV}
            emissive={PALETTE.primaryUV}
            emissiveIntensity={1.4}
            wireframe
          />
        </mesh>

        {activePhase === 3 && (
          <Html distanceFactor={2.5} position={[-0.45, 0, 0]}>
            <div style={labelStyle}>Backend API</div>
          </Html>
        )}
      </group>

      {/* ================= DATABASE LAYER ================= */}
      <group ref={outerPyramid} position={[0, -0.5, 0]}>
        <mesh>
          <icosahedronGeometry args={[0.45, 0]} />
          <meshStandardMaterial
            color={PALETTE.panels}
            emissive={PALETTE.panels}
            emissiveIntensity={0.8}
            wireframe
          />
        </mesh>

        {activePhase === 3 && (
          <Html distanceFactor={2.5} position={[0.5, -0.2, 0]}>
            <div style={labelStyle}>Database</div>
          </Html>
        )}
      </group>

      {/* ================= GLOWING FOUNDATION RING ================= */}
      <mesh
        ref={baselineScanner}
        position={[0, -0.75, 0]}
        rotation={[Math.PI / 2, 0, 0]}
      >
        <ringGeometry args={[0.8, 0.86, 64]} />
        <meshBasicMaterial
          color={PALETTE.glowAccent}
          transparent
          opacity={0.9}
        />
      </mesh>
    </group>
  );
}

export default function Gear3D() {
  const [phase, setPhase] = useState(1);
  useEffect(() => {
    const timer = setInterval(() => setPhase(p => (p === 3 ? 1 : p + 1)), 4500);
    return () => clearInterval(timer);
  }, []);
  return (
    <div style={{ width: "100%", height: "100%", background: "transparent" }}>
      <Canvas camera={{ position: [0, 0, 2.4], fov: 50 }}>
        <ambientLight intensity={0.4} />
        <pointLight position={[0, 1, 3]} intensity={4.5} color="#ffffff" /> 
        <pointLight position={[-3, -4, 2]} intensity={1.0} color={PALETTE.primaryUV} />
        <directionalLight position={[0, 4, -2]} intensity={1.2} color={PALETTE.glowAccent} />
        <RealisticLaptopAndHands activePhase={phase} />
        <RealisticSpaceship activePhase={phase} />
        <FullStackAppAssembly activePhase={phase} />
      </Canvas>
    </div>
  );
}

