from circleshape import CircleShape
from constants import ASTEROID_MIN_RADIUS
from logger import log_event
import pygame
import random

class Asteroid(CircleShape):
    def __init__(self, x, y, radius):
        super().__init__(x, y, radius)

    def draw(self, screen):
        pygame.draw.circle(screen, color="white", center=self.position, radius=self.radius)

    def update(self, dt):
        self.position+=(self.velocity*dt)
    
    def split(self):
        if self.radius > ASTEROID_MIN_RADIUS:
            self.kill()
            log_event("asteroid_split")
            angle = random.uniform(20, 50)
            newVector1 = self.velocity.rotate(angle)
            newVector2 = self.velocity.rotate(angle*-1)
            newRadius = self.radius - ASTEROID_MIN_RADIUS
            newAstroid1 = Asteroid(self.position.x, self.position.y, newRadius)
            newAstroid2 = Asteroid(self.position.x, self.position.y, newRadius)
            newAstroid1.velocity = newVector1 * 1.2
            newAstroid2.velocity = newVector2 * 1.2
