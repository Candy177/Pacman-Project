"This actors.py file contains the player and the enemy. This includes the movements , collision and all functions for the moving game characters"
import random
import turtle  
import heapq
from collections import deque
from cons import cel_size, scr_wid, scr_hi, player_move_speed , enemynum,enemyspeed, maze_lvl_start_x,maze_lvl_start_y

class actor(turtle.Turtle):

    def __init__(self) -> None:
        super(). __init__()
        self.hideturtle()
        self.penup()
        self.speed(speed = 0)
    
    
    def get_heading(self) -> int:
        return round(self.heading())


class Player(actor):

    def __init__(self, walls):
        super(). __init__()
        self.showturtle()
        self.shape(name = "assets/pac.gif")
        
        self.state = "stop"
        self.move_speed = player_move_speed
        self.lives = 3
        self.score = 0
        self.walls = walls


    def move(self):
        self.change_shape_directon()
        if self.state != "stop":
            self.forward(distance = self.move_speed)

            if round(number = self.ycor()) > scr_hi / 2 - 2 * cel_size:
                self.sety(y = scr_hi / 2)
            elif round(number = self.ycor()) < -scr_hi / 2:
                self.sety(y = scr_hi / 2 - 2 * cel_size)
            elif round(number = self.xcor()) < -scr_wid / 2:
                self.setx(x = scr_wid / 2)
            elif round(number = self.xcor()) > scr_wid / 2:
                self.setx(x = -scr_wid / 2)

    
    def check_wall_collision(self):
        round_x = round(self.xcor())
        round_y = round(self.ycor())
        heading = self.get_heading()
        half_cell = round(cel_size / 2)

        for x, y in self.walls:
            dx = round_x - x  #How far is pacman from wall x
            dy = round_y - y  #How far is pacman from wall y

            if heading == 0:  # Moving right
                if -half_cell < dx + half_cell < half_cell and -half_cell <= dy <= half_cell:
                    self.setx(x - cel_size)
                    self.state = "stop"
                elif -half_cell < dx + half_cell < half_cell and dy > half_cell and abs(dy) < cel_size:
                    self.sety(y + cel_size)
                elif -half_cell < dx + half_cell < half_cell and dy < -half_cell and abs(dy) < cel_size:
                    self.sety(y - cel_size)

            elif heading == 180:  # Moving left
                if -half_cell < dx - half_cell < half_cell and -half_cell <= dy <= half_cell:
                    self.setx(x + cel_size)
                    self.state = "stop"
                elif -half_cell < dx - half_cell < half_cell and dy > half_cell and abs(dy) < cel_size:
                    self.sety(y + cel_size)
                elif -half_cell < dx - half_cell < half_cell and dy < -half_cell and abs(dy) < cel_size:
                    self.sety(y - cel_size)

            elif heading == 90:  # Moving up
                if -half_cell <= dx <= half_cell and -half_cell < dy + half_cell < half_cell:
                    self.sety(y - cel_size)
                    self.state = "stop"
                elif dx > half_cell and abs(dx) < cel_size and -half_cell < dy + half_cell < half_cell:
                    self.setx(x + cel_size)
                elif dx < -half_cell and abs(dx) < cel_size and -half_cell < dy + half_cell < half_cell:
                    self.setx(x - cel_size)

            elif heading == 270:  # Moving down
                if -half_cell <= dx <= half_cell and -half_cell < dy - half_cell < half_cell:
                    self.sety(y + cel_size)
                    self.state = "stop"
                elif dx > half_cell and abs(dx) < cel_size and -half_cell < dy - half_cell < half_cell:
                    self.setx(x + cel_size)
                elif dx < -half_cell and abs(dx) < cel_size and -half_cell < dy - half_cell < half_cell:
                    self.setx(x - cel_size)


    def turn_right(self) ->None:
        self.setheading(to_angle= 0)
        self.state = "move"

    def turn_left(self) ->None:
        self.setheading(to_angle= 180)
        self.state = "move"

    def turn_up(self) ->None:
        self.setheading(to_angle= 90)
        self.state = "move"

    def turn_down(self) ->None:
        self.setheading(to_angle= 270)
        self.state = "move"
    def reset_speed(self):
        self.move_speed=player_move_speed
    def change_shape_directon(self):
        if self.state != "stop":
            if self.get_heading() == 0:
                self.shape("assets/right.gif")
            elif self.get_heading() == 180:
                self.shape("assets/left.gif")
            elif self.get_heading() == 90:
                self.shape("assets/up.gif")
            elif self.get_heading() == 270:
                self.shape("assets/down.gif")
        else:
            self.shape("assets/pac.gif")
