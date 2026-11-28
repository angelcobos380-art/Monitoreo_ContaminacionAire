/** RF-01, RF-03, RF-06: Mapa 2D Interactivo con Estaciones Reales y Punto Crítico (Emiliano) */
import React from 'react';
import { CircleMarker, MapContainer, Popup, TileLayer } from 'react-leaflet';
import { InterpolationSurfaceResponse } from '../../types/api';

interface Props {
  surfaceData: InterpolationSurfaceResponse | null;
}

export const PollutionMap2D: React.FC<Props> = ({ surfaceData }) => {
  return (
    <div style={{ height: '460px', width: '100%', borderRadius: '12px', overflow: 'hidden' }}>
      <MapContainer center={[19.41, -99.15]} zoom={10} style={{ height: '100%', width: '100%' }}>
        <TileLayer
          attribution="&copy; OpenStreetMap contributors"
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {surfaceData?.measured_stations.map((st) => (
          <CircleMarker
            key={st.station_id}
            center={[st.latitude, st.longitude]}
            radius={10}
            pathOptions={{
              color: '#0f172a',
              fillColor: st.measured_value > 55 ? '#ef4444' : st.measured_value > 33 ? '#f59e0b' : '#22c55e',
              fillOpacity: 0.9,
              weight: 2,
            }}
          >
            <Popup>
              <strong>{st.name} ({st.code}) — Medición Real</strong>
              <br />
              Elevación: {st.elevation_msnm} m.s.n.m.
              <br />
              {surfaceData.pollutant}: <b>{st.measured_value} {surfaceData.unit}</b>
            </Popup>
          </CircleMarker>
        ))}

        {surfaceData && (
          <CircleMarker
            center={[surfaceData.critical_analysis.hotspot_lat, surfaceData.critical_analysis.hotspot_lon]}
            radius={14}
            pathOptions={{ color: '#dc2626', dashArray: '4 4', fillOpacity: 0.25 }}
          >
            <Popup>
              <strong>Máximo Estimado ({surfaceData.method.toUpperCase()})</strong>
              <br />
              Valor estimado: {surfaceData.critical_analysis.max_value} {surfaceData.unit}
              <br />
              ‖∇C‖ máx: {surfaceData.critical_analysis.max_gradient_magnitude}
            </Popup>
          </CircleMarker>
        )}
      </MapContainer>
    </div>
  );
};
