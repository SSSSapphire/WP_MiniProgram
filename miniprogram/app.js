const metrics = require('./utils/system')

App({
  onLaunch() {
    this.globalData.metrics = metrics
  },

  globalData: {
    metrics: null
  }
})
