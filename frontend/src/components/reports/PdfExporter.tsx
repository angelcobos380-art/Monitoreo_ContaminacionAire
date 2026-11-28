/** RF-06.9 y RF-09: Exportación de Mapas y Reportes a PDF / PNG (Responsable: Emiliano) */
import React from 'react';
import html2canvas from 'html2canvas';
import jsPDF from 'jspdf';

interface Props {
  targetElementId: string;
  reportTitle: string;
}

export const PdfExporter: React.FC<Props> = ({ targetElementId, reportTitle }) => {
  const exportToPdf = async () => {
    const element = document.getElementById(targetElementId);
    if (!element) return;
    const canvas = await html2canvas(element, { useCORS: true, scale: 2 });
    const imgData = canvas.toDataURL('image/png');
    const pdf = new jsPDF('landscape', 'mm', 'a4');
    pdf.setFontSize(14);
    pdf.text(reportTitle, 14, 14);
    pdf.addImage(imgData, 'PNG', 14, 20, 268, 165);
    pdf.save(`${reportTitle.replace(/\s+/g, '_')}.pdf`);
  };

  return (
    <button
      onClick={exportToPdf}
      style={{
        padding: '8px 14px',
        backgroundColor: '#0284c7',
        color: '#fff',
        border: 'none',
        borderRadius: 6,
        cursor: 'pointer',
        fontWeight: 600,
      }}
    >
      Exportar Vista a PDF (RF-06.9 / RF-09)
    </button>
  );
};
