"""entire game is here"""
import turtle
import random
import tkinter as tk
import winsound
from cons import scr_hi, scr_wid, cel_size, enemynum
from renderer import Wall, Pellet, Powerup, UiPen
from actors import Player, enemy

# ── Global state shared between tkinter buttons and game loop ──────────────
current_algorithm = "astar"
try_again_requested = False
# ──────────────────────────────────────────────────────────────────────────

SIDEBAR_W = 160


def safe_pellet_choice(pellets, exclude_positions, walls_set, min_dist=90):
    """Return a pellet position that is not a wall and not too close to excluded spots."""
    shuffled = list(pellets)
    random.shuffle(shuffled)
    for px, py in shuffled:
        if (px, py) in walls_set:
            continue
        too_close = any(
            abs(px - ex) + abs(py - ey) < min_dist
            for ex, ey in exclude_positions
        )
        if not too_close:
            return (px, py)
    # Fallback: first non-wall pellet
    for px, py in shuffled:
        if (px, py) not in walls_set:
            return (px, py)
    return shuffled[0]


def bind_controls(screen, player):
    screen.listen()
    screen.onkeypress(player.turn_right, "d")
    screen.onkeypress(player.turn_left,  "a")
    screen.onkeypress(player.turn_up,    "w")
    screen.onkeypress(player.turn_down,  "s")


def build_sidebar(tk_root, algo_info):
    """Create the sidebar with algorithm buttons inside turtle's Tk window."""
    sb = tk.Frame(tk_root, bg="#0a0a0a", width=SIDEBAR_W)
    sb.place(x=0, y=0, width=SIDEBAR_W, height=scr_hi + 10)

    tk.Label(sb, text=" Ghosts\nAlgorithm", font=("Courier", 13, "bold"),
             bg="#0a0a0a", fg="#FFD700", justify="center").place(relx=0.5, y=30, anchor="n")

    tk.Frame(sb, bg="#FFD700", height=2, width=130).place(relx=0.5, y=90, anchor="center")

    info_label = tk.Label(sb, text=algo_info["astar"],
                          font=("Courier", 9), bg="#0a0a0a", fg="#888888",
                          justify="center")
    info_label.place(relx=0.5, y=315, anchor="n")

    buttons = {}

    btn_style = dict(font=("Courier", 12, "bold"), width=9, bd=2,
                     cursor="hand2", activeforeground="#0a0a0a",
                     relief="raised", pady=8)

    colors = {"bfs": "#00BFFF", "dfs": "#FF6B35", "astar": "#7CFF50"}

    def set_algo(algo):
        global current_algorithm
        current_algorithm = algo
        for a, btn in buttons.items():
            if a == algo:
                btn.config(bg=colors[algo], fg="#0a0a0a", relief="sunken")
            else:
                btn.config(bg="#1a1a2e", fg="#888888", relief="raised")
        info_label.config(text=algo_info[algo])

    bfs_btn = tk.Button(sb, text="BFS", bg="#1a1a2e", fg="#888888",
                        activebackground="#00BFFF",
                        command=lambda: set_algo("bfs"), **btn_style)
    bfs_btn.place(relx=0.5, y=115, anchor="n")
    buttons["bfs"] = bfs_btn

    dfs_btn = tk.Button(sb, text="DFS", bg="#1a1a2e", fg="#888888",
                        activebackground="#FF6B35",
                        command=lambda: set_algo("dfs"), **btn_style)
    dfs_btn.place(relx=0.5, y=175, anchor="n")
    buttons["dfs"] = dfs_btn

    astar_btn = tk.Button(sb, text="A*", bg="#7CFF50", fg="#0a0a0a",
                          activebackground="#7CFF50",
                          command=lambda: set_algo("astar"), **btn_style)
    astar_btn.place(relx=0.5, y=235, anchor="n")
    buttons["astar"] = astar_btn

    tk.Frame(sb, bg="#333333", height=1, width=130).place(relx=0.5, y=305, anchor="center")
    tk.Frame(sb, bg="#333333", height=1, width=130).place(relx=0.5, y=375, anchor="center")

    tk.Label(sb, text="CONTROLS", font=("Courier", 9, "bold"),
             bg="#0a0a0a", fg="#555555").place(relx=0.5, y=385, anchor="n")
    tk.Label(sb, text="W A S D", font=("Courier", 11, "bold"),
             bg="#0a0a0a", fg="#FFD700").place(relx=0.5, y=408, anchor="n")


