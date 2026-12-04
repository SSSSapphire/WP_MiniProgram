const metrics = require('../../utils/system')

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    backTop: metrics.statusBarHeight + 10,
    wpPhone: '+61 418 366 416',
    wpContactUrl: 'https://worldpowerlifting.com/contact-us/',
    links: [
      { label: 'World Powerlifting', en: 'WORLD POWERLIFTING', url: 'https://worldpowerlifting.com/' }
    ],
    rules: [
      { label: '男子级别', value: '62 / 69 / 77 / 85 / 94 / 105 / 120 / 120+ KG' },
      { label: '女子级别', value: '48 / 53 / 58 / 64 / 72 / 84 / 100 / 100+ KG' },
      { label: '年龄组', value: '少年组 / 青年组 / 公开组 / 大师组' },
      { label: '试举', value: '深蹲、卧推、硬拉各 3 次，取最高有效成绩' },
      { label: '排名', value: '三项总成绩最高者胜；跨级别比较使用 Wilks 2020' }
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

  callWp() {
    wx.makePhoneCall({
      phoneNumber: '61418366416',
      fail() {
        wx.setClipboardData({ data: '+61 418 366 416' })
      }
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
      title: '关于 World Powerlifting · 场馆加入 / 规则',
      path: '/pages/about/index',
      imageUrl: '/assets/share.jpg'
    }
  },

  onShareTimeline() {
    return { title: '关于 World Powerlifting · WP', imageUrl: '/assets/share.jpg' }
  }
})
