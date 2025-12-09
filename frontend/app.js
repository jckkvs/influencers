```javascript
document.addEventListener('DOMContentLoaded', () => {
    const API_BASE = '/api';
    const commandInput = document.getElementById('commandInput');
    const sendCommandBtn = document.getElementById('sendCommandBtn');
    const logList = document.getElementById('logList');

    // Visual Engines
    // Ensure elements exist before init
    if (!document.getElementById('hierarchyCanvas')) {
        console.error("Canvas not found!");
        return;
    }
    const graph = new ForceGraph('hierarchyCanvas');
    const chart = new RadarChart('radarContainer');

    let currentHierarchy = null;
    let selectedCharacterId = null;
    let currentRootId = "root"; // Navigation state

    init();

    // Initial Load
    async function init() {
        setupEventListeners();
        await fetchHierarchy("root");
    }

    function setupEventListeners() {
        if (sendCommandBtn) {
            sendCommandBtn.addEventListener('click', issueCommand);
        }
        if (commandInput) {
            commandInput.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') issueCommand();
            });
        }

        // Graph Interaction
        graph.onNodeSelect = (nodeData) => {
            // Drill Down on Click
            // If already selected, maybe? Or double click?
            // For now, single click drills down if it has children (which we assume in fractal mode)
            console.log("Drilling down to", nodeData.id);
            if (nodeData.id !== currentRootId) {
                fetchHierarchy(nodeData.id);
            }
            
            selectedCharacterId = nodeData.id;
            displayCharacterDetails(nodeData);
        };
    }

    // Fetch Hierarchy
    async function fetchHierarchy(rootId) {
        try {
            const res = await fetch(`${ API_BASE }/hierarchy?root_id=${rootId}`);
if (!res.ok) throw new Error('Failed to fetch hierarchy');

currentHierarchy = await res.json();
currentRootId = rootId;

// Update Graph
// Note: graph.js expects a root with subordinates. 
// Our API returns that structure.
graph.setData(currentHierarchy);

// Re-select character if one was selected
if (selectedCharacterId) {
    const char = findCharacter(currentHierarchy, selectedCharacterId);
    // If the selected char is the new root, display it
    if (char) displayCharacterDetails(char);
}
        } catch (err) {
    console.error(err);
    addLog(`Error loading hierarchy: ${err.message}`);
}
    }

// Issue Command
async function issueCommand() {
    const text = commandInput.value.trim();
    if (!text) return;

    addLog(`Command issued: "${text}"`);
    commandInput.value = '';

    try {
        const res = await fetch(`${API_BASE}/command`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text: text,
                target_id: currentRootId // Issue order to current view
            })
        });

        const data = await res.json();

        // Update Graph with new state
        currentHierarchy = data.hierarchy;
        graph.setData(currentHierarchy);

        if (data.interpretation) {
            addLog(`Interpreted as: ${vectorToString(data.interpretation)}`);
        }

    } catch (err) {
        console.error(err);
        addLog(`Error issuing command: ${err.message}`);
    }
}

function displayCharacterDetails(node) {
    if (!node) return;
    // Update Radar Chart
    chart.render(node.vector);
}

// Utils
function findCharacter(node, id) {
    if (node.id === id) return node;
    if (node.subordinates) {
        for (const sub of node.subordinates) {
            const found = findCharacter(sub, id);
            if (found) return found;
        }
    }
    return null;
}

function addLog(msg) {
    const li = document.createElement('li');
    li.className = 'log-item';
    const time = new Date().toLocaleTimeString();
    li.innerHTML = `<span class="timestamp">[${time}]</span> ${msg}`;
    logList.prepend(li);
}

function vectorToString(vec) {
    return Object.entries(vec)
        .filter(([k, v]) => Math.abs(v) > 0.3)
        .map(([k, v]) => `${k}:${v.toFixed(1)}`)
        .join(', ') || "Neutral";
}
});
```
