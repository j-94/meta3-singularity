import { Worker } from 'node:worker_threads';
const kernel = new Worker('./rust.kernel.wasm', { eval: true });
kernel.postMessage({ op: 'merge', target: 'uak', codec: 'msgpack' });