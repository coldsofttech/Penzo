import BackPill from '../../shared/components/BackPill/BackPill.jsx';
import ImportButton from './import/ImportButton.jsx';

/** The main actions while one account is looked at: import into it, or go back to them all. */
export default function ViewingActions({ account, start, setViewing }) {
  return (
    <ImportButton accounts={[account]} onClick={() => start(account.id)}>
      <BackPill label="All accounts" onClick={() => setViewing(null)} />
    </ImportButton>
  );
}
