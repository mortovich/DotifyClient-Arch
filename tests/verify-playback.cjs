const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const main = fs.readFileSync(process.argv[2], 'utf8');
const begin = main.indexOf('scheduleCheck(){if(this.frame');
assert.ok(begin >= 0);
const end = main.indexOf('clearSwapTimeout(){', begin);
const source = main.slice(begin, end);
let remainingTime = 0.9;
const frames = [];
const timers = [];
const swaps = [];
const canceled = [];
const context = {
  document: {hidden: false},
  requestAnimationFrame: callback => frames.push(callback),
  cancelAnimationFrame: id => canceled.push(id),
  setTimeout: (callback, delay) => timers.push({callback, delay}),
  clearTimeout: id => canceled.push(id)
};
const player = vm.runInNewContext(`({${source.replace('}cancelCheck','},cancelCheck')}})`, context);
Object.assign(player, {
  frame: null,
  timer: null,
  config: {enabled: true, windowSec: 0.6},
  ready: true,
  swapping: false,
  remaining: () => remainingTime,
  swap: reason => swaps.push(reason)
});
player.scheduleCheck();
assert.equal(frames.length, 1);
frames[0]();
assert.equal(frames.length, 1);
assert.equal(timers[0].delay, 200);
player.scheduleCheck();
assert.equal(timers.length, 1);
remainingTime = 0.5;
timers[0].callback();
assert.deepEqual(swaps, ['timeupdate']);
assert.match(main, /OP\.subscribeThrottled\(t,33\)/);
console.log('Playback transition triggers once, between-track polling waits 200 ms, and the seek bar uses 33 ms updates');
