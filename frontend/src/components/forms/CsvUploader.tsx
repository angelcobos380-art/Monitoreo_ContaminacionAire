/** RF-01.3 y RF-04.8: Carga Masiva de Archivos CSV o Excel (Responsable: Emiliano) */
import React, { useState } from 'react';
import { apiRequest } from '../../services/apiClient';

interface Props {
  endpoint: '/api/stations/import-csv' | '/api/measurements/import-csv';
  label: string;
  onSuccess: () => void;
}

export const CsvUploader: React.FC<Props> = ({ endpoint, label, onSuccess }) => {
  const [statusMsg, setStatusMsg] = useState<string>('');

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append('file', file);
    try {
      setStatusMsg('Subiendo archivo...');
      await apiRequest(endpoint, { method: 'POST', body: formData });
      setStatusMsg('Importación completada correctamente.');
      onSuccess();
    } catch (err) {
      setStatusMsg(err instanceof Error ? err.message : 'Error al importar');
    }
  };

  return (
    <div style={{ padding: 12, border: '1px solid #334155', borderRadius: 8 }}>
      <label style={{ display: 'block', fontWeight: 600, marginBottom: 6 }}>{label}</label>
      <input type="file" accept=".csv,.xlsx,.xls" onChange={handleFileChange} />
      {statusMsg && <p style={{ fontSize: 13, marginTop: 6, color: '#38bdf8' }}>{statusMsg}</p>}
    </div>
  );
};
