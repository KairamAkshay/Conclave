// File: c:/Users/kaira/Desktop/Conclave/conclave/frontend/app/intelligence-designer/page.tsx
import DesignerHeader from '@/components/intelligence/DesignerHeader';
import ConfigList from '@/components/intelligence/ConfigList';
import TemplateLibrary from '@/components/intelligence/TemplateLibrary';

export default function IntelligenceDesignerPage() {
  return (
    <div style={{ padding: '24px' }}>
      <DesignerHeader />
      <div style={{ marginTop: '24px' }}>
        <ConfigList />
      </div>
      <div style={{ marginTop: '24px' }}>
        <TemplateLibrary />
      </div>
    </div>
  );
}
