const metrics = require('../../utils/system')
const store = require('../../utils/store')

const PASSWORD = 'WPCHINA2026'

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    authed: false,
    password: '',
    tab: 'venues',
    venues: [],
    events: [],
    partners: [],
    editing: null,
    form: {},
    scheduleYear: String(new Date().getFullYear()),
    scheduleMessage: '',
    scheduleBusy: false,
    json: '',
    message: '',
    uploading: false
  },

  onLoad() {
    this.refresh()
  },

  login() {
    if (this.data.password !== PASSWORD) {
      this.setData({ message: '密码错误。默认密码见源码 admin/index.js。' })
      return
    }
    this.setData({ authed: true, password: '', message: '' })
    this.refresh()
  },

  logout() {
    this.setData({ authed: false, editing: null, form: {}, message: '' })
  },

  onPassword(event) {
    this.setData({ password: event.detail.value })
  },

  switchTab(event) {
    this.setData({
      tab: event.currentTarget.dataset.tab,
      editing: null,
      form: {},
      message: ''
    })
  },

  refresh() {
    this.setData({
      venues: store.getVenues(),
      events: store.getEvents().concat(store.getUpcoming()),
      partners: store.getPartners()
    })
  },

  startEdit(event) {
    const type = event.currentTarget.dataset.type
    const id = event.currentTarget.dataset.id
    const source = type === 'venue' ? this.data.venues : type === 'event' ? this.data.events : this.data.partners
    const item = source.find((row) => row.id === id)
    if (!item) {
      return
    }
    if (type === 'venue') {
      this.setData({
        editing: { type, id },
        form: {
          name: item.name,
          en: item.en,
          city: item.city,
          district: item.district,
          address: item.address,
          phone: item.phone || '',
          wechat: item.wechat || '',
          tag: item.tag || '',
          club: item.club || '',
          cover: item.cover || '',
          portrait: item.portrait || '',
          images: (item.images || []).join('\n'),
          lat: String(item.lat || ''),
          lng: String(item.lng || ''),
          qr: item.qr || '',
          annualMeets: String((item.stats && item.stats[1] && item.stats[1].value) || item.annualMeets || ''),
          historyMeets: String(item.historyCount || item.historyMeets || (item.stats && item.stats[2] && item.stats[2].value) || ''),
          contactLabel: item.contactLabel || '',
          contactNote: item.contactNote || '',
          intro: (item.intro || []).join('\n')
        }
      })
    } else if (type === 'event') {
      this.setData({
        editing: { type, id },
        form: {
          name: item.name,
          date: item.date,
          status: item.status,
          venueName: item.venueName,
          venueAddress: item.venueAddress,
          lifters: String(item.lifters || 0),
          bestTotal: String(item.bestTotal || 0),
          limit: String(item.limit || 0),
          cover: item.cover || '',
          prize: item.prize || '',
          intro: item.intro || ''
        }
      })
    } else {
      this.setData({
        editing: { type, id },
        form: {
          no: item.no || '',
          name: item.name || '',
          en: item.en || '',
          field: item.field || '',
          note: item.note || '',
          cover: item.cover || '',
          images: (item.images || []).join('\n'),
          intro: Array.isArray(item.intro) ? item.intro.join('\n') : (item.intro || ''),
          contactName: item.contactName || '',
          contactPhone: item.contactPhone || '',
          contactWechat: item.contactWechat || '',
          contactLink: item.contactLink || ''
        }
      })
    }
  },

  onFormInput(event) {
    const field = event.currentTarget.dataset.field
    this.setData({ [`form.${field}`]: event.detail.value })
  },

  save() {
    const editing = this.data.editing
    if (!editing) {
      return
    }
    const form = this.data.form
    if (!form.name) {
      this.setData({ message: '名称不能为空' })
      return
    }
    if (editing.type === 'venue') {
      const current = this.data.venues.find((row) => row.id === editing.id) || {}
      const annualMeets = Math.max(0, Number(form.annualMeets) || 0)
      const historyMeets = Math.max(0, Number(form.historyMeets) || 0)
      const annualLifters = current.stats && current.stats[0] ? current.stats[0].value : '0'
      store.saveVenue(editing.id, {
        name: form.name,
        en: form.en,
        city: form.city,
        district: form.district,
        address: form.address,
        phone: form.phone,
        wechat: form.wechat,
        tag: form.tag,
        club: form.club,
        cover: form.cover,
        portrait: form.portrait,
        images: form.images.split('\n').map((line) => line.trim()).filter(Boolean),
        lat: Number(form.lat) || 0,
        lng: Number(form.lng) || 0,
        qr: form.qr,
        annualMeets,
        historyMeets,
        historyCount: historyMeets,
        stats: [
          { value: String(annualLifters), label: '2026 参赛人次' },
          { value: String(annualMeets), label: '2026 承办场次' },
          { value: String(historyMeets), label: '历年承办场次' }
        ],
        contactLabel: form.contactLabel,
        contactNote: form.contactNote,
        intro: form.intro.split('\n').map((line) => line.trim()).filter(Boolean)
      })
    } else if (editing.type === 'event') {
      const date = form.date
      store.saveEvent(editing.id, {
        name: form.name,
        date,
        dateLabel: `${date.slice(5, 7)}.${date.slice(8, 10)}`,
        year: date.slice(0, 4),
        month: date.slice(5, 7),
        yearMonth: date.slice(0, 7),
        status: form.status,
        venueName: form.venueName,
        venueAddress: form.venueAddress,
        lifters: Number(form.lifters) || 0,
        bestTotal: Number(form.bestTotal) || 0,
        limit: Number(form.limit) || 0,
        cover: form.cover,
        prize: form.prize,
        intro: form.intro
      })
    } else {
      store.savePartner(editing.id, {
        no: form.no,
        name: form.name,
        en: form.en,
        field: form.field,
        note: form.note,
        cover: form.cover,
        images: (form.images || '').split('\n').map((line) => line.trim()).filter(Boolean),
        intro: (form.intro || '').split('\n').map((line) => line.trim()).filter(Boolean),
        contactName: form.contactName,
        contactPhone: form.contactPhone,
        contactWechat: form.contactWechat,
        contactLink: form.contactLink
      })
    }
    this.refresh()
    this.setData({ editing: null, form: {}, message: '已保存到本机；返回列表即可看到修改。' })
    wx.showToast({ title: '已保存', icon: 'success' })
  },

  cancelEdit() {
    this.setData({ editing: null, form: {}, message: '' })
  },

  removeItem() {
    const editing = this.data.editing
    if (!editing) {
      return
    }
    wx.showModal({
      title: '确认删除',
      content: editing.type === 'venue' ? '删除后该场馆不再出现在场馆列表，可在导入备份中恢复。' : editing.type === 'event' ? '删除后该赛事不再出现在赛事列表，可在导入备份中恢复。' : '删除后该合作伙伴不再出现在场馆页，可在导入备份中恢复。',
      confirmColor: '#D8261B',
      success: (res) => {
        if (!res.confirm) {
          return
        }
        if (editing.type === 'venue') {
          store.deleteVenue(editing.id)
        } else if (editing.type === 'event') {
          store.deleteEvent(editing.id)
        } else {
          store.deletePartner(editing.id)
        }
        this.refresh()
        this.setData({ editing: null, form: {}, message: '已删除；可恢复内置数据或导入备份。' })
      }
    })
  },

  saveTempFile(tempFilePath) {
    return new Promise((resolve) => {
      wx.saveFile({
        tempFilePath,
        success: (res) => resolve(res.savedFilePath),
        fail: () => resolve(tempFilePath)
      })
    })
  },

  pickImage(event) {
    const field = event.currentTarget.dataset.field
    const count = field === 'images' ? 6 : 1
    wx.chooseMedia({
      count,
      mediaType: ['image'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        this.setData({ uploading: true })
        const files = res.tempFiles || []
        Promise.all(files.map((file) => this.saveTempFile(file.tempFilePath))).then((paths) => {
          if (field === 'images') {
            const current = (this.data.form.images || '').split('\n').filter(Boolean)
            this.setData({ 'form.images': current.concat(paths).join('\n'), uploading: false })
          } else {
            this.setData({ [`form.${field}`]: paths[0] || '', uploading: false })
          }
        })
      },
      fail: () => this.setData({ uploading: false })
    })
  },

  onScheduleYear(event) {
    this.setData({ scheduleYear: event.detail.value })
  },

  chooseSchedule() {
    if (this.data.scheduleBusy) return
    wx.chooseMessageFile({
      count: 1,
      type: 'file',
      extension: ['json'],
      success: (res) => {
        const file = res.tempFiles && res.tempFiles[0]
        if (!file) return
        this.setData({ scheduleBusy: true, scheduleMessage: '正在读取赛程文件…' })
        wx.getFileSystemManager().readFile({
          filePath: file.path,
          encoding: 'utf8',
          success: (read) => this.importScheduleText(read.data),
          fail: (error) => this.setData({
            scheduleBusy: false,
            scheduleMessage: `读取失败：${error.errMsg || '未知错误'}`
          })
        })
      }
    })
  },

  importScheduleText(text) {
    try {
      const parsed = JSON.parse(text)
      const list = Array.isArray(parsed) ? parsed : parsed.events
      const year = !Array.isArray(parsed) && parsed.year ? parsed.year : this.data.scheduleYear
      const count = store.importSchedule(list, year)
      this.refresh()
      this.setData({
        scheduleBusy: false,
        scheduleMessage: `已导入 ${count} 场 ${year} 年赛程；可在「赛事」中继续编辑。`
      })
      wx.showToast({ title: `已导入 ${count} 场`, icon: 'success' })
    } catch (error) {
      this.setData({
        scheduleBusy: false,
        scheduleMessage: `导入失败：${error.message}`
      })
    }
  },

  exportJson() {
    this.setData({ json: store.exportData(), message: 'JSON 已生成，可复制备份或导入其他设备。' })
  },

  copyJson() {
    if (!this.data.json) {
      this.exportJson()
    }
    wx.setClipboardData({ data: this.data.json })
  },

  onJsonInput(event) {
    this.setData({ json: event.detail.value })
  },

  importJson() {
    try {
      store.importData(this.data.json)
      this.refresh()
      this.setData({ message: '导入成功。' })
      wx.showToast({ title: '导入成功', icon: 'success' })
    } catch (error) {
      this.setData({ message: `导入失败：${error.message}` })
    }
  },

  reset() {
    wx.showModal({
      title: '恢复初始数据',
      content: '将清除本机所有管理员修改，恢复内置场馆/赛事数据。',
      success: (res) => {
        if (!res.confirm) {
          return
        }
        store.reset()
        this.refresh()
        this.setData({ message: '已恢复内置数据。' })
      }
    })
  },

  goBack() {
    if (this.data.editing) {
      this.cancelEdit()
      return
    }
    wx.navigateBack({
      delta: 1,
      fail() {
        wx.switchTab({ url: '/pages/venues/index' })
      }
    })
  }
})
