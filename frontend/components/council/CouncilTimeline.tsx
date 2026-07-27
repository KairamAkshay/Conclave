"use client";

import { CheckCircle, Circle, Clock, Activity, Cpu, Shield, Zap, Users, Search, BrainCircuit, Flag, Gavel } from "lucide-react";
import type { TimelineEvent } from "@/lib/types";
import { motion, AnimatePresence } from "framer-motion";
import { useEffect, useState } from "react";

interface Props {
  events: TimelineEvent[];
  isComplete: boolean;
}

const STAGE_ICONS: Record<string, React.ElementType> = {
  decision_start: Activity,
  token_economy_start: Zap,
  architect_start: BrainCircuit,
  plan_start: Search,
  experts_start: Users,
  da_start: Shield,
  judge_start: Gavel,
  guardian_start: Flag,
  synthesizer_start: CheckCircle,
  complete: CheckCircle,
  error: Circle,
};

export function CouncilTimeline({ events, isComplete }: Props) {
  const [visibleEvents, setVisibleEvents] = useState<TimelineEvent[]>([]);

  useEffect(() => {
    // Reveal events smoothly
    if (events.length > visibleEvents.length) {
      const timer = setTimeout(() => {
        setVisibleEvents(events.slice(0, visibleEvents.length + 1));
      }, 100);
      return () => clearTimeout(timer);
    }
  }, [events, visibleEvents]);

  // Use visibleEvents for rendering if we want a stagger effect, or just events for immediate
  const renderEvents = events;

  return (
    <div
      style={{
        background: "var(--bg-elevated)",
        border: "1px solid var(--border-default)",
        borderRadius: 12,
        padding: "20px 24px",
        overflow: "hidden",
      }}
    >
      <div style={{ fontSize: 12, fontWeight: 600, color: "var(--text-primary)", marginBottom: 20 }}>
        Deliberation Timeline
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 16, position: "relative" }}>
        {/* Track line */}
        <div className="timeline-line">
            <div 
              className="timeline-line-progress" 
              style={{ 
                height: isComplete ? '100%' : `${(renderEvents.length / (renderEvents.length + 1)) * 100}%`,
                opacity: isComplete ? 0.3 : 1
              }} 
            />
        </div>

        <AnimatePresence>
          {renderEvents.map((ev, i) => {
            const isLast = i === renderEvents.length - 1;
            const isError = ev.stage === "error";
            const isFinished = !isLast || isComplete;
            const isActive = isLast && !isComplete && !isError;
            
            let nodeClass = "timeline-node";
            if (isActive) nodeClass += " timeline-node-active pulse-dot";
            else if (isError) nodeClass += " timeline-node-error";
            else if (isFinished) nodeClass += " timeline-node-finished";

            const Icon = STAGE_ICONS[ev.stage] || Circle;

            return (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3 }}
                style={{ display: "flex", gap: 16, position: "relative", zIndex: 1 }}
              >
                <div
                  className={nodeClass}
                  style={{
                    width: 20,
                    height: 20,
                    borderRadius: "50%",
                    background: "var(--bg-elevated)",
                    border: `2px solid var(--border-strong)`,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    flexShrink: 0,
                    marginTop: 2,
                  }}
                >
                  {isError ? (
                    <div style={{ width: 6, height: 6, borderRadius: "50%", background: "var(--danger)" }} />
                  ) : isActive ? (
                    <div style={{ width: 6, height: 6, borderRadius: "50%", background: "var(--accent)" }} />
                  ) : (
                    <CheckCircle size={12} color="var(--success)" strokeWidth={3} />
                  )}
                </div>

                <div style={{ flex: 1, paddingBottom: isLast ? 0 : 8, transition: "opacity 0.3s", opacity: isFinished && !isActive && !isError ? 0.6 : 1 }}>
                  <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 2 }}>
                    <div style={{ fontSize: 13, fontWeight: 500, color: isError ? "var(--danger)" : isActive ? "var(--accent)" : "var(--text-primary)", transition: "color 0.3s" }}>
                      {ev.summary}
                    </div>
                    {ev.duration_ms > 0 && (
                      <div style={{ display: "flex", alignItems: "center", gap: 4, color: "var(--text-tertiary)" }}>
                        <Clock size={11} />
                        <span style={{ fontSize: 11, fontFamily: "var(--font-mono)" }}>
                          {(ev.duration_ms / 1000).toFixed(1)}s
                        </span>
                      </div>
                    )}
                  </div>
                  <div style={{ fontSize: 11, color: "var(--text-tertiary)", textTransform: "uppercase", letterSpacing: "0.05em", display: "flex", alignItems: "center", gap: 6 }}>
                    <Icon size={10} />
                    {ev.stage.replace(/_/g, " ")}
                  </div>
                </div>
              </motion.div>
            );
          })}
        </AnimatePresence>
      </div>
    </div>
  );
}
