"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import {
  BarChart3,
  Cpu,
  FolderOpen,
  Home,
  LayoutDashboard,
  MessageSquare,
  Package,
  Settings,
  Shield,
  Users,
  Zap,
  Activity,
  Stethoscope,
  UserCog,
} from "lucide-react";

interface NavItem {
  label: string;
  href: string;
  icon: React.ElementType;
  badge?: string;
  soon?: boolean;
}

const NAV_ITEMS: NavItem[] = [
  { label: "Dashboard", href: "/", icon: LayoutDashboard },
  { label: "Workspace", href: "/workspace", icon: MessageSquare },
  { label: "Hardware", href: "/hardware", icon: Cpu },
  { label: "Models", href: "/models", icon: Package },
  { label: "Council", href: "/council", icon: Users },
  { label: "Intelligence Designer", href: "/intelligence-designer", icon: Activity },
  { label: "Intelligence", href: "/intelligence", icon: Activity },
  { label: "Diagnostics", href: "/diagnostics", icon: Stethoscope },
  { label: "Benchmarks", href: "/benchmarks", icon: BarChart3, soon: true },
];

const BOTTOM_ITEMS: NavItem[] = [
  { label: "Settings", href: "/settings", icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();

  const isActive = (href: string) =>
    href === "/" ? pathname === "/" : pathname.startsWith(href);

  return (
    <aside
      style={{
        width: "var(--sidebar-width)",
        minWidth: "var(--sidebar-width)",
        background: "var(--bg-base)",
        borderRight: "1px solid var(--border-subtle)",
        display: "flex",
        flexDirection: "column",
        height: "100vh",
        position: "sticky",
        top: 0,
        overflow: "hidden",
      }}
    >
      {/* Logo */}
      <Link href="/boot" style={{ textDecoration: "none" }}>
        <div
          style={{
            padding: "32px 24px 24px",
            display: "flex",
            alignItems: "center",
            gap: 12,
            cursor: "pointer",
          }}
        >
          <div
            style={{
              width: 20,
              height: 20,
              borderRadius: "50%",
              background: "var(--accent)",
              boxShadow: "0 0 12px var(--accent-glow)",
              flexShrink: 0,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <div style={{ width: 8, height: 8, borderRadius: "50%", background: "#fff" }} />
          </div>
          <div>
            <div
              style={{
                fontSize: 16,
                fontWeight: 500,
                color: "var(--text-primary)",
                letterSpacing: "-0.02em",
              }}
            >
              Conclave
            </div>
          </div>
        </div>
      </Link>

      {/* Nav */}
      <nav
        style={{
          flex: 1,
          padding: "16px 12px",
          display: "flex",
          flexDirection: "column",
          gap: 4,
          overflowY: "auto",
        }}
      >
        <div
          style={{
            fontSize: 11,
            fontWeight: 500,
            color: "var(--text-tertiary)",
            fontFamily: "var(--font-mono)",
            letterSpacing: "0.1em",
            textTransform: "uppercase",
            padding: "8px 12px",
            marginBottom: 8,
          }}
        >
          System
        </div>

        {NAV_ITEMS.map((item) => {
          const active = isActive(item.href);
          const Icon = item.icon;

          return (
            <Link
              key={item.href}
              href={item.soon ? "#" : item.href}
              className="sidebar-link"
              style={{
                position: "relative",
                display: "flex",
                alignItems: "center",
                gap: 12,
                padding: "8px 12px",
                borderRadius: 6,
                textDecoration: "none",
                color: active ? "var(--text-primary)" : "var(--text-secondary)",
                cursor: item.soon ? "default" : "pointer",
                opacity: item.soon ? 0.5 : 1,
                zIndex: 1,
              }}
            >
              {active && (
                <motion.div
                  layoutId="sidebar-active"
                  style={{
                    position: "absolute",
                    left: 0,
                    top: 0,
                    bottom: 0,
                    right: 0,
                    background: "var(--bg-hover)",
                    borderRadius: 6,
                    zIndex: -1,
                  }}
                  transition={{ type: "spring", stiffness: 300, damping: 30 }}
                />
              )}
              {active && (
                <motion.div
                  layoutId="sidebar-indicator"
                  style={{
                    position: "absolute",
                    left: 0,
                    top: "20%",
                    bottom: "20%",
                    width: 2,
                    background: "var(--accent)",
                    borderRadius: 2,
                  }}
                />
              )}
              
              <Icon
                size={16}
                color={active ? "var(--text-primary)" : "currentColor"}
                strokeWidth={active ? 2 : 1.5}
              />
              <span style={{ fontSize: 14, fontWeight: active ? 500 : 400, flex: 1 }}>
                {item.label}
              </span>
              {item.soon && (
                <span
                  style={{
                    fontSize: 9,
                    fontWeight: 600,
                    color: "var(--text-tertiary)",
                    fontFamily: "var(--font-mono)",
                    border: "1px solid var(--border-subtle)",
                    padding: "2px 6px",
                    borderRadius: 4,
                    textTransform: "uppercase",
                  }}
                >
                  Soon
                </span>
              )}
            </Link>
          );
        })}
      </nav>

      {/* Bottom */}
      <div
        style={{
          padding: "16px 12px 24px",
          display: "flex",
          flexDirection: "column",
          gap: 4,
        }}
      >
        {BOTTOM_ITEMS.map((item) => {
          const active = isActive(item.href);
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              className="sidebar-link"
              style={{
                position: "relative",
                display: "flex",
                alignItems: "center",
                gap: 12,
                padding: "8px 12px",
                borderRadius: 6,
                textDecoration: "none",
                color: active ? "var(--text-primary)" : "var(--text-secondary)",
                cursor: "pointer",
                zIndex: 1,
              }}
            >
              {active && (
                <motion.div
                  layoutId="sidebar-active"
                  style={{
                    position: "absolute",
                    left: 0,
                    top: 0,
                    bottom: 0,
                    right: 0,
                    background: "var(--bg-hover)",
                    borderRadius: 6,
                    zIndex: -1,
                  }}
                  transition={{ type: "spring", stiffness: 300, damping: 30 }}
                />
              )}
              <Icon
                size={16}
                color={active ? "var(--text-primary)" : "currentColor"}
                strokeWidth={active ? 2 : 1.5}
              />
              <span style={{ fontSize: 14, fontWeight: active ? 500 : 400, flex: 1 }}>{item.label}</span>
            </Link>
          );
        })}

        {/* Version pill */}
        <div
          style={{
            marginTop: 16,
            padding: "8px 12px",
            display: "flex",
            alignItems: "center",
            gap: 8,
          }}
        >
          <div
            style={{
              width: 6,
              height: 6,
              borderRadius: "50%",
              background: "var(--accent)",
              flexShrink: 0,
            }}
            className="pulse-dot"
          />
          <span style={{ fontSize: 12, color: "var(--text-tertiary)", fontFamily: "var(--font-mono)" }}>
            Engine Active
          </span>
        </div>
      </div>
    </aside>
  );
}
