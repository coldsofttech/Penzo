import ActionsMenu from '../../shared/components/ActionsMenu/ActionsMenu.jsx';
import PrivateNote from '../../shared/components/PrivateNote/PrivateNote.jsx';
import institutionActions from './institutionActions.js';
import InstitutionSummary from './InstitutionSummary.jsx';

/** One institution as a card, with its actions. */
export default function InstitutionCard({ institution, ...on }) {
  return (
    <li className="account account--bank">
      {/* Covers the card, under the menu. */}
      <button
        type="button"
        className="account-cover"
        aria-label={`View ${institution.name}`}
        onClick={on.onView}
      />
      <InstitutionSummary {...institution} />
      <PrivateNote item={institution} />
      {/* A system entry cannot be changed. */}
      {institution.custom && on.onEdit && (
        <ActionsMenu label={`Actions for ${institution.name}`} actions={institutionActions(on)} />
      )}
    </li>
  );
}
