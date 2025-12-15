/**
 * ONE ENGINE // SURFACE CLIENT v2.0
 * Architecture: Event-Driven, Component-Based, Zero-Dependency.
 */

// --- CORE: Event Bus ---
class EventBus {
    constructor() { this.listeners = {}; }
    on(event, callback) {
        if (!this.listeners[event]) this.listeners[event] = [];
        this.listeners[event].push(callback);
    }
    emit(event, data) {
        if (this.listeners[event]) this.listeners[event].forEach(cb => cb(data));
    }
}
const sys = new EventBus();

// --- STATE MANAGER ---
const State = {
    connected: false,
    mode: 'IDLE', // IDLE, THINKING, RENDERING
    physics: 'MVS',
    history: []
};

// --- COMPONENTS ---

class Terminal {
    constructor() {
        this.el = document.getElementById('terminal-mount');
        this.input = document.getElementById('cmd-input');
        this.log = document.getElementById('mission-log');

        this.input.addEventListener('keydown', (e) => this.handleInput(e));
        sys.on('log', (msg) => this.append(msg));
        sys.on('status', (s) => this.setStatus(s));

        this.append({ role: 'system', text: 'STARK KERNEL INITIALIZED.' });
        this.input.focus();
    }

    async handleInput(e) {
        if (e.key === 'Enter') {
            const val = this.input.value.trim();
            if (!val) return;

            this.input.value = '';
            this.append({ role: 'user', text: val.toUpperCase() });
            sys.emit('intent', val);
        }
    }

    append({ role, text, html }) {
        const row = document.createElement('div');
        row.className = `log-entry ${role}`;
        if (html) row.innerHTML = html;
        else row.textContent = `> ${text}`;
        this.log.appendChild(row);
        this.log.scrollTop = this.log.scrollHeight;
    }

    setStatus(status) {
        // Optional: Update a status indicator on the terminal
    }
}

class Viewport {
    constructor() {
        this.frame = document.getElementById('surface-frame');
        sys.on('render', (url) => {
            this.frame.src = url;
            this.frame.classList.add('active');
        });
    }
}

class HUD {
    constructor() {
        this.el = document.getElementById('hud-layer');
        document.addEventListener('keydown', (e) => {
            if (e.key === 'k' && (e.metaKey || e.ctrlKey)) {
                e.preventDefault();
                this.el.classList.toggle('minimized');
                document.getElementById('cmd-input').focus();
            }
        });
    }
}

// --- ENGINE INTERFACE ---

async function executeIntent(text) {
    sys.emit('log', { role: 'system', text: 'PROCESSING...' });
    sys.emit('status', 'THINKING');

    try {
        const payload = {
            goal_id: "meta.omni",
            inputs: { message: text, loop_mode: false },
            policy: { gamma_gate: 0.5, time_ms: 8000, max_risk: 0.3, tiny_diff_loc: 120 },
            run_id: `r-stark-${Math.random().toString(36).slice(2)}`
        };

        const res = await fetch("/run", {
            method: "POST",
            headers: { "content-type": "application/json" },
            body: JSON.stringify(payload)
        });

        const txt = await res.text();
        let json;
        try { json = JSON.parse(txt); } catch (e) { throw new Error("KERNEL PANIC: INVALID JSON"); }

        const reply = json.manifest?.evidence?.reply || json.reply || "COMMAND ACKNOWLEDGED";
        const impact = json.manifest?.evidence?.impact_url || json.impact_url || json.adapt?.impact_url;

        if (impact) {
            sys.emit('render', impact);
            sys.emit('log', { role: 'system', html: `VISUALIZATION ONLINE: <span class="highlight">${impact.split('/').pop()}</span>` });
        } else {
            sys.emit('log', { role: 'system', text: reply });
        }

    } catch (e) {
        sys.emit('log', { role: 'error', text: e.message });
    }

    sys.emit('status', 'IDLE');
}

// --- BOOT ---
window.addEventListener('DOMContentLoaded', () => {
    new Terminal();
    new Viewport();
    new HUD();

    sys.on('intent', executeIntent);

    // Auto-Boot
    setTimeout(() => {
        sys.emit('intent', 'Transform to MVS');
    }, 800);
});
