import { useState } from 'react';
import Icon from '../../shared/components/Icon/Icon.jsx';
import ProBadge from '../../shared/components/ProBadge/ProBadge.jsx';

const MAX_KEYWORDS = 20;

/**
 * The words that recognise a merchant. Those shipped are locked; the family's own can be
 * removed, and added when `allowed`.
 */
export default function KeywordsField({ shipped = [], added, allowed, onChange }) {
  const [word, setWord] = useState('');
  const add = () => {
    const next = word.trim().replace(/\s+/g, ' ').toLocaleLowerCase();
    if (next.length < 2) return;
    if (!shipped.includes(next) && !added.includes(next)) onChange([...added, next]);
    setWord('');
  };
  const onKeyDown = (event) => {
    if (event.key !== 'Enter') return;
    // Enter adds the word; it does not save the form.
    event.preventDefault();
    add();
  };
  return (
    <fieldset className="keywords">
      <legend>Keywords {!allowed && <ProBadge />}</legend>
      <p>Words in a statement description that mean this merchant.</p>
      <ul className="keywords-list">
        {shipped.map((each) => (
          <li key={each} className="tag" title="Comes with Penzo">
            <Icon name="lock" /> {each}
          </li>
        ))}
        {added.map((each) => (
          <li key={each} className="tag">
            {each}
            <button
              type="button"
              aria-label={`Remove keyword ${each}`}
              onClick={() => onChange(added.filter((other) => other !== each))}
            >
              <Icon name="x-lg" />
            </button>
          </li>
        ))}
      </ul>
      {allowed && added.length < MAX_KEYWORDS && (
        <div className="keywords-add">
          <input
            aria-label="New keyword"
            value={word}
            maxLength={60}
            onChange={(event) => setWord(event.target.value)}
            onKeyDown={onKeyDown}
          />
          <button type="button" onClick={add} disabled={word.trim().length < 2}>
            Add keyword
          </button>
        </div>
      )}
    </fieldset>
  );
}
