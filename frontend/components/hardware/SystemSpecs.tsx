"use client";

import {
  Cpu,
  HardDrive,
  Layers,
  MemoryStick,
  Monitor,
  Zap,
} from "lucide-react";
import type { HardwareScanResponse } from "@/lib/types";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";

interface SystemSpecsProps {
  data: HardwareScanResponse;
}

interface SpecRowProps {
  label: string;
  value: string | number | null | undefined;
  unit?: string;
}

function SpecRow({ label, value, unit }: SpecRowProps) {
  return (
    <div
      style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        padding: "6px 0",
        borderBottom: "1px solid var(--border-subtle)",
      }}
    >
      <span style={{ fontSize: 12, color: "var(--text-tertiary)" }}>{label}</span>
      <span
        style={{
          fontSize: 12,
          fontWeight: 500,
          color: "var(--text-secondary)",
          fontFamily: value !== null && value !== undefined && value !== "N/A"
            ? "var(--font-mono)"
            : "inherit",
        }}
      >
        {value != null ? `${value}${unit ?? ""}` : "—"}
      </span>
    </div>
  );
}

interface SpecGroupProps {
  icon: React.ElementType;
  title: string;
  children: React.ReactNode;
  iconColor?: string;
}

function SpecGroup({ icon: Icon, title, children, iconColor = "var(--accent)" }: SpecGroupProps) {
  return (
    <Card style={{ flex: 1, minWidth: 220 }}>
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 8,
          marginBottom: 14,
          paddingBottom: 10,
          borderBottom: "1px solid var(--border-subtle)",
        }}
      >
        <div
          style={{
            width: 28,
            height: 28,
            borderRadius: 7,
            background: "var(--accent-muted)",
            border: "1px solid var(--border-accent)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <Icon size={13} color={iconColor} strokeWidth={2} />
        </div>
        <span style={{ fontSize: 12, fontWeight: 600, color: "var(--text-primary)" }}>
          {title}
        </span>
      </div>
      <div>{children}</div>
    </Card>
  );
}

export function SystemSpecs({ data }: SystemSpecsProps) {
  const { cpu, gpu, memory, disk, ollama } = data;

  return (
    <div className="stagger" style={{ display: "flex", flexWrap: "wrap", gap: 12 }}>
      {/* CPU */}
      <SpecGroup icon={Cpu} title="Processor">
        <SpecRow label="Name" value={cpu.name?.split("(R)").join("®").split("(TM)").join("™") ?? "Unknown"} />
        <SpecRow label="Physical Cores" value={cpu.cores_physical} />
        <SpecRow label="Logical Cores" value={cpu.cores_logical} />
        <SpecRow label="Frequency" value={cpu.frequency_mhz?.toFixed(0)} unit=" MHz" />
        <SpecRow label="Usage" value={cpu.usage_percent?.toFixed(1)} unit="%" />
      </SpecGroup>

      {/* Memory */}
      <SpecGroup icon={MemoryStick} title="Memory (RAM)" iconColor="var(--info)">
        <SpecRow label="Total" value={memory.total_gb?.toFixed(1)} unit=" GB" />
        <SpecRow label="Available" value={memory.available_gb?.toFixed(1)} unit=" GB" />
        <SpecRow
          label="Used"
          value={
            memory.total_gb && memory.available_gb
              ? (memory.total_gb - memory.available_gb).toFixed(1)
              : null
          }
          unit=" GB"
        />
        <SpecRow label="Usage" value={memory.usage_percent?.toFixed(1)} unit="%" />
      </SpecGroup>

      {/* GPU */}
      <SpecGroup
        icon={Monitor}
        title="Graphics (GPU)"
        iconColor={gpu.available ? "var(--success)" : "var(--text-tertiary)"}
      >
        {gpu.available ? (
          <>
            <SpecRow label="Name" value={gpu.name} />
            <SpecRow label="VRAM Total" value={gpu.vram_total_gb?.toFixed(1)} unit=" GB" />
            <SpecRow label="VRAM Free" value={gpu.vram_free_gb?.toFixed(1)} unit=" GB" />
            <SpecRow label="CUDA" value={gpu.cuda_available ? "Available" : "Not available"} />
            <SpecRow label="CUDA Version" value={gpu.cuda_version} />
            <SpecRow label="Device Count" value={gpu.cuda_device_count} />
          </>
        ) : (
          <div
            style={{
              padding: "16px 0",
              textAlign: "center",
              color: "var(--text-tertiary)",
              fontSize: 12,
            }}
          >
            No dedicated GPU detected.
            <br />
            Running on CPU only.
          </div>
        )}
      </SpecGroup>

      {/* Disk */}
      <SpecGroup icon={HardDrive} title="Storage" iconColor="var(--warning)">
        <SpecRow label="Total" value={disk.total_gb?.toFixed(1)} unit=" GB" />
        <SpecRow label="Free" value={disk.free_gb?.toFixed(1)} unit=" GB" />
        <SpecRow
          label="Used"
          value={
            disk.total_gb && disk.free_gb
              ? (disk.total_gb - disk.free_gb).toFixed(1)
              : null
          }
          unit=" GB"
        />
        <SpecRow
          label="Usage"
          value={
            disk.total_gb && disk.free_gb
              ? (((disk.total_gb - disk.free_gb) / disk.total_gb) * 100).toFixed(1)
              : null
          }
          unit="%"
        />
      </SpecGroup>

      {/* Ollama */}
      <SpecGroup icon={Zap} title="Ollama Runtime" iconColor="var(--accent)">
        <div style={{ marginBottom: 10, display: "flex", gap: 6 }}>
          <Badge
            label={ollama.installed ? "Installed" : "Not Installed"}
            variant={ollama.installed ? "success" : "danger"}
            dot={ollama.installed}
          />
          <Badge
            label={ollama.running ? "Running" : "Stopped"}
            variant={ollama.running ? "success" : "warning"}
            dot={ollama.running}
          />
        </div>
        <SpecRow label="Version" value={ollama.version ?? "—"} />
        <SpecRow label="Models Loaded" value={ollama.models_count} />
        {!ollama.installed && (
          <div
            style={{
              marginTop: 10,
              padding: "8px 10px",
              borderRadius: 7,
              background: "var(--warning-muted)",
              border: "1px solid rgba(245,158,11,0.2)",
              fontSize: 11,
              color: "var(--warning)",
              lineHeight: 1.5,
            }}
          >
            Install Ollama to enable local AI model execution.
          </div>
        )}
      </SpecGroup>

      {/* System */}
      <SpecGroup icon={Layers} title="System" iconColor="var(--text-secondary)">
        <SpecRow label="OS" value={data.os_name} />
        <SpecRow label="Version" value={data.os_version?.slice(0, 24)} />
        <SpecRow label="Architecture" value={data.os_architecture} />
        <SpecRow label="Hostname" value={data.hostname} />
        <SpecRow label="Python" value={data.python_version} />
      </SpecGroup>
    </div>
  );
}
