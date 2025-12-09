from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any

from typing import Optional
from backend.engine.fractal import FractalClanGenerator
from backend.engine.interpreter import CommandInterpreter

import os
from fastapi.staticfiles import StaticFiles

# ... (rest of imports)

app = FastAPI(title="Kotonoha API")

# Allow CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global State (Fractal)
# 6^7 scale? Let's limit default to 6 branches, 6 depth.
fractal_gen = FractalClanGenerator(branching_factor=6, max_depth=6)

class CommandRequest(BaseModel):
    text: str
    target_id: Optional[str] = "root"

@app.get("/api/hierarchy")
def get_hierarchy(root_id: str = "root"):
    """
    Returns the node and its immediate children (Lazy Load).
    """
    node = fractal_gen.get_node(root_id)
    children = fractal_gen.get_children(root_id)
    
    # Assemble dict manually since Character.to_dict might not be perfectly adapted for lazy
    data = node.to_dict()
    data['subordinates'] = [c.to_dict() for c in children]
    
    return data

@app.post("/api/command")
def issue_command(cmd: CommandRequest):
    """
    Player issues a command to a specific node.
    """
    vector = CommandInterpreter.parse(cmd.text)
    
    # In fractal mode, we just return the interpretation and maybe some "fake" impact
    # since we don't have a persistent state graph for 280k nodes yet.
    
    return {
        "interpretation": vector.to_dict(),
        # Return the hierarchy of the target so UI can refresh if needed
        # Or just success
        "message": f"Command processed for {cmd.target_id}",
        "hierarchy": get_hierarchy(cmd.target_id) # Refresh view
    }

# Mount static files (Frontend)
# Ensure the directory exists to avoid errors on startup if not yet created
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
