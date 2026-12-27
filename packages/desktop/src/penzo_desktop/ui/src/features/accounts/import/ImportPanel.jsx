import ConfirmDialog from '../../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import ConfirmStep from './ConfirmStep.jsx';
import FileStep from './FileStep.jsx';
import ImportHeader from './ImportHeader.jsx';
import JobProgress from './JobProgress.jsx';
import MappingStep from './MappingStep.jsx';
import ReviewStep from './ReviewStep.jsx';
import StepBar from './StepBar.jsx';
import { canImport } from './rows.js';
import { useImport } from './useImport.js';
import { useSteps } from './useSteps.js';

/** Importing a statement into one of `accounts`, in four steps on their own page. */
export default function ImportPanel({ accounts: all, institutions = [], initial, onDone }) {
  const accounts = all.filter(canImport);
  const flow = useImport(accounts, initial);
  const steps = useSteps(flow, onDone);
  const account = accounts.find((each) => each.id === flow.accountId);
  const { current } = steps;

  const views = [
    () => (
      <FileStep accounts={accounts} flow={flow} onCancel={steps.cancel} onNext={steps.readFile} />
    ),
    () => (
      <MappingStep
        flow={flow}
        account={account}
        institutions={institutions}
        applied={steps.applied}
        onBack={() => steps.goTo(0)}
        onNext={steps.applyColumns}
      />
    ),
    () => <ReviewStep flow={flow} onBack={() => steps.goTo(1)} onNext={() => steps.goTo(3)} />,
    () => (
      <ConfirmStep flow={flow} account={account} onBack={() => steps.goTo(2)} onDone={onDone} />
    ),
  ];

  return (
    <>
      <ImportHeader account={account}>
        {/* Only earlier steps can be clicked, and none once the statement is saved. */}
        <StepBar
          current={current}
          reachable={(index) => !flow.busy && !flow.summary && index < current}
          onStep={steps.goTo}
        />
      </ImportHeader>
      <div className="account-panel import-panel">
        <ErrorBanner message={flow.error} onClose={flow.clearError} />
        {flow.job && <JobProgress job={flow.job} onCancel={flow.cancel} />}
        {/* Nothing can be changed while a file is being read or saved. */}
        <fieldset className="import-step" disabled={Boolean(flow.job)}>
          {views[current]()}
        </fieldset>
      </div>
      {steps.pending && (
        <ConfirmDialog
          title="Discard your changes"
          icon="exclamation-triangle"
          confirmLabel="Discard"
          onCancel={steps.dismiss}
          onConfirm={steps.confirm}
        >
          <p>Your edits to the rows will be lost.</p>
        </ConfirmDialog>
      )}
    </>
  );
}
