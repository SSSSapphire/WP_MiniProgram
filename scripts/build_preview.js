const fs = require('fs')
const path = require('path')

const root = process.cwd()
const mini = path.join(root, 'miniprogram')
const outDir = path.join(root, 'design-preview')
const { venues } = require(path.join(mini, 'data/venues.js'))
const { events } = require(path.join(mini, 'data/events.js'))
const { classes, getRankings, meta } = require(path.join(mini, 'data/rankings.js'))

const appCss = fs.readFileSync(path.join(mini, 'app.wxss'), 'utf8')
const tabCss = fs.readFileSync(path.join(mini, 'custom-tab-bar/index.wxss'), 'utf8')

function cssFor(page) {
  const pageCss = fs.readFileSync(path.join(mini, 'pages', page, 'index.wxss'), 'utf8')
  const raw = [appCss, pageCss].join('\n')
  return raw.replace(/(-?\d*\.?\d+)rpx/g, (_, n) => `${Number(n) / 2}px`)
}

function pageCssFor(page) {
  const raw = cssFor(page)
  return `<style>
html, body { margin: 0; padding: 0; background: #f4f1e8; }
body {
  width: 375px;
  color: #141511;
  font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", sans-serif;
  font-size: 14px;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}
div, span, img, button, input { box-sizing: border-box; }
img { display: block; }
button { margin: 0; padding: 0; background: transparent; border: 0; font: inherit; color: inherit; }
.wp-nav-inner { padding-right: 100px; }
.venue-card, .event-card { animation: none !important; opacity: 1 !important; transform: none !important; }
.tabbar-shell, .actionbar, .event-actionbar { width: 375px !important; right: auto !important; }
${raw}
${tabCss.replace(/(-?\d*\.?\d+)rpx/g, (_, n) => `${Number(n) / 2}px`)}
</style>`
}

function img(src) {
  return `../miniprogram${src}`
}

function nav() {
  return `
  <div class="wp-nav" style="padding-top: 44px;">
    <div class="wp-nav-inner">
      <div class="wp-brand">
        <div class="wp-logo"><span class="wp-logo__text">WP</span></div>
        <div class="wp-brand__copy">
          <span class="wp-brand__name">WORLD POWERLIFTING</span>
          <span class="wp-brand__sub">CHINA · <span>中国</span></span>
        </div>
      </div>
    </div>
  </div>`
}

function tabbar(selected, compact = false) {
  const items = [
    ['venues', '场馆'],
    ['events', '赛事'],
    ['rankings', '排名']
  ]
  return `
  <div class="tabbar-shell">
    <div class="tabbar">
      ${items.map(([key, label], index) => `
        <div class="tabbar__item ${selected === index ? 'is-active' : ''}">
          <img class="tabbar__icon" src="../miniprogram/assets/icons/tab-${key}${selected === index ? '-active' : ''}.png" />
          <span class="tabbar__label">${label}</span>
        </div>`).join('')}
    </div>
  </div>`
}

