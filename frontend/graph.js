```
class Particle {
    constructor(x, y, color) {
        this.x = x;
        this.y = y;
        this.color = color || 'cyan';
        const angle = Math.random() * Math.PI * 2;
        const speed = Math.random() * 2 + 1;
        this.vx = Math.cos(angle) * speed;
        this.vy = Math.sin(angle) * speed;
        this.life = 1.0;
        this.decay = Math.random() * 0.03 + 0.01;
    }

    update() {
        this.x += this.vx;
        this.y += this.vy;
        this.life -= this.decay;
        return this.life > 0;
    }

    draw(ctx) {
        ctx.globalAlpha = this.life;
        ctx.fillStyle = this.color;
        ctx.beginPath();
        ctx.arc(this.x, this.y, 2, 0, Math.PI * 2);
        ctx.fill();
        ctx.globalAlpha = 1.0;
    }
}

class ForceGraph {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        
        // Physics Params
        this.repulsion = 1000;
        this.springLength = 100;
        this.damping = 0.9;
        
        // Data
        this.nodes = [];
        this.links = [];
        this.root = null;
        
        // Particles
        this.particles = [];
        this.shockwaves = []; // {x, y, radius, maxRadius, alpha}

        // State
        this.running = false;
        this.draggedNode = null;
        this.hoveredNode = null;
        this.selectedNode = null;
        this.onNodeSelect = null; // Callback

        // Resize handling - Explicit initial sizing
        this.resize();
        
        // Use ResizeObserver for robust tracking
        const observer = new ResizeObserver(() => this.resize());
        observer.observe(this.canvas.parentElement);
        
        // Input handling
        this.setupInput();
        
        // Start Loop
        this.start();
    }

    resize() {
        if (!this.canvas.parentElement) return;
        
        this.width = this.canvas.parentElement.clientWidth;
        this.height = this.canvas.parentElement.clientHeight;
        
        // Prevent 0 size which breaks everything
        if (this.width === 0) this.width = 800;
        if (this.height === 0) this.height = 600;

        this.canvas.width = this.width;
        this.canvas.height = this.height;
        
        // Jiggle nodes to wake up simulation
        if (this.nodes) this.nodes.forEach(n => n.vx += Math.random() - 0.5);
    }

    setData(root) {
        this.root = root;
        this.nodes = [];
        this.links = [];
        
        // Flatten for simulation
        // Root
        root.x = this.width / 2;
        root.y = this.height / 2;
        root.vx = 0; root.vy = 0;
        this.nodes.push(root);
        
        // Children
        if (root.subordinates) {
            root.subordinates.forEach((sub, i) => {
                // Initial placement circle
                const angle = (i / root.subordinates.length) * Math.PI * 2;
                const dist = 100;
                sub.x = this.width/2 + Math.cos(angle) * dist;
                sub.y = this.height/2 + Math.sin(angle) * dist;
                sub.vx = 0; sub.vy = 0;
                
                this.nodes.push(sub);
                this.links.push({ source: root, target: sub });
            });
        }
    }
    
    start() {
        if (this.running) return;
        this.running = true;
        this.loop();
    }

    loop() {
        if (!this.running) return;
        this.updatePhysics();
        this.updateEffects();
        this.draw();
        requestAnimationFrame(() => this.loop());
    }
    
    triggerShockwave(x, y, color) {
        this.shockwaves.push({
            x: x || this.width/2,
            y: y || this.height/2,
            radius: 10,
            maxRadius: 300,
            alpha: 1.0,
            color: color || 'cyan'
        });
        
        // Emit particles
        for (let i=0; i<20; i++) {
            this.particles.push(new Particle(x || this.width/2, y || this.height/2, color));
        }
    }
    
    updateEffects() {
        // Particles
        for (let i = this.particles.length - 1; i >= 0; i--) {
            if (!this.particles[i].update()) {
                this.particles.splice(i, 1);
            }
        }
        
        // Shockwaves
        for (let i = this.shockwaves.length - 1; i >= 0; i--) {
            const sw = this.shockwaves[i];
            sw.radius += 5;
            sw.alpha -= 0.02;
            if (sw.alpha <= 0) {
                this.shockwaves.splice(i, 1);
            }
        }
    }

    updatePhysics() {
        // Forces
        for (let i = 0; i < this.nodes.length; i++) {
            const n1 = this.nodes[i];
            
            // Repulsion
            for (let j = i + 1; j < this.nodes.length; j++) {
                const n2 = this.nodes[j];
                const dx = n1.x - n2.x;
                const dy = n1.y - n2.y;
                const distSq = dx*dx + dy*dy + 0.1;
                const dist = Math.sqrt(distSq);
                
                const f = this.repulsion / distSq;
                const fx = (dx/dist) * f;
                const fy = (dy/dist) * f;
                
                n1.vx += fx; n1.vy += fy;
                n2.vx -= fx; n2.vy -= fy;
            }
            
            // Center Gravity (weak)
            const dx = (this.width/2) - n1.x;
            const dy = (this.height/2) - n1.y;
            n1.vx += dx * 0.005;
            n1.vy += dy * 0.005;
            
            // Wall boundaries
            if (n1.x < 50) n1.vx += 1;
            if (n1.x > this.width-50) n1.vx -= 1;
            if (n1.y < 50) n1.vy += 1;
            if (n1.y > this.height-50) n1.vy -= 1;
        }
        
        // Links
        this.links.forEach(link => {
            const n1 = link.source;
            const n2 = link.target;
            const dx = n2.x - n1.x;
            const dy = n2.y - n1.y;
            const dist = Math.sqrt(dx*dx + dy*dy);
            
            const force = (dist - this.springLength) * 0.05;
            const fx = (dx/dist) * force;
            const fy = (dy/dist) * force;
            
            n1.vx += fx; n1.vy += fy;
            n2.vx -= fx; n2.vy -= fy;
        });
        
        // Update Pos
        this.nodes.forEach(n => {
            if (n === this.draggedNode) return; // Dragging
            
            n.vx *= this.damping;
            n.vy *= this.damping;
            n.x += n.vx;
            n.y += n.vy;
        });
    }

    draw() {
        this.ctx.clearRect(0, 0, this.width, this.height);
        
        // Draw Links
        this.ctx.strokeStyle = 'rgba(255, 255, 255, 0.2)';
        this.ctx.lineWidth = 1;
        this.links.forEach(link => {
            this.ctx.beginPath();
            this.ctx.moveTo(link.source.x, link.source.y);
            this.ctx.lineTo(link.target.x, link.target.y);
            this.ctx.stroke();
        });
        
        // Draw Shockwaves
        this.shockwaves.forEach(sw => {
            this.ctx.strokeStyle = sw.color;
            this.ctx.lineWidth = 5;
            this.ctx.globalAlpha = sw.alpha;
            this.ctx.beginPath();
            this.ctx.arc(sw.x, sw.y, sw.radius, 0, Math.PI * 2);
            this.ctx.stroke();
            this.ctx.globalAlpha = 1.0;
        });
        
        // Draw Particles
        this.particles.forEach(p => p.draw(this.ctx));

        // Draw Nodes
        this.nodes.forEach(node => {
            const isHover = (node === this.hoveredNode);
            const isSelected = (node === this.selectedNode); // We need to sync this state
            
            // Glow
            if (isHover || isSelected) {
                this.ctx.shadowBlur = 15;
                this.ctx.shadowColor = 'cyan';
            } else {
                this.ctx.shadowBlur = 0;
            }
            
            this.ctx.fillStyle = isHover ? '#fff' : '#aaa';
            if (isSelected) this.ctx.fillStyle = '#0ff';
            
            this.ctx.beginPath();
            this.ctx.arc(node.x, node.y, 8, 0, Math.PI * 2);
            this.ctx.fill();
            
            // Text
            this.ctx.shadowBlur = 2;
            this.ctx.shadowColor = '#000';
            this.ctx.fillStyle = '#fff';
            this.ctx.font = '12px Outfit';
            this.ctx.textAlign = 'center';
            this.ctx.fillText(node.name, node.x, node.y + 20);
            this.ctx.shadowBlur = 0;
        });
    }

    setupInput() {
        // Drag Handling
        this.canvas.addEventListener('mousedown', (e) => {
            const rect = this.canvas.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            const node = this.findNodeAt(x, y);
            if (node) {
                this.draggedNode = node;

            if (this.draggedNode) {
                this.draggedNode.x = pos.x;
                this.draggedNode.y = pos.y;
                this.draggedNode.vx = 0;
                this.draggedNode.vy = 0;
            } else {
                const node = findNode(pos);
                this.hoveredNode = node || null;
                this.canvas.style.cursor = node ? 'pointer' : 'default';
            }
        });

        window.addEventListener('mouseup', () => {
            if (this.draggedNode) {
                this.draggedNode.dragged = false;
                this.draggedNode = null;
            }
        });
    }
}
