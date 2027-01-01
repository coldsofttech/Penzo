/** Take away the start-up screen once there is something to show in its place. */
export function hideSplash() {
  document.getElementById('splash')?.remove();
}
