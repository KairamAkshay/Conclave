interface BadgeProps {
  label: string;
  variant?: "default" | "success" | "warning" | "danger" | "accent" | "info";
  size?: "sm" | "md";
  dot?: boolean;
}

const VARIANT_STYLES = {
  default: {
    color: "var(--text-secondary)",
    background: "var(--bg-overlay)",
    border: "1px solid var(--border-default)",
    dotColor: "var(--text-tertiary)",
  },
  success: {
    color: "var(--success)",
    background: "var(--success-muted)",
    border: "1px solid rgba(34,197,94,0.2)",
    dotColor: "var(--success)",
  },
  warning: {
    color: "var(--warning)",
    background: "var(--warning-muted)",
    border: "1px solid rgba(245,158,11,0.2)",
    dotColor: "var(--warning)",
  },
  danger: {
    color: "var(--danger)",
    background: "var(--danger-muted)",
    border: "1px solid rgba(239,68,68,0.2)",
    dotColor: "var(--danger)",
  },
  accent: {
    color: "var(--text-accent)",
    background: "var(--accent-muted)",
    border: "1px solid var(--border-accent)",
    dotColor: "var(--accent)",
  },
  info: {
    color: "var(--info)",
    background: "var(--info-muted)",
    border: "1px solid rgba(56,189,248,0.2)",
    dotColor: "var(--info)",
  },
};

export function Badge({ label, variant = "default", size = "sm", dot = false }: BadgeProps) {
  const styles = VARIANT_STYLES[variant];
  const isSmall = size === "sm";

  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: 5,
        padding: isSmall ? "2px 7px" : "3px 10px",
        borderRadius: 999,
        fontSize: isSmall ? 11 : 12,
        fontWeight: 500,
        letterSpacing: "0.02em",
        ...styles,
      }}
    >
      {dot && (
        <span
          style={{
            width: 5,
            height: 5,
            borderRadius: "50%",
            background: styles.dotColor,
            flexShrink: 0,
          }}
          className="pulse-dot"
        />
      )}
      {label}
    </span>
  );
}
