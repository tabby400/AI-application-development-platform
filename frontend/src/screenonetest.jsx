import React, { useRef, useMemo, useState, useEffect } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import * as THREE from "three";

// MANDATORY 5-COLOR PALETTE ONLY
const PALETTE = {
  bg: "#000000",
  primaryUV: "#8A2EFF",
  glowAccent: "#A855F7",
  panels: "#3B0A75",
  textSilver: "#EAEAEA"
};

// ================= PHASE 1: REALISTIC LAPTOP & TYPING HANDS =================
function LaptopAndHands({ activePhase }) {
  const groupRef = useRef();
  const leftHandRef = useRef();
  const rightHandRef = useRef();

  // Draw a crisp, real canvas prompt texture
  const screenTexture = useMemo(() => {
    const canvas = document.createElement("canvas");
    canvas.width = 1024;
    canvas.height = 512;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = PALETTE.bg;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = PALETTE.textSilver;
    ctx.font = "bold 40px sans-serif";
    ctx.fillText("Create a 3D cinematic scene...", 80, 256);
    return new THREE.CanvasTexture(canvas);
  }, []);

  useFrame((state) => {
    const t = state.clock.getElapsedTime();

    if (activePhase === 1) {
      // Smooth 3D shifting from left to right inside the 360px container
      groupRef.current.position.x = Math.sin(t * 1.0) * 0.15;
      groupRef.current.position.y = THREE.MathUtils.lerp(groupRef.current.position.y, -0.2, 0.1);
      groupRef.current.scale.setScalar(THREE.MathUtils.lerp(groupRef.current.scale.x, 1, 0.1));

      // Realistic hand typing finger gestures (alternate keypresses)
      if (leftHandRef.current && rightHandRef.current) {
        leftHandRef.current.position.y = -0.3 + Math.sin(t * 15) * 0.03;
        rightHandRef.current.position.y = -0.3 + Math.cos(t * 12) * 0.03;
      }
    } else {
      // Drop out cleanly down out of frame during step 2
      groupRef.current.position.y = THREE.MathUtils.lerp(groupRef.current.position.y, -4, 0.08);
      groupRef.current.scale.setScalar(THREE.MathUtils.lerp(groupRef.current.scale.x, 0, 0.08));
    }
  });

  return (
    <group ref={groupRef} position={[0, -0.2, 0]} rotation={[0.1, -0.4, 0]}>
      {/* Real Laptop Screen Profile */}
      <mesh position={[0, 0.6, -0.5]} rotation={[0.1, 0, 0]}>
        <boxGeometry args={[2.6, 1.6, 0.04]} />
        <meshStandardMaterial color="#111111" metalness={0.9} roughness={0.2} />
      </mesh>
      
      {/* Clean Screen Display emitting text */}
      <mesh position={[0, 0.6, -0.41]} rotation={[0.1, 0, 0]}>
        <planeGeometry args={[2.5, 1.5]} />
        <meshBasicMaterial map={screenTexture} />
      </mesh>

      {/* Realistic Thin Keyboard Chassis */}
      <mesh position={[0, -0.2, 0.5]} rotation={[-Math.PI / 2.5, 0, 0]}>
        <boxGeometry args={[2.6, 1.5, 0.05]} />
        <meshStandardMaterial color={PALETTE.panels} roughness={0.4} />
      </mesh>

      {/* Styled Dark Purple Glowing Hands (Modeled using distinct finger segments) */}
      <group position={[0, 0, 0.8]}>
        {/* Left Hand */}
        <group ref={leftHandRef} position={[-0.4, -0.3, 0]}>
          <mesh>
            <boxGeometry args={[0.3, 0.08, 0.4]} />
            <meshStandardMaterial color={PALETTE.primaryUV} roughness={0.6} />
          </mesh>
          {/* Fingers */}
          {[...Array(4)].map((_, i) => (
            <mesh key={i} position={[(i * 0.08) - 0.12, 0.02, -0.25]}>
              <boxGeometry args={[0.05, 0.04, 0.2]} />
              <meshStandardMaterial color={PALETTE.glowAccent} emissive={PALETTE.primaryUV} emissiveIntensity={0.5} />
            </mesh>
          ))}
        </group>

        {/* Right Hand */}
        <group ref={rightHandRef} position={[0.4, -0.3, 0]}>
          <mesh>
            <boxGeometry args={[0.3, 0.08, 0.4]} />
            <meshStandardMaterial color={PALETTE.primaryUV} roughness={0.6} />
          </mesh>
          {/* Fingers */}
          {[...Array(4)].map((_, i) => (
            <mesh key={i} position={[(i * 0.08) - 0.12, 0.02, -0.25]}>
              <boxGeometry args={[0.05, 0.04, 0.2]} />
              <meshStandardMaterial color={PALETTE.glowAccent} emissive={PALETTE.primaryUV} emissiveIntensity={0.5} />
            </mesh>
          ))}
        </group>
      </group>
    </group>
  );
}

