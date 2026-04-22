from gesture import GestureController
from game import Game
import time

gesture = GestureController()
game = Game()

last_action_time = 0
cooldown = 0.4

while True:
    action = gesture.get_action()
    current_time = time.time()

    if action in ["LEFT", "RIGHT"]:
        if current_time - last_action_time > cooldown:
            game.update(action)
            last_action_time = current_time
        else:
            game.update("NONE")
    else:
        game.update(action)

    game.draw()