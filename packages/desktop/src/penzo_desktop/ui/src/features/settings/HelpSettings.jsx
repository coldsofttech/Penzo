import { useState } from 'react';
import { GuideMenu } from './guide/GuideMenu.jsx';
import { GuideTopic } from './guide/GuideTopic.jsx';
import { ShortcutsCard } from './guide/ShortcutsCard.jsx';
import { useGuides } from './guide/useGuides.js';
import './guide/guide.css';

const SHORTCUTS = {
  id: 'shortcuts',
  title: 'Keyboard shortcuts',
  section: 'Reference',
  parts: [],
};

/** The user guide. It opens on Getting started, which F1 leads to. */
export function HelpSettings() {
  const { topics, failed, loading } = useGuides();
  const [selected, setSelected] = useState('getting-started');
  const all = [...topics, SHORTCUTS];
  const topic = all.find((item) => item.id === selected) ?? SHORTCUTS;
  return (
    <div className="guide">
      <GuideMenu topics={all} selected={topic.id} onSelect={setSelected} />
      <div className="guide-page">
        {failed && <p role="alert">The user guide could not be loaded.</p>}
        {!loading && (topic.id === SHORTCUTS.id ? <ShortcutsCard /> : <GuideTopic topic={topic} />)}
      </div>
    </div>
  );
}
