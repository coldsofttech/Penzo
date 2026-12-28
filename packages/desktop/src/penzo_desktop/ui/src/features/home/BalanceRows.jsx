import Icon from '../../shared/components/Icon/Icon.jsx';

/** One currency's groups or accounts; with `onOpen`, a group can be chosen. */
export default function BalanceRows({ rows, money, onOpen }) {
  return (
    <ul className="balance-list">
      {rows.map((row) => {
        const opens = row.group !== undefined && Boolean(onOpen);
        const Row = opens ? 'button' : 'div';
        return (
          <li key={row.id}>
            <Row
              className="balance-row"
              {...(opens && { type: 'button', onClick: () => onOpen(row) })}
            >
              <span className="account-icon">
                <Icon name={row.icon} />
              </span>
              <span className="name">{row.name}</span>
              <strong>{money(row.minor)}</strong>
              {opens && <Icon name="chevron-right" />}
            </Row>
          </li>
        );
      })}
    </ul>
  );
}
