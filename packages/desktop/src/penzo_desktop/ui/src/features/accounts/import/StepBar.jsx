import Icon from '../../../shared/components/Icon/Icon.jsx';

const STEPS = ['File', 'Columns', 'Review', 'Import'];

/**
 * Where the import has got to: earlier steps are ticked and `current` is highlighted.
 * A step `reachable` says yes to can be clicked to go there.
 */
export default function StepBar({ current, reachable, onStep }) {
  return (
    <ol className="import-steps" aria-label="Import steps">
      {STEPS.map((step, index) => {
        const Box = index !== current && reachable(index) ? 'button' : 'span';
        return (
          <li
            key={step}
            className={index < current ? 'is-done' : undefined}
            aria-current={index === current ? 'step' : undefined}
          >
            <Box
              className="import-step"
              {...(Box === 'button' && { type: 'button', onClick: () => onStep(index) })}
            >
              <span className="import-step-mark" aria-hidden="true">
                {index < current ? <Icon name="check-lg" /> : index + 1}
              </span>
              {step}
            </Box>
          </li>
        );
      })}
    </ol>
  );
}
