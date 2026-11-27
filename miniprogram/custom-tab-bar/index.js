Component({
  data: {
    selected: 0,
    hidden: false,
    list: [
      { pagePath: 'pages/venues/index', text: '场馆', en: 'VENUES' },
      { pagePath: 'pages/events/index', text: '赛事', en: 'EVENTS' },
      { pagePath: 'pages/rankings/index', text: '排名', en: 'RANKING' }
    ]
  },

  lifetimes: {
    attached() {
      const pages = getCurrentPages()
      const current = pages[pages.length - 1]
      if (!current || !current.route) {
        return
      }
      const index = this.data.list.findIndex((item) => item.pagePath === current.route)
      if (index > -1) {
        this.setData({ selected: index })
      }
    }
  },

  methods: {
    onSwitch(event) {
      const index = Number(event.currentTarget.dataset.index)
      if (index === this.data.selected) {
        return
      }
      const target = this.data.list[index]
      this.setData({ selected: index })
      wx.switchTab({
        url: `/${target.pagePath}`
      })
    }
  }
})
