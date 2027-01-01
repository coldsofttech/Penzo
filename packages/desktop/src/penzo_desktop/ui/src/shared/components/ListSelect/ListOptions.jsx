import { Fragment } from 'react';
import Icon from '../Icon/Icon.jsx';
import ProBadge from '../ProBadge/ProBadge.jsx';

export const visualOf = (option) => option?.visual ?? (option?.icon && <Icon name={option.icon} />);

/** The options of a `ListSelect`. With `multiple`, each is ticked or not. */
export default function ListOptions(props) {
  const { options, isChosen, active, multiple, optionId, onActive, onPick, onKeyDown } = props;
  const { className, hidden, id, labelledBy } = props;
  return (
    <ul
      {...{ id, className, hidden }}
      role="listbox"
      aria-labelledby={labelledBy}
      aria-multiselectable={multiple || undefined}
    >
      {options.map((option, index) => (
        <Fragment key={option.value}>
          {option.group && option.group !== options[index - 1]?.group && (
            <li role="presentation" className="listbox-group">
              {option.group}
            </li>
          )}
          <li
            id={optionId(option.value)}
            role="option"
            aria-selected={isChosen(option.value)}
            className={index === active ? 'is-active' : undefined}
            onMouseEnter={() => onActive(index)}
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => onPick(option.value)}
            onKeyDown={onKeyDown}
          >
            {multiple && <Icon name={isChosen(option.value) ? 'check-square-fill' : 'square'} />}
            {visualOf(option)}
            <span>{option.label}</span>
            {option.pro && <ProBadge />}
          </li>
        </Fragment>
      ))}
    </ul>
  );
}
