"""F0 ve F için ortak trafo bütçesi ve kayan ufuklu oda seçimi."""

from functools import partial

import numpy as np

from otel.dispatch import COMFORT, MARGIN, NOTICE, STEP, STOP, W, project
from otel.grid_profile import RATED_KW, external_kw
from otel.rebound import ReboundDispatcher

RESERVE_KW = 2.0
HORIZON = 4 * W
CANDIDATE_LIMIT = 15
START_LIMIT = 2


def controller(grid, predictive=True):
    return partial(GridDispatcher, grid=grid, predictive=predictive)


class GridDispatcher(ReboundDispatcher):
    def __init__(self, rate, normal_kw, base_kw, air, sun, *, grid, predictive):
        super().__init__(rate, normal_kw, base_kw, air, sun)
        self.predictive = predictive
        self.budget = RATED_KW - external_kw(grid) - RESERVE_KW

    def _plan(self, now, start, right, candidates, expected, target, rooms, states):
        goal = max(target, self.budget[start:right].mean())
        if now == NOTICE or expected <= goal:
            self.decisions.extend(
                dict(row, reason="hazırlık" if now == NOTICE else "bütçe yeterli")
                for _, _, row, _ in candidates.values()
            )
            return expected
        stop = now + HORIZON
        plan = np.full(HORIZON, float(self.base_kw))
        references = {}
        for room, state in zip(rooms, states, strict=True):
            if room.guest:
                ref = project(room, state, now, stop, self.air, self.sun)
                plan += ref.power
                references[room.room_id] = ref.power
        limits = self.budget[now:stop]
        span = HORIZON if self.predictive else STEP

        def loss(power):
            risk = np.maximum(power[:span] - limits[:span], 0)
            recovery = risk[STOP - now:]
            return risk @ risk + 0.5 * (recovery @ recovery)

        # Eşit yükte aday sırasını her adımda döndür. Aynı odaya ikinci görev verme.
        order = sorted(candidates, key=lambda rid: (rid - now) % len(rooms))
        order = [rid for rid in order if not self.burden[rid]][:CANDIDATE_LIMIT]
        for rid in sorted(candidates.keys() - set(order)):
            reason = "günlük görev tamamlandı" if self.burden[rid] else "aday sınırı"
            self.decisions.append(dict(candidates[rid][2], reason=reason))
        assigned = 0
        for index, rid in enumerate(order):
            if expected <= goal or assigned >= START_LIMIT:
                reason = "bütçe yeterli" if expected <= goal else "adım sınırı"
                self.decisions.extend(dict(candidates[r][2], reason=reason) for r in order[index:])
                break
            room, state, row, _ = candidates[rid]
            # Son grupta 14.30/35/40 bitişlerini oda kimliğiyle deterministik dağıt.
            end = now + STEP
            if end == STOP:
                end += (rid % 3) * STEP
            trial = project(room, state, now, stop, self.air, self.sun, end)
            if trial.peak_c >= room.guest.preference_c + COMFORT - MARGIN:
                self.decisions.append(dict(row, reason="konfor tahmini"))
                continue
            delta = np.subtract(trial.power, references[rid])
            gain = -delta[:right - now].sum() / W
            if gain <= 0 or loss(plan + delta) >= loss(plan):
                self.decisions.append(dict(row, reason="öngörülen aşım azalmıyor"))
                continue
            plan += delta
            assigned += 1
            expected -= gain
            command = dict(row, start_min=now, command_id=len(self.commands) + 1,
                           reason="seçildi", limit_kw=goal, projected_kw=expected,
                           planned_min=end, peak_c=trial.peak_c, gain_kw=gain)
            self.commands.append(command)
            self.active[rid] = command
            self.decisions.append(command)
        return expected
