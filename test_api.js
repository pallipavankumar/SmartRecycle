// Server connectivity smoke test. No API credentials in client scripts.
const base = (process.env.BACKEND_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');
const response = await fetch(`${base}/api/health`);
if (!response.ok) throw new Error(`Health check failed: ${response.status}`);
console.log(await response.json());
