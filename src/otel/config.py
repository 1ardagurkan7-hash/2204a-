"""1–100 odalı normal koşunun parametreleri. Kaynak docs/parametreler.md."""

from dataclasses import dataclass, field
from math import floor, isfinite

from tek_oda.config import HOUR, MINUTE, PROFILES, Config

__all__ = ["HotelConfig", "DEVELOPMENT_SEEDS", "WINDOW_MIN"]

DEVELOPMENT_SEEDS = tuple(range(1, 11))
TEST_SEEDS = tuple(range(101, 111))
ANTALYA = "Antalya"
WEATHERS = (*PROFILES, ANTALYA)
WINDOW_MIN = 15


@dataclass(frozen=True, slots=True)
class HotelConfig:
    """Oranlar 0–1 aralığındadır. Yük kW, sıcaklıklar °C cinsindendir."""

    room_count: int = 25
    occupancy: float = 0.80
    participation: float = 1.0
    rc_variation: float = 0.30
    preference_c: tuple[float, float] = (22.0, 25.0)
    seed: int = DEVELOPMENT_SEEDS[0]
    reference_rooms: int = 100
    reference_load_kw: float = 40.0
    load_noise: float = 0.05
    room: Config = field(default_factory=Config)
    antalya: bool = False

    def __post_init__(self) -> None:
        for field_name in ("room_count", "reference_rooms", "seed"):
            value = getattr(self, field_name)
            minimum = 0 if field_name == "seed" else 1
            if type(value) is not int or value < minimum:
                raise ValueError(f"{field_name} en az {minimum} olan bir tam sayı olmalı")
        if not isinstance(self.antalya, bool):
            raise ValueError("antalya mantıksal değer olmalı")
        if self.room_count > 100:
            raise ValueError("room_count 1–100 arasında olmalı")
        for field_name in ("occupancy", "participation", "rc_variation", "load_noise"):
            value = getattr(self, field_name)
            if type(value) not in (int, float) or not 0 <= value <= 1:
                raise ValueError(f"{field_name} 0 ile 1 arasında olmalı")
        if self.rc_variation == 1:
            raise ValueError("R/C değişimi 1'den küçük olmalı")
        if (
            type(self.reference_load_kw) not in (int, float)
            or not isfinite(self.reference_load_kw)
            or self.reference_load_kw < 0
        ):
            raise ValueError("Taban yük sonlu ve sıfır veya pozitif olmalı")
        if (
            not isinstance(self.preference_c, tuple)
            or len(self.preference_c) != 2
            or any(type(t) not in (int, float) or not isfinite(t) for t in self.preference_c)
            or self.preference_c[0] > self.preference_c[1]
        ):
            raise ValueError("Tercih aralığı iki sıralı sonlu sıcaklıktan oluşmalı")
        if not isinstance(self.room, Config) or self.room.dt_s != MINUTE:
            raise ValueError("Otel koşusunun oda fiziği 1 dakika adımlı olmalı")
        min_rc = self.room.r * self.room.c * (1 - self.rc_variation) ** 2
        if 2 * min_rc <= self.room.dt_s / HOUR:
            raise ValueError("En düşük R·C odası ileri Euler kararlılık sınırını aşıyor")

    @property
    def occupied_count(self) -> int:
        return floor(self.room_count * self.occupancy + 0.5)

    @property
    def permitted_count(self) -> int:
        return floor(self.occupied_count * self.participation + 0.5)

    @property
    def base_load_kw(self) -> float:
        # Oda sayılarının oranı boyutsuzdur.
        return self.reference_load_kw * (self.room_count / self.reference_rooms)


def scenario(profile, count, seed):
    if profile == ANTALYA:
        return HotelConfig(room_count=count, seed=seed, antalya=True)
    low, high = profile
    return HotelConfig(room_count=count, seed=seed, room=Config(low=low, high=high))
