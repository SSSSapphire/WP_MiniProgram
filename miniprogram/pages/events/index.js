const metrics = require('../../utils/system')
const { meta } = require('../../data/events')
const store = require('../../utils/store')

function todayKey() {
  const now = new Date()
  const month = `${now.getMonth() + 1}`.padStart(2, '0')
  const day = `${now.getDate()}`.padStart(2, '0')
  return `${now.getFullYear()}-${month}-${day}`
}

function decorateUpcoming(event) {
  const today = todayKey()
  const deadline = event.registrationDeadline || event.date
  const todayTime = new Date(`${today}T00:00:00`).getTime()
  const deadlineTime = new Date(`${deadline}T00:00:00`).getTime()
  const days = Math.round((deadlineTime - todayTime) / 86400000)
  const closed = today >= deadline
  let openText = `${days} 天后截止`
  if (closed) {
    openText = '报名已截止 · 赛事未开始'
  } else if (days <= 0) {
    openText = '今日截止'
  } else if (days === 1) {
    openText = '明日截止'
  }
  return Object.assign({}, event, {
    state: closed ? '报名已截止' : '报名中',
    isClosed: closed,
    deadlineLabel: deadline.replace(/-/g, '.'),
    openText,
    limitText: event.limit ? `${event.limit} 人` : '待公布'
  })
}
const initialEvents = store.getEvents()
const initialUpcoming = store.getUpcoming()

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    allEvents: initialEvents,
    events: initialEvents,
    featured: initialEvents[0] || null,
    rest: initialEvents.slice(1),
    upcoming: initialUpcoming.map(decorateUpcoming),
    resultCount: initialEvents.length,
    activeTab: initialUpcoming.length ? 'upcoming' : 'past',
    meta
  },

  onShow() {
    if (typeof this.getTabBar === 'function' && this.getTabBar()) {
      this.getTabBar().setData({ selected: 1 })
    }
    const allEvents = store.getEvents()
    const upcoming = store.getUpcoming().map(decorateUpcoming)
    this.setData({ allEvents, upcoming }, () => this.applyFilter())
  },

  switchStatus(event) {
    this.setData({ activeTab: event.currentTarget.dataset.tab })
  },

  applyFilter() {
    const list = this.data.allEvents
    this.setData({
      events: list,
      featured: list[0] || null,
      rest: list.slice(1),
      resultCount: list.length
    })
  },

  goDetail(event) {
    const id = event.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/event-detail/index?id=${id}` })
  },

  openUpcoming(event) {
    const id = event.currentTarget.dataset.id
    const item = this.data.upcoming.find((row) => row.id === id)
    if (!item) return
    if (item.venueId) {
      wx.navigateTo({ url: `/pages/venue-detail/index?id=${item.venueId}` })
      return
    }
    wx.showToast({ title: '场馆信息待公布', icon: 'none' })
    wx.navigateTo({ url: `/pages/event-detail/index?id=${item.id}` })
  },

  openHistory() {
    wx.navigateTo({ url: '/pages/history/index' })
  },

  onShareAppMessage() {
    return {
      title: 'WP CHINA 2026 赛季赛历',
      path: '/pages/events/index',
      imageUrl: '/assets/share.jpg'
    }
  },

  onShareTimeline() {
    return { title: 'WP CHINA 2026 赛季赛历', imageUrl: '/assets/share.jpg' }
  }
})
