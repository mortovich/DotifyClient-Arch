const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const [imagesPath, storagePath] = process.argv.slice(2);
const images = fs.readFileSync(imagesPath, 'utf8');
const storage = fs.readFileSync(storagePath, 'utf8');

const gate = images.match(/const coverRequestMatches =[^\n]+\nconst f =[^\n]+/)[0];
const resolvedCover = vm.runInNewContext(`(e,t,r,M,proxiedSource) => { ${gate}\nreturn f; }`);
const remembered = {flags: {src: 'art-a', source: 'source', size: 'sm'}};
assert.equal(resolvedCover('art-a', 'source', 'sm', remembered, 'blob:art-a'), 'blob:art-a');
assert.equal(resolvedCover('art-b', 'source', 'sm', remembered, 'blob:art-a'), null);
assert.equal(resolvedCover('art-a', 'source', 'lg', remembered, 'blob:art-a'), null);
assert.equal(resolvedCover('art-a', 'other', 'sm', remembered, 'blob:art-a'), null);

const requests = [];
const flags = {src: 'art-a', revision: 1};
const context = {
  nd: () => new Promise(resolve => requests.push(resolve)),
  Yu: () => 'proxy',
  Hn: {warn() {}}, Xu: {get: () => true},
  ey() { throw new Error('an outdated request changed image status'); },
  ty() { throw new Error('an outdated request scheduled a retry'); }
};
const fallback = vm.runInNewContext(`${images.slice(images.indexOf('function oy('), images.indexOf('function ay('))}\noy`, context);
const tracker = {flags, set: {proxied() { throw new Error('an outdated request changed the image'); }}};
fallback(tracker, {src: 'art-a'}, 'proxy-art-a');
flags.src = 'art-b';
flags.revision++;
flags.src = 'art-a';
flags.revision++;
requests[0]({failure: 'network'});

const migration = storage.match(/if \(a\.data instanceof Blob\) \{[\s\S]+?a\.size = a\.data\.size;/)[0];
const normalize = vm.runInNewContext(`a => { ${migration} }`, {Blob});
const valid = {data: new Blob(['abcd']), size: 4};
const reference = valid.data;
assert.equal(normalize(valid), false);
assert.equal(valid.data, reference);
const legacy = {data: new Uint8Array([0x61, 0x62, 0x63]), mimeType: 'audio/mpeg'};
normalize(legacy);
assert.equal(legacy.data.type, 'audio/mpeg');
assert.equal(legacy.size, 3);
const inaccurate = {data: new Blob(['ab']), size: 4};
normalize(inaccurate);
assert.equal(inaccurate.size, 2);
console.log('Cover changes, stale retries and existing/legacy cached tracks verified');
