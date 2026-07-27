"use client";

// SVG circular progress ring for AI Capability Score display

interface ScoreRingProps {
  score: number; // 0–100
  size?: number;
  strokeWidth?: number;
  label?: string;
  sublabel?: string;
}

const TIER_COLORS: Record<string, { stroke: string; glow: string }> = {
  minimal:  { stroke: "#6b7280", glow: "rgba(107,114,128,0.3)" },
  basic:    { stroke: "#f59e0b", glow: "rgba(245,158,11,0.3)" },
  capable:  { stroke: "#22c55e", glow: "rgba(34,197,94,0.3)" },
  powerful: { stroke: "#6366f1", glow: "rgba(99,102,241,0.4)" },
  extreme:  { stroke: "#c084fc", glow: "rgba(192,132,252,0.4)" },
};

function getTier(score: number): string {
  if (score >= 81) return "extreme";
  if (score >= 61) return "powerful";
  if (score >= 41) return "capable";
  if (score >= 21) return "basic";
  return "minimal";
}

export function ScoreRing({
  score,
  size = 160,
  strokeWidth = 10,
  label,
  sublabel,
}: ScoreRingProps) {
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;
  const tier = getTier(score);
  const colors = TIER_COLORS[tier];

  return (
    <div
      style={{
        position: "relative",
        width: size,
        height: size,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        flexShrink: 0,
      }}
    >
      {/* Glow effect */}
      <div
        style={{
          position: "absolute",
          inset: strokeWidth,
          borderRadius: "50%",
          boxShadow: `0 0 30px ${colors.glow}, 0 0 60px ${colors.glow}`,
          opacity: 0.6,
        }}
      />

      <svg
        width={size}
        height={size}
        style={{ position: "absolute", top: 0, left: 0, transform: "rotate(-90deg)" }}
      >
        {/* Track */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="var(--bg-overlay)"
          strokeWidth={strokeWidth}
        />
        {/* Progress */}
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={colors.stroke}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          style={{
            transition: "stroke-dashoffset 1.2s cubic-bezier(0.4, 0, 0.2, 1)",
            filter: `drop-shadow(0 0 6px ${colors.glow})`,
          }}
        />
      </svg>

      {/* Center content */}
      <div
        style={{
          position: "relative",
          textAlign: "center",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 2,
        }}
      >
        <span
          style={{
            fontSize: size * 0.22,
            fontWeight: 700,
            color: colors.stroke,
            letterSpacing: "-0.04em",
            lineHeight: 1,
            fontVariantNumeric: "tabular-nums",
          }}
        >
          {Math.round(score)}
        </span>
        {label && (
          <span
            style={{
              fontSize: size * 0.085,
              color: "var(--text-secondary)",
              fontWeight: 500,
              lineHeight: 1,
            }}
          >
            {label}
          </span>
        )}
        {sublabel && (
          <span
            style={{
              fontSize: size * 0.07,
              color: "var(--text-tertiary)",
              lineHeight: 1,
              marginTop: 1,
            }}
          >
            {sublabel}
          </span>
        )}
      </div>
    </div>
  );
}
