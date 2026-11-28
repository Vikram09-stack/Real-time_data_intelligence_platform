
CREATE TABLE IF NOT EXISTS Location (
    location_id INTEGER PRIMARY KEY AUTOINCREMENT,
    latitude REAL NOT NULL,
    longitude REAL NOT NULL,
    place TEXT
);

CREATE TABLE IF NOT EXISTS Earthquake (
    event_id TEXT PRIMARY KEY,
    location_id INTEGER,
    magnitude REAL,
    depth_km REAL,
    event_time TEXT,
    FOREIGN KEY (location_id)
        REFERENCES Location(location_id)
);

CREATE TABLE IF NOT EXISTS Weather_Condition (
    weather_code INTEGER PRIMARY KEY,
    description TEXT
);

CREATE TABLE IF NOT EXISTS Weather (
    weather_id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id TEXT UNIQUE,
    temperature REAL,
    humidity REAL,
    precipitation REAL,
    weather_code INTEGER,
    wind_speed REAL,
    observation_time TEXT,
    FOREIGN KEY (event_id)
        REFERENCES Earthquake(event_id),
    FOREIGN KEY (weather_code)
        REFERENCES Weather_Condition(weather_code)
);
