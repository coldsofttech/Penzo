/** The button in a widget's settings that takes it off the page; `done` saves and closes. */
export const removeWidget = (done) => ({
  label: 'Remove widget',
  icon: 'trash',
  danger: true,
  onClick: () => done({ hidden: true }),
});
