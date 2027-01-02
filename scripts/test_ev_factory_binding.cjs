const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const test = require('node:test')
const vm = require('node:vm')
const source = fs.readFileSync(path.join(__dirname, '../kubejs/server_scripts/ev_factory_binding.js'), 'utf8')
class Quest {
  getCodeString() { return '529792CC39198886' }
  canBeRepeated() { return true }
}
class CustomTask {
  constructor(id) { this.id = id }
  getCodeString() { return this.id }
  setEnableButton(value) { assert.equal(value, false) }
  setMaxProgress(value) { assert.equal(value, 1) }
  setCheckTimer(value) { assert.equal(value, 20) }
  setCheck(callback) { this.callback = callback }
}
class IdentityMap extends Map {
  containsKey(key) { return this.has(key) }
  put(key, value) { this.set(key, value) }
}
function iterator(items) {
  let index = 0
  return {hasNext: () => index < items.length, next: () => items[index++]}
}
function setup() {
  const shop = new Quest(), receipt = new CustomTask('5482C6916169B55A')
  const factory = new CustomTask('27A216D3E970F6C3'), items = [shop, receipt, factory]
  const file = {INSTANCE: {isLoading: () => false, getAllObjects: () => ({iterator: () => iterator(items)})}}
  const classes = {ServerQuestFile: file, Quest, CustomTask, IdentityHashMap: IdentityMap, 'CustomTask$Check': Function}
  const global = {}
  let bankCredits = 0
  vm.runInNewContext(source, {global, console: {info() {}},
    Java: {loadClass: name => classes[name.split('.').at(-1)]},
    JavaAdapter: function(_, callback) { return callback }})
  return {shop, receipt, factory, items, bind: () => global.oddEvFactoryBinding.bind(() => bankCredits++),
    bankCredits: () => bankCredits}
}
function data(shop, count) {
  let progress = 0
  return {getProgress: () => progress, setProgress: n => {progress = n},
    teamData: () => ({getCompletionCount: (target) => {assert.equal(target, shop); return count.value}})}
}
test('Native receipt uses only the exact claimed repeatable purchase history for each team', () => {
  const f = setup(); f.bind()
  const count = {value: 0}, owner = data(f.shop, count), visitor = data(f.shop, {value: 0})
  f.receipt.callback.check(owner); assert.equal(owner.getProgress(), 0)
  count.value = 1
  f.receipt.callback.check(owner); assert.equal(owner.getProgress(), 1)
  f.receipt.callback.check(visitor); assert.equal(visitor.getProgress(), 0)
  assert.equal(f.bankCredits(), 0)
  f.factory.callback.check(owner); assert.equal(f.bankCredits(), 1)
  // Native persisted completion records are sufficient even after a new binding instance.
  const reloaded = setup(); reloaded.bind()
  const restored = data(reloaded.shop, count)
  reloaded.receipt.callback.check(restored); assert.equal(restored.getProgress(), 1)
})
test('Do not bind an ambiguous native object or missing exact repeatable shop', () => {
  const duplicate = setup(); duplicate.items.push(new Quest()); duplicate.bind()
  assert.equal(duplicate.receipt.callback, undefined); assert.equal(duplicate.factory.callback, undefined)
  const missing = setup(); missing.items.shift(); missing.bind()
  assert.equal(missing.receipt.callback, undefined)
})
