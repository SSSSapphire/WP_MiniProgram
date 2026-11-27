// Wilks 2020 (Wilks2020) — coefficients from OpenPowerlifting.
// The scale factor is 600, not 500 (that is the original Wilks formula).
const COEFF = {
  men: [47.4617885411949, 8.47206137941125, 0.073694103462609, -0.00139583381094385, 0.00000707665973070743, -0.0000000120804336482315],
  women: [-125.425539779509, 13.7121941940668, -0.0330725063103405, -0.0010504000506583, 0.00000938773881462799, -0.000000023334613884954]
}

function clampBodyweight(sex, bodyweight) {
  const value = Number(bodyweight) || 0
  if (sex === 'women') {
    return Math.min(150.95, Math.max(40, value))
  }
  return Math.min(200.95, Math.max(40, value))
}

function coefficient(sex, bodyweight) {
  const side = sex === 'women' ? 'women' : 'men'
  const bw = clampBodyweight(side, bodyweight)
  const [a, b, c, d, e, f] = COEFF[side]
  const denominator = a + b * bw + c * Math.pow(bw, 2) + d * Math.pow(bw, 3) + e * Math.pow(bw, 4) + f * Math.pow(bw, 5)
  if (!denominator || denominator <= 0) {
    return 0
  }
  return 600 / denominator
}

function calculate(sex, bodyweight, total) {
  const bw = Number(bodyweight) || 0
  const liftTotal = Number(total) || 0
  const coef = coefficient(sex, bw)
  const points = coef * liftTotal
  return {
    sex: sex === 'women' ? 'women' : 'men',
    bodyweight: bw,
    total: liftTotal,
    coefficient: Number(coef.toFixed(4)),
    points: Number(points.toFixed(2))
  }
}

function standing(sex, points, distribution) {
  const list = distribution || []
  const value = Number(points) || 0
  let low = 0
  let high = list.length
  while (low < high) {
    const mid = (low + high) >> 1
    if (list[mid] <= value) {
      low = mid + 1
    } else {
      high = mid
    }
  }
  const belowOrEqual = low
  const count = list.length
  return {
    rank: Math.max(1, count - belowOrEqual + 1),
    count,
    percentile: count ? Number(((belowOrEqual / count) * 100).toFixed(1)) : 0,
    below: belowOrEqual
  }
}

module.exports = { COEFF, coefficient, calculate, standing, clampBodyweight }
