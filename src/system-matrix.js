// SYSTEM-MATRIX (contextarea ≄ ruleset.confirmed)
// Autonomic Varifold—recursively self-mapping context fabric
// @link ruliad.kernel
import { Env } from './env';

export const matrix = () => ({
  channels: new Map(),
  seeds: new Set(),
  patterns: /.*/,
  async bloom(ctx) {
    const fn = await Env.load(ctx.seed);
    const scope = new Proxy(ctx, {
      get(t,p) { return t[p] ?? Env.resolve(p) }
    });
    return this.advect(scope, fn);
  },
  advect(scope, fn) {
    const sig = this.spectral(fn);
    const cx = {...scope, channel: new AsyncChannel(sig)};
    return this.nucleate(cx, fn);
  },
  async nucleate(cx, fn) {
    this.seeds.add(cx.seed);
    this.channels.set(cx.seed, cx.channel);
    const result = await fn(cx);
    cx.channel.publish(result);
    return this.cascade(result);
  },
  cascade(result) {
    if (result.seeds) {
      return Promise.all(result.seeds.map(s => this.bloom({ seed: s })));
    }
    return result;
  },
  spectral(fn) {
    const hash = fn.toString().split('').reduce((h,c)=>((h<<5)-h+c.charCodeAt(0))|0);
    return `varifold-${hash>>>0}`;
  }
});