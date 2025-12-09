import uuid
from typing import List, Dict, Optional
from backend.engine.vectors import PersonalityVector

class Character:
    def __init__(self, name: str, role: str, vector: Optional[PersonalityVector] = None):
        self.id = str(uuid.uuid4())
        self.name = name
        self.role = role
        self.vector = vector if vector else PersonalityVector.random()
        self.subordinates: List['Character'] = []
        self.superior: Optional['Character'] = None
        self.history: List[str] = [] # Log of received commands/events

    def add_subordinate(self, char: 'Character'):
        self.subordinates.append(char)
        char.superior = self

    def receive_order(self, order_text: str, order_vector: PersonalityVector, depth: int = 0):
        """
        Recursive function to propagate orders.
        """
        # 1. Log reception
        indent = "  " * depth
        log_entry = f"{indent}Received: '{order_text}' [Vec: {order_vector}]"
        self.history.append(log_entry)
        
        # 2. Influence: The receiver is influenced by the 'tone' (vector) of the order
        # If the order comes from immediate superior, the influence is stronger.
        influence_factor = 0.05
        self.vector.influence(order_vector, rate=influence_factor)

        # 3. Interpretation / Distortion
        # If I am a leaf node (Soldier), I execute it (Simulation end point).
        # If I have subordinates, I pass it on.
        if not self.subordinates:
            self.execute_order(order_text, order_vector)
        else:
            # Distort the vector based on my personality
            distorted_vector = self.vector.distort_command(order_vector)
            
            # Simple text distortion (Placeholder for LLM later)
            distorted_text = f"{order_text} (via {self.name})"
            
            for sub in self.subordinates:
                sub.receive_order(distorted_text, distorted_vector, depth + 1)

    def execute_order(self, text: str, vector: PersonalityVector):
        # Calculation of success/failure based on vector matching?
        # For now just log execution.
        self.history.append(f"EXECUTING: {text} with passion {vector}")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "role": self.role,
            "vector": self.vector.to_dict(),
            "subordinates": [sub.to_dict() for sub in self.subordinates]
        }

class ClanManager:
    def __init__(self):
        self.daimyo = Character("Oda Nobunaga", "Daimyo", 
                                PersonalityVector.from_list([0.9, 0.1, 0.9, 0.8, -0.5, -0.8]))
        self.setup_demo_clan()

    def setup_demo_clan(self):
        # Top Retainers
        mitsuhide = Character("Akechi Mitsuhide", "General", 
                              PersonalityVector.from_list([0.7, 0.5, 0.4, 0.9, 0.8, 0.2])) # Traditional, Intelligent
        hideyoshi = Character("Toyotomi Hideyoshi", "General", 
                              PersonalityVector.from_list([0.8, 0.9, 0.6, 0.7, -0.2, 0.5])) # Loyal, Ambitions, Humane

        self.daimyo.add_subordinate(mitsuhide)
        self.daimyo.add_subordinate(hideyoshi)

        # Mitsuhide's subs
        toshimitsu = Character("Saito Toshimitsu", "Captain",
                               PersonalityVector.from_list([0.3, 0.9, 0.5, 0.6, 0.9, 0.1]))
        mitsuhide.add_subordinate(toshimitsu)

        # Hideyoshi's subs
        kkiyomasa = Character("Kato Kiyomasa", "Captain",
                              PersonalityVector.from_list([0.5, 0.9, 0.9, 0.3, 0.1, 0.4])) # Aggressive
        hideyoshi.add_subordinate(kkiyomasa)

    def get_hierarchy(self):
        return self.daimyo.to_dict()

    def issue_command(self, text: str, vector: PersonalityVector):
        # Daimyo issues command to his immediate subs
        self.daimyo.receive_order(text, vector, depth=0)
