from gesture import GestureController

gc = GestureController()

while True:
    action = gc.get_action()
    print(action)