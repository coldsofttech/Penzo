/** Which of the chosen files is being imported, with a way to leave it out. */
export default function QueueBar({ queue, saved, busy }) {
  const { files, index } = queue;
  if (files.length < 2) return null;
  return (
    <div className="import-queue">
      <p role="status">
        File {index + 1} of {files.length}: <strong>{files[index].name}</strong>
      </p>
      {!saved && (
        <button type="button" disabled={busy} onClick={() => queue.finish({ saved: null })}>
          Skip this file
        </button>
      )}
    </div>
  );
}
