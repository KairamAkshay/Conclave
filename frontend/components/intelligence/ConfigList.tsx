// File: c:/Users/kaira/Desktop/Conclave/conclave/frontend/components/intelligence/ConfigList.tsx
import React from 'react';

export default function ConfigList() {
  return (
    <section>
      <h2 style={{ fontSize: '1.25rem', fontWeight: 500, marginBottom: '12px', color: 'var(--text-primary)' }}>
        Saved Configurations
      </h2>
      <div style={{ display: 'grid', gap: '12px' }}>
        {/* Placeholder items */}
        {['Balanced (Default)', 'Coding Beast', 'Research Pro', 'Creative Writer', 'Medical Expert', 'Security Auditor'].map((name) => (
          <div
            key={name}
            style={{
              padding: '12px',
              border: '1px solid var(--border-subtle)',
              borderRadius: '6px',
              background: 'var(--bg-surface)',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <span style={{ color: 'var(--text-primary)' }}>{name}</span>
            <div>
              {/* Action icons can be added later */}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
