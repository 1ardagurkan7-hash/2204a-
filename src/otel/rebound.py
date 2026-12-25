"""E: her karar anında aktif komutlarla yeniden kurulan otel güç takvimi."""

import numpy as np

from otel.dispatch import (
    COMFORT,
    MARGIN,
    NOTICE,
    START,
    STEP,
    STOP,
    Dispatcher,
    W,
    project,
    rank,
    termination,
)

TAIL = 3 * W
DURATION = 2 * STEP


def window_power(power, now, stop):
    """Kısmi ilk pencerenin yalnız kalan kısmı; payda her zaman 15 dk."""
    padded = np.zeros(stop - now + now % W)
    padded[now % W :] = power
    return padded.reshape(-1, W).mean(axis=1)


class ReboundDispatcher(Dispatcher):
    def __init__(self, rate, normal_kw, base_kw, air, sun):
        super().__init__(rate, normal_kw, base_kw, air, sun)
        self.normal = normal_kw
        self.calendar = []
        self.shift = 0.0

    @staticmethod
    def _termination(now, room, state, command, cancelled, missing):
        reason = termination(now, room, state, command, cancelled, missing)
        if not reason and state.temp_c >= room.guest.preference_c + (COMFORT - MARGIN):
            return "konfor payında erken kesme"
        return reason

    def _plan(self, now, start, right, candidates, expected, target, rooms, states):
        if now == NOTICE:
            # Bildirimde otelin ilk pencere tahmini kaydedilir, atama yapılmaz.
            self.decisions.extend(
                dict(row, reason="hazırlık") for _, _, row, _ in candidates.values()
            )
            return expected
        end = min(start + DURATION, STOP)
        stop = right + TAIL + W
        self.slots = list(range(right - W, stop, W))
        self.plan = np.full(len(self.slots), float(self.base_kw))
        self.extra = np.zeros(len(self.slots))
        pool = {}
        for room, state in zip(rooms, states, strict=True):
            if not room.guest:
                continue
            rid = room.room_id
            active_end = self.active.get(rid, {}).get("planned_min", 0)
            ref = project(room, state, now, stop, self.air, self.sun)
            self.plan += window_power(ref.power, now, stop)
            if not active_end and rid not in candidates:
                continue
            release = active_end or end
            trial = project(room, state, now, stop, self.air, self.sun, release)
            diff = np.subtract(trial.power, ref.power)
            delta = window_power(diff, now, stop)
            diff[: release - now] = 0
            tail = window_power(diff.clip(min=0), now, stop)
            if active_end:
                self.plan += delta
                self.extra += tail
                continue
            row = dict(
                candidates[rid][2],
                planned_min=end,
                peak_c=trial.peak_c,
                gain_kw=-delta[0],
                return_kw=tail.max(),
            )
            if trial.peak_c >= room.guest.preference_c + (COMFORT - MARGIN):
                self.decisions.append(dict(row, reason="konfor tahmini"))
            elif row["gain_kw"] <= 0:
                self.decisions.append(dict(row, reason="katkı yok"))
            else:
                pool[rid] = (row, delta, tail)
        return self._reserve(now, expected, target, pool)

    def _reserve(self, now, expected, target, pool):
        self.plan[0] = expected
        peak = max(self.normal.values())
        if now == START:
            self.shift = expected - self.normal[START]
        limits = self.shift + np.minimum(
            peak * 1.005, [self.normal[t] + peak * 0.02 for t in self.slots]
        )
        step = 0
        while pool and self.plan[0] > target:
            step += 1
            options = []
            for rid, (row, delta, _) in list(pool.items()):
                blocked = np.flatnonzero((delta > 0) & (self.plan + delta > limits))
                if blocked.size:
                    i = blocked[0]
                    t = self.slots[i]
                    self.decisions.append(
                        dict(
                            row,
                            selection_step=step,
                            reason=f"dönüş yığılması · {t // 60:02}:{t % 60:02} tavanı aşılır",
                            limit_kw=limits[i],
                            projected_kw=self.plan[i] + delta[i],
                        )
                    )
                    del pool[rid]
                else:
                    options.append(row)
            if not options:
                break
            winner = rank(options)
            rid = winner["room_id"]
            _, delta, tail = pool.pop(rid)
            self.plan += delta
            self.extra += tail
            command = dict(
                winner,
                selection_step=step,
                command_id=len(self.commands) + 1,
                start_min=now,
                reason="seçildi",
            )
            self.commands.append(command)
            self.decisions.append(command)
            self.active[rid] = command
        leftover_reason = "açık kapandı" if step else "açık yok"
        self.decisions.extend(
            dict(row, reason=leftover_reason) for row, _, _ in pool.values()
        )
        for i, t in enumerate(self.slots):
            self.calendar.append(
                dict(
                    time_min=now,
                    window_min=t,
                    planned_kw=self.plan[i],
                    return_kw=self.extra[i],
                    limit_kw=limits[i],
                )
            )
        return self.plan[0]
