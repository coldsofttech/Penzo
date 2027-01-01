import { useEffect } from 'react';
import ConfirmDialog from '../../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import ErrorBanner from '../../../shared/components/ErrorBanner/ErrorBanner.jsx';
import ConfirmStep from './ConfirmStep.jsx';
import FileStep from './FileStep.jsx';
import ImportHeader from './ImportHeader.jsx';
import JobProgress from './JobProgress.jsx';
import MappingStep from './MappingStep.jsx';
import QueueBar from './QueueBar.jsx';
import ReviewStep from './ReviewStep.jsx';
import StatementSample from './StatementSample.jsx';
import StepBar from './StepBar.jsx';
import { useImport } from './useImport.js';
import { useSteps } from './useSteps.js';

/** One file of the queue, imported in four steps. A new one starts for each file. */
export default function ImportFile({ accounts, institutions, initial, queue, ...on }) {
  const flow = useImport(accounts, initial);
  const steps = useSteps(flow, on.onDone);
  const account = accounts.find((each) => each.id === flow.accountId);
  const { current } = steps;
  const { files, index } = queue;
  const more = files.length > 1;

  // The first file is chosen on the file step; the ones after it are taken from the queue.
  useEffect(() => {
    if (index > 0 && files[index]) flow.chooseFile(files[index]);
    // eslint-disable-next-line react-hooks/exhaustive-deps -- once, when this file starts
  }, []);

  const next = () =>
    queue.finish({ saved: flow.summary.saved, account: { id: account.id, name: account.name } });

  const views = [
    () => (
      <FileStep {...{ accounts, flow, queue }} onCancel={steps.cancel} onNext={steps.readFile} />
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
      <ConfirmStep
        {...{ flow, account, ...on }}
        onBack={() => steps.goTo(2)}
        onNext={more ? next : undefined}
      />
    ),
  ];

  return (
    <>
      <ImportHeader account={account} page={on.page}>
        {/* Only earlier steps can be clicked, and none once the statement is saved. */}
        <StepBar
          current={current}
          reachable={(index) => !flow.busy && !flow.summary && index < current}
          onStep={steps.goTo}
        />
      </ImportHeader>
      <div className="account-panel import-panel">
        <ErrorBanner message={flow.error} onClose={flow.clearError} />
        <QueueBar queue={queue} saved={Boolean(flow.summary)} busy={flow.busy} />
        {flow.job && <JobProgress job={flow.job} onCancel={flow.cancel} />}
        {/* Nothing can be changed while a file is being read or saved. */}
        <fieldset className="import-step" disabled={Boolean(flow.job)}>
          {views[current]()}
        </fieldset>
        {flow.file && !flow.summary && (
          <StatementSample
            // A new one for each file, so nothing chosen for the last one carries over.
            key={`${flow.file.name}:${flow.file.content.length}`}
            file={flow.file}
            password={flow.pdf.value}
            account={account}
          />
        )}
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
