"use client";

import { Plus, Trash2, MessageSquare } from "lucide-react";
import type { Conversation } from "@/lib/types";

interface Props {
  conversations: Conversation[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
}

export function ConversationSidebar({
  conversations,
  activeId,
  onSelect,
  onNew,
  onDelete,
}: Props) {
  return (
    <div style={{
      width: 260,
      minWidth: 260,
      borderRight: "1px solid var(--border-subtle)",
      display: "flex",
      flexDirection: "column",
      background: "var(--bg-surface)",
      height: "100%",
    }}>
      {/* Header */}
      <div style={{ padding: "16px", borderBottom: "1px solid var(--border-subtle)" }}>
        <button
          onClick={onNew}
          className="card-hover"
          style={{
            width: "100%",
            display: "flex",
            alignItems: "center",
            gap: 8,
            padding: "8px 12px",
            background: "var(--bg-base)",
            border: "1px solid var(--border-default)",
            borderRadius: 6,
            color: "var(--text-primary)",
            fontWeight: 500,
            cursor: "pointer",
            outline: "none",
          }}
        >
          <Plus size={16} color="var(--text-secondary)" />
          <span style={{ fontSize: 13 }}>New Session</span>
        </button>
      </div>

      {/* List */}
      <div style={{
        flex: 1,
        overflowY: "auto",
        padding: "6px",
      }}>
        {conversations.length === 0 && (
          <div style={{
            textAlign: "center",
            padding: "32px 12px",
            color: "var(--text-tertiary)",
            fontSize: 12,
          }}>
            No conversations yet.
            <br />
            Start one below.
          </div>
        )}

        {conversations.map((convo) => {
          const isActive = convo.id === activeId;
          return (
            <div
              key={convo.id}
              onClick={() => onSelect(convo.id)}
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "8px 12px",
                borderRadius: 6,
                cursor: "pointer",
                background: isActive ? "var(--bg-base)" : "transparent",
                border: isActive ? "1px solid var(--border-default)" : "1px solid transparent",
                boxShadow: isActive ? "0 2px 8px rgba(0,0,0,0.02)" : "none",
                marginBottom: 2,
              }}
            >
              <div style={{ display: "flex", alignItems: "center", gap: 8, overflow: "hidden" }}>
                <MessageSquare size={14} color={isActive ? "var(--text-primary)" : "var(--text-tertiary)"} />
                <span style={{
                  fontSize: 13,
                  color: isActive ? "var(--text-primary)" : "var(--text-secondary)",
                  fontWeight: isActive ? 500 : 400,
                  whiteSpace: "nowrap",
                  overflow: "hidden",
                  textOverflow: "ellipsis",
                }}>
                  {convo.title}
                </span>
              </div>
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  onDelete(convo.id);
                }}
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  width: 20,
                  height: 20,
                  borderRadius: 4,
                  border: "none",
                  background: "transparent",
                  color: "var(--text-tertiary)",
                  cursor: "pointer",
                  opacity: 0.5,
                  flexShrink: 0,
                  transition: "opacity 0.1s",
                }}
                onMouseEnter={(e) => (e.currentTarget.style.opacity = "1")}
                onMouseLeave={(e) => (e.currentTarget.style.opacity = "0.5")}
              >
                <Trash2 size={11} />
              </button>
            </div>
          );
        })}
      </div>
    </div>
  );
}
