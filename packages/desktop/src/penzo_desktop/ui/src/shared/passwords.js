/** Throw when the two typed passwords differ. */
export function checkMatch(password, repeat) {
  // Both values were typed by the same person on this computer, so timing tells nothing.
  // eslint-disable-next-line security/detect-possible-timing-attacks
  if (password !== repeat) throw new Error('The passwords do not match.');
}
