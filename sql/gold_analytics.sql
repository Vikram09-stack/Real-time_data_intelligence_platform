-- 1. Enriched Earthquake & Surface Weather Star-Schema Join
SELECT 
    f.event_id,
    d.full_date,
    d.day_of_week,
    l.region,
    l.place,
    f.magnitude,
    f.mag_category,
    f.depth_km,
    f.depth_category,
    w.weather_condition,
    w.temperature_c,
    w.wind_speed_kmh
FROM workspace.default.gold_fact_earthquakes f
JOIN workspace.default.gold_dim_date d ON f.date_key = d.date_key
JOIN workspace.default.gold_dim_location l ON f.location_key = l.location_key
JOIN workspace.default.gold_dim_weather w ON f.weather_key = w.weather_key
ORDER BY f.magnitude DESC;

-- 2. Seismic Activity Breakdown by Magnitude Category
SELECT 
    mag_category,
    COUNT(event_id) AS total_events,
    ROUND(AVG(magnitude), 2) AS avg_magnitude,
    ROUND(AVG(depth_km), 2) AS avg_depth_km
FROM workspace.default.gold_fact_earthquakes
GROUP BY mag_category
ORDER BY total_events DESC;

-- 3. Top Active Seismic Regions
SELECT 
    l.region,
    COUNT(f.event_id) AS event_count,
    MAX(f.magnitude) AS max_magnitude
FROM workspace.default.gold_fact_earthquakes f
JOIN workspace.default.gold_dim_location l ON f.location_key = l.location_key
GROUP BY l.region
ORDER BY event_count DESC
LIMIT 10;