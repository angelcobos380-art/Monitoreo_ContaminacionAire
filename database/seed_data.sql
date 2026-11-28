-- ============================================================================
-- DATOS SEMILLA INICIALES (VALLE DE MÉXICO / SINAICA)
-- Contraseña de prueba para los 4 usuarios: Admin123! (hash demostrativo)
-- ============================================================================

INSERT INTO users (full_name, email, password_hash, role) VALUES
('Marco Administrador', 'admin@monitoreo.mx', '$2b$12$KIX9z0DemoHashReplaceOnStartup00000000000000000000000', 'administrador'),
('Técnico Ambiental', 'tecnico@monitoreo.mx', '$2b$12$KIX9z0DemoHashReplaceOnStartup00000000000000000000000', 'tecnico'),
('Daniel Analista', 'analista@monitoreo.mx', '$2b$12$KIX9z0DemoHashReplaceOnStartup00000000000000000000000', 'analista'),
('Emiliano Consulta', 'consulta@monitoreo.mx', '$2b$12$KIX9z0DemoHashReplaceOnStartup00000000000000000000000', 'consulta')
ON CONFLICT (email) DO NOTHING;

INSERT INTO pollutant_thresholds (pollutant_code, display_name, default_unit, min_valid, max_valid, good_limit, moderate_limit, unhealthy_limit, critical_limit) VALUES
('PM25', 'Material Particulado PM2.5', 'ug/m3', 0, 500, 15, 33, 55, 110),
('PM10', 'Material Particulado PM10', 'ug/m3', 0, 600, 45, 75, 155, 255),
('NO2', 'Dióxido de Nitrógeno (NO2)', 'ppm', 0, 2.0, 0.053, 0.100, 0.210, 0.360),
('SO2', 'Dióxido de Azufre (SO2)', 'ppm', 0, 1.5, 0.020, 0.075, 0.185, 0.304),
('CO', 'Monóxido de Carbono (CO)', 'ppm', 0, 50.0, 4.4, 9.4, 12.4, 15.4),
('O3', 'Ozono (O3)', 'ppm', 0, 0.6, 0.051, 0.070, 0.092, 0.114)
ON CONFLICT (pollutant_code) DO NOTHING;

INSERT INTO stations (code, name, description, location_reference, latitude, longitude, elevation_msnm, is_active) VALUES
('MER', 'Merced', 'Estación Centro-Oriente', 'Venustiano Carranza, CDMX', 19.4246, -99.1196, 2245, TRUE),
('TLA', 'Tlalnepantla', 'Zona Industrial Norte', 'Tlalnepantla, EdoMéx', 19.5291, -99.2046, 2311, TRUE),
('XAL', 'Xalostoc', 'Corredor Industrial Ecatepec', 'Ecatepec, EdoMéx', 19.5260, -99.0824, 2248, TRUE),
('PED', 'Pedregal', 'Zona Sur Residencial', 'Álvaro Obregón, CDMX', 19.3251, -99.2041, 2326, TRUE),
('CCA', 'Centro Ciencias Atmósfera', 'Ciudad Universitaria UNAM', 'Coyoacán, CDMX', 19.3262, -99.1761, 2280, TRUE),
('NEZ', 'Nezahualcóyotl', 'Zona Oriente Densa', 'Cd. Nezahualcóyotl, EdoMéx', 19.3937, -99.0282, 2235, TRUE),
('SFE', 'Santa Fe', 'Zona Poniente Alta Elevación', 'Cuajimalpa, CDMX', 19.3574, -99.2629, 2599, TRUE),
('AJM', 'Ajusco Medio', 'Ladera Sur Montañosa', 'Tlalpan, CDMX', 19.2721, -99.2077, 2619, TRUE)
ON CONFLICT (code) DO NOTHING;

INSERT INTO pollutant_readings (station_id, pollutant_code, value, unit, recorded_at) VALUES
(1, 'PM25', 58.4, 'ug/m3', '2026-11-28T12:00:00-06:00'),
(2, 'PM25', 67.2, 'ug/m3', '2026-11-28T12:00:00-06:00'),
(3, 'PM25', 84.5, 'ug/m3', '2026-11-28T12:00:00-06:00'),
(4, 'PM25', 24.1, 'ug/m3', '2026-11-28T12:00:00-06:00'),
(5, 'PM25', 29.8, 'ug/m3', '2026-11-28T12:00:00-06:00'),
(6, 'PM25', 62.0, 'ug/m3', '2026-11-28T12:00:00-06:00'),
(7, 'PM25', 19.5, 'ug/m3', '2026-11-28T12:00:00-06:00'),
(8, 'PM25', 16.2, 'ug/m3', '2026-11-28T12:00:00-06:00');

INSERT INTO weather_readings (station_id, temperature_c, wind_speed_ms, wind_direction_deg, cardinal_direction, recorded_at) VALUES
(1, 22.5, 3.2, 210, 'SSO', '2026-11-28T12:00:00-06:00'),
(2, 21.8, 4.1, 195, 'SSO', '2026-11-28T12:00:00-06:00'),
(3, 23.1, 4.8, 225, 'SO',  '2026-11-28T12:00:00-06:00'),
(4, 20.4, 2.5, 180, 'S',   '2026-11-28T12:00:00-06:00'),
(5, 21.0, 2.9, 190, 'S',   '2026-11-28T12:00:00-06:00'),
(6, 23.4, 3.7, 215, 'SO',  '2026-11-28T12:00:00-06:00'),
(7, 17.9, 5.4, 240, 'OSO', '2026-11-28T12:00:00-06:00'),
(8, 16.5, 5.1, 200, 'SSO', '2026-11-28T12:00:00-06:00');
