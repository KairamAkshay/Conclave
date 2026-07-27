"use client";

import { usePathname } from "next/navigation";
import { ChevronRight } from "lucide-react";

const BREADCRUMB_MAP: Record<string, string> = {
  "": "Dashboard",
  hardware: "Hardware Intelligence",
  models: "Model Library",
  council: "AI Council",
  benchmarks: "Benchmark Center",
  projects: "Projects",
  settings: "Settings",
};

export function TopBar() {
  const pathname = usePathname();
  const segments = pathname.split("/").filter(Boolean);

  const crumbs = [
    { label: "Conclave", href: "/" },
    ...segments.map((seg, i) => ({
      label: BREADCRUMB_MAP[seg] ?? seg,
      href: "/" + segments.slice(0, i + 1).join("/"),
    })),
  ];

  const pageTitle = segments.length > 0
    ? (BREADCRUMB_MAP[segments[segments.length - 1]] ?? segments[segments.length - 1])
    : "Dashboard";

  return (
    <header
      style={{
        height: 56,
        borderBottom: "1px solid var(--border-default)",
        background: "rgba(255, 255, 255, 0.9)",
        backdropFilter: "blur(12px)",
        WebkitBackdropFilter: "blur(12px)",
        display: "flex",
        alignItems: "center",
        padding: "0 24px",
        gap: 12,
        position: "sticky",
        top: 0,
        zIndex: 50,
        flexShrink: 0,
      }}
    >
      {/* Breadcrumbs */}
      <div style={{ display: "flex", alignItems: "center", gap: 4, flex: 1 }}>
        {crumbs.map((crumb, i) => (
          <div
            key={crumb.href}
            style={{ display: "flex", alignItems: "center", gap: 4 }}
          >
            {i > 0 && (
              <ChevronRight
                size={12}
                color="var(--text-tertiary)"
                strokeWidth={2}
              />
            )}
            <span
              style={{
                fontSize: 13,
                fontWeight: i === crumbs.length - 1 ? 500 : 400,
                color:
                  i === crumbs.length - 1
                    ? "var(--text-primary)"
                    : "var(--text-tertiary)",
              }}
            >
              {crumb.label}
            </span>
          </div>
        ))}
      </div>

      {/* Right side — status indicators */}
      <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
        <StatusPill label="API" color="var(--success)" />
        <div
          style={{
            width: 1,
            height: 16,
            background: "var(--border-subtle)",
          }}
        />
        <div
          style={{
            fontSize: 12,
            color: "var(--text-tertiary)",
            fontFamily: "var(--font-mono)",
          }}
        >
          v0.1.0
        </div>
      </div>
    </header>
  );
}

function StatusPill({
  label,
  color,
}: {
  label: string;
  color: string;
}) {
  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 6,
        padding: "4px 10px",
        borderRadius: 999,
        background: "var(--bg-surface)",
        border: "1px solid var(--border-subtle)",
      }}
    >
      <div
        style={{
          width: 6,
          height: 6,
          borderRadius: "50%",
          background: color,
          flexShrink: 0,
        }}
        className="pulse-dot"
      />
      <span style={{ fontSize: 11, color: "var(--text-secondary)", fontFamily: "var(--font-mono)", fontWeight: 500, letterSpacing: "0.05em", textTransform: "uppercase" }}>
        {label}
      </span>
    </div>
  );
}
