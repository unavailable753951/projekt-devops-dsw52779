class Game {
    constructor() {
        this.score = 0;
        this.combo = 0;
        this.winningNumber = null;
        this.correctButton = null;
        this.playerName = 'Gracz';
        this.apiUrl = 'http://localhost:5000/api';
        
        this.init();
    }
    
    init() {
        this.bindEvents();
        this.checkApiStatus();
        this.startNewGame();
        
        // Ustaw nazwę gracza
        const playerInput = document.getElementById('playerName');
        playerInput.addEventListener('change', (e) => {
            this.playerName = e.target.value || 'Gracz';
        });
    }
    
    bindEvents() {
        // Przyciski gry
        for (let i = 0; i < 4; i++) {
            document.getElementById(`btn${i}`).addEventListener('click', () => {
                this.handleGuess(i);
            });
        }
        
        // Przyciski kontrolne
        document.getElementById('newGameBtn').addEventListener('click', () => {
            this.startNewGame();
        });
        
        document.getElementById('showScoresBtn').addEventListener('click', () => {
            this.showScores();
        });
        
        document.getElementById('showStatsBtn').addEventListener('click', () => {
            this.showStats();
        });
        
        document.getElementById('modalClose').addEventListener('click', () => {
            this.hideModal();
        });
    }
    
    async checkApiStatus() {
        try {
            const response = await fetch(`${this.apiUrl}/`);
            const statusEl = document.getElementById('apiStatus');
            
            if (response.ok) {
                statusEl.textContent = '✅ API działa poprawnie';
                statusEl.className = 'status connected';
            } else {
                statusEl.textContent = '❌ Problem z połączeniem API';
                statusEl.className = 'status disconnected';
            }
        } catch (error) {
            const statusEl = document.getElementById('apiStatus');
            statusEl.textContent = '❌ Nie można połączyć się z API';
            statusEl.className = 'status disconnected';
        }
    }
    
    async startNewGame() {
        try {
            const response = await fetch(`${this.apiUrl}/new-game`);
            const data = await response.json();
            
            this.winningNumber = data.winning_number;
            this.correctButton = data.correct_button;
            
            // Aktualizuj UI
            document.getElementById('winningNumber').textContent = this.winningNumber;
            
            for (let i = 0; i < 4; i++) {
                document.getElementById(`btn${i}`).textContent = '?';
                document.getElementById(`btn${i}`).style.background = 
                    'linear-gradient(145deg, #6a11cb 0%, #2575fc 100%)';
            }
            
            this.updateScoreDisplay();
            
        } catch (error) {
            this.showMessage('Błąd', 'Nie można rozpocząć nowej gry. Sprawdź połączenie z serwerem.');
        }
    }
    
    async handleGuess(buttonIndex) {
        if (this.winningNumber === null) return;
        
        const guessData = {
            player_name: this.playerName,
            selected_button: buttonIndex,
            winning_number: this.winningNumber,
            correct_button: this.correctButton,
            current_score: this.score,
            current_combo: this.combo
        };
        
        try {
            const response = await fetch(`${this.apiUrl}/guess`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(guessData)
            });
            
            const result = await response.json();
            
            if (result.success) {
                // Trafienie
                this.score = result.score;
                this.combo = result.combo;
                
                // Pokaż poprawny przycisk
                document.getElementById(`btn${buttonIndex}`).textContent = this.winningNumber;
                document.getElementById(`btn${buttonIndex}`).style.background = 
                    'linear-gradient(145deg, #4CAF50 0%, #2E7D32 100%)';
                
                // Aktualizuj nowe wartości
                this.winningNumber = result.new_winning_number;
                this.correctButton = result.new_correct_button;
                
                document.getElementById('winningNumber').textContent = this.winningNumber;
                this.updateScoreDisplay();
                
                this.showMessage('Sukces!', `Trafiłeś! +${result.combo} punktów`);
                
            } else {
                // Porażka
                this.combo = 0;
                
                // Pokaż błędny przycisk
                const wrongNumber = Math.floor(Math.random() * 10);
                document.getElementById(`btn${buttonIndex}`).textContent = wrongNumber;
                document.getElementById(`btn${buttonIndex}`).style.background = 
                    'linear-gradient(145deg, #f44336 0%, #c62828 100%)';
                
                this.updateScoreDisplay();
                
                this.showMessage('Pudło!', 'Spróbuj ponownie! Combo zresetowane.');
            }
            
        } catch (error) {
            this.showMessage('Błąd', 'Nie można przetworzyć odpowiedzi serwera.');
        }
    }
    
    async showScores() {
        try {
            const response = await fetch(`${this.apiUrl}/scores`);
            const data = await response.json();
            
            let scoresHtml = '<h4>🏆 Wszystkie czasy:</h4>';
            data.top_all_time.forEach((score, index) => {
                scoresHtml += `
                    <div class="score-item">
                        <span>${index + 1}. ${score.player_name}</span>
                        <span>${score.score} pkt (combo: ${score.combo}x)</span>
                    </div>
                `;
            });
            
            scoresHtml += '<h4 style="margin-top: 20px;">📅 Dzisiaj:</h4>';
            data.top_today.forEach((score, index) => {
                scoresHtml += `
                    <div class="score-item">
                        <span>${index + 1}. ${score.player_name}</span>
                        <span>${score.score} pkt</span>
                    </div>
                `;
            });
            
            document.getElementById('scoresList').innerHTML = scoresHtml;
            
        } catch (error) {
            document.getElementById('scoresList').innerHTML = 
                '<p>Nie można załadować wyników.</p>';
        }
    }
    
    async showStats() {
        try {
            const response = await fetch(`${this.apiUrl}/stats`);
            const data = await response.json();
            
            this.showMessage(
                'Statystyki gry',
                `🎮 Rozegranych gier: ${data.total_games}<br>
                 👥 Graczy: ${data.total_players}<br>
                 📊 Średni wynik: ${data.average_score} pkt`
            );
            
        } catch (error) {
            this.showMessage('Błąd', 'Nie można załadować statystyk.');
        }
    }
    
    updateScoreDisplay() {
        document.getElementById('score').textContent = this.score;
        document.getElementById('combo').textContent = this.combo;
    }
    
    showMessage(title, message) {
        document.getElementById('modalTitle').textContent = title;
        document.getElementById('modalMessage').innerHTML = message;
        document.getElementById('messageModal').style.display = 'flex';
    }
    
    hideModal() {
        document.getElementById('messageModal').style.display = 'none';
    }
}

// Inicjalizacja gry po załadowaniu strony
window.addEventListener('DOMContentLoaded', () => {
    window.game = new Game();
});