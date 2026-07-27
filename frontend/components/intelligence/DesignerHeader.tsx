"use client";

// File: c:/Users/kaira/Desktop/Conclave/conclave/frontend/components/intelligence/DesignerHeader.tsx
import React from 'react';
import { Plus } from 'lucide-react';

export default function DesignerHeader() {
  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
      <h1 style={{ fontSize: '1.5rem', fontWeight: 600, color: 'var(--text-primary)' }}>
        Intelligence Designer
      </h1>
      <button
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '4px',
          padding: '8px 12px',
          background: 'var(--accent)',
          color: '#fff',
          border: 'none',
          borderRadius: '6px',
          cursor: 'pointer',
        }}
        onClick={() => {
          // placeholder – actual wizard to be implemented later
          alert('Create Intelligence wizard not yet implemented');
        }}
      >
        <Plus size={16} />
        Create Intelligence
      </button>
    </div>
  );
}
