const metrics = require('../../utils/system')
const { men, women } = require('../../data/wilks')
const { calculate, standing } = require('../../utils/wilks')

const DEFAULTS = {
  men: { bodyweight: '83', total: '600' },
  women: { bodyweight: '63', total: '400' }
}

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    sex: 'men',
    bodyweight: DEFAULTS.men.bodyweight,
    total: DEFAULTS.men.total,
    result: null,
    place: null
  },

  onLoad() {
    this.compute()
  },

  switchSex(event) {
    const sex = event.currentTarget.dataset.sex
    if (sex === this.data.sex) {
      return
    }
    this.setData({
      sex,
      bodyweight: DEFAULTS[sex].bodyweight,
      total: DEFAULTS[sex].total
    }, () => this.compute())
  },

  onBodyweight(event) {
    this.setData({ bodyweight: event.detail.value }, () => this.compute())
  },

  onTotal(event) {
    this.setData({ total: event.detail.value }, () => this.compute())
  },

  compute() {
    const bodyweight = Number(this.data.bodyweight)
    const total = Number(this.data.total)
    const sex = this.data.sex
    const result = calculate(sex, bodyweight, total)
    const distribution = sex === 'women' ? women : men
    const place = standing(sex, result.points, distribution)
    this.setData({ result, place })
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
    return {
      title: 'Wilks 2020 计算器 · WP CHINA',
      path: '/pages/calculator/index',
      imageUrl: '/assets/share.jpg'
    }
  }
})
