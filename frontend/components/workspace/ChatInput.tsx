"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { Send, ChevronDown } from "lucide-react";
import type { OllamaModel } from "@/lib/types";
import { modelsApi, isSuccess } from "@/lib/api";

interface Props {
  onSend: (message: string, model?: string) => void;
  disabled?: boolean;
}

export function ChatInput({ onSend, disabled }: Props) {
  const [value, setValue] = useState("");
  const [models, setModels] = useState<OllamaModel[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>("");
  const [showModelPicker, setShowModelPicker] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const pickerRef = useRef<HTMLDivElement>(null);

  // Auto-resize textarea
  useEffect(() => {
    const ta = textareaRef.current;
    if (!ta) return;
    ta.style.height = "auto";
    ta.style.height = Math.min(ta.scrollHeight, 200) + "px";
  }, [value]);

  // Fetch installed models for the selector
  useEffect(() => {
    modelsApi.getInstalled().then((res) => {
      if (isSuccess(res) && res.data.length > 0) {
        setModels(res.data);
        setSelectedModel(res.data[0].name);
      }
    });
  }, []);

  // Close model picker on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (pickerRef.current && !pickerRef.current.contains(e.target as Node)) {
        setShowModelPicker(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const handleSubmit = useCallback(() => {
    const trimmed = value.trim();
    if (!trimmed || disabled) return;
    onSend(trimmed, selectedModel || undefined);
    setValue("");
    // Reset height
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
    }
  }, [value, disabled, onSend, selectedModel]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div style={{
      padding: "12px 20px 16px",
      borderTop: "1px solid var(--border-subtle)",
      background: "var(--bg-surface)",
    }}>
      <div style={{
        display: "flex",
        alignItems: "flex-end",
        gap: 8,
        background: "var(--bg-base)",
        border: "1px solid var(--border-default)",
        boxShadow: "0 2px 12px rgba(0,0,0,0.03)",
        borderRadius: 12,
        padding: "8px 12px",
        transition: "border-color 0.2s, box-shadow 0.2s",
      }}>
        {/* Model selector */}
        <div ref={pickerRef} style={{ position: "relative", flexShrink: 0 }}>
          <button
            onClick={() => setShowModelPicker(!showModelPicker)}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 4,
              background: "var(--bg-surface)",
              border: "1px solid var(--border-default)",
              borderRadius: 6,
              padding: "4px 8px",
              color: "var(--text-secondary)",
              fontSize: 11,
              fontFamily: "var(--font-mono)",
              cursor: "pointer",
              whiteSpace: "nowrap",
            }}
          >
            {selectedModel ? selectedModel.split(":")[0] : "No model"}
            <ChevronDown size={10} />
          </button>

          {showModelPicker && models.length > 0 && (
            <div style={{
              position: "absolute",
              bottom: "100%",
              left: 0,
              marginBottom: 4,
              background: "var(--bg-surface)",
              border: "1px solid var(--border-default)",
              borderRadius: 8,
              padding: 4,
              minWidth: 180,
              boxShadow: "0 8px 32px rgba(0,0,0,0.08)",
              zIndex: 50,
            }}>
              {models.map((m) => (
                <button
                  key={m.name}
                  onClick={() => {
                    setSelectedModel(m.name);
                    setShowModelPicker(false);
                  }}
                  style={{
                    display: "block",
                    width: "100%",
                    textAlign: "left",
                    padding: "6px 10px",
                    borderRadius: 5,
                    border: "none",
                    background: m.name === selectedModel ? "var(--accent-muted)" : "transparent",
                    color: m.name === selectedModel ? "var(--text-accent)" : "var(--text-secondary)",
                    fontSize: 12,
                    fontFamily: "var(--font-mono)",
                    cursor: "pointer",
                  }}
                >
                  {m.name}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Textarea */}
        <textarea
          ref={textareaRef}
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask the Council anything..."
          disabled={disabled}
          rows={1}
          style={{
            flex: 1,
            background: "transparent",
            border: "none",
            outline: "none",
            color: "var(--text-primary)",
            fontSize: 14,
            fontFamily: "inherit",
            lineHeight: 1.5,
            resize: "none",
            minHeight: 24,
            maxHeight: 200,
            padding: "2px 0",
          }}
        />

        {/* Send button */}
        <button
          onClick={handleSubmit}
          disabled={!value.trim() || disabled}
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            width: 32,
            height: 32,
            borderRadius: 8,
            border: "none",
            background: value.trim() && !disabled
              ? "var(--accent)"
              : "var(--bg-surface)",
            color: value.trim() && !disabled
              ? "white"
              : "var(--text-tertiary)",
            cursor: value.trim() && !disabled ? "pointer" : "default",
            transition: "all 0.15s",
            flexShrink: 0,
          }}
        >
          <Send size={14} />
        </button>
      </div>

      <div style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        marginTop: 6,
        padding: "0 4px",
      }}>
        <span style={{ fontSize: 10, color: "var(--text-tertiary)" }}>
          Enter to send · Shift+Enter for new line
        </span>
        <span style={{ fontSize: 10, color: "var(--text-tertiary)" }}>
          Powered by Conclave Council
        </span>
      </div>
    </div>
  );
}