def build_try_again_btn(tk_root):
    """Create the Try Again button (hidden by default)."""
    def on_click():
        global try_again_requested
        try_again_requested = True

    btn = tk.Button(
        tk_root,
        text="TRY AGAIN",
        font=("Courier", 18, "bold"),
        bg="#FFD700", fg="#0a0a0a",
        activebackground="#FFF176",
        cursor="hand2",
        padx=24, pady=14,
        bd=0, relief="flat",
        command=on_click
    )

    def show():
        # Center over the game canvas (offset by sidebar width)
        cx = SIDEBAR_W + (scr_wid + 10) // 2
        cy = (scr_hi + 10) // 2
        btn.place(x=cx, y=cy, anchor="center")
        btn.lift()

    def hide():
        btn.place_forget()

    btn.show = show
    btn.hide = hide
    return btn


def run_loop(screen, player, score_pen, lives_pen, pellet_pen, power_pen,
             player_start_x, player_start_y, enemies, walls_set, ta_btn):
    """Main game loop."""
    global try_again_requested, current_algorithm

    # Try Again was pressed — restart
    if try_again_requested:
        try_again_requested = False
        ta_btn.hide()
        do_restart(screen, ta_btn)
        return
    

    # Sync algorithm live
    for e in enemies:
        if e.algorithm != current_algorithm:
            e.algorithm = current_algorithm
            e.path = []

    score_pen.write_score(player.score, player.lives, pellet_pen.stamps, power_pen.stamps)
    lives_pen.write_lives(player.lives, pellet_pen.stamps, power_pen.stamps)

    # Pellet collision
    for (px, py), stamp_id in list(pellet_pen.stamps.items()):
        if player.distance(px, py) < cel_size / 2:
            pellet_pen.clearstamp(stamp_id)
            winsound.PlaySound("assets/eat.wav", winsound.SND_ASYNC)
            del pellet_pen.stamps[(px, py)]
            if (px, py) != (player_start_x, player_start_y):
                player.score += 2

    # Power pellet collision
    for (px, py), stamp_id in list(power_pen.stamps.items()):
        if player.distance(px, py) < cel_size / 2:
            power_pen.clearstamp(stamp_id)
            winsound.PlaySound("assets/eat.wav", winsound.SND_ASYNC)
            del power_pen.stamps[(px, py)]
            player.score += 50
            player.move_speed += 3
            screen.ontimer(player.reset_speed, 3000)

    # Move player
    player_pos = [player.xcor(), player.ycor()]
    player.move()
    player.check_wall_collision()

    # Move enemies + player-enemy collision
    for e in enemies:
        e.move(player_pos)
        e.check_wall_collision()
        
        if e.distance(player) < cel_size / 2:
            # Respawn player safely away from all enemies
            winsound.PlaySound("assets/death.wav", winsound.SND_ASYNC)
            enemy_positions = [(en.xcor(), en.ycor()) for en in enemies]
            safe_pos = safe_pellet_choice(
                pellet_pen.pellets, enemy_positions, walls_set, min_dist=90
            )
            player.goto(safe_pos[0], safe_pos[1])
            player.state = "stop"
            player.lives -= 1

    # Win
    if len(power_pen.stamps) == 0 and len(pellet_pen.stamps) == 0:
        player.state = "stop"
        for e in enemies:
            e.hideturtle()
            e.state = "stop"
        screen.ontimer(screen.bye, 3000)
        return

    # Game over
    if player.lives <= 0:
        player.state = "stop"
        player.hideturtle()
        for e in enemies:
            e.state = "stop"
            e.hideturtle()
        screen.update()
        ta_btn.show()
        # Poll for Try Again
        screen.ontimer(lambda: _poll_restart(screen, ta_btn), 100)
        return

    screen.update()
    screen.ontimer(lambda: run_loop(screen, player, score_pen, lives_pen,
                                    pellet_pen, power_pen,
                                    player_start_x, player_start_y,
                                    enemies, walls_set, ta_btn), 30)


