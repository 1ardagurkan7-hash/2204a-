"""Oda, misafir ve çalışma durumları."""

from dataclasses import dataclass, replace

import numpy as np

from otel.config import HotelConfig
from tek_oda.config import Config
from tek_oda.controller import AC

__all__ = ["Guest", "Room", "RoomState", "generate_rooms"]


@dataclass(frozen=True, slots=True)
class Guest:
    preference_c: float
    permitted: bool


@dataclass(frozen=True, slots=True)
class Room:
    room_id: int
    physics: Config
    guest: Guest | None

    @property
    def initial_c(self) -> float:
        return self.physics.setpoint


@dataclass(frozen=True, slots=True)
class RoomState:
    temp_c: float
    ac: AC


def generate_rooms(cfg: HotelConfig) -> tuple[Room, ...]:
    """Verilen tohumdan sabit sayıda dolu ve izinli oda üret."""
    physical_seed, guest_seed = np.random.SeedSequence(cfg.seed).spawn(2)
    physical = np.random.default_rng(physical_seed)
    guests = np.random.default_rng(guest_seed)
    order = guests.permutation(cfg.room_count)
    occupied = set(order[:cfg.occupied_count])
    permitted = set(order[:cfg.permitted_count])
    low, high = 1 - cfg.rc_variation, 1 + cfg.rc_variation
    r_factors, c_factors = physical.uniform(low, high, size=(2, cfg.room_count))
    preferences = guests.uniform(*cfg.preference_c, size=cfg.room_count)
    rooms = []
    for index in range(cfg.room_count):
        guest = Guest(float(preferences[index]), index in permitted) if index in occupied else None
        physics = replace(
            cfg.room,
            r=cfg.room.r * float(r_factors[index]),
            c=cfg.room.c * float(c_factors[index]),
            setpoint=guest.preference_c if guest else cfg.room.setpoint,
            qi=cfg.room.qi if guest else 0.0,
        )
        rooms.append(Room(index + 1, physics, guest))
    return tuple(rooms)
