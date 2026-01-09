import tkinter as tk
import random
import time

# ---------------- CONFIG ----------------
WIDTH = 500
HEIGHT = 500
CELL_SIZE = 20

BASE_DELAY = 220
SPEED_STEP = 15
MIN_DELAY = 80

LEVEL_STEP_SCORE = 5
MEDAL_TIME = 2  # seconds

ROWS = WIDTH // CELL_SIZE
COLS = HEIGHT // CELL_SIZE

BG_COLOR = "black"
SNAKE_COLOR = "lime"
FOOD_COLOR = "red"
MEDAL_COLOR = "#FFD700"  # gold
# ---------------------------------------


class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Snake Game")

        self.canvas = tk.Canvas(
            root, width=WIDTH, height=HEIGHT,
            bg=BG_COLOR, highlightthickness=0
        )
        self.canvas.pack()

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)

        self.pause_btn = tk.Button(
            btn_frame, text="Pause", width=10,
            command=self.toggle_pause
        )
        self.pause_btn.pack(side="left", padx=5)

        self.retry_btn = tk.Button(
            btn_frame, text="Retry", width=10,
            command=self.restart
        )
        self.retry_btn.pack(side="left", padx=5)

        self.root.bind("w", lambda e: self.change_direction("Up"))
        self.root.bind("a", lambda e: self.change_direction("Left"))
        self.root.bind("s", lambda e: self.change_direction("Down"))
        self.root.bind("d", lambda e: self.change_direction("Right"))

        self.start_game()
        self.game_loop()

    def start_game(self):
        self.running = True
        self.paused = False
        self.pause_btn.config(text="Pause")

        self.direction = "Right"
        self.snake = [(10, 10), (9, 10), (8, 10)]
        self.food = self.spawn_food()

        self.score = 0
        self.level = 1
        self.delay = BASE_DELAY

        self.medal_start_time = None

    def spawn_food(self):
        while True:
            x = random.randint(0, COLS - 1)
            y = random.randint(0, ROWS - 1)
            if (x, y) not in self.snake:
                return (x, y)

    def change_direction(self, new):
        opposites = {
            "Up": "Down",
            "Down": "Up",
            "Left": "Right",
            "Right": "Left"
        }
        if new != opposites.get(self.direction):
            self.direction = new

    def move_snake(self):
        x, y = self.snake[0]

        if self.direction == "Up":
            y -= 1
        elif self.direction == "Down":
            y += 1
        elif self.direction == "Left":
            x -= 1
        elif self.direction == "Right":
            x += 1

        # wrap around
        x %= COLS
        y %= ROWS

        new_head = (x, y)

        if new_head in self.snake:
            self.game_over()
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            self.food = self.spawn_food()
            self.score += 1
            self.update_level()
        else:
            self.snake.pop()

    def update_level(self):
        new_level = (self.score // LEVEL_STEP_SCORE) + 1
        if new_level > self.level:
            self.level = new_level
            self.delay = max(
                MIN_DELAY,
                BASE_DELAY - (self.level - 1) * SPEED_STEP
            )
            self.medal_start_time = time.time()

    def draw_hud(self):
        self.canvas.create_text(
            70, 15,
            text=f"Score: {self.score}",
            fill="white",
            font=("Arial", 12, "bold")
        )
        self.canvas.create_text(
            WIDTH - 70, 15,
            text=f"Level: {self.level}",
            fill="white",
            font=("Arial", 12, "bold")
        )

    def draw_medal(self):
        if self.medal_start_time:
            if time.time() - self.medal_start_time <= MEDAL_TIME:
                r = 50
                cx, cy = WIDTH // 2, HEIGHT // 2

                # gold circle
                self.canvas.create_oval(
                    cx - r, cy - r,
                    cx + r, cy + r,
                    fill=MEDAL_COLOR,
                    outline=""
                )

                # level number
                self.canvas.create_text(
                    cx, cy,
                    text=str(self.level),
                    fill="black",
                    font=("Arial", 26, "bold")
                )
            else:
                self.medal_start_time = None

    def draw(self):
        self.canvas.delete("all")
        self.draw_hud()

        fx, fy = self.food
        self.canvas.create_rectangle(
            fx * CELL_SIZE, fy * CELL_SIZE,
            (fx + 1) * CELL_SIZE, (fy + 1) * CELL_SIZE,
            fill=FOOD_COLOR
        )

        for x, y in self.snake:
            self.canvas.create_rectangle(
                x * CELL_SIZE, y * CELL_SIZE,
                (x + 1) * CELL_SIZE, (y + 1) * CELL_SIZE,
                fill=SNAKE_COLOR
            )

        if self.paused:
            self.canvas.create_text(
                WIDTH // 2, HEIGHT // 2,
                text="PAUSED",
                fill="orange",
                font=("Arial", 24, "bold")
            )

        self.draw_medal()

    def game_loop(self):
        if self.running:
            if not self.paused:
                self.move_snake()
            self.draw()
        self.root.after(self.delay, self.game_loop)

    def toggle_pause(self):
        if not self.running:
            return
        self.paused = not self.paused
        self.pause_btn.config(
            text="Resume" if self.paused else "Pause"
        )

    def game_over(self):
        self.running = False
        self.paused = False
        self.pause_btn.config(text="Pause")

        self.draw()
        self.canvas.create_text(
            WIDTH // 2, HEIGHT // 2 - 30,
            text="GAME OVER",
            fill="red",
            font=("Arial", 26, "bold")
        )

    def restart(self):
        self.start_game()


if __name__ == "__main__":
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()
