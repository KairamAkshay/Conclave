"use client";

import { useMemo } from "react";
import { Copy, Check, Zap, Clock } from "lucide-react";
import { useState } from "react";
import type { ChatMessage as ChatMessageType } from "@/lib/types";

interface Props {
  message: ChatMessageType;
}

/** Simple markdown-to-JSX renderer for code blocks and inline formatting. */
function renderMarkdown(text: string): React.ReactNode[] {
  const nodes: React.ReactNode[] = [];
  const lines = text.split("\n");
  let i = 0;

  while (i < lines.length) {
    // Fenced code block
    if (lines[i].startsWith("```")) {
      const lang = lines[i].slice(3).trim();
      const codeLines: string[] = [];
      i++;
      while (i < lines.length && !lines[i].startsWith("```")) {
        codeLines.push(lines[i]);
        i++;
      }
      i++; // skip closing ```
      nodes.push(
        <CodeBlock key={`code-${nodes.length}`} code={codeLines.join("\n")} language={lang} />
      );
      continue;
    }

    // Heading
    if (lines[i].startsWith("### ")) {
      nodes.push(
        <h4 key={`h-${i}`} style={{ fontSize: 14, fontWeight: 600, color: "var(--text-primary)", margin: "16px 0 6px" }}>
          {lines[i].slice(4)}
        </h4>
      );
      i++;
      continue;
    }
    if (lines[i].startsWith("## ")) {
      nodes.push(
        <h3 key={`h-${i}`} style={{ fontSize: 15, fontWeight: 600, color: "var(--text-primary)", margin: "18px 0 6px" }}>
          {lines[i].slice(3)}
        </h3>
      );
      i++;
      continue;
    }
    if (lines[i].startsWith("# ")) {
      nodes.push(
        <h2 key={`h-${i}`} style={{ fontSize: 16, fontWeight: 700, color: "var(--text-primary)", margin: "20px 0 8px" }}>
          {lines[i].slice(2)}
        </h2>
      );
      i++;
      continue;
    }

    // Bullet list item
    if (lines[i].match(/^[\-\*]\s/)) {
      nodes.push(
        <div key={`li-${i}`} style={{ display: "flex", gap: 8, marginBottom: 2 }}>
          <span style={{ color: "var(--text-tertiary)", flexShrink: 0 }}>•</span>
          <span>{renderInline(lines[i].slice(2))}</span>
        </div>
      );
      i++;
      continue;
    }

    // Empty line → spacing
    if (lines[i].trim() === "") {
      nodes.push(<div key={`br-${i}`} style={{ height: 8 }} />);
      i++;
      continue;
    }

    // Regular paragraph
    nodes.push(
      <p key={`p-${i}`} style={{ margin: "0 0 4px", lineHeight: 1.65 }}>
        {renderInline(lines[i])}
      </p>
    );
    i++;
  }

  return nodes;
}

/** Render inline formatting: **bold**, `code`, *italic* */
function renderInline(text: string): React.ReactNode[] {
  const parts: React.ReactNode[] = [];
  // Match **bold**, `code`, *italic*
  const regex = /(\*\*(.+?)\*\*)|(`(.+?)`)|(\*(.+?)\*)/g;
  let lastIndex = 0;
  let match;

  while ((match = regex.exec(text)) !== null) {
    if (match.index > lastIndex) {
      parts.push(text.slice(lastIndex, match.index));
    }

    if (match[1]) {
      // Bold
      parts.push(<strong key={`b-${match.index}`} style={{ fontWeight: 600, color: "var(--text-primary)" }}>{match[2]}</strong>);
    } else if (match[3]) {
      // Inline code
      parts.push(
        <code key={`c-${match.index}`} style={{
          fontFamily: "var(--font-mono)",
          fontSize: "0.88em",
          background: "var(--bg-overlay)",
          padding: "1px 5px",
          borderRadius: 4,
          color: "var(--text-accent)",
        }}>{match[4]}</code>
      );
    } else if (match[5]) {
      // Italic
      parts.push(<em key={`i-${match.index}`}>{match[6]}</em>);
    }
    lastIndex = match.index + match[0].length;
  }

  if (lastIndex < text.length) {
    parts.push(text.slice(lastIndex));
  }

  return parts.length > 0 ? parts : [text];
}

