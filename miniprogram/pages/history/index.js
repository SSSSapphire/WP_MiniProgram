const metrics = require('../../utils/system')
const { entries, meta } = require('../../data/history')

function monthsFor(list, year) {
  const set = new Set()
  list.forEach((entry) => {
    if (year === '全部' || entry.year === year) {
      set.add(entry.month)
    }
  })
  return ['全部'].concat(Array.from(set).sort().reverse())
}

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    meta,
    allEntries: entries,
    list: entries,
    years: ['全部'].concat(meta.years),
    months: ['全部'],
    activeYear: '全部',
    activeMonth: '全部',
    totalLifters: entries.reduce((sum, entry) => sum + entry.lifters, 0),
    resultCount: entries.length
  },

  onLoad() {
    this.applyFilter()
  },

  switchYear(event) {
    const activeYear = event.currentTarget.dataset.year
    if (activeYear === this.data.activeYear) {
      return
    }
    this.setData({
      activeYear,
      activeMonth: '全部',
      months: monthsFor(this.data.allEntries, activeYear)
    })
    this.applyFilter()
  },

  switchMonth(event) {
    const activeMonth = event.currentTarget.dataset.month
    if (activeMonth === this.data.activeMonth) {
      return
    }
    this.setData({ activeMonth })
    this.applyFilter()
  },

  applyFilter() {
    const { activeYear, activeMonth, allEntries } = this.data
    const list = allEntries.filter((entry) => {
      const yearOk = activeYear === '全部' || entry.year === activeYear
      const monthOk = activeMonth === '全部' || entry.month === activeMonth
      return yearOk && monthOk
    })
    this.setData({
      list,
      resultCount: list.length,
      months: monthsFor(allEntries, activeYear)
    })
  },

  openArchive(event) {
    const id = event.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/event-detail/index?id=${id}` })
  },

  goBack() {
    wx.navigateBack({
      delta: 1,
      fail() {
        wx.switchTab({ url: '/pages/events/index' })
      }
    })
  },

  onShareAppMessage() {
    return {
      title: 'WP CHINA 历史赛事',
      path: '/pages/history/index',
      imageUrl: '/assets/share.jpg'
    }
  }
})
