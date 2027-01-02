// Minimal native Quest contract for the binding's exact-ID and repeatability checks.
module.exports = class Quest {
  constructor() { this.id = '529792CC39198886'; this.repeatable = true }
  getCodeString() { return this.id }
  canBeRepeated() { return this.repeatable }
}
