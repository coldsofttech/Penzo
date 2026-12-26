import ConfirmDialog from '../../shared/components/ConfirmDialog/ConfirmDialog.jsx';

/** Says what closing or reopening an account does, and asks to confirm. */
export default function ConfirmClosing({ account, onConfirm, onCancel }) {
  const closed = Boolean(account.closed_at);
  const verb = closed ? 'Reopen' : 'Close';
  return (
    <ConfirmDialog
      title={`${verb} ${account.name}`}
      icon={closed ? 'arrow-counterclockwise' : 'archive'}
      tone={closed ? 'accent' : 'danger'}
      confirmLabel={`${verb} account`}
      onConfirm={onConfirm}
      onCancel={onCancel}
    >
      <p>
        {closed
          ? 'The account goes back to your open accounts and counts towards your plan again.'
          : 'The account and its history are kept, and you can reopen it later.'}
      </p>
    </ConfirmDialog>
  );
}
