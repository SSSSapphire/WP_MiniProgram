const metrics = require('../../utils/system')

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    backTop: metrics.statusBarHeight + 10,
    links: [
      { label: 'World Powerlifting', en: 'WORLD POWERLIFTING', url: 'https://worldpowerlifting.com/' },
      { label: 'WP China', en: 'WORLD POWERLIFTING CHINA', url: 'http://www.worldpowerliftingchina.com/' }
    ],
    rules: [
      { label: '男子级别', value: '62 / 69 / 77 / 85 / 94 / 105 / 120 / 120+ KG' },
      { label: '女子级别', value: '48 / 53 / 58 / 64 / 72 / 84 / 100 / 100+ KG' },
      { label: '年龄组', value: '少年组 / 青年组 / 公开组 / 大师组' },
      { label: '试举', value: '深蹲、卧推、硬拉各 3 次，取最高有效成绩' },
      { label: '排名', value: '三项总成绩最高者胜；跨级别比较使用 Wilks 2020' }
    ],
    steps: [
      { title: '联系 WP CHINA', text: '通过官方微信或赛事联系人，确认你要以运动员、场馆或赛事主办方身份加入。' },
      { title: '提交资料', text: '运动员提交身份与体重信息；场馆按材料清单提交资质、图片与联系方式；赛事提交日期、场地与报名限额。' },
      { title: '完成注册 / 认证', text: '按 WP CHINA 当期政策完成注册、场馆认证或赛事认证，具体费用与权益以官方公布为准。' },
      { title: '参加认证赛', text: '参加 WP CHINA 认证赛事，完赛成绩进入小程序排名；场馆与赛事信息同步展示。' }
    ]
  },

  goBack() {
    wx.navigateBack({
      delta: 1,
      fail() {
        wx.switchTab({ url: '/pages/venues/index' })
      }
    })
  },

  previewQr() {
    wx.previewImage({
      current: '/assets/wp/wpchina-qr.png',
      urls: ['/assets/wp/wpchina-qr.png']
    })
  },

  copyLink(event) {
    const url = event.currentTarget.dataset.url
    if (!url) return
    wx.setClipboardData({
      data: url,
      success() {
        wx.showToast({ title: '链接已复制', icon: 'none' })
      }
    })
  },

  openRecords() {
    wx.navigateTo({ url: '/pages/records/index' })
  },

  openCalculator() {
    wx.navigateTo({ url: '/pages/calculator/index' })
  },

  onShareAppMessage() {
    return {
      title: '关于 WP · 简介 / 加入 / 规则',
      path: '/pages/about/index',
      imageUrl: '/assets/share.jpg'
    }
  },

  onShareTimeline() {
    return { title: '关于 WP · WP CHINA', imageUrl: '/assets/share.jpg' }
  }
})
