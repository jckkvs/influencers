import numpy as np
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class PersonalityVector:
    """
    Represents the 6-dimensional personality of a character.
    Values are clamped between -1.0 and 1.0.
    """
    # 0: Ambition (High: Conqueror, Low: Servant)
    # 1: Loyalty (High: Faithful, Low: Treacherous)
    # 2: Aggression (High: Warlike, Low: Pacifist)
    # 3: Intellect (High: Strategist, Low: Brute)
    # 4: Tradition (High: Conservative, Low: Radical)
    # 5: Humanity (High: Compassionate, Low: Ruthless)
    values: np.ndarray = field(default_factory=lambda: np.zeros(6))

    def __post_init__(self):
        self.clamp()

    def clamp(self):
        self.values = np.clip(self.values, -1.0, 1.0)

    @classmethod
    def random(cls):
        return cls(values=np.random.uniform(-0.8, 0.8, 6))

    @classmethod
    def from_list(cls, values: List[float]):
        if len(values) != 6:
            raise ValueError("Personality vector must have exactly 6 dimensions.")
        return cls(values=np.array(values, dtype=float))

    def influence(self, other: 'PersonalityVector', rate: float = 0.1):
        """
        Moves this vector towards the 'other' vector by 'rate'.
        """
        diff = other.values - self.values
        self.values += diff * rate
        self.clamp()

    def distort_command(self, command_vector: 'PersonalityVector', interpretation_rate: float = 0.3) -> 'PersonalityVector':
        """
        Integrates the character's own personality into a command they are passing on.
        The result is a blend of the original command and this character's bias.
        """
        # A simple model: The new command "drifts" towards the interpreter's personality
        new_values = command_vector.values + (self.values * interpretation_rate)
        # We don't necessarily clamp commands to -1/1 as they can be "extreme" orders,
        # but for stability, let's keep them within reason or normalize.
        # For now, let's clip to [-2, 2] to allow for "Very Strong Orders" but prevent explosion.
        new_values = np.clip(new_values, -2.0, 2.0)
        return PersonalityVector(values=new_values)

    def similarity(self, other: 'PersonalityVector') -> float:
        """
        Cosine similarity. Returns 1.0 (identical) to -1.0 (opposite).
        """
        norm_a = np.linalg.norm(self.values)
        norm_b = np.linalg.norm(other.values)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return np.dot(self.values, other.values) / (norm_a * norm_b)

    def to_dict(self):
        return {
            "ambition": float(self.values[0]),
            "loyalty": float(self.values[1]),
            "aggression": float(self.values[2]),
            "intellect": float(self.values[3]),
            "tradition": float(self.values[4]),
            "humanity": float(self.values[5]),
        }

    def __repr__(self):
        return f"PV({self.values})"
