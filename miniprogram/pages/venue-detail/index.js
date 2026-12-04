const metrics = require('../../utils/system')
const { getVenue } = require('../../utils/store')

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    backTop: metrics.statusBarHeight + 10,
    venue: null,
    current: 0,
    markers: []
  },

  onLoad(options) {
    const found = getVenue(options.id) || getVenue('jiaxing-lixing')
    const images = (found.portrait
      ? [found.portrait].concat((found.images || []).filter((src) => src !== found.portrait))
      : (found.images || [])).filter(Boolean)
    const venue = { ...found, images }
    this.setData({
      venue,
      markers: [{
        id: 1,
        latitude: venue.lat,
        longitude: venue.lng,
        iconPath: '/assets/icons/map-pin.png',
        width: 32,
        height: 32
      }]
    })
  },

  goBack() {
    wx.navigateBack({
      delta: 1,
      fail() {
        wx.switchTab({ url: '/pages/venues/index' })
      }
    })
  },

  onSwiperChange(event) {
    this.setData({ current: event.detail.current })
  },

  previewImage(event) {
    const current = event.currentTarget.dataset.src || this.data.venue.images[this.data.current]
    wx.previewImage({
      current,
      urls: this.data.venue.images
    })
  },

  previewQr() {
    wx.previewImage({
      current: this.data.venue.qr,
      urls: [this.data.venue.qr]
    })
  },

  openLocation() {
    const venue = this.data.venue
    wx.openLocation({
      latitude: venue.lat,
      longitude: venue.lng,
      name: venue.name,
      address: venue.address,
      scale: 17
    })
  },

  goEvent(event) {
    const id = event.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/event-detail/index?id=${id}` })
  },

  scrollContact() {
    wx.pageScrollTo({ selector: '#contact', duration: 280 })
  },

  copyWechat() {
    const wechat = this.data.venue.wechat
    if (!wechat) {
      this.previewQr()
      return
    }
    wx.setClipboardData({ data: wechat })
  },

  onShareAppMessage() {
    const venue = this.data.venue
    return {
      title: `${venue.name} · WP CHINA 2026 认证场馆`,
      path: `/pages/venue-detail/index?id=${venue.id}`,
      imageUrl: venue.cover
    }
  },

  onShareTimeline() {
    const venue = this.data.venue
    return { title: `${venue.name} · WP CHINA`, imageUrl: venue.cover }
  }
})
