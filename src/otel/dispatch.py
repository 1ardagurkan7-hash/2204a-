"""D kontrolü. Saatler gece yarısından itibaren tam dakika cinsindendir."""

from collections import Counter
from dataclasses import dataclass
from math import isfinite

from otel.config import WINDOW_MIN as W
from otel.rooms import Room, RoomState
from tek_oda.config import MINUTE
from tek_oda.experiment import room_step

START, STOP = 12 * 60 + 30, 14 * 60 + 30
NOTICE = START - W
STEP, LIMIT, REST = 5, 15, 15
RETURNS = (STOP, STOP + STEP, STOP + 2 * STEP)
FOLLOW = STOP + 120
RATES = (0.05, 0.10, 0.15)
COMFORT, MARGIN = 1.0, 0.3


def window_mean(completed, remaining):
    """Tamamlanmış ve tahmin edilen dakika güçlerinin ortak ortalaması {kW}."""
    if len(completed) + len(remaining) != W:
        raise ValueError("Bir sabit pencere tam 15 dakika içermeli")
    return (sum(completed) + sum(remaining)) / W


def possible_ends(now):
    if not START <= now < STOP:
        return ()
    groups = tuple(t for t in RETURNS if t <= now + LIMIT)
    return groups or (now + LIMIT,)


@dataclass(frozen=True)
class Projection:
    power: tuple[float, ...]
    peak_c: float
    end_c: float


def project(room: Room, state: RoomState, now, stop, air, sun, command_end=0):
    """Değişmez oda durumundan yalnız tahmin girdileriyle ilerle."""
    ac, temp = state.ac, state.temp_c
    peak = temp
    power = []
    for t in range(now, stop):
        target = room.guest.preference_c + (room.physics.delta if t < command_end else 0)
        temp, ac, _, kw, _ = room_step(room.physics, t * MINUTE, temp, ac, target, air[t], sun[t])
        peak = max(peak, temp)
        power.append(kw)
    return Projection(tuple(power), peak, temp)


def scale(value, values, *, inverse=False):
    lo, hi = min(values), max(values)
    if hi == lo:
        return 1.0
    return (hi - value if inverse else value - lo) / (hi - lo)


def rank(options):
    """Her yeni atamada uygun kümenin sınırları yeniden kurulur."""
    gains = [o["gain_kw"] for o in options]
    loads = [o["previous_c_min"] for o in options]
    elapsed = [o["elapsed_min"] for o in options if o["elapsed_min"] is not None]
    has_never = any(o["elapsed_min"] is None for o in options)
    if has_never and elapsed:
        # Hiç seçilmeyenler (None -> 1.0) yeni dinlenmeden çıkanlardan (REST -> 0.0) kesin üstün olur.
        lo_age = min(min(elapsed), REST)
        hi_age = max(elapsed) + REST
    for o in options:
        age = o["elapsed_min"]
        if age is None:
            age_score = 1.0
        elif has_never:
            age_score = (age - lo_age) / (hi_age - lo_age)
        else:
            age_score = scale(age, elapsed)
        o["score"] = (
            0.5 * scale(o["gain_kw"], gains)
            + 0.3 * scale(o["previous_c_min"], loads, inverse=True)
            + 0.2 * age_score
        )
    return max(options, key=lambda o: (o["score"], -o["room_id"]))


def termination(now, room, state, command, cancelled, missing):
    if cancelled:
        return "iptal"
    if not room.guest or not room.guest.permitted:
        return "izin kaybı"
    if missing or not isfinite(state.temp_c):
        return "eksik veri"
    if state.temp_c >= room.guest.preference_c + COMFORT:
        return "konfor"
    if now >= command["start_min"] + LIMIT:
        return "süre"
    if now >= command["planned_min"]:
        return "planlı dönüş"
    return None


