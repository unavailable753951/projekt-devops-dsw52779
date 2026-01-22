CREATE TABLE IF NOT EXISTS game_scores (
    id SERIAL PRIMARY KEY,
    player_name VARCHAR(100) NOT NULL,
    score INTEGER DEFAULT 0,
    combo INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_scores_score ON game_scores(score DESC);
CREATE INDEX IF NOT EXISTS idx_scores_date ON game_scores(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_scores_player ON game_scores(player_name);

INSERT INTO game_scores (player_name, score, combo) VALUES
('TestPlayer1', 100, 10),
('TestPlayer2', 85, 8),
('TestPlayer3', 72, 7)
ON CONFLICT DO NOTHING;