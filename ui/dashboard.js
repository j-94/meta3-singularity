(function () {
  const gitOut   = document.getElementById('gitStatus');
  const latOut   = document.getElementById('latency');

  const ENDPOINT = '/kernel/status';

  async function fetchStatus() {
    try {
      const t0 = performance.now();
      const res  = await fetch(ENDPOINT);
      const t1   = performance.now();

      const data = await res.json();

      gitOut.textContent = data.phenomenology || 'N/A';
      latOut.textContent = (t1 - t0).toFixed(1) + ' ms';
    } catch (err) {
      gitOut.textContent = 'Phenomenology unavailable';
      latOut.textContent = 'Reflex lost';
    }
  }

  // initial load
  fetchStatus();
  // periodic refresh
  setInterval(fetchStatus, 2000);
})();