// ================= PHASE 2: REALISTIC SPACESHIP LAUNCH =================
function Spaceship({ activePhase }) {
  const groupRef = useRef();
  const boosterRef = useRef();

  useFrame((state) => {
    const t = state.clock.getElapsedTime();

    if (activePhase === 2) {
      // Launch upwards across the component window frame
      groupRef.current.position.y = THREE.MathUtils.lerp(groupRef.current.position.y, 0.6, 0.04);
      groupRef.current.scale.setScalar(THREE.MathUtils.lerp(groupRef.current.scale.x, 1, 0.1));
      
      // Hyper-fast fire vibration
      const f = 1 + Math.sin(t * 45) * 0.2;
      boosterRef.current.scale.set(f, f * 2.5, f);
    } else if (activePhase === 3) {
      // Climb cleanly above the building application
      groupRef.current.position.y = THREE.MathUtils.lerp(groupRef.current.position.y, 2.2, 0.05);
      groupRef.current.scale.setScalar(THREE.MathUtils.lerp(groupRef.current.scale.x, 0.6, 0.05));
    } else {
      // Reset out of bounds
      groupRef.current.position.y = -4;
      groupRef.current.scale.setScalar(0);
    }
  });

  return (
    <group ref={groupRef} position={[0, -4, 0]}>
      {/* Detailed Realistic Space Shuttle Nose / Body */}
      <mesh position={[0, 0.5, 0]}>
        <cylinderGeometry args={[0, 0.22, 1.2, 16]} />
        <meshStandardMaterial color={PALETTE.textSilver} metalness={0.9} roughness={0.1} />
      </mesh>
      {/* Main Fuel Tank Core */}
      <mesh position={[0, -0.3, 0]}>
        <cylinderGeometry args={[0.22, 0.22, 0.6, 16]} />
        <meshStandardMaterial color={PALETTE.panels} roughness={0.5} />
      </mesh>
      {/* Space Shuttle Wings / Side Boosters */}
      <mesh position={[-0.3, -0.4, 0]} rotation={[0, 0, 0.2]}>
        <cylinderGeometry args={[0.02, 0.08, 0.7, 8]} />
        <meshStandardMaterial color={PALETTE.textSilver} metalness={0.8} />
      </mesh>
      <mesh position={[0.3, -0.4, 0]} rotation={[0, 0, -0.2]}>
        <cylinderGeometry args={[0.02, 0.08, 0.7, 8]} />
        <meshStandardMaterial color={PALETTE.textSilver} metalness={0.8} />
      </mesh>

      {/* Dynamic Plume Trail */}
      <mesh ref={boosterRef} position={[0, -1.1, 0]}>
        <coneGeometry args={[0.16, 0.5, 8]} rotation={[Math.PI, 0, 0]} />
        <meshBasicMaterial color={PALETTE.glowAccent} transparent opacity={0.9} />
      </mesh>
    </group>
  );
}

