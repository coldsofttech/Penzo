import Tabs from '../../shared/components/Tabs/Tabs.jsx';

const TABS = [
  ['categories', 'Categories'],
  ['merchants', 'Merchants'],
  ['rules', 'Rules'],
];

export default function CategoryTabs({ tab, admin, waiting, onTab }) {
  const tabs = admin ? [...TABS, ['pending', `Pending approval (${waiting})`]] : TABS;
  return <Tabs tabs={tabs} tab={tab} onTab={onTab} />;
}
