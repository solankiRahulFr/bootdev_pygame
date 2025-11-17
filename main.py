import pygame
from constants import SCREEN_HEIGHT, SCREEN_WIDTH
from logger import log_state, log_event
from player import Player
from asteroid import Asteroid
from asteroidfield import AsteroidField
from shot import Shot
import sys

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
ClockObject = pygame.time.Clock()
dt=0
x = SCREEN_WIDTH / 2
y = SCREEN_HEIGHT / 2
updatable  = pygame.sprite.Group()
drawable  = pygame.sprite.Group()
asteroids  = pygame.sprite.Group()
shots = pygame.sprite.Group()
Player.containers = (updatable, drawable)
Asteroid.containers = (asteroids, updatable, drawable)
AsteroidField.containers = (updatable)
Shot.containers = (shots, updatable, drawable)
newAsteroidFieldOb = AsteroidField()
player=Player(x, y)

def main():
    while True:
        screen.fill("black")
        for things in drawable:
            things.draw(screen)
        pygame.display.flip()
        log_state()
        deltaTime = ClockObject.tick(60)
        dt=deltaTime/1000
        updatable.update(dt)
        for asteroid in asteroids:
            if player.collides_with(asteroid):
                log_event("player_hit")
                print("Game over!")
                sys.exit()
        updatable.update(dt)
        for asteroid in asteroids:
            for shot in shots:
                if shot.collides_with(asteroid):
                    log_event("asteroid_shot")
                    shot.kill()
                    asteroid.split()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return


if __name__ == "__main__":
    main()
