import pygame
import random
import time

pygame.init()
pygame.mixer.init()

BLOCK_SIZE = 35
VISIBILITY_RADIUS = 2
COLORS = {
    "background": (10, 25, 47),
    "maze_wall": (25, 50, 75),
    "maze_path": (200, 200, 200),
    "player": (255, 223, 0),
    "start": (50, 205, 50),
    "end": (255, 69, 0),
    "power_up": (0, 191, 255),
}

move_sound = pygame.mixer.Sound('move.mp3')
win_sound = pygame.mixer.Sound('win.mp3')
pygame.mixer.music.load('background.mp3')
pygame.mixer.music.play(-1)

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def move(self, dx, dy, maze):
        new_x, new_y = self.x + dx, self.y + dy
        if 0 <= new_x < len(maze[0]) and 0 <= new_y < len(maze) and maze[new_y][new_x] != 1:
            self.x = new_x
            self.y = new_y
            move_sound.play()
            if maze[new_y][new_x] == 2:
                return True
        return False

    def draw(self, screen):
        pygame.draw.rect(screen, COLORS["player"], (self.x * BLOCK_SIZE, self.y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

    def activate_power_up(self):
        return 5
def generate_maze(rows, cols):
    maze = [[1 for _ in range(cols)] for _ in range(rows)]
    stack = [(1, 1)]
    maze[1][1] = 0

    while stack:
        x, y = stack[-1]
        directions = [(0, 2), (2, 0), (0, -2), (-2, 0)]
        random.shuffle(directions)
        moved = False

        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 1 <= nx < cols - 1 and 1 <= ny < rows - 1 and maze[ny][nx] == 1:
                maze[ny][nx] = 0
                maze[y + dy // 2][x + dx // 2] = 0
                stack.append((nx, ny))
                moved = True
                break

        if not moved:
            stack.pop()

    maze[1][1] = 0
    maze[rows - 2][cols - 2] = 0
    return maze

def add_obstacles(maze, num_obstacles):
    rows, cols = len(maze), len(maze[0])
    placed = 0
    while placed < num_obstacles:
        x, y = random.randint(1, cols - 2), random.randint(1, rows - 2)
        if maze[y][x] == 0:
            maze[y][x] = 2
            placed += 1

def draw_maze(maze, player, screen):
    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            distance = abs(player.x - x) + abs(player.y - y)
            if distance <= VISIBILITY_RADIUS:
                if cell == 1:
                    color = COLORS["maze_wall"]
                elif cell == 2:
                    color = (128, 0, 128)
                else:
                    color = COLORS["maze_path"]
                pygame.draw.rect(screen, color, (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

def place_random_power_up(maze):
    while True:
        x, y = random.randint(1, len(maze[0]) - 2), random.randint(1, len(maze) - 2)
        if maze[y][x] == 0:
            return (x, y)

def get_player_name(screen):
    name = ""
    input_active = True
    font = pygame.font.Font(None, 25)

    while input_active:
        screen.fill(COLORS["background"])
        title_font = pygame.font.Font(None, 40)
        title_text = title_font.render("Welcome to MazeCraze!", True, COLORS["player"])
        title_rect = title_text.get_rect(center=(WIDTH // 2, HEIGHT // 5))
        screen.blit(title_text, title_rect)

        prompt_text = font.render("Enter your name:", True, COLORS["player"])
        prompt_rect = prompt_text.get_rect(center=(WIDTH // 2, HEIGHT // 2.5))
        screen.blit(prompt_text, prompt_rect)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and name:
                    input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                else:
                    name += event.unicode

        name_text = font.render(name, True, COLORS["maze_path"])
        name_rect = name_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(name_text, name_rect)
        pygame.display.flip()

    return name

def game_loop():
    levels = 3
    level = 1
    max_rows, max_cols = 11, 11
    total_time = 0

    global WIDTH, HEIGHT
    WIDTH, HEIGHT = 400, 400
    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    player_name = get_player_name(screen)
    if not player_name:
        return

    while level <= levels:
        rows, cols = max_rows + (level - 1) * 2, max_cols + (level - 1) * 2
        maze = generate_maze(rows, cols)
        add_obstacles(maze, level)
        player = Player(1, 1)
        end = (rows - 2, cols - 2)
        power_up = place_random_power_up(maze)

        WIDTH, HEIGHT = cols * BLOCK_SIZE, rows * BLOCK_SIZE
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        clock = pygame.time.Clock()
        start_time = time.time()
        running = True
        solved = False
        obstacle_penalty_message = ""
        power_up_message = ""
        obstacle_penalty_timer = 0
        power_up_timer = 0

        while running:
            screen.fill(COLORS["background"])
            draw_maze(maze, player, screen)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

                if not solved and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        hit_obstacle = player.move(-1, 0, maze)
                    elif event.key == pygame.K_RIGHT:
                        hit_obstacle = player.move(1, 0, maze)
                    elif event.key == pygame.K_UP:
                        hit_obstacle = player.move(0, -1, maze)
                    elif event.key == pygame.K_DOWN:
                        hit_obstacle = player.move(0, 1, maze)

                    if hit_obstacle:
                        total_time += 10
                        obstacle_penalty_message = "+10 seconds for hitting an obstacle!"
                        obstacle_penalty_timer = time.time() + 2

                    if (player.y, player.x) == end:
                        solved = True

                    if power_up and (player.x, player.y) == power_up:
                        decrease_time = player.activate_power_up()
                        total_time -= decrease_time
                        power_up_message = "-5 seconds from boost!"
                        power_up_timer = time.time() + 2

            player.draw(screen)
            pygame.draw.rect(screen, COLORS["start"], (1 * BLOCK_SIZE, 1 * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
            pygame.draw.rect(screen, COLORS["end"], (end[1] * BLOCK_SIZE, end[0] * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

            if power_up and abs(player.x - power_up[0]) + abs(player.y - power_up[1]) <= VISIBILITY_RADIUS:
                pygame.draw.rect(screen, COLORS["power_up"], (power_up[0] * BLOCK_SIZE, power_up[1] * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

            elapsed_time = time.time() - start_time + total_time
            time_text = pygame.font.Font(None, 25).render(f"Total Time: {int(elapsed_time)}s", True, COLORS["maze_path"])
            screen.blit(time_text, (5, 5))
            name_text = pygame.font.Font(None, 25).render(f"Player: {player_name}", True, COLORS["maze_path"])
            screen.blit(name_text, (5 + time_text.get_width() + 10, 5))  # Positioned right after the time counter

            if obstacle_penalty_timer > time.time():
                penalty_text = pygame.font.Font(None, 25).render(obstacle_penalty_message, True, COLORS["maze_path"])
                screen.blit(penalty_text, (WIDTH // 2 - penalty_text.get_width() // 2, HEIGHT // 2))

            if power_up_timer > time.time():
                power_up_text = pygame.font.Font(None, 25).render(power_up_message, True, COLORS["maze_path"])
                screen.blit(power_up_text, (WIDTH // 2 - power_up_text.get_width() // 2, HEIGHT // 2 + 30))

            if solved:
                total_time = int(elapsed_time)
                win_sound.play()
                time_text = pygame.font.Font(None, 25).render(f"Level Completed! Time: {total_time}s", True, COLORS["end"])

                time_rect = time_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))

                screen.blit(time_text, time_rect)
                pygame.display.flip()
                time.sleep(3)
                level += 1
                break

            pygame.display.flip()
            clock.tick(10)

    while True:
        screen.fill(COLORS["background"])
        end_text = pygame.font.Font(None, 40).render(f"{player_name}, Your total time is: {total_time}s", True, COLORS["end"])
        end_rect = end_text.get_rect(center=(WIDTH // 2, HEIGHT // 3))
        screen.blit(end_text, end_rect)

        restart_text = pygame.font.Font(None, 30).render("Press 'R' to Restart or 'Q' to Quit", True, COLORS["maze_path"])
        restart_rect = restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(restart_text, restart_rect)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    game_loop()
                    return
                elif event.key == pygame.K_q:
                    pygame.quit()
                    return

if __name__ == "__main__":
    game_loop()