/** Tipos compartidos sincronizados con docs/CONTRATOS_API.md (Responsable: Emiliano) */

export type UserRole = 'administrador' | 'tecnico' | 'analista' | 'consulta';

export interface User {
  id: number;
  full_name: string;
  email: string;
  role: UserRole;
  is_active: boolean;
}

export interface Station {
  id: number;
  code: string;
  name: string;
  description?: string;
  location_reference?: string;
  latitude: number;
  longitude: number;
  elevation_msnm: number;
  is_active: boolean;
}

export interface MeasuredStationNode {
  station_id: number;
  code: string;
  name: string;
  longitude: number;
  latitude: number;
  elevation_msnm: number;
  measured_value: number;
  is_measured: boolean;
}

export interface CriticalAnalysisSummary {
  max_value: number;
  min_value: number;
  arithmetic_mean: number;
  spatial_mean_integral: number;
  hotspot_lon: number;
  hotspot_lat: number;
  max_gradient_magnitude: number;
}

export interface InterpolationSurfaceResponse {
  pollutant: string;
  unit: string;
  method: 'idw' | 'kriging';
  grid_lon: number[][];
  grid_lat: number[][];
  elevation_z: number[][];
  estimated_concentration: number[][];
  measured_stations: MeasuredStationNode[];
  critical_analysis: CriticalAnalysisSummary;
}