function CodeBlock({ code, language }: { code: string; language: string }) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div style={{
      background: "#0c0d14",
      border: "1px solid var(--border-subtle)",
      borderRadius: 8,
      margin: "8px 0",
      overflow: "hidden",
    }}>
      {/* Header */}
      <div style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        padding: "6px 12px",
        background: "var(--bg-surface)",
        borderBottom: "1px solid var(--border-subtle)",
      }}>
        <span style={{ fontSize: 11, color: "var(--text-tertiary)", fontFamily: "var(--font-mono)" }}>
          {language || "plaintext"}
        </span>
        <button
          onClick={handleCopy}
          style={{
            display: "flex", alignItems: "center", gap: 4,
            background: "none", border: "none",
            color: copied ? "var(--success)" : "var(--text-tertiary)",
            cursor: "pointer", fontSize: 11,
            padding: "2px 6px", borderRadius: 4,
          }}
        >
          {copied ? <Check size={12} /> : <Copy size={12} />}
          {copied ? "Copied" : "Copy"}
        </button>
      </div>
      {/* Code */}
      <pre style={{
        padding: "12px 16px",
        margin: 0,
        overflow: "auto",
        fontFamily: "var(--font-mono)",
        fontSize: 13,
        lineHeight: 1.5,
        color: "var(--text-primary)",
      }}>
        <code>{code}</code>
      </pre>
    </div>
  );
}

export function ChatMessage({ message }: Props) {
  const isUser = message.role === "user";
  const content = useMemo(() => renderMarkdown(message.content), [message.content]);

  return (
    <div
      className="fade-in-up"
      style={{
        display: "flex",
        flexDirection: "column",
        gap: 6,
        padding: "16px 0",
        borderBottom: "1px solid var(--border-subtle)",
      }}
    >
      {/* Role label */}
      <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
        <div style={{
          width: 24,
          height: 24,
          borderRadius: 6,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          background: isUser
            ? "var(--bg-surface)"
            : "var(--accent-muted)",
          border: isUser ? "1px solid var(--border-default)" : "1px solid var(--border-accent)",
          flexShrink: 0,
        }}>
          {isUser ? (
            <span style={{ fontSize: 11, fontWeight: 500, fontFamily: "var(--font-mono)", color: "var(--text-secondary)" }}>U</span>
          ) : (
            <Zap size={12} color="var(--accent)" strokeWidth={2} />
          )}
        </div>
        <span style={{
          fontSize: 12,
          fontWeight: 600,
          color: "var(--text-primary)",
          letterSpacing: "0.05em",
          textTransform: "uppercase",
          fontFamily: "var(--font-mono)",
        }}>
          {isUser ? "User" : "Council"}
        </span>

        {/* Metadata badges for assistant messages */}
        {!isUser && message.model_used && (
          <span style={{
            fontSize: 10,
            color: "var(--text-tertiary)",
            background: "var(--bg-overlay)",
            padding: "1px 6px",
            borderRadius: 4,
            fontFamily: "var(--font-mono)",
          }}>
            {message.model_used}
          </span>
        )}
        {!isUser && message.confidence !== undefined && message.confidence > 0 && (
          <span style={{
            fontSize: 10,
            color: message.confidence >= 0.7 ? "var(--success)" : "var(--warning)",
            background: message.confidence >= 0.7 ? "var(--success-muted)" : "var(--warning-muted)",
            padding: "1px 6px",
            borderRadius: 4,
          }}>
            {Math.round(message.confidence * 100)}% confident
          </span>
        )}
        {!isUser && message.duration_ms !== undefined && (
          <span style={{
            fontSize: 10,
            color: "var(--text-tertiary)",
            display: "flex",
            alignItems: "center",
            gap: 3,
          }}>
            <Clock size={9} />
            {(message.duration_ms / 1000).toFixed(1)}s
          </span>
        )}
      </div>

      {/* Content */}
      <div style={{
        paddingLeft: 30,
        fontSize: 14,
        color: isUser ? "var(--text-primary)" : "var(--text-secondary)",
        lineHeight: 1.65,
      }}>
        {content}
      </div>

      {/* Expert attribution */}
      {!isUser && message.experts_used && message.experts_used.length > 0 && (
        <div style={{
          paddingLeft: 30,
          display: "flex",
          gap: 4,
          flexWrap: "wrap",
          marginTop: 4,
        }}>
          {message.experts_used.map((expert) => (
            <span key={expert} style={{
              fontSize: 10,
              color: "var(--text-tertiary)",
              background: "var(--accent-muted)",
              border: "1px solid var(--border-accent)",
              padding: "1px 7px",
              borderRadius: 4,
            }}>
              {expert}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
