/** Panel Principal Integrado 2D + 3D + Estadísticas de Cálculo Multivariable (Emiliano) */
import React, { useCallback, useEffect, useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { apiRequest } from '../services/apiClient';
import { InterpolationSurfaceResponse } from '../types/api';
import { PollutionMap2D } from '../components/map2d/PollutionMap2D';
import { TerrainViewer3D } from '../components/terrain3d/TerrainViewer3D';
import { CsvUploader } from '../components/forms/CsvUploader';
import { PdfExporter } from '../components/reports/PdfExporter';

export const DashboardPage: React.FC = () => {
  const { user, logout } = useAuth();
  const [pollutant, setPollutant] = useState('PM25');
  const [method, setMethod] = useState<'kriging' | 'idw'>('kriging');
  const [surfaceData, setSurfaceData] = useState<InterpolationSurfaceResponse | null>(null);

  const loadSurface = useCallback(async () => {
    try {
      const data = await apiRequest<InterpolationSurfaceResponse>(
        `/api/analysis/interpolation?pollutant=${pollutant}&method=${method}&grid_size=40`
      );
      setSurfaceData(data);
    } catch (err) {
      console.error(err);
    }
  }, [pollutant, method]);

  useEffect(() => {
    loadSurface();
  }, [loadSurface]);

  return (
    <div style={{ padding: 20, maxWidth: 1400, margin: '0 auto' }}>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <div>
          <h1 style={{ margin: 0, fontSize: 22 }}>Sistema de Monitoreo de Contaminación del Aire</h1>
          <span style={{ fontSize: 13, color: '#94a3b8' }}>
            Sesión: {user?.full_name} ({user?.role})
          </span>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          <select value={pollutant} onChange={(e) => setPollutant(e.target.value)} style={{ padding: 8, borderRadius: 6, background: '#1e293b', color: '#fff' }}>
            <option value="PM25">PM2.5</option>
            <option value="PM10">PM10</option>
            <option value="O3">Ozono (O3)</option>
            <option value="NO2">NO2</option>
            <option value="SO2">SO2</option>
            <option value="CO">CO</option>
          </select>
          <select value={method} onChange={(e) => setMethod(e.target.value as 'kriging' | 'idw')} style={{ padding: 8, borderRadius: 6, background: '#1e293b', color: '#fff' }}>
            <option value="kriging">Interpolación Kriging</option>
            <option value="idw">Interpolación IDW</option>
          </select>
          <PdfExporter targetElementId="capture-area" reportTitle={`Reporte_${pollutant}_${method}`} />
          <button onClick={logout} style={{ padding: '8px 12px', borderRadius: 6, background: '#334155', color: '#fff', border: 'none', cursor: 'pointer' }}>
            Salir
          </button>
        </div>
      </header>

      {surfaceData && (
        <section style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 12, marginBottom: 18 }}>
          <div style={{ padding: 14, background: '#0f172a', borderRadius: 8, border: '1px solid #1e293b' }}>
            <div style={{ fontSize: 12, color: '#94a3b8' }}>Máximo Global C(x,y)</div>
            <div style={{ fontSize: 20, fontWeight: 700, color: '#ef4444' }}>
              {surfaceData.critical_analysis.max_value} {surfaceData.unit}
            </div>
          </div>
          <div style={{ padding: 14, background: '#0f172a', borderRadius: 8, border: '1px solid #1e293b' }}>
            <div style={{ fontSize: 12, color: '#94a3b8' }}>Promedio Integral ∬ C dA / Área</div>
            <div style={{ fontSize: 20, fontWeight: 700, color: '#38bdf8' }}>
              {surfaceData.critical_analysis.spatial_mean_integral} {surfaceData.unit}
            </div>
          </div>
          <div style={{ padding: 14, background: '#0f172a', borderRadius: 8, border: '1px solid #1e293b' }}>
            <div style={{ fontSize: 12, color: '#94a3b8' }}>Magnitud Máx. Gradiente ‖∇C‖</div>
            <div style={{ fontSize: 20, fontWeight: 700, color: '#f59e0b' }}>
              {surfaceData.critical_analysis.max_gradient_magnitude}
            </div>
          </div>
          <div style={{ padding: 14, background: '#0f172a', borderRadius: 8, border: '1px solid #1e293b' }}>
            <div style={{ fontSize: 12, color: '#94a3b8' }}>Coordenada Punto Crítico</div>
            <div style={{ fontSize: 15, fontWeight: 600 }}>
              ({surfaceData.critical_analysis.hotspot_lat}, {surfaceData.critical_analysis.hotspot_lon})
            </div>
          </div>
        </section>
      )}

      <div id="capture-area" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        <PollutionMap2D surfaceData={surfaceData} />
        <TerrainViewer3D surfaceData={surfaceData} />
      </div>

      {(user?.role === 'administrador' || user?.role === 'tecnico') && (
        <section style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16, marginTop: 20 }}>
          <CsvUploader endpoint="/api/stations/import-csv" label="Importar Estaciones CSV/Excel (RF-01.3)" onSuccess={loadSurface} />
          <CsvUploader endpoint="/api/measurements/import-csv" label="Importar Mediciones CSV/Excel (RF-04.8)" onSuccess={loadSurface} />
        </section>
      )}
    </div>
  );
};
