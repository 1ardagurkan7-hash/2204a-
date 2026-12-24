"""Örneklemeli termostat ve PI ile sürekli birinci dereceden kapasite tepkisi."""

from dataclasses import dataclass, replace
from math import expm1

from tek_oda.config import MINUTE, Config

__all__ = ["AC", "control", "advance"]


@dataclass(frozen=True, slots=True)
class AC:
    integral_k_min: float = 0.0  # {K·min}
    on: bool = False
    age_s: int = 0  # {s} son anahtarlamadan beri
    q_kw: float = 0.0  # {kW} anlık ısıl kapasite
    target_kw: float = 0.0  # {kW} kompresör hedefi


def control(ac: AC, error: float, cfg: Config) -> AC:
    """Örnekleme anında durum ve hedefi belirle. Hata oda eksi ayardır {K}."""
    demand = cfg.kp * (error + ac.integral_k_min / cfg.ti_min)  # {kW}
    if not ac.on:
        if error < cfg.band or ac.age_s < cfg.min_off_s:
            return ac
        ac = replace(ac, on=True, age_s=0, q_kw=cfg.q_min)
    elif demand <= cfg.q_min and error <= -cfg.band and ac.age_s >= cfg.min_on_s:
        return AC(integral_k_min=ac.integral_k_min)

    target = min(cfg.q_max, max(cfg.q_min, demand))
    # Doygunluktan çıkaran hatayı geçir, doygunluğu artıranı biriktirme.
    integral = ac.integral_k_min
    if not ((demand >= cfg.q_max and error > 0)
            or (demand <= cfg.q_min and error < 0)):
        integral += error * cfg.control_s / MINUTE  # {K·min}
    return replace(ac, integral_k_min=integral, target_kw=target)


def advance(ac: AC, cfg: Config) -> tuple[AC, float, float]:
    """Adım sonu durumunu, ortalama soğutmayı ve elektrik gücünü döndür."""
    age = ac.age_s + cfg.dt_s
    if not ac.on:
        return replace(ac, age_s=age), 0.0, cfg.standby

    # Sabit hedef için üstel yanıtın son değeri ile zaman ortalaması farklıdır.
    x = cfg.dt_s / (cfg.tau_min * MINUTE)  # {1}
    fraction = -expm1(-x)
    end = ac.q_kw + (ac.target_kw - ac.q_kw) * fraction  # {kW}
    mean = ac.target_kw + (ac.q_kw - ac.target_kw) * fraction / x  # {kW}
    # Son iki çıktı sırasıyla ısıl {kW} ve elektriksel {kW} ortalamalarıdır.
    return replace(ac, age_s=age, q_kw=end), mean, mean / cfg.cop
