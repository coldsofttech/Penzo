import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import { KINDS, SWATCHES } from '../../shared/moneyColours.js';

/** The colour amounts are shown in, for each kind of money. A change applies at once. */
export default function MoneyColourSettings({ colours, onColours }) {
  return (
    <section className="card" aria-label="Money colours">
      <CardHeading
        icon="palette"
        title="Money colours"
        help="Changes apply at once, to your profile only."
      />
      <div className="setting-rows">
        {KINDS.map(([kind, label]) => (
          <div key={kind}>
            <span className={`money-${kind}`}>{label}</span>
            <div className="swatches" role="radiogroup" aria-label={`${label} colour`}>
              {SWATCHES.map(([name, title]) => (
                <input
                  key={name}
                  type="radio"
                  name={`money-${kind}`}
                  className={`swatch swatch--${name}`}
                  aria-label={title}
                  title={title}
                  checked={Reflect.get(colours, kind) === name}
                  onChange={() => onColours({ ...colours, [kind]: name })}
                />
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
