// Read only via pinned LDLib managed fields. Never mutate the buffer or storage.
global.oddEvFactoryBuffer = (() => {
  var KeyStorage = Java.loadClass('com.gregtechceu.gtceu.integration.ae2.utils.KeyStorage')
  function bufferRef(port) {
    var fields = port.getHolder().getRootStorage().getPersistedFields()
    var result = null
    var found = false
    for (var fieldIndex = 0; fieldIndex < fields.length; fieldIndex++) {
      var field = fields[fieldIndex]
      if (String(field.getKey().getName()) !== 'internalBuffer') continue
      if (found) return null
      found = true
      result = field.readRaw()
    }
    return result
  }
  function measureBuffer(port, key) {
    var buffer = bufferRef(port)
    return buffer instanceof KeyStorage ? Number(buffer.storage.getLong(key)) : null
  }
  function matchingBuffer(port, expected) {
    var buffer = bufferRef(port)
    // Native KeyStorage removes an entry when it drains completely. Extra entries are not our batch.
    return buffer instanceof KeyStorage && buffer.storage.size() === expected
  }
  return {measure: measureBuffer, matching: matchingBuffer}
})()
