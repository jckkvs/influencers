import uuid
import random
from typing import List, Optional, Dict, Any, Tuple
from backend.engine.clans import Character
from backend.engine.vectors import PersonalityVector

class FractalClanGenerator:
    """
    Generates a massive fractal hierarchy.
    Depth 0: World
    Depth 1: Region
    Depth 2: Country
    Depth 3: Army
    Depth 4: Group
    Depth 5: Team
    Depth 6: Unit (Soldier)
    """
    
    ROLES = ["World", "Region", "Country", "Army", "Group", "Team", "Unit"]
    
    def __init__(self, branching_factor: int = 6, max_depth: int = 6):
        self.branching_factor = branching_factor
        self.max_depth = max_depth
        self.node_cache: Dict[str, Character] = {}
        
        # Determine Seed for consistency?
        self.seed = 42

    def get_root(self) -> Character:
        return self.get_node("root", depth=0)

    def get_node(self, node_id: str, depth: int = 0) -> Character:
        """
        Lazily generates or retrieves a node.
        """
        if node_id == "root":
            return self._generate_node("World", "Supremacy", 0, "root")
        
        # If we had a DB, we would fetch here. 
        # Since we are generating procedurally, we reconstruct via ID or just generate random.
        # For a truly deterministic fractal, the ID should encode the path (e.g., "0-3-2-5").
        # Let's assume ID is "0-3-2..."
        
        parts = node_id.split("-")
        current_depth = len(parts) - 1 # "root" is depth 0? No, let's say root is "0"
        
        # Wait, if ID is UUID, we can't reconstruct.
        # We need deterministic IDs for fractal generation without persistence.
        # ID format: "root" -> "0" -> "0-1" -> "0-1-5" ...
        
        role = self.ROLES[min(depth, len(self.ROLES)-1)]
        name = f"{role} {node_id}"
        
        return self._generate_node(name, role, depth, node_id)

    def _generate_node(self, _unused_name: str, role: str, depth: int, node_id: str) -> Character:
        # Deterministic Random based on ID
        rng = random.Random(node_id)
        
        # Name Gen
        from backend.engine.names import NameGenerator
        name_gen = NameGenerator() # Internal RNG doesn't matter as we pass node_id logic inside, 
                                   # acts as static config basically
        
        real_name = name_gen.generate_name(role, node_id)
        
        vec = PersonalityVector.random() 
        # Override random to use our deterministic RNG
        vec.values = [rng.uniform(-1, 1) for _ in range(6)]
        vec.clamp()
        
        char = Character(real_name, role, vec)
        char.id = node_id 
        
        return char

    def get_children(self, parent_id: str) -> List[Character]:
        """
        Generates the children for a specific node ID.
        """
        # Determine depth from ID
        # "root" -> depth 0
        # "0" -> depth 1 (Region 0)
        # "0-1" -> depth 2 (Country 1 of Region 0)
        
        if parent_id == "root":
            current_depth = 0
            prefix = "0" 
        else:
            parts = parent_id.split("-")
            current_depth = len(parts)
            prefix = parent_id
            
        if current_depth >= self.max_depth:
            return []
            
        children = []
        child_role = self.ROLES[current_depth + 1]
        
        for i in range(self.branching_factor):
            child_id = f"{prefix}-{i}"
            child_name = f"{child_role} {child_id}"
            
            # Generate child
            child = self._generate_node(child_name, child_role, current_depth + 1, child_id)
            children.append(child)
            
        return children

    def issue_command(self, node_id: str, command_text: str, vector: PersonalityVector) -> Dict[str, Any]:
        """
        Calculates the impact of a command on a specific node.
        Returns the result of the interaction.
        """
        target_node = self.get_node(node_id)
        
        # Calculate alignment (Dot product / Similarity)
        # Vector values are -1 to 1. 
        # Alignment > 0 means agreement, < 0 means conflict.
        alignment = target_node.vector.similarity(vector)
        
        # Influence the node (Pull it slightly towards the command)
        old_vector = target_node.vector.to_dict()
        target_node.vector.influence(vector, rate=0.1)
        new_vector = target_node.vector.to_dict()
        
        status = "Loyal Execution" if alignment > 0.3 else ("Reluctant Compliance" if alignment > -0.3 else "Silent Rebellion")
        
        return {
            "node_id": node_id,
            "node_name": target_node.name,
            "alignment_score": float(alignment),
            "status": status,
            "vector_shift": {
                "before": old_vector,
                "after": new_vector
            }
        }
