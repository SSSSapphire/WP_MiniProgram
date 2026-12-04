const metrics = require('../../utils/system')
const { meta } = require('../../data/venues')
const { getVenues, getPartners } = require('../../utils/store')

const initialVenues = getVenues()

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    allVenues: initialVenues,
    venues: initialVenues,
    keyword: '',
    resultCount: initialVenues.length,
    meta,
    sponsors: getPartners(),
    cityCount: new Set(initialVenues.map((venue) => venue.city)).size
  },

  onShow() {
    if (typeof this.getTabBar === 'function' && this.getTabBar()) {
      this.getTabBar().setData({ selected: 0 })
    }
    const allVenues = getVenues()
    this.setData({
      allVenues,
      sponsors: getPartners(),
      cityCount: new Set(allVenues.map((venue) => venue.city)).size
    }, () => this.applyFilter())
  },

  onSearchInput(event) {
    this.setData({ keyword: event.detail.value })
    this.applyFilter()
  },

  clearSearch() {
    this.setData({ keyword: '' })
    this.applyFilter()
  },

  applyFilter() {
    const keyword = (this.data.keyword || '').trim().toLowerCase()
    const list = this.data.allVenues.filter((venue) => {
      if (!keyword) {
        return true
      }
      const haystack = [venue.name, venue.en, venue.city, venue.district, venue.address, venue.province]
        .join(' ')
        .toLowerCase()
      return haystack.indexOf(keyword) > -1
    })
    this.setData({ venues: list, resultCount: list.length })
  },

  goDetail(event) {
    const id = event.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/venue-detail/index?id=${id}` })
  },

  goPartner(event) {
    const id = event.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/partner/index?id=${id}` })
  },

  openAbout() {
    wx.navigateTo({ url: '/pages/about/index' })
  },

  openVenueKit() {
    wx.navigateTo({ url: '/pages/venue-kit/index' })
  },

  openAdmin() {
    wx.navigateTo({ url: '/pages/admin/index' })
  },

  onShareAppMessage() {
    return {
      title: 'WP CHINA 2026 认证场馆',
      path: '/pages/venues/index',
      imageUrl: '/assets/share.jpg'
    }
  },

  onShareTimeline() {
    return { title: 'WP CHINA 2026 认证场馆', imageUrl: '/assets/share.jpg' }
  }
})
