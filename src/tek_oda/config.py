"""docs/parametreler.md içindeki temel deney ve cihaz değerleri."""

from dataclasses import dataclass, fields
from math import isfinite

MINUTE = 60  # {s/min}
HOUR = 60 * MINUTE  # {s/h}
# Zaman son ekleri _H ve _h için {h}, _S ve _s için {s}, _min için {min}.
DAY_H = 24
DAY_S = DAY_H * HOUR
PEAK_H = 15
PROFILES = ((27, 37), (29, 40))  # {°C}
START_S = 14 * HOUR
DURATIONS = {"normal": 0, "I": 15 * MINUTE, "tf": 60 * MINUTE}  # {s}
RETURN_S = 120 * MINUTE
FINE_S = 10


@dataclass(frozen=True)
class Config:
    """Tek oda. Zaman alanları birimlerini adlarında taşır."""

    dt_s: int = MINUTE
    control_s: int = MINUTE
    low: float = PROFILES[0][0]
    high: float = PROFILES[0][1]
    daylight_start_h: float = 6
    daylight_end_h: float = 18
    r: float = 25  # {K/kW}
    c: float = 0.5  # {kWh/K}
    qi: float = 0.15  # {kW}
    solar_peak: float = 0.4  # {kW}
    setpoint: float = 23  # {°C}
    delta: float = 1  # {K}
    q_min: float = 0.6  # {kW} ısıl
    q_max: float = 3.0  # {kW} ısıl
    cop: float = 3  # {1}
    standby: float = 0.01  # {kW} elektrik
    kp: float = 1  # {kW/K}
    ti_min: float = 20
    tau_min: float = 3
    band: float = 0.5  # {K}
    min_on_s: int = 3 * MINUTE
    min_off_s: int = 3 * MINUTE

    def __post_init__(self) -> None:
        for field in fields(self):
            value = getattr(self, field.name)
            if type(value) not in (int, float) or not isfinite(value):
                raise ValueError(f"{field.name} sonlu bir sayı olmalı")
            if field.name.endswith("_s") and (type(value) is not int or value <= 0):
                raise ValueError(f"{field.name} pozitif tam saniye olmalı")
        if self.control_s % self.dt_s or any(
            t % self.control_s for t in (DAY_S, START_S, *DURATIONS.values())
        ):
            raise ValueError("Fizik adımı kontrolü, kontrol adımı takvimi tam bölmeli")
        if not 0 <= self.daylight_start_h < self.daylight_end_h <= DAY_H:
            raise ValueError("Gündüz saatleri aynı gün içinde sıralı olmalı")
        if self.low >= self.high or not 0 < self.q_min <= self.q_max:
            raise ValueError("Dış hava veya kapasite sınırları geçersiz")
        if min(self.r, self.c, self.kp, self.ti_min, self.tau_min,
               self.cop, self.band, self.delta) <= 0:
            raise ValueError("Isıl ve kontrol katsayıları pozitif olmalı")
        if min(self.qi, self.solar_peak, self.standby) < 0:
            raise ValueError("Kazanç ve bekleme gücü negatif olamaz")
        if 2 * self.r * self.c <= self.dt_s / HOUR:
            raise ValueError("İleri Euler kararlılığı için 2·R·C > dt_s/saat olmalı")
