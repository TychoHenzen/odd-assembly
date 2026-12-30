StartupEvents.registry('fluid', event => {
  // The GT fluid is carried into this placeable fluid for the HV cable pool.
  event.create('odd:polyethylene')
    .displayName('Liquid Polyethylene')
    .thickTexture(0xD5C47A)
    .bucketColor(0xD5C47A)
})
