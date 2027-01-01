import Icon from '../Icon/Icon.jsx';

const Reason = ({ name, message }) => (
  <>
    <strong>{name}</strong>: {message}
  </>
);

/** What a bulk action refused, on one row. More than one opens to show them all. */
export default function PendingFailures({ failures }) {
  const [first] = failures;
  const many = failures.length > 1;
  const Row = many ? 'summary' : 'div';
  const Box = many ? 'details' : 'div';
  return (
    <div role="alert">
      <Box className="pending-failures">
        <Row className="pending-failures-row">
          <Icon name="exclamation-triangle" />
          {many && <strong>{failures.length} not done</strong>}
          <span className="pending-failures-first">
            <Reason {...first} />
          </span>
          {many && <Icon name="chevron-down" />}
        </Row>
        {many && (
          <ul>
            {failures.map((each) => (
              <li key={each.key}>
                <Reason {...each} />
              </li>
            ))}
          </ul>
        )}
      </Box>
    </div>
  );
}
