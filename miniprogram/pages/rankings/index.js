const metrics = require('../../utils/system')
const store = require('../../utils/store')
const { classes, meta, aliases } = require('../../data/rankings')
const { entries } = require('../../data/history')
const { calculate } = require('../../utils/wilks')

const DEFAULT_CLASS = { all: 'all', men: '85', women: '72' }
const ALL_CLASS = { key: 'all', label: '全部级别' }
const ALL_CLASSES = [].concat(classes.men, classes.women)

function classListFor(sex) {
  const source = sex === 'all' ? ALL_CLASSES : (classes[sex] || [])
  return [ALL_CLASS].concat(source)
}

function classMetaFor(sex, key) {
  if (key === 'all') {
    return ALL_CLASS
  }
  const source = sex === 'all' ? ALL_CLASSES : (classes[sex] || [])
  return source.find((item) => item.key === key) || ALL_CLASS
}

function sexLabelOf(sex) {
  if (sex === 'all') {
    return '全部'
  }
  return sex === 'men' ? '男子' : '女子'
}

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    sex: 'men',
    scope: 'all',
    classList: classListFor('men'),
    activeClass: DEFAULT_CLASS.men,
    classMeta: classMetaFor('men', DEFAULT_CLASS.men),
    champion: null,
    list: [],
    count: 0,
    scopeCount: 0,
    meta,
    scopeLabel: '历史最佳',
    sexLabel: '男子',
    sheetOpen: false,
    selected: null,
    keyword: '',
    allSex: 'men',
    allClass: 'all',
    allClassList: classListFor('men'),
    allClassMeta: ALL_CLASS,
    allRows: [],
    allCount: 0,
    allLabel: '男子 · 全部级别'
  },

  onLoad() {
    this.load()
  },

  onShow() {
    if (typeof this.getTabBar === 'function' && this.getTabBar()) {
      this.getTabBar().setData({ selected: 2 })
    }
  },

  load() {
    this.buildIndex(this.data.scope)
    this.updateTop()
    this.updateAll()
  },

  buildIndex(scope) {
    const byClass = {}
    const byAthlete = {}
    entries.forEach((entry) => {
      if (scope === '2026' && entry.year !== '2026') {
        return
      }
      ;(entry.results || []).forEach((row) => {
        if (!(row.squat > 0 && row.bench > 0 && row.deadlift > 0)) {
          return
        }
        const name = aliases[`${row.sex}|${row.name}`] || row.name
        const calc = calculate(row.sex === 'F' ? 'women' : 'men', row.bw, row.total)
        const item = {
          name,
          sex: row.sex,
          class: row.class,
          bw: row.bw,
          squat: row.squat,
          bench: row.bench,
          deadlift: row.deadlift,
          total: row.total,
          wilks: calc.points,
          meet: entry.name,
          date: entry.date,
          dateLabel: entry.date ? entry.date.replace(/-/g, '.') : entry.dateLabel,
          key: `${row.sex}|${name}|${row.class}`
        }
        const classKey = `${row.sex}|${name}|${row.class}`
        if (!byClass[classKey] || item.wilks > byClass[classKey].wilks) {
          byClass[classKey] = item
        }
        const athleteKey = `${row.sex}|${name}`
        if (!byAthlete[athleteKey] || item.wilks > byAthlete[athleteKey].wilks) {
          byAthlete[athleteKey] = item
        }
      })
    })
    this.classIndex = Object.values(byClass)
    this.athleteIndex = Object.values(byAthlete)
  },

  rowsFor(index, sex, classKey) {
    return index.filter((row) => {
      if (sex !== 'all' && row.sex !== (sex === 'women' ? 'F' : 'M')) {
        return false
      }
      return classKey === 'all' || row.class === classKey
    })
  },

  rankRows(rows) {
    return rows
      .slice()
      .sort((a, b) => b.wilks - a.wilks)
      .map((row, index) => Object.assign({}, row, {
        rank: index + 1,
        rankLabel: index + 1 < 10 ? `0${index + 1}` : String(index + 1)
      }))
  },

  updateTop() {
    const sex = this.data.sex
    const activeClass = this.data.activeClass
    const source = activeClass === 'all' ? this.athleteIndex : this.classIndex
    const rows = this.rankRows(this.rowsFor(source, sex, activeClass))
    const list = rows.slice(0, 10)
    this.setData({
      classList: classListFor(sex),
      classMeta: classMetaFor(sex, activeClass),
      champion: list[0] || null,
      list: list.slice(1),
      count: rows.length,
      scopeCount: rows.length,
      sexLabel: sexLabelOf(sex)
    })
  },

  updateAll() {
    const sex = this.data.allSex
    const classKey = this.data.allClass
    const source = classKey === 'all' ? this.athleteIndex : this.classIndex
    let rows = this.rankRows(this.rowsFor(source, sex, classKey))
    const keyword = (this.data.keyword || '').trim().toLowerCase()
    if (keyword) {
      rows = rows.filter((row) => `${row.name} ${row.class} ${row.meet}`.toLowerCase().indexOf(keyword) > -1)
    }
    const classLabel = classKey === 'all' ? '全部级别' : `${classKey} KG`
    this.setData({
      allClassList: classListFor(sex),
      allClassMeta: classMetaFor(sex, classKey),
      allRows: rows,
      allCount: rows.length,
      allLabel: `${sexLabelOf(sex)} · ${classLabel}${keyword ? ' · 搜索' : ''}`
    })
  },

  onSearch(event) {
    this.setData({ keyword: event.detail.value }, () => this.updateAll())
  },

  switchSex(event) {
    const sex = event.currentTarget.dataset.sex
    if (sex === this.data.sex) {
      return
    }
    const activeClass = sex === 'all' ? 'all'
      : (this.data.activeClass !== 'all' && classMetaFor(sex, this.data.activeClass).key === this.data.activeClass
        ? this.data.activeClass : DEFAULT_CLASS[sex])
    this.setData({ sex, activeClass }, () => {
      this.updateTop()
      this.updateAll()
    })
  },

  switchAllSex(event) {
    const allSex = event.currentTarget.dataset.sex
    if (allSex === this.data.allSex) {
      return
    }
    const allClass = allSex === 'all' ? 'all'
      : (this.data.allClass !== 'all' && classMetaFor(allSex, this.data.allClass).key === this.data.allClass
        ? this.data.allClass : 'all')
    this.setData({ allSex, allClass }, () => this.updateAll())
  },

  switchScope(event) {
    const scope = event.currentTarget.dataset.scope
    if (scope === this.data.scope) {
      return
    }
    this.setData({ scope, scopeLabel: scope === 'all' ? '历史最佳' : '2026 赛季' }, () => this.load())
  },

  pickClass(event) {
    const key = event.currentTarget.dataset.key
    if (key === this.data.activeClass) {
      return
    }
    this.setData({ activeClass: key }, () => this.updateTop())
  },

  pickAllClass(event) {
    const key = event.currentTarget.dataset.key
    if (key === this.data.allClass) {
      return
    }
    this.setData({ allClass: key }, () => this.updateAll())
  },

  openCalculator() {
    wx.navigateTo({ url: '/pages/calculator/index' })
  },

  openRecords() {
    wx.navigateTo({ url: '/pages/records/index' })
  },

  openSheet(event) {
    const item = event.currentTarget.dataset.item
    this.setData({ selected: item, sheetOpen: true })
    if (typeof this.getTabBar === 'function' && this.getTabBar()) {
      this.getTabBar().setData({ hidden: true })
    }
  },

  openAthlete() {
    const item = this.data.selected
    if (!item) {
      return
    }
    const sex = item.sex || (this.data.sex === 'women' ? 'F' : 'M')
    this.closeSheet()
    wx.navigateTo({
      url: `/pages/athlete/index?name=${encodeURIComponent(item.name)}&sex=${sex}`
    })
  },

  openMeet() {
    const item = this.data.selected
    if (!item || !item.date) {
      return
    }
    const live = store.getEvents().find((event) => event.date === item.date)
      || store.getUpcoming().find((event) => event.date === item.date)
    const archive = entries.find((event) => event.date === item.date)
    const id = live ? live.id : (archive ? archive.id : `archive-${item.date}`)
    this.closeSheet()
    wx.navigateTo({ url: `/pages/event-detail/index?id=${id}` })
  },

  closeSheet() {
    this.setData({ sheetOpen: false })
    if (typeof this.getTabBar === 'function' && this.getTabBar()) {
      this.getTabBar().setData({ hidden: false })
    }
  },

  stop() {},

  onShareAppMessage() {
    return {
      title: `WP CHINA ${this.data.scopeLabel} ${this.data.sexLabel} ${this.data.classMeta.label} Wilks 2020 排名`,
      path: '/pages/rankings/index',
      imageUrl: '/assets/share.jpg'
    }
  },

  onShareTimeline() {
    return {
      title: `WP CHINA ${this.data.scopeLabel} ${this.data.sexLabel} ${this.data.classMeta.label} Wilks 2020 排名`,
      imageUrl: '/assets/share.jpg'
    }
  }
})
