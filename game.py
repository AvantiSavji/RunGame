import pygame
import random
import time

class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        self.screen = pygame.display.set_mode((400, 600))
        pygame.display.set_caption("Gesture Runner")

        self.clock = pygame.time.Clock()

        self.lanes = [100, 200, 300]

        self.font = pygame.font.SysFont(None, 36)
        self.big_font = pygame.font.SysFont(None, 60)

        self.spawn_delay = 1.2
        self.last_spawn_time = 0

        self.bg_y = 0

        # sounds
        self.jump_sound = pygame.mixer.Sound("assets/JUMP.mp3")
        self.crash_sound = pygame.mixer.Sound("assets/CRASH.mp3")

        self.reset()

    def reset(self):
        self.lane = 1
        self.player_y = 500
        self.velocity = 0
        self.jumping = False

        self.obstacles = []
        self.speed = 6
        self.score = 0

        self.state = "START"

    def spawn_obstacle(self):
        if self.obstacles:
            last_lane = self.obstacles[-1][0]
        else:
            last_lane = -1

        lane = random.choice([i for i in range(3) if i != last_lane])
        self.obstacles.append([lane, 0])

    def update(self, action):

        if self.state == "START":
            if action == "JUMP":
                self.state = "RUNNING"
            return

        if self.state == "GAME_OVER":
            if action == "JUMP":
                self.reset()
            return

        # movement
        if action == "LEFT":
            self.lane = max(0, self.lane - 1)

        elif action == "RIGHT":
            self.lane = min(2, self.lane + 1)

        # jump
        if action == "JUMP" and not self.jumping:
            self.velocity = -12
            self.jumping = True
            self.jump_sound.play()

        # physics
        self.velocity += 0.6
        self.player_y += self.velocity

        if self.player_y >= 500:
            self.player_y = 500
            self.jumping = False

        # spawn control
        current_time = time.time()
        if current_time - self.last_spawn_time > self.spawn_delay:
            self.spawn_obstacle()
            self.last_spawn_time = current_time

        # move obstacles
        for obs in self.obstacles:
            obs[1] += self.speed

        self.obstacles = [obs for obs in self.obstacles if obs[1] < 600]

        # collision
        player_x = self.lanes[self.lane]
        for obs in self.obstacles:
            obs_x = self.lanes[obs[0]]
            obs_y = obs[1]

            if abs(player_x - obs_x) < 40 and abs(self.player_y - obs_y) < 40:
                self.crash_sound.play()
                self.state = "GAME_OVER"

        # difficulty
        self.speed += 0.002

        # score
        self.score += 1

    def draw(self):

        # 🌇 SKY
        self.screen.fill((120, 180, 255))

        if self.state == "START":
            text = self.big_font.render("START", True, (255, 255, 255))
            self.screen.blit(text, (120, 250))

        elif self.state == "GAME_OVER":
            text = self.big_font.render("GAME OVER", True, (255, 0, 0))
            self.screen.blit(text, (70, 250))

        else:
            # 🛣️ CLEAN ROAD
            pygame.draw.rect(self.screen, (40, 40, 40), (50, 0, 300, 600))

            # lane dividers
            for i in range(1, 3):
                pygame.draw.line(self.screen, (255,255,255),
                                 (50 + i*100, 0),
                                 (50 + i*100, 600), 3)

            # dashed center motion
            self.bg_y += self.speed
            if self.bg_y > 40:
                self.bg_y = 0

            for i in range(0, 600, 40):
                pygame.draw.line(
                    self.screen,
                    (255,255,255),
                    (200, i + self.bg_y),
                    (200, i + self.bg_y + 20),
                    3
                )

            # 🧍 PLAYER (simple animation)
            color = (0, 255, 100) if int(time.time()*10)%2==0 else (0, 200, 80)

            pygame.draw.rect(
                self.screen,
                color,
                (self.lanes[self.lane], int(self.player_y), 30, 50),
                border_radius=10
            )

            # shadow
            pygame.draw.ellipse(
                self.screen,
                (30,30,30),
                (self.lanes[self.lane] + 5, 540, 30, 10)
            )

            # 🪵 OBSTACLES (log style)
            for obs in self.obstacles:
                scale = obs[1]/600 + 0.5
                width = int(50*scale)
                height = int(25*scale)

                pygame.draw.rect(
                    self.screen,
                    (139,69,19),
                    (self.lanes[obs[0]], obs[1], width, height),
                    border_radius=8
                )

            # score
            score_text = self.font.render(f"Score: {self.score}", True, (255,255,255))
            self.screen.blit(score_text, (10, 10))

        pygame.display.update()
        self.clock.tick(60)