function doc(title, css, body, height) {
  return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=375, initial-scale=1" />
<title>${title}</title>
${css}
</head>
<body>
${body}
</body>
</html>`
}

function buildVenues() {
  const cards = venues.map((v, i) => `
    <div class="venue-card" style="animation-delay:${i * 42}ms">
      <div class="venue-card__visual">
        <img class="venue-card__image" src="${img(v.cover)}" />
        <div class="venue-card__shade"></div>
        <div class="venue-card__badge"><div class="venue-card__badge-dot"></div><span>WP</span></div>
        <div class="venue-card__arrow"><span>↗</span></div>
      </div>
      <div class="venue-card__body">
        <span class="venue-card__name">${v.name}</span>
        <div class="venue-card__loc">
          <span class="venue-card__city">${v.city}</span>
          <span class="venue-card__divider">·</span>
          <span class="venue-card__district">${v.district}</span>
        </div>
      </div>
    </div>`).join('')

  const body = `
  <div class="page page--tab venues-page">
    <div class="ambient ambient--one"></div>
    <div class="ambient ambient--two"></div>
    ${nav()}

    <div class="hero">
      <div class="eyebrow hero__eyebrow"><div class="eyebrow__mark"></div><span>WP CHINA · PARTNER GYMS</span></div>
      <div class="hero__title">
        <div class="hero__line">找到你的</div>
        <div class="hero__line"><span class="hero__accent">训练场</span><span class="hero__dot">.</span></div>
      </div>
      <div class="hero__sub"><span>8 家认证合作场馆，覆盖 8 座城市。</span><span>从第一把空杆，到下一次 PB。</span></div>
      <div class="hero__meta">
        <div class="hero__stat"><span class="hero__stat-num num">8</span><span class="hero__stat-label">合作场馆</span></div>
        <div class="hero__stat"><span class="hero__stat-num num">8</span><span class="hero__stat-label">覆盖城市</span></div>
        <div class="hero__stat"><span class="hero__stat-num num">100%</span><span class="hero__stat-label">WP 认证</span></div>
      </div>
    </div>

    <div class="search">
      <div class="search__icon"></div>
      <span class="search__placeholder" style="font-size:12.5px;color:#aaa79c;flex:1">搜索场馆名称、城市或地址</span>
    </div>

    <div class="city-scroll"><div class="city-track">
      ${['全部', '北京', '上海', '广州', '深圳', '成都', '杭州', '武汉', '西安'].map((c, i) => `<div class="city-chip ${i === 0 ? 'is-active' : ''}"><span>${c}</span></div>`).join('')}
    </div></div>

    <div class="section-head">
      <div class="section-head__left"><span class="section-head__title">合作场馆</span><span class="section-head__count num">8</span></div>
      <div class="section-head__right"><div class="section-head__dot"></div><span>WP VERIFIED</span></div>
    </div>

    <div class="venue-grid">${cards}</div>

    <div class="partner">
      <div class="partner__eyebrow"><span>WP CHINA / PARTNER NETWORK</span><span class="num">09 ↗</span></div>
      <div class="partner__title"><span>把你的场馆，</span><span>加入 WP 版图。</span></div>
      <div class="partner__footer"><span>申请成为合作场馆</span><div class="partner__line"></div></div>
    </div>

    <div class="footmark"><span class="footmark__brand">WORLD POWERLIFTING CHINA</span><span class="footmark__copy">© 2026 / ALL RIGHTS RESERVED</span></div>
  </div>
  ${tabbar(0)}`

  fs.writeFileSync(path.join(outDir, 'home.html'), doc('WP CHINA · 场馆', pageCssFor('venues'), body))
}

function buildEvents() {
  const list = events.filter((e) => !e.isPast).sort((a, b) => (a.start > b.start ? 1 : -1))
  const cards = list.map((e, i) => `
    <div class="event-card" style="animation-delay:${i * 55}ms">
      <div class="event-card__visual">
        <img class="event-card__image" src="${img(e.cover)}" />
        <div class="event-card__shade"></div>
        <div class="event-date"><span class="event-date__day num">${e.day}</span><span class="event-date__month">${e.month}</span></div>
        <div class="event-status event-status--${e.tone}"><div class="event-status__dot"></div><span>${e.status}</span></div>
        <div class="event-card__visual-foot"><span>${e.category}</span><span class="event-card__visual-city">${e.city}</span></div>
      </div>
      <div class="event-card__body">
        <div class="event-card__titles"><span class="event-card__title">${e.title}</span><span class="event-card__subtitle">${e.subtitle}</span></div>
        <span class="event-card__en">${e.en}</span>
        <div class="event-card__meta"><span class="num">${e.dateText}</span><span class="event-card__meta-dot">·</span><span class="event-card__venue">${e.venue}</span></div>
        <div class="event-card__foot">
          <div class="event-card__fee"><span class="event-card__fee-label">ENTRY</span><span class="event-card__fee-value num">${e.entryFee}</span></div>
          <div class="event-card__more"><span>查看详情</span><span class="event-card__more-arrow">↗</span></div>
        </div>
      </div>
    </div>`).join('')

  const body = `
  <div class="page page--tab events-page">
    <div class="event-ambient"></div>
    ${nav()}
    <div class="events-hero">
      <div class="eyebrow"><div class="eyebrow__mark"></div><span>WP CHINA / COMPETITION</span></div>
      <div class="events-title"><span>踏上赛场</span><span class="events-title__dot">.</span></div>
      <div class="events-sub"><span>从第一次检录，到站上亚洲赛场。</span><span>这里记录 WP 中国每一场认证赛事。</span></div>
      <div class="season-strip">
        <div class="season-strip__left"><span class="season-strip__label">SEASON</span><span class="season-strip__value num">2026 / 27</span></div>
        <div class="season-strip__right"><span class="season-strip__number num">6</span><span class="season-strip__unit">场认证赛事</span></div>
      </div>
    </div>

    <div class="event-switch">
      <div class="event-switch__item is-active"><span>即将开始</span><span class="event-switch__count num">4</span></div>
      <div class="event-switch__item"><span>已结束</span><span class="event-switch__count num">2</span></div>
    </div>

    <div class="event-category-scroll"><div class="event-category-track">
      ${['全部', '全国赛', '分站赛', '新人赛', '国际赛'].map((c, i) => `<div class="event-category ${i === 0 ? 'is-active' : ''}">${c}</div>`).join('')}
    </div></div>

    <div class="event-section-head"><span class="event-section-head__title">UPCOMING</span><span class="event-section-head__count num">4 EVENTS</span></div>
    <div class="event-list">${cards}</div>
    <div class="event-foot"><span class="event-foot__brand">WP CHINA · SANCTIONED EVENTS</span><span class="event-foot__note">赛事信息以 WP 中国官方最终公告为准</span></div>
  </div>
  ${tabbar(1)}`

  fs.writeFileSync(path.join(outDir, 'events.html'), doc('WP CHINA · 赛事', pageCssFor('events'), body))
}

function buildRankings() {
  const list = getRankings('men', '83')
  const champion = list[0]
  const rest = list.slice(1)
  const rows = rest.map((a) => `
    <div class="standing-row ${a.rank === 2 || a.rank === 3 ? 'is-podium' : ''}">
      <div class="standing-row__rank num">${a.rankLabel}</div>
      <div class="standing-row__athlete">
        <div class="standing-row__avatar">${a.initial}</div>
        <div class="standing-row__copy">
          <div class="standing-row__name-line"><span class="standing-row__name">${a.name}</span><span class="standing-row__bw num">${a.bodyweight}kg</span></div>
          <span class="standing-row__club">${a.club}</span>
        </div>
      </div>
      <div class="standing-row__total"><span class="standing-row__total-num num">${a.total}</span><span class="standing-row__total-unit">kg</span></div>
    </div>`).join('')

  const body = `
  <div class="page page--tab rankings-page">
    <div class="ranking-ambient"></div>
    ${nav()}
    <div class="rankings-hero">
      <div class="eyebrow"><div class="eyebrow__mark"></div><span>WP CHINA / RANKINGS</span></div>
      <div class="rankings-title"><span>全国排名</span><span class="rankings-title__dot">.</span></div>
      <div class="rankings-sub"><span>${meta.season} · 认证赛事成绩汇总</span><span>更新于 ${meta.updatedAt}</span></div>
    </div>

    <div class="filter-panel">
      <div class="filter-panel__top">
        <div class="sex-switch"><div class="sex-switch__item is-active">男子</div><div class="sex-switch__item">女子</div></div>
        <div class="filter-panel__season"><span class="filter-panel__season-num num">2026</span><span class="filter-panel__season-label">SEASON</span></div>
      </div>
      <div class="class-display">
        <div class="class-display__main"><span class="class-display__num num">83</span><span class="class-display__kg">KG</span></div>
        <div class="class-display__copy"><span class="class-display__label">MEN / WEIGHT CLASS</span><span class="class-display__name">轻次重量级</span></div>
      </div>
      <div class="class-scroll"><div class="class-track">
        ${classes.map((c) => `<div class="class-pill ${c.key === '83' ? 'is-active' : ''}"><span class="class-pill__num num">${c.label}</span><span class="class-pill__unit">KG</span></div>`).join('')}
      </div></div>
    </div>

    <div class="champion">
      <div class="champion__top"><span class="champion__eyebrow">TOP TOTAL / 榜首</span><span class="champion__rule">MEN · 83KG</span></div>
      <div class="champion__main">
        <div class="champion__rank num">01</div>
        <div class="champion__identity"><span class="champion__name">${champion.name}</span><span class="champion__club">${champion.club}</span></div>
        <div class="champion__total"><span class="champion__total-num num">${champion.total}</span><span class="champion__total-unit">KG</span></div>
      </div>
      <div class="champion__lifts">
        <div class="champion__lift"><span class="champion__lift-label">SQUAT / 深蹲</span><span class="champion__lift-value num">${champion.squat}</span></div>
        <div class="champion__lift"><span class="champion__lift-label">BENCH / 卧推</span><span class="champion__lift-value num">${champion.bench}</span></div>
        <div class="champion__lift"><span class="champion__lift-label">DEADLIFT / 硬拉</span><span class="champion__lift-value num">${champion.deadlift}</span></div>
      </div>
      <div class="champion__hint"><span>点击查看成绩明细</span><span>→</span></div>
    </div>

    <div class="standings">
      <div class="standings__head"><div class="standings__head-left"><span class="standings__title">追赶者</span><span class="standings__sub">CHASERS</span></div><span class="standings__count num">4 ATHLETES</span></div>
      <div class="standings__columns"><span class="standings__col-rank">#</span><span class="standings__col-athlete">运动员 / 场馆</span><span class="standings__col-total">总成绩</span></div>
      ${rows}
    </div>

    <div class="ranking-note">
      <div class="ranking-note__icon">i</div>
      <div class="ranking-note__copy"><span class="ranking-note__title">关于排名</span><span class="ranking-note__text">本页为小程序界面演示数据，用于展示排名查询与筛选交互。正式成绩、体重级别与排名请以 World Powerlifting 官方公示为准。</span></div>
    </div>
    <div class="ranking-foot"><span>WORLD POWERLIFTING CHINA</span><span>RANKINGS / ${meta.updatedAt}</span></div>
  </div>
  ${tabbar(2)}`

  fs.writeFileSync(path.join(outDir, 'rankings.html'), doc('WP CHINA · 排名', pageCssFor('rankings'), body))
}

function buildDetail() {
  const v = venues[0]
  const body = `
  <div class="page detail-page">
    <div class="hero">
      <div class="hero__swiper"><img class="hero__image" src="${img(v.images[0])}" /></div>
      <div class="hero__shade hero__shade--top"></div>
      <div class="hero__shade hero__shade--bottom"></div>
      <div class="hero__nav" style="padding-top:44px"><div class="hero__back"><div class="back-arrow"></div></div></div>
      <div class="hero__meta">
        <div class="hero__tag"><div class="hero__tag-dot"></div><span>${v.tag}</span></div>
        <div class="hero__counter num"><span>1</span><span class="hero__counter-total">/ 3</span></div>
      </div>
    </div>

    <div class="detail-sheet">
      <div class="detail-head">
        <div class="detail-head__kicker"><span>CERTIFIED PARTNER CLUB</span><span class="num">SINCE ${v.stats[2].value}</span></div>
        <span class="detail-head__title">${v.name}</span>
        <span class="detail-head__en">${v.en}</span>
        <div class="detail-head__loc"><div class="location-pin"></div><span class="detail-head__city">${v.city} · ${v.district}</span><span class="detail-head__divider">/</span><span class="detail-head__address">${v.address}</span></div>
      </div>

      <div class="stats">
        ${v.stats.map((s) => `<div class="stat"><div class="stat__value"><span class="stat__num num">${s.value}</span><span class="stat__unit">${s.unit}</span></div><span class="stat__label">${s.label}</span></div>`).join('')}
      </div>

      <div class="section">
        <div class="section-head"><div class="section-head__index">01</div><span class="section-head__title">关于场馆</span><div class="section-head__line"></div></div>
        <div class="intro">${v.intro.map((p) => `<span class="intro__p">${p}</span>`).join('')}</div>
        <div class="facilities">${v.facilities.map((f) => `<div class="facility"><div class="facility__mark"></div><span>${f}</span></div>`).join('')}</div>
      </div>

      <div class="section">
        <div class="section-head"><div class="section-head__index">02</div><span class="section-head__title">地理位置</span><div class="section-head__line"></div></div>
        <div class="location-card">
          <div class="map-wrap"><div class="map" style="background:linear-gradient(135deg,#dfe2d6 0%,#eae7dc 48%,#d9ddcf 100%);position:relative;overflow:hidden"><div style="position:absolute;left:-20px;top:40px;width:360px;height:8px;background:#c9cabf;transform:rotate(-18deg)"></div><div style="position:absolute;left:50px;top:0;width:10px;height:200px;background:#faf8ef;border-left:1px solid #d2d0c4"></div><div style="position:absolute;left:200px;top:30px;width:5px;height:210px;background:#c1c5b8;transform:rotate(12deg)"></div><div style="position:absolute;left:88px;top:88px;width:26px;height:34px;background:#111310;border-radius:50% 50% 50% 0;transform:rotate(-45deg);border:3px solid #d7ff3e"></div></div><div class="map__corner"><span>MAP / 16F</span></div></div>
          <div class="location-card__body">
            <div class="location-card__row"><div class="location-card__copy"><span class="location-card__label">ADDRESS</span><span class="location-card__address">${v.address}</span></div><div class="location-card__go"><span>导航</span><span class="location-card__go-arrow">↗</span></div></div>
            <div class="location-card__rule"></div>
            <div class="info-row"><span class="info-row__label">营业时间</span><span class="info-row__value">${v.hours}</span></div>
            <div class="info-row"><span class="info-row__label">联系电话</span><span class="info-row__value num">${v.phone}</span></div>
          </div>
        </div>
      </div>

      <div class="section section--contact" id="contact">
        <div class="section-head"><div class="section-head__index">03</div><span class="section-head__title">联系方式</span><div class="section-head__line"></div></div>
        <div class="contact-card">
          <div class="contact-card__glow"></div>
          <div class="contact-card__top">
            <div class="contact-card__copy"><span class="contact-card__eyebrow">WECHAT / 微信</span><span class="contact-card__title">扫码添加</span><span class="contact-card__title">场馆顾问</span><span class="contact-card__sub">咨询课程、预约体验或了解近期赛事。</span></div>
            <div class="qr-box"><img class="qr-box__image" src="${img(v.qr)}" /><span class="qr-box__hint">点击放大</span></div>
          </div>
          <div class="contact-card__id"><div class="contact-card__id-copy"><span class="contact-card__id-label">WECHAT ID</span><span class="contact-card__id-value num">${v.wechat}</span></div><div class="copy-btn">复制</div></div>
          <div class="contact-card__person"><div class="contact-card__avatar">${v.contactName}</div><div class="contact-card__person-copy"><span class="contact-card__person-name">${v.contactName}</span><span class="contact-card__person-role">${v.contactRole}</span></div><div class="contact-card__phone"><span class="contact-card__phone-label">TEL</span><span>电话联系</span></div></div>
        </div>
      </div>

      <div class="detail-foot"><span>WORLD POWERLIFTING CHINA</span><span>场馆信息以门店实际公示为准</span></div>
      <div class="detail-bottom-space"></div>
    </div>

    <div class="actionbar">
      <div class="actionbar__mini"><span class="actionbar__mini-icon">TEL</span><span class="actionbar__mini-label">电话</span></div>
      <div class="actionbar__primary"><span>导航到馆</span><span class="actionbar__arrow">↗</span></div>
      <div class="actionbar__dark"><span>微信咨询</span></div>
    </div>
  </div>`

  fs.writeFileSync(path.join(outDir, 'detail.html'), doc('WP CHINA · 场馆详情', pageCssFor('venue-detail'), body))
}

function buildEventDetail() {
  const e = events[0]
  const body = `
  <div class="page event-detail-page">
    <div class="event-hero">
      <img class="event-hero__image" src="${img(e.cover)}" />
      <div class="event-hero__shade event-hero__shade--top"></div>
      <div class="event-hero__shade event-hero__shade--bottom"></div>
      <div class="event-hero__nav" style="padding-top:44px"><div class="event-hero__back"><div class="back-arrow"></div></div></div>
      <div class="event-hero__bottom">
        <div class="event-hero__status event-hero__status--${e.tone}"><div class="event-hero__status-dot"></div><span>${e.status}</span></div>
        <div class="event-hero__date"><span class="event-hero__day num">${e.day}</span><span class="event-hero__month">${e.month} / ${e.year}</span></div>
      </div>
    </div>

    <div class="event-sheet">
      <div class="event-kicker"><span>WP CHINA SANCTIONED EVENT</span><span class="num">${e.city}</span></div>
      <div class="event-title"><span>${e.title}</span><span class="event-title__sub">${e.subtitle}</span></div>
      <span class="event-en">${e.en}</span>
      <div class="event-meta-line"><span class="num">${e.dateText}</span><div class="event-meta-line__dot"></div><span>${e.city} · ${e.category}</span></div>

      <div class="event-info">
        <div class="event-info__cell"><span class="event-info__label">DATE / 日期</span><span class="event-info__value num">${e.dateText}</span></div>
        <div class="event-info__cell"><span class="event-info__label">CITY / 城市</span><span class="event-info__value">${e.city}</span></div>
        <div class="event-info__cell"><span class="event-info__label">ENTRY / 报名费</span><span class="event-info__value num">${e.entryFee}</span></div>
        <div class="event-info__cell"><span class="event-info__label">DEADLINE / 截止</span><span class="event-info__value num">${e.deadline}</span></div>
      </div>

      <div class="event-section">
        <div class="section-head"><div class="section-head__index">01</div><span class="section-head__title">赛事介绍</span><div class="section-head__line"></div></div>
        <span class="event-intro">${e.intro}</span>
        <div class="venue-panel">
          <div class="venue-panel__mark"><span>LOC</span></div>
          <div class="venue-panel__copy"><span class="venue-panel__label">COMPETITION VENUE</span><span class="venue-panel__name">${e.venue}</span><span class="venue-panel__address">${e.address}</span></div>
          <span class="venue-panel__num num">${e.day}</span>
        </div>
      </div>

      <div class="event-section">
        <div class="section-head"><div class="section-head__index">02</div><span class="section-head__title">组别设置</span><div class="section-head__line"></div></div>
        <div class="division-list">${e.divisions.map((d) => `<div class="division"><div class="division__mark"></div><span>${d}</span></div>`).join('')}</div>
        <div class="capacity-row"><span class="capacity-row__label">CAPACITY / 规模</span><span class="capacity-row__value">${e.capacity}</span></div>
      </div>

      <div class="event-section">
        <div class="section-head"><div class="section-head__index">03</div><span class="section-head__title">赛事日程</span><div class="section-head__line"></div></div>
        <div class="timeline">
          ${e.schedule.map((s, i) => `<div class="timeline__item"><div class="timeline__rail"><div class="timeline__dot"></div>${i === e.schedule.length - 1 ? '' : '<div class="timeline__line"></div>'}</div><div class="timeline__copy"><span class="timeline__time num">${s.time}</span><span class="timeline__title">${s.title}</span><span class="timeline__desc">${s.desc}</span></div></div>`).join('')}
        </div>
      </div>

      <div class="event-notice">
        <div class="event-notice__head"><div class="event-notice__mark">!</div><span>参赛提示</span></div>
        <span class="event-notice__text">所有参赛选手须持有效身份证件，并按 World Powerlifting 最新规则完成装备检查。未成年人参赛需由监护人签署同意书。</span>
      </div>

      <div class="event-detail-foot"><span>WORLD POWERLIFTING CHINA</span><span>赛事信息以官方最终公告为准</span></div>
      <div class="event-detail-space"></div>
    </div>

    <div class="event-actionbar">
      <button class="event-actionbar__share"><span class="event-actionbar__share-icon">↗</span><span>分享</span></button>
      <div class="event-actionbar__primary event-actionbar__primary--${e.tone}"><span>立即报名</span><span class="event-actionbar__arrow">→</span></div>
    </div>
  </div>`

  fs.writeFileSync(path.join(outDir, 'event-detail.html'), doc('WP CHINA · 赛事详情', pageCssFor('event-detail'), body))
}

buildVenues()
buildEvents()
buildRankings()
buildDetail()
buildEventDetail()
console.log('preview html built')
