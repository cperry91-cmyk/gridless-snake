<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>OG Snake with Menu & Grid</title>
    <style>
        body {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
            background-color: #333;
            flex-direction: column;
            color: white;
            font-family: monospace;
        }
        canvas {
            background-color: #000;
            border: 2px solid #fff;
        }
        #gameContainer {
            position: relative;
            text-align: center;
        }
        #scoreBoard {
            margin-bottom: 10px;
            font-size: 24px;
        }
        #gameOverScreen {
            display: none; /* Hidden by default */
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.7);
            justify-content: center;
            align-items: center;
            flex-direction: column;
            color: white;
            font-size: 30px;
        }
        #restartButton {
            margin-top: 20px;
            padding: 10px 20px;
            font-size: 20px;
            cursor: pointer;
            background-color: green;
            color: white;
            border: none;
            border-radius: 5px;
        }
    </style>
</head>
<body>
    <div id="scoreBoard">Score: 0 - High Score: 0</div>
    <div id="gameContainer">
        <canvas id="gameCanvas" width="400" height="400"></canvas>
        <div id="gameOverScreen">
            <h1>Game Over</h1>
            <button id="restartButton" onclick="startGame()">Restart Game</button>
        </div>
    </div>

    <script>
        // --- Game Configuration ---
        const canvas = document.getElementById('gameCanvas');
        const ctx = canvas.getContext('2d');
        const gridSize = 20;
        const canvasSize = 400;
        const gridCells = canvasSize / gridSize; // 20x20 grid
        const NUM_COLLECTIBLES = 5;

        let score = 0;
        let highScore = localStorage.getItem('highScore') || 0;
        const scoreBoard = document.getElementById('scoreBoard');
        const gameOverScreen = document.getElementById('gameOverScreen');

        // --- Game State Variables (reset on restart) ---
        let snake, foods, dx, dy, gameInterval, changingDirection;
        let gameSpeed = 100;

        // --- Functions ---

        function startGame() {
            // Reset state
            snake = [{ x: 10, y: 10 }];
            foods = [];
            dx = 1; // Start moving right
            dy = 0;
            score = 0;
            changingDirection = false;
            gameOverScreen.style.display = 'none';
            updateScoreBoard();
            
            // Generate all initial foods
            for(let i = 0; i < NUM_COLLECTIBLES; i++) {
                generateFood();
            }

            // Clear any existing game interval and start a new one
            if (gameInterval) clearInterval(gameInterval);
            gameInterval = setInterval(drawGame, gameSpeed);

            // Re-bind controls
            document.addEventListener('keydown', changeDirection);
        }

        function generateFood() {
            let newFood;
            let onSnake = true;
            while(onSnake) {
                newFood = {
                    x: Math.floor(Math.random() * gridCells),
                    y: Math.floor(Math.random() * gridCells)
                };
                // Check if the new food location conflicts with snake or existing foods
                onSnake = snake.some(part => part.x === newFood.x && part.y === newFood.y) || foods.some(f => f.x === newFood.x && f.y === newFood.y);
            }
            foods.push(newFood);
        }

        function drawObject(obj, color, borderColor = 'black') {
            ctx.fillStyle = color;
            ctx.strokeStyle = borderColor;
            ctx.fillRect(obj.x * gridSize, obj.y * gridSize, gridSize, gridSize);
            ctx.strokeRect(obj.x * gridSize, obj.y * gridSize, gridSize, gridSize);
        }
        
        function drawGrid() {
            ctx.strokeStyle = '#222'; // Dark gray color for the grid lines
            for (let i = 0; i < canvasSize; i += gridSize) {
                // Draw horizontal lines
                ctx.beginPath();
                ctx.moveTo(0, i);
                ctx.lineTo(canvasSize, i);
                ctx.stroke();
                // Draw vertical lines
                ctx.beginPath();
                ctx.moveTo(i, 0);
                ctx.lineTo(i, canvasSize);
                ctx.stroke();
            }
        }

        function drawGame() {
            changingDirection = false;
            // Calculate where the head will move next
            let head = { x: snake.x + dx, y: snake.y + dy };

            // Check for collisions with walls or self
            const hitWall = head.x < 0 || head.x >= gridCells || head.y < 0 || head.y >= gridCells;

            if (hitWall || checkSelfCollision(head)) {
                clearInterval(gameInterval);
                gameOverScreen.style.display = 'flex';
                return;
            }

            // Move the snake forward
            snake.unshift(head);

            // Check for eating food(s)
            let foodEatenIndex = foods.findIndex(f => f.x === head.x && f.y === head.y);
            if (foodEatenIndex > -1) {
                score += 10;
                if (score > highScore) {
                    highScore = score;
                    localStorage.setItem('highScore', highScore);
                }
                updateScoreBoard();
                foods.splice(foodEatenIndex, 1); // Remove eaten food
                generateFood(); // Add a new food to maintain 5 total
            } else {
                snake.pop(); // Standard movement (don't grow)
            }

            // Redraw everything
            ctx.clearRect(0, 0, canvasSize, canvasSize);
            drawGrid(); // Draw the grid first
            foods.forEach(f => drawObject(f, 'red', 'darkred'));
            snake.forEach((part, index) => {
                drawObject(part, index === 0 ? 'green' : 'lime', 'darkgreen');
            });
        }

        function checkSelfCollision(head) {
            // Check collision with self (start from the 1st segment because head is new position)
            for (let i = 1; i < snake.length; i++) {
                if (snake[i].x === head.x && snake[i].y === head.y) {
                    return true;
                }
            }
            return false;
        }

        function changeDirection(event) {
            if (changingDirection) return;
            changingDirection = true;

            const keyPressed = event.keyCode;
            const LEFT_KEY = 37;
            const RIGHT_KEY = 39;
            const UP_KEY = 38;
            const DOWN_KEY = 40;

            const goingUp = dy === -1;
            const goingDown = dy === 1;
            const goingRight = dx === 1;
            const goingLeft = dx === -1;

            if (keyPressed === LEFT_KEY && !goingRight) { dx = -1; dy = 0; }
            if (keyPressed === UP_KEY && !goingDown) { dx = 0; dy = -1; }
            if (keyPressed === RIGHT_KEY && !goingLeft) { dx = 1; dy = 0; }
            if (keyPressed === DOWN_KEY && !goingUp) { dx = 0; dy = 1; }
        }

        function updateScoreBoard() {
            scoreBoard.textContent = `Score: ${score} - High Score: ${highScore}`;
        }

        // --- Initialization ---
        startGame();
    </script>
</body>
</html>
