const metrics = require('../../utils/system')
const { divisions, ageGroups, classes, meta, getRecords } = require('../../data/records')

const DEFAULT_CLASS = { men: '85', women: '72' }

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    sex: 'men',
    division: 'open',
    ageGroup: '40-44',
    activeClass: DEFAULT_CLASS.men,
    divisions,
    ageGroups,
    classList: classes.open.men,
    rows: [],
    meta,
    sexLabel: '男子',
    divisionLabel: '公开组',
    ageLabel: '40-44',
    classLabel: '85 KG'
  },

  onLoad() {
    this.load()
  },

  load() {
    const { sex, division, ageGroup } = this.data
    const classList = classes[division][sex]
    const fallback = classList.includes(DEFAULT_CLASS[sex]) ? DEFAULT_CLASS[sex] : classList[0]
    const activeClass = classList.includes(this.data.activeClass) ? this.data.activeClass : fallback
    const decorate = (record) => {
      if (!record) {
        return record
      }
      return {
        ...record,
        dateText: record.date ? record.date.replace(/-/g, '.') : ''
      }
    }
    const rows = getRecords(sex, activeClass, division, ageGroup).map((row) => ({
      key: row.key,
      label: row.label,
      world: decorate(row.world),
      china: decorate(row.china)
    }))
    const divisionItem = divisions.find((item) => item.key === division)
    this.setData({
      activeClass,
      classList,
      rows,
      sexLabel: sex === 'men' ? '男子' : '女子',
      divisionLabel: divisionItem ? divisionItem.label : '公开组',
      ageLabel: ageGroup,
      classLabel: `${activeClass} KG`
    })
  },

  switchSex(event) {
    const sex = event.currentTarget.dataset.sex
    if (sex === this.data.sex) {
      return
    }
    this.setData({ sex, activeClass: DEFAULT_CLASS[sex] })
    this.load()
  },

  switchDivision(event) {
    const division = event.currentTarget.dataset.key
    if (division === this.data.division) {
      return
    }
    const classList = classes[division][this.data.sex]
    const fallback = classList.includes(DEFAULT_CLASS[this.data.sex])
      ? DEFAULT_CLASS[this.data.sex]
      : classList[0]
    this.setData({ division, activeClass: fallback })
    this.load()
  },

  pickAge(event) {
    const ageGroup = event.currentTarget.dataset.key
    if (ageGroup === this.data.ageGroup) {
      return
    }
    this.setData({ ageGroup })
    this.load()
  },

  pickClass(event) {
    const key = event.currentTarget.dataset.key
    if (key === this.data.activeClass) {
      return
    }
    this.setData({ activeClass: key })
    this.load()
  },

  goBack() {
    wx.navigateBack({
      delta: 1,
      fail() {
        wx.switchTab({ url: '/pages/rankings/index' })
      }
    })
  },

  onShareAppMessage() {
    const scope = this.data.division === 'masters'
      ? `${this.data.divisionLabel} ${this.data.ageLabel}`
      : this.data.divisionLabel
    return {
      title: `WP CHINA ${this.data.sexLabel} ${scope} ${this.data.classLabel} 纪录`,
      path: '/pages/records/index',
      imageUrl: '/assets/share.jpg'
    }
  }
})
