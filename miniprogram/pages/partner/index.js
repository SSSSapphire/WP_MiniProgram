const metrics = require('../../utils/system')
const store = require('../../utils/store')

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    backTop: metrics.statusBarHeight + 10,
    partner: null,
    intro: [],
    images: []
  },

  onLoad(options) {
    const id = decodeURIComponent(options.id || '')
    const partner = store.getPartner(id)
    if (!partner) {
      wx.showToast({ title: '合作伙伴不存在', icon: 'none' })
      setTimeout(() => wx.navigateBack(), 900)
      return
    }
    const intro = Array.isArray(partner.intro)
      ? partner.intro.filter(Boolean)
      : String(partner.intro || '').split('\n').filter(Boolean)
    const images = Array.isArray(partner.images) ? partner.images.filter(Boolean) : []
    this.setData({ partner, intro, images })
  },

  goBack() {
    wx.navigateBack()
  },

  previewImage(event) {
    const current = event.currentTarget.dataset.src
    wx.previewImage({ current, urls: this.data.images })
  },

  copyText(event) {
    const value = event.currentTarget.dataset.value || ''
    if (!value) return
    wx.setClipboardData({
      data: value,
      success: () => wx.showToast({ title: '已复制', icon: 'none' })
    })
  },

  callPhone(event) {
    const phone = event.currentTarget.dataset.value || ''
    if (phone) wx.makePhoneCall({ phoneNumber: phone })
  },

  onShareAppMessage() {
    const partner = this.data.partner
    return {
      title: partner ? `${partner.name} · WP CHINA 合作伙伴` : 'WP CHINA 合作伙伴',
      path: `/pages/partner/index?id=${partner ? partner.id : ''}`,
      imageUrl: '/assets/share.jpg'
    }
  }
})
