class RadarChart {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.width = 300;
        this.height = 300;
        this.radius = 100;
        this.center = { x: this.width / 2, y: this.height / 2 };

        // Setup SVG
        this.svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
        this.svg.setAttribute("width", "100%");
        this.svg.setAttribute("height", "100%");
        this.svg.setAttribute("viewBox", `0 0 ${this.width} ${this.height}`);
        this.container.appendChild(this.svg);

        this.traits = ["Ambition", "Loyalty", "Aggression", "Intellect", "Tradition", "Humanity"];
    }

    render(vectorData) {
        // Clear (simple re-render)
        this.svg.innerHTML = '';

        // Define Grid
        this.drawGrid();

        // Define Data Polygon
        this.drawData(vectorData);

        // Draw Labels
        this.drawLabels();
    }

    drawGrid() {
        const levels = 4;
        for (let i = 1; i <= levels; i++) {
            const r = (this.radius / levels) * i;
            this.drawPoly(r, 'rgba(255,255,255,0.05)', '1px');
        }
        // Axes
        for (let i = 0; i < 6; i++) {
            const angle = (Math.PI * 2 / 6) * i - Math.PI / 2;
            const x = this.center.x + Math.cos(angle) * this.radius;
            const y = this.center.y + Math.sin(angle) * this.radius;

            const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
            line.setAttribute("x1", this.center.x);
            line.setAttribute("y1", this.center.y);
            line.setAttribute("x2", x);
            line.setAttribute("y2", y);
            line.setAttribute("stroke", "rgba(255,255,255,0.1)");
            this.svg.appendChild(line);
        }
    }

    drawPoly(r, stroke, width) {
        const points = [];
        for (let i = 0; i < 6; i++) {
            const angle = (Math.PI * 2 / 6) * i - Math.PI / 2;
            const x = this.center.x + Math.cos(angle) * r;
            const y = this.center.y + Math.sin(angle) * r;
            points.push(`${x},${y}`);
        }

        const poly = document.createElementNS("http://www.w3.org/2000/svg", "polygon");
        poly.setAttribute("points", points.join(" "));
        poly.setAttribute("fill", "none");
        poly.setAttribute("stroke", stroke);
        poly.setAttribute("stroke-width", width);
        this.svg.appendChild(poly);
    }

    drawData(vector) {
        // Map dictionary to array following this.traits order
        // Input vector values are -1 to 1. 
        // We map -1 to center (0 radius) ?? Or just scaled?
        // Actually, negative personality values are distinct.
        // Let's map -1 to 1 to 0% to 100% radius?
        // Or maybe just absolute magnitude? 
        // "Aggression: -0.8" (Pacifist) vs "Aggression: 0.8" (Warlike).
        // A standard radar chart assumes 0..Max.
        // Let's normalize: (-1..1) -> (0..1) for plotting, where 0.5 is Neutral.
        // center is -1, outer rim is +1? 

        const points = [];
        this.traits.forEach((trait, i) => {
            const key = trait.toLowerCase();
            const rawVal = vector[key] || 0;
            // Map -1..1 to 0..Radius? 
            // If -1 is center, 1 is edge. 
            // r = ((val + 1) / 2) * maxR
            const normalized = (rawVal + 1) / 2;
            const r = normalized * this.radius;

            const angle = (Math.PI * 2 / 6) * i - Math.PI / 2;
            const x = this.center.x + Math.cos(angle) * r;
            const y = this.center.y + Math.sin(angle) * r;
            points.push(`${x},${y}`);
        });

        const poly = document.createElementNS("http://www.w3.org/2000/svg", "polygon");
        poly.setAttribute("points", points.join(" "));
        poly.setAttribute("fill", "rgba(56, 189, 248, 0.4)");
        poly.setAttribute("stroke", "#38bdf8");
        poly.setAttribute("stroke-width", "2");

        // Animation?
        // Simple entry animation
        poly.style.opacity = '0';
        this.svg.appendChild(poly);

        // CSS transition hack or just JS animate
        setTimeout(() => poly.style.opacity = '1', 10);
        poly.style.transition = 'opacity 0.3s';
    }

    drawLabels() {
        this.traits.forEach((trait, i) => {
            const angle = (Math.PI * 2 / 6) * i - Math.PI / 2;
            const r = this.radius + 20; // Padding
            const x = this.center.x + Math.cos(angle) * r;
            const y = this.center.y + Math.sin(angle) * r;

            const Text = document.createElementNS("http://www.w3.org/2000/svg", "text");
            Text.setAttribute("x", x);
            Text.setAttribute("y", y);
            Text.setAttribute("fill", "#94a3b8");
            Text.setAttribute("font-size", "10");
            Text.setAttribute("text-anchor", "middle");
            Text.setAttribute("dominant-baseline", "middle");
            Text.textContent = trait;
            this.svg.appendChild(Text);
        });
    }
}
