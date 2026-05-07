import math
import random
from dataclasses import dataclass
from typing import List

import pygame


@dataclass(frozen=True)
class Particle:
    pos: tuple
    velocity: tuple
    color: tuple
    lifetime: int
    size: int


class ParticleSystem:
    def __init__(self):
        self.particles: List[Particle] = []
        self._to_add: List[Particle] = []

    def add(self, pos, velocity, color, lifetime: int = 30, size: int = 3):
        self._to_add.append(Particle(pos, velocity, color, lifetime, size))

    def update(self):
        self.particles.extend(self._to_add)
        self._to_add.clear()
        updated = []
        for p in self.particles:
            new_pos = (p.pos[0] + p.velocity[0], p.pos[1] + p.velocity[1])
            new_vel = (p.velocity[0] * 0.95, p.velocity[1] * 0.95)
            new_life = p.lifetime - 1
            if new_life > 0:
                updated.append(Particle(new_pos, new_vel, p.color, new_life, p.size))
        self.particles = updated

    def render(self, surf, offset=(0, 0)):
        for p in self.particles:
            radius = max(1, p.size * p.lifetime // 30)
            pygame.draw.circle(
                surf,
                p.color[:3],
                (int(p.pos[0] - offset[0]), int(p.pos[1] - offset[1])),
                radius,
            )
