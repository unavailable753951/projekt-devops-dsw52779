-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create games table if not exists
CREATE TABLE IF NOT EXISTS game_scores (
    id SERIAL PRIMARY KEY,
    player_name VARCHAR(100) NOT NULL,
    score INTEGER DEFAULT 0,
    combo INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for faster queries
CREATE INDEX IF NOT EXISTS idx_scores_score ON game_scores(score DESC);
CREATE INDEX IF NOT EXISTS idx_scores_date ON game_scores(created_at DESC);