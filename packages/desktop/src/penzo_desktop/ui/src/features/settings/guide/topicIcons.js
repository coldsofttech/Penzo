/** The same icons as the pages have in the main menu. */
const ICONS = new Map([
  ['home', 'house'],
  ['accounts', 'wallet2'],
  ['transactions', 'receipt'],
  ['regular-payments', 'arrow-repeat'],
  ['reporting', 'bar-chart'],
  ['institutions', 'bank'],
  ['merchants', 'shop'],
  ['categories', 'tags'],
  ['profiles', 'people'],
  ['my-profile', 'person-circle'],
  ['notifications', 'bell'],
  ['currencies', 'currency-exchange'],
  ['remote', 'phone'],
  ['rules', 'funnel'],
  ['statements', 'paperclip'],
  ['shortcuts', 'keyboard'],
  ['privacy', 'shield-lock'],
  ['terms', 'file-text'],
]);

export const topicIcon = (id) => ICONS.get(id) ?? 'file-text';