class Dispatcher:
    """Yalnız tamamlanmış sayaç değerlerini, anlık durumu ve tahmini alır."""

    def __init__(self, rate, normal_kw, base_kw, air, sun):
        self.rate = rate
        self.targets = {t: normal_kw[t] * (1 - rate) for t in range(START, STOP, W)}
        self.base_kw, self.air, self.sun = base_kw, air, sun
        self.active = {}
        self.last_end = {}
        self.burden = Counter()
        self.decisions = []
        self.commands = []
        self.estimates = []

    _termination = staticmethod(termination)

    def tick(self, now, rooms, states, completed, *, cancelled=(), missing=()):
        """Önce koru, sonra seç. İptal veya veri kaybı o dakikadaki seçimi de önler."""
        missing_set = set(missing)
        excluded = set(cancelled) | missing_set
        for room, state in zip(rooms, states, strict=True):
            rid = room.room_id
            if rid in self.active:
                cmd = self.active[rid]
                reason = self._termination(now, room, state, cmd, rid in cancelled, rid in missing_set)
                if reason:
                    cmd.update(end_min=now, duration_min=now - cmd["start_min"],
                               end_reason=reason, release_c=state.temp_c)
                    self.last_end[rid] = now
                    del self.active[rid]
        if now == NOTICE or (START <= now < STOP and (now - START) % STEP == 0):
            self._choose(now, rooms, states, completed, excluded, missing_set)
        for room in rooms:
            if room.room_id in self.active:
                self.burden[room.room_id] += room.physics.delta  # {K·dk}, adım 1 dk
        return frozenset(self.active)

    def _choose(self, now, rooms, states, completed, excluded, missing_set=()):
        start = max(now, START)
        left = start - start % W
        right = left + W
        target = self.targets[left]
        # Eksik veya geçersiz sıcaklık bildirilen dolu oda varsa otel gücü tahmin edilmez.
        if any(
            r.guest and (r.room_id in missing_set or not isfinite(s.temp_c))
            for r, s in zip(rooms, states, strict=True)
        ):
            self.estimates.append(dict(time_min=now, window_min=left, target_kw=target,
                                       before_kw=None, forecast_kw=None, gap_kw=None,
                                       reason="eksik veri"))
            return
        # Hazırlıkta 12.15'ten 12.30'a komutsuz tahmin yapılır.
        remaining = [self.base_kw] * (right - start)
        candidates = {}
        for room, state in zip(rooms, states, strict=True):
            if room.guest is None:
                continue
            rid = room.room_id
            active_end = self.active.get(rid, {}).get("planned_min", 0)
            baseline = project(room, state, now, right, self.air, self.sun, active_end)
            future = baseline.power[start - now:]
            remaining = [a + b for a, b in zip(remaining, future, strict=True)]
            age = start - self.last_end[rid] if rid in self.last_end else None
            row = dict(time_min=now, window_min=left, target_kw=target, room_id=rid,
                       temp_c=state.temp_c, preference_c=room.guest.preference_c,
                       normal_end_c=baseline.end_c, previous_c_min=self.burden[rid],
                       elapsed_min=age)
            if rid in excluded or not room.guest.permitted:
                self.decisions.append(dict(row, reason="uygun değil"))
            elif active_end or (age is not None and age < REST):
                self.decisions.append(dict(row, reason="aktif" if active_end else "dinlenme"))
            else:
                candidates[rid] = (room, state, row, sum(future))
        expected = window_mean(completed, remaining)
        initial = expected
        expected = self._plan(now, start, right, candidates, expected, target, rooms, states)
        self.estimates.append(dict(time_min=now, window_min=left, target_kw=target,
                                   before_kw=initial, forecast_kw=expected,
                                   gap_kw=max(0, expected - target)))

    def _step_target(self, now, expected, target):
        # Son pencerede (14.15, 14.20, 14.25) üç dönüş grubuna pay ayır.
        if now == STOP - W and expected > target:
            return max(target, expected - (expected - target) / 3)
        if now == STOP - 2 * STEP and expected > target:
            return max(target, expected - (expected - target) / 2)
        return target

    def _possible_ends(self, start):
        return possible_ends(start)

    def _select(self, options):
        return rank(options)

    def _plan(self, now, start, right, candidates, expected, target, rooms, states):
        if expected > target or now == NOTICE:
            options = self._options(now, start, right, candidates)
            step_target = self._step_target(now, expected, target)
            expected = self._allocate(now, expected, step_target, options)
        else:
            for _, _, row, _ in candidates.values():
                self.decisions.append(dict(row, reason="açık yok"))
        return expected

    def _options(self, now, start, right, candidates):
        pool = {}
        for rid, (room, state, row, reference) in candidates.items():
            choices = {}
            for end in self._possible_ends(start):
                # Komutun tamamı, dönüş ataleti ve mevcut pencerenin kalanı.
                stop = max(right, end + REST)
                ac = state.ac
                if now < start:
                    temp = state.temp_c
                    for t in range(now, start):
                        temp, ac, _, _, _ = room_step(
                            room.physics, t * MINUTE, temp, ac, room.guest.preference_c,
                            self.air[t], self.sun[t],
                        )
                    state_at_start = RoomState(temp, ac)
                else:
                    state_at_start = state
                trial = project(room, state_at_start, start, stop, self.air, self.sun, end)
                gain = (reference - sum(trial.power[:right - start])) / W
                item = dict(row, planned_min=end, peak_c=trial.peak_c, gain_kw=gain)
                if trial.peak_c >= room.guest.preference_c + (COMFORT - MARGIN):
                    self.decisions.append(dict(item, reason="konfor tahmini"))
                else:
                    choices[end] = item
            if choices:
                pool[rid] = choices
        return pool

    def _allocate(self, now, expected, target, pool):
        counts = Counter(c["planned_min"] for c in self.active.values())
        rejected = set()
        step = 0
        while pool:
            step += 1
            options = []
            for choices in pool.values():
                end = min(choices, key=lambda t: (counts[t], t))
                item = choices[end]
                if item["gain_kw"] > 0:
                    options.append(item)
                elif (item["room_id"], end) not in rejected:
                    rejected.add((item["room_id"], end))
                    self.decisions.append(dict(item, selection_step=step, reason="katkı yok"))
            if not options:
                break
            winner = self._select(options)
            if now == NOTICE or expected <= target:
                reason = "hazırlık" if now == NOTICE else "açık kapandı"
                self.decisions.extend(
                    dict(o, selection_step=step, reason=reason) for o in options
                )
                break
            rid = winner["room_id"]
            command = dict(winner, selection_step=step, command_id=len(self.commands) + 1,
                           start_min=now, reason="seçildi")
            self.commands.append(command)
            self.decisions.append(command)
            self.active[rid] = command
            counts[command["planned_min"]] += 1
            expected -= command["gain_kw"]
            del pool[rid]
        return expected
