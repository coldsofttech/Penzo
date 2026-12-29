/** Money in, out or both with what is left, in one currency. */
export default function MoneyFigures({ currency, moneyIn, moneyOut, view, money }) {
  const figures = [
    view !== 'out' && ['In', moneyIn, 'money-in'],
    view !== 'in' && ['Out', moneyOut, 'money-out'],
    view === 'both' && ['Left', moneyIn - moneyOut, ''],
  ].filter(Boolean);
  return (
    <dl className="money-figures">
      {figures.map(([label, minor, tone]) => (
        <div key={label}>
          <dt className="muted">
            {label} · {currency}
          </dt>
          <dd className={tone}>{money(minor)}</dd>
        </div>
      ))}
    </dl>
  );
}
