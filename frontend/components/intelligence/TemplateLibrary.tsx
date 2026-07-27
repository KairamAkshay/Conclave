// File: c:/Users/kaira/Desktop/Conclave/conclave/frontend/components/intelligence/TemplateLibrary.tsx
import React from 'react';

export default function TemplateLibrary() {
  return (
    <section>
      <h2 style={{ fontSize: '1.25rem', fontWeight: 500, marginBottom: '12px', color: 'var(--text-primary)' }}>
        Template Library
      </h2>
      <div style={{ display: 'grid', gap: '12px' }}>
        {/* Placeholder template cards */}
        {['Coding', 'Research', 'Medical', 'Creative Writing', 'Legal', 'Finance'].map((tmpl) => (
          <div
            key={tmpl}
            style={{
              padding: '12px',
              border: '1px solid var(--border-subtle)',
              borderRadius: '6px',
              background: 'var(--bg-surface)',
              color: 'var(--text-primary)',
            }}
          >
            {tmpl} Template
          </div>
        ))}
      </div>
    </section>
  );
}
