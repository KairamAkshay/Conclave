"use client";

import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";

export function Intro({ onComplete }: { onComplete: () => void }) {
  const [scene, setScene] = useState(1);
  const [score, setScore] = useState(0);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  
  // Scene timings
  useEffect(() => {
    if (scene === 1) {
      // Pure white -> Ember ignites
      const t = setTimeout(() => setScene(2), 1000);
      return () => clearTimeout(t);
    }
    if (scene === 2) {
      // Soft breathing
      const t = setTimeout(() => setScene(3), 2000);
      return () => clearTimeout(t);
    }
  }, [scene]);

  // Handle click to expand
  const handleInitialize = () => {
    if (scene !== 3) return;
    setScene(4); // Ember expands
    setTimeout(() => setScene(5), 1000); // Energy spreads
    setTimeout(() => setScene(6), 2500); // Neural network forms
    setTimeout(() => setScene(7), 4000); // Hardware scan / Model detection
    setTimeout(() => setScene(8), 5500); // AI capability calculation
    setTimeout(() => setScene(9), 8000); // Network reorganizes
    setTimeout(() => setScene(10), 9500); // Transition to Dashboard & layoutId
    setTimeout(() => onComplete(), 10000);
  };

  // Score counter in Scene 8
  useEffect(() => {
    if (scene === 8) {
      let current = 0;
      const interval = setInterval(() => {
        current += Math.floor(Math.random() * 5) + 1;
        if (current >= 99) {
          current = 99;
          clearInterval(interval);
        }
        setScore(current);
      }, 30);
      return () => clearInterval(interval);
    }
  }, [scene]);

  // WebGL Shader setup
  useEffect(() => {
    if (scene < 2 || scene >= 10) return; // Only render when visible and before final transition
    
    const canvas = canvasRef.current;
    if (!canvas) return;
    const gl = canvas.getContext('webgl');
    if (!gl) return;

    const vertexShaderSource = `
        attribute vec2 position;
        varying vec2 v_texCoord;
        void main() {
            v_texCoord = position * 0.5 + 0.5;
            gl_Position = vec4(position, 0.0, 1.0);
        }
    `;

    const fragmentShaderSource = `
        precision highp float;
        varying vec2 v_texCoord;
        uniform float u_time;
        uniform vec2 u_resolution;
        uniform float u_intensity;
        uniform float u_spread;

        vec3 permute(vec3 x) { return mod(((x*34.0)+1.0)*x, 289.0); }
        float snoise(vec2 v){
          const vec4 C = vec4(0.211324865405187, 0.366025403784439, -0.577350269189626, 0.024390243902439);
          vec2 i  = floor(v + dot(v, C.yy) );
          vec2 x0 = v -   i + dot(i, C.xx);
          vec2 i1 = (x0.x > x0.y) ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
          vec4 x12 = x0.xyxy + C.xxzz;
          x12.xy -= i1;
          i = mod(i, 289.0);
          vec3 p = permute( permute( i.y + vec3(0.0, i1.y, 1.0 )) + i.x + vec3(0.0, i1.x, 1.0 ));
          vec3 m = max(0.5 - vec3(dot(x0,x0), dot(x12.xy,x12.xy), dot(x12.zw,x12.zw)), 0.0);
          m = m*m ; m = m*m ;
          vec3 x = 2.0 * fract(p * C.www) - 1.0;
          vec3 h = abs(x) - 0.5;
          vec3 ox = floor(x + 0.5);
          vec3 a0 = x - ox;
          m *= 1.79284291400159 - 0.85373472095314 * ( a0*a0 + h*h );
          vec3 g;
          g.x  = a0.x  * x0.x  + h.x  * x0.y;
          g.yz = a0.yz * x12.xz + h.yz * x12.yw;
          return 130.0 * dot(m, g);
        }

        void main() {
            vec2 uv = (gl_FragCoord.xy * 2.0 - u_resolution.xy) / min(u_resolution.x, u_resolution.y);
            vec3 color = vec3(1.0, 1.0, 1.0); // Pure white background
            
            float x_dist = abs(uv.x);
            float y_pos = uv.y + 0.3;
            
            float beam_width = (0.03 + u_spread) * (1.0 - smoothstep(-0.2, 0.9, y_pos));
            float beam = smoothstep(beam_width, 0.0, x_dist);
            float intensity = smoothstep(0.9, -0.3, y_pos) * u_intensity;
            
            float noise = snoise(vec2(uv.x * 6.0, uv.y * 2.5 - u_time * 1.8));
            beam *= (0.7 + 0.3 * noise);
            
            vec3 emberColor = vec3(1.0, 0.36, 0.0);
            float glow = (0.012 + u_spread * 0.1) / (x_dist + 0.008);
            glow *= intensity;
            glow *= smoothstep(-0.5, -0.2, y_pos);
            
            float particles = 0.0;
            for(int i=0; i<12; i++) {
                float t = u_time * 0.5 + float(i) * 1.6;
                vec2 p = vec2(sin(float(i) * 0.9 + t) * (0.12 + u_spread), -0.4 + fract(t * 0.25 + float(i) * 0.1) * 1.4);
                float p_dist = length(uv - p);
                particles += 0.0004 / (p_dist + 0.0025) * (1.0 - smoothstep(0.0, 0.9, p.y));
            }
            
            vec3 final_ember = emberColor * (beam * 2.5 + glow + particles);
            color = mix(color, final_ember, clamp(length(final_ember), 0.0, 1.0));
            gl_FragColor = vec4(color, 1.0);
        }
    `;

    function createShader(gl: WebGLRenderingContext, type: number, source: string) {
        const shader = gl.createShader(type);
        if (!shader) return null;
        gl.shaderSource(shader, source);
        gl.compileShader(shader);
        return shader;
    }

    const vertexShader = createShader(gl, gl.VERTEX_SHADER, vertexShaderSource);
    const fragmentShader = createShader(gl, gl.FRAGMENT_SHADER, fragmentShaderSource);
    if (!vertexShader || !fragmentShader) return;

    const program = gl.createProgram();
    if (!program) return;
    gl.attachShader(program, vertexShader);
    gl.attachShader(program, fragmentShader);
    gl.linkProgram(program);
    gl.useProgram(program);

    const positionBuffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, positionBuffer);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);

    const positionLocation = gl.getAttribLocation(program, "position");
    gl.enableVertexAttribArray(positionLocation);
    gl.vertexAttribPointer(positionLocation, 2, gl.FLOAT, false, 0, 0);

    const timeLocation = gl.getUniformLocation(program, "u_time");
    const resolutionLocation = gl.getUniformLocation(program, "u_resolution");
    const intensityLocation = gl.getUniformLocation(program, "u_intensity");
    const spreadLocation = gl.getUniformLocation(program, "u_spread");

    let animationFrameId: number;
    function render(time: number) {
        if (!canvas) return;
        canvas.width = canvas.clientWidth;
        canvas.height = canvas.clientHeight;
        gl!.viewport(0, 0, canvas.width, canvas.height);
        gl!.uniform1f(timeLocation, time * 0.001);
        gl!.uniform2f(resolutionLocation, canvas.width, canvas.height);
        
        // Dynamic uniforms based on scene
        let targetIntensity = 1.0;
        let targetSpread = 0.0;
        
        if (scene >= 4) {
          targetIntensity = 2.0;
          targetSpread = 0.15;
        }
        if (scene >= 5) {
          targetIntensity = 3.0;
          targetSpread = 0.5;
        }
        if (scene >= 9) {
          targetIntensity = 0.5; // Starts fading back as network reorganizes
        }

        gl!.uniform1f(intensityLocation, targetIntensity);
        gl!.uniform1f(spreadLocation, targetSpread);

        gl!.drawArrays(gl!.TRIANGLE_STRIP, 0, 4);
        animationFrameId = requestAnimationFrame(render);
    }
    animationFrameId = requestAnimationFrame(render);

    return () => cancelAnimationFrame(animationFrameId);
  }, [scene]);

  return (
    <motion.div
      key="intro-container"
      initial={{ backgroundColor: "#FFFFFF" }}
      animate={{ backgroundColor: "#FFFFFF" }}
      exit={{ opacity: 0 }}
      transition={{ duration: 1.2, ease: "easeOut" }}
      style={{
        position: "fixed",
        top: 0,
        left: 0,
        width: "100vw",
        height: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        zIndex: 9999,
        cursor: scene === 3 ? "pointer" : "default",
      }}
      onClick={handleInitialize}
    >
      <div style={{ position: "relative", display: "flex", flexDirection: "column", alignItems: "center", width: "100%", height: "100%" }}>
        
        {/* The WebGL Ember */}
        <AnimatePresence>
          {scene >= 2 && scene < 10 && (
            <motion.div
              initial={{ opacity: 0, scaleY: 0 }}
              animate={{ opacity: 1, scaleY: 1 }}
              exit={{ opacity: 0, scale: 0.5 }}
              transition={{ duration: 1.5, ease: "easeOut" }}
              style={{
                position: "absolute",
                top: "50%",
                left: "50%",
                transform: "translate(-50%, -50%)",
                width: 400,
                height: 400,
                zIndex: 10,
                marginLeft: -200,
                marginTop: -200,
              }}
            >
              <canvas ref={canvasRef} style={{ width: '100%', height: '100%' }} />
            </motion.div>
          )}
        </AnimatePresence>

        {/* The Final Ember Dot that transitions to Sidebar */}
        {scene >= 10 && (
          <motion.div
            layoutId="ember-logo"
            style={{
              position: "absolute",
              top: "50%",
              left: "50%",
              width: 20,
              height: 20,
              borderRadius: "50%",
              background: "var(--accent)",
              zIndex: 20,
              marginLeft: -10,
              marginTop: -10,
            }}
            transition={{ type: "spring", stiffness: 100, damping: 20 }}
          />
        )}

        {/* Text in Scene 3 (INITIALIZE) */}
        <AnimatePresence>
          {scene === 3 && (
            <motion.div
              initial={{ opacity: 0, y: 10, letterSpacing: "1.5em" }}
              animate={{ opacity: 1, y: 0, letterSpacing: "0.8em" }}
              exit={{ opacity: 0, y: -10, filter: "blur(4px)" }}
              transition={{ duration: 1.5, ease: "easeOut" }}
              style={{
                position: "absolute",
                top: "40%",
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                gap: 24,
              }}
            >
              <span style={{ 
                fontFamily: "var(--font-geist-sans), sans-serif", 
                fontSize: 32, 
                fontWeight: 300, 
                color: "var(--text-primary)",
                marginRight: "-0.8em"
              }}>
                INITIALIZE
              </span>
              <span style={{ 
                fontFamily: "var(--font-mono)", 
                fontSize: 11, 
                color: "var(--accent)",
                letterSpacing: "0.4em",
                textTransform: "uppercase"
              }}>
                The Control Plane for AI
              </span>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Neural Nodes / Scanning (Scenes 6-9) */}
        <AnimatePresence>
          {scene >= 6 && scene < 10 && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0, scale: 1.1 }}
              transition={{ duration: 1.5 }}
              style={{ position: "absolute", top: "50%", left: "50%", width: 600, height: 600, marginLeft: -300, marginTop: -300 }}
            >
              {Array.from({ length: 12 }).map((_, i) => {
                const angle = (i * Math.PI * 2) / 12;
                const distance = 180 + (i % 2 === 0 ? 40 : 0);
                const x = Math.cos(angle) * distance;
                const y = Math.sin(angle) * distance;
                const labels = ["CPU", "GPU", "RAM", "STORAGE", "OLLAMA", "API", "MODELS", "NETWORK", "CACHE", "TENSORS", "LOGIC", "VISION"];
                
                return (
                  <motion.div
                    key={i}
                    initial={{ x: 0, y: 0, opacity: 0 }}
                    animate={{ 
                      x, y, opacity: scene >= 7 ? 1 : 0.2,
                    }}
                    transition={{ 
                      duration: 1.2, 
                      delay: scene >= 7 ? i * 0.05 : 0,
                      ease: [0.22, 1, 0.36, 1] 
                    }}
                    style={{
                      position: "absolute",
                      left: "50%",
                      top: "50%",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      marginLeft: -10,
                      marginTop: -10,
                    }}
                  >
                    <div style={{ width: 4, height: 4, borderRadius: "50%", backgroundColor: "var(--text-tertiary)" }}>
                      <motion.div 
                        animate={{ opacity: scene >= 7 ? [0, 1, 0] : 0 }} 
                        transition={{ duration: 2, repeat: Infinity, delay: i * 0.15 }}
                        style={{ width: "100%", height: "100%", borderRadius: "50%", backgroundColor: "var(--accent)", boxShadow: "0 0 12px var(--accent)" }}
                      />
                    </div>
                    {scene >= 7 && (
                      <motion.span
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        transition={{ delay: i * 0.05 + 0.6 }}
                        style={{ position: "absolute", top: 12, fontFamily: "var(--font-mono)", fontSize: 9, color: "var(--text-secondary)", letterSpacing: "0.1em" }}
                      >
                        {labels[i]}
                      </motion.span>
                    )}
                  </motion.div>
                );
              })}
              
              {/* Score calculation */}
              {scene >= 8 && (
                <motion.div
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  style={{
                    position: "absolute",
                    left: "50%",
                    top: "50%",
                    transform: "translate(-50%, -50%)",
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    marginTop: 100,
                  }}
                >
                  <span style={{ fontSize: 9, fontFamily: "var(--font-mono)", color: "var(--text-tertiary)", letterSpacing: "0.15em", textTransform: "uppercase" }}>
                    Capability Score
                  </span>
                  <span style={{ fontSize: 40, fontWeight: 300, color: "var(--text-primary)", letterSpacing: "-0.05em" }}>
                    {score}
                  </span>
                </motion.div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </motion.div>
  );
}
