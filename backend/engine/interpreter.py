from typing import Dict, List
import numpy as np
from backend.engine.vectors import PersonalityVector

class CommandInterpreter:
    """
    Parses natural language commands into PersonalityVectors.
    In a real production version, this would call an LLM.
    Here we use a keyword-based heuristic system.
    """
    
    # 0: Ambition, 1: Loyalty, 2: Aggression, 3: Intellect, 4: Tradition, 5: Humanity
    KEYWORDS: Dict[str, List[float]] = {
        # Aggression / War
        "attack": [0.2, 0.0, 0.8, -0.2, 0.0, -0.5],
        "destroy": [0.3, 0.0, 1.0, -0.5, 0.0, -1.0],
        "kill": [0.0, 0.0, 1.0, 0.0, 0.0, -1.0],
        "burn": [0.0, 0.0, 1.0, -0.5, 0.0, -0.8],
        
        # Defense / Caution which might correlate with Intellect/Tradition
        "defend": [-0.2, 0.5, -0.5, 0.2, 0.2, 0.0],
        "wait": [-0.1, 0.2, -0.8, 0.4, 0.0, 0.0],
        "careful": [0.0, 0.0, -0.5, 0.8, 0.0, 0.2],
        
        # Ambition / Expansion
        "expand": [0.9, 0.0, 0.2, 0.1, 0.0, 0.0],
        "conquer": [1.0, 0.0, 0.5, 0.0, 0.0, -0.3],
        "rule": [0.8, 0.0, 0.0, 0.3, 0.2, 0.0],
        
        # Diplomacy / Humanity
        "negotiate": [0.0, 0.2, -0.6, 0.7, 0.0, 0.8],
        "peace": [-0.5, 0.0, -1.0, 0.2, 0.0, 1.0],
        "spare": [0.0, 0.2, -0.5, 0.0, 0.0, 1.0],
        
        # Tradition / Loyalty
        "honor": [0.0, 1.0, 0.0, 0.0, 1.0, 0.2],
        "protect": [0.0, 0.8, 0.2, 0.0, 0.5, 0.5],
        "serve": [0.0, 1.0, 0.0, 0.0, 0.5, 0.0],
    }

    @staticmethod
    def parse(text: str) -> PersonalityVector:
        text = text.lower()
        words = text.split()
        
        base_vector = np.zeros(6)
        match_count = 0
        
        for word in words:
            # Simple substring match for now
            for key, val in CommandInterpreter.KEYWORDS.items():
                if key in word:
                    base_vector += np.array(val)
                    match_count += 1
        
        if match_count > 0:
            # Average it out so 'attack attack' isn't 2x stronger than 'attack'
            # But maybe we want accumulation? Let's just normalize if it gets too big?
            # For now, let's just leave it additive but damp it slightly if needed.
            # Actually, pure addition is fun. 'Attack attack attack' SHOULD be very aggressive.
            pass
        
        # Clip to ensure valid range mostly, though distortion can unclamp it.
        # But initial command should probably be within [-1, 1] range per dimension mostly?
        # Let's clip to [-1, 1] for the base interpretation.
        base_vector = np.clip(base_vector, -1.0, 1.0)
        
        return PersonalityVector(values=base_vector)
