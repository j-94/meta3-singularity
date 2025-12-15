// AsyncChannel: context propagation plane for Autonomic Varifold
export class AsyncChannel {
  constructor(id) {
    this.id = id;
    this.listeners = new Set();
  }
  subscribe(listener) {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }
  async publish(data) {
    await Promise.all([...this.listeners].map(l => l(data)));
  }
}