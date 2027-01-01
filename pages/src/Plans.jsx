import PlanTable from '@app/features/plans/PlanTable.jsx';
import { NOTE, sections } from '@app/features/plans/rows.js';
import Icon from '@app/shared/components/Icon/Icon.jsx';
import Section from './Section.jsx';
import plans from '../plans.json';

/** The app's own Free and Pro tables, filled from the values in `pages/plans.json`. */
export default function Plans() {
  return (
    <Section id="plans" icon="gem" title="Free vs Pro" summary="What Free and Pro include">
      {sections(plans.values).map((section) => (
        <PlanTable key={section.title} {...section} />
      ))}
      <p className="plans-note">
        <Icon name="info-circle" />
        {NOTE}
      </p>
    </Section>
  );
}
