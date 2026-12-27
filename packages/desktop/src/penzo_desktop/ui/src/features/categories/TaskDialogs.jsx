import CategoryDialogs from './CategoryDialogs.jsx';

/** The form or confirmation of a task. The list is loaded again once the change is made. */
export default function TaskDialogs({ task, data, setTask, load, run, onReviewed }) {
  const reload = async (work) => {
    await work();
    await load();
    onReviewed?.();
  };
  return (
    <CategoryDialogs
      task={task}
      data={data}
      onCancel={() => setTask(null)}
      // A form shows its own error, so it closes only once the change is made.
      onDone={async (work) => {
        await work();
        setTask(null);
        await load();
        onReviewed?.();
      }}
      onRemove={(work) => {
        setTask(null);
        run(() => reload(work));
      }}
    />
  );
}
