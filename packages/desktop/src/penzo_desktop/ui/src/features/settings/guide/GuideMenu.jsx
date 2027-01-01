import { useRef, useState } from 'react';
import { topicIcon } from './topicIcons.js';

const STEPS = { ArrowDown: 1, ArrowUp: -1 };

/** Topics by section, narrowed by a search of their titles and text. */
export function GuideMenu({ topics, selected, onSelect }) {
  const [search, setSearch] = useState('');
  const input = useRef(null);
  const buttons = useRef(new Map());
  const wanted = search.trim().toLowerCase();
  const matches = topics.filter((topic) =>
    [topic.title, ...topic.parts.map((part) => part.body)].some((text) =>
      text.toLowerCase().includes(wanted),
    ),
  );
  const sections = [...new Set(matches.map((topic) => topic.section))];
  const ordered = sections.flatMap((section) =>
    matches.filter((topic) => topic.section === section),
  );

  /** Up and down open the neighbouring topic; from the search box, down opens the first. */
  const move = (event, from) => {
    const step = STEPS[event.key];
    if (!step) return;
    const next = ordered[from + step];
    if (!next) return;
    event.preventDefault();
    buttons.current.get(next.id).focus();
    onSelect(next.id);
  };

  const clear = () => {
    setSearch('');
    input.current.focus();
  };

  return (
    <nav className="card guide-menu" aria-label="Help topics">
      <div className="guide-search">
        <i className="bi bi-search" aria-hidden="true" />
        <input
          ref={input}
          type="search"
          aria-label="Search help"
          placeholder="Search help"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          onKeyDown={(event) => move(event, -1)}
        />
        {search && (
          <button type="button" aria-label="Clear search" onClick={clear}>
            <i className="bi bi-x-lg" aria-hidden="true" />
          </button>
        )}
      </div>
      {sections.map((section) => (
        <div key={section} className="guide-section">
          {section && <p className="muted guide-section__title">{section}</p>}
          <ul>
            {matches
              .filter((topic) => topic.section === section)
              .map((topic) => (
                <li key={topic.id}>
                  <button
                    ref={(node) => {
                      if (node) buttons.current.set(topic.id, node);
                      else buttons.current.delete(topic.id);
                    }}
                    type="button"
                    className="guide-topic"
                    title={topic.title}
                    aria-current={topic.id === selected ? 'page' : undefined}
                    onClick={() => onSelect(topic.id)}
                    onKeyDown={(event) => move(event, ordered.indexOf(topic))}
                  >
                    <i className={`bi bi-${topicIcon(topic.id)}`} aria-hidden="true" />
                    <span>{topic.title}</span>
                  </button>
                </li>
              ))}
          </ul>
        </div>
      ))}
      {matches.length === 0 && (
        <p className="muted guide-empty" role="status">
          No topics match.
        </p>
      )}
    </nav>
  );
}
