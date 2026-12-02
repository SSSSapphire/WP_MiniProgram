const baseVenues = require('../data/venues')
const baseEvents = require('../data/events')
const baseSponsors = require('../data/sponsors')

const KEY = 'wp_admin_overrides_v1'

function readAll() {
  try {
    return wx.getStorageSync(KEY) || {}
  } catch (error) {
    return {}
  }
}

function writeAll(value) {
  wx.setStorageSync(KEY, value || {})
}

function mergeById(baseList, patches) {
  const map = patches || {}
  return baseList.map((item) => {
    const patch = map[item.id]
    return patch ? Object.assign({}, item, patch) : item
  })
}

function todayKey() {
  const now = new Date()
  const month = `${now.getMonth() + 1}`.padStart(2, '0')
  const day = `${now.getDate()}`.padStart(2, '0')
  return `${now.getFullYear()}-${month}-${day}`
}

function isUpcomingEvent(item) {
  return item.upcoming === true || item.status === '未开始' || String(item.date || '') > todayKey()
}

function baseEventIds() {
  return new Set(
    (baseEvents.events || []).concat(baseEvents.upcoming || []).map((item) => item.id)
  )
}

function customEvents(all) {
  const ids = baseEventIds()
  return Object.keys(all.events || {})
    .filter((id) => ids.has(id) === false)
    .map((id) => all.events[id])
    .filter(Boolean)
}

function getVenues() {
  const all = readAll()
  const removed = all.removedVenues || []
  return mergeById(baseVenues.venues, all.venues).filter((item) => removed.indexOf(item.id) === -1)
}

function getVenue(id) {
  return getVenues().find((item) => item.id === id) || null
}

function getEvents() {
  const all = readAll()
  const removed = all.removedEvents || []
  return mergeById(baseEvents.events, all.events)
    .concat(customEvents(all))
    .filter((item) => removed.indexOf(item.id) === -1 && !isUpcomingEvent(item))
    .sort((a, b) => String(b.date).localeCompare(String(a.date)))
}

function getUpcoming() {
  const all = readAll()
  const removed = all.removedEvents || []
  return mergeById(baseEvents.upcoming || [], all.events)
    .concat(customEvents(all))
    .filter((item) => removed.indexOf(item.id) === -1 && isUpcomingEvent(item))
    .sort((a, b) => String(a.date).localeCompare(String(b.date)))
}

function getEvent(id) {
  return getEvents().find((item) => item.id === id)
    || getUpcoming().find((item) => item.id === id)
    || null
}

function saveVenue(id, patch) {
  const all = readAll()
  all.venues = all.venues || {}
  all.venues[id] = Object.assign({}, all.venues[id] || {}, patch)
  all.removedVenues = (all.removedVenues || []).filter((item) => item !== id)
  writeAll(all)
}

function deleteVenue(id) {
  const all = readAll()
  all.venues = all.venues || {}
  delete all.venues[id]
  all.removedVenues = Array.from(new Set([].concat(all.removedVenues || [], id)))
  writeAll(all)
}

function saveEvent(id, patch) {
  const all = readAll()
  all.events = all.events || {}
  all.events[id] = Object.assign({}, all.events[id] || {}, patch)
  all.removedEvents = (all.removedEvents || []).filter((item) => item !== id)
  writeAll(all)
}

function deleteEvent(id) {
  const all = readAll()
  all.events = all.events || {}
  delete all.events[id]
  all.removedEvents = Array.from(new Set([].concat(all.removedEvents || [], id)))
  writeAll(all)
}


function getPartners() {
  const all = readAll()
  const removed = all.removedPartners || []
  return mergeById(baseSponsors.sponsors || [], all.partners)
    .filter((item) => removed.indexOf(item.id) === -1)
    .sort((a, b) => String(a.no || '').localeCompare(String(b.no || '')))
}

function getPartner(id) {
  return getPartners().find((item) => item.id === id) || null
}

function savePartner(id, patch) {
  const all = readAll()
  all.partners = all.partners || {}
  all.partners[id] = Object.assign({}, all.partners[id] || {}, patch)
  all.removedPartners = (all.removedPartners || []).filter((item) => item !== id)
  writeAll(all)
}

function deletePartner(id) {
  const all = readAll()
  all.partners = all.partners || {}
  delete all.partners[id]
  all.removedPartners = Array.from(new Set([].concat(all.removedPartners || [], id)))
  writeAll(all)
}

function importSchedule(list, year) {
  if (!Array.isArray(list) || !list.length) {
    throw new Error('赛程文件必须包含非空 events 数组')
  }
  const all = readAll()
  all.events = all.events || {}
  all.removedEvents = all.removedEvents || []
  if (year) {
    Object.keys(all.events).forEach((id) => {
      const item = all.events[id]
      if (item && item.custom && String(item.year) === String(year)) {
        delete all.events[id]
      }
    })
  }
  let count = 0
  list.forEach((raw, index) => {
    const date = String(raw.date || '').slice(0, 10)
    const name = String(raw.name || '').trim()
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !name) {
      throw new Error(`第 ${index + 1} 条缺少有效 date 或 name`)
    }
    if (year && date.slice(0, 4) !== String(year)) {
      throw new Error(`第 ${index + 1} 条日期不属于 ${year} 年`)
    }
    const id = String(raw.id || `schedule-${date}-${index + 1}`)
    const upcoming = raw.status === '未开始' || raw.upcoming === true || date > todayKey()
    const event = Object.assign({}, raw, {
      id,
      name,
      date,
      dateLabel: `${date.slice(5, 7)}.${date.slice(8, 10)}`,
      year: date.slice(0, 4),
      month: date.slice(5, 7),
      yearMonth: date.slice(0, 7),
      status: raw.status || (upcoming ? '未开始' : '已结束'),
      upcoming,
      custom: true,
      lifters: Number(raw.lifters) || 0,
      bestTotal: Number(raw.bestTotal) || 0,
      scored: Number(raw.scored) || 0,
      limit: Number(raw.limit) || 0
    })
    all.events[id] = event
    all.removedEvents = all.removedEvents.filter((item) => item !== id)
    count += 1
  })
  writeAll(all)
  return count
}

function exportData() {
  return JSON.stringify({
    venues: getVenues(),
    events: getEvents(),
    partners: getPartners()
  }, null, 2)
}

function importData(text) {
  const data = JSON.parse(text)
  if (!data || !Array.isArray(data.venues) || !Array.isArray(data.events)) {
    throw new Error('JSON 必须包含 venues 和 events 两个数组')
  }
  const venues = {}
  data.venues.forEach((item) => {
    if (item && item.id) {
      venues[item.id] = item
    }
  })
  const events = {}
  data.events.forEach((item) => {
    if (item && item.id) {
      events[item.id] = item
    }
  })
  const partners = {}
  ;(data.partners || []).forEach((item) => {
    if (item && item.id) {
      partners[item.id] = item
    }
  })
  writeAll({ venues, events, partners })
}

function reset() {
  wx.removeStorageSync(KEY)
}

module.exports = {
  getVenues,
  getVenue,
  getEvents,
  getUpcoming,
  getEvent,
  getPartners,
  getPartner,
  savePartner,
  deletePartner,
  saveVenue,
  saveEvent,
  importSchedule,
  deleteVenue,
  deleteEvent,
  exportData,
  importData,
  reset
}
