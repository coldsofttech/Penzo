const TABS = [
  ['categories', 'Categories'],
  ['merchants', 'Merchants'],
  ['rules', 'Rules'],
];

export default function CategoryTabs({ tab, admin, waiting, onTab }) {
  const tabs = admin ? [...TABS, ['pending', `Pending approval (${waiting})`]] : TABS;
  return (
    <div className="category-tabs" role="group" aria-label="Show">
      {tabs.map(([id, label]) => (
        <button key={id} type="button" aria-pressed={tab === id} onClick={() => onTab(id)}>
          {label}
        </button>
      ))}
    </div>
  );
}
