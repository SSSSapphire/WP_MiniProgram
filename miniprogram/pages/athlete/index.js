const metrics = require('../../utils/system')
const { entries } = require('../../data/history')
const { aliases } = require('../../data/rankings')
const { calculate } = require('../../utils/wilks')

function number(value) {
  const n = Number(value)
  return Number.isFinite(n) ? n : 0
}

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    backTop: metrics.statusBarHeight + 10,
    name: '',
    sexLabel: '选手',
    rows: [],
    meets: 0,
    bestTotal: 0,
    bestWilks: '—',
    bestMeet: ''
  },

  onLoad(options) {
    const rawName = decodeURIComponent(options.name || '')
    const sex = decodeURIComponent(options.sex || '')
    if (!rawName) {
      wx.showToast({ title: '选手信息缺失', icon: 'none' })
      setTimeout(() => wx.navigateBack({ delta: 1 }), 700)
      return
    }
    const name = aliases[`${sex}|${rawName}`] || rawName
    const rows = []
    entries.forEach((entry) => {
      (entry.results || []).forEach((row) => {
        if (sex && row.sex !== sex) return
        const resultName = aliases[`${row.sex}|${row.name}`] || row.name
        if (resultName !== name) return
        const squat = number(row.squat)
        const bench = number(row.bench)
        const deadlift = number(row.deadlift)
        const total = number(row.total)
        const full = squat > 0 && bench > 0 && deadlift > 0
        const calc = full
          ? calculate(row.sex === 'F' ? 'women' : 'men', number(row.bw), total)
          : null
        const coefficient = calc ? calc.coefficient : null
        const wilks = calc ? calc.points : null
        rows.push({
          key: `${entry.id}-${rows.length}`,
          eventId: entry.id,
          date: entry.date,
          meet: entry.name,
          class: row.class,
          sex: row.sex,
          bw: row.bw,
          squat,
          bench,
          deadlift,
          total,
          full,
          coefficient: coefficient || 0,
          coefficientText: coefficient ? coefficient.toFixed(3) : '—',
          wilks: wilks || 0,
          wilksText: wilks ? wilks.toFixed(2) : '—'
        })
      })
    })
    rows.sort((a, b) => String(b.date).localeCompare(String(a.date)))
    const fullRows = rows.filter((row) => row.full)
    const best = fullRows.slice().sort((a, b) => b.total - a.total)[0]
    const bestWilksRow = fullRows.slice().sort((a, b) => b.wilks - a.wilks)[0]
    this.setData({
      name,
      sexLabel: sex === 'F' ? '女子选手' : '男子选手',
      rows,
      meets: rows.length,
      bestTotal: best ? best.total : 0,
      bestMeet: best ? best.meet : '',
      bestWilks: bestWilksRow ? bestWilksRow.wilks.toFixed(2) : '—'
    })
  },

  openMeet(event) {
    const id = event.currentTarget.dataset.id
    if (!id) return
    wx.navigateTo({ url: `/pages/event-detail/index?id=${encodeURIComponent(id)}` })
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
      title: `${this.data.name} · WP CHINA 生涯成绩`,
      path: `/pages/athlete/index?name=${encodeURIComponent(this.data.name)}&sex=${encodeURIComponent(this.data.rows[0] ? this.data.rows[0].sex : '')}`,
      imageUrl: '/assets/share.jpg'
    }
  }
})
