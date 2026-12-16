import { useRef, useMemo } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import * as THREE from "three";

const cubeCount = 60;

/*floating cubes*/

function FloatingCubes({ data }) {
  const cubes = useRef([]);

  useFrame(({ clock }) => {
    const t = clock.getElapsedTime();

    for (let i = 0; i < cubeCount; i++) {
      const cube = cubes.current[i];
      if (!cube) continue;

      //  very slow rotation of the cubes)
      cube.rotation.x += data.speeds[i] * 0.002;
      cube.rotation.y += data.speeds[i] * 0.003;

      //  slow movement )
      cube.position.z += 0.004 + data.speeds[i] * 0.001;

      // loop back softly
      if (cube.position.z > 8) {
        cube.position.z = -25;
        cube.position.x = (Math.random() - 0.5) * 20;
        cube.position.y = (Math.random() - 0.5) * 14;
      }

      // subtle float (ambient motion only)
      cube.position.y += Math.sin(t * 0.2 + i) * 0.0004;
      cube.position.x += Math.cos(t * 0.15 + i) * 0.0003;
    }
  });

  return (
    <group>
      {Array.from({ length: cubeCount }).map((_, i) => (
        <mesh
          key={i}
          ref={(el) => (cubes.current[i] = el)}
          position={[
            data.positions[i * 3],
            data.positions[i * 3 + 1],
            data.positions[i * 3 + 2],
          ]}
        >
          <boxGeometry args={[data.sizes[i], data.sizes[i], data.sizes[i]]} />

          {/* subtle material of the floating cubes*/}
          <meshStandardMaterial
            color="#8A2EFF"
            transparent
            opacity={0.08}              // much softer
            emissive="#8A2EFF"
            emissiveIntensity={0.25}    // reduced glow
            wireframe
          />
        </mesh>
      ))}
    </group>
  );
}

/* the entire scene*/

function Scene() {
  const groupRef = useRef();

  const cubeData = useMemo(() => {
    const positions = new Float32Array(cubeCount * 3);
    const speeds = new Float32Array(cubeCount);
    const sizes = new Float32Array(cubeCount);

    for (let i = 0; i < cubeCount; i++) {
      positions[i * 3] = (Math.random() - 0.5) * 18;
      positions[i * 3 + 1] = (Math.random() - 0.5) * 12;

      //  deeper = cinematic depth
      positions[i * 3 + 2] = -Math.random() * 35;

      speeds[i] = 0.05 + Math.random() * 0.1;
      sizes[i] = 0.25 + Math.random() * 0.5;
    }

    return { positions, speeds, sizes };
  }, []);

  

  useFrame(({ clock, camera }) => {
    const t = clock.getElapsedTime();

    // for the cinematic feel
    camera.position.x = Math.sin(t * 0.1) * 0.4;
    camera.position.y = Math.cos(t * 0.08) * 0.2;
    camera.position.z = 10 + Math.sin(t * 0.12) * 0.3;

    camera.lookAt(0, 0, 0);

    if (groupRef.current) {
      groupRef.current.rotation.y = t * 0.01;
      groupRef.current.rotation.x = 0.15 + Math.sin(t * 0.02) * 0.05;
    }
  });

  return (
    <>
      {/* the glow accent and a liitle bit of primary UV used*/}
      <ambientLight intensity={0.45} />

      <pointLight position={[5, 5, 5]} intensity={0.9} color="#8A2EFF" />
      <pointLight position={[-5, -5, 5]} intensity={0.5} color="#A855F7" />

      <group ref={groupRef}>
        <FloatingCubes data={cubeData} />
      </group>
    </>
  );
}

/* exporting it */

export default function CubeBackground() {
  return (
    <div className="absolute inset-0 z-0 pointer-events-none">
      <Canvas
        camera={{ position: [0, 0, 10], fov: 42 }}
        gl={{ antialias: false, alpha: false }}
      >
        <Scene />
      </Canvas>
    </div>
  );
}