"use client";

import { useState, useEffect, useRef, useCallback } from "react";
import { Zap } from "lucide-react";
import type { ChatMessage as ChatMessageType, Conversation } from "@/lib/types";
import { chatApi } from "@/lib/api";
import { ChatMessage } from "@/components/workspace/ChatMessage";
import { ChatInput } from "@/components/workspace/ChatInput";
import { ConversationSidebar } from "@/components/workspace/ConversationSidebar";

const STORAGE_KEY = "conclave_conversations";

function generateId(): string {
  return Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
}

function loadConversations(): Conversation[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : [];
  } catch {
    return [];
  }
}

function saveConversations(convos: Conversation[]): void {
  if (typeof window === "undefined") return;
  localStorage.setItem(STORAGE_KEY, JSON.stringify(convos));
}

/** Generate a short title from the first user message */
function autoTitle(msg: string): string {
  const cleaned = msg.replace(/\n/g, " ").trim();
  if (cleaned.length <= 40) return cleaned;
  return cleaned.slice(0, 40) + "…";
}

// ── Deliberation Status Indicator ────────────────────────────────────────────

function ThinkingIndicator({ stage, message }: { stage: string; message: string }) {
  const stageLabels: Record<string, string> = {
    init: "Initializing",
    planning: "Planning",
    experts: "Experts Working",
    critique: "Devil's Advocate",
    judging: "Judge Synthesizing",
  };

  return (
    <div className="fade-in-up" style={{
      display: "flex",
      flexDirection: "column",
      gap: 12,
      padding: "24px 0",
      borderBottom: "1px solid var(--border-subtle)",
    }}>
      <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
        <div style={{
          width: 24,
          height: 24,
          borderRadius: 6,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          background: "var(--accent-muted)",
          border: "1px solid var(--border-accent)",
          flexShrink: 0,
        }}>
          <Zap size={12} color="var(--accent)" strokeWidth={2} />
        </div>
        <span style={{
          fontSize: 12,
          fontWeight: 600,
          color: "var(--text-primary)",
          letterSpacing: "0.05em",
          textTransform: "uppercase",
          fontFamily: "var(--font-mono)",
        }}>
          Council Active
        </span>
        <span style={{
          fontSize: 10,
          color: "var(--accent-hover)",
          background: "var(--accent-muted)",
          padding: "2px 8px",
          borderRadius: 4,
          fontWeight: 500,
          fontFamily: "var(--font-mono)",
          letterSpacing: "0.05em",
        }}>
          {stageLabels[stage] || stage}
        </span>
      </div>

      <div style={{ paddingLeft: 36, display: "flex", alignItems: "center", gap: 12 }}>
        {/* Animated dots */}
        <div style={{ display: "flex", gap: 6 }}>
          {[0, 1, 2].map((i) => (
            <div
              key={i}
              style={{
                width: 6,
                height: 6,
                borderRadius: "50%",
                background: "var(--accent)",
                animation: `pulse-dot 1.4s ease-in-out ${i * 0.2}s infinite`,
              }}
            />
          ))}
        </div>
        <span style={{ fontSize: 13, color: "var(--text-secondary)" }}>
          {message}
        </span>
      </div>
    </div>
  );
}

// ── Empty State ──────────────────────────────────────────────────────────────

function EmptyState() {
  return (
    <div style={{
      flex: 1,
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      gap: 16,
      color: "var(--text-tertiary)",
      padding: 40,
    }}>
      <div style={{
        width: 48,
        height: 48,
        borderRadius: "50%",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        position: "relative",
      }}>
        <div style={{ width: 12, height: 12, borderRadius: "50%", background: "var(--accent)" }} className="pulse-dot" />
      </div>
      <div style={{ textAlign: "center", marginTop: 8 }}>
        <h2 style={{
          fontSize: 18,
          fontWeight: 300,
          color: "var(--text-primary)",
          margin: "0 0 12px",
          letterSpacing: "-0.02em",
        }}>
          Awaiting Instructions
        </h2>
        <p style={{ fontSize: 14, margin: 0, maxWidth: 360, lineHeight: 1.6, color: "var(--text-secondary)" }}>
          Every query is deliberated by a council of specialized AI experts.
        </p>
      </div>
      <div style={{
        display: "flex",
        gap: 12,
        flexWrap: "wrap",
        justifyContent: "center",
        marginTop: 16,
      }}>
        {["Write a Python web scraper", "Explain quantum computing", "Review this architecture"].map((prompt) => (
          <div key={prompt} className="card-hover" style={{
            fontSize: 12,
            color: "var(--text-secondary)",
            background: "var(--bg-surface)",
            border: "1px solid var(--border-default)",
            padding: "8px 16px",
            borderRadius: 8,
            cursor: "pointer",
          }}>
            {prompt}
          </div>
        ))}
      </div>
    </div>
  );
}

// ── Main Page ────────────────────────────────────────────────────────────────

