import StepActions from './StepActions.jsx';

/** What became of each file chosen together. */
export default function QueueSummary({ results, onDone }) {
  const last = results.findLast((each) => each.saved !== null);
  return (
    <>
      <div className="import-card">
        <h2 role="status">
          Imported {results.filter((each) => each.saved !== null).length} of {results.length} files
        </h2>
        <dl className="import-confirm">
          {results.map((each, position) => (
            // Two files can share a name, and the list never reorders.
            <div key={position}>
              <dt>{each.name}</dt>
              <dd>
                {each.saved === null
                  ? 'Not imported'
                  : `${each.saved} transaction(s) to ${each.account.name}`}
              </dd>
            </div>
          ))}
        </dl>
      </div>
      <StepActions>
        <button type="button" className="button-primary" onClick={() => onDone(last?.account.id)}>
          Done
        </button>
      </StepActions>
    </>
  );
}
