"""E: her karar anında aktif komutlarla yeniden kurulan otel güç takvimi."""

from dataclasses import dataclass

import numpy as np

from otel.dispatch import (
    possible_ends,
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
MAX_DURATION = 15
POST_STOP = 60  # 14:30-15:30


@dataclass(frozen=True)
class ReboundParameters:
    post_margin: float
    return_weight: float
    spread_weight: float
    event_margin: float = 0.20


def window_power(power, now, stop):
    """Kısmi ilk pencerenin yalnız kalan kısmı; payda her zaman 15 dk."""
    padded = np.zeros(stop - now + now % W)
    padded[now % W :] = power
    return padded.reshape(-1, W).mean(axis=1)


class ReboundDispatcher(Dispatcher):
    parameters = ReboundParameters(0.06, 0.8, 2.0, -0.015)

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

    def _possible_releases(self, start):
        """D ile uyumlu ve STOP sonrası kademeli bitişler."""
        ends = list(possible_ends(start))
        # ek olarak biraz daha yay
        extra = [STOP + k*STEP for k in range(1, 7)]
        for e in extra:
            if e not in ends and e <= STOP + POST_STOP:
                ends.append(e)
        return sorted(set(ends)) or [min(start + DURATION, STOP)]

    def _plan(self, now, start, right, candidates, expected, target, rooms, states):
        if now == NOTICE:
            # Bildirimde otelin ilk pencere tahmini kaydedilir, atama yapılmaz.
            self.decisions.extend(
                dict(row, reason="hazırlık") for _, _, row, _ in candidates.values()
            )
            return expected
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
            if active_end:
                release = active_end
                trial = project(room, state, now, stop, self.air, self.sun, release)
                diff = np.subtract(trial.power, ref.power)
                delta = window_power(diff, now, stop)
                diff[: release - now] = 0
                tail = window_power(diff.clip(min=0), now, stop)
                self.plan += delta
                self.extra += tail
                continue
            # Aday için birden fazla release dene
            variants = []
            for release in self._possible_releases(start):
                trial = project(room, state, now, stop, self.air, self.sun, release)
                diff = np.subtract(trial.power, ref.power)
                delta = window_power(diff, now, stop)
                diff_tail = diff.copy()
                diff_tail[: release - now] = 0
                tail = window_power(diff_tail.clip(min=0), now, stop)
                # Kazanç: release'e kadar olan pencerelerdeki net azaltım (dönüş event içindeyse cezalandırır)
                rel_slot = max(0, (release - self.slots[0]) // W)
                pre_mask = np.arange(len(delta)) < rel_slot
                gain = -delta[pre_mask].sum() if pre_mask.any() else -delta[0]
                row = dict(
                    candidates[rid][2],
                    planned_min=release,
                    peak_c=trial.peak_c,
                    gain_kw=gain,
                    return_kw=float(tail.max()) if tail.size else 0.0,
                )
                if trial.peak_c >= room.guest.preference_c + (COMFORT - MARGIN):
                    continue  # bu release elenir, diğerleri denenebilir
                if gain <= 0:
                    continue
                variants.append((row, delta, tail))
            if variants:
                pool[rid] = variants
            # aksi halde _reserve leftover "açık yok" yazar
        return self._reserve(now, expected, target, pool)

    def _reserve(self, now, expected, target, pool):
        self.plan[0] = expected
        peak = max(self.normal.values()) if self.normal else 0.0
        if now == START:
            self.shift = expected - self.normal[START]
        # Olay pencerelerinde yüksek tavan (indirimi engelleme), dönüşte kontrollü pay
        limits_list = []
        for t in self.slots:
            base = self.shift + self.normal.get(t, peak)
            if t < STOP:
                limits_list.append(base + peak * self.parameters.event_margin)
            else:
                limits_list.append(base + peak * self.parameters.post_margin)
        limits = np.array(limits_list)
        step = 0
        end_counts = {}
        while pool and self.plan[0] > target:
            step += 1
            options = []
            blocked_rids = []
            chosen_variant = {}
            for rid, variants in list(pool.items()):
                viable = []
                for row, delta, tail in variants:
                    blocked_idx = np.flatnonzero((delta > 0) & (self.plan + delta > limits))
                    if blocked_idx.size == 0:
                        viable.append((row, delta, tail))
                if not viable:
                    row, delta, tail = variants[0]
                    blocked_idx = np.flatnonzero((delta > 0) & (self.plan + delta > limits))
                    i = blocked_idx[0] if blocked_idx.size else 0
                    t = self.slots[i]
                    self.decisions.append(
                        dict(
                            row,
                            selection_step=step,
                            reason=f"dönüş yığılması · {t // 60:02}:{t % 60:02} tavanı aşılır",
                            limit_kw=float(limits[i]),
                            projected_kw=float(self.plan[i] + delta[i]),
                        )
                    )
                    blocked_rids.append(rid)
                else:
                    # Yayılım için düşük sayılı bitiş + yüksek gain tercih
                    def score(v):
                        end = v[0]["planned_min"]
                        return (
                            v[0]["gain_kw"]
                            - self.parameters.return_weight * v[0]["return_kw"]
                            - self.parameters.spread_weight * end_counts.get(end, 0)
                        )
                    best = max(viable, key=score)
                    options.append(best[0])
                    chosen_variant[rid] = best
            for rid in blocked_rids:
                del pool[rid]
            if not options:
                break
            winner = rank(options)
            rid = winner["room_id"]
            row, delta, tail = chosen_variant[rid]
            del pool[rid]
            self.plan += delta
            self.extra += tail
            end_counts[row["planned_min"]] = end_counts.get(row["planned_min"], 0) + 1
            command = dict(
                winner,
                planned_min=row["planned_min"],  # seçilen release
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
            dict(row, reason=leftover_reason) for variants in pool.values() for row, _, _ in variants[:1]
        )
        for i, t in enumerate(self.slots):
            self.calendar.append(
                dict(
                    time_min=now,
                    window_min=t,
                    planned_kw=float(self.plan[i]),
                    return_kw=float(self.extra[i]),
                    limit_kw=float(limits[i]),
                )
            )
        return self.plan[0]