def _poll_restart(screen, ta_btn):
    """Keep polling until Try Again is pressed."""
    global try_again_requested
    if try_again_requested:
        try_again_requested = False
        ta_btn.hide()
        do_restart(screen, ta_btn)
    else:
        screen.ontimer(lambda: _poll_restart(screen, ta_btn), 100)


def do_restart(screen, ta_btn):
    """Clear and restart the game fresh."""
    screen.clearscreen()
    screen.bgcolor("black")
    screen.tracer(0)

    wall_pen  = Wall()
    pellet_pen = Pellet()
    power_pen  = Powerup()
    score_pen  = UiPen()
    lives_pen  = UiPen()

    wall_pen.draw()
    walls     = wall_pen.walls
    walls_set = set(map(tuple, walls))
    pellet_pen.draw()
    power_pen.draw()

    start = random.choice(seq=pellet_pen.pellets)
    psx, psy = start

    enemies = []
    occupied = [(psx, psy)]
    enemy_colors = ["assets/green_enemy.gif", "assets/pink_enemy.gif", "assets/red_enemy.gif", "assets/red_enemy.gif"]
    for i in range(enemynum):
        ex, ey = safe_pellet_choice(pellet_pen.pellets, occupied, walls_set, min_dist=90)
        occupied.append((ex, ey))
        e = enemy(ex, ey, walls, algorithm=current_algorithm)
        e.shape(enemy_colors[i % len(enemy_colors)])
        enemies.append(e)
    player = Player(walls)
    player.goto(psx, psy)
    bind_controls(screen, player)

    run_loop(screen, player, score_pen, lives_pen, pellet_pen, power_pen,
             psx, psy, enemies, walls_set, ta_btn)


def main():
    algo_info = {
        "bfs":   "Shortest path",
        "dfs":   "Deep search",
        "astar": "Smart",
    }


    # Init turtle screen with extra width for sidebar
    screen = turtle.Screen()
    screen.tracer(0)
    screen.title("Pacman — Ghost AI")
    screen.setup(width=scr_wid + SIDEBAR_W + 10, height=scr_hi + 10)
    screen.bgcolor("black")

    screen.register_shape("assets/pac.gif")
    screen.register_shape("assets/up.gif")
    screen.register_shape("assets/down.gif")
    screen.register_shape("assets/left.gif")
    screen.register_shape("assets/right.gif")
    screen.register_shape("assets/green_enemy.gif")
    screen.register_shape("assets/pink_enemy.gif")
    screen.register_shape("assets/red_enemy.gif")
    screen.register_shape("assets/wall.gif")
    # Get the underlying Tk root from turtle's canvas
    tk_root = screen.getcanvas().winfo_toplevel()
    tk_root.configure(bg="#0a0a0a")

    # Shift the turtle canvas to the right to make room for sidebar
    turtle_canvas = screen.getcanvas()
    turtle_canvas.place(x=SIDEBAR_W, y=0, width=scr_wid + 10, height=scr_hi + 10)

    # Build sidebar and Try Again button
    build_sidebar(tk_root, algo_info)
    ta_btn = build_try_again_btn(tk_root)

    # Build initial game objects
    wall_pen   = Wall()
    pellet_pen = Pellet()
    power_pen  = Powerup()
    score_pen  = UiPen()
    lives_pen  = UiPen()

    wall_pen.draw()
    walls= wall_pen.walls
    walls_set = set(map(tuple, walls))
    pellet_pen.draw()
    power_pen.draw()

    start = random.choice(seq=pellet_pen.pellets)
    psx, psy = start

    enemies = []
    
    occupied = [(psx, psy)]
    enemy_colors = ["assets/green_enemy.gif", "assets/pink_enemy.gif", "assets/red_enemy.gif", "assets/red_enemy.gif"]
    for i in range(enemynum):
        ex, ey = safe_pellet_choice(pellet_pen.pellets, occupied, walls_set, min_dist=90)
        occupied.append((ex, ey))
        e = enemy(ex, ey, walls, algorithm=current_algorithm)
        e.shape(enemy_colors[i % len(enemy_colors)])
        enemies.append(e)

    player = Player(walls)
    player.goto(psx, psy)
    bind_controls(screen, player)
    
    run_loop(screen, player, score_pen, lives_pen, pellet_pen, power_pen,
             psx, psy, enemies, walls_set, ta_btn)

    screen.mainloop()


if __name__ == "__main__":
    main()
