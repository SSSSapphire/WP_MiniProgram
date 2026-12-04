const metrics = require('../../utils/system')

const SPECS = [
  {
    no: '01',
    type: '场馆 LOGO',
    format: 'PNG（透明底）',
    ratio: '1 : 1',
    size: '≥ 800 × 800 px，≤ 2 MB',
    note: '不要使用微信压缩图、截图或带大面积白底的图片；图形完整居中，四周留 8% 安全边距。'
  },
  {
    no: '02',
    type: '场馆封面',
    format: 'JPG / PNG',
    ratio: '4 : 3',
    size: '≥ 1600 × 1200 px，≤ 5 MB',
    note: '小程序场馆卡片和详情头图使用；建议训练区全景，主体居中，避免文字贴边。'
  },
  {
    no: '03',
    type: '场馆照片',
    format: 'JPG',
    ratio: '4 : 3',
    size: '≥ 1200 × 900 px，单张 ≤ 5 MB',
    note: '3–6 张：门头/外景、训练区、深蹲架、卧推台、自由重量区；不要使用网图。'
  },
  {
    no: '04',
    type: '赛事宣传图',
    format: 'JPG',
    ratio: '16 : 9',
    size: '≥ 1920 × 1080 px，≤ 5 MB',
    note: '赛事详情头图使用；如有人物肖像，请确认已获得肖像使用授权。'
  },
  {
    no: '05',
    type: '微信二维码',
    format: 'PNG',
    ratio: '1 : 1',
    size: '≥ 600 × 600 px',
    note: '使用原始二维码图片，不要裁剪、加滤镜或二次截图；二维码四周保留白边。'
  },
  {
    no: '06',
    type: '场馆竖版头图',
    format: 'JPG / PNG',
    ratio: '3 : 4',
    size: '≥ 1200 × 1600 px，≤ 5 MB',
    note: '场馆详情页头图；建议竖构图，人物/器械完整，主体位于画面中上部，避免重要内容贴边。'
  }
]

const DOCS = [
  '场馆中文名、英文名（用于卡片标题）。',
  '城市、区县、详细地址、所在省份。',
  '场馆简介 150–300 字：成立时间、场地面积、主营项目、教练/团队特色。',
  '设施列表：深蹲架、卧推台、硬拉台、自由重量区、更衣/淋浴等。',
  '营业时间、联系电话、微信 ID、联系人。',
  '场馆标签与认证信息（如 WP 联盟俱乐部）。',
  '地图经纬度（GCJ-02）或可定位的完整地址。'
]

Page({
  data: {
    statusBarHeight: metrics.statusBarHeight,
    backTop: metrics.statusBarHeight + 10,
    specs: SPECS,
    docs: DOCS,
    examples: [
      { label: '场馆封面 · 4:3', src: '/assets/venues/jiaxing-lixing.jpg' },
      { label: '训练区照片 · 4:3', src: '/assets/photo/p1.jpg' }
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

  previewImage(event) {
    const src = event.currentTarget.dataset.src
    if (!src) return
    wx.previewImage({ current: src, urls: [src] })
  },

  previewQr() {
    wx.previewImage({
      current: '/assets/wp/wpchina-qr.png',
      urls: ['/assets/wp/wpchina-qr.png']
    })
  },

  copyChecklist() {
    const lines = [
      'WP CHINA 场馆材料清单',
      '',
      '一、文字资料',
      ...this.data.docs.map((item, index) => `${index + 1}. ${item}`),
      '',
      '二、图片规格',
      ...this.data.specs.map((item) => `${item.no} ${item.type}｜${item.format}｜${item.ratio}｜${item.size}｜${item.note}`),
      '',
      '三、提交方式',
      '通过 WP CHINA 官方微信提交，或由管理员在数据管理后台录入。'
    ]
    wx.setClipboardData({
      data: lines.join('\n'),
      success() {
        wx.showToast({ title: '材料清单已复制', icon: 'none' })
      }
    })
  },

  openAdmin() {
    wx.navigateTo({ url: '/pages/admin/index' })
  },

  openAbout() {
    wx.navigateTo({ url: '/pages/about/index' })
  },

  onShareAppMessage() {
    return {
      title: 'WP CHINA 场馆材料清单｜格式与比例',
      path: '/pages/venue-kit/index',
      imageUrl: '/assets/share.jpg'
    }
  }
})
