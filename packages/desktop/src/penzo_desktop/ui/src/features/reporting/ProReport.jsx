import { runAddonAction } from '../../api/addons/index.js';
import { getMoney, getSpending, listTransactions } from '../../api/transactions/index.js';
import AddonSlot from '../../shared/components/AddonSlot/AddonSlot.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';

const ABOUT = {
  calendar: ['Calendar view', 'See what came in and went out on each day of the month.'],
  charts: ['Charts', 'Donut, pie and bar charts that open into subcategories and merchants.'],
};

const load = {
  spending: getSpending,
  money: getMoney,
  transactions: listTransactions,
  run: runAddonAction,
};

/** Says what Pro adds here; "Not now" goes back. */
function Locked({ feature, onClose }) {
  const [title, text] = ABOUT[feature];
  return (
    <UpgradePrompt title={title} onClose={onClose}>
      {text}
    </UpgradePrompt>
  );
}

/** The calendar or the charts, drawn by the Reporting add-on. */
export default function ProReport({ feature, onClose, ...props }) {
  return (
    <AddonSlot
      slot={`reporting-${feature}`}
      props={{ ...props, load }}
      fallback={<Locked feature={feature} onClose={onClose} />}
    />
  );
}
