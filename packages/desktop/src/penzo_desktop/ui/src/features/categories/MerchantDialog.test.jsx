import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it, vi } from 'vitest';
import MerchantDialog from './MerchantDialog.jsx';

const TESCO = { id: '1', name: 'Tesco', category_id: 'c1', type: 'shop', system: true };
const CATEGORIES = [{ id: 'c1', name: 'Groceries', parent_id: null }];

describe('MerchantDialog for a System merchant', () => {
  it('changes only the category', async () => {
    const onSave = vi.fn(() => Promise.resolve());
    render(
      <MerchantDialog
        merchant={TESCO}
        categories={CATEGORIES}
        types={[]}
        onSave={onSave}
        onCancel={() => {}}
      />,
    );

    expect(screen.queryByLabelText('Name')).not.toBeInTheDocument();
    expect(screen.queryByLabelText('Region')).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: /Save/ }));

    expect(onSave).toHaveBeenCalledWith({ category_id: 'c1' });
  });
});
