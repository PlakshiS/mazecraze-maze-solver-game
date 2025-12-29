import pygame
import random
import time
from collections import deque

# Initialize pygame and mixer for sounds
pygame.init()
pygame.mixer.init()

# Constants
BLOCK_SIZE = 35
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# Load sounds
move_sound = pygame.mixer.Sound('move.mp3')
win_sound = pygame.mixer.Sound('win.mp3')
pygame.mixer.music.load('background.mp3')
pygame.mixer.music.play(-1)

# Player class
class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def move(self, dx, dy, maze):
        if 0 <= self.x + dx < len(maze[0]) and 0 <= self.y + dy < len(maze) and maze[self.y + dy][self.x + dx] == 0:
            self.x += dx
            self.y += dy
            move_sound.play()

    def draw(self):
        pygame.draw.rect(screen, RED, (self.x * BLOCK_SIZE, self.y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

# Maze generation
def generate_complex_maze(rows, cols):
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

    for _ in range(rows * cols // 8):
        x = random.randint(1, cols - 2)
        y = random.randint(1, rows - 2)
        if maze[y][x] == 1:
            maze[y][x] = 0

    if not find_path(maze, (1, 1), (rows - 2, cols - 2)):
        return generate_complex_maze(rows, cols)

    return maze

def find_path(maze, start, end):
    rows, cols = len(maze), len(maze[0])
    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    queue = deque([start])
    visited = set()
    visited.add(start)

    while queue:
        x, y = queue.popleft()
        if (x, y) == end:
            return True

        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 <= nx < rows and 0 <= ny < cols and maze[nx][ny] == 0 and (nx, ny) not in visited:
                queue.append((nx, ny))
                visited.add((nx, ny))

    return False

def bfs(maze, start, end):
    rows, cols = len(maze), len(maze[0])
    queue = deque([start])
    visited = set()
    visited.add(start)
    parent_map = {start: None}

    directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    while queue:
        current = queue.popleft()
        if current == end:
            break

        for dx, dy in directions:
            nx, ny = current[0] + dx, current[1] + dy
            if 0 <= nx < rows and 0 <= ny < cols and maze[nx][ny] == 0 and (nx, ny) not in visited:
                queue.append((nx, ny))
                visited.add((nx, ny))
                parent_map[(nx, ny)] = current

    path = []
    while current is not None:
        path.append(current)
        current = parent_map[current]
    path.reverse()

    return path

def draw_maze(maze):
    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            color = BLACK if cell == 1 else WHITE
            pygame.draw.rect(screen, color, (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

def get_player_name():
    global screen  # Declare screen as global
    name = ""
    input_active = True
    font = pygame.font.Font('Montserrat-Bold-Italic.ttf', 25)

    while input_active:
        screen.fill(BLACK)
        title_font = pygame.font.Font('Montserrat-Bold-Italic.ttf', 40)
        title_text = title_font.render("Welcome To MazeCraze!", True, RED)
        title_rect = title_text.get_rect(center=(WIDTH // 2, HEIGHT // 5))
        screen.blit(title_text, title_rect)

        prompt_text = font.render("Enter your name:", True, YELLOW)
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

        name_text = font.render(name, True, WHITE)
        name_rect = name_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(name_text, name_rect)
        pygame.display.flip()

    return name

def game_loop():
    global screen  # Declare screen as global
    levels = 3
    level = 1
    max_rows, max_cols = 11, 11
    total_time = 0

    player_name = get_player_name()
    if not player_name:
        return

    while level <= levels:
        rows, cols = max_rows + (level - 1) * 2, max_cols + (level - 1) * 2
        maze = generate_complex_maze(rows, cols)
        player = Player(1, 1)
        end = (rows - 2, cols - 2)

        # Define WIDTH and HEIGHT here based on maze dimensions
        global WIDTH, HEIGHT
        WIDTH, HEIGHT = cols * BLOCK_SIZE, rows * BLOCK_SIZE
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        clock = pygame.time.Clock()
        start_time = time.time()
        running = True
        solved = False

        while running:
            screen.fill(WHITE)
            draw_maze(maze)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

                if not solved and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        player.move(-1, 0, maze)
                    elif event.key == pygame.K_RIGHT:
                        player.move(1, 0, maze)
                    elif event.key == pygame.K_UP:
                        player.move(0, -1, maze)
                    elif event.key == pygame.K_DOWN:
                        player.move(0, 1, maze)

                    if (player.y, player.x) == end:
                        solved = True
                        path = bfs(maze, (1, 1), end)  # Find the shortest path
                        for step in path:
                            pygame.draw.rect(screen, BLUE, (step[1] * BLOCK_SIZE, step[0] * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

            player.draw()

            pygame.draw.rect(screen, BLUE, (1 * BLOCK_SIZE, 1 * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
            pygame.draw.rect(screen, YELLOW, (end[1] * BLOCK_SIZE, end[0] * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))

            elapsed_time = int(time.time() - start_time)
            font = pygame.font.Font('Montserrat-Bold-Italic.ttf', 18)
            time_text = font.render(f"Level: {level}  Time: {elapsed_time}s", True, BLUE)
            screen.blit(time_text, (10, 10))

            if solved:
                total_time += elapsed_time
                win_sound.play()
                win_text = font.render(f"Level {level} Complete!", True, BLUE)
                win_rect = win_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
                screen.blit(win_text, win_rect)
                pygame.display.flip()
                time.sleep(2)
                level += 1
            pygame.display.flip()
            clock.tick(30)

    # Display final score
    screen.fill(BLACK)
    font = pygame.font.Font('Montserrat-Bold-Italic.ttf', 40)
    score_text = font.render(f"{player_name}, your total time: {total_time} seconds", True, YELLOW)
    score_rect = score_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    screen.blit(score_text, score_rect)
    pygame.display.flip()
    pygame.time.delay(3000)
    pygame.quit()

if __name__ == "__main__":
    game_loop()