export default function WorkspacePage() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeConvoId, setActiveConvoId] = useState<string | null>(null);
  const [isStreaming, setIsStreaming] = useState(false);
  const [thinkingStage, setThinkingStage] = useState("");
  const [thinkingMessage, setThinkingMessage] = useState("");
  const [streamError, setStreamError] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const abortRef = useRef<AbortController | null>(null);

  // Load from localStorage on mount
  useEffect(() => {
    const loaded = loadConversations();
    setConversations(loaded);
    if (loaded.length > 0) {
      setActiveConvoId(loaded[0].id);
    }
  }, []);

  // Persist to localStorage on change
  useEffect(() => {
    if (conversations.length > 0 || typeof window !== "undefined") {
      saveConversations(conversations);
    }
  }, [conversations]);

  // Scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [conversations, isStreaming, thinkingMessage]);

  const activeConvo = conversations.find((c) => c.id === activeConvoId) ?? null;

  const updateConversation = useCallback((id: string, updater: (c: Conversation) => Conversation) => {
    setConversations((prev) =>
      prev.map((c) => (c.id === id ? updater(c) : c))
    );
  }, []);

  const handleNewConversation = useCallback(() => {
    const newConvo: Conversation = {
      id: generateId(),
      title: "New conversation",
      messages: [],
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
    setConversations((prev) => [newConvo, ...prev]);
    setActiveConvoId(newConvo.id);
    setStreamError(null);
  }, []);

  const handleDeleteConversation = useCallback((id: string) => {
    setConversations((prev) => {
      const next = prev.filter((c) => c.id !== id);
      if (activeConvoId === id) {
        setActiveConvoId(next.length > 0 ? next[0].id : null);
      }
      return next;
    });
  }, [activeConvoId]);

  const handleSend = useCallback((message: string, model?: string) => {
    setStreamError(null);

    // Create conversation if none active
    let convoId = activeConvoId;
    if (!convoId) {
      const newConvo: Conversation = {
        id: generateId(),
        title: autoTitle(message),
        messages: [],
        created_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      };
      setConversations((prev) => [newConvo, ...prev]);
      convoId = newConvo.id;
      setActiveConvoId(convoId);
    }

    // Add user message
    const userMsg: ChatMessageType = {
      id: generateId(),
      role: "user",
      content: message,
      timestamp: new Date().toISOString(),
    };

    const currentConvoId = convoId;

    updateConversation(currentConvoId, (c) => ({
      ...c,
      title: c.messages.length === 0 ? autoTitle(message) : c.title,
      messages: [...c.messages, userMsg],
      updated_at: new Date().toISOString(),
    }));

    // Start streaming
    setIsStreaming(true);
    setThinkingStage("init");
    setThinkingMessage("Connecting to local AI runtime...");

    abortRef.current = chatApi.streamChat(
      message,
      // onEvent
      (event) => {
        if (event.type === "status") {
          setThinkingStage((event.data.stage as string) || "");
          setThinkingMessage((event.data.message as string) || "");
        } else if (event.type === "answer") {
          const assistantMsg: ChatMessageType = {
            id: generateId(),
            role: "assistant",
            content: (event.data.content as string) || "",
            timestamp: new Date().toISOString(),
            model_used: event.data.model_used as string | undefined,
            confidence: event.data.confidence as number | undefined,
            experts_used: event.data.experts_used as string[] | undefined,
            duration_ms: event.data.duration_ms as number | undefined,
          };

          updateConversation(currentConvoId, (c) => ({
            ...c,
            messages: [...c.messages, assistantMsg],
            updated_at: new Date().toISOString(),
          }));
        } else if (event.type === "error") {
          setStreamError((event.data.message as string) || "Unknown error");
        }
      },
      // onDone
      () => {
        setIsStreaming(false);
        setThinkingStage("");
        setThinkingMessage("");
      },
      // onError
      (err) => {
        setIsStreaming(false);
        setStreamError(err);
        setThinkingStage("");
        setThinkingMessage("");
      },
      model,
      currentConvoId,
    );
  }, [activeConvoId, updateConversation]);

  return (
    <div style={{
      display: "flex",
      height: "100%",
      overflow: "hidden",
    }}>
      {/* Conversation Sidebar */}
      <ConversationSidebar
        conversations={conversations}
        activeId={activeConvoId}
        onSelect={(id) => { setActiveConvoId(id); setStreamError(null); }}
        onNew={handleNewConversation}
        onDelete={handleDeleteConversation}
      />

      {/* Main Chat Area */}
      <div style={{
        flex: 1,
        display: "flex",
        flexDirection: "column",
        overflow: "hidden",
        background: "var(--bg-base)",
      }}>
        {/* Messages */}
        <div style={{
          flex: 1,
          overflowY: "auto",
          padding: "0 24px",
        }}>
          {!activeConvo || activeConvo.messages.length === 0 ? (
            <EmptyState />
          ) : (
            <div style={{ maxWidth: 780, margin: "0 auto" }}>
              {activeConvo.messages.map((msg) => (
                <ChatMessage key={msg.id} message={msg} />
              ))}

              {/* Thinking indicator while streaming */}
              {isStreaming && thinkingStage && (
                <ThinkingIndicator stage={thinkingStage} message={thinkingMessage} />
              )}

              {/* Error display */}
              {streamError && (
                <div className="fade-in-up" style={{
                  padding: "12px 16px",
                  margin: "12px 0",
                  background: "var(--danger-muted)",
                  border: "1px solid rgba(239,68,68,0.3)",
                  borderRadius: 8,
                  color: "var(--danger)",
                  fontSize: 13,
                }}>
                  {streamError}
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        {/* Input */}
        <div style={{ maxWidth: 780, margin: "0 auto", width: "100%" }}>
          <ChatInput onSend={handleSend} disabled={isStreaming} />
        </div>
      </div>
    </div>
  );
}