class enemy(actor):
    def __init__(self, start_x,start_y,walls,algorithm="astar"):
        super().__init__()
        self.counter=0
        self.algorithm = algorithm
        self.path = []
        self.showturtle()
        
        
        
        self.goto(start_x,start_y)
        self.state= "move"
        self.walls=walls
        self.move_speed= enemyspeed
    def move(self, player_pos):
        self.counter += 1

        start = self.to_grid(self.xcor(), self.ycor())
        goal = self.to_grid(player_pos[0], player_pos[1])

        if start == goal:
            return

        if self.counter % 20 == 0 or not self.path:
            if self.algorithm == "bfs":
                new_path = self.bfs(start, goal)
            elif self.algorithm == "dfs":
                new_path = self.dfs(start, goal)
            else:
                new_path = self.astar(start, goal)

            if new_path:
                self.path = new_path

        if not self.path:
            return

        target = self.path[0]

        dx = target[0] - self.xcor()
        dy = target[1] - self.ycor()

        dist = (dx**2 + dy**2) ** 0.5

        if dist < self.move_speed:
            self.goto(target)
            self.path.pop(0)
        else:
            self.setx(self.xcor() + self.move_speed * dx / dist)
            self.sety(self.ycor() + self.move_speed * dy / dist)
    def check_wall_collision(self):
        round_x = round(self.xcor())
        round_y = round(self.ycor())
        heading = self.get_heading()
        half_cell = round(cel_size / 2)

        for x, y in self.walls:
            dx = round_x - x  #How far is pacman from wall x
            dy = round_y - y  #How far is pacman from wall y

            if heading == 0:  # Moving right
                if -half_cell < dx + half_cell < half_cell and -half_cell <= dy <= half_cell:
                    self.setx(x - cel_size)
                    self.start_move()
                elif -half_cell < dx + half_cell < half_cell and dy > half_cell and abs(dy) < cel_size:
                    self.sety(y + cel_size)
                elif -half_cell < dx + half_cell < half_cell and dy < -half_cell and abs(dy) < cel_size:
                    self.sety(y - cel_size)

            elif heading == 180:  # Moving left
                if -half_cell < dx - half_cell < half_cell and -half_cell <= dy <= half_cell:
                    self.setx(x + cel_size)
                    self.start_move()
                elif -half_cell < dx - half_cell < half_cell and dy > half_cell and abs(dy) < cel_size:
                    self.sety(y + cel_size)
                elif -half_cell < dx - half_cell < half_cell and dy < -half_cell and abs(dy) < cel_size:
                    self.sety(y - cel_size)

            elif heading == 90:  # Moving up
                if -half_cell <= dx <= half_cell and -half_cell < dy + half_cell < half_cell:
                    self.sety(y - cel_size)
                    self.start_move()
                elif dx > half_cell and abs(dx) < cel_size and -half_cell < dy + half_cell < half_cell:
                    self.setx(x + cel_size)
                elif dx < -half_cell and abs(dx) < cel_size and -half_cell < dy + half_cell < half_cell:
                    self.setx(x - cel_size)

            elif heading == 270:  # Moving down
                if -half_cell <= dx <= half_cell and -half_cell < dy - half_cell < half_cell:
                    self.sety(y + cel_size)
                    self.state = "stop"
                elif dx > half_cell and abs(dx) < cel_size and -half_cell < dy - half_cell < half_cell:
                    self.setx(x + cel_size)
                elif dx < -half_cell and abs(dx) < cel_size and -half_cell < dy - half_cell < half_cell:
                    self.setx(x - cel_size)
    def start_move(self):
        # Calculate right, left, top and bottom cell aorund the enemy
        right_cell = round(self.xcor()) + cel_size, round(self.ycor())
        left_cell = round(self.xcor()) - cel_size, round(self.ycor())
        top_cell = round(self.xcor()), round(self.ycor()) + cel_size
        bottom_cell = round(self.xcor()), round(self.ycor()) - cel_size
        next_possibile_cell = [right_cell, left_cell, top_cell, bottom_cell]
        # Loop through all possible directions
        for cell in next_possibile_cell[:]:
            # Ensure it is not a wall
            if cell in self.walls:
                next_possibile_cell.remove(cell)
        next_cell = random.choice(next_possibile_cell)
        if next_cell == right_cell:
            self.setheading(0)
        elif next_cell == left_cell:
            self.setheading(180)
        elif next_cell == top_cell:
            self.setheading(90)
        elif next_cell == bottom_cell:
            self.setheading(270)
        self.state = "move"
    def to_grid(self, x, y):
        col = round((x - maze_lvl_start_x) / cel_size)
        row = round((maze_lvl_start_y - y) / cel_size)

        grid_x = maze_lvl_start_x + col * cel_size
        grid_y = maze_lvl_start_y - row * cel_size

        return (grid_x, grid_y)
    def get_neighbors(self, pos):
        x, y = pos
        steps = [(30, 0), (-30, 0), (0, 30), (0, -30)]
        result = []

        for dx, dy in steps:
            nxt = (x + dx, y + dy)
            if nxt not in self.walls:
                result.append(nxt)

        return result

    # BFS
    def bfs(self, start, goal):
        queue = deque([start])
        parents = {start: None}

        while queue:
            current = queue.popleft()

            if current == goal:
                path = []
                while current:
                    path.append(current)
                    current = parents[current]
                return path[::-1]

            for n in self.get_neighbors(current):
                if n not in parents:
                    parents[n] = current
                    queue.append(n)

        return []

    # DFS
    def dfs(self, start, goal):
        stack = [(start, [])]
        visited = set()

        while stack:
            current, path = stack.pop()

            if current == goal:
                return path

            if current in visited:
                continue

            visited.add(current)

            for n in self.get_neighbors(current):
                if n not in visited:
                    stack.append((n, path + [n]))

        return []

    # A*
    def heuristic(self, a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def astar(self, start, goal):
        pq = [(0, start, [])]
        visited = set()

        while pq:
            cost, current, path = heapq.heappop(pq)

            if current == goal:
                return path

            if current in visited:
                continue

            visited.add(current)

            for n in self.get_neighbors(current):
                new_cost = len(path) + 1
                priority = new_cost + self.heuristic(n, goal)
                heapq.heappush(pq, (priority, n, path + [n]))

        return []
