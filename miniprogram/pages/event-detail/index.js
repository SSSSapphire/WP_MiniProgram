const metrics = require('../../utils/system')
const { entries: historyEntries } = require('../../data/history')
const { getEvent, getVenue } = require('../../utils/store')
const { calculate } = require('../../utils/wilks')

const DISCIPLINES = {
  full: { label: '三项赛', en: 'FULL POWER', metric: '总成绩', order: 0 },
  bench: { label: '卧推单项', en: 'BENCH ONLY', metric: '卧推', order: 1 },
  deadlift: { label: '硬拉单项', en: 'DEADLIFT ONLY', metric: '硬拉', order: 2 },
  squat: { label: '深蹲单项', en: 'SQUAT ONLY', metric: '深蹲', order: 3 },
  incomplete: { label: '未完成', en: 'UNFINISHED', metric: '成绩', order: 4 }
}

function number(value) {
  const n = Number(value)
  return Number.isFinite(n) ? n : 0
}

function disciplineOf(row) {
  const squat = number(row.squat)
  const bench = number(row.bench)
  const deadlift = number(row.deadlift)
  if (squat > 0 && bench > 0 && deadlift > 0) return 'full'
  if (squat === 0 && bench > 0 && deadlift === 0) return 'bench'
  if (squat === 0 && bench === 0 && deadlift > 0) return 'deadlift'
  if (squat > 0 && bench === 0 && deadlift === 0) return 'squat'
  return 'incomplete'
}

function decorate(row, index) {
  const squat = number(row.squat)
  const bench = number(row.bench)
  const deadlift = number(row.deadlift)
  const total = number(row.total)
  const type = disciplineOf(row)
  const sex = row.sex === 'F' ? 'women' : 'men'
  let metricValue = 0
  let coefficient = null
  let wilks = null
  if (type === 'full') {
    metricValue = total
    const result = calculate(sex, number(row.bw), total)
    coefficient = result && result.coefficient ? result.coefficient : null
    wilks = result && result.points ? result.points : null
  } else if (type === 'bench') {
    metricValue = bench
  } else if (type === 'deadlift') {
    metricValue = deadlift
  } else if (type === 'squat') {
    metricValue = squat
  }
  return {
    ...row,
    _key: index,
    discipline: type,
    disciplineLabel: DISCIPLINES[type].label,
    metricValue,
    metricUnit: type === 'full' ? 'KG' : 'KG',
    coefficient,
    coefficientText: coefficient ? coefficient.toFixed(3) : '',
    wilks,
    wilksText: wilks ? wilks.toFixed(2) : ''
  }
}

function sortGroup(rows, type) {
  return rows.slice().sort((a, b) => {
    if (type === 'full') {
      return (b.wilks || 0) - (a.wilks || 0) || b.metricValue - a.metricValue
    }
    if (type === 'incomplete') {
      return a.name.localeCompare(b.name)
    }
    return b.metricValue - a.metricValue
  })
}

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    backTop: metrics.statusBarHeight + 10,
    event: null,
    venue: null,
    classCount: 0,
    disciplines: [],
    activeDiscipline: '',
    activeMeta: null,
    rows: [],
    metricHead: '总成绩',
    resultNote: ''
  },

  onLoad(options) {
    const event = getEvent(options.id) || historyEntries.find((item) => item.id === options.id)
    if (!event) {
      wx.showToast({ title: '赛事不存在', icon: 'none' })
      this.setData({ event: null })
      setTimeout(() => wx.navigateBack({ delta: 1 }), 700)
      return
    }
    const venue = event.venueId ? getVenue(event.venueId) : null
    const classes = {}
    const allRows = (event.results || event.top || []).map((row, index) => {
      classes[row.class] = true
      return decorate(row, index)
    })
    const groups = {}
    Object.keys(DISCIPLINES).forEach((key) => { groups[key] = [] })
    allRows.forEach((row) => groups[row.discipline].push(row))
    Object.keys(groups).forEach((key) => {
      groups[key] = sortGroup(groups[key], key).map((row, index) => ({
        ...row,
        rank: key === 'incomplete' ? 0 : index + 1
      }))
    })
    const disciplines = Object.keys(DISCIPLINES)
      .filter((key) => groups[key].length)
      .sort((a, b) => DISCIPLINES[a].order - DISCIPLINES[b].order)
      .map((key) => ({
        key,
        label: DISCIPLINES[key].label,
        en: DISCIPLINES[key].en,
        count: groups[key].length
      }))
    const activeDiscipline = disciplines.length ? disciplines[0].key : ''
    const fullCount = groups.full.length
    const activeMeta = activeDiscipline ? DISCIPLINES[activeDiscipline] : null
    this.eventGroups = groups
    this.setData({
      event,
      venue,
      classCount: Object.keys(classes).length,
      disciplines,
      activeDiscipline,
      activeMeta,
      rows: activeDiscipline ? groups[activeDiscipline] : [],
      metricHead: activeDiscipline === 'full' ? '总成绩 / Wilks 2020' : (activeMeta ? activeMeta.metric : '成绩'),
      resultNote: this.noteFor(activeDiscipline, groups, fullCount)
    })
  },

  noteFor(key, groups, fullCount) {
    if (!key) return '赛事尚未开始，成绩将在赛后更新。'
    if (key === 'full') {
      return `三项赛共 ${fullCount} 名选手，按 Wilks 2020 分数（系数 × 总成绩）排序；卧推、硬拉、深蹲单项分别在独立分组排名。`
    }
    if (key === 'incomplete') {
      return `共 ${groups.incomplete.length} 名选手至少缺少一项成绩，不参与正式排名；完整三项成绩请切换“三项赛”。`
    }
    return `${DISCIPLINES[key].label}共 ${groups[key].length} 名选手，按该项重量排序，不参与三项总成绩排名。`
  },

  switchDiscipline(event) {
    const key = event.currentTarget.dataset.key
    if (!key || !this.eventGroups || !this.eventGroups[key]) return
    const groups = this.eventGroups
    const meta = DISCIPLINES[key]
    this.setData({
      activeDiscipline: key,
      activeMeta: meta,
      rows: groups[key],
      metricHead: key === 'full' ? '总成绩 / Wilks 2020' : meta.metric,
      resultNote: this.noteFor(key, groups, groups.full.length)
    })
  },

  openAthlete(event) {
    const name = event.currentTarget.dataset.name
    const sex = event.currentTarget.dataset.sex || ''
    if (!name) return
    wx.navigateTo({
      url: `/pages/athlete/index?name=${encodeURIComponent(name)}&sex=${encodeURIComponent(sex)}`
    })
  },

  goBack() {
    wx.navigateBack({
      delta: 1,
      fail() {
        wx.switchTab({ url: '/pages/events/index' })
      }
    })
  },

  goVenue() {
    if (!this.data.venue) {
      return
    }
    wx.navigateTo({ url: `/pages/venue-detail/index?id=${this.data.venue.id}` })
  },

  previewCover() {
    const event = this.data.event
    if (!event) return
    wx.previewImage({ current: event.cover, urls: [event.cover] })
  },

  onShareAppMessage() {
    const event = this.data.event
    if (!event) return {}
    return {
      title: `${event.name} · WP CHINA ${event.year || '2026'}`,
      path: `/pages/event-detail/index?id=${event.id}`,
      imageUrl: event.cover
    }
  },

  onShareTimeline() {
    const event = this.data.event
    if (!event) return {}
    return { title: `${event.name} · WP CHINA ${event.year || '2026'}`, imageUrl: event.cover }
  }
})
