/** RF-02 y RF-06.8: Modelo 3D del Terreno z = h(x, y) con Contaminación C(x, y) Superpuesta (Emiliano) */
import React from 'react';
import Plot from 'react-plotly.js';
import { InterpolationSurfaceResponse } from '../../types/api';

interface Props {
  surfaceData: InterpolationSurfaceResponse | null;
}

export const TerrainViewer3D: React.FC<Props> = ({ surfaceData }) => {
  if (!surfaceData) {
    return <div style={{ padding: 24 }}>Cargando malla tridimensional del terreno...</div>;
  }

  return (
    <Plot
      data={[
        {
          type: 'surface',
          name: 'Estimación Espacial C(x, y)',
          x: surfaceData.grid_lon,
          y: surfaceData.grid_lat,
          z: surfaceData.elevation_z,
          surfacecolor: surfaceData.estimated_concentration,
          colorscale: 'Jet',
          colorbar: { title: `${surfaceData.pollutant} (${surfaceData.unit})` },
          opacity: 0.92,
        } as never,
        {
          type: 'scatter3d',
          mode: 'markers+text',
          name: 'Estaciones (Medición Real)',
          x: surfaceData.measured_stations.map((s) => s.longitude),
          y: surfaceData.measured_stations.map((s) => s.latitude),
          z: surfaceData.measured_stations.map((s) => s.elevation_msnm + 35),
          text: surfaceData.measured_stations.map((s) => `${s.code}: ${s.measured_value}`),
          marker: { size: 6, color: '#ffffff', line: { color: '#000000', width: 2 } },
        } as never,
      ]}
      layout={{
        title: `Superficie 3D z = h(x,y) + Interpolación ${surfaceData.method.toUpperCase()} (${surfaceData.pollutant})`,
        autosize: true,
        height: 480,
        paper_bgcolor: '#0f172a',
        font: { color: '#f8fafc' },
        scene: {
          xaxis: { title: 'Longitud (x)' },
          yaxis: { title: 'Latitud (y)' },
          zaxis: { title: 'Elevación m.s.n.m. (z)' },
        },
      }}
      style={{ width: '100%' }}
      useResizeHandler
    />
  );
};
