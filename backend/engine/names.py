import random
from typing import List

class NameGenerator:
    """
    Generates deterministic names with a Cyber-Sengoku theme.
    """
    
    REGIONS = [
        "Neo-Kyto", "Sector Vermilion", "Iron Lotus District", "Chrome-Osaka", 
        "Shadow-Tokyo", "Electric-Edo", "Data-Nara", "Silicon-Sapporo",
        "Void-Hakata", "Cyber-Kamakura", "Neon-Fujil", "Quantum-Kobe"
    ]
    
    CLAN_PREFIXES = [
        "Iron", "Cyber", "Shadow", "Neon", "Data", "Void", "Quantum", "Plasma", 
        "Steel", "Ghost", "Nano", "Neural", "Pulse", "Synthetc"
    ]
    
    CLAN_SUFFIXES = [
        "Lotus", "Dragon", "Tiger", "Viper", "Wolf", "Raven", "Serpent", "Blade", 
        "Fist", "Mind", "Grid", "Protocol", "Syndicate", "Corp"
    ]
    
    FIRST_NAMES = [
        "Kaito", "Ren", "Hiro", "Akira", "Kenji", "Takeshi", "Yuki", "Sora", 
        "Ryu", "Jin", "Kazuma", "Taro", "Hanzo", "Genji", "Makoto"
    ]
    
    LAST_NAMES = [
        "Chrome", "Glitch", "Spark", "Data", "Wire", "Steel", "Vector", "Null", 
        "Cipher", "Link", "Sync", "Flux", "Onyx", "Volt", "Neon"
    ]

    TITLES = [
        "Daimyo", "Shogun", "Ronin", "Samurai", "Ninja", "Hacker", "Operator"
    ]

    def __init__(self, seed: int = 42):
        self.rng = random.Random(seed)

    def generate_name(self, role: str, node_id: str) -> str:
        """
        Generates a name based on role and node_id deterministically.
        """
        # Create a temporary local RNG seeded with the node_id
        # We perform a mixing of the string to get an int seed
        local_seed = sum(ord(c) for c in node_id) * 31337
        rng = random.Random(local_seed)

        if role == "World":
            return "The Kotonoha Network"
            
        if role == "Region":
            return rng.choice(self.REGIONS)
            
        if role in ["Country", "Army"]:
            prefix = rng.choice(self.CLAN_PREFIXES)
            suffix = rng.choice(self.CLAN_SUFFIXES)
            return f"Clan {prefix} {suffix}"
            
        if role in ["Group", "Team", "Unit"]:
            first = rng.choice(self.FIRST_NAMES)
            last = rng.choice(self.LAST_NAMES)
            title = rng.choice(self.TITLES) if role == "Group" else ""
            
            full = f"{first} {last}"
            if title and rng.random() > 0.7:
                full = f"{title} {full}"
            return full
            
        return f"{role} {node_id}"
