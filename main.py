"""entire game is here"""
import turtle
import random
import pygame
from cons import scr_hi,scr_wid,cel_size,enemynum
from renderer import Wall, Pellet, Powerup,UiPen
from actors import Player,enemy

def init_screen() -> turtle.Screen:
    screen= turtle.Screen()
    screen.tracer(0)
    screen.title("Pacman")
    screen.setup(width=scr_wid+10, height=scr_hi+10)
    screen.bgcolor("black")
    return screen

def bind_controls(screen , player):
    screen.listen()
    screen.onkeypress(player.turn_right , "d")
    screen.onkeypress(player.turn_left , "a")
    screen.onkeypress(player.turn_up , "w")
    screen.onkeypress(player.turn_down , "s")


def game_loop(screen, player, score_pen, lives_pen, pellet_pen, power_pen, player_start_x, player_start_y,enemies):
    # Update score, lives and game messages

    score_pen.write_score(player.score, player.lives, pellet_pen.stamps, power_pen.stamps)
    lives_pen.write_lives(player.lives, pellet_pen.stamps, power_pen.stamps)
    # Collision: player-pellet
    for (px, py), stamp_id in list(pellet_pen.stamps.items()):
        if player.distance(px, py) < cel_size / 2 and (px, py) != (player_start_x, player_start_y):
            pellet_pen.clearstamp(stamp_id)
            del pellet_pen.stamps[(px, py)]
            player.score += 2
        # Skip points on game start from first pellet
        elif player.distance(px, py) < cel_size / 2 and (px, py) == (player_start_x, player_start_y):
            pellet_pen.clearstamp(stamp_id)
            del pellet_pen.stamps[(px, py)]
    # Collision: player-power pellet
    for (px, py), stamp_id in list(power_pen.stamps.items()):
        if player.distance(px, py) < cel_size / 2:
            power_pen.clearstamp(stamp_id)
            del power_pen.stamps[(px, py)]
            player.score += 50
            # Speed boost
            player.move_speed += 3
            screen.ontimer(player.reset_speed, 3000)
    # Update player
    playposition=[player.xcor(), player.ycor()]
    player.move()
    player.check_wall_collision()
    for enemy in enemies:
        enemy.move(playposition)
        enemy.check_wall_collision()
        # Collision: player-enemy
        if enemy.distance(player) < cel_size / 2:
            player.goto(random.choice(pellet_pen.pellets))
            player.lives -= 1
    if len(power_pen.stamps) == 0 and len(pellet_pen.stamps) == 0:
        player.state = "stop"
        for enemy in enemies:
            enemy.hideturtle()
            enemy.state = "stop"
        screen.ontimer(screen.bye, 3000)
    # Game over - stop everything and close the game
    if player.lives == 0:
        player.state = "stop"
        player.hideturtle()
        for enemy in enemies:
            enemy.state = "stop"
        screen.ontimer(screen.bye, 3000)
    screen.update()
    screen.ontimer(lambda : game_loop(screen, player, score_pen, lives_pen, pellet_pen, power_pen, player_start_x, player_start_y,enemies), 30)

def main():
    screen=init_screen()
    wall_pen=Wall()
    pellet_pen=Pellet()
    power_pen=Powerup()
    ui_pen = UiPen()
    score_pen = UiPen()
    lives_pen = UiPen()

    wall_pen.draw()
    walls = wall_pen.walls
    pellet_pen.draw()
    power_pen.draw()
    
    # Player starting posistion(on random pellet)
    player_start_coor = random.choice(seq = pellet_pen.pellets)
    player_start_x =  player_start_coor[0]
    player_start_y =  player_start_coor[1]
  
    enemies = []
    for i in range(enemynum):
        enemy_start_x, enemy_start_y = random.choice(pellet_pen.pellets)
        enemy_obj = enemy(enemy_start_x, enemy_start_y, walls)
        enemies.append(enemy_obj)
    player = Player(walls)
    player.goto(player_start_x , player_start_y)
    bind_controls(screen , player)

    game_loop(screen, player, score_pen, lives_pen, pellet_pen, power_pen, player_start_x, player_start_y, enemies)
    screen.mainloop()
    

if __name__=="__main__":
    main()