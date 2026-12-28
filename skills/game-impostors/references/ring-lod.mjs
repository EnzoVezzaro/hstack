// Original, pure reference math for an azimuth ring, not a rendering engine.
export function ringNeighbors(angle, count) {
  if (!Number.isFinite(angle) || !Number.isSafeInteger(count) || count < 2)
    throw new RangeError('finite angle and at least two captures required');
  const tau = 2 * Math.PI;
  const turns = ((angle % tau) + tau) % tau / tau * count;
  // A floating rounding at the seam is equivalent to the first capture.
  const position = turns >= count ? 0 : turns;
  const index = Math.floor(position);
  const fraction = position - index;
  return { first: index, second: (index + 1) % count, firstWeight: 1 - fraction, secondWeight: fraction };
}

export function chooseLOD(projectedPixels, previous, enterImpostorBelow, exitImpostorAbove) {
  if (![projectedPixels, enterImpostorBelow, exitImpostorAbove].every(Number.isFinite) ||
      projectedPixels < 0 || enterImpostorBelow < 0 || exitImpostorAbove <= enterImpostorBelow ||
      !['mesh', 'impostor'].includes(previous))
    throw new RangeError('invalid LOD state or thresholds');
  if (projectedPixels < enterImpostorBelow) return 'impostor';
  if (projectedPixels > exitImpostorAbove) return 'mesh';
  return previous;
}
