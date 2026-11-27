let info = {}
let menu = {}

try {
  info = wx.getWindowInfo ? wx.getWindowInfo() : wx.getSystemInfoSync()
} catch (error) {
  info = {}
}

try {
  menu = wx.getMenuButtonBoundingClientRect()
} catch (error) {
  menu = {}
}

const statusBarHeight = info.statusBarHeight || 20
const gap = menu.top ? Math.max(4, menu.top - statusBarHeight) : 6
const navBarHeight = menu.height ? menu.height + gap * 2 : 44

module.exports = {
  statusBarHeight,
  navBarHeight,
  windowWidth: info.windowWidth || 375,
  windowHeight: info.windowHeight || 667,
  pixelRatio: info.pixelRatio || 2,
  safeArea: info.safeArea || null
}
