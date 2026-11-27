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
    .filter((item) => removed.indexOf(item.id) === -1)
    .sort((a, b) => String(b.date).localeCompare(String(a.date)))
}

function getUpcoming() {
  const all = readAll()
  const removed = all.removedEvents || []
  return mergeById(baseEvents.upcoming || [], all.events)
    .filter((item) => removed.indexOf(item.id) === -1)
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
  savePartner,
  deletePartner,
  saveVenue,
  saveEvent,
  deleteVenue,
  deleteEvent,
  exportData,
  importData,
  reset
}
