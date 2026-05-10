from dataclasses import dataclass
from typing import Any


def clamp(value: float, lower: float, upper: float) -> float:
    low = min(lower, upper)
    high = max(lower, upper)
    return max(low, min(high, value))


@dataclass(frozen=True)
class LinearRule:
    source: str
    input_min: float
    input_max: float
    output_min: float
    output_max: float
    deadband: float = 0.0

    @classmethod
    def from_config(cls, data: dict[str, Any]) -> "LinearRule":
        return cls(
            source=str(data["source"]),
            input_min=float(data["input_min"]),
            input_max=float(data["input_max"]),
            output_min=float(data["output_min"]),
            output_max=float(data["output_max"]),
            deadband=float(data.get("deadband", 0.0)),
        )

    def apply(self, value: float) -> float:
        if self.deadband and abs(value) < self.deadband:
            value = 0.0

        value = clamp(value, self.input_min, self.input_max)
        span = self.input_max - self.input_min
        if span == 0:
            raise ValueError(f"Invalid zero-width input range for {self.source}")

        ratio = (value - self.input_min) / span
        return self.output_min + ratio * (self.output_max - self.output_min)


class ReachyToSO101Mapper:
    def __init__(self, rules: dict[str, LinearRule], smoothing_alpha: float = 1.0):
        self.rules = rules
        self.smoothing_alpha = clamp(smoothing_alpha, 0.0, 1.0)
        self._previous_action: dict[str, float] = {}

    @classmethod
    def from_config(cls, config: dict[str, Any]) -> "ReachyToSO101Mapper":
        joints = config.get("joints", {})
        if not isinstance(joints, dict) or not joints:
            raise ValueError("Mapping config must contain a non-empty 'joints' mapping")

        control = config.get("control", {})
        rules = {joint: LinearRule.from_config(rule) for joint, rule in joints.items()}
        return cls(rules=rules, smoothing_alpha=float(control.get("smoothing_alpha", 1.0)))

    def map_state(self, state: dict[str, float]) -> dict[str, float]:
        action = {}
        for joint, rule in self.rules.items():
            if rule.source not in state:
                raise KeyError(f"Reachy state does not contain source '{rule.source}' for '{joint}'")
            action[joint] = rule.apply(float(state[rule.source]))

        if self._previous_action and self.smoothing_alpha < 1.0:
            action = {
                joint: self._previous_action[joint] + self.smoothing_alpha * (value - self._previous_action[joint])
                for joint, value in action.items()
            }

        self._previous_action = action
        return action

    def describe(self) -> list[str]:
        lines = []
        for joint, rule in self.rules.items():
            lines.append(
                f"{joint}: {rule.source} [{rule.input_min:g}, {rule.input_max:g}] "
                f"-> [{rule.output_min:g}, {rule.output_max:g}]"
            )
        return lines
