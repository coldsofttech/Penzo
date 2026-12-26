import ConfirmClosing from './ConfirmClosing.jsx';
import DeleteAccount from './DeleteAccount.jsx';

/** The popups that confirm closing, reopening or deleting an account. */
export default function AccountDialogs({ closing, deleting, onClosing, onDeleting, ...on }) {
  return (
    <>
      {closing && (
        <ConfirmClosing
          account={closing}
          onCancel={() => onClosing(null)}
          onConfirm={() => (closing.closed_at ? on.onReopen(closing) : on.onClose(closing))}
        />
      )}
      {deleting && (
        <DeleteAccount
          {...deleting}
          onCancel={() => onDeleting(null)}
          onDelete={() => on.onDelete(deleting.account)}
          onCloseInstead={() => {
            onDeleting(null);
            onClosing(deleting.account);
          }}
        />
      )}
    </>
  );
}