// ================= PHASE 3: FULL-STACK APPLICATION ARCHITECTURE ASSEMBLY =================
function FullStackAppAssembly({ activePhase }) {
  const meshGroup = useRef();

  // Create real semantic full-stack modular assets (UI cards, database disks, network arrays)
  const appNodes = useMemo(() => {
    const nodes = [];
    
    // Bottom Layer: Server Rack Arrays (12 units)
    for (let i = 0; i < 9; i++) {
      const row = Math.floor(i / 3) - 1;
      const col = (i % 3) - 1;
      nodes.push({
        type: "server",
        targetPos: new THREE.Vector3(row * 0.45, -0.7, col * 0.45),
        scatterPos: new THREE.Vector3((Math.random() - 0.5) * 4, -2.5, (Math.random() - 0.5) * 4),
        rotSpeed: Math.random() * 3 + 1
      });
    }
    // Mid Layer: Database Cyclinders and UI panels (6 units)
    for (let i = 0; i < 5; i++) {
      const angle = (i / 5) * Math.PI * 2;
      nodes.push({
        type: "database",
        targetPos: new THREE.Vector3(Math.cos(angle) * 0.35, -0.2, Math.sin(angle) * 0.35),
        scatterPos: new THREE.Vector3((Math.random() - 0.5) * 4, (Math.random() - 0.5) * 3, (Math.random() - 0.5) * 4),
        rotSpeed: Math.random() * -3 - 2
      });
    }
    // Top Apex Layer: Main Gateway API Node (1 unit)
    nodes.push({
      type: "gateway",
      targetPos: new THREE.Vector3(0, 0.3, 0),
      scatterPos: new THREE.Vector3(0, 3, 0),
      rotSpeed: 1
    });

    return nodes;
  }, []);

  useFrame((state) => {
    const t = state.clock.getElapsedTime();

    meshGroup.current.children.forEach((child, idx) => {
      const data = appNodes[idx];
      if (!data) return;

      if (activePhase === 2) {
        // SCATTERED: Components explode outward and rotate heavily around the passing rocket path
        child.position.lerp(data.scatterPos, 0.05);
        child.rotation.x = t * data.rotSpeed;
        child.rotation.y = t * data.rotSpeed;
      } else if (activePhase === 3) {
        // ASSEMBLED: Instantly converge, rotate to face front, and form the perfect system pyramid
        child.position.lerp(data.targetPos, 0.08);
        child.rotation.set(0, t * 0.2, 0); // Monolithic structural rotation together
      } else {
        // Hidden entirely during typing phase
        child.position.set(0, -10, 0);
      }
    });
  });

  return (
    <group ref={meshGroup} position={[0, -0.1, 0]}>
      {appNodes.map((node, i) => {
        if (node.type === "server") {
          return (
            <mesh key={i}>
              <boxGeometry args={[0.3, 0.15, 0.3]} />
              <meshStandardMaterial color={PALETTE.panels} roughness={0.3} emissive={PALETTE.primaryUV} emissiveIntensity={0.2} />
            </mesh>
          );
        }
        if (node.type === "database") {
          return (
            <mesh key={i}>
              <cylinderGeometry args={[0.12, 0.12, 0.25, 12]} />
              <meshStandardMaterial color={PALETTE.primaryUV} metalness={0.5} roughness={0.2} />
            </mesh>
          );
        }
        // Top API interface window card
        return (
          <mesh key={i}>
            <boxGeometry args={[0.4, 0.3, 0.02]} />
            <meshStandardMaterial color={PALETTE.textSilver} emissive={PALETTE.glowAccent} emissiveIntensity={0.6} wireframe={activePhase === 2} />
          </mesh>
        );
      })}
    </group>
  );
}

// ================= GLOBAL MAIN CANVAS WRAPPER =================
export default function Gear3D() {
  const [phase, setPhase] = useState(1);

  useEffect(() => {
    const timer = setInterval(() => {
      setPhase((current) => (current === 3 ? 1 : current + 1));
    }, 4500); // Switches step systems flawlessly every 4.5 seconds
    return () => clearInterval(timer);
  }, []);

  return (
    <div style={{ width: "100%", height: "100%", background: "transparent" }}>
      <Canvas camera={{ position: [0, 0, 3.0], fov: 50 }}>
        {/* Deep Space High-Tech Ambient Studio Lighting */}
        <ambientLight intensity={0.4} />
        <pointLight position={[4, 4, 4]} intensity={2} color={PALETTE.glowAccent} />
        <pointLight position={[-4, -4, 2]} intensity={1.5} color={PALETTE.primaryUV} />

        <LaptopAndHands activePhase={phase} />
        <Spaceship activePhase={phase} />
        <FullStackAppAssembly activePhase={phase} />
      </Canvas>
    </div>
  );
}